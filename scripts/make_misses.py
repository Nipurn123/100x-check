"""Four papers from the exams, made by us, on which Patram alone gives a wrong answer. Chosen for that reason, and the website says so.
Uses the saved answers in runs/ and the known right answers.   python scripts/make_misses.py   -> site/data/misses.json"""
import json, sys; sys.path.insert(0, ".")
import check
from eval.score import is_right, readings
from eval.sets import SETS, rows
from verify.decide import one_of, pick
from verify.normalize import is_empty
WHICH = [("exam/indian", 38, "courier", "Courier slip"), ("fresh/tongues2", 20, "nepali", "Nepali bill, dark photo"), ("exam/life", 42, "discharge", "Hospital discharge paper"), ("fresh/tongues2", 74, "manipuri", "Shop bill in Manipuri")]
SHOW = {148.9: "₹ 148.90"}; out = []
for s, i, key, name in WHICH:
    p = next(p for p in rows(s) if p["id"] == i); r = readings(s)[i]; F = p["fields"]; first = pick(r["extract"]["text"], F); V = []
    for f, v in zip(F, check.judge(r, F)):
        g = p["gt"].get(f["key"]); a = one_of(first.get(f["key"], (0, None))[1]); a = None if is_empty(a) else str(a); x = {k: v[k] for k in ("field", "value", "status", "why", "choose", "trust", "hard", "yes", "no") if k in v} | {"first": a}
        if a is not None and not is_empty(g) and not is_right(f, a, g, SETS[s][1]): x["truth"] = SHOW.get(g, str(g))
        assert not ("truth" in x and x["status"] == "accept"), "the tool accepted this one: show it as our own mistake, not here"
        V.append(x)
    out.append(dict(file=key + ".png", name=name, seconds=None, auto=False, miss=True, img=p["img"], values=V))
    print(name, [(x["field"], x["first"], "->", x["truth"], x["status"], round(x["trust"], 3), [c["value"] for c in x["choose"]]) for x in V if "truth" in x], sum(x["status"] == "accept" for x in V), "of", len(V)); 
print("fast limit", check.TRUST["limits"]["fast"]); json.dump(out, open("site/data/misses.json", "w"), ensure_ascii=False, indent=1)
