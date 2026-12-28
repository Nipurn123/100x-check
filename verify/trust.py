"""Version 6 of the decision: how much to trust one value. A small forest of short trees, learned on practice pages (eval/learn6.py), saved as plain numbers.
The 35 clues of signals.py, plus what the readings look like side by side."""
import math, re
from rapidfuzz import fuzz
from .normalize import text
from .vote import readings
from .signals import _words, page_lines
from .normalize import amount

MORE = ["looks", "looks_same", "share_same", "least_alike", "a_fuller_one", "no_second_name", "is_name", "is_address", "length", "digits", "stop", "first_alone", "tax_lines", "is_tax", "other_script", "same_value_elsewhere", "beside", "biggest", "short_label"]

def plain(s):
    """Letters and digits only, without the registration number that shops print behind their name."""
    return re.sub(r"\(?\b\d{4,}-?[a-z]?\b\)?|[^\w]+|_", " ", str(s).lower()).strip()

def alike(a, b): return text(a) == text(b) or fuzz.ratio(plain(a), plain(b)) >= 97

TAX = r"\b(tax|vat|iva|gst|cgst|sgst|igst|cess)\b"
def tax_lines(page):
    """How many different tax lines the page prints ("6% ... 0.17", "23% ... 0.37"). With two of them, "the tax" has two answers."""
    out = set()
    for n, rest, l in page:
        m = re.search(r"(\d{1,2}(?:[.,]\d{1,2})?)\s*%", l)
        if m and len(re.findall(r"\d+[.,]\d{2}\b", l)) >= 1: out.add(m.group(1).replace(",", ".").rstrip("0").rstrip("."))
    return len(out)

def beside(f, v, page):
    """How well the words printed beside this value fit the name that was asked for: 0 to 100, -1 when the value is on no line of its own."""
    a = amount(v) if f["kind"] == "amount" else None; best = -1; key = " ".join(_words(f["label"]))
    for n, rest, l in page:
        has = any(amount(q) == a for q in re.findall(r"-?\d[\d.,]*\d|\d", " ".join(rest) or l)) if a is not None else bool(text(v)) and text(v) in text(" ".join(rest) or l)
        if has and _words(n): best = max(best, fuzz.token_set_ratio(key, " ".join(_words(n))))
    return best

def more(r, f, F, v, x, bad, stop, is_name):
    """The extra clues, in the order of MORE."""
    P = page_lines((r.get("page") or {}).get("text", "")); T = " ".join(l for _, _, l in P); is_tax = bool(re.search(TAX, f["label"].lower()))
    num = [amount(q) for q in re.findall(r"\d[\d.,]*\d|\d", T)] if f["kind"] == "amount" else []; num = [z for z in num if z is not None and z < 1e9]; va = amount(v) if f["kind"] == "amount" else None
    k = [w for _, w in readings(r, f, F)]; n = len(k); m = sum(alike(v, z) for z in k); a = text(v)
    return [n, m, m / max(n, 1), min([fuzz.ratio(plain(v), plain(z)) for z in k] or [0]), any(len(text(z)) > len(a) + 3 and a in text(z) for z in k),
            any("no registered name found" in str(b) for b in bad), is_name, "address" in f["label"].lower(), min(len(a), 120), sum(c.isdigit() for c in a) / max(len(a), 1), bool(stop), len(k) > 1 and alike(k[0], k[1]),
            tax_lines(P) if is_tax else 0, is_tax, bool(re.search(r"[^\W\d_a-zA-Z\u00c0-\u024f]", str(v))), num.count(va) if va is not None else -1, beside(f, v, P), va is not None and bool(num) and va >= max(num), len(_words(f["label"]))]

def score(forest, x):
    """Every tree walks from its root to a leaf; the leaves add up."""
    s = forest["base"]
    for T in forest["trees"]:
        i = 0
        while T[i][0] >= 0: f, t, a, b = T[i]; i = a if x[f] <= t else b
        s += T[i][1]
    return 1 / (1 + math.exp(-s))
