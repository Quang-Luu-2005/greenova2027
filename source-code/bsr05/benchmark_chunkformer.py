"""Offline scoring on the frozen local ViMD validation set used for V5-A."""

import hashlib
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("BSR05_HOME", "D:/GREENOVA/BSR05-VietMeeting-ASR"))
DEV = ROOT / ".cache/v5-dev"
CACHE = ROOT / ".cache/chunkformer"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
os.environ.update(HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="", TQDM_DISABLE="1")

import numpy as np
import soundfile as sf
import torch
from bsr_asr.data import norm
from chunkformer import ChunkFormerModel
from meeting_rules import accept, dev_turns, group_keys, select_score
from rapidfuzz.distance import Levenshtein
from train_chunkformer import score, waveform

MANIFEST = "491bbfd09e2991fb7b03babd49771584e498ce34e67d8992c09df90ba687984a"
CTC = {
    "repo": "khanhld/chunkformer-ctc-large-vie",
    "revision": "311fc03558a895dc2b32957f2fb4236c7fb1455b",
    "files": {
        "config.yaml": "f6863860056e49a77bda572686e67f522edfa2dd4844510a41f3449be1871b88",
        "global_cmvn": "4566264917ba9c6da28c4b7d4208c41fee91231371d3656db86e9493ef43c839",
        "vocab.txt": "e0e8fe7ce3ee49a9559f6a5a09b9576b959c67d93f5fa1d62627a5f3196dd90f",
        "pytorch_model.bin": "c9c9d6e0dab607655c8babb01718066f6e08ccc8e6419acc1a67df971ad7ee99",
    },
}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")


def validation(baseline):
    rows = read(DEV / "dev.json")
    ids = [(r["shard"], r["row"], r["fingerprint"]) for r in rows]
    digest = hashlib.sha256(json.dumps(ids).encode()).hexdigest()
    if digest != MANIFEST or baseline["validation"] != digest:
        raise ValueError("Validation manifest mismatch")
    for r in rows:
        if r["split"] != "dev" or r["original_split"] != "valid":
            raise ValueError("Expected ViMD dev data only")
        x, sr = sf.read(DEV / r["audio"], dtype="float32")
        pcm = np.rint(x * 32768).astype("<i2")
        if (
            sr != 16000
            or x.ndim != 1
            or hashlib.sha256(pcm).hexdigest() != r["fingerprint"]
        ):
            raise ValueError("Audio mismatch")
        x *= 0.06 / max(float(np.sqrt(np.mean(x * x))), 1e-6)
        r["x"] = torch.from_numpy(x).half()
    plans = [((r,), 0.0) for r in rows] + dev_turns(rows)
    refs = [" ".join(r["text_norm"] for r in group) for group, _ in plans]
    base = baseline["metrics"]["V4"]
    if len(plans) != 107 or len(base["clip_errors"]) != len(plans):
        raise ValueError("Unexpected number of plans")
    for key, stats in score(plans, refs).items():
        for field in (
            "clips",
            "words",
            "characters",
            "negation_n",
            "numbers_n",
            "units_n",
            "codes_n",
        ):
            if stats[field] != base["dev"][key][field]:
                raise ValueError(f"Reference mismatch: {key} {field}")
    return plans, refs


def paired(plans, clips, base):
    """Paired differences in WER, resampling speakers (whole pairs for turns)."""
    results = {}
    for key, stats in base["dev"].items():
        clusters = {}
        diffs = []
        baseline_errors = 0
        for plan, clip, old in zip(plans, clips, base["clip_errors"], strict=True):
            if key not in group_keys(plan):
                continue
            ids = tuple(r["speaker_id"] for r in plan[0])
            baseline_errors += old
            diff = clip["errors"] - old
            diffs.append(diff)
            group = clusters.setdefault(ids, [0, 0])
            group[0] += diff
            group[1] += len(clip["ref"].split())
        if baseline_errors != stats["errors"]:
            raise ValueError("Baseline clip order mismatch")
        n = len(clusters)
        sample = np.random.default_rng(2027).integers(n, size=(10000, n))
        delta, words = np.array(list(clusters.values()))[sample].sum(axis=1).T
        bounds = np.percentile(100 * delta / words, [2.5, 97.5])
        results[key] = {
            "clusters": n,
            "fewer": sum(d < 0 for d in diffs),
            "more": sum(d > 0 for d in diffs),
            "same": diffs.count(0),
            "delta_errors": sum(diffs),
            "ci95_pp": bounds.round(3).tolist(),
        }
    return results


def timestamp_ms(value):
    h, m, s, ms = map(int, value.split(":"))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def check_segments(clips):
    count = 0
    invalid = 0
    for clip in clips:
        previous = 0
        for segment in clip["segments"]:
            start = timestamp_ms(segment["start"])
            end = timestamp_ms(segment["end"])
            count += 1
            if not previous <= start < end <= clip["duration"] * 1000:
                invalid += 1
            previous = end
    return {"segments": count, "invalid_intervals": invalid}


@torch.inference_mode()
def run(folder, cfg, plans, refs, base, out):
    for name, digest in cfg["files"].items():
        with (folder / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Checksum mismatch: {name}")
    model = ChunkFormerModel.from_pretrained(str(folder)).cpu().eval()
    clips = []
    elapsed = duration = 0.0
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        path = Path(tmp) / "input.wav"
        for i, (plan, ref) in enumerate(zip(plans, refs, strict=True)):
            x = waveform(plan)
            duration += len(x) / 16000
            sf.write(path, x.numpy(), 16000, subtype="PCM_16")
            start = time.perf_counter()
            segments = model.endless_decode(str(path), return_timestamps=True)
            elapsed += time.perf_counter() - start
            hyp = norm(" ".join(s["decode"] for s in segments))
            clips.append(
                {
                    "ids": [r["id"] for r in plan[0]],
                    "gap": plan[1],
                    "duration": len(x) / 16000,
                    "ref": ref,
                    "hyp": hyp,
                    "segments": segments,
                    "errors": Levenshtein.distance(ref.split(), hyp.split()),
                }
            )
            if i % 10 == 0:
                print(cfg["repo"], i + 1, round(elapsed, 1), flush=True)
    write(out / (folder.name + ".json"), clips)
    metrics = score(plans, [c["hyp"] for c in clips])
    return {
        "model": cfg["repo"],
        "revision": cfg["revision"],
        "dev": metrics,
        "score": select_score(metrics),
        "passes_vs_v4": accept(metrics, base["dev"]),
        "audio_s": duration,
        "decode_s": elapsed,
        "rtf": elapsed / duration,
        "vs_v4": paired(plans, clips, base),
        "timestamps": check_segments(clips),
    }


def main():
    torch.set_num_threads(2)
    baseline = read(ROOT / "runs/v5a/dev-local.json")
    plans, refs = validation(baseline)
    out = ROOT / "runs/chunkformer" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    print(out, flush=True)
    summary = {
        "validation": MANIFEST,
        "torch": torch.__version__,
        "device": "cpu",
        "metrics": {},
    }
    rnnt = read(ROOT / "configs/chunkformer_v6.json")
    for key, folder, cfg in [("RNNT", "model", rnnt), ("CTC", "ctc-311fc035", CTC)]:
        result = run(CACHE / folder, cfg, plans, refs, baseline["metrics"]["V4"], out)
        summary["metrics"][key] = result
        write(out / "metrics.json", summary)
        print(key, result["score"], result["dev"]["76"]["WER"], flush=True)


if __name__ == "__main__":
    main()
