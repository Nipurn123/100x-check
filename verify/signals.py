"""Turn the different readings of one page into signals about each value. Same signals for every kind of document."""
import json, math, re

from rapidfuzz import fuzz

from .decide import one_of, pick, value_prob
from .general import is_business_name, read_numbers, support
from .known import amounts_in_words, gstin_ok
from .normalize import amount, is_empty, iso_date, same, text

NAMES = ["sure", "sure_typical", "letters", "sure_alone", "agrees", "says_dont_know", "line_shows_it", "line_differs", "unclear_mark", "sum_supports", "rival", "bad_type", "look2_same", "look2_differs", "look2_sure", "books_ok", "books_wrong", "named_ok", "named_other", "page_has", "page_missing", "page_named", "page_other", "page_sure", "all_agree", "changed", "id_ok", "id_bad", "names_agree", "one_value", "two_values", "two_meant", "is_yesno", "is_amount", "is_date"]

def _logit(p): p = min(max(p, 1e-4), 1 - 1e-4); return math.log(p / (1 - p))

PLAIN = set("amount value number no of the in by to for and a an is rs inr rm total charges charge fee fees marks price given back customer".split())

def alike(a, b):
    """Two names mean the same field. Short names must match exactly: "age" is not "page"."""
    return a == b if min(len(a), len(b)) <= 4 else fuzz.token_sort_ratio(a, b) >= 85

def _words(t): return [w for w in re.findall(r"[a-z]+", str(t).lower()) if len(w) > 1]

def named(label, N):
    """The number printed beside the words that name this field, from Patram's list of every number. None if no words match."""
    a = _words(label); key = [w for w in a if w not in PLAIN]; hits = []
    for words, n in N:
        b = _words(words); kb = [w for w in b if w not in PLAIN]
        if alike(" ".join(key), " ".join(kb)) if key and kb else not key and not kb and b and alike(" ".join(a), " ".join(b)): hits.append(n)
    return hits or None

NUM = r"(?:rs\.?|inr|rm|rp\.?|\$|₹)?\s*-?\d[\d.,]*\s*%?"

def page_lines(t):
    """Patram's copy of the page as (name, what follows, whole line). It writes tables with bars, as HTML, or one cell per line."""
    t = re.sub(r"</t[dh]>\s*<t[dh][^>]*>", " | ", str(t), flags=re.I); t = re.sub(r"</tr>|<br\s*/?>|</?table[^>]*>", "\n", t, flags=re.I)
    raw = [l.strip(" |") for l in re.sub(r"</?[a-z][^>]*>|\*\*|\|?(?:\s*:?-{3,}:?\s*\|)+", "", t, flags=re.I).split("\n")]; raw = [l for l in raw if l]; rows, i = [], 0
    while i < len(raw):          # a name followed by lines that are only numbers is one table row
        l, j = raw[i], i + 1
        if "|" not in l and ":" not in l and not re.search(r"\d", l):
            while j < len(raw) and j - i < 9 and re.fullmatch(NUM, raw[j], re.I): j += 1
        rows.append(" | ".join(raw[i:j]) if j > i + 1 else l); i = j
    out = []
    for l in rows:
        c = [z.strip() for z in l.split("|")] if "|" in l else re.split(r"\s*:\s*", l, maxsplit=1) if re.match(r"[^\d:]{2,45}:", l) else re.split(rf"\s+(?={NUM}$)", l, maxsplit=1, flags=re.I)
        out.append((c[0], c[1:], l))
    return out

def on_page(f, v, t):
    """(is the value anywhere in the copy, does the line that carries the field's name show it: True, False or None)"""
    kind = f["kind"]; L = page_lines(t); a = amount(v) if kind == "amount" else None; d = iso_date(v) if kind == "date" else None
    def has(z):
        if kind == "amount": return a is not None and any(amount(q) in (a, -a) for q in re.findall(r"-?\d[\d.,]*\d|\d", z))
        if kind == "date": return d is not None and any(iso_date(z[i:i + 26]) == d for i in range(max(len(z) - 5, 1)))
        return bool(text(v)) and text(v) in text(z)
    whole = has("\n".join(l for _, _, l in L)) if kind == "text" else any(has(l) for _, _, l in L)
    key = [w for w in _words(f["label"]) if w not in PLAIN]; name = " ".join(key); bare = set(_words(f["label"])) - {"amount", "value"}; hit = []
    for n, rest, l in L:
        w = _words(n); w2 = [z for z in w if z not in PLAIN]
        fits = alike(name, " ".join(w2)) if key and w2 else not key and bool(w) and set(w) - {"amount", "value", "rs", "inr", "rm", "rp"} == bare
        if rest and any(re.search(r"\w", z) for z in rest) and fits: hit.append(any(has(z) for z in rest))
    return whole, (True if any(hit) else False if hit and key else None)   # a bare "total" can stand on many lines: it can only support

