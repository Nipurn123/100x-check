/* Every number comes from data.js, which scripts/make_site.py writes from the measured results. */
const D = window.DATA, ROOT = document.body.dataset.root, $ = i => document.getElementById(i), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e };
const nf = n => n.toLocaleString("en-IN"), pc = (a, b) => Math.round(100 * a / b), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), part = (p, a, b) => clamp((p - a) / (b - a));
const small = matchMedia("(max-width:900px)"), still = matchMedia("(prefers-reduced-motion:reduce)");
const progress = s => { const r = s.getBoundingClientRect(); return clamp(-r.top / Math.max(r.height - innerHeight, 1)) };

let open_, land, looks, plan, dots, P = null;

if ($("open")) {
/* 1. the pile, and the bill that comes forward. centre in % of the window, turn in degrees */
const PILE = { lab: [[84, 29, 9], [128, -10, 16]], claim: [[64, 27, -8], [66, -60, -14]], hindi: [[92, 58, 5], [140, 62, 14]], trick: [[61, 80, 6], [58, 160, 12]], loan: [[83, 83, -5], [122, 150, -13]] };
const photo = $("photo"), hero = document.querySelector(".hero"), find = $("find"), pile = [...document.querySelectorAll(".pile img")];
const RATIO = 1286 / 1500, FLAT = 991 / 1200;
const SMALLPILE = { lab: [70, 26, 8], claim: [32, 28, -9], hindi: [76, 66, 6], trick: [28, 72, 5], loan: [51, 50, -4] };
let landed = still.matches ? 1 : 0;
open_ = p => {
  const w = innerWidth, h = innerHeight;
  if (small.matches) { pile.forEach(i => { const [x, y, r] = SMALLPILE[i.dataset.p], W = i.offsetWidth; i.style.transform = `translate(${x / 100 * w - W / 2}px,${y / 100 * .74 * w - W * FLAT / 2}px) rotate(${r}deg)` }); photo.style.width = ""; hero.style.opacity = find.style.opacity = find.style.visibility = ""; return }
  const t = ease(part(p, .06, .46)), W = pile[0].offsetWidth;
  pile.forEach((i, n) => { const [a, b] = PILE[i.dataset.p], d = 1 - ease(clamp(landed * 2.1 - n * .2)); i.style.transform = `translate(${mix(a[0], b[0], t) / 100 * w - W / 2}px,${(mix(a[1], b[1], t) / 100 - d * .9) * h - W * FLAT / 2}px) rotate(${mix(a[2], b[2], t) + d * 14}deg)` });
  const big = Math.min(w * .46, h * .78 / RATIO), pw = mix(w * .34, big, t), d = 1 - ease(clamp(landed * 2.1 - 1.05)), gut = parseFloat(getComputedStyle(find).right);
  photo.style.width = pw + "px"; photo.style.transform = `translate(${mix(.755 * w, gut + big / 2, t) - pw / 2}px,${(mix(.51, .52, t) - d * .9) * h - pw * RATIO / 2}px) rotate(${mix(-3, 0, t) - d * 10}deg)`;
  const o = part(p, .03, .16), f = part(p, .42, .54); hero.style.opacity = 1 - o; hero.style.visibility = o >= 1 ? "hidden" : "visible"; hero.style.transform = `translateY(calc(-50% - ${o * 60}px))`; find.style.opacity = f; find.style.visibility = f > 0 ? "visible" : "hidden";
}
land = () => { if (still.matches || small.matches) { landed = 1; return } const t0 = performance.now(); (function f(t) { landed = clamp((t - t0) / 1500); open_(progress($("open"))); if (landed < 1) requestAnimationFrame(f) })(t0) }

/* find the wrong one */
const bill = (e => ({ ...e, values: e.values.filter(v => !v.cell) }))(D.examples.find(e => e.id === "hospital")), wrong = bill.values.find(v => v.status !== "accept");
bill.values.forEach(v => { const li = el("li"), b = el("button"); b.type = "button"; b.append(el("span", "", v.field), el("b", "", v.value)); b.onclick = () => v === wrong ? reveal() : (b.classList.add("was"), $("ask").textContent = `${v.field} is right. Look again.`); if (v === wrong) b.id = "bad"; li.append(b); $("answers").append(li) });
function reveal() { const near = !photo.classList.contains("near"); photo.classList.toggle("near", near); $("bad").classList.add("hit"); $("ask").innerHTML = ""; $("ask").append(el("b", "", `The paper says ${wrong.choose[1].value.split(" ")[0]}. The AI said ${wrong.value.split(" ")[0]}.`), " One letter, and a hospital bill belongs to somebody else."); $("show").textContent = near ? "Show the whole paper" : "Show me again" }
$("show").onclick = reveal;
$("aloneline").textContent = `In our tests it got something wrong on ${nf(D.papers.alone)} of ${nf(D.papers.tested)} papers, and never once said so.`;
}

if ($("looks")) {
/* 2. seven looks laid on top of each other. The answers below are the real ones from this bill. */
const WAYS = ["All values at once", "This value alone", "The printed line", "Every number on the page", "A sharper picture", "A copy of the whole page", "Who else could it be?"];
const [A, B] = [WAYS.map(() => "7,730.00"), ["Mecra", "Mecra", "Mecra", null, "Mecra", "Mecra", "Meera"]];
const OFF = [[-22, -19, -9], [19, -24, 7], [-26, 14, 6], [24, 18, -8], [4, -30, 4], [-7, 28, -5], [30, -3, 9]];
const lay = (box, L) => L.map((t, i) => { const s = el("span", t === "Meera" ? "odd" : ""); if (t && box === "b") s.append(t.slice(0, 2), el("i", "", t[2]), t.slice(3)); else s.textContent = t || ""; $(box).append(s); return s });          // the third letter sits in a box of its own, so only that letter can clash
const sa = lay("a", A), sb = lay("b", B); WAYS.forEach(w => { const li = el("li"); li.append(el("span", "", w), el("b", "", "")); $("ways").append(li) }); const ways = [...$("ways").children];
let act = -1;
looks = p => {
  const first = p < .5, L = first ? A : B, S = first ? sa : sb, O = first ? sb : sa, q = first ? part(p, .02, .36) : part(p, .54, .88), u = Math.min(innerWidth, 1500) / 100;
  O.forEach(s => s.style.opacity = 0);
  S.forEach((s, i) => { if (!L[i]) return; const a = i * .105, t = ease(part(q, a, a + .3)), seen = part(q, a - .02, a + .07), r = 1 - t, odd = L[i] === "Meera"; s.style.opacity = seen * (odd ? .8 : mix(.2, .34, t)); s.style.transform = `translate(${OFF[i][0] * r * u * .62}px,${OFF[i][1] * r * u * .5}px) rotate(${OFF[i][2] * r}deg)` });
  ways.forEach((li, i) => { const on = q > i * .105 + .03 && L[i]; li.classList.toggle("on", !!on); li.classList.toggle("odd", L[i] === "Meera"); li.lastChild.textContent = L[i] ? (on ? L[i] : "") : "not a number" });
  const done = q >= .97; $("sa").classList.toggle("in", first && done); $("sb").classList.toggle("in", !first && done);
  const now = first ? 0 : 1; if (now !== act) { act = now; $("lh").textContent = now ? "Now the name. Six looks." : "So we make it look again, in seven different ways."; $("lp").textContent = now ? "Five of them say Mecra. If we only counted votes, the mistake would win." : "Same paper, a new question each time. We lay the answers on top of each other." }
  $("lu").textContent = done ? (first ? "Balance due. Seven looks, one answer. Nobody has to check this one." : "Patient name. One look read Meera, and one is enough to ask you.") : ""; $("lu").style.opacity = done ? 1 : 0;
}
}

