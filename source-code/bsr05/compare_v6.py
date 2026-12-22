"""Reproduce the V4 comparison locally, using only the four pinned ViMD valid shards."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("BSR05_HOME", "D:/GREENOVA/BSR05-VietMeeting-ASR"))
WORK = ROOT / "runs/kaggle/bsr05-chunkformer-v6-vimd"
DEV = ROOT / ".cache/v5-dev"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
os.environ["HF_HUB_OFFLINE"] = "1"

import itertools

import torch
from dev_v5a import load_audio
from meeting_rules import accept, dev_turns, select_score
from rapidfuzz.distance import Levenshtein
from train_chunkformer import score, write

from bsr_asr.data import convert, inputs, norm


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def pool():
    """Recreate the rows in exactly the order scored by the training job."""
    seen = set()
    rows = []
    os.chdir(DEV)
    for name, _, checksum in read(WORK / "build/configs/vimd_pilot.json")["files"]:
        if not name.startswith("data/valid-"):
            continue
        path = Path(name)
        if digest(path) != checksum:
            raise ValueError(name)
        for i, raw in enumerate(inputs(path, "vimd")):
            if path.name.startswith("valid-00009-") and i == 34:
                continue
            try:
                r = convert(raw, i, path, "vimd", "research", "valid")
            except (ValueError, RuntimeError, TypeError, KeyError, OSError):
                continue
            if (
                not r["speaker_id"]
                or r["region"] == "unknown"
                or r["fingerprint"] in seen
            ):
                continue
            text = r["text_norm"]
            needed = len(text) + sum(a == b for a, b in itertools.pairwise(text))
            if len(text) < 2 or needed > 42 * r["duration"]:
                continue
            seen.add(r["fingerprint"])
            rows.append(r)
    if len(rows) != 438 or any(r["original_split"] != "valid" for r in rows):
        raise ValueError("Unexpected validation pool")
    return rows


def plans(rows):
    return [((r,), 0.0) for r in rows] + dev_turns(rows)


def references(items):
    return [
        {
            "ids": [r["fingerprint"] for r in group],
            "ref": " ".join(r["text_norm"] for r in group),
        }
        for group, _ in items
    ]


@torch.no_grad()
def predict_v4(items):
    import whisper
    from try_v5a import load
    from whisper_meeting import fbank, waveform

    model = load("V4")
    options = whisper.DecodingOptions(
        language="vi", task="transcribe", temperature=0.0, fp16=True
    )
    texts = []
    for i in range(0, len(items), 4):
        batch = items[i : i + 4]
        mel = torch.stack([fbank(waveform(p), model) for p in batch])
        texts.extend(norm(h.text) for h in whisper.decode(model, mel, options))
        if i % 40 == 0:
            print("V4", len(texts), len(items), flush=True)
    return texts


def run_v4():
    rows = pool()
    load_audio(rows, DEV)
    items = plans(rows)
    texts = predict_v4(items)
    metrics = score(items, texts)
    print("V4", metrics["single"], metrics["turns"], flush=True)
    write(
        WORK / "v4-pool.json",
        {
            "refs": references(items),
            "texts": texts,
            "dev": metrics,
            "adapter_sha256": digest(ROOT / "runs/v5a/weights/V4.pt"),
            "device": torch.cuda.get_device_name(),
            "torch": str(torch.__version__),
        },
    )


def result(items, texts):
    texts = [norm(t) for t in texts]
    metrics = score(items, texts)
    errors = [
        Levenshtein.distance(r["ref"].split(), h.split())
        for r, h in zip(references(items), texts, strict=True)
    ]
    return {"dev": metrics, "score": select_score(metrics), "clip_errors": errors}


def compare(items, control, variants):
    from benchmark_chunkformer import paired

    table = {"V4": control}
    for key, stats in variants.items():
        clips = [
            dict(r, errors=e)
            for r, e in zip(references(items), stats["clip_errors"], strict=True)
        ]
        table[key] = dict(
            stats,
            vs_v4=paired(items, clips, control),
            passes_vs_v4=accept(stats["dev"], control["dev"]),
        )
    return {
        k: {f: v for f, v in s.items() if f != "clip_errors"} for k, s in table.items()
    }


def run_v6():
    from benchmark_chunkformer import run, validation

    out = WORK / "output"
    info = read(out / "chunkformer-research.json")
    audit = read(out / "data-audit.json")
    v3 = read(ROOT / "runs/kaggle/bsr05-turbo-lora-meetings-v3/data-audit.json")
    for split in ("train", "valid"):
        if audit[split] != v3[split]:
            raise ValueError(f"V3 {split} split mismatch")
    if info["train_clips"] != 2603 or not info["best_epoch"]:
        raise ValueError("V6 training incomplete")
    items = plans(pool())
    v4 = read(WORK / "v4-pool.json")
    hyps = read(out / "hypotheses.json")
    if not references(items) == v4["refs"] == hyps["refs"]:
        raise ValueError("Full validation plan mismatch")
    full = compare(
        items,
        result(items, v4["texts"]),
        {
            key: result(items, hyps[src])
            for key, src in [("base", "base"), ("V6", "best")]
        },
    )
    # Separately replay the exported checkpoint with the timestamped production decoder.
    prev = read(ROOT / "runs/v5a/dev-local.json")
    small, refs = validation(prev)
    base = prev["metrics"]["V4"]
    folder = out / "chunkformer-v6"
    cfg = read(WORK / "build/configs/chunkformer_v6.json")
    cfg["repo"] = "V6"
    cfg["revision"] = digest(folder / "pytorch_model.pt")
    cfg["files"]["pytorch_model.pt"] = cfg["revision"]
    run(folder, cfg, small, refs, base, WORK)
    v6 = read(WORK / "chunkformer-v6.json")
    original = read(ROOT / "runs/chunkformer/20261222-201641/model.json")
    for p, ref, c, b in zip(small, refs, v6, original, strict=True):
        if not (
            c["ids"] == b["ids"] == [r["id"] for r in p[0]]
            and ref == c["ref"] == b["ref"]
            and p[1] == b["gap"]
        ):
            raise ValueError("Legacy validation plan mismatch")
    legacy = compare(
        small,
        base,
        {
            "base": result(small, [c["hyp"] for c in original]),
            "V6": result(small, [c["hyp"] for c in v6]),
        },
    )
    report = {
        "train": audit["train"],
        "checkpoint_sha256": cfg["revision"],
        "epoch": info["best_epoch"],
        "stop": info["stop"],
        "unknown_tokens": info["unknown_tokens"],
        "unknown_clips": info["unknown_clips"],
        "v4_sha256": v4["adapter_sha256"],
        "full": full,
        "legacy": legacy,
    }
    write(WORK / "comparison.json", report)
    for group in ("full", "legacy"):
        for name, row in report[group].items():
            print(
                group,
                name,
                row["score"],
                row["dev"]["single"]["WER"],
                row["dev"]["76"]["WER"],
                row["dev"]["turns"]["WER"],
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=["v4", "v6"])
    args = parser.parse_args()
    torch.set_num_threads(2)
    if args.model == "v4":
        run_v4()
    else:
        run_v6()
