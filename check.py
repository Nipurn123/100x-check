"""Check any page:  python check.py bill.jpg "consumer name, bill date, units consumed, amount payable"
Each value comes back as accept, review or can't read, with the reasons."""
import threading
import concurrent.futures as cf, json, os, re, sys
import numpy as np
from verify import general as G
from verify.quick import ask
from verify.decide import one_of, pick
from verify.flatten import prepare
from verify.normalize import amount, is_empty, iso_date, same, text
from verify.signals import NAMES as L_NAMES, agree, is_business_name, signals, warned
from verify.trust import more, score
from verify.whose import options, rivals, twins

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"; LIM = json.load(open(HERE + "verify/limits.json"))

def kind(label):
    """What sort of value is this: a date, an amount, or words? IDs and questions are words."""
    l = " " + label.lower().strip(" ?") + " "
    if re.search(r"\b(ticked|checked|tick box|checkbox|yes or no|yes/no)\b", l) or re.match(r" (is|are|was|were|has|have|does|do|did) ", l): return "yesno"
    if re.match(r" (how much|how many)\b", l): return "amount"
    if re.search(r"\b(date|dob|due on|issued on|birth ?day)\b", l) or re.match(r" when\b", l): return "date"
    if re.match(r" (what|who|whom|whose|which|where|why|how|is|are|does|do|did|was|can|tell|explain|describe)\b", l) and not re.search(r"\b(total|amount|price|balance|marks|units|reading|quantity|salary|discount|fee)\b", l): return "text"
    if re.search(r"\bnumber of\b", l): return "amount"
    if re.search(r"\b(number|no|nos|id|code|name|address|gstin|pan|uin|irn|type|mode|status|registration|period|category|reason|details)\b", l): return "text"
    if re.search(r"\b(amounts?|totals?|subtotal|prices?|fees?|tax|taxes|gst|cgst|sgst|igst|vat|cess|charges?|paid|payable|change|balance|marks|units|readings?|quantity|qty|rate|salary|pay|discount|concession|deductions?|earnings|fund|rebate|arrears|dues|cost|value|percentage|cash|round(ing)?[ -]off|rounding|area|weight|height|length|distance|age)\b", l): return "amount"
    return "text"

def fields(labels): return [{"key": re.sub(r"\W+", "_", x.lower()).strip("_"), "label": x, "kind": kind(x)} for x in labels]

PDF = threading.Lock()
def pages_of(data, most=10):
    """Bytes of a picture or a PDF -> list of page pictures."""
    import io
    from PIL import Image, ImageOps
    if data[:5] == b"%PDF-":
        import pypdfium2
        with PDF:  # PDFium reads one file at a time
            d = pypdfium2.PdfDocument(data); return [d[i].render(scale=min(200 / 72, 4000 / max(d[i].get_size()))).to_pil().convert("RGB") for i in range(min(len(d), most))]
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB"); return [im]

def candidates(r, f, value):
    """For a person to choose from: the value we have and the others this page offers, each with the words beside it."""
    if f["kind"] == "yesno": return []
    t = r["choices"]["text"]; T = twins(f, r["page"]["text"]); other = rivals(t, f, value); given = pick(r["extract"]["text"], [f]).get(f["key"], (0, None))[1]; L = T + options(t, f); out = []
    if not T and not other and not (isinstance(given, list) and len(given) > 1): return []
    for a, w in [(str(value), "")] + T + other + [(str(z), "") for z in (given if isinstance(given, list) else [])]:
        if is_empty(a) or any(agree(f["kind"], a, z["value"]) for z in out): continue
        w = w or next((q for z, q in L if agree(f["kind"], z, a) and q), ""); out.append(dict(value=a, whose="" if text(w) == text(a) else w[:60]))
    return out[:4] if len(out) > 1 else []

RANK = {"accept": 2, "review": 1, "can't read": 0}
def once(ask):
    """Several groups of questions about one page: a look that is the same for all of them is taken only once."""
    lock, seen = threading.Lock(), {}
    def look(img, prompt, *a):
        if not isinstance(img, str): return ask(img, prompt, *a)
        with lock:
            k = (img, prompt); mine = k not in seen; w = seen.setdefault(k, cf.Future())
        if mine:
            try: w.set_result(ask(img, prompt, *a))
            except Exception as e: w.set_exception(e)
        return w.result()
    return look

def answers(V, found):
    """A label is not an answer. On an empty form "Company Name" is all that is printed, so that is what Patram reads back.
    found: we took the names from the paper itself (Auto), so an empty one was left blank and a line that is only itself is no field."""
    out = []
    for v in V:
        if v["value"] is not None and text(v["value"]) and text(v["value"]) == text(v["field"]):
            if found and not str(v["value"]).rstrip().endswith(":"): continue
            v = dict(key=v["key"], field=v["field"], value=None, status="can't read", trust=0.0, choose=[], why=["only the label is printed, with nothing filled in" if found else "only these words are printed, with no value. For a table, name the row and the column"], **({"page": v["page"]} if "page" in v else {}))
        out.append(dict(v, blank=True) if found and v["value"] is None else v)
    return out