if ($("lie")) {
/* 3 and 4. the bill that lies, the form with two people */
const io = new IntersectionObserver(E => E.forEach(e => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target) } }), { threshold: .32 }); ["lie", "two"].forEach(i => io.observe($(i)));
$("choice").querySelectorAll("button").forEach(b => b.onclick = () => { $("choice").querySelectorAll("button").forEach(x => x.classList.toggle("sel", x === b)); ["p1", "p2"].forEach(k => { const m = document.querySelector("#two ." + k); m.classList.toggle("sel", k === b.dataset.k); m.classList.toggle("off", k !== b.dataset.k) }); $("choice").querySelector(".picked").textContent = `Saved: the ${b.dataset.k === "p1" ? "applicant" : "co-applicant"}'s number. You decided, not the AI.` });
}

if ($("wall")) {
/* 5. thirty-six kinds */
const tell = k => $("tell").textContent = k ? `${k.kind}: ${nf(k.accepted)} of ${nf(k.values)} values accepted, ${k.wrong ? k.wrong + " of them wrong" : "none of them wrong"}.` : "Touch a paper to see its numbers.";
D.kinds.forEach((k, n) => { const li = el("li"), b = el("button"), i = el("i"), h = pc(k.accepted, k.values); b.type = "button"; i.style.setProperty("--h", h); i.style.setProperty("--n", n); if (h < 22) i.className = "low"; i.append(el("em", "", h + "%")); if (k.wrong) i.append(el("s", "", k.wrong + " wrong")); b.append(i, el("span", "", k.kind)); b.onmouseenter = b.onfocus = b.onclick = () => tell(k); li.append(b); $("wall").append(li) }); tell();
}

if ($("dots")) {
/* 6. every paper is a dot */
const N = D.papers.tested, BAD = D.papers.alone, LET = D.papers.ours, OKN = N - BAD + LET, cv = $("dots"), cx = cv.getContext("2d"); let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const order = [...Array(N).keys()]; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1));[order[i], order[j]] = [order[j], order[i]] }
/* red: papers with a wrong answer nobody was warned about. LET of them stay, on the others the mistake is caught: they move to the side */
const let_ = new Set(); while (let_.size < LET) let_.add(Math.floor(rnd() * OKN)); const isBad = i => i < OKN ? let_.has(i) : (i - OKN) < BAD - LET, bad = order.map((_, i) => isBad(i));
plan = () => {
  const w = cv.clientWidth, h = cv.clientHeight, r = Math.min(devicePixelRatio || 1, 2); cv.width = w * r; cv.height = h * r; cx.setTransform(r, 0, 0, r, 0, 0);
  const s = small.matches, box = s ? [20, h * .42, w - 40, h * .52] : [w * .42, h * .13, w * .52, h * .74], grid = (n, [x, y, W, H]) => { const g = Math.sqrt(W * H / n), c = Math.floor(W / g), R = Math.ceil(n / c), k = Math.min(W / c, H / R); return i => [x + (i % c + .5) * k, y + (Math.floor(i / c) + .5) * k, k] };
  const all = grid(N, box), gap = s ? 26 : 34, big = s ? [box[0], box[1], box[2], box[3] * .74 - gap / 2] : [box[0], box[1], box[2] * .76 - gap / 2, box[3]], tray = s ? [box[0], box[1] + box[3] * .76, box[2], box[3] * .24] : [box[0] + box[2] * .79, box[1], box[2] * .21, box[3]], g1 = grid(OKN, big), g2 = grid(N - OKN, tray), slot = [...Array(N - OKN).keys()]; let q = 99; const rr = () => (q = q * 16807 % 2147483647) / 2147483647; for (let i = slot.length - 1; i > 0; i--) { const j = Math.floor(rr() * (i + 1));[slot[i], slot[j]] = [slot[j], slot[i]] }
  P = order.map((o, i) => ({ a: all(o), b: i < OKN ? g1(i) : g2(slot[i - OKN]), bad: bad[i], tray: i >= OKN })); P.big = big; P.tray = tray; P.s = s
}
dots = p => {
  if (!P) plan(); const red = part(p, .2, .34), mv = ease(part(p, .54, .82)), w = cv.clientWidth, h = cv.clientHeight; cx.clearRect(0, 0, w, h);
  for (const d of P) { if (d.bad) continue; const x = mix(d.a[0], d.b[0], mv), y = mix(d.a[1], d.b[1], mv), k = mix(d.a[2], d.b[2], mv) * .56; cx.fillStyle = d.tray ? `rgba(${mix(140, 176, mv)},${mix(178, 160, mv)},${mix(160, 255, mv)},${mix(.75, .85, mv)})` : "rgba(140,178,160,.75)"; cx.fillRect(x - k / 2, y - k / 2, k, k) }
  for (const d of P) { if (!d.bad) continue; const x = mix(d.a[0], d.b[0], mv), y = mix(d.a[1], d.b[1], mv), t = d.tray ? mv : 0, k = mix(d.a[2], d.b[2], mv) * mix(mix(.56, 1.02, red), .6, t); cx.fillStyle = `rgba(${mix(mix(140, 255, red), 176, t)},${mix(mix(178, 92, red), 160, t)},${mix(mix(160, 78, red), 255, t)},${mix(.75, 1, red)})`; cx.fillRect(x - k / 2, y - k / 2, k, k) }
  if (mv > .9) { cx.globalAlpha = (mv - .9) * 10; cx.fillStyle = "#fff"; cx.font = `650 ${P.s ? 15 : 18}px Anek, sans-serif`; cx.textAlign = "left"; cx.fillText(`Wrong and not noticed: ${nf(LET)}`, P.big[0], P.big[1] - 14); cx.fillText(`Mistake caught: ${nf(N - OKN)}`, P.tray[0], P.tray[1] - 14); cx.globalAlpha = 1 }
  const n = p < .17 ? 0 : p < .56 ? 1 : 2; document.querySelectorAll(".step").forEach((s, i) => s.classList.toggle("on", i === n))
}
$("n0").textContent = `We tested ${nf(N)} papers.`; $("n1").textContent = `${nf(BAD)} had a wrong answer.`; $("n1p").textContent = `That is about 1 paper in ${Math.round(N / BAD)} if you trust the AI alone. It does not tell you which.`; $("n2").textContent = `${LET} are left.`; $("n2p").textContent = `About 1 paper in ${Math.round(N / LET)}. On the other ${nf(BAD - LET)}, 100X Check caught the mistake and asked a person. On ${nf(D.papers.untouched)} papers nobody had to look at anything. On the rest, a person checks only the doubtful answers.`;
}

