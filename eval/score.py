"""Score sets with the locked limits. Learns nothing.   python eval/score.py exam/life exam/bills ...
The decision comes from check.judge, the very function the tool uses."""
import json, math, os, sys; sys.path.insert(0, ".")
import check
from eval.sets import SETS, rows, runs
from verify.normalize import is_empty, same
from verify.signals import warned

def readings(name): return {d["id"]: d for d in map(json.loads, open(runs(name)))} if os.path.exists(runs(name)) else {}
def is_right(f, v, g, near): return v is None if is_empty(g) else v is not None and (same(f["true"], v, g, near=near) or as_printed(f, str(v), str(g)))
def as_printed(f, v, g):
    """The answer sheet of the Korean receipts writes 2026-09-09 and 08:31 where the paper prints 26.09.09 (year first) and 08:31:00."""
    import re
    if f["true"] == "date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", g): return re.sub(r"\D+", "", v) == g[2:].replace("-", "") and re.fullmatch(r"\d{2}\D\d{2}\D\d{2}", v.strip()) is not None
    return f["key"] == "time" and re.fullmatch(re.escape(g) + r":\d{2}", v.strip()) is not None

from eval.fast import speed_up; speed_up()

def left_out(name, n, m):
    """Why a set counts fewer pages than it has: not read yet, or read but the public dataset gives no answer for them."""
    if n >= m: return ""
    k = len(readings(name)); return f"   only {k} of {m} pages read" if k < m else f"   not counted: {m - n} of {m} pages, read, but the dataset has no answers for them"

def values(name, limits=None):
    """[one entry per value asked for], pages read, pages in the set"""
    _, near, skip, _ = SETS[name]; R = readings(name); P = rows(name); T = []
    for p in P:
        r = R.get(p["id"])
        if r is None or r["look"] != p["look"]: continue            # not read, or read from another picture
        J = {d["key"]: d for d in check.judge(r, p["fields"], limits)}; C = {f["key"]: (x or {}) for f, _, x, _, _ in check.clues(r, p["fields"])}
        for f in p["fields"]:
            g = p["gt"].get(f["key"]); d = J[f["key"]]
            if is_empty(g) and skip: continue                       # nobody wrote an answer down: cannot be scored
            T.append(dict(set=name, id=p["id"], type=p["type"], damage=p.get("damage"), key=f["key"], label=f["label"], kind=f["kind"], v=d["value"], g=g, status=d["status"], trust=d["trust"], why=d["why"][:2], name=check.is_business_name(f), x=C[f["key"]], right=is_right(f, d["value"], g, near)))
    return T, len({t["id"] for t in T}), len(P)

def sure_above(wrong, n):
    """The accuracy we can be 95% sure of (exact binomial, one side)."""
    if not n: return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2; c = sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(max(m, 1e-300)) + (n - k) * math.log(max(1 - m, 1e-300))) for k in range(wrong + 1)); lo, hi = (m, hi) if c > .05 else (lo, m)
    return 1 - hi

HEAD = f"{'':35}{'pages':>6}{'values':>8}{'Patram is':>11}{'accepted':>11}{'to a':>11}{'wrong':>8}{'right when':>12}{'95% sure':>11}\n{'':49}{'right':>11}{'':>11}{'person':>11}{'let in':>8}{'accepted':>12}{'above':>11}"
def line(name, T):
    a = [t for t in T if t["status"] == "accept"]; w = sum(not t["right"] for t in a)
    return f"{name[:34]:35}{len({(t['set'], t['id']) for t in T}):6}{len(T):8}{sum(t['right'] for t in T)/len(T):11.1%}{len(a)/len(T):11.1%}{1-len(a)/len(T):11.1%}{w:8}" + (f"{1-w/len(a):12.2%}{sure_above(w, len(a)):11.2%}" if a else f"{'-':>12}{'-':>11}")

if __name__ == "__main__":
    A = []; print(HEAD)
    for s in sys.argv[1:]:
        T, n, m = values(s); A += T
        if not T: print(s, "not read yet"); continue
        print("\n" + line(s, T) + left_out(s, n, m))
        for by in ("type", "damage", "label"):
            K = dict.fromkeys(str(t[by]) for t in T)
            if 1 < len(K) <= 24: [print(line(f"   {by} {k}", [t for t in T if str(t[by]) == k])) for k in K]
        for t in T:
            if t["status"] == "accept" and not t["right"]: print("   let in:", t["id"], t["label"], repr(t["v"])[:52], "| official", repr(t["g"])[:52])
    if len(sys.argv) > 2 and A: print("\n" + line("together", A))
