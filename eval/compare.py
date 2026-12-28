"""Simple ways to decide what to trust, against 100X Check, on the same pages and the same Patram answers.   python eval/compare.py
The limits of the simple ways are learned on the practice pages, for the same promise. Writes results/compare.json, results/tradeoff.csv and .svg"""
import concurrent.futures as cf, csv, json, os, sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
import numpy as np
from eval.guarantee import proven_limit
from eval.score import values
from eval.sets import EXAM, FRESH, LEARN
from check import hard
sig = lambda z: 1 / (1 + np.exp(-z))
WAYS = {"Patram alone": lambda t: 1.0, "Ask twice, accept if the same": lambda t: float(t["x"]["agrees"] > 0), "Patram's own confidence": lambda t: sig(t["x"]["sure"]),
        "Ask twice + confidence": lambda t: sig(min(t["x"]["sure"], t["x"]["sure_alone"])) if t["x"]["agrees"] else 0.0, "100X Check": lambda t: 1.0 if t["status"] == "accept" else -1.0}
def get(s): return values(s)[0]
def curve(T, score):
    A = [t for t in T if t["v"] is not None]; p = np.array([score(t) for t in A]); y = np.array([t["right"] for t in A], float); o = np.argsort(-p, kind="stable"); p, y = p[o], y[o]; last = np.r_[p[1:] != p[:-1], True]; k = np.arange(1, len(p) + 1); ok = last & (p >= 0)
    return k[ok] / len(T), np.cumsum(1 - y)[ok] / k[ok]
