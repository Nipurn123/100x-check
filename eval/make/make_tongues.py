"""One simple shop bill in 15 more languages, 8 bills each. Shops, people and amounts are invented. Used for testing only, never for learning.
   python eval/make/make_tongues.py  (needs Chrome)   then on the reading machine: python eval/make/make_tongues.py damage"""
import html, json, os, random, subprocess, sys, concurrent.futures as cf
OUT = "data/v6/tongues"; CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# language: (bill, number, date, customer, item, quantity, amount, subtotal, tax, total, thanks, shops, people, items, money, right to left)
T = {
 "tamil": ("விற்பனை ரசீது", "ரசீது எண்", "தேதி", "வாடிக்கையாளர்", "பொருள்", "அளவு", "தொகை", "கூட்டுத்தொகை", "வரி", "மொத்தம்", "நன்றி", ["முருகன் ஸ்டோர்ஸ்", "லட்சுமி மளிகை"], ["கார்த்திக் ராஜா", "மீனா குமாரி"], ["அரிசி", "சர்க்கரை", "எண்ணெய்", "பால்"], "₹", 0),
 "telugu": ("అమ్మకపు రసీదు", "రసీదు సంఖ్య", "తేదీ", "కస్టమర్", "వస్తువు", "పరిమాణం", "మొత్తం ధర", "ఉప మొత్తం", "పన్ను", "మొత్తం", "ధన్యవాదాలు", ["శ్రీనివాస స్టోర్స్", "లక్ష్మీ కిరాణా"], ["రవి కుమార్", "అనిత రెడ్డి"], ["బియ్యం", "పంచదార", "నూనె", "పాలు"], "₹", 0),
 "bengali": ("বিক্রয় রসিদ", "রসিদ নম্বর", "তারিখ", "ক্রেতা", "পণ্য", "পরিমাণ", "মূল্য", "উপমোট", "কর", "মোট", "ধন্যবাদ", ["মা তারা স্টোর্স", "সোনার বাংলা ভাণ্ডার"], ["অমিত দাস", "রিনা ঘোষ"], ["চাল", "চিনি", "তেল", "দুধ"], "₹", 0),
 "marathi": ("विक्री पावती", "पावती क्रमांक", "दिनांक", "ग्राहक", "वस्तू", "नग", "रक्कम", "उपएकूण", "कर", "एकूण", "धन्यवाद", ["गणेश किराणा", "साई स्टोअर्स"], ["सचिन पाटील", "स्वाती जोशी"], ["तांदूळ", "साखर", "तेल", "दूध"], "₹", 0),
 "gujarati": ("વેચાણ રસીદ", "રસીદ નંબર", "તારીખ", "ગ્રાહક", "વસ્તુ", "જથ્થો", "રકમ", "પેટા સરવાળો", "કર", "કુલ", "આભાર", ["અંબિકા સ્ટોર્સ", "જય કિરાણા"], ["હિતેશ પટેલ", "કોમલ શાહ"], ["ચોખા", "ખાંડ", "તેલ", "દૂધ"], "₹", 0),
 "malayalam": ("വിൽപ്പന രസീത്", "രസീത് നമ്പർ", "തീയതി", "ഉപഭോക്താവ്", "സാധനം", "എണ്ണം", "തുക", "ഉപ ആകെ", "നികുതി", "ആകെ", "നന്ദി", ["കേരള സ്റ്റോഴ്സ്", "ഭാരത് പലചരക്ക്"], ["അനിൽ കുമാർ", "ലത നായർ"], ["അരി", "പഞ്ചസാര", "എണ്ണ", "പാൽ"], "₹", 0),
 "punjabi": ("ਵਿਕਰੀ ਰਸੀਦ", "ਰਸੀਦ ਨੰਬਰ", "ਮਿਤੀ", "ਗਾਹਕ", "ਵਸਤੂ", "ਗਿਣਤੀ", "ਰਕਮ", "ਉਪ ਜੋੜ", "ਟੈਕਸ", "ਕੁੱਲ", "ਧੰਨਵਾਦ", ["ਪੰਜਾਬ ਸਟੋਰ", "ਗੁਰੂ ਕਰਿਆਨਾ"], ["ਹਰਪ੍ਰੀਤ ਸਿੰਘ", "ਸਿਮਰਨ ਕੌਰ"], ["ਚੌਲ", "ਖੰਡ", "ਤੇਲ", "ਦੁੱਧ"], "₹", 0),
 "urdu": ("فروخت کی رسید", "رسید نمبر", "تاریخ", "گاہک", "چیز", "تعداد", "رقم", "ذیلی کل", "ٹیکس", "کل رقم", "شکریہ", ["کریم اسٹور", "نور کریانہ"], ["احمد خان", "سارہ علی"], ["چاول", "چینی", "تیل", "دودھ"], "₹", 1),
 "french": ("Ticket de caisse", "N° de ticket", "Date", "Client", "Article", "Qté", "Montant", "Sous-total", "TVA", "Total", "Merci de votre visite", ["Épicerie du Marché", "Boulangerie Léon"], ["Claire Moreau", "Hugo Lefèvre"], ["Riz", "Sucre", "Huile", "Lait"], "€", 0),
 "german": ("Kassenbon", "Bon-Nr.", "Datum", "Kunde", "Artikel", "Menge", "Betrag", "Zwischensumme", "MwSt.", "Gesamtbetrag", "Vielen Dank für Ihren Einkauf", ["Bäckerei Schäfer", "Markt am Tor"], ["Jürgen Vogel", "Anna Köhler"], ["Reis", "Zucker", "Öl", "Milch"], "€", 0),
 "spanish": ("Recibo de venta", "N.º de recibo", "Fecha", "Cliente", "Artículo", "Cant.", "Importe", "Subtotal", "IVA", "Total", "Gracias por su compra", ["Tienda Doña Inés", "Panadería El Sol"], ["José Núñez", "Lucía Peña"], ["Arroz", "Azúcar", "Aceite", "Leche"], "€", 0),
 "japanese": ("領収書", "伝票番号", "日付", "お客様", "品名", "数量", "金額", "小計", "消費税", "合計", "ありがとうございました", ["さくら商店", "山田食品"], ["佐藤 健", "鈴木 美咲"], ["米", "砂糖", "油", "牛乳"], "¥", 0),
 "chinese": ("销售收据", "收据编号", "日期", "客户", "商品", "数量", "金额", "小计", "税额", "合计", "谢谢惠顾", ["幸福超市", "东方食品店"], ["王伟", "李娜"], ["大米", "白糖", "食用油", "牛奶"], "¥", 0),
 "arabic": ("إيصال بيع", "رقم الإيصال", "التاريخ", "العميل", "الصنف", "الكمية", "المبلغ", "المجموع الفرعي", "الضريبة", "الإجمالي", "شكرا لزيارتكم", ["متجر النور", "بقالة السلام"], ["خالد حسن", "ليلى أحمد"], ["أرز", "سكر", "زيت", "حليب"], "", 1),
 "russian": ("Товарный чек", "Номер чека", "Дата", "Покупатель", "Товар", "Кол-во", "Сумма", "Подытог", "НДС", "Итого", "Спасибо за покупку", ["Продукты у дома", "Магазин Берёзка"], ["Иван Петров", "Анна Соколова"], ["Рис", "Сахар", "Масло", "Молоко"], "₽", 0),
}
F = lambda k, l, t: {"key": k, "label": l, "kind": t}
FIELDS = [F("shop", "shop name", "text"), F("number", "receipt number", "text"), F("date", "date", "date"), F("tax", "tax amount", "amount"), F("total", "total amount", "amount")]
def bill(lang, i):
    R = random.Random(f"{lang}{i}"); w = T[lang]; H = html.escape; m = w[14]; e = lang in ("french", "german", "spanish", "russian")
    say = lambda x: (f"{x:,.2f}".replace(",", " ").replace(".", ",") if e else f"{x:,}" if lang in ("japanese", "chinese") else f"{x:,.2f}")
    its = [(n, R.randint(1, 5), R.randint(12, 480) * (10 if lang == "japanese" else 1)) for n in R.sample(w[13], R.randint(2, 4))]; sub = sum(q * p for _, q, p in its); tax = round(sub * R.choice([.05, .1, .12, .18, .2]), 2); tax = int(tax) if lang in ("japanese", "chinese") else tax; tot = round(sub + tax, 2)
    d, mo, y = R.randint(13, 28), R.randint(1, 12), R.choice([2025, 2026]); date = f"{y}/{mo:02}/{d:02}" if lang in ("japanese", "chinese") else f"{d:02}.{mo:02}.{y}" if lang in ("german", "russian") else f"{d:02}/{mo:02}/{y}"; no = f"{R.choice('ABKRS')}{R.choice('ABKRS')}-{R.randint(1000, 98000)}"; shop = R.choice(w[11]); style = R.randint(0, 2)
    font = ["'Noto Sans','Kohinoor Devanagari',system-ui", "'Noto Serif','Times New Roman',serif", "system-ui"][style]; rows = "".join(f"<tr><td>{H(n)}</td><td class=n>{q}</td><td class=n>{say(q * p)}</td></tr>" for n, q, p in its)
    page = f"""<!doctype html><meta charset=utf-8><style>body{{margin:0;padding:54px 60px;width:760px;font:25px/1.5 {font};color:#1b1b1b;background:#fff;box-sizing:border-box}}h1{{font-size:38px;margin:0;text-align:center}}h2{{font-size:25px;font-weight:400;margin:4px 0 26px;text-align:center}}p{{margin:3px 0}}table{{width:100%;border-collapse:collapse;margin:22px 0}}td,th{{padding:9px 6px;border-bottom:{'1px solid #999' if style else '1px dashed #777'};text-align:start}}.n{{text-align:end}}.t td{{border:0;padding:5px 6px}}.b td{{font-weight:700;font-size:31px;border-top:2px solid #222}}</style>
<body dir={'rtl' if w[15] else 'ltr'}><h1>{H(shop)}</h1><h2>{H(w[0])}</h2><p>{H(w[1])}: <bdi>{no}</bdi></p><p>{H(w[2])}: <bdi>{date}</bdi></p><p>{H(w[3])}: {H(R.choice(w[12]))}</p><table><tr><th>{H(w[4])}</th><th class=n>{H(w[5])}</th><th class=n>{H(w[6])}</th></tr>{rows}</table>
<table class=t><tr><td>{H(w[7])}</td><td class=n>{m} {say(sub)}</td></tr><tr><td>{H(w[8])}</td><td class=n>{m} {say(tax)}</td></tr><tr class=b><td>{H(w[9])}</td><td class=n>{m} {say(tot)}</td></tr></table><p style="text-align:center;margin-top:30px">{H(w[10])}</p>"""
    f = f"{OUT}/{lang}_{i}"; open(f + ".html", "w").write(page)
    return {"img": f + ".png", "type": lang, "fields": FIELDS, "gt": {"shop": shop, "number": no, "date": f"{y}-{mo:02}-{d:02}", "tax": tax, "total": tot}}