if ($("ruin")) {
/* 7. damage */
const SAY = { "not damaged": "Not damaged", trick: "Planted false total", cut: "Bottom half missing", blur: "Blurred", small: "Tiny picture", tilt: "Tilted", faded: "Faded", photocopy: "Bad photocopy" };
D.damage.forEach(d => { const li = el("li", d.damage.replace(" ", "-")), f = el("figure"), i = el("img"), b = el("b"), r = el("div", "bar"), q = el("i"); i.src = d.damage === "small" ? ROOT + "img/tiny.webp" : ROOT + "img/claim.webp"; i.loading = "lazy"; i.alt = ""; f.append(i); b.append(el("span", "", SAY[d.damage]), el("span", "", pc(d.accepted, d.values) + "% accepted")); q.style.width = 100 * d.accepted / d.values + "%"; r.append(q); li.append(f, b, r, el("small", "", d.wrong ? `${d.wrong} wrong let in` : "none wrong")); $("ruin").append(li) });
}

/* 8. your own paper, or one of ours */
const API = ["localhost", "127.0.0.1"].includes(location.hostname) ? "http://localhost:8090" : D.api;
const shelf = (mode, f) => new Promise((y, n) => { const q = indexedDB.open("100x-check", 1); q.onupgradeneeded = () => q.result.createObjectStore("s"); q.onerror = n; q.onsuccess = () => { const t = q.result.transaction("s", mode), r = f(t.objectStore("s")); t.oncomplete = () => y(r.result); t.onerror = n } });          // carries a dropped file from the home page to this one, inside the visitor's own browser
const TYPES = /^(image\/(jpeg|png|webp)|application\/pdf)$/, asUrl = f => new Promise((y, n) => { const r = new FileReader(); r.onload = () => y(r.result); r.onerror = n; r.readAsDataURL(f) });
if ($("drop")) {
let paper = null, vals = [], turn = 0, awake = null; const chips = [];
const say = (t, bad) => { $("tally").textContent = t; $("tally").classList.toggle("bad", !!bad) }, up = x => x.replace(/^./, c => c.toUpperCase());
const slips = (a, b) => { a = a.toLowerCase(); b = b.toLowerCase(); let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const q = [i]; for (let j = 1; j <= b.length; j++) q[j] = Math.min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (a[i - 1] !== b[j - 1])); p = q } return p[b.length] };
const question = c => c.length === 2 && c[0].value.length > 4 && slips(c[0].value, c[1].value) <= 2 ? "We read this in two ways. Which one is right?" : `This paper shows ${c.length === 2 ? "two" : "more than one"}. Which one do you mean?`;
const word = { accept: "Accepted", review: "Please check", "can't read": "Not found" }, nice = v => ({ True: "Yes", False: "No" }[v] || v);
/* the three modes: the paper is read once, the switch only moves the limit */
let mode = "careful", LIM = D.limits; const MSAY = { strict: "Accepts only what is almost certain. For payments, tax and health.", careful: "For everyday office work.", fast: "Asks you less. For sorting a big pile." };
const judged = v => { if (v.trust == null || v.value == null || v.done || !v.yes) return v; const ok = !v.hard && v.trust >= LIM[mode]; v.status = ok ? "accept" : "review"; v.why = ok ? v.yes : v.no; return v };
const setMode = m => { mode = m; [...$("modes").querySelectorAll("button")].forEach(b => { b.setAttribute("aria-checked", b.dataset.m === m); b.tabIndex = b.dataset.m === m ? 0 : -1 }); $("msay").textContent = MSAY[m]; const was = vals.map(v => v.status); vals.forEach(judged); vals.forEach((v, i) => { if (v.status !== was[i]) { v.shown = false; redraw(v, i) } }); if (vals.length) tally() };
$("modes").onclick = e => e.target.dataset.m && setMode(e.target.dataset.m); $("modes").onkeydown = e => { const M = ["strict", "careful", "fast"], d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: 2, ArrowUp: 2 }[e.key]; if (d) { e.preventDefault(); const m = M[(M.indexOf(mode) + d) % 3]; setMode(m); $("modes").querySelector(`[data-m=${m}]`).focus() } };
function tally() { if (who === "both") { const O = odd(), n = O.length, g = vals.filter(v => v.first != null).length, left = O.filter(v => !v.done).length; if (known()) return say(`${n} of ${g} answers ${n > 1 ? "are" : "is"} wrong. Patram alone did not warn you.`); const w = O.filter(wrong).length; return say(!n ? "Patram and 100X Check agree on everything." : left ? `${left} of ${g} answers need${left > 1 ? "" : "s"} your eye. Patram alone did not warn you.` : w ? `${w} of ${g} answers ${w > 1 ? "were" : "was"} wrong. Patram alone did not warn you.` : "You checked them all. They were right.") }
  if (who === "alone") { const g = vals.filter(v => v.first != null).length, w = vals.filter(wrong).length; return say(`Patram alone gives ${g} answer${g === 1 ? "" : "s"}. ${w ? `${w} ${w > 1 ? "are" : "is"} wrong, and it did not warn you.` : "It never says when it is unsure."}`) } const n = f => vals.filter(f).length, a = n(v => v.status === "accept"), b = n(v => v.value == null && !v.done), r = n(v => v.status !== "accept" && v.value != null && !v.done), all = vals.length - b, form = vals.some(v => v.blank); say((!all ? "Nothing is filled in on this paper." : a ? `${a} of ${all} accepted.` : "Nothing accepted.") + (r ? ` ${r} need${r > 1 ? "" : "s"} your eye.` : "") + (b && all ? form ? ` ${b} left blank.` : ` ${b} not found.` : "") + (!r && !b && all ? vals.some(v => v.done) ? " You have checked the rest." : " Nothing left to check." : "")) }
