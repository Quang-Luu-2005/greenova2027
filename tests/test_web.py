import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
import rewrite as R


def say(text, p=0.9):
    return [[i * 0.3, i * 0.3 + 0.25, w, p] for i, w in enumerate(text.split())]


def show(text):
    return " ".join(z["t"] for z in R.tidy(say(text)))


def test_numbers():
    for spoken, written in {
        "áp suất hai mươi lăm bar": "Áp suất 25 bar.",
        "giá ba mươi ngàn một ký": "Giá ba mươi ngàn một ký.",
        "khoảng tám trăm hai lăm héc ta": "Khoảng 825 héc ta.",
        "đạt một trăm năm chục triệu đồng": "Đạt 150 triệu đồng.",
        "tăng hai phẩy năm phần trăm": "Tăng 2,5%.",
        "tăng ba phần trăm": "Tăng 3%.",
        "năm hai nghìn không trăm hai mươi sáu": "Năm 2026.",
        "chi hai nghìn không trăm hai mươi sáu đồng": "Chi 2.026 đồng.",
        "một trăm lẻ năm người": "105 người.",
        "mười giờ ba mươi": "10 giờ 30.",
        "mười năm trước": "Mười năm trước.",
        "sau hai mươi năm nữa": "Sau hai mươi năm nữa.",
        # Unclear or ordinary speech stays exactly as spoken.
        "một cái bơm": "Một cái bơm.",
        "hai ba mươi người": "Hai ba mươi người.",
        "hai triệu rưỡi": "Hai triệu rưỡi.",
        "hai triệu ba": "Hai triệu ba.",
        "một trăm hai": "Một trăm hai.",
        "số không chín một ba": "Số không chín một ba.",
        "không phẩy không năm": "0,05.",
        "có hai, mươi người": "Có hai, mươi người.",
    }.items():
        assert show(spoken) == written, (spoken, show(spoken))


def test_cleanup_keeps_meaning():
    assert show("Ờ, tôi tôi nghĩ là là không nên mở van") == (
        "Tôi nghĩ là không nên mở van."
    )
    assert show("chúng ta chúng ta chưa làm") == "Chúng ta chưa làm."
    assert show("việc này luôn luôn đúng") == "Việc này luôn luôn đúng."
    assert show("không không được mở") == "Không không được mở."
    assert show("Xong rồi à?") == "Xong rồi à?"


def test_edit_keeps_time_and_flags():
    t = R.tidy(say("bơm hoàng hải đang rung", 0.5))
    new = R.edit(t, "Bơm Quảng Ngãi đang rung.", 0, 2)
    assert [z["low"] for z in new] == [True, False, False, True, True]
    assert new[3]["s"] == t[3]["s"] and new[1]["s"] == t[1]["s"]
    assert R.edit(t, "", 0, 2) == []


def test_short_replies_and_corrections():
    assert show("ừ") == "Ừ."
    assert show("ngày 15 à không ngày 16") == "Ngày 15 à không ngày 16."
    b = R.blocks(say("xong chưa ừ"), [[0, 0.59, 0], [0.6, 1, 1]])
    assert [x["speaker"] for x in b] == [0, 1]
    assert b[1]["tokens"][0]["t"] == "Ừ."


def test_pauses_and_confidence():
    rows = say("máy đã chạy tổ một báo cáo", 0.8)
    for w in rows[3:]:
        w[0], w[1] = w[0] + 1, w[1] + 1
    out = R.punctuate(rows)
    assert out[2][2] == "chạy." and all(w[3] == 0.8 for w in out)
    b = R.blocks(out, [[0, 9, 0]])
    assert all(z["low"] for z in b[0]["tokens"])
    assert len(b) == 1 and " ".join(z["t"] for z in b[0]["tokens"]) == (
        "Máy đã chạy. Tổ một báo cáo."
    )


