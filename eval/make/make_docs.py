"""Made-up Indian documents with known answers: 4 kinds to practise on and 4 other kinds kept for the exam.
Every name, number and address is invented. python eval/make/make_docs.py  (needs Chrome)"""
import html, json, os, random, subprocess, sys
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
R = random.Random(11); FN = "Aarav Ishaan Kavya Meera Rohan Sneha Vikram Pooja Arjun Divya Farhan Gurpreet Lakshmi Naveen Ritu Tenzin".split(); LN = "Sharma Verma Iyer Khan Patel Reddy Das Singh Nair Joshi Gupta Bose Kulkarni Mehta Yadav Pillai".split()
CITY = [("Jaipur", "Rajasthan", 302), ("Pune", "Maharashtra", 411), ("Kochi", "Kerala", 682), ("Lucknow", "Uttar Pradesh", 226), ("Bhopal", "Madhya Pradesh", 462), ("Guwahati", "Assam", 781), ("Indore", "Madhya Pradesh", 452), ("Mysuru", "Karnataka", 570)]
name = lambda: f"{R.choice(FN)} {R.choice(LN)}"
def inr(x, d=2):
    s = f"{x:.{d}f}"; a, _, b = s.partition("."); h, t = a[:-3], a[-3:]; g = []
    while h: g.insert(0, h[-2:]); h = h[:-2]
    return ",".join(g + [t]) + ("." + b if b else "")
def dt(y=None): return R.randint(1, 28), R.randint(1, 12), y or R.choice([2024, 2025, 2026])
def pd(d): f = R.choice(["{0:02d}/{1:02d}/{2}", "{0:02d}-{1:02d}-{2}", "{0} {3} {2}", "{0:02d}.{1:02d}.{2}"]); return f.format(*d, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[d[1] - 1])
iso = lambda d: f"{d[2]}-{d[1]:02d}-{d[0]:02d}"
def tab(rows, head=None, al=True):
    e = html.escape; c = lambda r, t: "<tr>" + "".join(f"<{t} class={'l' if j == 0 or not al else 'r'}>{e(str(v))}</{t}>" for j, v in enumerate(r)) + "</tr>"
    return "<table>" + (c(head, "th") if head else "") + "".join(c(r, "td") for r in rows) + "</table>"
def kv(p): return "<div class=kv>" + "".join(f"<div><b>{html.escape(a)}:</b> {html.escape(str(b))}</div>" for a, b in p) + "</div>"
def drop(p, F, keys):
    """Leave one printed field empty now and then; the right answer is then: not there."""
    if R.random() < .35:
        k = R.choice(keys); F[k] = None; p = [(a, "" if kk == k else b) for (a, b), kk in zip(p, keys)]
    return p

def marksheet():
    S = R.sample(["Mathematics", "Science", "English", "Hindi", "Social Science", "Sanskrit", "Computer"], 5); m = [R.randint(31, 99) for _ in S]; d = dt(); F = {"student name": name(), "roll number": str(R.randint(1000000, 9999999)), "date of birth": iso(b := dt(R.randint(2006, 2012))), "father's name": name(), "total marks": sum(m), f"marks in {S[1]}": m[1], f"marks in {S[3]}": m[3]}
    top = drop([("Student Name", F["student name"]), ("Roll No", F["roll number"]), ("Date of Birth", pd(b)), ("Father's Name", F["father's name"])], F, ["student name", "roll number", "date of birth", "father's name"])
    return "STATEMENT OF MARKS", f"Vidya Niketan Secondary School, {R.choice(CITY)[0]}", kv(top) + tab([[s, 100, x] for s, x in zip(S, m)] + [["Grand Total", 500, sum(m)]], ["Subject", "Max Marks", "Marks Obtained"]) + kv([("Percentage", f"{sum(m)/5:.1f}%"), ("Issued on", pd(d))]), F
def power():
    a = R.randint(4000, 29000); u = R.randint(60, 900); r = R.choice([5.5, 6.25, 7.1]); en = round(u * r, 2); fx = R.choice([110, 150, 230.0]); du = round(en * .05, 2); ar = R.choice([0, 0, 312.5]); t = round(en + fx + du + ar, 2); d1, d2 = dt(), dt()
    F = {"consumer name": name(), "consumer number": str(R.randint(10**9, 10**10 - 1)), "units consumed": u, "present meter reading": a + u, "previous meter reading": a, "total amount payable": t, "due date": iso(d2), "mobile number": str(R.randint(7, 9)) + "".join(str(R.randint(0, 9)) for _ in range(9))}
    top = drop([("Consumer Name", F["consumer name"]), ("Consumer No", F["consumer number"]), ("Mobile", F["mobile number"]), ("Due Date", pd(d2))], F, ["consumer name", "consumer number", "mobile number", "due date"])
    return "ELECTRICITY BILL", f"{R.choice(CITY)[1]} Vidyut Vitran Nigam Ltd", kv(top + [("Bill Date", pd(d1))]) + tab([[a + u, a, u]], ["Present Reading", "Previous Reading", "Units Consumed"]) + tab([["Energy Charges", inr(en)], ["Fixed Charges", inr(fx)], ["Electricity Duty", inr(du)], ["Arrears", inr(ar)], ["Amount Payable", inr(t)]], ["Particulars", "Amount (Rs)"]), F
