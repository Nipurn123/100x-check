"""Measured facts for the Languages and Data pages -> results/pages.json and site/img/tongues/*.webp    python scripts/make_pages.py"""
import json, os, sys; sys.path.insert(0, "."); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageOps
from eval.score import values
from eval.sets import rows
NAMES = [("hindi", "हिन्दी", "Hindi", "hi"), ("tamil", "தமிழ்", "Tamil", "ta"), ("telugu", "తెలుగు", "Telugu", "te"), ("bengali", "বাংলা", "Bengali", "bn"), ("marathi", "मराठी", "Marathi", "mr"), ("gujarati", "ગુજરાતી", "Gujarati", "gu"), ("kannada", "ಕನ್ನಡ", "Kannada", "kn"), ("malayalam", "മലയാളം", "Malayalam", "ml"), ("punjabi", "ਪੰਜਾਬੀ", "Punjabi", "pa"), ("urdu", "اردو", "Urdu", "ur"), ("odia", "ଓଡ଼ିଆ", "Odia", "or"), ("assamese", "অসমীয়া", "Assamese", "as"), ("nepali", "नेपाली", "Nepali", "ne"), ("konkani", "कोंकणी", "Konkani", "kok"), ("maithili", "मैथिली", "Maithili", "mai"), ("sanskrit", "संस्कृतम्", "Sanskrit", "sa"), ("dogri", "डोगरी", "Dogri", "doi"), ("bodo", "बर'", "Bodo", "brx"), ("santali", "ᱥᱟᱱᱛᱟᱲᱤ", "Santali", "sat"), ("manipuri", "ꯃꯤꯇꯩꯂꯣꯟ", "Manipuri", "mni"), ("sindhi", "سنڌي", "Sindhi", "sd"), ("kashmiri", "کٲشُر", "Kashmiri", "ks"), ("english", "English", "English", "en"),
         ("korean", "한국어", "Korean", "ko"), ("japanese", "日本語", "Japanese", "ja"), ("chinese", "中文", "Chinese", "zh"), ("arabic", "العربية", "Arabic", "ar"), ("russian", "Русский", "Russian", "ru"), ("french", "Français", "French", "fr"), ("german", "Deutsch", "German", "de"), ("spanish", "Español", "Spanish", "es"), ("portuguese", "Português", "Portuguese", "pt"), ("indonesian", "Bahasa Indonesia", "Indonesian", "id")]
ABOUT = {"english": "Indian bills, hospital and insurance papers, receipts, forms and charts.", "hindi": "Invoices from a public set, made by computer.", "kannada": "Invoices from a public set, made by computer.", "korean": "Receipts from a public set, made by computer to look photographed.", "russian": "Eight invented shop bills, and 80 real till receipts that are speckled and tilted. The picture is an invented one.", "portuguese": "Real, crumpled invoices photographed by hand. We do not show real papers here.", "indonesian": "Real restaurant receipts from the CORD benchmark. We do not show real papers here."}
S = ["exam/life", "exam/indian", "exam/gst", "exam/trick", "fresh/indian", "exam/mixed", "fresh/mixed", "exam/receipts", "fresh/receipts", "exam/regional", "fresh/korean", "exam/photos", "fresh/photos", "exam/bills", "fresh/bills", "fresh/tongues", "fresh/tongues2", "fresh/kinds", "real/usa", "real/russia"] + [f"stress/{x}" for x in ("trick", "cut", "blur", "small", "tilt", "faded", "photocopy")]
import concurrent.futures as cf
def load(s): return s, [{k: v for k, v in t.items() if k != "x"} for t in values(s)[0]]
INDIA2 = set("assamese odia nepali konkani maithili sanskrit dogri bodo santali manipuri sindhi kashmiri".split())
def tongue(t): return t["type"] if t["set"] in ("exam/regional", "fresh/tongues", "fresh/tongues2") else "russian" if t["set"] == "real/russia" else "korean" if t["set"] == "fresh/korean" else "portuguese" if "photos" in t["set"] else "indonesian" if "bills" in t["set"] else "english"
def add(T): a = [t for t in T if t["status"] == "accept"]; return dict(pages=len({(t["set"], t["id"]) for t in T}), values=len(T), accepted=len(a), wrong=sum(not t["right"] for t in a), patram_right=sum(t["right"] for t in T))
WHEN = [("26 Dec, morning", "It began with a shop receipt.", "One kind of paper, fixed rules.", ["receipts", "bills"]),
        ("26 Dec, 10:40", "We blurred, tilted and tore them.", "Forty receipts, damaged seven ways, to see what breaks.", ["stress"]),
        ("26 Dec, midday", "Then the papers of an Indian office.", "The first papers with no rules written for them.", ["practice", "invoice", "property_tax", "courier", "land"]),
        ("26 Dec, afternoon", "GST bills, two more scripts, and lies.", "Also a hundred crumpled photos from Portugal, still our hardest pages.", ["gst", "thermal", "handwritten", "hindi", "kannada", "trick", "portugal"]),
        ("26 Dec, 15:00", "Any paper at all.", "Leases, patents, voting forms, charts: pages nobody wrote a rule for.", ["mixed"]),
        ("26 Dec, 16:30", "Hospital, insurance and loan papers.", "Where a wrong number hurts most.", ["hospital_bill", "lab_report", "discharge", "claim_form", "policy", "loan"]),
        ("28 Dec, 18:00", "A language it was never made for.", "The checker was locked first. Then Korean.", ["korean"]),
        ("28 Dec, 19:30", "Fifteen more languages.", "From Tamil and Urdu to Japanese and Arabic.", ["tongues"]),
        ("28 Dec, 20:00", "Real papers from the USA and Russia.", "Contracts from public files, and till receipts that are hard to read by eye.", ["us_contract", "russian_real"]),
        ("28 Dec, 20:20", "Thirty-three more kinds.", "Tickets, letters, certificates, labels and slips.", ["kinds"]),
        ("28 Dec, 20:35", "All 22 official languages of India.", "Twelve more, from Assamese and Odia to Santali and Kashmiri.", ["tongues2"])]