def test_blocks_by_speaker():
    w = say("Chào anh. Máy bơm rung mạnh. Vâng để tôi xem.")
    b = R.blocks(w, [[0, 1.65, 7], [1.7, 3, 2]])
    assert [x["speaker"] for x in b] == [0, 1]
    assert b[1]["tokens"][0]["t"] == "Vâng"
    assert R.blocks(w, [])[0]["speaker"] == 0
    # Preserve the start of a turn even without punctuation.
    b = R.blocks(
        [[0, 1, "Xong", 1], [1.1, 1.3, "Khi", 1], [2.1, 2.5, "có", 1], [2.5, 3, "điện", 1]],
        [[0, 1, 0], [1.1, 3, 1]],
    )
    assert [z["t"] for z in b[1]["tokens"]] == ["Khi", "có", "điện."]
    # Two people at once: every word there needs a second listen.
    b = R.blocks(w, [[0, 3, 1], [0, 3, 2]])
    assert all(z["low"] for x in b for z in x["tokens"])


def test_windows_and_silence():
    import numpy as np
    from engine import words, windows

    assert words(None, np.zeros(16000)) == []
    x = np.random.default_rng(0).normal(0, 0.1, 16000 * 70).astype("float32")
    x[16000 * 20 : 16000 * 21] = 0
    cut = windows(x)
    assert cut[0][0] == 0 and cut[-1][1] == len(x)
    assert all(a[1] == b[0] for a, b in zip(cut, cut[1:]))
    assert 20 <= cut[0][1] / 16000 <= 21
    assert max(b - a for a, b in cut) <= 28 * 16000


def test_word_file():
    import io
    from docx import Document
    from minutes import build

    b = R.blocks(say("Đóng van trước. Rồi báo tôi."), [[0, 1, 0], [1, 3, 1]])
    b[0]["tag"] = "task"
    b[1]["tokens"][0]["low"] = True
    m = dict(title="Họp <ca> & kíp", date="2026-12-22T09:30", blocks=b)
    m.update(names={"0": "Anh Nam", "1": "Chị Hoa"}, place="Phòng 2")
    doc = Document(io.BytesIO(build(m)))
    text = "\n".join(p.text for p in doc.paragraphs)
    for want in ("Họp <ca> & kíp", "Anh Nam: Đóng van trước.", "Chị Hoa: Rồi báo tôi."):
        assert want in text, text
    assert "Còn 1 chỗ" in text and "VIỆC CẦN LÀM" in text and "KẾT LUẬN" not in text
    marked = [r.text for p in doc.paragraphs for r in p.runs if r.font.highlight_color]
    assert marked == ["Rồi"]


def test_single_pass_and_timestamps(monkeypatch):
    import numpy as np
    import engine
    import server

    class Core:
        calls = 0

        def words(self, x):
            self.calls += 1
            return [[0.1, 0.3, "máy", 1.0], [0.3, 0.4, "chạy", 0.8]]

    monkeypatch.setattr(engine, "windows", lambda x: [(i * 16000, (i + 1) * 16000) for i in range(6)])
    m = dict(id="a")
    monkeypatch.setattr(server, "meetings", {"a": m})
    model, x = Core(), np.ones(96000)
    out = server.transcribe(m, x, engine, model, {"turns": 1.0})
    assert model.calls == 6 and len(out) == 12
    assert out[1] == [0.3, 0.4, "chạy.", 0.8]
    assert out[-1] == [5.3, 5.4, "chạy", 0.8]
    assert m["progress"] == 0.9
    server.meetings.pop("a")
    assert server.transcribe(m, x, engine, model, {"turns": 1.0}) == []
    assert model.calls == 6


def test_worker_reuses_one_core(monkeypatch):
    import engine
    import server

    jobs = iter(["a", "b"])
    loads, processed = [], []

    class Jobs:
        def empty(self):
            return False

        def get(self):
            return next(jobs)

    monkeypatch.setattr(server, "jobs", Jobs())
    monkeypatch.setattr(server, "meetings", {mid: {"id": mid} for mid in ("a", "b")})
    monkeypatch.setattr(engine, "load", lambda: loads.append(object()) or loads[-1])
    monkeypatch.setattr(server.recognizers, "release", lambda: None)
    monkeypatch.setattr(server, "process", lambda m, e, core: processed.append((m["id"], core)))
    try:
        server.worker()
    except StopIteration:
        pass
    assert len(loads) == 1
    assert processed == [("a", loads[0]), ("b", loads[0])]


