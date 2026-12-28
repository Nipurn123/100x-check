"""Repeats every number in the report.

    python reproduce.py            from the saved Patram answers, about a minute, no GPU, no download
    python reproduce.py --live 5   asks a running Patram server again for 5 pages of each set and compares with the saved answers

The decision (trees and limits) is in verify/trust.json. They were learned on the practice sets only and frozen before the exams were scored."""
import argparse, collections, concurrent.futures as cf, hashlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
# (title, sets, what the reader should know)
EXAMS = [
    ("Healthcare, insurance and loans", ["exam/life"], "six kinds of paper never practised on, two thirds photographed or photocopied"),
    ("Any paper", ["exam/mixed", "fresh/mixed"], "every sort of page from a public benchmark: charts, forms, notices, tables"),
    ("Indian papers", ["exam/indian", "exam/gst", "fresh/indian", "exam/regional", "exam/trick"], "bills, invoices, land and tax papers; Hindi and Kannada; planted false instructions"),
    ("Public receipt benchmarks", ["exam/receipts", "exam/bills", "fresh/receipts", "fresh/bills"], "SROIE (Malaysia) and CORD (Indonesia), all official test pages and 220 sealed ones"),
    ("Phone photos", ["exam/photos", "fresh/photos"], "crumpled Portuguese invoices photographed by hand"),
    ("Korean", ["fresh/korean"], "100 receipts in a language Patram's own card does not list"),
    ("Twenty-seven more languages", ["fresh/tongues", "fresh/tongues2"], "simple shop bills we made, eight per language"),
    ("Thirty-three more kinds of paper", ["fresh/kinds"], "tickets, letters, certificates, labels, slips: simple papers we made, four per kind"),
    ("Real papers from the USA and Russia", ["real/usa", "real/russia"], "100 contracts for TV spots, 80 speckled till receipts"),
    ("Damaged on purpose", ["stress/trick", "stress/cut", "stress/blur", "stress/small", "stress/tilt", "stress/faded", "stress/photocopy"], "the same 40 receipts, damaged seven ways"),
]
# plain names for the kinds of paper, as shown on the screen. Every kind we tested is listed, good or bad.
KINDS = {"receipts": "Shop receipts", "bills": "Restaurant receipts", "portugal": "Crumpled invoices, phone photos", "pt": "Crumpled invoices, phone photos", "classic": "GST invoices", "minimal": "GST invoices", "handwritten": "Handwriting-style invoices", "thermal": "Thermal-paper invoices",
         "hindi": "Hindi invoices", "kannada": "Kannada invoices", "trick": "Invoices with a planted lie", "korean": "Korean receipts", "us_contract": "US advertising contracts", "russian_real": "Russian till receipts, speckled", **{x: "Shop bills in 27 languages" for x in "assamese odia nepali konkani maithili sanskrit dogri bodo santali manipuri sindhi kashmiri tamil telugu bengali marathi gujarati malayalam punjabi urdu french german spanish japanese chinese arabic russian".split()},
         **{'train_ticket': 'Train tickets', 'bus_ticket': 'Bus tickets', 'boarding_pass': 'Boarding passes', 'movie_ticket': 'Cinema tickets', 'parking_slip': 'Parking slips', 'hotel_bill': 'Hotel bills', 'petrol_bill': 'Petrol bills', 'water_bill': 'Water bills', 'gas_bill': 'Gas bills', 'phone_bill': 'Phone bills', 'rent_receipt': 'Rent receipts', 'offer_letter': 'Job offer letters', 'experience_letter': 'Experience certificates', 'school_leaving': 'School leaving certificates', 'admit_card': 'Exam admit cards', 'library_slip': 'Library slips', 'wedding_card': 'Wedding invitations', 'traffic_fine': 'Traffic fines', 'vehicle_service': 'Vehicle service bills', 'pollution_cert': 'Pollution certificates', 'farm_receipt': 'Farm sale slips', 'ration_slip': 'Ration receipts', 'purchase_order': 'Purchase orders', 'lorry_receipt': 'Lorry receipts', 'packing_list': 'Packing lists', 'warranty_card': 'Warranty cards', 'product_label': 'Product labels', 'shipping_label': 'Parcel labels', 'tender_notice': 'Tender notices', 'meeting_notice': 'Meeting notices', 'work_card': 'Village work cards', 'menu_card': 'Menus', 'donation_receipt': 'Donation receipts'}, "invoice": "Tax invoices", "property_tax": "Property tax bills", "courier": "Courier slips", "land": "Land records",
         "hospital_bill": "Hospital bills", "lab_report": "Lab reports", "discharge": "Discharge summaries", "claim_form": "Insurance claim forms", "policy": "Insurance policies", "loan": "Loan forms",
         "commercial_lease_agreement": "Lease agreements", "delivery_note": "Delivery notes", "equipment_inspection": "Inspection reports", "form": "Other forms", "scanned_form": "Other forms", "form_1040": "US tax returns", "glossary": "Glossaries and lists", "list": "Glossaries and lists", "table": "Tables",
         "patent": "Patents", "pay_in_sheet": "Pay-in sheets", "petition_form": "Petition forms", "photo_nutrition": "Food labels, photos", "photo_receipt": "Receipts, photos", "proxy_voting": "Voting forms", "shift_schedule": "Shift schedules", "shipping_invoice": "Shipping invoices",
         "chart": "Charts", "photo_chart": "Charts", "earnings_report": "Reports and slides", "slides": "Reports and slides", "math_vqa": "Reports and slides"}