function row(v, i) {
  const k = v.done ? "done" : v.status === "accept" ? "accept" : v.status === "review" ? "review" : "blank", li = el("li", k), c = v.choose || [], set = x => { v.value = x; v.done = true; redraw(v, i); tally() }; v.el = li;
  li.append(el("span", "", v.field + (v.page ? `, page ${v.page}` : "")), el("b", "", v.value == null ? (v.blank ? "Nothing filled in" : "Nothing found") : nice(v.value)), el("i", "stamp" + (v.shown ? "" : " land"), k === "done" ? "You checked" : v.blank ? "Left blank" : word[v.status])); li.querySelector(".stamp").style.animationDelay = i * 90 + "ms"; v.shown = true;
  if (who === "alone") return alone(li, v);
  if (v.done && v.first != null && flat(v.first) !== flat(v.value)) li.append(el("p", "was", `Patram alone said: ${nice(v.first)}`));
  if (k === "accept") li.append(el("p", "", up(v.why.slice(0, 2).join(", ")) + "."));
  else if (k !== "done") { if (c.length > 1) { const w = el("div", "pick"); w.append(el("p", "", question(c))); c.forEach(x => { const b = el("button"); b.type = "button"; b.append(el("b", "", x.value)); if (x.whose) b.append(el("span", "", x.whose)); b.onclick = () => set(x.value); w.append(b) }); li.append(w) } else { li.append(el("p", "", up((v.why[0] || "Not sure enough")) + ".")); if (v.value != null) { const b = el("button", "right", "This is right"); b.type = "button"; b.onclick = () => set(v.value); li.append(b, typed(v, set)) } } }
  return li }
/* the same paper twice: what Patram says when it is asked once, and what we make of it. Only what a person corrected is called wrong */
let who = "both", firsts = new Map(); const flat = x => String(x).toLowerCase().replace(/[\s,]+/g, ""), wrong = v => v.truth != null || v.done && v.first != null && flat(v.first) !== flat(v.value);          // truth: on our own examples we know the right answer
const typed = (v, set) => { const f = el("form", "fix"), i = el("input"), b = el("button", "right", "Save"); i.type = "text"; i.placeholder = "Or type what the paper says"; i.setAttribute("aria-label", `${v.field}: type what the paper says`); f.append(i, b); f.onsubmit = e => { e.preventDefault(); if (i.value.trim()) set(i.value.trim()) }; return f };
const number = x => { const n = flat(x).replace(/^(rs\.?|inr|[₹$€£])/, ""); return /^-?\d+(\.\d+)?$/.test(n) ? +n : null }, asPrinted = v => { const n = v.first == null ? null : number(v.first); if (n != null && v.value != null && n === number(v.value)) v.first = v.value; return v };          // 2500.0 and 2,500.00 are the same answer
const alone = (li, v) => { li.className = wrong(v) ? "review" : "plain"; li.replaceChildren(el("span", "", v.field), el("b", "", v.first == null ? "Nothing found" : nice(v.first))); if (wrong(v)) li.append(el("i", "stamp", "Wrong"), el("p", "", v.truth != null ? `The paper says: ${v.truth}` : `You checked the paper: ${nice(v.value)}`)); return li };
/* side by side: only the answers that matter. On our own examples the wrong ones, on your paper the doubtful ones */
const known = () => vals.some(v => v.truth != null), odd = () => vals.filter(v => wrong(v) || !known() && v.status !== "accept" && v.first != null && v.value != null);
function duo() {
  const box = $("duo"), O = odd(); box.replaceChildren(); if (who !== "both" || !vals.length) return; const rest = vals.filter(v => v.first != null).length - O.length, more = vals.filter(v => v.first != null && v.status !== "accept" && !wrong(v)).length;
  if (O.length) { const h = el("div", "duohead"); h.append(el("b", "", "Patram alone"), el("b", "", known() ? "What the paper says" : "With 100X Check")); box.append(h) }
  O.forEach(v => {
    const w = wrong(v), c = v.choose || [], d = el("div", "duorow"), a = el("div", w ? "bad" : ""), b = el("div", w ? "good" : ""), set = x => { v.value = x; v.done = true; duo(); tally() };
    d.append(el("span", "", v.field + (v.page ? `, page ${v.page}` : ""))); a.append(el("b", "", nice(v.first)), el("small", "", w ? "Wrong, and no warning" : "No warning"));
    if (v.truth != null) b.append(el("b", "", v.truth), el("small", "", v.status === "accept" ? "100X Check missed it too" : "100X Check caught it and asks a person"));
    else if (v.done) b.append(el("b", "", nice(v.value)), el("small", "", "You checked"));
    else if (c.length > 1) { const p = el("div", "pick"); p.append(el("p", "", question(c))); c.forEach(x => { const o = el("button"); o.type = "button"; o.append(el("b", "", x.value)); if (x.whose) o.append(el("span", "", x.whose)); o.onclick = () => set(x.value); p.append(o) }); b.append(p) }
    else { b.append(el("p", "", "Please check. " + up(v.why[0] || "Not sure enough") + ".")); const o = el("button", "right", "It is right"); o.type = "button"; o.onclick = () => set(v.value); b.append(o, typed(v, set)) }
    d.append(a, b); box.append(d) });
  const f = el("p", "duoend", !O.length ? `No difference on ${rest} answers. ` : known() ? `The other ${rest} answer${rest > 1 ? "s are" : " is"} right. ${more ? `100X Check also asks about ${more} of them, to be sure. ` : ""}` : `The other ${rest} answers: no difference. `), l = el("button", "link", "Show all answers"); l.type = "button"; l.onclick = () => setWho("ours"); f.append(l); box.append(f) }
