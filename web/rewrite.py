"""Turn recognized words into readable minutes without inventing content.

Only four things change: hesitations and stutters go, spoken numbers become
digits, sentences get capitals and full stops, and speech is grouped by speaker.
Every token keeps its place in the recording, so each word can be replayed.
"""

import re
from difflib import SequenceMatcher

UNSURE = 0.9  # Existing single-pass warning threshold.
FILLERS = set("ờ ờm ừm ưm ơ hừm hử ẹ à".split())
STUTTER = set(
    "tôi là thì mà cái của và các những em anh chị chúng ta để trong với nó ở cho"
    " này đó bị như tại vì nên rồi sẽ đã đang có được một".split()
)
DIGIT = dict(không=0, một=1, hai=2, ba=3, bốn=4, năm=5, sáu=6, bảy=7, bẩy=7, tám=8)
DIGIT["chín"] = 9
# After a ten, five is "lăm". "mười năm" means ten years, so it is left alone.
LAST = dict(DIGIT, mốt=1, tư=4, lăm=5, nhăm=5)  # only valid after a ten
ONLY_LAST = {"mốt", "tư", "lăm", "nhăm"}
SCALE = {"tỷ": 10**9, "tỉ": 10**9, "triệu": 10**6, "nghìn": 1000, "ngàn": 1000}
# Words worth a second listen. "độ" or "giờ" alone are everyday words, so not here.
FIGURES = set(
    "mươi chục trăm nghìn ngàn triệu tỷ tỉ phẩy bar psi kg kpa mpa ppm kw mw".split()
)
END = ".?!…"


def bare(t):
    return t.lower().strip(".,?!…:;\"'()“”")


def tail(t):
    return re.search(r"[.,?!…:;]*$", t).group()


def small(w, i):
    """0 to 999 from w[i]. Returns (value, next, has_tens_or_more) or None."""
    n, start = 0, i
    if i + 1 < len(w) and w[i] in DIGIT and w[i + 1] == "trăm":
        n, i = DIGIT[w[i]] * 100, i + 2
        if i + 1 < len(w) and w[i] in ("lẻ", "linh") and w[i + 1] in LAST:
            return n + LAST[w[i + 1]], i + 2, True
    if i < len(w) and w[i] == "mười":
        n, i = n + 10, i + 1
        if i < len(w) and w[i] in LAST and w[i] not in ("mốt", "tư", "không", "năm"):
            n, i = n + LAST[w[i]], i + 1
        return n, i, True
    if i + 1 < len(w) and DIGIT.get(w[i]):
        if w[i + 1] in ("mươi", "mười", "chục"):
            ten = w[i + 1] != "chục"
            n, i = n + DIGIT[w[i]] * 10, i + 2
            if ten and i < len(w) and w[i] in LAST and w[i] not in ("không", "năm"):
                n, i = n + LAST[w[i]], i + 1
            return n, i, True
        if w[i + 1] in ONLY_LAST:  # "hai lăm" is 25
            return n + DIGIT[w[i]] * 10 + LAST[w[i + 1]], i + 2, True
    if i > start:
        return n, i, True
    return (DIGIT[w[i]], i + 1, False) if i < len(w) and w[i] in DIGIT else None


def number(w, i):
    """A complete spoken number at w[i] as (text, next), or None when unclear."""
    first, total, limit, big = i, 0, 10**12, False
    last = 1
    while part := small(w, i):
        n, j, tens = part
        scale = SCALE.get(w[j]) if j < len(w) else None
        if scale:
            if scale >= limit:
                return None
            total, limit, i, big, last = total + n * scale, scale, j + 1, True, scale
            continue
        if big and not tens:
            return None  # "hai triệu ba" can mean 2.3 million
        total, i, big, last = total + n, j, big or tens, 1
        break
    if i == first:
        return None
    after = w[i] if i < len(w) else ""
    if after == "phẩy":
        part = small(w, i + 1)
        if not part or total % 1000 == 0 and total:
            return None
        zero = "0" if w[i + 1] == "không" else ""
        if zero:
            part = small(w, i + 2) or (0, i + 2, False)
        text, i, big = f"{total},{zero}{part[0] or ''}", part[1], True
        after = w[i] if i < len(w) else ""
    elif last >= 10**6 and total % last == 0:
        text = f"{total // last:,}".replace(",", ".") + (
            " tỷ" if last == 10**9 else " triệu"
        )
    else:
        text = f"{total:,}".replace(",", ".")
    if after == "phần" and i + 1 < len(w) and w[i + 1] == "trăm":
        return text + "%", i + 2
    if not big or after in LAST or after in ("rưỡi", "mươi", "trăm") or after in SCALE:
        return None
    year = first and w[first - 1] == "năm" and 1900 <= total <= 2100
    if first and w[first - 1] in DIGIT and not year:
        return None  # "hai ba mươi người" is a range
    return (str(total) if year else text), i


def is_key(t):
    t = bare(t)
    return bool(re.search(r"\d", t) or t in FIGURES)


def capital(t):
    k = next((i for i, c in enumerate(t) if c.isalnum()), None)
    return t if k is None else t[:k] + t[k].upper() + t[k + 1 :]