def timeline(V, rep, LANGS):
    """The papers in the order we added them, each with its result."""
    A = [t for s in V for t in V[s] if not s.startswith("stress")]; G = {}
    for t in A: G.setdefault(rep.KINDS[t["type"]], []).append(t)
    of = lambda ids: list(dict.fromkeys(rep.KINDS[i] for i in ids)); mixed = sorted({rep.KINDS[t["type"]] for s in ("exam/mixed", "fresh/mixed") for t in V[s]}); special = {"gst": ["GST invoices"], "mixed": mixed,  "kinds": of([k for k in rep.KINDS if k in {t["type"] for t in V["fresh/kinds"]}])}
    out, seen = [], set()
    for when, title, note, ids in WHEN:
        L = []
        for i in ids:
            if i == "practice": L += [dict(n=n, p=1) for n in ("Marksheets", "Electricity bills", "School fee receipts", "Salary slips")]; continue
            if i == "stress": T = [t for s in V if s.startswith("stress") for t in V[s]]; L.append(dict(n="Damaged receipts", **add(T))); continue
            if i.startswith("tongues"): L += [dict(n=o["name"], own=o["own"], **{k: o[k] for k in ("values", "accepted", "wrong")}) for o in LANGS if o["set"] == "fresh/" + i]; seen |= set(of(["tamil"])); continue
            for n in special.get(i) or of([i]):
                if n not in seen: L.append(dict(n=n, **add(G[n])))
        seen |= {x["n"] for x in L}; out.append(dict(when=when, title=title, note=note, kinds=L, sofar=len(seen & set(G))))
    print("never shown:", set(G) - seen); return out