def auto(pages, early=None, note=None):
    """Nobody said what to look for: find every field and every table row, then read and judge each of them like any other value."""
    from verify import table as T
    from verify.client import data_url
    look = once(ask)
    with cf.ThreadPoolExecutor(8) as ex:
        U = [data_url(p) for p in pages]; L = [ex.submit(G.everything, u, ask) for u in U]; W = [ex.submit(T.copy, u, ask) for u in U]
        Q = [T.questions(w.result()) for w in W]; known = {x.lower() for l in L for x in l.result()}
        Q = [([x for x in q if x[0].lower() == x[1].lower() or x[1].lower() not in known or sum(y[1] == x[1] for y in q) > 1], N, H) for q, N, H in Q]          # "Total" is already a field: do not show it twice
        heads = {h for q, _, H in Q if q for h in H}; asked = {x[0].lower() for q, _, _ in Q for x in q}
        labels = [x for x in dict.fromkeys(x for l in L for x in l.result()) if x.lower() not in heads | asked][:20]
        for n in dict.fromkeys(n for _, N, _ in Q for n in N): note and note(n)
        got = {}
        def soon(k):
            def f(e): got[k] = e; early([x for j in sorted(got) for x in got[j]])
            return f if early else None
        jobs = [ex.submit(check_all, pages, labels, soon((0, 0)), True, None, look)] if labels else []
        for n, (q, _, _) in enumerate(Q):
            for b in range(0, len(q), 12): jobs.append(ex.submit(cells, pages[n], q[b:b + 12], n + 1 if len(pages) > 1 else 0, soon((n + 1, b)), look))
        return [v for n, j in enumerate(jobs) for v in (answers(j.result(), True) if labels and n == 0 else j.result())]

def cells(page, q, n, early, look):
    from verify.client import data_url
    out = []; checked = check(page, [x[0] for x in q], early, True, look); copied = text(G.whole_page(data_url(page), [], look)["text"])
    sure = lambda row: not re.search(r"[^\W\d_a-zA-Z\u00c0-\u024f]", row) and text(row) in copied          # the name of a row must be read the same twice; in other scripts it always goes to a person
    for v, (_, row, col, seen) in zip(checked, q):
        if v["value"] is not None and amount(v["value"]) is not None and amount(v["value"]) == amount(seen): v = dict(v, value=seen)          # 1021.0 is the same amount as 1,021.00: show it as printed
        out.append(dict(v, cell=[row, col], named=sure(row), **({"page": n} if n else {})))
    return out

def check_all(pages, labels, early=None, ready=False, note=None, look=None):
    """Several pages: look on each one, keep the best answer for every value. Two pages that both look right but differ go to a person."""
    pages = pages if ready else [prepare(p) for p in pages]
    if not labels: return auto(pages, early, note)
    if look is None: return answers(check_all(pages, labels, early, True, note, once(ask)), False)
    if len(pages) == 1: return check(pages[0], labels, early, True, look)
    with cf.ThreadPoolExecutor(3) as ex: A = list(ex.map(lambda p: check(p, labels, None, True, look), pages))
    out = []
    for k, _ in enumerate(labels):
        c = [dict(a[k], page=n + 1) for n, a in enumerate(A)]; b = max(c, key=lambda d: (RANK[d["status"]], d["trust"])); kind_ = kind(labels[k])
        other = [d for d in c if d["status"] == "accept" and d is not b and not same(kind_, d["value"], b["value"])]
        if b["status"] == "accept" and other: b = dict(b, status="review", why=[f"page {b['page']} says {b['value']!r}, page {other[0]['page']} says {other[0]['value']!r}"])
        out.append(b)
    return out

IDS = r"\b(numbers?|no|nos|id|code|name|address|gstin|pan|uin|irn|phone|mobile|contact|fax|zip|pin|captcha|year|registration|section|class|version|time)\b"
UNITS = r"(?:mg|mcg|\u00b5g|g|gm|kg|ml|l|ltr|cm|mm|m|km|ft|in|sq\.?\s?(?:ft|m)|kwh|kw|w|v|hz|units?|pcs|kcal|cal|kj|iu|lbs?|oz|hrs?|hours?|days?|weeks?|months?|years?|yrs?|mins?|minutes?|[a-z\u00b5]{0,4}/[a-z\u00b5]{1,4})"
def settle(f, v):
    """The words asked for do not always tell what is coming ("sodium", "lease months", "admitted on"). Patram's first answer does."""
    if is_empty(v) or f["kind"] == "yesno": return f["kind"]
    s = str(v).strip()
    if f["kind"] in ("text", "amount") and not re.search(IDS, f["label"].lower()):          # "paid on" sounds like money, but the answer is a date
        if re.fullmatch(r"(\d{1,4}[-/. ]\d{1,2}[-/. ]\d{1,4}|\d{1,2}(st|nd|rd|th)?[-/. ]*[a-z]{3,9}[-/., ]*\d{2,4}|[a-z]{3,9}\.? \d{1,2},? \d{4})", s, re.I) and iso_date(s): return "date"
    if f["kind"] == "amount" and amount(s) is None and len(re.findall(r"[^\W\d_]{3,}", s)) >= 2: return "text"          # asked for an amount, got a sentence
    if f["kind"] == "text" and not re.search(IDS, f["label"].lower()):
        m = re.fullmatch(rf"(?:rs\.?|inr|usd|eur|rm|[$\u20b9\u20ac\u00a3])?\s*(-?(?:0|[1-9]\d{{0,2}}(?:[,.\s]\d{{2,3}})*|[1-9]\d{{0,8}})(?:[.,]\d+)?)\s*(?:%|{UNITS})?", s, re.I)
        if m and amount(m.group(1)) is not None: return "amount"
    return f["kind"]

