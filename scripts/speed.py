"""How long the whole check takes: prepare, read eight ways, judge.   python scripts/speed.py [price of the GPU per hour in dollars]
One page at a time first, then many pages together. Every picture gets a new border, so nothing is served from memory. Writes results/speed.json"""
import concurrent.futures as cf, json, os, random, statistics, sys, time; sys.path.insert(0, ".")
from PIL import Image, ImageOps
import check
from eval.sets import rows
from verify import general as G
from verify.client import ask
def one(r):
    im = ImageOps.exif_transpose(Image.open(r["src"])).convert("RGB"); im = ImageOps.expand(im, random.randint(1, 9), tuple(random.randint(230, 255) for _ in range(3))); t = time.time()
    F = check.fields([f["label"] for f in r["fields"]]); check.judge(G.read(check.prepare(im), F, ask), F); return time.time() - t
if __name__ == "__main__":
    price = float(sys.argv[1]) if len(sys.argv) > 1 else 2.242; P = []
    for s, src in (("exam/life", "docs/lifed"), ("exam/receipts", "sroie/test"), ("exam/photos", "hidden/pt2"), ("exam/mixed", "mixed/hidden")):
        raw = json.load(open(f"data/{src}.json")); R = rows(s); P += [dict(r, src=raw[r["id"]]["img"]) for r in random.Random(4).sample(R, 11)]
    random.Random(5).shuffle(P); one(P[0]); a = [one(r) for r in P[:8]]; t = time.time()
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(one, P[8:]))
    b = (time.time() - t) / len(P[8:]); n = sum(len(r["fields"]) for r in P) / len(P)
    out = dict(alone=round(statistics.median(a), 1), alone_slowest=round(max(a), 1), bulk=round(b, 2), pages_per_minute=round(60 / b, 1), values_per_page=round(n, 1), price=price, per_1000_pages=round(b * 1000 / 3600 * price, 2), gpu="NVIDIA L40S 48 GB, AWS g6e.2xlarge", pages=len(P)); os.makedirs("results", exist_ok=True); json.dump(out, open("results/speed.json", "w"), indent=1); print(out)
