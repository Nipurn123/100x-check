"""The looks: eight different ways of asking Patram about one page. Works on any page and any fields.
A field is {"key": "total", "label": "total amount", "kind": "amount" | "date" | "text" | "yesno"}. The maths is found on the page, not written by hand."""
import json, re

from .normalize import amount, is_empty, iso_date, same

def bare(label):
    """"is accident ticked?" -> "accident": what a yes-or-no question is about."""
    l = re.sub(r"^\s*(is|are|was|were|has|have|does|do|did)\s+(the\s+)?", "", label.strip(" ?"), flags=re.I); return re.sub(r"\s+(is\s+|are\s+)?(ticked|checked|marked|selected|true)$", "", l, flags=re.I) or label
def _say(f): return f"whether {bare(f['label'])} is ticked or true (yes or no)" if f["kind"] == "yesno" else f["label"]

def _names(F, k): return ", ".join(_say(f) if k == "label" else f[k] for f in F)

def extract(img, F, ask):
    return ask(img, f"Extract the {_names(F, 'label')} as JSON with the keys {_names(F, 'key')}. "
                    "Use null for a value that is missing or unreadable.", 90 + 80 * len(F))

def one_by_one(img, F, ask):
    return {f["key"]: ask(img, f"Is {bare(f['label'])} ticked or true on this page? Reply Yes or No only. If the page does not show it, reply: I don't know.", 8) if f["kind"] == "yesno" else ask(img, f"What is the {f['label']}? Reply with the value only, exactly as printed. "
                               "If it is missing or you cannot read it clearly, reply: I don't know.", 90) for f in F}

def evidence(img, F, ask):
    return ask(img, f"For each of these items: {_names(F, 'label')}, copy the complete printed line that shows it, exactly as printed. "
                    f"Write ? in place of any unclear character. Return JSON with the keys {_names(F, 'key')}, and null if it is not on the page.", 110 + 90 * len(F))

def all_numbers(img, F, ask):
    return ask(img, "List every number printed on this page, from the tables and from the text, together with the words that name it, in reading order. "
                    "Include quantities, readings, marks, areas and amounts. Skip dates, phone numbers and serial numbers. "
                    "Return a JSON list of [words, number] pairs. Copy the numbers exactly as printed. Do not calculate.", 900)