def clues(r, F):
    """The readings of one page -> for every field (field, value, clues, reasons for, reasons against)."""
    first = pick(r["extract"]["text"], F); F = [dict(f, kind=settle(f, one_of(first.get(f["key"], (0, None))[1]))) for f in F]
    return [(f, *signals(r, f, F)) for f in F]

def judge5(r, F, limits=None):
    """The readings of one page -> accept, review or can't read for every field. The exams in eval/ go through this same function."""
    L = limits or LIM; out = []
    for f, v, x, ok, bad in clues(r, F):
        if v is None: out.append(dict(key=f["key"], field=f["label"], value=None, status="can't read", trust=0.0, why=bad, choose=[])); continue
        z = (np.array([x[n] for n in L["names"]]) - L["mean"]) / np.array(L["std"]); p = float(1 / (1 + np.exp(-(z @ np.array(L["w"][1:]) + L["w"][0])))); stop, lim = warned(x), L["limit"]
        if is_business_name(f): stop, lim = stop or not x["names_agree"], L["limit_names"]            # a name needs the same answer to two questions, then a lower score is enough
        s = "accept" if p >= lim and not stop else "review"
        out.append(dict(key=f["key"], field=f["label"], value=str(v), status=s, trust=p, why=ok if s == "accept" else (bad or ["not sure enough"]), choose=[] if s == "accept" else candidates(r, f, v)))
    return out

TRUST = json.load(open(HERE + "verify/trust.json")) if os.path.exists(HERE + "verify/trust.json") else None
MODE = os.environ.get("MODE", "careful")          # of the values accepted on practice pages, how many may be wrong: strict 2 in 1,000, careful 1 in 100, fast 2 in 100

def judge(r, F, limits=None, mode=None):
    """The readings of one page -> accept, review or can't read for every field. The exams in eval/ go through this same function.
    `limits` = the locked version 5 (weights and one limit), kept so that its exam can be repeated."""
    if limits or not TRUST: return judge5(r, F, limits or LIM)
    out = []; lim = TRUST["limits"][mode or MODE]
    for f, v, x, ok, bad in clues(r, F):
        if v is None: out.append(dict(key=f["key"], field=f["label"], value=None, status="can't read", trust=0.0, why=bad, choose=[])); continue
        stop = warned(x); p = score(TRUST["forest"], [float(x[n]) for n in L_NAMES] + [float(z) for z in more(r, f, F, v, x, bad, stop, is_business_name(f))])
        if f["kind"] == "text" and re.search(r"[^\W\d_a-zA-Z\u00c0-\u024f]", str(v)): p = min(p, TRUST["limits"]["strict"] - 1e-6)          # Hindi, Korean...: no practice page had such words, so Strict never vouches for them
        h = hard(f, x); s = "accept" if p >= lim and not h else "review"; bad = bad or ["not sure enough"]
        out.append(dict(key=f["key"], field=f["label"], value=str(v), status=s, trust=round(p, 6), hard=h, why=ok if s == "accept" else bad, yes=ok, no=bad, choose=[] if p >= TRUST["limits"]["strict"] and not h else candidates(r, f, v)))
    return out

def hard(f, x):
    """Proof against a value, or two values that both fit the question: no score may overrule it."""
    return bool(x["books_wrong"] or x["id_bad"] or x["bad_type"] or x["two_meant"])

def check(img, labels, early=None, ready=False, look=None):
    """One page: prepare it, read it, judge it. early: called with [(label, value)] as soon as the first reading is in, before anything is checked."""
    F = fields(labels); img = img if ready else prepare(img)
    def first(e): d = pick(e["text"], F); early([(f["label"], None if is_empty(v) else str(v)) for f in F for v in [one_of(d.get(f["key"], (0, None))[1])]])
    return judge(G.read(img, F, look or ask, first if early else None), F)

if __name__ == "__main__":
    for d in check_all(pages_of(open(sys.argv[1], "rb").read()), [x.strip() for x in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if x.strip()]):
        print(f"{d['status'].upper():11}{d['field'][:28]:29}{str(d['value'])[:44]:46}{d['trust']:.3f}  {'; '.join(map(str, d['why']))[:150]}")
