"""Local meeting web app. Audio and text never leave this computer.

Run: .cache/chunkformer/venv/Scripts/python.exe web/server.py
"""

import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import uuid
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

import minutes
import recognizers
import rewrite

DATA = Path(os.environ.get("BSR_WEB_DATA", HERE.parent / "runs/web"))
LIMIT = 4 * 1024**3
TEXT = {"title", "place", "chair", "secretary", "attendees"}
lock = threading.RLock()
meetings = {}
jobs = queue.Queue()
LEGACY = "v4"
CHECK = 4  # pieces V4 checks at once, 1.7 GB of GPU memory at the peak


def folder(mid):
    return DATA / mid


def save(m):
    path = folder(m["id"]) / "meeting.json"
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf8")
    for wait in (0.05, 0.2, 0.5, None):
        try:
            return tmp.replace(path)
        except PermissionError:  # a virus scanner can hold the file briefly
            if wait is None:
                raise
            time.sleep(wait)


def get(mid):
    if mid not in meetings:
        raise HTTPException(404, "Không tìm thấy cuộc họp.")
    return meetings[mid]


def ready(mid):
    m = get(mid)
    if m["status"] != "ready":
        raise HTTPException(409, "Cuộc họp chưa xử lý xong.")
    return m


def speaker_turns(m, wav, state):
    """Separate process, so speaker analysis runs beside the GPU work."""
    # One pipe, read line by line. A second, unread pipe fills up and hangs on
    # long meetings.
    code = (
        "import sys,json,soundfile as sf;sys.path.insert(0,sys.argv[1]);import engine;"
        "x,_=sf.read(sys.argv[2],dtype='float32');"
        "p=lambda v:print('P',v,flush=True);"
        "print('R',json.dumps(engine.turns(x,int(sys.argv[3]),p)),flush=True)"
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code, str(HERE), str(wav), str(m["speakers"])],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    state["proc"] = proc
    log = []
    for line in proc.stdout:
        if line.startswith("P "):
            state["turns"] = float(line[2:])
        elif line.startswith("R "):
            state["result"] = json.loads(line[2:])
        else:
            log.append(line)
    if proc.wait():
        state["error"] = "".join(log[-8:])


def transcribe(m, x, engine, use, state):
    """Words of the whole recording. Yields nothing new once the meeting is deleted."""
    first, *second = m["model"].split("+")
    pieces = engine.windows(x)
    share = 0.2 if second else 1.0  # V6 needs a small part of the total time
    heard = []

    def show(done):
        # Text appears as it is recognized, then improves during the second pass.
        m["partial"] = " ".join(w[2] for h in heard for w in h)
        m["progress"] = 0.9 * min(done, 0.4 + 0.6 * state["turns"])

    def placed(rows, n):
        at = pieces[n][0] / engine.SR
        return [[a + at, b + at, *rest] for a, b, *rest in rows]

    model = use(first)
    m["stage"] = "text"
    for n, (a, b) in enumerate(pieces):
        if m["id"] not in meetings:
            return []
        heard.append(placed(engine.words(model, x[a:b]), n))
        show(share * (n + 1) / len(pieces))
    done = 0
    if second and any(heard):
        m["stage"] = "check"
        try:
            model = use(second[0])
            while done < len(pieces):
                if m["id"] not in meetings:
                    return []
                part = pieces[done : done + CHECK]
                for other in engine.hear(model, [x[a:b] for a, b in part]):
                    heard[done] = rewrite.cross(heard[done], other)
                    done += 1
                show(share + (1 - share) * done / len(pieces))
        except (RuntimeError, ValueError):  # most likely too little GPU memory
            traceback.print_exc()
            m["notice"] = "Chưa đối chiếu được hết bằng V4. Phần còn lại đặt dấu câu theo khoảng nghỉ."
    if first == "v6":
        rest = rewrite.alone([w for h in heard[done:] for w in h])
        return [w for h in heard[:done] for w in h] + rest
    return [w for h in heard for w in h]


def process(m, engine, use):
    import soundfile as sf

    m["stage"], m["notice"] = "audio", ""
    wav = folder(m["id"]) / "audio.wav"
    engine.decode(folder(m["id"]) / "source", wav)
    x, _ = sf.read(wav, dtype="float32")
    m["duration"] = len(x) / engine.SR
    state = {"turns": 0.0}
    side = threading.Thread(target=speaker_turns, args=(m, wav, state), daemon=True)
    side.start()
    try:
        found = transcribe(m, x, engine, use, state)
        m["stage"] = "speakers"
        while side.is_alive():
            if m["id"] not in meetings:
                return
            m["progress"] = 0.9 * (0.4 + 0.6 * state["turns"])
            side.join(0.5)
    finally:
        if state.get("proc") and state["proc"].poll() is None:
            state["proc"].kill()
    if m["id"] not in meetings:
        return
    if "result" not in state:
        print("SPEAKERS FAILED", state.get("error"), flush=True)
        m["notice"] = (m["notice"] + " Không tách được người nói, hãy chọn lại từng đoạn.").strip()
    if not found:
        raise ValueError("Không nghe thấy lời nói nào trong bản ghi này.")
    with lock:
        m["blocks"] = rewrite.blocks(found, state.get("result", []), unpunctuated=m["model"] == "v6")
        if not m["blocks"]:
            raise ValueError("Không có lời chép để hiển thị. Hãy thử bản ghi rõ hơn.")
        m["names"] = {
            str(b["speaker"]): f"Người nói {b['speaker'] + 1}" for b in m["blocks"]
        }
        m.update(status="ready", progress=1.0, stage="", partial="")
        save(m)