def test_api_core_is_not_selectable(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import server

    monkeypatch.setattr(server, "DATA", tmp_path)
    monkeypatch.setattr(server, "meetings", {})
    monkeypatch.setattr(server.recognizers, "MODEL_DIR", tmp_path)
    with TestClient(server.app, base_url="http://localhost") as client:
        assert client.get("/api/status").json()["error"]
        assert client.post("/api/meetings", json={}).status_code == 503
        monkeypatch.setattr(server.recognizers, "setup_error", lambda: "")
        assert client.get("/api/status").json() == {"error": ""}
        assert client.get("/api/models").status_code == 404
        for name in ("v4", "v6+v4", "base"):
            assert client.post("/api/meetings", json={"model": name}).status_code == 400
        response = client.post("/api/meetings", json={"speakers": 3})
        assert response.status_code == 200 and response.json()["speakers"] == 3
        assert len(server.meetings) == 1


def test_restore_preserves_finished_meetings_and_upgrades_jobs(tmp_path, monkeypatch):
    import queue
    import server

    monkeypatch.setattr(server, "DATA", tmp_path)
    monkeypatch.setattr(server, "meetings", {})
    monkeypatch.setattr(server, "jobs", queue.Queue())
    monkeypatch.setattr(server.recognizers, "VERSION", "next")
    ready = dict(id="a", status="ready", title="Họp", date="2026-12-22", duration=1,
                 model="v6+v4", blocks=R.blocks(say("đã sửa"), []), names={"0": "A"})
    ready["blocks"][0]["tokens"][0]["alt"] = "cũ"
    for m in (ready, dict(id="b", status="working", model="v4", partial="cũ")):
        server.folder(m["id"]).mkdir()
        server.save(m)
    server.restore()
    assert server.get("a") == ready
    assert server.docx("a").body.startswith(b"PK")
    assert server.jobs.get_nowait() == "b" and server.jobs.empty()
    assert server.get("b")["model"] == "next"
    assert server.get("b")["partial"] == ""


def test_speaker_analysis_is_independent(tmp_path, monkeypatch):
    import numpy as np
    import soundfile as sf
    import engine
    import server

    class Core:
        def words(self, x):
            return say("xong chưa ừ")

    def speakers(m, wav, state):
        if m["id"] == "ok":
            state["result"] = [[0, 0.59, 0], [0.6, 1, 1]]
        else:
            state["error"] = "missing speaker models"

    monkeypatch.setattr(server, "DATA", tmp_path)
    monkeypatch.setattr(server, "meetings", {})
    monkeypatch.setattr(server, "speaker_turns", speakers)
    monkeypatch.setattr(engine, "decode", lambda src, dst: sf.write(dst, np.ones(16000), 16000))
    model = Core()
    for mid in ("ok", "failed"):
        server.folder(mid).mkdir()
        m = server.meetings[mid] = dict(id=mid)
        server.process(m, engine, model)
        assert m["status"] == "ready"
        assert [z["t"].lower().strip(".") for b in m["blocks"] for z in b["tokens"]] == [
            "xong", "chưa", "ừ"
        ]
    assert len(server.meetings["ok"]["names"]) == 2
    assert "Không tách được" in server.meetings["failed"]["notice"]


def test_long_speaker_list_does_not_hang(tmp_path, monkeypatch):
    # A long meeting returns far more text than one Windows pipe can hold.
    import threading

    import numpy as np
    import server
    import soundfile as sf

    (tmp_path / "engine.py").write_text(
        "import sys\n"
        "def turns(x, n, p):\n"
        "    p(1.0)\n"
        "    print('noise ' * 9000, file=sys.stderr)\n"
        "    return [[i, i + 1, 0] for i in range(20000)]\n"
    )
    monkeypatch.setattr(server, "HERE", tmp_path)
    sf.write(tmp_path / "a.wav", np.zeros(1600), 16000)
    state = {}
    args = ({"speakers": 0}, tmp_path / "a.wav", state)
    t = threading.Thread(target=server.speaker_turns, args=args, daemon=True)
    t.start()
    t.join(30)
    if t.is_alive():
        state["proc"].kill()
    assert len(state.get("result", [])) == 20000, state


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_") and not f.__code__.co_argcount:
            f()
            print("ok", name)
