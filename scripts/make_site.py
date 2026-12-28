"""Fills the website with measured numbers and saved answers only.   python scripts/make_site.py saved.json   -> site/data.js"""
import json, os, shutil, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R = json.load(open("results/results.json")); C = {c["way"]: c for c in json.load(open("results/compare.json"))}; S = json.load(open("results/speed.json"))
if len(sys.argv) > 1:
    A = json.load(open(sys.argv[1])) + json.load(open("site/data/misses.json")); say = lambda v: {"True": "Yes", "False": "No"}.get(str(v), v)
    json.dump([dict(id=a["file"].split(".")[0], name=a["name"], seconds=a["seconds"], auto=a.get("auto", False), miss=a.get("miss", False), values=[dict(field=v["field"], value=say(v["value"]), status=v["status"], why=v["why"][:4], choose=v["choose"], **({k: v[k] if k in ("trust", "hard") else v[k][:4] for k in ("trust", "hard", "yes", "no")} if v.get("yes") is not None else {}), **{k: say(v[k]) if k == "first" else v[k] for k in ("first", "truth", "cell", "named", "blank") if k in v}) for v in a["values"]]) for a in A], open("site/data/examples.json", "w"), ensure_ascii=False, indent=1)
X = json.load(open("site/data/examples.json")); K = [k for n, k in R["exams"].items() if n != "Damaged on purpose"]; T = {k: sum(e[k] for e in K) for k in ("pages", "values", "accepted", "wrong")}
D = dict(total=T, alone=dict(answered=C["Patram alone"]["accepted"], wrong=C["Patram alone"]["wrong"]), kinds=R["kinds"], damage=R["damage"], exams=[dict(name=n, **e) for n, e in R["exams"].items()], speed=S, examples=X)
open("site/data.js", "w").write("window.DATA=" + json.dumps(D, ensure_ascii=False) + ";\n"); shutil.copy("docs/report.pdf", "site/report.pdf")
W = {n: v for n, v in json.load(open("results/at_one_percent.json")).items()} if os.path.exists("results/at_one_percent.json") else {}
Z = json.load(open("results/modes.json")); G = json.load(open("results/pages.json")); own = sum(o["pages"] for o in G["tongues"] if o["id"] not in ("english", "hindi", "kannada", "korean", "portuguese", "indonesian")); D.update(G)
D["tonguesure"] = f"Portuguese, Indonesian and most of the Russian pages are real papers. The Hindi, Kannada and Korean ones come from public sets made by computer. For the other languages we made {own} simple shop bills ourselves, eight each, and no native speaker has checked our wording. So read those as a first look and not as proof. Only Portuguese and Indonesian pages were also used for practice."
D["path"] = [dict(v=v, t=t, d=d) for v, t, d in [
    ("1", "Rules for one kind of receipt", "It caught all 13 wrong totals on shop receipts, and was no use on any other paper."),
    ("2", "Any paper, any question", "It finds the sums on the page by itself. On Indian papers it had not seen, it accepted 74 of 100 values and let 2 mistakes in."),
    ("3", "A copy of the whole page", "A value must also stand next to its name on Patram's own copy of the page. Of 3,942 values, 27 mistakes got in. Patram alone: 230."),
    ("4", "Photos, tick boxes and PDFs", "It stands photos up and flattens them, and can read a paper without being told what to look for. On sealed unusual papers 97.8% of what it accepted was right. We wanted 99."),
    ("5", "Whose value is it?", "Most of those mistakes were read correctly, but belonged to the wrong person. Now it lists every value you could mean, and asks. 5,783 values, 47 mistakes."),
    ("6", "You choose how careful", "Six checkers, averaged, look at 54 clues. Strict, Careful or Fast. On the same 5,783 values: 38 mistakes, and a little more accepted. Then we opened 610 sealed pages, and kept adding papers it had never seen.")]]
D.update(papers=Z["papers"], modes=Z["modes"], limits=Z["limits"], curve=Z["curve"]); D["ways"] = W; D["api"] = os.environ.get("API", "https://check-live.100xprompt.com"); open("site/data.js", "w").write("window.DATA=" + json.dumps(D, ensure_ascii=False) + ";\n")
REPO = os.environ.get("REPO", "https://github.com/Nipurn123/100x-check"); NAV = [("how-it-works", "How<span> it works</span>"), ("results", "Results"), ("languages", "Languages"), ("data", "Data"), ("try", "Try it"), ("code", "Code")]
PAGES = {"home": ("100X Check: drop in any paper, and it tells you what you can trust", None), "how-it-works": ("How it works: 100X Check", ("results", "Results", "{values} values, and what went wrong")), "results": ("Results on {kinds} kinds of paper: 100X Check", ("languages", "Languages", "All 22 of India, and more")), "languages": ("Languages: 100X Check", ("data", "Data", "Every set of pages we used")), "data": ("Data: 100X Check", ("try", "Try it", "Drop in your own paper")), "try": ("Try it: 100X Check", ("code", "Code", "Repeat every number yourself")), "code": ("Code and report: 100X Check", ("", "Home", "Back to the story"))}
def words(n): a = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); t = "x x twenty thirty forty fifty sixty seventy eighty ninety".split(); return a[n] if n < 20 else t[n // 10] + ("-" + a[n % 10] if n % 10 else "")
def fill(x): return x.replace("{Kinds}", words(len(D["kinds"])).capitalize()).replace("{kinds}", str(len(D["kinds"]))).replace("{values}", f"{D['total']['values']:,}")
for page, (title, nxt) in PAGES.items():
    r = "" if page == "home" else "../"; body = open(f"site_src/{page}.html").read().replace("{r}", r).replace("{repo}", REPO); nav = "".join(f'<a href="{r}{k}/"{" aria-current=page" if k == page else ""}>{t}</a>' for k, t in NAV)
    after = f'<a class="next" href="{r}{nxt[0]}{"/" if nxt[0] else ""}"><span>{nxt[2]}</span><b>{nxt[1]}</b></a>' if nxt else ""
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<meta name="description" content="An AI can read your bills and forms, but it does not say when it is wrong. 100X Check accepts the answers that are safe and asks you about the rest. Tested on {{kinds}} kinds of paper.">
<meta property="og:title" content="{title}"><meta property="og:description" content="Drop in any paper. It tells you what you can trust."><meta property="og:image" content="https://check.100xprompt.com/img/share.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="{'#0f1a35' if page == 'results' else '#dce8df'}">
<link rel="icon" href="{r}img/mark.svg" type="image/svg+xml"><link rel="preload" href="{r}fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}style.css"></head>
<body data-root="{r}" class="p-{page}"><a class="skip" href="#main">Skip to the page</a>
<header class="top"><a class="brand" href="{r or './'}">100X Check</a><nav aria-label="Main">{nav}</nav></header>
<main id="main">
{body}{after}
</main>
<footer><p>100X Check by 100X Prompt. Built on Patram 1.5, the document model by BharatGen. <a href="{r}report.pdf">Report</a></p><p>Every paper shown here is invented. The people do not exist.</p></footer>
<script src="{r}data.js"></script><script src="{r}app.js"></script></body></html>
"""
    html = fill(html)
    d = "site" if page == "home" else f"site/{page}"; os.makedirs(d, exist_ok=True); open(d + "/index.html", "w").write(html)
print(T, D["alone"], len(X), "examples")
