"""Learn version 6 on practice pages only.   python eval/learn6.py      needs scikit-learn
Pages, not values, are split into five parts, so a page never helps to judge itself. The limit is the loosest one that keeps the promise on pages held out."""
import json, math, sys; sys.path.insert(0, ".")
import numpy as np, check
from eval.sets import SETS, rows
from eval.score import readings, is_right
from verify.normalize import is_empty
from verify.signals import NAMES, is_business_name, warned
from verify.trust import MORE, more, score
OLD = ["learn/receipts", "learn/bills", "learn/indian", "learn/mixed", "learn/photos"]; NEW = ["learn/receipts6", "learn/bills6", "learn/mixed6", "learn/photos6"]

def table(names):
    X, y, page, info = [], [], [], []; E = json.load(open("eval/errata.json"))
    for s in names:
        _, near, skip, _ = SETS[s]; R = readings(s)
        for p in rows(s):
            r = R.get(p["id"])
            if r is None or r["look"] != p["look"]: continue
            for f0, (f, v, x, ok, bad) in zip(p["fields"], check.clues(r, p["fields"])):
                g = E.get(s, {}).get(f"{p['id']} {f0['key']}", [p["gt"].get(f0["key"])])[0]          # official answers we found wrong, checked by eye: practice pages only
                if v is None or (is_empty(g) and skip): continue
                X.append([float(x[n]) for n in NAMES] + [float(z) for z in more(r, f, p["fields"], v, x, bad, warned(x), is_business_name(f))]); y.append(bool(is_right(f0, v, g, near))); page.append(f"{s}/{p['id']}"); info.append((s, f0["label"], v, g))
    return np.array(X), np.array(y), np.array(page), info

UP = "sure sure_typical sure_alone agrees line_shows_it sum_supports look2_same look2_sure books_ok named_ok page_has page_named page_sure all_agree id_ok names_agree looks_same share_same least_alike first_alone beside".split()
DOWN = "says_dont_know line_differs unclear_mark rival bad_type look2_differs books_wrong named_other page_missing page_other changed id_bad two_values two_meant a_fuller_one stop tax_lines".split()
SENSE = [1 if n in UP else -1 if n in DOWN else 0 for n in NAMES + MORE]          # common sense: more agreement never lowers trust, a warning never raises it

class Six:
    """Six small forests, averaged. A mistake counts three times as much as a right value."""
    def __init__(s, X, y, n=6):
        from sklearn.ensemble import HistGradientBoostingClassifier as H
        s.m = [H(max_iter=160, learning_rate=.05, max_leaf_nodes=8, min_samples_leaf=25, l2_regularization=3, monotonic_cst=SENSE, max_features=.4, random_state=r).fit(X, y, sample_weight=np.where(y, 1, 3)) for r in range(n)]
    def trust(s, X): return 1 / (1 + np.exp(-np.mean([m.decision_function(X) for m in s.m], 0)))
def fit(X, y): return Six(X, y)

def forest(S):
    """The trees as plain numbers: [clue, limit, left, right] or [-1, value]."""
    out, k = [], len(S.m)
    for m in S.m:
        for (t,) in m._predictors: out.append([[-1, round(float(n["value"]) / k, 9)] if n["is_leaf"] else [int(n["feature_idx"]), float(n["num_threshold"]), int(n["left"]), int(n["right"])] for n in t.nodes])
    return {"base": float(np.mean([np.ravel(m._baseline_prediction)[0] for m in S.m])), "trees": out}

def held_out(X, y, page, rounds=3):
    P = np.zeros(len(y)); U = np.unique(page)
    for r in range(rounds):
        part = dict(zip(np.random.default_rng(r).permutation(U), np.arange(len(U)) % 5)); q = np.array([part[p] for p in page])
        for i in range(5): P[q == i] += fit(X[q != i], y[q != i]).trust(X[q == i]) / rounds
    return P

def cut(P, y, most):
    """The loosest limit with at most this share wrong among the accepted."""
    o = np.argsort(-P, kind="stable"); w = np.cumsum(~y[o]); n = np.arange(1, len(o) + 1); ok = np.where(w / n <= most)[0]
    return (float(P[o][ok[-1]]), int(n[ok[-1]]), int(w[ok[-1]])) if len(ok) else (1.0, 0, 0)

if __name__ == "__main__":
    import os
    S = OLD + [s for s in NEW if os.path.exists(f"runs/{s.replace('/', '_')}.jsonl")]; X, y, page, info = table(S); print(len(set(page)), "practice pages,", len(y), "values, Patram right", f"{y.mean():.1%}")
    P = held_out(X, y, page); m = fit(X, y); F = forest(m)
    a = np.array([score(F, x) for x in X[:400]]); assert np.allclose(a, m.trust(X[:400]), atol=1e-6), "the plain trees do not give the same answer"
    L = {"strict": .002, "careful": .01, "fast": .02}; out = {"names": NAMES + MORE, "forest": F, "limits": {}, "practice": {}}
    for n, t in L.items(): c, k, w = cut(P, y, t); out["limits"][n] = c; out["practice"][n] = dict(target=t, accepted=k, wrong=w, values=len(y)); print(f"{n:8} limit {c:.4f}: accepts {k / len(y):.1%} of held-out practice values, {w} wrong ({w / max(k, 1):.2%})")
    json.dump(out, open("verify/trust.json", "w")); print("saved verify/trust.json", len(F["trees"]), "trees")
