"""Ask Patram everything about every page of these sets, and save the raw answers.  python eval/read.py learn/receipts exam/life ...
Safe to stop and start again. PAGES = pages at a time (default 7)."""
import concurrent.futures as cf, json, os, sys, threading, time; sys.path.insert(0, ".")
from PIL import Image, ImageOps
from eval.sets import rows, runs
from verify.client import ask
from verify import general as G
def main(names):
    lock = threading.Lock(); todo = []; os.makedirs("runs", exist_ok=True)
    for n in names:
        have = {json.loads(l)["id"] for l in open(runs(n))} if os.path.exists(runs(n)) else set(); todo += [(n, r) for r in rows(n) if r["id"] not in have]
    part = {}          # answers from before, usable when the prepared picture is the same to the last dot
    for n in names:
        p = runs(n).replace(".jsonl", ".part.jsonl")
        if os.path.exists(p):
            for d in map(json.loads, open(p)): part[n, d["look"]] = d["have"]
    t = time.time(); done = [0]; print(len(todo), "pages to read", flush=True)
    def page(a):
        n, r = a
        for k in range(3):
            try: x = G.read(ImageOps.exif_transpose(Image.open(r["img"])).convert("RGB"), r["fields"], ask, have=part.get((n, r["look"]))); break
            except Exception as e: err = e; time.sleep(2 * k + 1)
        else: print("failed", n, r["id"], repr(err)[:150], flush=True); return
        with lock:
            open(runs(n), "a").write(json.dumps({"id": r["id"], "look": r["look"], **x}, ensure_ascii=False) + "\n"); done[0] += 1
            if done[0] % 25 == 0: print(done[0], "of", len(todo), "pages,", round((time.time() - t) / done[0], 2), "s each", flush=True)
    with cf.ThreadPoolExecutor(int(os.environ.get("PAGES", 7))) as ex: list(ex.map(page, todo))
    print("READ", " ".join(names), len(todo), "pages", round(time.time() - t), "s", flush=True)
if __name__ == "__main__": main(sys.argv[1:])
