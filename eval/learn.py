"""Learn how far to trust each clue, from the practice pages only, and set the limits.   python eval/learn.py [promise, default 0.01]
A weight can only push the way common sense says: a clue for a value can never count against it."""
import json, sys, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")
import numpy as np
from eval.guarantee import proven_limit
from eval.score import is_right, values
from eval.sets import LEARN
from verify.normalize import is_empty
from verify.signals import NAMES, warned
AGAINST = {"two_meant", "two_values", "says_dont_know", "unclear_mark", "line_differs", "rival", "bad_type", "look2_differs", "books_wrong", "named_other", "page_missing", "page_other", "changed", "id_bad"}; FREE = {"is_amount", "is_date", "is_yesno", "letters"}
SIGN = np.array([-1.0 if n in AGAINST else 0.0 if n in FREE else 1.0 for n in NAMES])
BLANK = dict(names=NAMES, mean=[0.0] * len(NAMES), std=[1.0] * len(NAMES), w=[0.0] * (len(NAMES) + 1), limit=1.01, limit_names=1.01)          # learning knows no earlier limits
def practice():
    E = json.load(open("eval/errata.json")); A = []
    for s in LEARN:
        T, n, m = values(s, BLANK)
        for t in T:
            e = E.get(s, {}).get(f"{t['id']} {t['key']}")          # the printed page proves this official answer wrong
            if e: t["g"] = e[0]; t["right"] = is_right(dict(true=t["kind"]), t["v"], e[0], LEARN[s][1])
        T = [t for t in T if not (s == "learn/photos" and t["key"] in ("company", "invoice_number"))]          # that answer sheet shortens names and drops the front of numbers
        print(f"{s:16}{n:5} of {m} pages {len(T):6} values, answer right {sum(t['right'] for t in T)/max(len(T), 1):.1%}, blank {sum(t['v'] is None for t in T)}"); A += T
    return A
def fit(X, y, l2=2.0, it=1200):
    m, s = X.mean(0), X.std(0); s[s < 1e-9] = 1; Z = (X - m) / s; w = np.zeros(X.shape[1]); c = 2.0; n = len(y)
    for _ in range(it):
        e = 1 / (1 + np.exp(-(Z @ w + c))) - y; w -= (Z.T @ e + l2 * w) / n; c -= e.mean(); w = np.where(SIGN > 0, np.maximum(w, 0), np.where(SIGN < 0, np.minimum(w, 0), w))
    return dict(mean=m.tolist(), std=s.tolist(), w=[float(c), *w.tolist()])
def prob(M, X): return 1 / (1 + np.exp(-(((X - np.array(M["mean"])) / np.array(M["std"])) @ np.array(M["w"][1:]) + M["w"][0])))
def XY(T): return np.array([[t["x"][n] for n in NAMES] for t in T], float), np.array([t["right"] for t in T], float)
def held_out(T, seed=0):
    """Every value scored by weights that never saw its page."""
    X, y = XY(T); pg = [(t["set"], t["id"]) for t in T]; ix = {q: i for i, q in enumerate(sorted(set(pg)))}; g = np.random.default_rng(seed).permutation(len(ix))[np.array([ix[q] for q in pg])] % 5; ok = ~np.array([warned(t["x"]) for t in T]); cv = np.zeros(len(T))
    for f in range(5): cv[g == f] = prob(fit(X[(g != f) & ok], y[(g != f) & ok]), X[g == f])
    cv[~ok] = -1; return cv, y
if __name__ == "__main__":
    promise = float(sys.argv[1]) if len(sys.argv) > 1 else .01; V = [t for t in practice() if t["v"] is not None]; N = [t for t in V if t["name"]]; M = [t for t in V if not t["name"]]; R = []
    for seed in range(5): cv, y = held_out(M, seed); l = proven_limit(cv, y, promise); a = cv >= l; R.append((l, a.mean(), int((1 - y)[a].sum()), int(a.sum())))
    print(f"held out, five draws: accepts {np.mean([r[1] for r in R]):.1%} ({min(r[1] for r in R):.0%} to {max(r[1] for r in R):.0%}), wrong {[r[2] for r in R]} of about {int(np.mean([r[3] for r in R]))}, limits {[r[0] for r in R]}")
    cv, y = held_out(M); X, yy = XY(M); ok = ~np.array([warned(t["x"]) for t in M]); L = fit(X[ok], yy[ok]) | dict(limit=proven_limit(cv, y, promise), names=NAMES, promise=promise, limit_names=.7)
    q = prob(L, XY(N)[0]); a = np.array([not warned(t["x"]) and bool(t["x"]["names_agree"]) for t in N]) & (q >= .7); print(f"business names: accepts {a.mean():.0%} of {len(N)}, wrong {sum(not t['right'] for t, z in zip(N, a) if z)}")
    json.dump(L, open("verify/limits.json", "w"), indent=1); print("limit", L["limit"], "| strongest clues", sorted(((n, round(z, 2)) for n, z in zip(NAMES, L["w"][1:]) if abs(z) > .08), key=lambda z: -abs(z[1])))
    for s in LEARN:
        k = np.array([t["set"] == s for t in M]); a = k & (cv >= L["limit"])
        if k.any(): print(f"   {s:16} accepts {a.sum()/k.sum():.0%}, wrong {int((1-y)[a].sum())} of {int(a.sum())}")