const setWho = w => { who = w; [...$("who").querySelectorAll("button")].forEach(b => { b.setAttribute("aria-checked", b.dataset.w === w); b.tabIndex = b.dataset.w === w ? 0 : -1 }); $("modes").hidden = w !== "ours" || !vals.some(v => v.yes); vals.forEach(v => v.shown = false); $("rows").replaceChildren(...(w === "both" ? [] : vals.flatMap((v, i) => v.cell ? [] : [row(v, i)]))); if (w === "both") $("found").replaceChildren(); else sheets(); duo(); if (vals.length) tally() };
$("who").onclick = e => e.target.dataset.w && setWho(e.target.dataset.w); $("who").onkeydown = e => { if (/^Arrow/.test(e.key)) { e.preventDefault(); const W = ["both", "alone", "ours"]; setWho(W[(W.indexOf(who) + (/Right|Down/.test(e.key) ? 1 : 2)) % 3]); $("who").querySelector(`[data-w=${who}]`).focus() } };
/* a table on the paper is shown as a table. A cell we are not sure of is a button: press it to choose */
const redraw = (v, i) => { const old = v.el; old.replaceWith(v.cell ? cell(v, i) : row(v, i)) };
function cell(v, i) {
  const k = v.done ? "done" : v.status === "accept" ? "accept" : v.status === "review" ? "review" : "blank", td = el("td", k), set = x => { v.value = x; v.done = true; redraw(v, i); tally() }, text = v.value == null ? "Nothing found" : nice(v.value); v.el = td;
  if (who === "alone") { td.className = wrong(v) ? "review" : ""; td.append(el("span", "", v.first == null ? "" : nice(v.first))); return td }
  if (k === "accept" || k === "done") { td.append(el("span", "", text)); td.title = k === "done" ? "You checked" : up(v.why.slice(0, 2).join(", ")) + "."; return td }
  const b = el("button", "ask1", text); b.type = "button"; b.setAttribute("aria-label", `${v.cell.join(", ")}: ${text}. Please check`); td.append(b);
  b.onclick = () => { if (td.querySelector(".pick")) return td.querySelector(".pick").remove(); const w = el("div", "pick"), c = (v.choose || []).length > 1 ? v.choose : v.value == null ? [] : [{ value: v.value, whose: "This is right" }]; w.append(el("p", "", c.length > 1 ? question(c) : up((v.why[0] || "Not sure enough")) + ".")); c.forEach(x => { const o = el("button"); o.type = "button"; o.append(el("b", "", x.value)); if (x.whose) o.append(el("span", "", x.whose)); o.onclick = () => set(x.value); w.append(o) }); td.append(w) };
  return td }
function sheets() {
  const P = new Map(); vals.forEach((v, i) => { if (!v.cell) return; const g = P.get(v.page || 0) || P.set(v.page || 0, { cols: [], rows: new Map() }).get(v.page || 0), [r, c] = v.cell; if (!g.cols.includes(c)) g.cols.push(c); (g.rows.get(r) || g.rows.set(r, new Map()).get(r)).set(c, [v, i]) });
  $("found").replaceChildren(...[...P].map(([p, g]) => { const w = el("div", "grid9"), t = el("table"), h = el("tr"), hd = el("thead"), bd = el("tbody"); h.append(el("th", "", p ? `Page ${p}` : ""), ...g.cols.map(c => { const x = el("th", "", c); x.scope = "col"; return x })); hd.append(h); g.rows.forEach((R, r) => { const tr = el("tr"), sure = [...R.values()].every(([v]) => v.named !== false), th = el("th", sure ? "" : "unsure", r); th.scope = "row"; if (!sure) th.title = "We could not confirm this name. Please check it."; tr.append(th, ...g.cols.map(c => R.has(c) ? cell(...R.get(c)) : el("td"))); bd.append(tr) }); t.append(hd, bd); w.append(t); if (t.querySelector(".unsure")) w.append(el("p", "", "Names in red are not confirmed. Please check them on the paper.")); return w })) }
