"""Things that can be checked without looking at the page again: ID numbers with a check digit, endings of company names, clutter inside an address."""
import re
from .normalize import digits, same, text

ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def gstin_ok(v):
    """True or False for something shaped like a GST number, None when it is not one. The 15th character is worked out from the first 14."""
    s = re.sub(r"[^0-9A-Z]", "", digits(v).upper())
    if len(s) != 15: return None
    if not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]", s) or not (1 <= int(s[:2]) <= 38 or s[:2] in ("97", "99")): return False
    return gstin_check(s[:14]) == s[14]

def gstin_check(first14):
    t = 0
    for i, c in enumerate(first14): p = ALNUM.index(c) * (2 if i % 2 else 1); t += p // 36 + p % 36
    return ALNUM[(36 - t % 36) % 36]

def nif_ok(v):
    """Portuguese tax number: 9 digits, the last is a check digit."""
    s = re.sub(r"\D", "", str(v))
    if len(s) != 9: return None
    r = sum(int(c) * (9 - i) for i, c in enumerate(s[:8])) % 11; return int(s[8]) == (0 if r < 2 else 11 - r)

# Legal endings, from cleanco (MIT) and legalsuffix (MIT), kept to the countries we test.
ENDINGS = r"(?:private|pvt|limited|ltd|llp|llc|inc|corp|corporation|company|co|plc|gmbh|bhd|sdn|s\s*/\s*b|s\s*\.?\s*a|lda|unipessoal|unip|sociedade|soc|and sons|& sons|enterprises?|the|m\s*/\s*s|messrs)"
def bare_name(v):
    """Company name without legal endings, registration numbers and brackets that hold a branch."""
    s = re.sub(r"\([^)]*\)", " ", str(v)); s = re.sub(r"\b\d{5,}[- ]?[A-Z]?\b", " ", s); s = re.sub(rf"(?i)(?<![\w]){ENDINGS}\.?(?![\w])", " ", s); return text(s) or text(v)

def same_business(a, b):
    """The same business written with or without its legal ending or branch: ZARA HOME (PORTUGAL), S.A. and Zara Home."""
    x, y = bare_name(a), bare_name(b); return bool(x and y) and (x == y or same("text", a, b))

ID_WORDS = r"(?:gstin?|pan|tin|cin|vat|nif|nipc|contr(?:ib(?:uinte)?)?|cnt|reg(?:istration)?|crc|tel(?:ef(?:one)?)?|ph(?:one)?|mob(?:ile)?|fax|e-?mail|www|cap(?:ital)?\.? social|matric)"
def clean_address(v, business=()):
    """Take the shop's own name, tax numbers, phone numbers and web addresses out of an address. Returns (address, what was removed)."""
    out, cut = [], []
    for part in re.split(r"\s*\n\s*|\s*,\s*|\s{3,}", str(v)):
        p = re.sub(rf"(?i)\b{ID_WORDS}\b\.?\s*(?:n[o.º°]*|id|no\.?)?\s*[:.]?\s*[A-Z]{{0,2}}(?:\d[\d./-]{{6,}}|\d{{2,5}}(?:[ -]\d{{3,5}}){{1,3}}(?!-?\d))", " ", part); p = re.sub(r"(?i)\S+@\S+|www\.\S+", " ", p)
        for b in business:
            if b and len(text(b)) >= 5 and p.lower().startswith(str(b).lower()): p = p[len(str(b)):]
        q = " ".join(p.split()).strip(" -:;.")
        if any(b and len(bare_name(b)) >= 4 and bare_name(q) == bare_name(b) for b in business): cut.append(part.strip()); continue
        if re.fullmatch(rf"(?i)(?:{ENDINGS}[.\s]*)+", q or "?"): cut.append(q); continue
        if q != " ".join(part.split()).strip(" -:;."): cut.append(part.strip())
        if q: out.append(q)
    return ", ".join(out), cut


ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())} | {"fourty": 40}
SCALE = {"hundred": 100, "thousand": 1000, "lakh": 100000, "lakhs": 100000, "lac": 100000, "lacs": 100000, "million": 1000000, "crore": 10000000, "crores": 10000000}
def words_to_number(t):
    """Rupees Two Lakh Forty Thousand Eight Hundred Sixty and Paise Fifty Only -> 240860.5. None when it is not a clear amount."""
    w = re.findall(r"[a-z]+", str(t).lower()); whole = paise = None; total = part = 0; seen = False
    for x in w + ["only"]:
        if x in ("paise", "paisa", "cents"):
            if seen: paise = total + part; total = part = 0; seen = False      # "fifty paise"
            else: paise = -1                                                  # "paise fifty": the number follows
        elif x in ONES: part += ONES[x]; seen = True
        elif x in TENS: part += TENS[x]; seen = True
        elif x == "hundred" and seen: part = (part or 1) * 100
        elif x in SCALE and seen: total += (part or 1) * SCALE[x]; part = 0
        elif x in ("rupees", "rupee", "rs", "inr", "and", "only", "dollars", "euros"):
            if seen and (x == "only" or (x in ("rupees", "rupee") and whole is None) or x == "and" and re.search(r"\bpais", " ".join(w[w.index(x):])) and whole is None):
                if paise == -1: paise = total + part
                elif whole is None: whole = total + part
                total = part = 0; seen = False
        elif seen: return None
    if whole is None or (paise is not None and not 0 <= paise < 100): return None
    return whole + (paise or 0) / 100

def amounts_in_words(page):
    """Every amount written in words in Patram's copy of the page."""
    out = set()
    for l in re.sub(r"<[^>]+>|\*", " ", str(page)).split("\n"):
        for m in re.finditer(r"(?i)(?:rupees|rs\.?|inr|in words)?\W*((?:(?:rupees|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|fou?rty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|lakhs?|lacs?|crores?|million|and|paise|paisa)[\s,-]+){2,}only)", l):
            n = words_to_number(m.group(1)); 
            if n: out.add(round(n, 2))
    return out
