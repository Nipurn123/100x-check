"""Read Patram's JSON answers: which value belongs to which field, and how sure Patram was of its letters."""
import json, math, re


def pick(t, F):
    """Match the answer to the fields asked for. Patram sometimes names a value by the words on the page ("Billed to" for buyer
    name), so when the names differ but the count is the same, the order asked decides. Returns {key: (name used, value)}."""
    m = re.search(r"\{.*\}", t or "", re.S)
    try:
        d = json.loads(m.group(0), parse_float=str, parse_int=str) if m else {}
    except ValueError:
        d = dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', t))
    if not isinstance(d, dict):
        return {}
    n = lambda z: re.sub(r"[^a-z0-9]", "", str(z).lower())
    by = {n(k): k for k in d}; out = {}
    for f in F:
        for z in (f["key"], f["label"]):
            if n(z) in by: out[f["key"]] = (by[n(z)], d[by[n(z)]]); break
    if len(out) < len(F) and len(d) == len(F):
        used = {k for k, _ in out.values()}
        for f, k in zip(F, d):
            if f["key"] not in out and k not in used: out[f["key"]] = (k, d[k])
    return out


def one_of(v):
    """Patram sometimes answers with a list: the first value in it."""
    return next((z for z in v if z not in (None, "")), None) if isinstance(v, list) else v


def value_prob(answer, key, digits=False, typical=False):
    """Lowest token probability inside the value of one key: how sure Patram was at its least sure moment."""
    full = "".join(t for t, _ in answer["tokens"])
    m = re.search(rf'"{re.escape(key)}"\s*:\s*(?:"((?:[^"\\]|\\.)*)"|([^,\n}}]+))', full)
    if not m:
        return 0.0
    lo, hi = m.span(1) if m.group(1) is not None else m.span(2)
    pos, out = 0, []
    for tok, p in answer["tokens"]:
        if pos < hi and pos + len(tok) > lo and re.search(r"\d" if digits else r"\w", tok):   # "Rs" or not is style; digits matter
            out.append(p)
        pos += len(tok)
    if typical: return math.exp(sum(math.log(max(p, 1e-4)) for p in out) / len(out)) if out else 0.0   # a long address has many letters
    return min(out) if out else 0.0
