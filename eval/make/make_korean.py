"""Korean receipts, a language Patram's own card does not list: dongho0927/korean-receipt-synth (CC BY 4.0), its 100 test pages. Invented shops, photographed look.
   Never used for learning. python eval/make/make_korean.py"""
import glob, json, os, sys; sys.path.insert(0, ".")
D = "data/v6/korean"; F = lambda k, l, t: {"key": k, "label": l, "kind": t}; P = []
for f in glob.glob(f"{D}/*"):                      # the zip was made on Windows: folders are written into the file names
    if "\\" in os.path.basename(f): n = os.path.basename(f).split("\\")[-1]; os.rename(f, f"{D}/{n}")
for j in sorted(glob.glob(f"{D}/test_*.json")):
    a = json.load(open(j)); P.append({"img": j[:-5] + ".jpg", "type": "korean", "fields": [F("store", "store name", "text"), F("date", "date", "date"), F("time", "time", "text"), F("total", "total amount", "amount"), F("vat", "VAT amount", "amount")],
                                      "gt": {"store": a["store_name"], "date": a["date"], "time": a["time"], "total": a["total"], "vat": a["vat"]}})
json.dump(P, open("data/v6/korean_fresh.json", "w"), ensure_ascii=False); sys.argv = ["x", "none"]; import eval.make.make_v6 as V; V.seal("v6/korean_fresh")
