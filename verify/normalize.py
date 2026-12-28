"""Turn printed values into comparable ones, and compare them. No model calls here."""
import re
import unicodedata
from datetime import date

from rapidfuzz import fuzz

MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
EMPTY = {"", "null", "none", "n/a", "na", "nil", "-", "not available", "not found", "unknown", "unreadable", "missing"}


def is_empty(v):
    """Missing, or marked unreadable by Patram itself (it writes <illegible...> tags)."""
    return v is None or str(v).strip().strip(".").lower() in EMPTY or "illegible" in str(v).lower()


def amount(v):
    """'RM 1,193.00' -> 1193.0; None when there is no single number."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return round(float(v), 2)
    if is_empty(v):
        return None
    s = re.sub(r"(?<=\d)\s+(?=[.,]\d)|(?<=[.,])\s+(?=\d)|(?<=\d)\s(?=\d{3}(?:\D|$))", "", str(v))
    n = re.findall(r"-?\d[\d.,]*", s)
    if len(n) != 1:
        return None
    x = n[0].rstrip(".,")
    if "," in x and "." in x:                       # the last separator is the decimal one
        x = x.replace(",", "") if x.rfind(".") > x.rfind(",") else x.replace(".", "").replace(",", ".")
    elif x.count(",") == 1 and len(x.split(",")[1]) == 2:
        x = x.replace(",", ".")
    elif "," in x:
        x = x.replace(",", "")
    elif x.count(".") > 1 or re.fullmatch(r"-?\d{1,3}\.\d{3}", x):   # 25.000 as thousands
        x = x.replace(".", "")
    try:
        return round(float(x), 2)
    except ValueError:
        return None


def iso_date(v):
    """Day first when it is ambiguous. Returns YYYY-MM-DD or None."""
    if is_empty(v):
        return None
    s = str(v).strip().lower()
    found = []                                       # (where it starts, y, m, d); the earliest one wins
    for g in re.finditer(r"\b(\d{4})[-/. ](\d{1,2})[-/. ](\d{1,2})\b", s):
        found.append((g.start(), *map(int, g.groups())))
    for g in re.finditer(r"\b(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4}|\d{2})\b", s):
        d, m, y = map(int, g.groups())
        found.append((g.start(), y, *((d, m) if m > 12 >= d else (m, d))))
    for g in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?[-/. ,']*([a-z]{3})[a-z]*[-/. ,']*(\d{4}|\d{2})\b", s):
        found.append((g.start(), int(g[3]), MONTHS.get(g[2]), int(g[1])))
    for g in re.finditer(r"\b([a-z]{3})[a-z]*[-/. ]*(\d{1,2})(?:st|nd|rd|th)?[-/. ,']+(\d{4}|\d{2})\b", s):
        found.append((g.start(), int(g[3]), MONTHS.get(g[1]), int(g[2])))
    for g in re.finditer(r"\b((?:19|20)\d{2})(\d{2})(\d{2})\b", s):
        found.append((g.start(), *map(int, g.groups())))
    for g in re.finditer(r"\b(\d{2})(\d{2})((?:19|20)\d{2})\b", s):
        d, m, y = map(int, g.groups()); found.append((g.start(), y, m, d))
    found = sorted((f for f in found if f[2]), key=lambda f: f[0])
    _, y, m, d = found[0] if found else (0, None, None, None)
    if not (y and m and d):                          # a month without a day: 2025-04, 04/2025, November 2030
        g = re.fullmatch(r"\W*((?:19|20)\d{2})[-/. ](\d{1,2})\W*", s); h = re.fullmatch(r"\W*(\d{1,2})[-/. ]((?:19|20)\d{2})\W*", s); w = re.fullmatch(r"\W*([a-z]{3})[a-z]*[-/. ,']+((?:19|20)\d{2})\W*", s)
        y, m = (int(g[1]), int(g[2])) if g else (int(h[2]), int(h[1])) if h else (int(w[2]), MONTHS.get(w[1])) if w else (None, None)
        return f"{y}-{m:02d}" if y and m and 1 <= m <= 12 else None
    y += (2000 if y < 45 else 1900) if y < 100 else 0
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def digits(v):
    """Digits of any script as 0-9: ४५ becomes 45."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.category(c) == "Nd" else c for c in str(v))

def text(v):
    """Letters and digits only, in any script. A registration number in brackets, like (519537-X), is not part of the name."""
    if is_empty(v): return ""
    t = unicodedata.normalize("NFKD", re.sub(r"\([^)]*\d{4,}[^)]*\)", "", digits(v))).upper(); out = []
    for c in t:
        k = unicodedata.category(c)
        if k[0] in "LN" or (k[0] == "M" and unicodedata.combining(c) != 230 and not "\u0300" <= c <= "\u036f"): out.append(c)   # é = E, but Hindi vowel signs stay
    return "".join(out)


def yes_no(v):
    """A tick box: True, False or None."""
    if isinstance(v, bool): return v
    t = str(v).strip().lower().strip(".")
    if t in ("yes", "y", "true", "checked", "ticked", "x", "☑", "☒", "✓", "✔", "1", "selected", "on"): return True
    if t in ("no", "n", "false", "unchecked", "not checked", "not ticked", "☐", "0", "unselected", "off"): return False
    m = re.match(r"(yes|no|true|false)\b", t); return None if not m else m.group(1) in ("yes", "true")

def same(kind, a, b, near=90):
    """Are two values the same? kind is 'amount', 'date' or 'text'. Two empties are not a match."""
    if kind == "yesno":
        x, y = yes_no(a), yes_no(b)
        return x is not None and x == y
    if kind == "amount":
        x, y = amount(a), amount(b)
        if x is None or y is None: return False
        p, q = "%" in str(a), "%" in str(b)          # 53% and 0.53 are the same number
        return abs(x - y) < 0.005 or (p != q and abs((x if p else y) / 100 - (y if p else x)) < 0.00005)
    if kind == "date":
        x, y = iso_date(a), iso_date(b)
        if x is not None and x == y: return True
        g = re.fullmatch(r"\W*(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4}|\d{2})\W*", str(a).strip())     # 03/04/2024 is 4 March in America: the page shows it, only a full ISO answer can tell
        return bool(g and re.fullmatch(r"\d{4}-\d\d-\d\d", str(b).strip()) and int(g[1]) <= 12 and int(g[2]) <= 12 and iso_date(f"{g[2]}/{g[1]}/{g[3]}") == y)
    x, y = text(a), text(b)
    if len(y) <= 20 and re.search(r"\d", x + y):       # an ID or a number in words must match exactly
        return bool(x and y) and x == y
    return bool(x and y) and (x == y or (near < 100 and fuzz.ratio(x, y) >= near))