def fees():
    H = R.sample([("Tuition Fee", 18500), ("Library Fee", 750), ("Laboratory Fee", 1200), ("Sports Fee", 600), ("Exam Fee", 1450), ("Transport Fee", 4800), ("Annual Fee", 3500)], 4); H = [(a, b + 50 * R.randint(0, 9)) for a, b in H]; t = sum(b for _, b in H); c = R.choice([0, 500, 1000]); d = dt()
    F = {"student name": name(), "receipt number": f"FR/{R.randint(24, 26)}/{R.randint(100, 9999)}", "class and section": f"{R.randint(1, 12)}-{R.choice('ABCD')}", "receipt date": iso(d), H[0][0].lower(): H[0][1], "concession amount": c, "net amount paid": t - c}
    return "FEE RECEIPT", f"Saraswati Public School, {R.choice(CITY)[0]}", kv(drop([("Received from", F["student name"]), ("Receipt No", F["receipt number"]), ("Class", F["class and section"]), ("Date", pd(d))], F, ["student name", "receipt number", "class and section", "receipt date"])) + tab([[a, inr(b)] for a, b in H] + [["Total", inr(t)], ["Less: Concession", inr(c)], ["Net Paid", inr(t - c)]], ["Head", "Amount"]), F
def salary():
    b = R.randint(18, 70) * 1000; h = round(b * .4); s = R.choice([2500, 3200, 4100]); pf = round(b * .12); pt = 200; td = R.choice([0, 1850, 3400]); g = b + h + s; de = pf + pt + td
    F = {"employee name": name(), "employee id": f"EMP{R.randint(1000, 9999)}", "designation": R.choice(["Accounts Executive", "Store Supervisor", "Software Engineer", "Field Officer"]), "basic pay": b, "provident fund": pf, "gross earnings": g, "total deductions": de, "net pay": g - de}
    return "SALARY SLIP", f"Himgiri Traders Pvt Ltd, {R.choice(CITY)[0]}", kv(drop([("Employee Name", F["employee name"]), ("Employee ID", F["employee id"]), ("Designation", F["designation"])], F, ["employee name", "employee id", "designation"])) + tab([["Basic Pay", inr(b), "Provident Fund", inr(pf)], ["House Rent Allowance", inr(h), "Professional Tax", inr(pt)], ["Special Allowance", inr(s), "Income Tax", inr(td)], ["Gross Earnings", inr(g), "Total Deductions", inr(de)]], ["Earnings", "Amount", "Deductions", "Amount"]) + kv([("Net Pay", "Rs " + inr(g - de))]), F
def invoice():
    I = [(p, R.randint(1, 12), R.choice([45, 120, 349, 780, 1250, 86.5])) for p in R.sample(["LED Bulb 9W", "Copper Wire 90m", "Switch Board", "Ceiling Fan", "PVC Pipe 1 inch", "Door Hinge", "Paint 1L White", "Cement Bag"], 4)]; tx = round(sum(q * r for _, q, r in I), 2); cg = round(tx * .09, 2); t = round(tx + 2 * cg); ro = round(t - tx - 2 * cg, 2); d = dt(); c = R.choice(CITY)
    F = {"invoice number": f"INV-{R.randint(1000, 99999)}", "invoice date": iso(d), "buyer name": name(), "taxable value": tx, "CGST amount": cg, "round off": ro, "grand total": t, "vehicle number": f"RJ{R.randint(10, 60)} GA {R.randint(1000, 9999)}"}
    return "TAX INVOICE", f"Balaji Electricals, {c[0]}, {c[1]}", kv(drop([("Invoice No", F["invoice number"]), ("Dated", pd(d)), ("Billed to", F["buyer name"]), ("Vehicle No", F["vehicle number"])], F, ["invoice number", "invoice date", "buyer name", "vehicle number"])) + tab([[p, q, inr(r), inr(q * r)] for p, q, r in I], ["Description", "Qty", "Rate", "Amount"]) + tab([["Taxable Value", inr(tx)], ["CGST 9%", inr(cg)], ["SGST 9%", inr(cg)], ["Round Off", inr(ro)], ["Grand Total", inr(t)]]), F