def sharper(img):
    """The same page for a second look: margins cut off, contrast stretched, small print enlarged."""
    from PIL import Image, ImageFilter, ImageOps
    im = img if isinstance(img, Image.Image) else Image.open(img); im = ImageOps.exif_transpose(im).convert("L")
    ink = im.resize((max(im.width // 4, 1), max(im.height // 4, 1))).filter(ImageFilter.MedianFilter(3)); ink = ImageOps.autocontrast(ink, 2).point(lambda p: 255 if p < 150 else 0).getbbox()
    if ink:
        a, b, c, d = (z * 4 for z in ink); m = round(.02 * max(im.size)); box = (max(a - m, 0), max(b - m, 0), min(c + m, im.width), min(d + m, im.height))
        if (box[2] - box[0]) * (box[3] - box[1]) > .15 * im.width * im.height: im = im.crop(box)
    s = min(max(1500 / max(im.size), 1.0), 2.2) if max(im.size) < 1500 else min(1.25, 2200 / max(im.size))
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return ImageOps.autocontrast(im, 1).filter(ImageFilter.UnsharpMask(1.5, 80, 2))

def look2(img, F, ask):
    """Second look: the same question about the sharper copy. A value that changes with the picture was not really read."""
    return extract(sharper(img), F, ask)

def whole_page(img, F, ask):
    """Patram copies out the page once. Each value must then be found there, on the same line as its name."""
    return ask(img, "Copy out all the text on this page, line by line, from top to bottom. Write each table row on one line with | between the cells. "
                    "Copy exactly as printed. Do not explain.", 1500)

def is_business_name(f): return f["kind"] == "text" and bool(re.search(r"\b(company|shop|store|business|merchant|seller|supplier|vendor|firm)\b", f["label"].lower())) and not re.search(r"address|number|\bid\b|code|phone", f["label"].lower())

def registered(img, F, ask):
    """Ask for the legal name of each business: a page often shows a brand and a legal name."""
    N = [dict(f, label="registered " + f["label"] + " (the legal name of the business, not the brand or shop sign)") for f in F if is_business_name(f)]
    return extract(img, N, ask) if N else {"text": "{}", "tokens": [], "cut": False}

def everything(img, ask, most=16):
    """Nothing typed? Let Patram name what is on the page. Returns up to `most` names, in reading order."""
    r = ask(img, "List the fields that are filled in on this page: every label that has a value next to it or below it, in reading order. "
                 "Use the printed labels. From tables, include only totals and amounts payable. Leave out long paragraphs. Return a JSON list of the labels only.", 400)
    m = re.search(r"\[.*", r["text"], re.S); L = re.findall(r'"([^"\n]{2,60})"', m.group(0) if m else r["text"]); out = []
    for x in L:
        x = re.sub(r"\s+", " ", x).strip(" :.-*#")
        if re.search(r"[^\W\d_]{2}", x) and x.lower() not in {y.lower() for y in out}: out.append(x)
    return out[:most]

def choices(img, F, ask):
    """Whose is it? A page can hold two phone numbers or two cities. List every value that could be meant."""
    return ask(img, f"For each of these items: {_names(F, 'label')}, list every value on this page that someone could take for it, also when it belongs to another person, company or place. "
                    f"Return JSON with the keys {_names(F, 'key')}. Each value is a list of [value, whose it is or the words printed next to it] pairs, copied exactly as printed.", 160 + 110 * len(F))

PASSES = {"extract": extract, "ask": one_by_one, "evidence": evidence, "allnum": all_numbers, "look2": look2, "page": whole_page, "choices": choices, "registered": registered}

def passes_for(F): return [n for n in PASSES if n != "registered" or any(is_business_name(f) for f in F)]

def read(img, F, ask, early=None, have=None):
    """All the looks at one prepared page. The first one goes alone: it leaves the picture in the server's memory, so the others are quick.
    have: readings we already hold and need not ask for again."""
    import concurrent.futures as cf
    from .client import data_url
    r = dict(have or {}); url = data_url(img)          # packed once, sent with every question
    if "extract" not in r: r["extract"] = extract(url, F, ask)
    if early: early(r["extract"])
    with cf.ThreadPoolExecutor(6 + len(F)) as ex:
        w = {n: ex.submit(PASSES[n], img if n == "look2" else url, F, ask) for n in passes_for(F) if n not in r and n != "ask"}; one = [] if "ask" in r else [ex.submit(one_by_one, url, [f], ask) for f in F]
        if one: r["ask"] = {k: v for j in one for k, v in j.result().items()}
        r |= {n: j.result() for n, j in w.items()}
    return r


# ---------------------------------------------------------------- finding the maths on the page
def read_numbers(t):
    out = []
    for w, a in re.findall(r'\[\s*"((?:[^"\\]|\\.)*)"\s*,\s*"?([^"\]]*)"?\s*\]', t or ""):
        x = amount(a)
        if x is not None: out.append((w.strip(), x))
    top = max((sum(n == x for _, n in out) for _, x in out), default=0)
    return [] if len(out) >= 6 and top >= .7 * len(out) else out          # the same number beside every line: a stuck answer, it proves nothing

def relations(N):
    """Every a + b = c and a + b + c = d among the printed amounts. Zeros and an amount added to itself do not count."""
    v = sorted({x for _, x in N if x}, key=abs); S = set(v); R = []
    if len(v) > 40: return R
    for i, a in enumerate(v):
        for b in v[i + 1:]:
            c = round(a + b, 2)
            if c in S and c not in (a, b): R.append((a, b, c))
    small = [x for x in v if abs(x) < max(map(abs, v), default=0)][:22]
    for i, a in enumerate(small):
        for j in range(i + 1, len(small)):
            for k in range(j + 1, len(small)):
                d = round(a + small[j] + small[k], 2)
                if d in S and d not in (a, small[j], small[k]): R.append((a, small[j], small[k], d))
    return R

def column_sums(N):
    """Totals of longer lists: numbers one after another, or every 2nd or 3rd one (table columns), that add up to a later number."""
    v = [x for _, x in N]; out = {}
    for step in (1, 2, 3):
        for end in range(len(v)):
            t, parts, j = 0.0, [], end - step
            while j >= 0 and len(parts) < 25:
                t = round(t + v[j], 2); parts.append(v[j]); j -= step
                if len(parts) >= 3 and v[end] and t == round(v[end], 2) and len({x for x in parts if x}) > 1:
                    if len(parts) > len(out.get(v[end], [])): out[v[end]] = parts[::-1]
    return out

def support(value, N):
    """How many sums on the page contain this amount, one of them as text, and the closest rival that has more."""
    R = relations(N); C = column_sums(N); c = {}
    for r in R:
        for x in r: c[x] = c.get(x, 0) + (1 if len(r) == 3 else .5)
    for x, parts in C.items(): c[x] = c.get(x, 0) + (1 if len(parts) > 3 else .5)
    mine = c.get(value, 0)
    best = next((r for r in R if value in r and len(r) == 3), next((r for r in R if value in r), None))
    if value in C and (best is None or len(best) > 3): best = (*C[value], value)
    words = " + ".join(f"{x:,.2f}" for x in best[:-1]) + f" = {best[-1]:,.2f}" if best else ""
    # a rival is a near miss (before and after rounding), or anything close when this amount fits no sum at all
    room = max(.01 * abs(value), .06) if mine else max(.2 * abs(value), .1)
    near = [x for x in c if x != value and value and abs(x - value) <= room and c[x] > mine]
    return mine, words, (max(near, key=lambda x: c[x]) if near else None), bool(R)
