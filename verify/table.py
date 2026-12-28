"""Auto mode: turn the table on a page into questions, "Services" and "Rate" -> "Services rate".
Patram copies the table out once. We only use it to know what to ask: every cell is then read and judged like any other value."""
import re, unicodedata

def copy(img, ask):
    return ask(img, "Copy the table on this page that has the most rows. First line: the column headings. Then one line for each row of the table, with | between the cells. "
                    "Copy exactly as printed. Leave a cell empty if nothing is printed there. If this page has no table with column headings, reply: none.", 1200)["text"]

def grid(text):
    """The copied table -> headings, rows. Rows that do not line up with the headings are left out."""
    L = []
    for x in text.replace("\\n", "\n").split("\n"):
        x = x.strip().strip("`")
        if x.count("|") < 1 or re.fullmatch(r"[\s|:\-=+]+", x): continue
        c = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", y)).strip(" *") for y in re.sub(r"^\||\|$", "", x).split("|")]
        L.append(c)
    if not L: return [], []
    head = L[0]; return head, [r for r in L[1:] if len(r) == len(head) and any(r)]

SERIAL = re.compile(r"(s|sr|sl|si)?\.?\s*(no|n|#|serial( number)?|line|item no)?\.?", re.I)
plain = lambda s: "".join(c for c in s if unicodedata.category(c)[0] != "M")          # vowel signs of Hindi, Tamil... are not letters to Python: without them the letters stand together
word = lambda s: bool(re.search(r"[^\W\d_]{3}", plain(s)))
texty = lambda s: word(s) and len(re.findall(r"[^\W\d_]", plain(s))) > len(re.findall(r"\d", s))          # a name, not an amount or a code

def questions(text, most=36):
    """-> list of (question, row name, column heading, the cell as copied), what was left out (in words for the user), and all headings."""
    head, rows = grid(text); low = [h.lower() for h in head]
    if len(head) > 1 and not rows and sum(word(h) for h in head) > 1: return [], ["The table on this paper looks empty."], []
    if len(head) < 2 or not rows or not any(word(h) for h in head): return [], [], []
    names = [k for k in range(len(head)) if sum(texty(r[k]) and len(r[k]) <= 60 for r in rows) >= .6 * len(rows)]
    if not names: return [], [], []
    if len(set(low)) == len(low): names = names[:1]          # headings that repeat (Earnings, Amount, Deductions, Amount) mean two tables side by side
    out, seen, left, long = [], set(), 0, False
    for r in rows:
        mine = []
        for a, k in enumerate(names):
            n = r[k].strip(" :"); end = names[a + 1] if a + 1 < len(names) else len(head)
            if not word(n) or len(n) > 60 or n.lower() in seen: continue
            cols = [c for c in (range(k + 1, end) if len(names) > 1 else range(len(head))) if c != k and re.search(r"[^\W\d_%#]|[%#]", head[c]) and not SERIAL.fullmatch(head[c].strip())]
            for c in cols:
                if len(r[c]) > 60: long = True          # a paragraph, not a value
                elif r[c].strip(" -"): mine.append((n if len(cols) == 1 else f"{n} {head[c].lower() if head[c].isupper() else head[c]}", n, head[c], r[c]))
            seen.add(n.lower())
        if len(out) + len(mine) > most: left += bool(mine)
        else: out += mine
    return out, [f"The table is long: {left} more row{'s' * (left > 1)} did not fit. Ask for them by name."] * bool(left) + ["Long texts inside the table were left out."] * long, low