const show = V => { vals = []; setMode(mode); vals = V.map(v => asPrinted(judged({ ...v, first: "first" in v ? v.first : firsts.get(v.field), shown: false, done: false }))); const cmp = vals.some(v => v.first != null); $("who").hidden = !cmp; setWho(cmp ? "both" : "ours") };
function put(url, name, own) { paper = own ? url : null; turn++; const P = own && url.startsWith("data:application/pdf"); $("empty").hidden = true; $("tp").hidden = P; $("pdf").hidden = !P; if (P) { const b = atob(url.split(",")[1]), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); $("pdf").src = URL.createObjectURL(new Blob([a], { type: "application/pdf" })) + "#toolbar=0&navpanes=0&view=FitH" } else { $("tp").src = url; $("tp").alt = name } $("drop").classList.add("has"); $("change").hidden = false; vals = []; firsts = new Map(); $("who").hidden = $("modes").hidden = true; $("rows").replaceChildren(); $("found").replaceChildren(); $("duo").replaceChildren(); $("note").textContent = ""; say(""); if (own) chips.forEach(b => b.setAttribute("aria-pressed", false)); ready() }
let how = "auto"; const HSAY = { auto: "It finds every field and every table row by itself.", mine: "Say it your way, with commas between. For a table, name the row and the column." };
const setHow = h => { how = h; [...$("how").querySelectorAll("button")].forEach(b => { b.setAttribute("aria-checked", b.dataset.h === h); b.tabIndex = b.dataset.h === h ? 0 : -1 }); $("wh").textContent = HSAY[h]; $("want").hidden = h === "auto" };
$("how").onclick = e => { if (!e.target.dataset.h) return; setHow(e.target.dataset.h); if (how === "mine") $("want").focus() }; $("how").onkeydown = e => { if (/^Arrow/.test(e.key)) { e.preventDefault(); setHow(how === "auto" ? "mine" : "auto"); $("how").querySelector(`[data-h=${how}]`).focus() } };
const ready = () => { $("go").disabled = !paper || awake === false };
function example(n) { const e = D.examples[n]; put(`${ROOT}img/${e.miss ? "miss-" : ""}${e.id}.webp`, e.name, false); chips.forEach((b, i) => b.setAttribute("aria-pressed", i === n)); $("want").value = e.auto ? "" : e.values.map(v => v.field).join(", "); setHow(e.auto ? "auto" : "mine"); show(e.values); $("note").textContent = e.seconds ? `Saved answers from a real run, which took ${Math.round(e.seconds)} seconds.` : "Saved answers from our tests. We made this paper, so we know the right answers." }
D.examples.forEach((e, n) => { const b = el("button", "", e.name); b.type = "button"; b.setAttribute("aria-pressed", false); b.onclick = () => example(n); chips.push(b); $(e.miss ? "tabs2" : "tabs").append(b) });
async function take(f) { if (!f) return; if (!TYPES.test(f.type)) return say("We cannot open this file. Use a PDF, JPG, PNG or WebP.", true); if (f.size > 15e6) return say("This file is too big. Use one under 15 MB.", true); put(await asUrl(f), f.name, true); $("want").value = ""; setHow("auto"); if (awake) $("go").focus({ preventScroll: true }) }
async function health() { const was = awake; try { awake = (await (await fetch(API + "/api/health", { signal: AbortSignal.timeout(6000) })).json()).awake } catch { awake = false } if (was !== awake) { $("live").className = "live " + (awake ? "yes" : "zzz"); $("live").textContent = awake ? "The reader is awake" : "The reader is asleep right now. Our examples still work." } ready() } $("live").textContent = "Looking for the reader"; health(); setInterval(() => document.hidden || health(), 30000);
$("go").onclick = async () => { const me = ++turn, t0 = Date.now(), fields = how === "auto" ? [] : $("want").value.split(/[,\n]/).map(x => x.trim()).filter(Boolean); if (how === "mine" && !fields.length) { say("Type what you are looking for, or switch to Auto.", true); return $("want").focus() } let line = how === "auto" ? "Looking for everything on your paper." : "The AI is reading your paper."; $("go").disabled = true; vals = []; firsts = new Map(); $("who").hidden = $("modes").hidden = true; $("rows").replaceChildren(); $("found").replaceChildren(); $("duo").replaceChildren(); $("note").textContent = ""; $("drop").classList.add("reading"); const tick = () => say(`${line} ${Math.round((Date.now() - t0) / 1000)} s`), T = setInterval(tick, 1000); tick(); if (small.matches) $("tally").scrollIntoView({ block: "start" });
  try { const r = await fetch(API + "/api/check", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ image: paper, fields }) }), rd = r.body.getReader(), dec = new TextDecoder(); let buf = "", last = null;
    const one = t => { if (!t.trim() || me !== turn) return; const d = JSON.parse(t); if (d.wait) line = d.wait; else if (d.early) { line = "Patram has answered. Now we check each answer."; firsts = new Map(d.early); $("rows").replaceChildren(...d.early.map(([f, v]) => { const li = el("li", "wait"); li.append(el("span", "", f), el("b", "", v == null ? "Still looking" : nice(v)), el("i", "stamp", "Checking")); return li })) } else last = d; if (!last) tick() };
    for (;;) { const { value, done } = await rd.read(); buf += dec.decode(value || new Uint8Array(), { stream: !done }); const L = buf.split("\n"); buf = L.pop(); L.forEach(one); if (done) break } one(buf);
    if (me !== turn) return; clearInterval(T); if (!last || last.error) { $("rows").replaceChildren(); return say(last ? last.error : "We lost the connection. Please try again.", true) } if (!last.values.length) return say("We found no filled-in fields. Type what you are looking for and try again.", true); LIM = last.limits || LIM; show(last.values); $("note").textContent = [`Read live in ${Math.round(last.seconds)} seconds.`, ...(last.notes || [])].join(" ") }
  catch { if (me === turn) { $("rows").replaceChildren(); say("The reader did not answer. Please try again in a minute.", true); health() } } finally { clearInterval(T); if (me === turn) $("drop").classList.remove("reading"); ready() } };
const pickFile = () => $("file").click(); $("drop").onclick = () => { if ($("drop").classList.contains("reading")) return; pickFile() }; $("drop").onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pickFile() } }; $("change").onclick = pickFile; $("file").onchange = e => { take(e.target.files[0]); e.target.value = "" };
addEventListener("drop", e => { e.preventDefault(); document.body.classList.remove("over"); take(e.dataTransfer.files[0]) }); addEventListener("paste", e => { const f = [...(e.clipboardData?.files || [])][0]; if (f) take(f) });
shelf("readwrite", s => { const g = s.get("paper"); g.onsuccess = () => s.delete("paper"); return g }).then(f => f ? take(f) : 0).catch(() => { });
}
/* a file dropped on any page goes to the try page */
let depth = 0; const files = e => [...(e.dataTransfer?.types || [])].includes("Files");
addEventListener("dragenter", e => { if (files(e)) { depth++; document.body.classList.add("over") } }); addEventListener("dragleave", e => { if (files(e) && --depth <= 0) { depth = 0; document.body.classList.remove("over") } }); addEventListener("dragover", e => { if (files(e)) e.preventDefault() });
if (!$("drop")) addEventListener("drop", async e => { if (!files(e)) return; e.preventDefault(); depth = 0; document.body.classList.remove("over"); const f = e.dataTransfer.files[0]; if (!f || !TYPES.test(f.type)) return; await shelf("readwrite", s => s.put(f, "paper")).catch(() => { }); location.href = ROOT + "try/" }); else addEventListener("drop", () => depth = 0);