def worker():
    loaded = {}

    def use(name):
        if name not in loaded:
            loaded[name] = engine.load(name)
        return loaded[name]

    try:  # open the default engine now, so the first meeting starts at once
        import engine

        options = models()
        if options and jobs.empty():
            use(options[0].split("+")[0])
    except Exception:
        traceback.print_exc()
    while True:
        mid = jobs.get()
        m = meetings.get(mid)
        if not m:
            continue
        try:
            m.update(status="working", stage="load", progress=0.0, partial="")
            import engine

            for name in set(loaded) - set(m["model"].split("+")):
                if name != "v6":  # V6 is small enough to stay
                    del loaded[name]
                    engine.release()
            process(m, engine, use)
            engine.release()
        except Exception as exc:
            traceback.print_exc()
            told = str(exc) if isinstance(exc, ValueError) else ""
            with lock:
                if mid in meetings:
                    m.update(status="failed", stage="")
                    m["error"] = told or "Xử lý bị lỗi. Bạn thử lại nhé."
                    save(m)


def start(m):
    m.update(status="queued", stage="", error="", progress=0.0)
    save(m)
    jobs.put(m["id"])


def restore():
    DATA.mkdir(parents=True, exist_ok=True)
    for path in sorted(DATA.glob("*/meeting.json")):
        try:
            m = json.loads(path.read_text(encoding="utf8"))
            m.setdefault("model", LEGACY)
            meetings[m["id"]] = m
        except (ValueError, KeyError):
            print("Skipped unreadable", path, flush=True)
            continue
        if m["status"] in ("queued", "working"):
            start(m)


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def guard(request: Request, call_next):
    # Other sites open in the same browser must not reach the recordings.
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).netloc != request.headers.get("host"):
        return JSONResponse({"detail": "Blocked origin"}, 403)
    reply = await call_next(request)
    reply.headers["Content-Security-Policy"] = (
        "default-src 'self'; media-src 'self' blob:; frame-ancestors 'none'"
    )
    reply.headers["X-Content-Type-Options"] = "nosniff"
    if not request.url.path.endswith("/audio"):
        reply.headers["Cache-Control"] = "no-store"
    return reply


app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


def clean(v, size=300):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", str(v or "")).strip()[:size]


@app.get("/api/models")
def models():
    return recognizers.available(include_base=LEGACY == "base")


@app.get("/api/meetings")
def index():
    keys = ("id", "title", "date", "status", "duration", "model")
    rows = sorted(meetings.values(), key=lambda m: m["date"], reverse=True)
    return [{k: m[k] for k in keys} for m in rows]


@app.post("/api/meetings")
async def create(request: Request):
    body = await request.json()
    try:
        speakers = int(body.get("speakers") or 0)
    except (TypeError, ValueError):
        raise HTTPException(400, "Số người nói không hợp lệ.")
    if not 0 <= speakers <= 20:
        raise HTTPException(400, "Số người nói từ 1 đến 20.")
    options = models()
    if not options:
        raise HTTPException(503, "Chưa cài mô hình nhận dạng.")
    name = body.get("model", options[0])
    if name not in options:
        raise HTTPException(400, "Mô hình đã chọn không có trên máy.")
    now = datetime.now()
    m = dict(id=uuid.uuid4().hex, status="receiving", stage="", progress=0.0)
    m.update(title=clean(body.get("title")) or f"Cuộc họp {now:%d/%m/%Y %H:%M}")
    m.update(model=name, date=now.isoformat(timespec="minutes"), speakers=speakers, duration=0)
    m.update(source=clean(body.get("source")), place="", chair="", secretary="")
    m.update(attendees="", names={}, blocks=[], error="", notice="", partial="")
    folder(m["id"]).mkdir(parents=True)
    with lock:
        meetings[m["id"]] = m
        save(m)
    return m


@app.get("/api/meetings/{mid}")
def read(mid: str):
    return get(mid)


