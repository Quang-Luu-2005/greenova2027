"""Local research checkpoints. No training data or remote model lookup."""

import hashlib
import os
import sys
import types
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(os.environ.get("BSR05_HOME", Path(__file__).resolve().parents[1]))
V6 = Path(os.environ.get("GREENOVA_V6_DIR", ROOT / "runs/kaggle/bsr05-chunkformer-v6-vimd/output/chunkformer-v6"))
V4 = Path(os.environ.get("GREENOVA_V4_DIR", ROOT / "runs/v5a/weights"))
V6_FILES = {
    "config.yaml": "b9de6e421a72773ef6e997a54ad0bbd1f0a52695fba8f9233af4c9b985d916f7",
    "global_cmvn": "7b32b1932d04ee0cf4fb3e6fafc8ff259da1b6918b15d540fe0f9d8bc96260e1",
    "vocab.txt": "2aed87557dc59c7b48b8de3cafac4607a1e29cd4b710aad4bf5c861f3adf9c97",
    "pytorch_model.pt": "155a2a7957f7b88a77eb6398d1101add9f24ce697d5976dc97c63371d0f595da",
}
V4_FILES = {
    "large-v3-turbo.pt": "aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a",
    "V4.pt": "50301012303e0f445050bd137559dd7e08c54fffbc9eec285a1c4949f8468faa",
}


def available(include_base=True):
    models = []
    if all((V6 / name).is_file() for name in V6_FILES) and all(
        find_spec(pkg) for pkg in ("chunkformer", "torchaudio", "yaml")
    ):
        models.append("v6")
    if all((V4 / name).is_file() for name in V4_FILES):
        models.append("v4")
    if models == ["v6", "v4"]:
        models.insert(0, "v6+v4")
    if include_base:
        models.append("base")
    return models


def verify(folder, files):
    for name, expected in files.items():
        with (folder / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Tệp {name} không khớp với phiên bản đã kiểm tra.")


def light_chunkformer():
    """Skip the package's own start-up, which loads training tools for 20 seconds."""
    if "chunkformer" not in sys.modules:
        pkg = types.ModuleType("chunkformer")
        pkg.__spec__ = find_spec("chunkformer")
        pkg.__path__ = list(pkg.__spec__.submodule_search_locations)
        sys.modules["chunkformer"] = pkg


def load_v4():
    import torch
    import whisper

    verify(V4, V4_FILES)
    model = whisper.load_model(str(V4 / "large-v3-turbo.pt"), device="cpu").eval()
    obj = torch.load(V4 / "V4.pt", map_location="cpu", weights_only=True)
    layers = dict(model.named_modules())
    for i, name in enumerate(obj["layers"]):
        a, b = (obj["state"][f"layers.{i}.{x}.weight"].float() for x in "ab")
        layers[name].weight.data += obj["alpha"] / obj["rank"] * (b @ a)
    if torch.cuda.is_available():
        for layer in model.modules():
            if isinstance(layer, (torch.nn.Linear, torch.nn.Conv1d, torch.nn.Embedding)):
                layer.half()
        model.cuda()
    return model


def word_spans(emissions, duration, frame_seconds):
    """Join SentencePiece fragments and estimate replay spans from RNN-T frames."""
    groups = []
    for frame, piece, prob in emissions:
        if piece in ("<blank>", "<sos/eos>"):
            continue
        if piece == "<unk>":
            piece, prob = "▁[chưa rõ]", 0.0
        if not groups or piece.startswith("▁"):
            groups.append([frame, frame, "", prob])
        g = groups[-1]
        g[1], g[2], g[3] = frame, g[2] + piece.lstrip("▁"), min(prob, g[3])
    groups = [g for g in groups if g[2]]
    # Several pieces or words can share an emission frame. Share its replay
    # interval instead of fabricating a precise boundary between them.
    rows = []
    for i, (first, last, word, prob) in enumerate(groups):
        start = max(0, first - 1) * frame_seconds
        end = (last + 2) * frame_seconds
        if i:
            start = max(start, (groups[i - 1][1] + first + 1) * frame_seconds / 2)
        if i + 1 < len(groups):
            end = min(end, (last + groups[i + 1][0] + 1) * frame_seconds / 2)
        start = min(start, max(0, duration - frame_seconds))
        rows.append([start, min(duration, max(start + frame_seconds / 2, end)), word, prob])
    return rows


class ChunkFormerV6:
    def __init__(self):
        import torch
        import yaml

        light_chunkformer()
        from chunkformer.utils.init_model import init_speech_model

        verify(V6, V6_FILES)
        config = yaml.safe_load((V6 / "config.yaml").read_text(encoding="utf8"))
        config["cmvn_conf"]["cmvn_file"] = str(V6 / "global_cmvn")
        model, _ = init_speech_model(None, config)
        state = torch.load(V6 / "pytorch_model.pt", map_location="cpu", weights_only=True)
        model.load_state_dict(state, strict=True)
        model.eval()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.encoder = model.encoder.to(self.device)
        self.predictor, self.joint, self.blank = model.predictor, model.joint, model.blank
        rows = (V6 / "vocab.txt").read_text(encoding="utf8").splitlines()
        self.vocab = {int(i): text for text, i in (row.split() for row in rows)}

    def emissions(self, enc, ahead=16):
        """Greedy transducer search on CPU, retaining frame and confidence per token.

        Most frames are silent for the decoder, so look at several at once and
        jump to the next one that speaks. The result equals one frame at a time.
        """
        import torch

        state = self.predictor.init_state(1, method="zero", device=enc.device)
        pred, state = self.predictor.forward_step(torch.tensor([[self.blank]]), state)
        t = here = 0
        while t < enc.size(1):
            scores = self.joint(enc[:, t:t + ahead], pred)[0, :, 0]
            best = scores.argmax(-1)
            hit = (best != self.blank).nonzero()
            if not len(hit):
                t, here = t + len(best), 0
                continue
            k = int(hit[0])
            here = here + 1 if k == 0 else 1
            t += k
            p = scores[k].softmax(-1)
            # Leave "say nothing yet" out: it measures timing, not the word.
            sure = p[best[k]] / (1 - p[self.blank]).clamp_min(1e-6)
            yield t, self.vocab[int(best[k])], min(1.0, float(sure))
            pred, state = self.predictor.forward_step(best[k].view(1, 1), state)
            if here >= 64:
                t, here = t + 1, 0

    def words(self, x):
        import torch
        from torchaudio.compliance.kaldi import fbank

        with torch.inference_mode():
            wav = torch.from_numpy(x).to(self.device)
            wav = wav * (0.06 / wav.square().mean().sqrt().clamp_min(1e-6))
            wav = wav / wav.abs().max().clamp_min(1.0)
            feat = fbank(wav[None] * 32768, num_mel_bins=80, frame_length=25,
                         frame_shift=10, dither=0.0, energy_floor=0.0, sample_frequency=16000)
            enc, size, *_ = self.encoder.forward_parallel_chunk(
                xs=[feat], xs_origin_lens=torch.tensor([len(feat)], dtype=torch.int, device=self.device),
                offset=torch.zeros(1, dtype=torch.int, device=self.device),
                chunk_size=64, left_context_size=128, right_context_size=128,
            )
            enc = enc.reshape(-1, enc.size(-1))[:int(size[0])].float().cpu()[None]
            return word_spans(self.emissions(enc), len(x) / 16000,
                              self.encoder.embed.subsampling_rate * 0.01)
