"""Every set of pages, in one list. All of them have the same shape: a prepared picture, the questions, the right answers.
   python eval/sets.py build      prepares the pictures exactly as the tool does and writes data/sets/*.json"""
import collections, concurrent.futures as cf, hashlib, json, os, sys; sys.path.insert(0, ".")
from check import kind
from verify.normalize import is_empty
Q = lambda key, label, k: {"key": key, "label": label, "true": k}
RECEIPT = [Q("company", "company name", "text"), Q("date", "date", "date"), Q("address", "address", "text"), Q("total", "total amount", "amount")]
BILL = [Q("subtotal", "subtotal", "amount"), Q("tax", "tax amount", "amount"), Q("total", "total amount", "amount"), Q("paid", "cash paid by the customer", "amount"), Q("change", "change given back", "amount")]
# name: (made from, how alike long text must be to count as right, True when a missing answer means "nobody wrote it down" and is skipped, every nth page)
# Answers typed by people hold small slips, so 90% alike is enough there. Amounts, dates, IDs and short names must always match exactly.
LEARN = {"learn/receipts": ("sroie/train", 90, True, 2), "learn/bills": ("cord/validation", 90, True, 1), "learn/indian": ("docs/practice", 100, False, 1), "learn/mixed": ("mixed/practice", 95, False, 1), "learn/photos": ("hidden/pt", 90, True, 1)}
EXAM = {"exam/receipts": ("sroie/test", 90, True, 1), "exam/bills": ("cord/test", 90, True, 1), "exam/indian": ("docs/exam", 100, False, 1), "exam/gst": ("hidden/gst", 100, False, 1), "exam/regional": ("hidden/regional", 100, False, 1), "exam/trick": ("hidden/trick", 100, False, 1),
        "exam/life": ("docs/lifed", 100, False, 1), "exam/mixed": ("mixed/hidden", 95, False, 1), "exam/photos": ("hidden/pt2", 90, True, 1), **{f"stress/{n}": (f"stress/{n}", 90, True, 1) for n in ("trick", "cut", "blur", "small", "tilt", "faded", "photocopy")}}
LEARN |= {"learn/receipts6": ("v6/receipts_practice", 90, True, 1), "learn/bills6": ("v6/cord_practice", 90, True, 1), "learn/mixed6": ("v6/mixed_practice", 95, False, 1), "learn/photos6": ("v6/photos_practice", 90, True, 1)}
FRESH = {"fresh/receipts": ("v6/receipts_fresh", 90, True, 1), "fresh/bills": ("v6/cord_fresh", 90, True, 1), "fresh/mixed": ("v6/mixed_fresh", 95, False, 1), "fresh/photos": ("v6/photos_fresh", 90, True, 1), "fresh/indian": ("v6/indian_fresh", 100, False, 1), "fresh/korean": ("v6/korean_fresh", 100, False, 1), "fresh/tongues": ("v6/tongues_fresh", 100, False, 1), "real/russia": ("v6/russia_real", 90, True, 1), "real/usa": ("v6/usa_real", 90, True, 1), "fresh/kinds": ("v6/kinds_fresh", 100, False, 1), "fresh/tongues2": ("v6/tongues2_fresh", 100, False, 1)}
SETS = LEARN | EXAM | FRESH

def answers(src, row):
    if not (src.startswith("cord") or "/cord_" in src): return row["gt"]
    s, t = [x if isinstance(x, dict) else {} for x in (row["gt"].get("sub_total"), row["gt"].get("total"))]
    d = {"subtotal": s.get("subtotal_price"), "tax": s.get("tax_price"), "total": t.get("total_price"), "paid": t.get("cashprice"), "change": t.get("changeprice")}; return {k: v for k, v in d.items() if isinstance(v, str)}
def _one(a):
    i, src, out = a; import cv2; cv2.setNumThreads(1)
    from PIL import Image, ImageOps
    from verify.flatten import prepare
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB"); p = prepare(im); same = p.size == im.size and p.tobytes() == im.tobytes()
    if not same: p.save(out, compress_level=1)
    elif os.path.exists(out): os.remove(out)
    return i, src if same else out, hashlib.md5(p.tobytes() + str(p.size).encode()).hexdigest()
def build(names):
    for name in names:
        src, *_, step = SETS[name]; rows = json.load(open(f"data/{src}.json")); ids = range(0, len(rows), step); d = f"data/sets/{name.replace('/', '_')}"; os.makedirs(d, exist_ok=True)
        with cf.ProcessPoolExecutor(6) as ex: P = {i: (p, h) for i, p, h in ex.map(_one, [(i, rows[i]["img"], f"{d}/{i:03d}.png") for i in ids], chunksize=4)}
        out = []
        for i in ids:
            F = rows[i].get("fields") or (BILL if (src.startswith("cord") or "/cord_" in src) else RECEIPT); r = rows[i]
            out.append(dict(id=i, img=P[i][0], look=P[i][1], type=r.get("type") or name.split("/")[1], damage=r.get("damage") or r.get("quality") or r.get("level"), fields=[asked(f) for f in F], gt=answers(src, r)))
        json.dump(out, open(f"{d}.json", "w"), ensure_ascii=False, indent=0); odd = collections.Counter((f["label"], f["true"], f["kind"]) for r in out for f in r["fields"] if f["true"] != f["kind"])
        print("BUILT", name, len(out), "pages,", sum(r["img"].startswith("data/sets") for r in out), "changed by the preparation;", f"kind guessed differently: {dict(odd)}" if odd else "every kind guessed right", flush=True)
def asked(f):
    """A yes-or-no answer is asked for the way a person would type it."""
    t = f.get("true") or f["kind"]; l = f["label"]; l = f"is {l} ticked" if t == "yesno" and kind(l) != "yesno" else l; return dict(key=f["key"], label=l, kind=kind(l), true=t)
def rows(name): p = f"data/sets/{name.replace('/', '_')}.json"; return json.load(open(p)) if os.path.exists(p) else []
def runs(name): return f"runs/{name.replace('/', '_')}.jsonl"
if __name__ == "__main__": build(sys.argv[2:] or SETS)
