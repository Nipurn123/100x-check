"""Whose value is it? When a paper holds two values that could be meant, a person chooses. Two sources: the list Patram gives when asked for every value
that could be meant, and the copy of the page, where two lines can carry the same name with different values."""
import json, re
from rapidfuzz import fuzz
from .normalize import amount, is_empty, iso_date, text
from .signals import PLAIN, _words, agree

def options(answer, f):
    """[(value, whose)] with doubles removed, from the free-form list Patram returns."""
    m = re.search(r"\{.*\}", answer or "", re.S)
    try: d = json.loads(m.group(0), parse_float=str, parse_int=str) if m else {}
    except ValueError:
        m2 = re.search(rf'"{re.escape(f["key"])}"\s*:\s*(\[.*?\]\s*\]|\[[^\[\]]*\])', answer or "", re.S)
        try: d = {f["key"]: json.loads(m2.group(1), parse_float=str, parse_int=str)} if m2 else {}
        except ValueError: d = {}
    n = lambda z: re.sub(r"[^a-z0-9]", "", str(z).lower()); v = next((v for k, v in d.items() if n(k) in (n(f["key"]), n(f["label"]))), None) if isinstance(d, dict) else None
    if v is None: return []
    if not isinstance(v, list): v = [[v, ""]]
    if v and not any(isinstance(z, (list, dict)) for z in v): v = [[v[0], v[1]]] if len(v) == 2 and _fits(v[0], f) and not _fits(v[1], f) else [[z, ""] for z in v]
    out = []
    for z in v:
        if isinstance(z, dict): z = [z.get("value", next(iter(z.values()), "")), z.get("whose", z.get("label", z.get("words", "")))]
        z = z if isinstance(z, list) else [z, ""]
        if not z or is_empty(z[0]) or not _fits(z[0], f): continue
        a, w = str(z[0]).strip(), str(z[1] if len(z) > 1 and z[1] is not None else "").strip()
        if not any(agree(f["kind"], a, b) or (f["kind"] == "text" and (text(a) in text(b) or text(b) in text(a))) for b, _ in out): out.append((a, w))
    return out

def _fits(v, f): return bool(text(v)) if f["kind"] == "text" else amount(v) is not None if f["kind"] == "amount" else iso_date(v) is not None if f["kind"] == "date" else True

def _shape(v):
    """Rough look of a value, so that an e-mail is never taken for a shop name: web, number-like, code, or words."""
    v = str(v); d, l = len(re.findall(r"\d", v)), len(re.findall(r"[^\W\d_]", v))
    return "web" if re.search(r"@|www\.|https?:|\.(com|in|pt|org|net)\b", v, re.I) else "number" if d > 2 * l else "code" if d and l and not re.search(r"\s", v.strip()) else "words"

def rivals(answer, f, value):
    """The other values that could be meant, apart from the one we have."""
    lab = text(f["label"])
    return [(a, w) for a, w in options(answer, f) if _shape(a) == _shape(value) and text(a) not in lab and not agree(f["kind"], a, value) and not (f["kind"] == "text" and (text(a) in text(value) or text(value) in text(a)))]

def named_values(t):
    """The copy of the page as [(name, value, heading above it)], from lines like "Phone: 98765" and table rows of two cells."""
    t = re.sub(r"</t[dh]>\s*<t[dh][^>]*>", " | ", str(t), flags=re.I); t = re.sub(r"<[^>]+>", "\n", t).replace("**", ""); out, head = [], ""
    for l in t.split("\n"):
        P = re.findall(r"([^\W\d_][\w .'/()&-]{0,44}?)\s*[:|]\s*(?=\S)(.+?)(?=\s*\||\s{3,}|\s+[^\W\d_][\w .'/()&-]{1,40}?:\s|$)", l); out += [(n.strip(), v.strip(" |"), head) for n, v in P]
        if not P and 1 <= len(l.split()) <= 5 and not re.search(r"\d", l): head = l.strip(" #:|-")
    return out

def twins(f, page):
    """[(value, whose)] when two lines carry the name we were asked for and show different values. Lines with exactly this name come first: "Date" is not "Due date"."""
    key = sorted(w for w in _words(f["label"]) if w not in PLAIN)
    if not key or f["kind"] == "yesno" or re.search(r"\d|\b[a-z]\b", f["label"].lower().replace("'s", "")): return []
    same, more = [], []
    for n, v, h in named_values(page):
        w = sorted(z for z in _words(n) if z not in PLAIN)
        if not w or is_empty(v) or not _fits(v, f): continue
        group = same if fuzz.ratio(" ".join(w), " ".join(key)) >= 90 else more if all(any(fuzz.ratio(a, b) >= 90 for b in w) for a in key) else None
        if group is not None and not any(agree(f["kind"], v, b) or (f["kind"] == "text" and (text(v) in text(b) or text(b) in text(v))) for b, _ in group): group.append((v, h or n if group is same else n))
    return same if len(same) > 1 else more if not same and len(more) > 1 else []

def owners(answer, f, value):
    """Two values that belong to two different people or companies, while the question does not say which one: "phone" when the paper has an applicant and a co-applicant."""
    key = {w for w in _words(f["label"]) if w not in PLAIN}; o = options(answer, f); mine = next((w for a, w in o if agree(f["kind"], a, value)), "")
    if not key or len(o) < 2 or not text(mine) or key & set(_words(mine)): return []
    other = [(a, w) for a, w in o if not agree(f["kind"], a, value) and _shape(a) == _shape(value) and text(w) and text(w) not in (text(mine), text(a)) and not key & set(_words(w))]
    return [(str(value), mine)] + other if other and text(mine) != text(value) else []