@app.put("/api/meetings/{mid}/audio")
async def audio_part(mid: str, offset: int, request: Request):
    """Append one part. Recordings arrive while they are made, so a crash loses seconds."""
    m = get(mid)
    if m["status"] != "receiving":
        raise HTTPException(409, "Bản ghi đã khóa.")
    body = await request.body()
    path = folder(mid) / "source"
    size = path.stat().st_size if path.exists() else 0
    if offset + len(body) <= size:
        return {"size": size}  # a retry of a part that did arrive
    if offset != size:
        raise HTTPException(409, "Thiếu một phần bản ghi.")
    if size + len(body) > LIMIT:
        raise HTTPException(413, "Tệp lớn hơn 4 GB.")
    with path.open("ab") as f:
        f.write(body)
    return {"size": size + len(body)}


@app.post("/api/meetings/{mid}/start")
def begin(mid: str):
    with lock:
        m = get(mid)
        if m["status"] not in ("receiving", "failed"):
            raise HTTPException(409, "Cuộc họp đang được xử lý.")
        if not (folder(mid) / "source").exists():
            raise HTTPException(400, "Chưa có âm thanh.")
        start(m)
    return m


@app.patch("/api/meetings/{mid}")
async def change(mid: str, request: Request):
    body = await request.json()
    with lock:
        m = get(mid)
        for k in TEXT & body.keys():
            m[k] = clean(body[k])
        m["title"] = m["title"] or "Cuộc họp chưa đặt tên"
        if "date" in body:
            try:
                day = datetime.fromisoformat(body["date"]).replace(tzinfo=None)
            except (TypeError, ValueError):
                raise HTTPException(400, "Ngày giờ không hợp lệ.")
            m["date"] = day.isoformat(timespec="minutes")
        for k, v in (body.get("names") or {}).items():
            if k in m["names"]:
                m["names"][k] = clean(v, 80) or f"Người nói {int(k) + 1}"
        if body.get("add_speaker"):
            n = max(map(int, m["names"]), default=-1) + 1
            m["names"][str(n)] = f"Người nói {n + 1}"
        save(m)
    return m


@app.patch("/api/meetings/{mid}/blocks/{bid}")
async def change_block(mid: str, bid: int, request: Request):
    body = await request.json()
    with lock:
        m = ready(mid)
        b = next((b for b in m["blocks"] if b["id"] == bid), None)
        if not b:
            raise HTTPException(404, "Không tìm thấy đoạn này.")
        if "text" in body:
            text = clean(body["text"], 20000)
            b["tokens"] = rewrite.edit(b["tokens"], text, b["start"], b["end"])
        if "speaker" in body:
            if str(body["speaker"]) not in m["names"]:
                raise HTTPException(400, "Không có người nói này.")
            b["speaker"] = int(body["speaker"])
        if body.get("tag") in ("", "decision", "task"):
            b["tag"] = body["tag"]
        if "sure" in body:  # words the secretary listened to and confirmed
            for i in body["sure"]:
                if isinstance(i, int) and 0 <= i < len(b["tokens"]):
                    b["tokens"][i]["low"] = False
        save(m)
    return b


@app.get("/api/meetings/{mid}/audio")
def audio(mid: str):
    ready(mid)
    return FileResponse(folder(mid) / "audio.wav", media_type="audio/wav")


@app.get("/api/meetings/{mid}/docx")
def docx(mid: str):
    with lock:
        m = ready(mid)
        data = minutes.build(m)
    name = re.sub(r'[\\/:*?"<>|]+', "-", m["title"]) + ".docx"
    return Response(
        data,
        media_type="application/vnd.openxmlformats-officedocument"
        ".wordprocessingml.document",
        headers={
            "Content-Disposition": "attachment; filename=\"bien-ban.docx\"; "
            f"filename*=UTF-8''{quote(name)}"
        },
    )


@app.delete("/api/meetings/{mid}")
def delete(mid: str):
    with lock:
        get(mid)
        del meetings[mid]
    # Windows keeps an open file. A leftover folder has no meeting.json.
    (folder(mid) / "meeting.json").unlink(missing_ok=True)
    shutil.rmtree(folder(mid), ignore_errors=True)
    return {}


app.mount("/", StaticFiles(directory=HERE / "static", html=True))


def running(port):
    """A second start must not process the same meetings twice."""
    try:
        with urlopen(f"http://127.0.0.1:{port}/api/meetings", timeout=2) as r:
            return isinstance(json.load(r), list)
    except (OSError, ValueError):
        return False


if __name__ == "__main__":
    import uvicorn

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8790)
    p.add_argument("--open", action="store_true", help="Open the browser")
    args = p.parse_args()
    if running(args.port):
        print("Chương trình đã mở sẵn.")
        if args.open:
            webbrowser.open(f"http://localhost:{args.port}")
        sys.exit()
    restore()
    threading.Thread(target=worker, daemon=True).start()
    if args.open:
        url = f"http://localhost:{args.port}"
        threading.Timer(1.5, webbrowser.open, [url]).start()
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