def score(s):
    from eval.score import values
    import check
    T, n, m = values(s)
    for t in T: t["hard"] = bool(t["x"] and t["status"] != "can't read" and check.hard(None, t["x"]))
    return s, [{k: v for k, v in t.items() if k != "x"} for t in T], n, m
def saved():
    from eval.score import HEAD, left_out, line
    t0 = time.time(); sets = [s for _, S, _ in EXAMS for s in S]
    n = min(8, os.cpu_count() or 2); print(f"Scoring {len(sets)} sets of papers with {n} processors. No GPU, no download.", flush=True); D = {}
    big = sorted(sets, key=lambda s: -os.path.getsize(f"runs/{s.replace('/', '_')}.jsonl") if os.path.exists(f"runs/{s.replace('/', '_')}.jsonl") else 0)
    with cf.ProcessPoolExecutor(n) as ex:
        for k, w in enumerate(cf.as_completed([ex.submit(score, s) for s in big]), 1): r = w.result(); D[r[0]] = r[1:]; print(f"  {k} of {len(sets)} done: {r[0]}, {r[2]} papers, {time.time()-t0:.0f} s", flush=True)
    R = {s: D[s] for s in sets if D[s][0]}
    print("limits file", hashlib.sha256(open("verify/trust.json", "rb").read()).hexdigest()[:12]); print("\n" + HEAD); out = {}; K = {}
    for title, S, about in EXAMS:
        A = [t for s in S if s in R for t in R[s][0]]
        if not A: print(f"\n{title}: not read yet"); continue
        print(f"\n{title}: {about}")
        for s in S:
            if s not in R: print("  " + s, "not read yet"); continue
            T, n, m = R[s]; print(line("  " + s, T) + left_out(s, n, m))
            for by in ("type", "damage"):
                k = collections.defaultdict(list); [k[str(t[by])].append(t) for t in T]
                if 1 < len(k) <= 30 and not (by == "damage" and s != "exam/life"): [print(line("      " + x, v)) for x, v in sorted(k.items(), key=lambda z: -len(z[1]))]
        if len(S) > 1: print(line("  together", A))
        a = [t for t in A if t["status"] == "accept"]; out[title] = dict(about=about, pages=len({(t["set"], t["id"]) for t in A}), values=len(A), accepted=len(a), wrong=sum(not t["right"] for t in a), answer_right=sum(t["right"] for t in A))
        for t in A:
            if t["set"].startswith("stress"): continue
            k = K.setdefault(KINDS[t["type"]], dict(pages=set(), values=0, accepted=0, wrong=0, right=0)); k["pages"].add((t["set"], t["id"])); k["values"] += 1; k["right"] += t["right"]; k["accepted"] += t["status"] == "accept"; k["wrong"] += t["status"] == "accept" and not t["right"]
    E = [t for s in R if not s.startswith("stress") for t in R[s][0]]; N = [t for t in E if t["set"] in ("fresh/indian", "fresh/bills", "fresh/receipts", "fresh/mixed", "fresh/photos", "fresh/korean")]; L8 = [t for t in E if t["set"] in ("fresh/tongues", "fresh/tongues2", "fresh/kinds", "real/usa", "real/russia")]; RL = [t for t in E if t["set"] in ("exam/receipts", "fresh/receipts", "exam/bills", "fresh/bills", "exam/photos", "fresh/photos", "real/usa", "real/russia")]; print("\n" + line("ALL EXAMS, damaged receipts not in", E))
    import check
    def at(T, lim): a = [t for t in T if t["status"] != "can't read" and not t["hard"] and t["trust"] >= lim]; return len(a), sum(not t["right"] for t in a)
    def brief(T): return dict(pages=len({(t["set"], t["id"]) for t in T}), values=len(T), patram_right=sum(t["right"] for t in T), alone_wrong=sum(t["v"] is not None and not t["right"] for t in T), **{m: dict(zip(("accepted", "wrong"), at(T, l))) for m, l in check.TRUST["limits"].items()})
    ih = [t for t in E if t["set"] in ("exam/life", "exam/indian", "exam/gst", "exam/trick", "fresh/indian")]; num = [t for t in E if not (t["name"] or "name" in t["label"].lower() or "address" in t["label"].lower())]; M = {"all": brief(E), "sealed": brief(N), "later": brief(L8), "real": brief(RL), "sealed_indian": brief([t for t in N if t["set"] == "fresh/indian"]), "korean": brief([t for t in N if t["set"] == "fresh/korean"]), "indian_health": brief(ih), "indian_health_numbers": brief([t for t in ih if t in num]), "numbers": brief(num), "names": brief([t for t in E if t not in num]) if False else brief([t for t in E if t["name"] or "name" in t["label"].lower() or "address" in t["label"].lower()])}
    for n, b in M.items():
        if b["values"]: print(f"{n:22}{b['pages']:6} pages{b['values']:7} values   " + "   ".join(f"{m}: {b[m]['accepted']/b['values']:.1%} accepted, {1-b[m]['wrong']/max(b[m]['accepted'],1):.2%} right" for m in check.TRUST["limits"]))
    lo, hi = .30, 1.0; ps = sorted((t["trust"] for t in E if t["status"] != "can't read" and not t["hard"]), reverse=True); curve = []
    for i in range(101): q = ps[min(int(len(E) * (.35 + .62 * i / 100)), len(ps) - 1)]; curve.append([*at(E, q), round(q, 6)])
    G = {}
    for t in E: G.setdefault((t["set"], t["id"]), []).append(t)
    papers = dict(tested=len(G), alone=sum(any(t["v"] is not None and not t["right"] for t in v) for v in G.values()), ours=sum(any(t["status"] == "accept" and not t["right"] for t in v) for v in G.values()), untouched=sum(all(t["status"] == "accept" for t in v) for v in G.values()))
    print(f"\nCounted by paper: {papers['tested']:,} papers. With at least one wrong answer nobody was warned about: Patram alone {papers['alone']}, 100X Check {papers['ours']}. No person needed at all: {papers['untouched']}.")
    print(f"Counted by value: {len(E):,} values. Wrong ones let in: Patram alone {M['all']['alone_wrong']}, 100X Check {M['all']['careful']['wrong']}.")
    json.dump(dict(papers=papers, modes=M, limits=check.TRUST["limits"], curve=curve), open("results/modes.json", "w"), indent=1)
    K = sorted((dict(kind=n, **{**k, "pages": len(k["pages"])}) for n, k in K.items()), key=lambda k: -k["accepted"] / k["values"])
    D = []          # the same 40 receipts, whole and damaged
    if "exam/receipts" in R:
        ids = {r["source"] for r in json.load(open("data/stress/trick.json"))}; Z = [("not damaged", [t for t in R["exam/receipts"][0] if t["id"] in ids])] + [(s.split("/")[1], R[s][0]) for s in R if s.startswith("stress")]
        for n, T in Z: a = [t for t in T if t["status"] == "accept"]; D.append(dict(damage=n, values=len(T), right=sum(t["right"] for t in T), accepted=len(a), wrong=sum(not t["right"] for t in a)))
    json.dump(dict(exams=out, kinds=K, damage=D), open("results/results.json", "w"), indent=1)
    md = ["| exam | pages | values | accepted by itself | wrong among accepted | right when accepted |", "|---|---|---|---|---|---|"] + [f"| **{n}**, {o['about']} | {o['pages']} | {o['values']:,} | {o['accepted']/o['values']:.0%} | {o['wrong']} | {1-o['wrong']/o['accepted']:.2%} |" for n, o in out.items()]
    md += ["", f"By kind of paper, all {len(K)} we tested:", "", "| kind of paper | pages | values | accepted by itself | wrong among accepted |", "|---|---|---|---|---|"] + [f"| {k['kind']} | {k['pages']} | {k['values']} | {k['accepted']/k['values']:.0%} | {k['wrong']} |" for k in K]
    r = open("README.md").read(); i, j = r.index("<!--RESULTS-->") + 14, r.index("<!--/RESULTS-->"); open("README.md", "w").write(r[:i] + "\n" + "\n".join(md) + "\n" + r[j:])
    print(f"\n{len(K)} kinds of paper. Written to results/results.json and README.md, {time.time()-t0:.0f} s")
def live(k):
    import re
    from PIL import Image, ImageOps
    from eval.score import readings
    from eval.sets import rows
    from verify import general as G
    from verify.client import ask
    same = n = 0; squeeze = lambda z: re.sub(r"\s+", " ", z).strip()
    for _, S, _ in EXAMS:
        for s in S[:2]:
            R = readings(s); P = [p for p in rows(s) if p["id"] in R and os.path.exists(p["img"])][:k]
            if not P: print(f"{s:16} pictures not here, see data/README.md"); continue
            with cf.ThreadPoolExecutor(4) as ex: O = list(ex.map(lambda p: G.extract(ImageOps.exif_transpose(Image.open(p["img"])).convert("RGB"), p["fields"], ask), P))
            g = sum(squeeze(o["text"]) == squeeze(R[p["id"]]["extract"]["text"]) for p, o in zip(P, O)); same += g; n += len(P); print(f"{s:16} {g} of {len(P)} answers the same as the saved ones", flush=True)
    print(f"\n{same} of {n} the same. Patram always gives its single best answer, but the server rounds a little differently when it is busy, so a few can differ.")
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--live", type=int, metavar="PAGES"); a = a.parse_args(); os.makedirs("results", exist_ok=True); live(a.live) if a.live else saved()