def page_sure(v, page, digit):
    """How sure Patram was of these same letters while copying the page (its best line, least sure letter). 0 when not found as printed."""
    full = "".join(t for t, _ in page["tokens"]); best = None; at = -1; v = str(v).strip(); edges, pos = [], 0
    for tok, p in page["tokens"]: edges.append((pos, pos + len(tok), tok, p)); pos += len(tok)
    while v and (at := full.find(v, at + 1)) >= 0:
        if (at and full[at - 1].isalnum()) or full[at + len(v):at + len(v) + 1].isalnum(): continue
        q = [p for a, b, tok, p in edges if a < at + len(v) and b > at and re.search(r"\d" if digit else r"\w", tok)]
        if q: best = max(best or 0, min(q))
    return best

def printed(v, said):
    """JSON numbers lose their last zeros (35.000 becomes 35.0). When the answer copied as printed is the same number with its zeros, use that."""
    v = str(v).strip()
    if not re.fullmatch(r"\d{1,3}\.\d{1,2}", v): return v
    for z in re.findall(r"\d[\d.,]*\d", str(said)):
        if re.fullmatch(r"\d{1,3}\.\d{3}", z) and z.startswith(v) and not z[len(v):].strip("0"): return z
    return v

def agree(kind, a, b):
    """Two readings of one value agree. Short names must match letter for letter: Ritu is not Rita."""
    return same(kind, a, b, near=100 if kind == "text" and max(len(text(a)), len(text(b))) <= 30 else 92)

def _role(f):
    l = f["label"].lower()
    return "change" if re.search(r"\bchange\b", l) else "paid" if re.search(r"\b(cash|paid by|tendered)\b", l) else "total" if re.search(r"\btotal\b", l) and "sub" not in l else None

def books(r, F):
    """Paid minus change must be the total. None when the page does not give all three, else (fits, words)."""
    d = pick(r["extract"]["text"], F); m = {}
    for f in F:
        z = _role(f) if f["kind"] == "amount" else None; v = amount(d.get(f["key"], (0, None))[1]) if z else None
        if v is not None: m.setdefault(z, v)
    if len(m) < 3: return None
    t, p, c = m["total"], m["paid"], abs(m["change"]); return abs(p - c - t) < .005, f"{p:,.2f} paid - {c:,.2f} change = {p - c:,.2f}, total says {t:,.2f}"

