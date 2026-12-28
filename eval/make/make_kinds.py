"""Thirty-three more kinds of paper, four of each. Every person, number and company is invented. For testing only, never for learning.
   python eval/make/make_kinds.py (needs Chrome)    then on the reading machine: python eval/make/make_kinds.py damage"""
import html, json, os, random, subprocess, sys, concurrent.futures as cf
OUT = "data/v6/kinds"; CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; H = html.escape
FN = "Aarav Ishita Kabir Nandini Rohit Fatima Devansh Lakshmi Joseph Harpreet Ananya Imran Sunita Vivek Meghna Tashi".split(); LN = "Sharma Iyer Khan Patel Reddy Das Thomas Gill Nair Joshi Bose Kulkarni Yadav Pillai Lepcha Mehra".split(); CITY = "Jaipur Pune Kochi Lucknow Bhopal Guwahati Indore Mysuru Nagpur Ranchi Surat Madurai".split()
def inr(x, d=2):
    s = f"{x:.{d}f}"; a, _, b = s.partition("."); h, t = a[:-3], a[-3:]; g = []
    while h: g.insert(0, h[-2:]); h = h[:-2]
    return ",".join(g + [t]) + ("." + b if b else "")
def V(R, t):
    """One value of type t -> (as printed, right answer, kind)"""
    a, _, b = t.partition(":")
    if a == "name": v = f"{R.choice(FN)} {R.choice(LN)}"; return v, v, "text"
    if a == "city": v = R.choice(CITY); return v, v, "text"
    if a == "one": v = R.choice(b.split("|")); return v, v, "text"
    if a == "code": v = "".join(R.choice("ABCDEFGHJKLMNPRSTUVWXYZ") if c == "A" else str(R.randint(0, 9)) if c == "9" else c for c in b); return v, v, "text"
    if a == "date": d, m, y = R.randint(13, 28), R.randint(1, 12), R.choice([2025, 2026]); f = R.choice(["{0:02}/{1:02}/{2}", "{0} {3} {2}", "{0:02}-{1:02}-{2}"]); return f.format(d, m, y, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[m - 1]), f"{y}-{m:02}-{d:02}", "date"
    if a == "time": h, m = R.randint(6, 21), R.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]); v = f"{h:02}:{m:02}"; return v, v, "text"
    lo, hi = map(int, b.split("-")); n = R.randint(lo, hi)
    if a == "rs": return R.choice(["Rs ", "₹ ", "Rs. "]) + inr(n + R.choice([0, 0, .5]), 2), None, "amount"
    if a == "int": return str(n), n, "amount"
    if a == "dec": n = round(n + R.randint(1, 99) / 100, 2); return f"{n:.2f}", n, "amount"
