"""Twelve invented papers with tables, to test Auto mode: every cell is known.  python eval/make/make_tables.py  (needs Chrome and Pillow)"""
import json, os, random, subprocess, concurrent.futures as cf
OUT = "data/v6/tables"; R = random.Random(2812); os.makedirs(OUT, exist_ok=True)
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
m = lambda x: f"{x:,.2f}"
GOODS = ["Copper Wire Roll", "LED Tube Light", "Switch Board", "Ceiling Fan", "Cement Bag", "Steel Rod", "Wall Paint", "Door Handle", "Water Pump", "Garden Hose", "Tool Kit", "Safety Helmet"]
SUBJ = ["English", "Hindi", "Physics", "Chemistry", "Mathematics", "Biology", "Computer Science", "Economics"]
TESTS = [("Haemoglobin", "g/dL", "12.0 - 16.0", 13.4), ("Fasting Glucose", "mg/dL", "70 - 100", 92), ("Creatinine", "mg/dL", "0.6 - 1.2", 0.9), ("Total Cholesterol", "mg/dL", "0 - 200", 187), ("Uric Acid", "mg/dL", "3.5 - 7.2", 5.1), ("Vitamin D", "ng/mL", "30 - 100", 24.6)]
def paper(i):
    t = ("invoice", "marks", "stock", "lab")[i % 4]
    if t == "invoice":
        rows = []
        for g in R.sample(GOODS, 3 + i % 3): q, p = R.randint(2, 40), R.randint(40, 3000) + R.choice([0, .5, .25]); rows.append([g, str(q), m(p), m(q * p)])
        tot = sum(float(r[3].replace(",", "")) for r in rows); return t, "TAX INVOICE", {"Invoice No": f"TB-{R.randint(1000, 9999)}", "Date": f"{R.randint(10, 28)}/0{R.randint(1, 9)}/2026"}, ["Item", "Qty", "Rate", "Amount"], rows, {"Grand Total": "Rs " + m(tot)}
    if t == "marks": rows = [[s, "100", str(a := R.randint(35, 70)), str(b := R.randint(10, 29)), str(a + b)] for s in R.sample(SUBJ, 5)]; return t, "STATEMENT OF MARKS", {"Roll No": str(R.randint(100000, 999999)), "Student Name": R.choice(["Asha Menon", "Rahul Verma", "Imran Sheikh"])}, ["Subject", "Max Marks", "Theory", "Practical", "Total"], rows, {"Result": "PASS"}
    if t == "stock": rows = [[str(k + 1), g, str(R.randint(100, 900)), str(R.randint(5, 95)), str(R.randint(200, 990))] for k, g in enumerate(R.sample(GOODS, 5))]; return t, "STOCK REGISTER", {"Store": "Godown " + R.choice("ABC"), "Checked On": f"{R.randint(10, 28)} Nov 2026"}, ["S.No", "Material", "Opening Stock", "Issued", "Closing Stock"], rows, {}
    rows = [[n, str(round(v * R.uniform(.9, 1.1), 1)), u, r] for n, u, r, v in R.sample(TESTS, 4)]; return t, "LABORATORY REPORT", {"Sample ID": f"LB{R.randint(10000, 99999)}", "Patient": R.choice(["Meera Kulkarni", "Arjun Das"])}, ["Test", "Result", "Unit", "Normal Range"], rows, {}
def shoot(i, P):
    t, title, top, head, rows, end = P; f = f"{OUT}/{i:02d}.html"; line = ["1px solid #999", "0", "1px solid #ccc"][i % 3]; font = ["Arial", "Georgia", "Verdana"][i % 3]
    td = lambda c, k, h="td": f'<{h} style="border:{line};border-bottom:1px solid #bbb;padding:9px 12px;text-align:{"left" if k == 0 or t == "stock" and k == 1 else "right"}">{c}</{h}>'
    open(f, "w").write(f'<meta charset=utf-8><body style="font:17px {font};margin:46px;width:800px"><h2 style="text-align:center">{title}</h2>' + "".join(f"<p><b>{k}:</b> {v}</p>" for k, v in top.items()) + '<table style="border-collapse:collapse;width:100%;margin:22px 0"><tr>' + "".join(td(c, k, "th") for k, c in enumerate(head)) + "</tr>" + "".join("<tr>" + "".join(td(c, k) for k, c in enumerate(r)) + "</tr>" for r in rows) + "</table>" + "".join(f'<p style="text-align:right"><b>{k}: {v}</b></p>' for k, v in end.items()))
    subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir=/tmp/tables_{i}", "--window-size=900,820", f"--screenshot={os.path.abspath(OUT)}/{i:02d}.png", "file://" + os.path.abspath(f)], capture_output=True, timeout=40)
    from PIL import Image, ImageFilter
    im = Image.open(f"{OUT}/{i:02d}.png").convert("RGB")
    if i % 2: im = im.convert("L").rotate(R2[i], fillcolor=235, expand=True, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.9)).convert("RGB")
    im.save(f"{OUT}/{i:02d}.jpg", quality=60 if i % 2 else 92); name = 1 if t == "stock" else 0
    return {"id": i, "type": t, "damaged": bool(i % 2), "img": f"{OUT}/{i:02d}.jpg", "fields": top | end, "cells": [[r[name], head[k], r[k]] for r in rows for k in range(len(head)) if k != name and head[k] != "S.No"]}
R2 = [R.uniform(-2.2, 2.2) for _ in range(12)]
if __name__ == "__main__":
    P = [paper(i) for i in range(12)]
    with cf.ThreadPoolExecutor(4) as ex: L = list(ex.map(shoot, range(12), P))
    json.dump(L, open("data/v6/tables.json", "w"), ensure_ascii=False, indent=1); print(len(L), "papers", sum(len(x["cells"]) for x in L), "cells")