def tidy(raw):
    """[start, end, word, confidence] rows to tokens."""
    items = []
    for index, (a, b, t, p) in enumerate(raw):
        word = bare(t)
        if not word:
            continue
        correction = word == "à" and index + 1 < len(raw) and bare(raw[index + 1][2]) == "không"
        if word in FILLERS and not correction and not t.endswith("?"):
            if items and tail(t)[:1] in tuple(END) and not tail(items[-1]["t"]):
                items[-1]["t"] += tail(t)
            continue
        # Stutters: a repeated function word, or a repeated pair of words.
        if items and word in STUTTER and bare(items[-1]["t"]) == word:
            items[-1].update(t=items[-1]["t"].rstrip(".,…") + tail(t), e=b)
            continue
        items.append(dict(t=t, s=a, e=b, low=p < UNSURE))
        if len(items) >= 4:
            x = [bare(z["t"]) for z in items[-4:]]
            if x[:2] == x[2:] and x[0] in STUTTER and not {*x} & {*DIGIT, *SCALE}:
                items[-4]["e"], items[-3]["e"] = items[-2]["e"], items[-1]["e"]
                items[-3]["t"] = items[-1]["t"]
                del items[-2:]
    out, i = [], 0
    while i < len(items):
        # A number never runs across punctuation.
        stop = i
        while stop < len(items) - 1 and not tail(items[stop]["t"]):
            stop += 1
        lead = 1 if i and not tail(items[i - 1]["t"]) else 0
        w = [bare(z["t"]) for z in items[i - lead : stop + 1]]
        found = number(w, lead)
        if found:
            j = i - lead + found[1]
            part = items[i:j]
            out.append(
                dict(
                    t=found[0] + tail(part[-1]["t"]),
                    s=part[0]["s"],
                    e=part[-1]["e"],
                    low=any(z["low"] for z in part),
                    src=" ".join(bare(z["t"]) for z in part),
                )
            )
            i = j
        else:
            out.append(items[i])
            i += 1
    return finish(out)


def finish(tokens):
    for i, z in enumerate(tokens):
        z["key"] = is_key(z["t"])
        if i == 0 or tail(tokens[i - 1]["t"])[-1:] in tuple(END):
            z["t"] = capital(z["t"])
    if tokens and tail(tokens[-1]["t"])[-1:] not in tuple(END):
        tokens[-1]["t"] = tokens[-1]["t"].rstrip(",;:") + "."
    return tokens


OPEN_ENDED = set(  # a sentence does not stop on these
    "là và cái các những của thì mà với cho để như ở từ bị sẽ đã đang rất cũng nếu"
    " khi do vì tại hoặc nhưng nên".split()
)


def punctuate(rows, long=0.6):
    """Insert full stops at pauses without changing the model's scores."""
    out = [list(w) for w in rows]
    for w, after in zip(out, out[1:]):
        if after[0] - w[1] >= long and not tail(w[2]) and bare(w[2]) not in OPEN_ENDED:
            w[2] += "."
    return out


def edit(tokens, text, start, end):
    """Apply a typed correction. Unchanged words keep their time and warning."""
    new = text.split()
    old = [z["t"] for z in tokens]
    out = []
    for tag, a, b, c, d in SequenceMatcher(None, old, new, False).get_opcodes():
        if tag == "equal":
            out += tokens[a:b]
            continue
        s = tokens[a]["s"] if a < len(tokens) else end
        e = tokens[b - 1]["e"] if b > a else s
        out += [dict(t=t, s=s, e=e, low=False, key=is_key(t)) for t in new[c:d]]
    return out


def speaker_at(turns, t):
    near = min(turns, key=lambda q: max(q[0] - t, t - q[1], 0), default=None)
    return near[2] if near else 0


def overlaps(turns):
    t = sorted(turns)
    out = []
    for i, (a, b, s) in enumerate(t):
        for c, d, u in t[i + 1 :]:
            if c >= b:
                break
            if s != u and min(b, d) - c >= 0.3:
                out.append((c, min(b, d)))
    return out


def blocks(words, turns, longest=90):
    """Group words into paragraphs by speaker."""
    mixed = overlaps(turns)
    rows = []
    for a, b, t, p in words:
        who = speaker_at(turns, (a + b) / 2)
        if any(a < end and b > start for start, end in mixed):
            p = 0.0
        last = rows[-1] if rows else None
        full = last and len(last["raw"]) >= longest and tail(last["raw"][-1][2])[-1:] in tuple(END)
        if not last or last["speaker"] != who or full:
            rows.append(dict(speaker=who, raw=[]))
        rows[-1]["raw"].append([a, b, t, p])

    out = []
    for r in rows:
        tokens = tidy(r["raw"])
        if not tokens:
            tokens = [dict(t=t, s=a, e=b, low=True, key=is_key(t)) for a, b, t, *_ in r["raw"]]
        if tokens:
            r.update(id=len(out), start=r["raw"][0][0], end=r["raw"][-1][1])
            out.append(dict(r, tokens=tokens, tag="", checked=False))
    # Number people in the order they first speak.
    order = {}
    for r in out:
        r["speaker"] = order.setdefault(r["speaker"], len(order))
    return out