# kind: (title, issued by, look, [(name on the paper, type)])       look: form, slip, ticket, letter, frame, label
K = {
 "train_ticket": ("Reserved Ticket", "Bharat Rail Seva (specimen)", "ticket", [("Booking No", "code:9999-999999"), ("Train No", "code:12999"), ("Passenger", "name"), ("From", "city"), ("To", "city"), ("Journey Date", "date"), ("Coach", "code:S9"), ("Berth", "int:1-72"), ("Fare", "rs:180-2400")]),
 "bus_ticket": ("Bus Ticket", "Deccan Star Travels", "slip", [("Ticket No", "code:DS-99999"), ("From", "city"), ("To", "city"), ("Travel Date", "date"), ("Departure Time", "time"), ("Seat No", "code:L99"), ("Fare", "rs:220-1900")]),
 "boarding_pass": ("Boarding Pass", "AeroSaral", "ticket", [("Passenger Name", "name"), ("Flight", "code:AS 999"), ("From", "city"), ("To", "city"), ("Date", "date"), ("Boarding Time", "time"), ("Gate", "code:9A"), ("Seat", "code:19C")]),
 "movie_ticket": ("Admit One", "Rajmahal Talkies", "slip", [("Movie", "one:Monsoon Express|The Last Mango|Paper Moon|Kite Season"), ("Screen", "int:1-6"), ("Show Time", "time"), ("Date", "date"), ("Seats", "code:F9, F1"), ("Total", "rs:180-900")]),
 "parking_slip": ("Parking Slip", "City Centre Parking", "slip", [("Token No", "int:1000-9900"), ("Vehicle No", "code:RJ 14 AA 9999"), ("Entry Time", "time"), ("Date", "date"), ("Amount Paid", "rs:20-240")]),
 "hotel_bill": ("Guest Bill", "Hotel Neem Tree", "form", [("Guest Name", "name"), ("Room No", "int:101-520"), ("Check-in Date", "date"), ("Room Charges", "rs:1800-9800"), ("Food Charges", "rs:240-3600"), ("Bill No", "code:HNT/9999"), ("Amount Payable", "rs:2600-14800")]),
 "petrol_bill": ("Fuel Receipt", "Shakti Fuel Station", "slip", [("Receipt No", "code:999999"), ("Fuel Type", "one:Petrol|Diesel|CNG"), ("Litres", "dec:3-48"), ("Rate per Litre", "dec:88-109"), ("Vehicle No", "code:MH 12 AA 9999"), ("Amount", "rs:400-5200"), ("Date", "date")]),
 "water_bill": ("Water Supply Bill", "Nagar Jal Board", "form", [("Consumer No", "code:W-9999999"), ("Consumer Name", "name"), ("Units Used", "int:6-78"), ("Bill Date", "date"), ("Arrears", "rs:0-900"), ("Amount Payable", "rs:140-2600")]),
 "gas_bill": ("Piped Gas Bill", "Urja City Gas", "form", [("Customer ID", "code:UG9999999"), ("Customer Name", "name"), ("Gas Used (SCM)", "dec:8-60"), ("Due Date", "date"), ("Total Amount Due", "rs:320-3400")]),
 "phone_bill": ("Monthly Statement", "Saathi Mobile", "form", [("Account No", "code:9999999999"), ("Plan Name", "one:Family 599|Saver 299|Unlimited 799"), ("Data Used (GB)", "dec:4-140"), ("Bill Date", "date"), ("Amount Due", "rs:299-1899")]),
 "rent_receipt": ("Rent Receipt", "", "letter", [("Received from", "name"), ("House", "code:Flat 99, Block A"), ("Month", "one:April 2026|May 2026|June 2026|July 2026"), ("Rent Amount", "rs:6000-42000"), ("Paid on", "date"), ("Landlord", "name")]),
 "offer_letter": ("Offer of Employment", "Bluepeak Textiles Pvt Ltd", "letter", [("Candidate", "name"), ("Position", "one:Accounts Assistant|Store Manager|Field Engineer|Graphic Designer"), ("Joining Date", "date"), ("Annual Salary", "rs:240000-1180000"), ("Work Location", "city")]),
 "experience_letter": ("Experience Certificate", "Sunrise Tools and Dies", "frame", [("Employee", "name"), ("Designation", "one:Machine Operator|Clerk|Supervisor|Driver"), ("Joined on", "date"), ("Employee Code", "code:STD-999"), ("Signed by", "name")]),
 "school_leaving": ("School Leaving Certificate", "Vidya Niketan High School", "frame", [("Name of Student", "name"), ("Admission No", "code:9999/26"), ("Last Class Attended", "one:Class 8|Class 9|Class 10|Class 12"), ("Date of Leaving", "date"), ("Conduct", "one:Good|Very Good|Excellent"), ("Father's Name", "name")]),
 "admit_card": ("Examination Admit Card", "State Skill Examination Board", "form", [("Candidate Name", "name"), ("Roll No", "code:99999999"), ("Exam Centre", "one:Govt College, Block 2|Model School, Hall A|Polytechnic, Room 14"), ("Exam Date", "date"), ("Reporting Time", "time"), ("Subject", "one:General Awareness|Mathematics|Electrician Trade")]),
 "library_slip": ("Book Issue Slip", "Sarojini Public Library", "slip", [("Member No", "code:SPL9999"), ("Book Title", "one:Rivers of the East|A Short History of Salt|The Clay Cart|Birds at Noon"), ("Issue Date", "date"), ("Fine per Day", "rs:1-5")]),
 "wedding_card": ("Wedding Invitation", "With the blessings of our families", "frame", [("Bride", "name"), ("Groom", "name"), ("Wedding Date", "date"), ("Venue", "one:Lotus Garden, Lake Road|Shubh Mangal Hall, Station Road|Hotel Amber Court"), ("Dinner Time", "time")]),
 "traffic_fine": ("Traffic Violation Notice", "City Traffic Office (specimen)", "form", [("Notice No", "code:TV999999"), ("Vehicle No", "code:KA 05 AA 9999"), ("Offence", "one:Jumping a red light|No helmet|Wrong parking|Over speeding"), ("Date of Offence", "date"), ("Place", "one:MG Road Circle|Old Bus Stand|Ring Road Exit 4"), ("Fine Amount", "rs:200-2000")]),
 "vehicle_service": ("Vehicle Service Invoice", "Speedline Motors", "form", [("Job Card No", "code:JC-99999"), ("Vehicle No", "code:GJ 01 AA 9999"), ("Kilometres", "int:2400-98000"), ("Labour Charges", "rs:350-4200"), ("Parts Total", "rs:480-16800"), ("Next Service Date", "date"), ("Grand Total", "rs:900-21900")]),
 "pollution_cert": ("Pollution Under Control Certificate", "Green Check Centre (specimen)", "form", [("Certificate No", "code:PUC9999999"), ("Vehicle No", "code:TN 09 AA 9999"), ("CO Reading", "dec:0-2"), ("Valid Until", "date"), ("Test Fee", "rs:60-150")]),
 "farm_receipt": ("Farm Produce Sale Slip", "Krishi Mandi Yard", "slip", [("Slip No", "int:1000-9900"), ("Farmer", "name"), ("Crop", "one:Wheat|Mustard|Soybean|Onion|Cotton"), ("Weight (kg)", "int:180-5200"), ("Rate per Quintal", "rs:1400-7600"), ("Net Amount", "rs:4200-190000"), ("Date", "date")]),
 "ration_slip": ("Ration Shop Receipt", "Fair Price Shop No 118", "slip", [("Receipt No", "code:R-99999"), ("Wheat (kg)", "int:5-35"), ("Rice (kg)", "int:4-30"), ("Sugar (kg)", "int:1-4"), ("Amount Paid", "rs:20-240"), ("Date", "date")]),
 "purchase_order": ("Purchase Order", "Himgiri Foods Pvt Ltd", "form", [("PO Number", "code:PO-26-9999"), ("Supplier", "one:Apex Packaging|Navkar Traders|Coastal Spices Co"), ("Order Date", "date"), ("Payment Terms", "one:30 days|45 days|Advance"), ("Order Value", "rs:12000-880000")]),
 "lorry_receipt": ("Lorry Receipt", "Vayu Roadlines", "form", [("LR No", "code:VR999999"), ("Consignor", "one:Apex Packaging|Kiran Steel|Mango Lane Foods"), ("Consignee", "one:Navkar Traders|Coastal Spices Co|Bluepeak Textiles"), ("Packages", "int:4-260"), ("Weight (kg)", "int:90-9800"), ("Freight", "rs:900-42000"), ("Truck No", "code:HR 55 AA 9999")]),
 "packing_list": ("Packing List", "Coastal Spices Co", "form", [("List No", "code:PL/9999"), ("Cartons", "int:3-120"), ("Net Weight (kg)", "dec:40-1900"), ("Gross Weight (kg)", "dec:2000-2600"), ("Packed on", "date"), ("Packed by", "name")]),
 "warranty_card": ("Warranty Card", "Thandak Appliances", "form", [("Product", "one:Ceiling Fan|Mixer Grinder|Air Cooler|Water Heater"), ("Model", "code:TA-999X"), ("Serial No", "code:9999AA99999"), ("Purchase Date", "date"), ("Warranty Period", "one:12 months|24 months|60 months")]),
 "product_label": ("Roasted Peanuts", "Mango Lane Foods", "label", [("Net Weight", "one:200 g|500 g|1 kg"), ("MRP", "rs:40-460"), ("Batch No", "code:B999AA"), ("Packed on", "date"), ("Energy per 100 g (kcal)", "int:480-640")]),
 "shipping_label": ("Express Parcel", "QuickHaul Couriers", "label", [("Tracking No", "code:QH999999999"), ("Ship to", "name"), ("Destination", "city"), ("Weight (kg)", "dec:0-14"), ("Cash to Collect", "rs:149-6400"), ("Order No", "code:OD-9999-999")]),
 "tender_notice": ("Tender Notice", "Municipal Council, Works Department (specimen)", "letter", [("Tender No", "code:MC/WD/26/999"), ("Name of Work", "one:Repair of Ward 9 road|Supply of street lights|Painting of school building"), ("Estimated Cost", "rs:180000-9800000"), ("Last Date", "date"), ("Opening Time", "time")]),
 "meeting_notice": ("Notice of Meeting", "Shanti Kunj Housing Society", "letter", [("Meeting Date", "date"), ("Meeting Time", "time"), ("Venue", "one:Club House|Community Hall|Terrace, Block C"), ("Subject", "one:Lift repair|Water tank cleaning|Yearly accounts"), ("Secretary", "name")]),
 "work_card": ("Village Work Card", "Gram Panchayat (specimen)", "form", [("Card No", "code:GP-99-9999"), ("Worker", "name"), ("Village", "one:Rampura|Kheda|Nayagaon|Bichpuri"), ("Days Worked", "int:6-96"), ("Daily Wage", "rs:230-380"), ("Total Wages", "rs:1400-34000")]),
 "menu_card": ("Menu", "Annapurna Tiffin Room", "label", [("Masala Dosa", "rs:60-140"), ("Idli Vada", "rs:40-110"), ("Filter Coffee", "rs:20-60"), ("Lemon Rice", "rs:50-120"), ("Curd Rice", "rs:45-115")]),
 "donation_receipt": ("Donation Receipt", "Asha Animal Shelter", "frame", [("Receipt No", "code:AAS/999"), ("Donor", "name"), ("Amount Received", "rs:200-51000"), ("Purpose", "one:Food for dogs|New roof|Medicine fund"), ("Date", "date")]),
}
CSS = {"form": "body{width:900px;padding:50px 56px}.r{display:grid;grid-template-columns:1fr 1.2fr;border:1px solid #444;border-top:0}.r:first-of-type{border-top:1px solid #444}.r>*{padding:13px 16px}.r>b{border-right:1px solid #444;font-weight:600}h1{text-align:center}",
       "slip": "body{width:520px;padding:34px 30px;font-family:'Courier New',monospace}.r{display:flex;justify-content:space-between;gap:18px;padding:5px 0}h1{text-align:center;font-size:29px!important}.g{border-top:2px dashed #555;border-bottom:2px dashed #555;padding:12px 0}",
       "ticket": "body{width:1100px;padding:34px 40px}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:26px 30px;border:3px solid #1f4e79;border-radius:14px;padding:30px}.r b{display:block;font-size:17px;color:#567;font-weight:500}.r span{font-size:27px;font-weight:600}h1{color:#1f4e79}",
       "letter": "body{width:860px;padding:70px 76px;font-family:Georgia,serif;line-height:1.75}.r{display:inline}.r b{font-weight:400}h1{text-align:center;font-size:33px!important}",
       "frame": "body{width:940px;padding:30px}.w{border:8px double #7a5a1e;padding:44px 60px}h1{text-align:center;font-family:Georgia,serif;font-size:40px!important}.p{text-align:center}.r{display:flex;gap:14px;padding:10px 0;border-bottom:1px dotted #888}.r b{font-weight:500;min-width:260px}",
       "label": "body{width:640px;padding:26px}.w{border:4px solid #111;padding:26px 30px}h1{font-size:46px!important}.r{display:flex;justify-content:space-between;gap:20px;border-top:2px solid #111;padding:11px 0;font-size:25px}"}
