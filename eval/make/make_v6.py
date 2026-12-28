"""More pages for version 6: practice pages, and fresh pages for one final test. None was used before; no page comes from an official test split of SROIE or CORD.
   python eval/make/make_v6.py cord | mixed | photos | sroie"""
import concurrent.futures as cf, hashlib, json, os, random, re, sys, urllib.request; sys.path.insert(0, ".")
def seal(n):
    P = json.load(open(f"data/{n}.json")); h = hashlib.sha256(b"".join(open(p["img"], "rb").read() for p in P)).hexdigest()[:16]
    s = f"{n:16}{len(P)} pages  drawn 28 Dec 2026  answers {hashlib.sha256(open(f'data/{n}.json','rb').read()).hexdigest()[:16]}  pictures {h}"; open("locked/v6_seal.txt", "a").write(s + "\n"); print(s, flush=True)
def save(n, P): os.makedirs(os.path.dirname(f"data/{n}"), exist_ok=True); json.dump(P, open(f"data/{n}.json", "w"), ensure_ascii=False); seal(n)
w = sys.argv[1]
if w == "sroie":                       # the training split: even rows were practice before; odd rows are new
    R = json.load(open("data/sroie/train.json")); odd = list(range(1, len(R), 2)); random.Random(20261229).shuffle(odd); save("v6/receipts_practice", [R[i] for i in sorted(odd[:150])]); save("v6/receipts_fresh", [R[i] for i in sorted(odd[150:270])])
if w == "cord":
    from datasets import load_dataset
    D = load_dataset("naver-clova-ix/cord-v2", split="train"); ids = random.Random(20261229).sample(range(len(D)), 250); os.makedirs("data/v6/cord", exist_ok=True); P = []
    for i in ids: f = f"data/v6/cord/{i:03d}.png"; D[i]["image"].convert("RGB").save(f); P.append({"img": f, "gt": json.loads(D[i]["ground_truth"])["gt_parse"]})
    save("v6/cord_practice", P[:150]); save("v6/cord_fresh", P[150:])
if w == "photos":
    import eval.make.make_hidden as H
    names = []; u = f"https://huggingface.co/api/datasets/{H.PT}/tree/main/2_Annotations_Json?limit=1000"
    while u:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60); names += [x["path"] for x in json.loads(r.read())]; m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link") or ""); u = m.group(1) if m else None
    old = {re.sub(r"^pt2?_", "", os.path.basename(r["img"])[:-4]) for n in ("pt", "pt2") for r in json.load(open(f"data/hidden/{n}.json"))}; names = sorted(n for n in names if os.path.basename(n)[:-5] not in old and os.path.basename(n)[:-4] not in old); print(len(names), "photos left", flush=True)
    pick = random.Random(20261229).sample(names, min(200, len(names)))
    def one(p):
        s = os.path.basename(p).rsplit(".", 1)[0]
        try: g = json.loads(H.raw(H.PT, p)); return {"img": H.save(f"v6_{s}.jpg", H.raw(H.PT, f"1_Images/{s}.jpg")), "fields": H.PTF, "gt": {f["key"]: (str(g.get(f["key"]) or "").strip() or None) for f in H.PTF}, "type": "pt"}
        except Exception as e: print("skip", s, repr(e)[:80], flush=True)
    with cf.ThreadPoolExecutor(12) as ex: P = [x for x in ex.map(one, pick) if x]
    save("v6/photos_practice", P[:len(P) // 2]); save("v6/photos_fresh", P[len(P) // 2:])
if w == "mixed":
    import eval.make.make_mixed as M, collections
    used = {hashlib.md5(open(r["img"], "rb").read()).hexdigest() for n in ("practice", "hidden") for r in json.load(open(f"data/mixed/{n}.json"))}
    for n in ("practice", "hidden"):   # also the pages that were drawn before and dropped
        for f in os.listdir(f"data/mixed/{n}"): used.add(hashlib.md5(open(f"data/mixed/{n}/{f}", "rb").read()).hexdigest())
    with cf.ThreadPoolExecutor(3) as ex: R = [x["row"] for L in ex.map(M.rows, range(0, 1000, 100)) for x in L]
    R = [r for r in R if M.J(r["metadata"])["format"] not in M.SKIP]; random.Random(20261229).shuffle(R); by = collections.defaultdict(list)
    for r in R: by[M.J(r["metadata"])["format"]].append(r)
    order = []
    while any(by.values()) and len(order) < 420: order += [by[f].pop() for f in sorted(by) if by[f]]
    M.OUT = "data/v6/mixed"
    with cf.ThreadPoolExecutor(8) as ex: P = [p for p in ex.map(lambda a: M.page("p", a[0], a[1], random.Random(777 + a[0])), enumerate(order)) if p]
    P = [p for p in P if hashlib.md5(open(p["img"], "rb").read()).hexdigest() not in used]; print(len(P), "new mixed pages", flush=True); save("v6/mixed_practice", P[0:240:2]); save("v6/mixed_fresh", P[1:240:2])
