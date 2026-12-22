"""Speech engine of the web app: V4 or V6 recognition, speaker turns on the CPU."""

import subprocess
import sys
from pathlib import Path

import numpy as np

import recognizers


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
DIAR = ROOT / ".cache/diar-models"
DEPS = ROOT / ".cache/diar-deps"
SR = 16000
# Real recording containers only. Playlists could make ffmpeg open other files.
FORMATS = "matroska,webm,mov,mp4,m4a,mp3,wav,ogg,flac,aac,asf,amr,avi,aiff,caf,w64"


def decode(src, dst):
    """Any recording to 16 kHz mono WAV."""
    done = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", "-protocol_whitelist", "file"]
        + ["-format_whitelist", FORMATS, "-i", str(src), "-vn", "-ac", "1"]
        + ["-ar", str(SR), "-c:a", "pcm_s16le", str(dst)],
        capture_output=True,
    )
    if done.returncode or not dst.exists() or dst.stat().st_size < 1000:
        raise ValueError("Không đọc được âm thanh trong tệp này.")


def full_speed():
    """Windows slows programs without a visible window, here by up to 4 times."""
    if sys.platform != "win32":
        return
    import ctypes as c

    class State(c.Structure):
        _fields_ = [(k, c.c_ulong) for k in ("version", "control", "state")]

    k = c.WinDLL("kernel32")
    k.GetCurrentProcess.restype = c.c_void_p
    k.SetProcessInformation.argtypes = [c.c_void_p, c.c_int, c.c_void_p, c.c_ulong]
    s = State(1, 1, 0)  # execution speed throttling: decided by us, and off
    k.SetProcessInformation(k.GetCurrentProcess(), 4, c.byref(s), c.sizeof(s))


def load(name):
    import torch

    full_speed()
    torch.set_num_threads(min(4, torch.get_num_threads()))
    try:
        if name == "v6":
            return recognizers.ChunkFormerV6()
        if name == "v4":
            return recognizers.load_v4()
    except (ImportError, OSError) as exc:
        raise ValueError(f"Không mở được {name.upper()}. Kiểm tra thư viện và tệp mô hình trên máy.") from exc
    raise ValueError("Mô hình không hợp lệ.")


def release():
    """Give spare GPU memory back between meetings. The model stays loaded."""
    import torch

    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def windows(x, low=15, high=28):
    """Cut long audio at its quietest moments, so no word is split."""
    n = SR // 100
    e = np.square(x[: len(x) // n * n].reshape(-1, n)).mean(1)
    if len(e) >= 25:
        e = np.convolve(e, np.ones(25) / 25, "same")
    a, out = 0, []
    while len(e) - a > high * 100:
        i, j = a + int(low * 100), a + int(high * 100)
        b = i + int(np.argmin(e[i:j]))
        out.append((a * n, b * n))
        a = b
    return out + [(a * n, len(x))]


def looping(items):
    """V4 can get stuck on one word ("mươi mươi mươi") and swallow what follows."""
    t = [w[2].lower().strip(".,?!") for w in items]
    for n in (1, 2, 3):
        run = 0
        for i in range(n, len(t)):
            run = run + 1 if t[i] == t[i - n] else 0
            if run >= 4 * n:
                return True
    return False


def once(model, x, temperature):
    out = model.transcribe(
        x,
        language="vi",
        temperature=temperature,
        fp16=next(model.encoder.conv1.parameters()).is_cuda,
        condition_on_previous_text=False,
        word_timestamps=True,
        verbose=None,
    )
    return [
        [float(w["start"]), float(w["end"]), w["word"].strip(), float(w["probability"])]
        for s in out["segments"]
        for w in s.get("words", [])
        if w["word"].strip()
    ]


def hear(model, pieces, again=True):
    """Second opinion from V4 on a few pieces at once: words without times."""
    import torch
    import whisper

    gpu = next(model.encoder.conv1.parameters()).is_cuda
    mel = torch.stack([
        whisper.log_mel_spectrogram(
            whisper.pad_or_trim(torch.from_numpy(x)), model.dims.n_mels, device=model.device
        )
        for x in pieces
    ])
    how = whisper.DecodingOptions(
        language="vi", temperature=0.0, fp16=gpu, without_timestamps=True
    )
    out = []
    for x, r in zip(pieces, whisper.decode(model, mel.half() if gpu else mel, how)):
        rows = [[0.0, 0.0, w, 1.0] for w in r.text.split()]
        if looping(rows):
            # Halves give it a fresh start. Still stuck: better no opinion at all.
            half = len(x) / SR / 2
            cut = windows(x, half * 0.7, half * 1.3)[0][1]
            parts = hear(model, [x[:cut], x[cut:]], False) if again and half > 3 else []
            rows = [w for p in parts for w in p] if all(parts) else []
        out.append(rows)
    return out


def words(model, x, depth=0):
    """Words of one window: start, end, text, confidence."""
    if len(x) < SR // 5 or not np.any(np.abs(x) > 1e-4):
        return []
    if isinstance(model, recognizers.ChunkFormerV6):
        return model.words(x)
    out = once(model, x, 0.0)
    if not looping(out):
        return out
    # A shorter piece gives the decoder a fresh start, and stays deterministic.
    if depth < 2 and len(x) > 6 * SR:
        mid = len(x) / SR / 2
        cut = windows(x, mid * 0.7, mid * 1.3)[0][1]
        left, right = x[:cut], x[cut:]
        return words(model, left, depth + 1) + [
            [a + cut / SR, b + cut / SR, w, p]
            for a, b, w, p in words(model, right, depth + 1)
        ]
    # Still stuck: keep one copy of the repeated word and mark it as unheard.
    keep = []
    for w in out:
        if keep and w[2].lower() == keep[-1][2].lower():
            keep[-1][1], keep[-1][3] = w[1], 0.0
        else:
            keep.append(w)
    return keep


def turns(x, speakers=0, progress=None):
    """Speaker turns. A known head count is more reliable than guessing it."""
    if str(DEPS) not in sys.path:
        sys.path.append(str(DEPS))
    import sherpa_onnx as sh

    full_speed()
    cfg = sh.OfflineSpeakerDiarizationConfig(
        segmentation=sh.OfflineSpeakerSegmentationModelConfig(
            pyannote=sh.OfflineSpeakerSegmentationPyannoteModelConfig(
                # Half the work of the default 0.1, same average error on 5 test talks.
                model=str(DIAR / "seg.onnx"),
                window_shift_ratio=0.2,
            ),
            num_threads=2,
        ),
        embedding=sh.SpeakerEmbeddingExtractorConfig(
            model=str(DIAR / "emb.onnx"), num_threads=6
        ),
        clustering=sh.FastClusteringConfig(num_clusters=speakers or -1, threshold=0.65),
        min_duration_on=0.2,
        min_duration_off=0.25,
    )

    def tick(done, total):
        if progress:
            progress(done / max(total, 1))
        return 0

    out = sh.OfflineSpeakerDiarization(cfg).process(x, callback=tick)
    return [
        [float(s.start), min(len(x) / SR, float(s.end)), int(s.speaker)]
        for s in out.sort_by_start_time()
    ]
