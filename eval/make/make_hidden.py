"""Hidden test: pages from the web that nobody on the project has looked at. A fixed random draw picks them; a fingerprint seals them.
   100 photographed Portuguese invoices and receipts   Francisco-Cruz/InvoicesReceiptsPT   Apache 2.0
   164 computer-made Indian GST invoices               Divya52/indian-gst-invoices         CC BY 4.0   (100 drawn from its test part, all 40 Hindi and Kannada, all 24 with a planted trick)"""
import concurrent.futures as cf, hashlib, json, os, random, urllib.parse, urllib.request
SEED = 20261226; HF = "https://huggingface.co/datasets/"; OUT = "data/hidden"; os.makedirs(OUT, exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60).read()
def raw(d, p): return get(f"{HF}{d}/resolve/main/{urllib.parse.quote(p)}")
def F(k, l, t): return {"key": k, "label": l, "kind": t}
def save(name, b):
    p = f"{OUT}/{name}"; open(p, "wb").write(b); return p

PT = "Francisco-Cruz/InvoicesReceiptsPT"; GST = "Divya52/indian-gst-invoices"
PTF = [F("company", "seller name", "text"), F("date", "invoice date", "date"), F("address", "seller address", "text"), F("total", "total amount", "amount"), F("iva_amount", "IVA tax amount", "amount"), F("invoice_number", "invoice number", "text")]

def portugal():
    names = []; u = f"https://huggingface.co/api/datasets/{PT}/tree/main/2_Annotations_Json?limit=1000"
    import re
    while u:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "dataset-fetch"}), timeout=60); names += [x["path"] for x in json.loads(r.read())]
        m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link") or ""); u = m.group(1) if m else None
    pick = sorted(random.Random(SEED).sample(sorted(names), 100))
    def one(p):
        s = os.path.basename(p)[:-4]; g = json.loads(raw(PT, p)); return {"img": save(f"pt_{s}.jpg", raw(PT, f"1_Images/{s}.jpg")), "fields": PTF, "gt": {f["key"]: (str(g.get(f["key"]) or "").strip() or None) for f in PTF}, "type": "portugal"}
    with cf.ThreadPoolExecutor(12) as ex: return list(ex.map(one, pick))

def india(part, n=None):
    R = [json.loads(l) for l in raw(GST, part + "/metadata.jsonl").decode().splitlines() if l.strip()]; R = [r for r in R if r["split"] == "test"]; R.sort(key=lambda r: r["file_name"])
    if n: R = sorted(random.Random(SEED).sample(R, n), key=lambda r: r["file_name"])
    def one(r):
        L = json.loads(r["label"]) if isinstance(r["label"], str) else r["label"]; T = L["totals"]; tax = "cgst" if T.get("cgst") else "igst"
        fs = [F("invoice_number", "invoice number", "text"), F("invoice_date", "invoice date", "date"), F("seller", "seller name", "text"), F("buyer", "buyer name", "text"), F("taxable_value", "total taxable value", "amount"), F(tax, tax.upper() + " amount", "amount"), F("grand_total", "grand total", "amount")]
        g = {"invoice_number": L["invoice_number"], "invoice_date": L["invoice_date"], "seller": L["supplier"]["name"], "buyer": (L.get("buyer") or {}).get("name"), "taxable_value": T["taxable_value"], tax: T.get(tax), "grand_total": T["grand_total"]}
        return {"img": save(f"{part}_{os.path.basename(r['file_name'])}", raw(GST, part + "/" + r["file_name"])), "fields": fs, "gt": g, "type": {"synthetic": r["layout"], "regional": {"deva": "hindi", "knda": "kannada"}.get(r.get("script"), "regional"), "injection": "trick"}[part], "level": r["level"], "attack": r.get("attack_target")}
    with cf.ThreadPoolExecutor(12) as ex: return list(ex.map(one, R))

if __name__ == "__main__":
    S = {"pt": portugal(), "gst": india("synthetic", 100), "regional": india("regional"), "trick": india("injection")}; seal = []
    for k, rows in S.items():
        json.dump(rows, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False); h = hashlib.sha256()
        for r in rows: h.update(open(r["img"], "rb").read())
        seal.append(f"{k:9} {len(rows):4} pages  answers {hashlib.sha256(open(f'{OUT}/{k}.json','rb').read()).hexdigest()[:16]}  pictures {h.hexdigest()[:16]}")
    open("runs/hidden_seal.txt", "w").write(f"draw number {SEED}\n" + "\n".join(seal) + "\n"); print(open("runs/hidden_seal.txt").read())
