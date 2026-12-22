"""Turn recognized words into readable minutes without inventing content.

Only four things change: hesitations and stutters go, spoken numbers become
digits, sentences get capitals and full stops, and speech is split at pauses or punctuation.
Every token keeps its place in the recording, so each word can be replayed.
"""

import re
from difflib import SequenceMatcher

UNSURE = 0.7  # Review cue only, not a calibrated quality score for Whisper base.
FILLERS = set("ờm ưm hừm".split())
STUTTER = set(
    "tôi là thì mà cái của và các những em anh chị chúng ta để trong với nó ở cho"
    " này đó bị như tại vì nên rồi sẽ đã đang có được một".split()
)
DIGIT = dict(không=0, một=1, hai=2, ba=3, bốn=4, năm=5, sáu=6, bảy=7, bẩy=7, tám=8)
DIGIT["chín"] = 9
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
        if i < len(w) and w[i] in LAST and w[i] not in ("mốt", "tư", "không"):
            n, i = n + LAST[w[i]], i + 1
        return n, i, True
    if i + 1 < len(w) and DIGIT.get(w[i]):
        if w[i + 1] in ("mươi", "mười", "chục"):
            ten = w[i + 1] != "chục"
            n, i = n + DIGIT[w[i]] * 10, i + 2
            if ten and i < len(w) and w[i] in LAST and w[i] != "không":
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
    """[start, end, word, confidence] rows to display tokens."""
    items = []
    for a, b, t, p in raw:
        word = bare(t)
        if not word:
            continue
        if word in FILLERS and len(raw) > 1 and not t.endswith("?"):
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


def blocks(words):
    """Keep the ASR output for comparison. A reviewer assigns speakers."""
    phrases = []
    for word in words:
        if (not phrases or word[0] - phrases[-1][-1][1] > 0.5
                or tail(phrases[-1][-1][2]) or len(phrases[-1]) >= 36):
            phrases.append([])
        phrases[-1].append(word)
    out = []
    for raw in phrases:
        tokens = tidy(raw)
        if tokens:
            out.append(dict(id=len(out), start=raw[0][0], end=raw[-1][1],
                            raw=raw, tokens=tokens, speaker=0, tag="", checked=False))
    return out