def shoot(r): f = os.path.abspath(r["img"])[:-4]; subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=760,1000", "--user-data-dir=/tmp/tongue_" + os.path.basename(f), "--screenshot=" + f + ".png", "file://" + f + ".html"], capture_output=True, timeout=60)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] != ["damage"]:
        P = [bill(l, i) for l in T for i in range(8)]
        with cf.ThreadPoolExecutor(6) as ex: list(ex.map(shoot, P))
        for r in P:
            for _ in range(3): os.path.exists(r["img"]) or shoot(r)
        json.dump(P, open("data/v6/tongues_fresh.json", "w"), ensure_ascii=False); print(len(P), "bills", sum(os.path.exists(p["img"]) for p in P), "pictures")
    else:           # of every 8: 3 clean, 3 like a phone photo, 2 like a photocopy
        sys.argv = ["x"]; sys.path.insert(0, "."); import eval.make.damage_fields as D
        P = json.load(open("data/v6/tongues_fresh.json"))
        for n, p in enumerate(P):
            k = n % 8; p["damage"] = "clean" if k < 3 else "phone photo" if k < 6 else "photocopy"
            for t in range(6 if k >= 3 else 0):
                try: random.seed(n + 1000 * t); D.np.random.seed(n + 1000 * t); im = (D.photo if k < 6 else D.copy)(D.cv2.imread(p["img"]), random.Random(n + 1000 * t)); break
                except AssertionError: im = None          # the damage tool sometimes draws an impossible fold: draw again
            if k >= 3 and im is None: p["damage"] = "clean"
            elif k >= 3: p["img"] = p["img"][:-4] + "_d.jpg"; D.cv2.imwrite(p["img"], im, [D.cv2.IMWRITE_JPEG_QUALITY, 85])
        json.dump(P, open("data/v6/tongues_fresh.json", "w"), ensure_ascii=False); import eval.make.make_v6 as V; sys.argv = ["x", "none"]; V.seal("v6/tongues_fresh")
