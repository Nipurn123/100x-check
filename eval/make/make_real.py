"""Two more sets of real papers, for testing only. Pictures and answers stay with their owners and are fetched here.
   python eval/make/make_real.py russia | usa"""
import concurrent.futures as cf, gzip, io, json, os, random, re, sys, urllib.parse, urllib.request; sys.path.insert(0, ".")
D = "data/v6/real"; os.makedirs(D, exist_ok=True); F = lambda k, l, t: {"key": k, "label": l, "kind": t}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60).read()
        except Exception as e: err = e
    raise err
def save(n, P):
    json.dump(P, open(f"data/v6/{n}.json", "w"), ensure_ascii=False); sys.argv = ["x", "none"]; import eval.make.make_v6 as V; V.seal(f"v6/{n}")
w = sys.argv[1]
if w == "russia":          # till receipts, cdek-ocr/receipt-ocr-ru (MIT), its test part
    U = "https://huggingface.co/datasets/cdek-ocr/receipt-ocr-ru/resolve/main/"; A = [json.loads(l) for l in get(U + "annotations/test.jsonl").decode().splitlines() if l.strip()]; L = json.loads(get("https://huggingface.co/api/datasets/cdek-ocr/receipt-ocr-ru/tree/main/images/test?limit=1000"))
    by = {os.path.basename(x["path"]).rsplit(".", 1)[0]: x["path"] for x in L}; A = sorted((a for a in A if a["image_id"] in by), key=lambda a: a["image_id"]); print(len(A), "with a picture"); random.Random(20261228).shuffle(A)
    fs = [F("seller", "seller name", "text"), F("inn", "INN tax number", "text"), F("date", "date", "date"), F("total", "total amount", "amount")]; T = lambda a, k: ((a.get(k) or {}).get("text") or "").strip() or None
    def one(a): p = by[a["image_id"]]; f = f"{D}/ru_{a['image_id']}.{p.rsplit('.', 1)[1].lower()}"; f = re.sub(r"[^\w./-]", "_", f); open(f, "wb").write(get(U + urllib.parse.quote(p))); return {"img": f, "type": "russian_real", "fields": fs, "gt": {k: T(a, k) for k in ("seller", "inn", "date", "total")}}
    with cf.ThreadPoolExecutor(8) as ex: save("russia_real", list(ex.map(one, A[:100])))
if w == "usa":             # contracts for political TV spots, public files of the US regulator FCC, collected by Google Research (VRDU, ad-buy forms)
    import pypdfium2, threading; lock = threading.Lock()
    U = "https://raw.githubusercontent.com/google-research-datasets/vrdu/main/ad-buy-form/main/"; A = [json.loads(l) for l in gzip.decompress(get(U + "dataset.jsonl.gz")).decode().splitlines()]; A.sort(key=lambda a: a["filename"]); random.Random(20261228).shuffle(A)
    N = {"advertiser": ("advertiser name", "text"), "agency": ("agency name", "text"), "contract_num": ("contract number", "text"), "flight_from": ("flight start date", "date"), "flight_to": ("flight end date", "date"), "gross_amount": ("gross amount", "amount"), "product": ("product", "text"), "property": ("station", "text")}
    def one(a):
        G = {}
        for k, spans in a["annotations"]:
            if isinstance(k, str) and k in N and k not in G and spans and spans[0][1][0] == 0: G[k] = re.sub(r"\s+", " ", spans[0][0]).strip()          # only what stands on the first page
        if len(G) < 4: return None
        try:
            b = get(U + "pdfs/" + urllib.parse.quote(a["filename"]))
            with lock: im = pypdfium2.PdfDocument(b)[0].render(scale=200 / 72).to_pil().convert("RGB")          # PDFium draws one page at a time
        except Exception as e: print("skip", a["filename"], repr(e)[:60]); return None
        f = f"{D}/us_{re.sub(r'[^A-Za-z0-9]', '_', a['filename'])[:60]}.png"; im.save(f); return {"img": f, "type": "us_contract", "fields": [F(k, *N[k]) for k in N if k in G], "gt": G}
    with cf.ThreadPoolExecutor(8) as ex: P = [p for p in ex.map(one, A[:150]) if p][:100]
    save("usa_real", P)
