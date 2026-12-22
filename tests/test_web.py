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


def test_second_engine():
    first = say("áp suất hai mươi lăm bar anh nam không mở van rồi báo tổ")
    second = say("Áp suất 25 bar. Anh Nam đóng van, rồi báo tổ.")
    out = R.cross(first, second)
    # The first engine's words stay. Punctuation and capitals come from the second.
    assert [R.bare(w[2]) for w in out] == [w[2] for w in first]
    assert " ".join(w[2] for w in out) == (
        "áp suất hai mươi lăm bar. anh Nam không mở van, rồi báo tổ."
    )
    # Digits and spoken numbers agree. A lost "không" does not go unnoticed.
    assert [w[2] for w in out if w[3] == 0] == ["không", "mở"]
    assert [w[4] for w in out if len(w) > 4] == ["đóng", ""]
    z = R.tidy(out)
    assert [t["t"] for t in z if t["low"]] == ["không", "mở"]
    assert [t["alt"] for t in z if "alt" in t] == ["đóng", ""]
    # The other way round: only the second engine heard the negation.
    out = R.cross(say("ta mở van"), say("Ta không mở van."))
    assert out[0][3:] == [0.0, "ta không"]
    assert R.cross(first, []) == first and R.cross([], second) == []
    # Fifteen and ten years are different claims.
    assert R.cross(say("mười năm rồi"), say("15 rồi"))[1][3] == 0


def test_first_engine_alone():
    rows = say("máy đã chạy tổ một báo cáo", 0.8)
    for w in rows[3:]:
        w[0], w[1] = w[0] + 1, w[1] + 1
    out = R.alone(rows)
    assert out[2][2] == "chạy." and all(w[3] == 0 for w in out)
    b = R.blocks(out, [[0, 9, 0]], unpunctuated=True)
    assert len(b) == 1 and " ".join(z["t"] for z in b[0]["tokens"]) == (
        "Máy đã chạy. Tổ một báo cáo."
    )


def test_blocks_by_speaker():
    w = say("Chào anh. Máy bơm rung mạnh. Vâng để tôi xem.")
    b = R.blocks(w, [[0, 1.65, 7], [1.7, 3, 2]])
    assert [x["speaker"] for x in b] == [0, 1]
    assert b[1]["tokens"][0]["t"] == "Vâng"
    assert R.blocks(w, [])[0]["speaker"] == 0
    # The first word of a new speaker often comes early, before a short pause.
    b = R.blocks(
        [[0, 1, "Xong.", 1], [1.1, 1.3, "Khi", 1], [2.1, 2.5, "có", 1], [2.5, 3, "điện", 1]],
        [[0, 1.6, 0], [1.7, 3, 1]],
    )
    assert [z["t"] for z in b[1]["tokens"]] == ["Khi", "có", "điện."]
    # Two people at once: every word there needs a second listen.
    b = R.blocks(w, [[0, 3, 1], [0, 3, 2]])
    assert all(z["low"] for x in b for z in x["tokens"])


def test_loop_and_windows():
    import numpy as np
    from engine import looping, windows

    assert looping(say("tám trăm hai " + "mươi " * 8))
    assert not looping(say("rất rất là lớn rồi lại nhỏ"))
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


def test_second_pass_failure_keeps_the_text(monkeypatch):
    import numpy as np
    import server

    class Engine:
        SR = 16000
        calls = 0
        windows = staticmethod(lambda x: [(i * 16000, (i + 1) * 16000) for i in range(6)])
        words = staticmethod(lambda model, x: [[0.1, 0.3, "máy", 1.0], [0.3, 0.4, "chạy", 0.8]])

        @classmethod
        def hear(cls, model, parts):
            cls.calls += 1
            if cls.calls > 1:
                raise RuntimeError("CUDA out of memory")
            return [say("Máy chạy.")] * len(parts)

    m = dict(id="a", model="v6+v4", notice="")
    monkeypatch.setitem(server.meetings, "a", m)
    out = server.transcribe(m, np.zeros(96000), Engine, lambda name: name, {"turns": 1.0})
    assert len(out) == 12 and "V4" in m["notice"]
    assert out[1][2] == "chạy." and out[1][3] == 0.8  # checked by both engines
    assert out[8][2:] == ["máy", 1.0] and out[9][2:] == ["chạy.", 0.0]  # V6 alone
    assert [w[0] for w in out] == sorted(w[0] for w in out)
    server.meetings.pop("a")
    assert server.transcribe(m, np.zeros(96000), Engine, lambda name: name, {"turns": 1.0}) == []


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
