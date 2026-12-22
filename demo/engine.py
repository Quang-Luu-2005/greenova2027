"""Local Vietnamese transcription with Whisper or ChunkFormer V6."""

import subprocess
import numpy as np

import recognizers

try:
    from imageio_ffmpeg import get_ffmpeg_exe
except ImportError:
    def get_ffmpeg_exe():
        return "ffmpeg"

SR = 16000
# Real recording containers only. Playlists could make ffmpeg open other files.
FORMATS = "matroska,webm,mov,mp4,m4a,mp3,wav,ogg,flac,aac,asf,amr,avi,aiff,caf,w64"


def decode(src, dst):
    """Any recording to 16 kHz mono WAV."""
    done = subprocess.run(
        [get_ffmpeg_exe(), "-nostdin", "-v", "error", "-y", "-protocol_whitelist", "file"]
        + ["-format_whitelist", FORMATS, "-i", str(src), "-vn", "-ac", "1"]
        + ["-ar", str(SR), "-c:a", "pcm_s16le", str(dst)],
        capture_output=True,
    )
    if done.returncode or not dst.exists() or dst.stat().st_size < 1000:
        raise ValueError("Không đọc được âm thanh trong tệp này.")


def load_base():
    import torch
    import whisper

    try:
        return whisper.load_model("base").eval()
    except (OSError, RuntimeError) as exc:
        raise ValueError("Không mở được Whisper base. Kiểm tra kết nối khi tải lần đầu và dung lượng trống.") from exc


def load(name):
    import torch

    torch.set_num_threads(min(4, torch.get_num_threads()))
    try:
        if name == "v6":
            return recognizers.ChunkFormerV6()
        if name == "v4":
            return recognizers.load_v4()
        if name == "base":
            return load_base()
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
    """Detect repetitive decoding before retrying shorter windows."""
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
    # Preserve repeated speech for human review.
    return [[a, b, text, 0.0] for a, b, text, _ in out]