/* 9. weak spots */
if ($("fails")) {
const X = n => D.exams.find(e => e.name === n), K = n => D.kinds.find(k => k.kind === n), rt = e => (100 - 100 * e.wrong / e.accepted).toFixed(1) + "%", hk = ["Hindi invoices", "Kannada invoices"].map(K);
[[rt(X("Phone photos")), "Crumpled phone photos", `right when accepted. Only ${pc(X("Phone photos").accepted, X("Phone photos").values)} of 100 values were accepted. Shop names and addresses are the hard part.`],
 [rt(X("Any paper")), "Very unusual papers", `right when accepted. On patents it accepts almost nothing, which is honest but not useful.`],
 [`${hk[0].wrong + hk[1].wrong} wrong`, "Hindi and Kannada", `of ${hk[0].accepted + hk[1].accepted} accepted. The model was made for English pages, so we ask you more often here.`]].forEach(([b, h, p]) => { const d = el("div"); d.append(el("b", "", b), el("h3", "", h), el("p", "", p)); $("fails").append(d) });
Object.entries(D.ways).forEach(([n, v]) => { const li = el("li", n === "100X Check" ? "me" : ""), b = el("i"); b.style.setProperty("--w", 100 * v + "%"); li.append(el("span", "", { "Ask twice + confidence": "Asking the AI twice", "Patram's own confidence": "The AI's own confidence" }[n] || n), b, el("b", "", Math.round(100 * v) + " of 100")); $("bars").append(li) });
}
if ($("cost")) $("cost").textContent = `The AI's answers are saved in the project, so you can score them again without asking it. Checking 1,000 pages of your own costs about $${D.speed.per_1000_pages.toFixed(2)} on one rented graphics card.`;

/* the small wall on the home page */
if ($("mini")) { D.kinds.forEach((k, n) => { const li = el("li"), i = el("i"); i.style.setProperty("--h", pc(k.accepted, k.values)); i.style.setProperty("--n", n); li.append(i); $("mini").append(li) }); $("line").textContent = `${nf(D.papers.tested)} papers tested. With Patram alone, ${nf(D.papers.alone)} had a mistake nobody was warned about. With our check, ${D.papers.ours}.` }

/* before and after */
if ($("slide")) { const b = $("slide"), r = b.querySelector("input"), set = () => b.style.setProperty("--cut", r.value + "%"); r.oninput = set; set() }

/* things that wait until you see them */
const seen = new IntersectionObserver(E => E.forEach(e => { if (e.isIntersecting) { e.target.classList.add("seen"); seen.unobserve(e.target) } }), { threshold: .15 }); ["wall", "mini", "bars"].forEach(i => $(i) && seen.observe($(i)));

/* the one scroll loop */
const top_ = document.querySelector(".top"), S1 = $("open"), S2 = $("looks"), S3 = $("proof"); let wait = false;
const near = s => { if (!s) return false; const r = s.getBoundingClientRect(); return r.bottom > -50 && r.top < innerHeight + 50 };
function paint() { wait = false; if (near(S1)) open_(progress(S1)); if (near(S2)) looks(progress(S2)); if (near(S3)) dots(progress(S3)); const r = S3 && S3.getBoundingClientRect(); top_.classList.toggle("dark", !!r && r.top < 40 && r.bottom > 40); top_.classList.toggle("set", scrollY > 60) }
const ask_ = () => { if (!wait) { wait = true; requestAnimationFrame(paint) } }; addEventListener("scroll", ask_, { passive: true }); addEventListener("resize", () => { P = null; ask_() }); paint(); if (land) land();
document.querySelectorAll('a[href="#find"]').forEach(a => a.onclick = e => { e.preventDefault(); if (small.matches) $("find").scrollIntoView(); else scrollTo({ top: S1.offsetTop + .62 * (S1.offsetHeight - innerHeight), behavior: still.matches ? "auto" : "smooth" }) });

/* the slider: how careful should it be? D.curve = [accepted, wrong] at 101 limits, from careful to loose */
if ($("care") && D.curve) {
  const C = D.curve, T = D.total.values, c = $("care"), n = v => v.toLocaleString("en-IN"), near = t => C.reduce((b, q, i) => Math.abs(q[2] - t) < Math.abs(C[b][2] - t) ? i : b, 0);
  const draw = () => { const [a, w] = C[+c.value]; $("mxa").style.width = 100 * (a - w) / T + "%"; $("mxw").style.width = 100 * w / T + "%"; $("mxq").style.width = 100 * (T - a) / T + "%";
    $("ka").textContent = (100 * a / T).toFixed(0) + "%"; $("kr").textContent = (100 * (a - w) / Math.max(a, 1)).toFixed(1) + "%"; $("kw").textContent = n(w); $("kwt").textContent = `mistakes let in. Patram alone: ${n(D.alone.wrong)}`; $("kq").textContent = n(T - a);
    c.style.setProperty("--at", c.value + "%"); c.setAttribute("aria-valuetext", `${$("ka").textContent} accepted, ${$("kr").textContent} of those right`) };
  const go = i => { const from = +c.value, t0 = performance.now(); if (matchMedia("(prefers-reduced-motion: reduce)").matches) { c.value = i; return draw() } (function f(t) { const k = Math.min((t - t0) / 420, 1), e = 1 - (1 - k) ** 3; c.value = Math.round(from + (i - from) * e); draw(); if (k < 1) requestAnimationFrame(f) })(t0) };
  const m = { ms: near(D.limits.strict), mc: near(D.limits.careful), mf: near(D.limits.fast) }; for (const [id, i] of Object.entries(m)) { $(id).style.left = i + "%"; $(id).onclick = () => go(i) }
  c.value = m.mc; c.oninput = draw; draw();
}

/* the 99.9 on the home page */
if ($("n9") && D.modes) { const m = D.modes.indian_health_numbers, s = m.strict; $("n9").textContent = (100 * (s.accepted - s.wrong) / s.accepted).toFixed(1) + "%"; $("n9p").textContent = `It accepted ${nf(s.accepted)} of ${nf(m.values)} by itself, about ${pc(s.accepted, m.values)} in 100, and ${s.wrong} of them were wrong. It asked a person about the rest.` }

