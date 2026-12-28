"""Patram reads each value several times in different ways. When most readings agree on another answer than the first one, take theirs."""
import re
from rapidfuzz import fuzz
from .decide import one_of, pick
from .normalize import amount, is_empty, iso_date, text
from .signals import PLAIN, _words, agree, page_lines, printed

def beside_name(f, t):
    """What the copied page shows on the line that carries this name, when it is one clear value."""
    key = [w for w in _words(f["label"]) if w not in PLAIN]; got = []
    for n, rest, l in page_lines(t):
        w = [z for z in _words(n) if z not in PLAIN]; cells = [c for c in rest if re.search(r"\w", c)]
        if key and w and len(cells) == 1 and fuzz.token_sort_ratio(" ".join(key), " ".join(w)) >= 90: got.append(cells[0])
    if len(got) != 1: return None
    v = got[0]; return v if f["kind"] == "text" or (f["kind"] == "amount" and amount(v) is not None) or (f["kind"] == "date" and iso_date(v)) else None

def readings(r, f, F):
    """[(which reading, value)] with empty ones left out."""
    k = f["key"]; out = [("first", one_of(pick(r["extract"]["text"], F).get(k, (0, None))[1]))]
    a = r["ask"].get(k, {}).get("text", "").strip(); out.append(("alone", None if re.search(r"don.?t know", a, re.I) else a))
    if r.get("look2"): out.append(("sharper copy", one_of(pick(r["look2"]["text"], F).get(k, (0, None))[1])))
    if r.get("page") and not r["page"].get("cut"): out.append(("whole page", beside_name(f, r["page"]["text"])))
    out = [(n, str(v)) for n, v in out if not is_empty(v)]
    if f["kind"] == "amount" and a: out = [(n, printed(v, a)) for n, v in out]
    return out

def vote(r, f, F):
    """(value, votes for it, votes in all, True when it replaced the first reading)."""
    R = readings(r, f, F)
    if not R: return None, 0, 0, False
    first = R[0][1] if R[0][0] == "first" else None; n = [sum(agree(f["kind"], v, w) for _, w in R) for _, v in R]; best = max(n); i = n.index(best)
    if first is None and best < 2: return None, 0, len(R), False         # one lone reading of something the others call blank: do not guess
    if first is not None and (n[0] == best or best < 2): i = 0
    return R[i][1], n[i], len(R), first is not None and i != 0 and not agree(f["kind"], R[i][1], first)