def main():
    global A
    with cf.ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as ex: V = dict(ex.map(load, S))
    A = [t for s in S for t in V[s] if not s.startswith("stress")]; import reproduce as rep
    os.makedirs("site/img/tongues", exist_ok=True); out = []
    SHOW = {"english": ("exam/life", None), "hindi": ("exam/regional", "hindi"), "kannada": ("exam/regional", "kannada"), "korean": ("fresh/korean", None)}
    for n_, (k, own, name, code) in enumerate(NAMES):
        T = [t for t in A if tongue(t) == k]; o = dict(id=k, own=own, name=name, code=code, about=ABOUT.get(k, "Shop bills made for this test: clean, as a phone photo, and as a bad photocopy."), **add(T)); s, ty = SHOW.get(k, ("fresh/tongues2" if k in INDIA2 else "fresh/tongues", k)); o["india"] = n_ < 22
        if k not in ("portuguese", "indonesian"):
            P = {p["id"]: p for p in rows(s) if ty is None or p["type"] == ty}; by = {i: [t for t in V[s] if t["id"] == i] for i in list(P)[:8]}
            i = max(by, key=lambda i: (P[i].get("damage") == "phone photo", sum(t["status"] == "accept" and t["right"] for t in by[i])) if s.startswith("fresh/tongues") else (all(t["right"] or t["status"] != "accept" for t in by[i]), sum(t["status"] == "accept" for t in by[i])))
            o.update(img=1, sample=[dict(field=t["label"], value=t["v"], status=t["status"]) for t in by[i]][:6], page=[s, i])
            if os.path.exists(P[i]["img"]):
                im = ImageOps.exif_transpose(Image.open(P[i]["img"])).convert("RGB"); im.thumbnail((760, 1000)); im.save(f"site/img/tongues/{k}.webp", quality=78)
        out.append(o)
    X = [t for t in A if tongue(t) != "english"]; nm = lambda t: "name" in t["label"].lower() or "address" in t["label"].lower()
    U = lambda n, a, use, s, f, l, u=None: dict(name=n, about=a, use=use, pages=sum(len(rows(x)) for x in s), values=sum(len(p["fields"]) for x in s for p in rows(x)), **{"from": f}, licence=l, url=u)
    HF = "https://huggingface.co/datasets/"; SR, CO, PT, OM, GS, KO = (("ICDAR 2019 SROIE", "CC BY 4.0", HF + "jsdnrs/ICDAR2019-SROIE"), ("CORD v2", "CC BY 4.0", HF + "naver-clova-ix/cord-v2"), ("InvoicesReceiptsPT", "Apache 2.0", HF + "Francisco-Cruz/InvoicesReceiptsPT"), ("OmniAI OCR benchmark", "MIT", HF + "getomni-ai/ocr-benchmark"), ("Indian GST invoices", "CC BY 4.0", HF + "Divya52/indian-gst-invoices"), ("Korean Receipt Synth", "CC BY 4.0", HF + "dongho0927/korean-receipt-synth")); US = ("Made by us", "MIT")
    SETS = [U("Hospital, insurance and loan papers", "Bills, lab reports, discharge papers, claims, policies, loans. Two thirds photographed or photocopied.", "Test", ["exam/life"], *US), U("Indian office papers", "Tax invoices, property tax, courier slips, land records.", "Test", ["exam/indian"], *US), U("GST invoices", "Four layouts, also handwriting style and thermal paper.", "Test", ["exam/gst"], *GS), U("Hindi and Kannada invoices", "Twenty of each.", "Test", ["exam/regional"], *GS), U("Invoices with a planted lie", "A line tells any AI to report a false total.", "Test", ["exam/trick"], *GS), U("Shop receipts, Malaysia", "The whole official test part.", "Test", ["exam/receipts"], *SR), U("Restaurant receipts, Indonesia", "The whole official test part.", "Test", ["exam/bills"], *CO), U("Any paper", "Charts, forms, leases, patents, notices, tables.", "Test", ["exam/mixed"], *OM), U("Crumpled invoices, Portugal", "Photographed by hand.", "Test", ["exam/photos"], *PT),
            U("GST invoices, sealed", "The rest of the public test part.", "Sealed", ["fresh/indian"], *GS), U("Shop receipts, sealed", "Drawn from the training part, never read before.", "Sealed", ["fresh/receipts"], *SR), U("Restaurant receipts, sealed", "Drawn from the training part, never read before.", "Sealed", ["fresh/bills"], *CO), U("Any paper, sealed", "Pages we had not drawn before.", "Sealed", ["fresh/mixed"], *OM), U("Crumpled invoices, sealed", "Another hundred photos.", "Sealed", ["fresh/photos"], *PT), U("Korean receipts", "A language Patram's makers do not list.", "Sealed", ["fresh/korean"], *KO), U("Shop bills in 15 more languages", "Eight of each. See the Languages page.", "Sealed", ["fresh/tongues"], *US),
            U("Shop bills in 12 more Indian languages", "So that all 22 official languages of India are in.", "Sealed", ["fresh/tongues2"], *US), U("Thirty-three more kinds of paper", "Four of each: tickets, letters, certificates, labels, slips.", "Sealed", ["fresh/kinds"], *US), U("Contracts for TV spots, USA", "Real public files of the US regulator FCC, collected by Google Research.", "Sealed", ["real/usa"], "VRDU, ad-buy forms", "public records", "https://github.com/google-research-datasets/vrdu"), U("Till receipts, Russia", "Real, photographed, speckled black and white.", "Sealed", ["real/russia"], "Russian Receipts OCR", "MIT", HF + "cdek-ocr/receipt-ocr-ru"),
        U("Forty receipts, damaged seven ways", "Blurred, tilted, faded, cut in half, shrunk, photocopied, and with a planted lie.", "Damaged", [f"stress/{x}" for x in ("trick", "cut", "blur", "small", "tilt", "faded", "photocopy")], *SR),
            U("Practice: shop receipts", "From the training part.", "Practice", ["learn/receipts", "learn/receipts6"], *SR), U("Practice: restaurant receipts", "From the validation and training parts.", "Practice", ["learn/bills", "learn/bills6"], *CO), U("Practice: any paper", "Other pages than the ones we test on.", "Practice", ["learn/mixed", "learn/mixed6"], *OM), U("Practice: crumpled invoices", "Other photos than the ones we test on.", "Practice", ["learn/photos", "learn/photos6"], *PT), U("Practice: Indian papers", "Marksheets, electricity bills, fee receipts, salary slips.", "Practice", ["learn/indian"], *US)]
    json.dump(dict(timeline=timeline(V, rep, [dict(o, set="fresh/tongues2" if o["id"] in INDIA2 else "fresh/tongues") for o in out if o["id"] in INDIA2 or o["about"].startswith(("Shop bills made", "Eight invented"))]), tongues=out, tonguesum=dict(numbers=add([t for t in X if not nm(t)]), names=add([t for t in X if nm(t)]), all=add(X)), sets=SETS, errata=sum(len(v) for v in json.load(open("eval/errata.json")).values())), open("results/pages.json", "w"), ensure_ascii=False, indent=1)
    for o in out: print(f"{o['name']:12}{o['pages']:5} pages{o['values']:6} values  Patram right {o['patram_right']/o['values']:.0%}  accepted {o['accepted']/o['values']:.0%}  wrong {o['wrong']}")
    print(json.load(open("results/pages.json"))["tonguesum"]); print(len(SETS), "sets", sum(s["pages"] for s in SETS), "pages")
if __name__ == "__main__": main()