def property_tax():
    a = R.randint(600, 4200); r = R.choice([1.8, 2.4, 3.2]); x = round(a * r, 2); w = R.choice([240, 360.0]); rb = round(x * .05, 2); p = R.choice([0, 175.0]); t = round(x + w + p - rb, 2); d = dt()
    F = {"owner name": name(), "property id": f"W{R.randint(1, 99):02d}-{R.randint(10000, 99999)}", "built up area": a, "property tax": x, "rebate": rb, "total paid": t, "payment date": iso(d), "ward number": str(R.randint(1, 99))}
    return "PROPERTY TAX RECEIPT", f"Nagar Nigam {R.choice(CITY)[0]}", kv(drop([("Owner", F["owner name"]), ("Property ID", F["property id"]), ("Ward No", F["ward number"]), ("Paid on", pd(d))], F, ["owner name", "property id", "ward number", "payment date"])) + tab([["Built up area (sq ft)", inr(a, 0)], ["Property Tax", inr(x)], ["Water Charge", inr(w)], ["Late Penalty", inr(p)], ["Early Rebate", "- " + inr(rb)], ["Total Paid", inr(t)]], ["Particulars", "Value"]), F
def courier():
    w = R.choice([.5, 1.2, 2.75, 5.4]); f = R.choice([90, 145, 260.0]); fu = round(f * .15, 2); g = round((f + fu) * .18, 2); a, b = R.sample(CITY, 2); d = dt()
    F = {"tracking number": "".join(str(R.randint(0, 9)) for _ in range(12)), "sender name": name(), "receiver name": name(), "receiver pin code": f"{b[2]}{R.randint(1, 99):03d}", "booking date": iso(d), "weight in kg": w, "total charge": round(f + fu + g, 2)}
    return "CONSIGNMENT NOTE", "Garuda Express Courier", kv(drop([("Tracking No", F["tracking number"]), ("From", F["sender name"]), ("To", F["receiver name"]), ("Booked on", pd(d))], F, ["tracking number", "sender name", "receiver name", "booking date"]) + [("Origin", a[0]), ("Destination", f"{b[0]} {F['receiver pin code']}"), ("Weight", f"{w} kg")]) + tab([["Freight", inr(f)], ["Fuel Surcharge", inr(fu)], ["GST 18%", inr(g)], ["Total", inr(f + fu + g)]], ["Charge", "Rs"]), F
def land():
    s = R.randint(1, 900); k = R.randint(1, 400); ar = [round(R.uniform(.12, 1.9), 2) for _ in range(3)]; c = R.choice(CITY); d = dt()
    F = {"holder name": name(), "khata number": str(k), "village": R.choice(["Rampura", "Devgaon", "Chandpur", "Kheri Kalan"]), "tehsil": R.choice(["Bassi", "Sanganer", "Haveli", "Mohanlalganj"]), "total area in hectares": round(sum(ar), 2), f"area of survey {s}": ar[0], "issue date": iso(d)}
    return "RECORD OF RIGHTS (COPY)", f"Land Records Office, {c[1]}", kv(drop([("Holder", F["holder name"]), ("Khata No", F["khata number"]), ("Village", F["village"]), ("Tehsil", F["tehsil"])], F, ["holder name", "khata number", "village", "tehsil"])) + tab([[s + i, x, R.choice(["Irrigated", "Rainfed"])] for i, x in enumerate(ar)] + [["Total", f"{sum(ar):.2f}", ""]], ["Survey No", "Area (ha)", "Class"]) + kv([("Issued on", pd(d))]), F

KIND = lambda k, v: "date" if "date" in k else "amount" if isinstance(v, (int, float)) else "text"
SETS = {"practice": [marksheet, power, fees, salary], "exam": [invoice, property_tax, courier, land]}
def css():
    f = R.choice(["Georgia", "Arial", "Courier New", "Times New Roman", "Verdana"]); b = R.choice([0, 1, 1]); return f"body{{font:{R.choice([15,16,17])}px '{f}';margin:{R.randint(24,50)}px;color:#1a1a1a;background:{R.choice(['#fff','#fffdf5','#f7f7f2'])}}}h1{{font-size:22px;text-align:center;margin:4px}}h2{{font-size:17px;text-align:center;font-weight:400;margin:4px 0 18px}}table{{width:100%;border-collapse:collapse;margin:14px 0}}td,th{{border:{b}px solid #555;padding:5px 8px}}.r{{text-align:right}}.l{{text-align:left}}.kv{{display:grid;grid-template-columns:{R.choice(['1fr 1fr','1fr'])};gap:6px 24px;margin:12px 0}}"
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 15; jobs = []
    for s, G in SETS.items():
        os.makedirs(f"data/docs/{s}", exist_ok=True); m = []
        for g in G:
            for j in range(n):
                t, o, b, F = g(); p = f"data/docs/{s}/{g.__name__}_{j:02d}"; open(p + ".html", "w").write(f"<meta charset=utf-8><style>{css()}</style><h1>{t}</h1><h2>{html.escape(o)}</h2>{b}")
                m.append({"img": p + ".png", "type": g.__name__, "fields": [{"key": k.replace("'", "").replace(" ", "_").lower(), "label": k, "kind": KIND(k, v if v is not None else "")} for k, v in F.items()], "gt": {k.replace("'", "").replace(" ", "_").lower(): v for k, v in F.items()}}); jobs.append(p)
        json.dump(m, open(f"data/docs/{s}.json", "w"), indent=0)
    print(len(jobs), "documents written")