/* languages: pick one, see a bill and what the tool said about it */
if ($("tlist") && D.tongues) {
  const L = D.tongues, share = l => pc(l.accepted, l.values), right = l => l.accepted ? (100 * (l.accepted - l.wrong) / l.accepted).toFixed(l.wrong ? 1 : 0) + "%" : "none";
  $("lcount").textContent = `${L.length} languages`; $("lmore").textContent = L.filter(l => !l.india).length; const head = (n, t) => { if (n === 0 || L[n].india !== L[n - 1].india) { const h = el("li", "thead", t); h.setAttribute("role", "presentation"); $("tlist").append(h) } };
  const pick = (n, focus) => { [...$("tlist").querySelectorAll("button")].forEach((b, i) => { b.setAttribute("aria-selected", i === n); b.tabIndex = i === n ? 0 : -1; if (i === n && focus) b.focus() }); const l = L[n], box = $("tshow"); box.replaceChildren(el("h2", "", l.name), el("p", "", `${l.values} values on ${l.pages} pages. It accepted ${l.accepted}, and ${l.wrong ? l.wrong + " of them were wrong" : "none of them was wrong"}. ${l.about}`));
    if (l.img) { const i = el("img"); i.src = `${ROOT}img/tongues/${l.id}.webp`; i.alt = `An invented bill in ${l.name}`; box.append(i); const u = el("ul", "tvals"); l.sample.forEach(v => { const li = el("li", v.status === "accept" ? "" : "ask"), b = el("b", "", v.value == null ? "Nothing found" : v.value); b.dir = "auto"; li.append(el("span", "", v.field), b, el("em", "", v.status === "accept" ? "Accepted" : "Asks you")); u.append(li) }); box.append(u) } };
  L.forEach((l, n) => { head(n, l.india ? "India" : "The world"); const li = el("li"), b = el("button"), i = el("i"); li.setAttribute("role", "presentation"); b.type = "button"; b.setAttribute("role", "tab"); const w = el("b", "", l.own); w.lang = l.code; i.style.setProperty("--w", share(l) + "%"); b.append(w, el("span", "", `${l.name}, ${right(l)} right`), i); b.onclick = () => { pick(n); if (innerWidth < 980) $("tshow").scrollIntoView({ block: "start", behavior: "smooth" }) }; li.append(b); $("tlist").append(li) });
  $("tlist").onkeydown = e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); const c = [...$("tlist").querySelectorAll("button")].findIndex(b => b.getAttribute("aria-selected") === "true"); pick((c + d + L.length) % L.length, true) };
  pick(Math.max(0, L.findIndex(l => l.id === "tamil")));
  const Z = D.tonguesum; $("lnum").textContent = `Across the languages other than English, it accepted ${share(Z.numbers)} of 100 numbers, dates and codes, and ${right(Z.numbers)} of those were right. For shop and person names it accepted ${share(Z.names)} of 100, and ${right(Z.names)} were right.`;
  [["Numbers, dates, codes", Z.numbers], ["Names", Z.names]].forEach(([n, v]) => { const li = el("li", n === "Names" ? "" : "me"), i = el("i"); i.style.setProperty("--w", share(v) + "%"); li.append(el("span", "", `${n}: ${share(v)} of 100 accepted`), i); $("lbars").append(li) });
  $("lsure").textContent = D.tonguesure;
}

/* data: every set of pages */
if ($("setlist") && D.sets) {
  const S = D.sets, sum = (k, f) => S.filter(f).reduce((a, s) => a + s[k], 0), test = s => s.use !== "Practice"; $("dsum").textContent = `${nf(sum("pages", () => true))} pages in ${S.length} sets: ${nf(sum("pages", s => !test(s)))} to practise on and ${nf(sum("pages", test))} to test with. Here is each one, where it comes from, and what we used it for.`; $("ecount").textContent = D.errata;
  const draw = u => { [...$("filter").children].forEach(b => b.setAttribute("aria-pressed", b.textContent === u)); $("setlist").replaceChildren(...S.filter(s => u === "All" || s.use === u).map(s => { const li = el("li", s.use), a = el("div"), src = el("span"); a.append(el("b", "", s.name), el("span", "", s.about)); if (s.url) { const l = el("a", "", s.from); l.href = s.url; l.rel = "noopener"; src.append(l, ` (${s.licence})`) } else src.textContent = s.from; const m = el("span"); m.append(el("mark", "", s.use === "Sealed" ? "Sealed test" : s.use)); li.append(a, el("span", "num", nf(s.pages) + " pages"), el("span", "num", nf(s.values) + " values"), m, src); return li })) };
  ["All", "Practice", "Test", "Sealed", "Damaged"].forEach(u => { const b = el("button", "", u); b.type = "button"; b.onclick = () => draw(u); $("filter").append(b) }); draw("All");
  D.path.forEach(p => { const li = el("li"); li.append(el("i", "", p.v), el("b", "", p.t), el("span", "", p.d)); $("pathlist").append(li) });
}

/* the languages on the home page */
if ($("names") && D.tongues) { const Z = D.tonguesum.numbers; $("spk").textContent = `All 22, and ${D.tongues.length - 22} from the rest of the world. Names in other scripts mostly go to you. Outside English it accepted ${pc(Z.accepted, Z.values)} of 100 numbers, dates and codes, and ${(100 * (Z.accepted - Z.wrong) / Z.accepted).toFixed(1)}% of those were right.`; D.tongues.forEach(l => { const li = el("li", "", l.own); li.lang = l.code; $("names").append(li) }) }

/* the pile: every kind of paper in the order we added it */
if ($("pilelist") && D.timeline) {
  D.timeline.forEach(s => { const li = el("li"), u = el("ul", "kinds2"); li.dataset.n = s.sofar; li.append(el("time", "", s.when), el("h3", "", s.title), el("p", "", s.note)); s.kinds.forEach(k => { const c = el("li", k.p ? "prac" : ""), i = el("i"); c.append(el("b", "", k.own ? `${k.own} ${k.n}` : k.n)); if (k.p) c.append(el("span", "", "for practice")); else { i.style.setProperty("--w", pc(k.accepted, k.values) + "%"); c.append(i, el("span", "", `${pc(k.accepted, k.values)} of 100 accepted, ${k.wrong ? k.wrong + " wrong" : "none wrong"}`)) } u.append(c) }); li.append(u); $("pilelist").append(li) });
  let now = 0, goal = 0, run = false; const tick = () => { now += Math.sign(goal - now) * Math.max(1, Math.round(Math.abs(goal - now) / 6)); $("pn").textContent = now; if (now !== goal) requestAnimationFrame(tick); else run = false };
  const see = () => { let n = 0; for (const li of $("pilelist").children) if (li.getBoundingClientRect().top < innerHeight * .62) { n = +li.dataset.n; li.classList.add("on") } if (n !== goal) { goal = n; if (!run) { run = true; requestAnimationFrame(tick) } } }; addEventListener("scroll", see, { passive: true }); see();
}