def make(k, i):
    R = random.Random(f"{k}/{i}"); title, by, look, L = K[k]; fields, gt, rows = [], {}, []; pen = R.random() < .3 and look in ("form", "frame"); used = set()
    for n, (label, t) in enumerate(L):
        v, g, kind = V(R, t)
        while kind == "text" and v in used: v, g, kind = V(R, t)
        used.add(v); g = float(v.split(" ")[-1].replace(",", "")) if g is None else g; key = "".join(c if c.isalnum() else "_" for c in label.lower()).strip("_"); fields.append({"key": key, "label": label.lower() if look != "label" or k != "menu_card" else f"price of {label.lower()}", "kind": kind}); gt[key] = g; rows.append((label, v))
    val = lambda v: f"<span{' class=pen' if pen else ''}>{H(v)}</span>"
    if look == "letter": body = "<p>This is to inform all concerned as follows.</p><p>" + " ".join(f"<span class=r><b>{H(a)}:</b> {val(v)}.</span>" + ("</p><p>" if j % 2 else "") for j, (a, v) in enumerate(rows)) + "</p><p>Please keep this paper for your records.</p>"
    else: body = "<div class=g>" + "".join(f"<div class=r><b>{H(a)}</b>{val(v)}</div>" for a, v in rows) + "</div>"
    page = f"<!doctype html><meta charset=utf-8><style>*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:#161616;font:23px/1.4 {R.choice(['Arial', 'Verdana', 'Georgia', 'Trebuchet MS'])},sans-serif}}h1{{font-size:36px;margin:0 0 4px}}.p{{margin:0 0 26px;color:#333}}.pen{{font-family:'Bradley Hand','Noteworthy',cursive;font-size:28px;color:#1d2f8a;font-weight:700}}{CSS[look]}</style><body><div class=w><h1>{H(title)}</h1><p class=p>{H(by)}</p>{body}</div>"
    f = f"{OUT}/{k}_{i}"; open(f + ".html", "w").write(page); w = int(CSS[look].split("width:")[1].split("px")[0]); h = 150 + {"form": 62, "slip": 46, "ticket": 40, "letter": 92, "frame": 66, "label": 66}[look] * len(rows) + {"letter": 300, "frame": 190, "ticket": 110}.get(look, 110)
    return {"img": f + ".png", "type": k, "look": look, "size": [w, h], "fields": fields, "gt": gt}
