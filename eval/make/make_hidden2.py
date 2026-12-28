"""A second hidden draw of 100 Portuguese photos, never among the first 100. Sealed the same way."""
import eval.make.make_hidden as H, concurrent.futures as cf, hashlib, json, os, random, re, urllib.request
names = []; u = f"https://huggingface.co/api/datasets/{H.PT}/tree/main/2_Annotations_Json?limit=1000"
while u:
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60); names += [x["path"] for x in json.loads(r.read())]; m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link") or ""); u = m.group(1) if m else None
old = {os.path.basename(r["img"])[3:-4] for r in json.load(open("data/hidden/pt.json"))}; names = sorted(n for n in names if os.path.basename(n)[:-4] not in old); pick = sorted(random.Random(20261227).sample(names, 100))
def one(p):
    s = os.path.basename(p)[:-4]; g = json.loads(H.raw(H.PT, p)); return {"img": H.save(f"pt2_{s}.jpg", H.raw(H.PT, f"1_Images/{s}.jpg")), "fields": H.PTF, "gt": {f["key"]: (str(g.get(f["key"]) or "").strip() or None) for f in H.PTF}, "type": "portugal"}
with cf.ThreadPoolExecutor(12) as ex: rows = list(ex.map(one, pick))
json.dump(rows, open("data/hidden/pt2.json", "w"), ensure_ascii=False); h = hashlib.sha256()
for r in rows: h.update(open(r["img"], "rb").read())
s = f"pt2       {len(rows)} pages  draw 20261227  answers {hashlib.sha256(open('data/hidden/pt2.json','rb').read()).hexdigest()[:16]}  pictures {h.hexdigest()[:16]}"; open("runs/hidden_seal.txt", "a").write(s + "\n"); print(s)
