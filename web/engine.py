"""Local audio processing and CPU speaker diarization."""

import subprocess
import sys
from pathlib import Path

import numpy as np

import recognizers


ROOT = Path(__file__).resolve().parents[1]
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


def load():
    full_speed()
    return recognizers.load()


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


def words(model, x):
    """Recognize one window, skipping silence and very short audio."""
    if len(x) < SR // 5 or not np.any(np.abs(x) > 1e-4):
        return []
    return model.words(x)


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