if __name__ == "__main__":
    os.makedirs("results", exist_ok=True); E = [s for s in [*EXAM, *FRESH] if not s.startswith("stress")]
    with cf.ProcessPoolExecutor(8) as ex: P, T = ([t for T_ in ex.map(get, S) for t in T_] for S in (list(LEARN), E))
    print(f"{len(T):,} values from the exams\n{'':32}{'accepted':>10}{'wrong let in':>14}{'right when accepted':>21}"); out = []
    for n, w in WAYS.items():
        A = [t for t in P if t["v"] is not None and not t["name"]]; l = .5 if n in ("Patram alone", "Ask twice, accept if the same", "100X Check") else proven_limit(np.array([w(t) for t in A]), np.array([t["right"] for t in A], float)); a = [t for t in T if t["v"] is not None and w(t) >= l]; b = sum(not t["right"] for t in a)
        print(f"{n:32}{len(a)/len(T):10.1%}{b:14}{(1-b/len(a) if a else 0):21.2%}" + ("   no limit could keep the promise on the practice pages" if l > 1 else "")); out.append(dict(way=n, values=len(T), accepted=len(a), wrong=b, limit=l))
    json.dump(out, open("results/compare.json", "w"), indent=1)
    def mine(t): return -1.0 if hard(None, t["x"]) else t["trust"]
    C = {"100X Check": curve(T, mine), "Ask twice + confidence": curve(T, WAYS["Ask twice + confidence"]), "Patram's own confidence": curve(T, WAYS["Patram's own confidence"])}
    acc = [t for t in T if t["status"] == "accept"]; pt = (len(acc) / len(T), sum(not t["right"] for t in acc) / len(acc)); al = [t for t in T if t["v"] is not None]; alone = (len(al) / len(T), sum(not t["right"] for t in al) / len(al))
    csv.writer(open("results/tradeoff.csv", "w")).writerows([["way", "share accepted", "share of accepted that is wrong"], *[[n, round(a, 4), round(b, 5)] for n, (x, y) in C.items() for a, b in zip(x, y)]])
    print(len(T), "values | working point", pt, "| everything accepted", alone)
    for n, (x, y) in C.items(): print(f"{n:26}", " | ".join(f"at {t:.1%} wrong: accepts {max([a for a, b in zip(x, y) if b <= t], default=0):.0%}" for t in (.0025, .005, .01, .02)))

    json.dump({n: round(max([a for a, b in zip(x, y) if b <= .01], default=0), 4) for n, (x, y) in C.items()}, open("results/at_one_percent.json", "w"), indent=1)
    W_, H_, L_, R_, T_, B_ = 920, 520, 78, 190, 74, 66; X0, X1, Y1 = .30, 1.0, .066
    px = lambda v: L_ + (v - X0) / (X1 - X0) * (W_ - L_ - R_); py = lambda v: H_ - B_ - v / Y1 * (H_ - T_ - B_); COL = {"100X Check": "#257de0", "Ask twice + confidence": "#f47230", "Patram's own confidence": "#00b894"}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" font-family="Helvetica, Arial, sans-serif" role="img" aria-label="Share of values accepted against share of accepted values that are wrong"><rect width="{W_}" height="{H_}" fill="#ffffff"/>',
         f'<text x="{L_}" y="30" font-size="19" font-weight="700" fill="#191919">When most values are accepted, 100X Check lets in fewer mistakes</text><text x="{L_}" y="52" font-size="14" fill="#666666">{len(T):,} values from exam pages. Lower and further right is better.</text>']
    for v in (0, .01, .02, .03, .04, .05, .06): o.append(f'<line x1="{L_}" x2="{W_-R_}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{"#9c9c9c" if v == 0 else "#e4e4e4"}" stroke-width="1"/><text x="{L_-10}" y="{py(v)+5:.1f}" font-size="13" text-anchor="end" fill="#666666">{v:.0%}</text>')
    for v in (.3, .4, .5, .6, .7, .8, .9, 1.0): o.append(f'<text x="{px(v):.1f}" y="{H_-B_+22}" font-size="13" text-anchor="middle" fill="#666666">{v:.0%}</text>')
    o.append(f'<text x="{(L_+W_-R_)/2:.0f}" y="{H_-16}" font-size="14" text-anchor="middle" fill="#191919">Values accepted without a person</text><text transform="translate(22 {(T_+H_-B_)/2:.0f}) rotate(-90)" font-size="14" text-anchor="middle" fill="#191919">Accepted values that are wrong</text>')
    for n in ("Patram's own confidence", "Ask twice + confidence", "100X Check"):
        x, y = C[n]; k = [i for i in range(len(x)) if x[i] >= X0 and y[i] <= Y1]; d = "M" + "L".join(f"{px(x[i]):.1f} {py(y[i]):.1f}" for i in k); o.append(f'<path d="{d}" fill="none" stroke="{COL[n]}" stroke-width="{3 if n == "100X Check" else 2}" stroke-linejoin="round"/>')
    at = lambda n, t: max(a for a, b in zip(*C[n]) if b <= t)
    o.append(f'<circle cx="{px(pt[0]):.1f}" cy="{py(pt[1]):.1f}" r="7" fill="#257de0" stroke="#ffffff" stroke-width="2.5"/><circle cx="{px(alone[0]):.1f}" cy="{py(alone[1]):.1f}" r="6" fill="#666666" stroke="#ffffff" stroke-width="2"/>')
    o.append(f'<text x="{px(alone[0])+12:.1f}" y="{py(alone[1])+1:.1f}" font-size="13" fill="#191919">Accept everything</text><text x="{px(alone[0])+12:.1f}" y="{py(alone[1])+18:.1f}" font-size="13" fill="#666666">{alone[1]:.1%} wrong</text>')
    lx, ly = W_ - R_ + 24, T_ + 150
    for j, (n, b) in enumerate((("100X Check", True), ("Ask twice + confidence", False), ("Patram's own confidence", False))): y = ly + j * 58; o.append(f'<line x1="{lx}" x2="{lx+20}" y1="{y}" y2="{y}" stroke="{COL[n]}" stroke-width="{3 if b else 2}"/><text x="{lx}" y="{y+19}" font-size="13" {"font-weight=\'700\'" if b else ""} fill="#191919">{n}</text><text x="{lx}" y="{y+35}" font-size="12.5" fill="#666666">{at(n, .01):.0%} at 1% wrong</text>')
    o.append(f'<path d="M{px(pt[0])-6:.1f} {py(pt[1])-9:.1f}L{px(.70):.1f} {py(.026):.1f}" stroke="#666666" stroke-width="1" fill="none"/><text x="{px(.70)-4:.1f}" y="{py(.026)-12:.1f}" font-size="13" font-weight="700" text-anchor="end" fill="#191919">How we ship it</text><text x="{px(.70)-4:.1f}" y="{py(.026)+5:.1f}" font-size="13" text-anchor="end" fill="#191919">{pt[0]:.0%} accepted, {pt[1]:.2%} wrong</text></svg>')
    open("results/tradeoff.svg", "w").write("\n".join(o)); print("wrote results/tradeoff.svg")