def signals(r, f, F=None):
    """r: the readings of one page, see general.read. Returns (value, {signal: number}, reasons for, reasons against)."""
    F = F or [f]; k, kind = f["key"], f["kind"]; name, given = pick(r["extract"]["text"], F).get(k, (k, None)); first = one_of(given); v, votes, voters, changed = first, 0, 0, False
    if kind != "text" or max(len(text(first)), len(text(r["ask"][k]["text"]))) <= 24:      # short values: the readings vote; long text keeps the first reading
        from .vote import vote
        v, votes, voters, changed = vote(r, f, F); changed = changed or (is_empty(first) and not is_empty(v))
    if is_empty(v): return None, None, [], ["it is blank or cannot be read on this page, so we did not guess"]
    if kind == "amount": v = printed(v, r["ask"][k]["text"])
    x = dict.fromkeys(NAMES, 0.0); ok, bad = [], []
    dig = kind == "amount"; source = r["extract"]
    if voters >= 3 and votes == voters: x["all_agree"] = 1; ok.append(f"all {voters} readings give the same answer")
    if changed:
        x["changed"] = 1; bad.append(f"the first reading was {str(first)[:40]!r}; {votes} of {voters} other readings say this" if not is_empty(first) else f"the first reading missed it; {votes} of {voters} readings say this")
        n2, v2 = pick((r.get("look2") or {"text": "{}"})["text"], F).get(k, (k, None))
        if not is_empty(v2) and agree(kind, v, v2): source, name = r["look2"], n2
    p = value_prob(source, name, dig); x["sure"] = _logit(p); x["sure_typical"] = _logit(value_prob(source, name, dig, typical=True)); x["is_yesno"] = float(kind == "yesno")
    good = gstin_ok(v) if kind == "text" and re.search(r"gst", f["label"].lower()) else None
    if good is not None: x["id_ok" if good else "id_bad"] = 1; (ok if good else bad).append("the check letter of the GST number fits" if good else "this cannot be a GST number: its check letter does not fit")
    if is_business_name(f) and r.get("registered"):
        g = [dict(f, key=f["key"])]; v2 = pick(r["registered"]["text"], g).get(k, (k, None))[1]
        if not two_names(v, v2): x["names_agree"] = 1; ok.append("the registered name is the same")
        else: bad.append("the brand and the registered name differ: " + (str(v2)[:60] if not is_empty(v2) else "no registered name found"))
    if r.get("choices") and kind != "yesno":
        from .whose import options, owners, rivals, twins
        o = rivals(r["choices"]["text"], f, v); t = [(str(z), "") for z in given] if isinstance(given, list) and len(given) > 1 else (twins(f, r["page"]["text"]) if r.get("page") else []) or owners(r["choices"]["text"], f, v)
        if t: x["two_meant"] = 1; bad.insert(0, "this paper shows more than one: " + "; ".join(a[:40] + (f" ({w[:30]})" if w and text(w) != text(a) else "") for a, w in t[:3]))
        if o: x["two_values"] = 1; t or bad.append("this page shows another one that could be meant: " + "; ".join(a[:40] + (f" ({w[:30]})" if w and text(w) != text(a) else "") for a, w in o[:2]))
        elif options(r["choices"]["text"], f): x["one_value"] = 1; ok.append("the only one on the page that fits")
    x["letters"] = min(len(str(v)), 80) / 40 if kind == "text" else 0
    if p < .7: bad.append(f"Patram was unsure ({p:.0%})")
    a = r["ask"][k]; at = a["text"].strip()
    if "don't know" in at.lower() or "don’t know" in at.lower() or is_empty(at): x["says_dont_know"] = 1; bad.append("asked on its own, Patram says it does not know")
    elif agree(kind, v, at): x["agrees"] = 1; x["sure_alone"] = _logit(min([q for t, q in a["tokens"] if re.search(r"\d" if dig else r"\w", t)] or [0])); ok.append("asked on its own, same answer")
    else: bad.append(f"asked on its own, it says {at[:60]!r}")
    line = pick(r["evidence"]["text"], F).get(k, (k, None))[1]; line = "" if is_empty(line) else str(line)
    nums = [amount(z) for z in re.findall(r"\d[\d.,]*", line)] if kind == "amount" else []
    if line and (agree(kind, v, line) or (text(v) and text(v) in text(line)) or (kind == "amount" and amount(v) in nums)): x["line_shows_it"] = 1; ok.append(f"printed line: {line[:70]}")
    elif line: x["line_differs"] = 1; bad.append(f"the printed line says {line[:70]!r}")
    if "?" in line: x["unclear_mark"] = 1; bad.append("some characters are unclear")
    if r.get("look2"):
        n2, v2 = pick(r["look2"]["text"], F).get(k, (k, None)); v2 = one_of(v2)
        if not is_empty(v2) and agree(kind, v, v2): x["look2_same"] = 1; x["look2_sure"] = _logit(value_prob(r["look2"], n2, dig)); ok.append("second look at a sharper copy, same answer")
        else: x["look2_differs"] = 1; bad.append("second look at a sharper copy " + ("finds nothing" if is_empty(v2) else f"says {str(v2)[:60]!r}"))
    if r.get("page") and not r["page"].get("cut") and kind != "yesno":   # a copy that ran on without end proves nothing
        whole, beside = on_page(f, v, r["page"]["text"]); x["page_has" if whole else "page_missing"] = 1
        (ok if whole else bad).append("found again when the whole page is copied out" if whole else "not found when the whole page is copied out")
        ps = page_sure(v, r["page"], dig) if whole else None
        if ps is not None: x["page_sure"] = _logit(ps)
        if beside is not None: x["page_named" if beside else "page_other"] = 1; (ok if beside else bad).append("on the same line as its name" if beside else "the line with this name shows something else")
    if kind == "amount":
        x["is_amount"] = 1; t = amount(v)
        if t is not None and r.get("page") and re.search(r"grand total|total amount|total payable|amount payable|net (amount|pay|total)|invoice (total|amount)|amount due|total due|^total$", f["label"].lower()) and "taxable" not in f["label"].lower():
            w = amounts_in_words(r["page"]["text"])
            if w and any(abs(z - abs(t)) < 1 for z in w): ok.append("the amount in words is the same")
            elif w: x["words_differ"] = 1; bad.append(f"the amount in words says {max(w):,.2f}")
        b3 = books(r, F) if _role(f) else None
        if b3: x["books_ok" if b3[0] else "books_wrong"] = 1; (ok if b3[0] else bad).append(b3[1])
        if t is None: x["bad_type"] = 1; bad.append("not a clear amount")
        else:
            N = read_numbers(r["allnum"]["text"]); c, words, rival, any_ = support(t, N); h = named(f["label"], N)
            if h: x["named_ok" if t in h else "named_other"] = 1; (ok if t in h else bad).append("printed beside the words that name it" if t in h else f"the number beside those words is {h[0]:,.2f}")
            if c: x["sum_supports"] = min(c, 3); ok.append("adds up: " + words)
            if rival is not None: x["rival"] = 1; bad.append(f"{rival:,.2f} fits the sums better")
    if kind == "date":
        x["is_date"] = 1
        if iso_date(v) is None: x["bad_type"] = 1; bad.append("not a possible date")
    return v, x, ok, bad


# Any one of these sends a value to a person, whatever the learned score says.
WARNINGS = ["two_meant", "id_bad", "words_differ", "named_other", "page_other", "books_wrong", "look2_differs", "line_differs", "says_dont_know"]

def warned(x): return any(x.get(n) for n in WARNINGS)

def two_names(first, registered):
    """A page often shows a brand and a legal name. Accept a business name only when both questions give the same one."""
    return is_empty(first) or is_empty(registered) or not same("text", first, registered)