def shoot(r): f = os.path.abspath(r["img"])[:-4]; subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={r['size'][0]},{r['size'][1]}", "--user-data-dir=/tmp/tongue_" + os.path.basename(f), "--screenshot=" + f + ".png", "file://" + f + ".html"], capture_output=True, timeout=60)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] != ["damage"]:
        P = [make(k, i) for i in range(4) for k in K]
        for _ in range(3):
            with cf.ThreadPoolExecutor(8) as ex: list(ex.map(shoot, [p for p in P if not os.path.exists(p["img"])]))
        for p in P: p.pop("size"); p.pop("look")
        json.dump(P, open("data/v6/kinds_fresh.json", "w"), ensure_ascii=False); print(len(K), "kinds", len(P), "papers", sum(os.path.exists(p["img"]) for p in P), "pictures", sum(len(p["fields"]) for p in P), "values")
    else:           # of every four: one clean, two like a phone photo, one like a photocopy
        sys.argv = ["x"]; sys.path.insert(0, "."); import eval.make.damage_fields as D
        P = json.load(open("data/v6/kinds_fresh.json"))
        for n, p in enumerate(P):
            how = ("clean", "phone photo", "photocopy", "phone photo")[(n // len(K) + n) % 4]; im = None
            for t in range(6 if how != "clean" else 0):
                try: random.seed(n + 1000 * t); D.np.random.seed(n + 1000 * t); im = (D.photo if how == "phone photo" else D.copy)(D.cv2.imread(p["img"]), random.Random(n + 1000 * t)); break
                except AssertionError: im = None
            p["damage"] = how if im is not None else "clean"
            if im is not None: p["img"] = p["img"][:-4] + "_d.jpg"; D.cv2.imwrite(p["img"], im, [D.cv2.IMWRITE_JPEG_QUALITY, 85])
        json.dump(P, open("data/v6/kinds_fresh.json", "w"), ensure_ascii=False); sys.argv = ["x", "none"]; import eval.make.make_v6 as V6; V6.seal("v6/kinds_fresh")
