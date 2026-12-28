"""Mixed papers of many kinds: getomni-ai/ocr-benchmark, MIT. 150 pages to practise on, 150 others sealed for one test.
   Bank, card, medical-intake and licence pages are left out. Up to 8 single values per page, drawn at random from its own answer sheet."""
import collections, concurrent.futures as cf, hashlib, json, os, random, re, time, urllib.request
SEED = 20261228; OUT = "data/mixed"; SKIP = {"BANK_CHECK", "ACCOUNT_STATEMENT", "CREDIT_CARD_STATEMENT", "PATIENT_INTAKE", "DRIVER_LICENSE"}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60).read()
        except Exception as e: err = e; time.sleep(2 * k + 1)
    raise err
def rows(o): return json.loads(get(f"https://datasets-server.huggingface.co/rows?dataset=getomni-ai/ocr-benchmark&config=default&split=test&offset={o}&length=100"))["rows"]
J = lambda x: json.loads(x) if isinstance(x, str) else x
def words(k): return re.sub(r"[_\-\s]+", " ", re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", k)).strip().lower()
def leaves(s, t, path=()):
    if not isinstance(s, dict): return
    if "properties" in s:
        for k, v in s["properties"].items(): yield from leaves(v, t.get(k) if isinstance(t, dict) else None, path + (k,))
    elif s.get("type") in ("string", "number", "integer", "boolean"): yield path, s, t
def kind(s, label, v):
    if s["type"] == "boolean": return "yesno"
    if s["type"] in ("number", "integer"): return "amount"
    return "date" if s.get("format") == "date" or (re.search(r"\bdate\b|\bdob\b", label) and re.search(r"\d", str(v or "1"))) else "text"
def page(name, i, r, rnd):
    L = [(p, s, v) for p, s, v in leaves(J(r["json_schema"]), J(r["true_json_output"])) if not isinstance(v, (dict, list))]; rnd.shuffle(L); F, G, seen = [], {}, set()
    for p, s, v in L:
        label = " ".join(dict.fromkeys(" ".join(words(k) for k in p[-2:]).split())); key = re.sub(r"\W+", "_", label)
        if key in seen or len(F) == 8: continue
        seen.add(key); F.append({"key": key, "label": label + (f" (one of: {', '.join(map(str, s['enum']))})" if "enum" in s and len(s["enum"]) < 9 else ""), "kind": kind(s, label, v)}); G[key] = None if v is None or v == "" else v if isinstance(v, bool) else str(v)
    if not F: return None
    src = r["image"]["src"]; b = get(src); ext = "png" if b[:4] == b"\x89PNG" else "jpg"; os.makedirs(f"{OUT}/{name}", exist_ok=True); path = f"{OUT}/{name}/{i:03d}.{ext}"; open(path, "wb").write(b); m = J(r["metadata"])
    return {"img": path, "fields": F, "gt": G, "type": m["format"].lower(), "quality": m.get("documentQuality"), "turned": m.get("rotation")}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(3) as ex: R = [x["row"] for L in ex.map(rows, range(0, 1000, 100)) for x in L]
    by = collections.defaultdict(list)
    for r in R:
        f = J(r["metadata"])["format"]
        if f not in SKIP: by[f].append(r)
    rnd = random.Random(SEED); sets = {"practice": [], "hidden": []}
    for f in sorted(by): rnd.shuffle(by[f])
    while min(map(len, sets.values())) < 156:            # one of each kind in turn, so rare kinds are in
        for f in sorted(by):
            for n in sets:
                if by[f] and len(sets[n]) < 156: sets[n].append(by[f].pop())
    for n, L in sets.items():
        with cf.ThreadPoolExecutor(8) as ex: P = [p for p in ex.map(lambda a: page(n, a[0], a[1], random.Random(SEED + a[0])), enumerate(L)) if p][:150]
        json.dump(P, open(f"{OUT}/{n}.json", "w"), ensure_ascii=False); h = hashlib.sha256(b"".join(open(p["img"], "rb").read() for p in P)).hexdigest()[:16]
        s = f"mixed/{n:9}{len(P)} pages {sum(len(p['fields']) for p in P)} values  draw {SEED}  answers {hashlib.sha256(open(f'{OUT}/{n}.json','rb').read()).hexdigest()[:16]}  pictures {h}"; print(s, "| kinds", len({p['type'] for p in P}), dict(collections.Counter(f["kind"] for p in P for f in p["fields"])), flush=True)
        if n == "hidden": open("runs/hidden_seal.txt", "a").write(s + "\n")
