# 100X Check

**Drop in any paper. It tells you what you can trust.**

**Repeat every number with one click:** [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Nipurn123/100x-check/blob/main/run_in_colab.ipynb)

Or with one command, no GPU. About a minute on a laptop after the download, a few minutes on free Colab; it shows its progress:

```bash
git clone --depth 1 https://github.com/Nipurn123/100x-check.git && cd 100x-check && pip install numpy pillow rapidfuzz requests && python reproduce.py
```

**Track 3, Zero silent errors.** Website with ready examples: [check.100xprompt.com](https://check.100xprompt.com). Two-page write-up: [docs/report.pdf](docs/report.pdf).

Patram reads a paper and nearly always gives an answer, also when the answer is wrong. 100X Check decides, value by value, what to do with it:

| on the screen | in the code | |
|---|---|---|
| **Accepted** | `accept` | several independent looks at the page agree, so nobody has to check it |
| **Please check** | `review` (send for review) | something does not fit. It says what, and when the paper holds two possible values it shows both |
| **Left blank** or **Not found** | `can't read` (abstain) | the value is not there, so nothing is made up |

You type what you want in your own words ("patient phone, balance due, is accident ticked"), or type nothing and it finds the values itself. There are no templates and no training on your kind of paper.

![the screen](docs/screen.jpg)

## Start here

| you have | open | you see |
|---|---|---|
| 3 minutes | [the video](https://check.100xprompt.com/demo.mp4) | a real screen recording: papers read live, right and wrong side by side |
| only a browser | [ready examples](https://check.100xprompt.com/try/) | Patram alone next to 100X Check on the same paper |
| a few more minutes | [Google Colab](https://colab.research.google.com/github/Nipurn123/100x-check/blob/main/run_in_colab.ipynb), then Run all | every number on this page, worked out again |
| 2 pages to read | [the write-up](docs/report.pdf) | how it works, results, where it fails |
| one NVIDIA card, 48 GB | [run it on your own paper](#run-it-on-your-own-paper) | the full tool on your machine |

## Who it is for

**Small accounting offices in India** that check hundreds of bills, hospital papers and loan forms by hand.

Patram can read these papers, but it does not say when it is wrong. So a person checks everything again, and the time saved is gone. With 100X Check they look only at the values it marks, and each one comes with the reason.

| their papers | pages | accepted by itself | wrong values let in |
|---|---|---|---|
| Indian bills, invoices, land and tax papers | 321 | 90% | 3 of 2,277 |
| Hospital, insurance and loan papers | 120 | 97% | 3 of 1,100 |

## Results

We tested 2,166 papers of 73 kinds.

| | Patram alone | with 100X Check |
|---|---|---|
| **papers with a wrong answer nobody was warned about** | **679**, about 1 in 3 | **84**, about 1 in 26 |

On 848 papers nobody had to look at anything. On the rest, a person checks only the doubtful answers.

Counted answer by answer: the same 11,690 values, five ways to decide what to accept. Patram does the reading in all five.

| way to decide | accepted | wrong answers let in | right when accepted |
|---|---|---|---|
| **Patram alone** (the baseline) | 98% | 931 | 91.9% |
| Ask twice, accept if the same | 92% | 542 | 94.9% |
| Ask twice + Patram's confidence, limit kept at 1 in 100 on practice pages | 35% | 5 | 99.9% |
| Patram's own confidence | no limit kept 1 in 100 on the practice pages | | |
| **100X Check**, Careful | 78% | 88 | 99.0% |

The whole trade-off between accepted and wrong is in the graph below. `python eval/compare.py` repeats this table.

No exam page was used for learning. The rules and limits here (version 6) were frozen before 610 new, sealed pages were scored for the first time: 72% accepted, 98.6% right. The older exam pages had been scored with earlier versions before. Fingerprints and first scorings are in [`locked/`](locked/). Full tables: `python reproduce.py`.

<!--RESULTS-->
| exam | pages | values | accepted by itself | wrong among accepted | right when accepted |
|---|---|---|---|---|---|
| **Healthcare, insurance and loans**, six kinds of paper never practised on, two thirds photographed or photocopied | 120 | 1,100 | 97% | 3 | 99.72% |
| **Any paper**, every sort of page from a public benchmark: charts, forms, notices, tables | 217 | 1,282 | 61% | 10 | 98.71% |
| **Indian papers**, bills, invoices, land and tax papers; Hindi and Kannada; planted false instructions | 321 | 2,277 | 90% | 3 | 99.85% |
| **Public receipt benchmarks**, SROIE (Malaysia) and CORD (Indonesia), all official test pages and 220 sealed ones | 680 | 2,562 | 83% | 22 | 98.96% |
| **Phone photos**, crumpled Portuguese invoices photographed by hand | 200 | 1,145 | 52% | 24 | 95.97% |
| **Korean**, 100 receipts in a language Patram's own card does not list | 100 | 500 | 63% | 7 | 97.76% |
| **Twenty-seven more languages**, simple shop bills we made, eight per language | 216 | 1,080 | 81% | 2 | 99.77% |
| **Thirty-three more kinds of paper**, tickets, letters, certificates, labels, slips: simple papers we made, four per kind | 132 | 772 | 97% | 0 | 100.00% |
| **Real papers from the USA and Russia**, 100 contracts for TV spots, 80 speckled till receipts | 180 | 972 | 58% | 17 | 96.99% |
| **Damaged on purpose**, the same 40 receipts, damaged seven ways | 280 | 1,120 | 60% | 9 | 98.66% |

By kind of paper, all 73 we tested:

| kind of paper | pages | values | accepted by itself | wrong among accepted |
|---|---|---|---|---|
| Food labels, photos | 2 | 16 | 100% | 0 |
| Train tickets | 4 | 36 | 100% | 0 |
| Bus tickets | 4 | 28 | 100% | 0 |
| Boarding passes | 4 | 32 | 100% | 0 |
| Cinema tickets | 4 | 24 | 100% | 0 |
| Parking slips | 4 | 20 | 100% | 0 |
| Petrol bills | 4 | 28 | 100% | 0 |
| Rent receipts | 4 | 24 | 100% | 0 |
| Job offer letters | 4 | 20 | 100% | 0 |
| Experience certificates | 4 | 20 | 100% | 0 |
| School leaving certificates | 4 | 24 | 100% | 0 |
| Exam admit cards | 4 | 24 | 100% | 0 |
| Wedding invitations | 4 | 20 | 100% | 0 |
| Vehicle service bills | 4 | 28 | 100% | 0 |
| Farm sale slips | 4 | 28 | 100% | 0 |
| Ration receipts | 4 | 24 | 100% | 0 |
| Purchase orders | 4 | 20 | 100% | 0 |
| Lorry receipts | 4 | 28 | 100% | 0 |
| Packing lists | 4 | 24 | 100% | 0 |
| Product labels | 4 | 20 | 100% | 0 |
| Parcel labels | 4 | 24 | 100% | 0 |
| Tender notices | 4 | 20 | 100% | 0 |
| Meeting notices | 4 | 20 | 100% | 0 |
| Menus | 4 | 20 | 100% | 0 |
| Donation receipts | 4 | 20 | 100% | 0 |
| Lab reports | 20 | 180 | 99% | 1 |
| Loan forms | 20 | 180 | 97% | 0 |
| Hospital bills | 20 | 180 | 97% | 2 |
| Insurance claim forms | 20 | 180 | 97% | 0 |
| Discharge summaries | 20 | 200 | 96% | 0 |
| Water bills | 4 | 24 | 96% | 0 |
| Traffic fines | 4 | 24 | 96% | 0 |
| Tax invoices | 15 | 120 | 95% | 0 |
| Warranty cards | 4 | 20 | 95% | 0 |
| Insurance policies | 20 | 180 | 94% | 0 |
| Property tax bills | 15 | 120 | 94% | 0 |
| Invoices with a planted lie | 24 | 168 | 94% | 0 |
| Library slips | 4 | 16 | 94% | 0 |
| GST invoices | 133 | 931 | 93% | 0 |
| Village work cards | 4 | 24 | 92% | 0 |
| Phone bills | 4 | 20 | 90% | 0 |
| Land records | 15 | 105 | 90% | 0 |
| Thermal-paper invoices | 35 | 245 | 89% | 1 |
| Courier slips | 15 | 105 | 87% | 0 |
| Hindi invoices | 20 | 140 | 86% | 1 |
| Gas bills | 4 | 20 | 85% | 0 |
| Restaurant receipts | 199 | 638 | 85% | 5 |
| Handwriting-style invoices | 29 | 203 | 85% | 0 |
| Inspection reports | 18 | 108 | 84% | 2 |
| Shop receipts | 481 | 1924 | 82% | 17 |
| Pay-in sheets | 15 | 60 | 82% | 2 |
| Shop bills in 27 languages | 216 | 1080 | 81% | 2 |
| Charts | 10 | 26 | 81% | 0 |
| Pollution certificates | 4 | 20 | 80% | 0 |
| Delivery notes | 15 | 120 | 79% | 1 |
| Other forms | 6 | 45 | 76% | 1 |
| Kannada invoices | 20 | 140 | 74% | 1 |
| Lease agreements | 15 | 120 | 69% | 1 |
| Petition forms | 18 | 144 | 69% | 0 |
| Hotel bills | 4 | 28 | 68% | 0 |
| US advertising contracts | 100 | 652 | 67% | 14 |
| Korean receipts | 100 | 500 | 63% | 7 |
| Shift schedules | 19 | 57 | 61% | 0 |
| Glossaries and lists | 18 | 40 | 60% | 0 |
| Tables | 4 | 15 | 60% | 0 |
| Reports and slides | 3 | 17 | 59% | 0 |
| US tax returns | 20 | 160 | 57% | 0 |
| Crumpled invoices, phone photos | 200 | 1145 | 52% | 24 |
| Receipts, photos | 5 | 40 | 50% | 2 |
| Voting forms | 15 | 119 | 45% | 1 |
| Russian till receipts, speckled | 80 | 320 | 40% | 3 |
| Shipping invoices | 16 | 128 | 35% | 0 |
| Patents | 18 | 67 | 3% | 0 |
<!--/RESULTS-->

![accuracy against share accepted](results/tradeoff.svg)

## Auto mode

Say nothing and it finds everything by itself: every field, and every row of the main table on each page. Patram copies the table out once, and we only use that copy to know what to ask ("Services rate", "Services amount"). A label with nothing filled in is shown as left blank, never as an answer. Each cell is then read again and judged like any other value, by the same rules and limits. The name of a row counts as confirmed only if two readings agree, and never in a script other than Latin: those names are shown in red. At most 36 cells per page; long texts inside a table are left out, and it says so.

A small first test, on 12 papers we invented (`eval/make/make_tables.py`), half of them tilted and blurred: all 177 table cells were found, 171 accepted by itself, 0 wrong. Output: `locked/auto_tables.txt`. These papers are not part of the exam numbers.

## Languages

Patram's model card lists English. We tried 33 languages, among them all 22 official languages of India; the questions are asked in English. Outside English it accepted 82% of the numbers, dates and codes, and 98.8% of those were right. Names are the weak part: only 17% accepted, 91.8% of those right, and most go to a person. Strict never vouches for a script the checker did not practise on.

| language | pages | values | accepted by itself | wrong among accepted |
|---|---|---|---|---|
| Hindi | 20 | 140 | 86% | 1 |
| Tamil | 8 | 40 | 75% | 0 |
| Telugu | 8 | 40 | 78% | 0 |
| Bengali | 8 | 40 | 78% | 0 |
| Marathi | 8 | 40 | 80% | 0 |
| Gujarati | 8 | 40 | 80% | 0 |
| Kannada | 20 | 140 | 74% | 1 |
| Malayalam | 8 | 40 | 78% | 0 |
| Punjabi | 8 | 40 | 80% | 0 |
| Urdu | 8 | 40 | 75% | 0 |
| Odia | 8 | 40 | 80% | 0 |
| Assamese | 8 | 40 | 80% | 0 |
| Nepali | 8 | 40 | 82% | 0 |
| Konkani | 8 | 40 | 88% | 1 |
| Maithili | 8 | 40 | 88% | 0 |
| Sanskrit | 8 | 40 | 78% | 1 |
| Dogri | 8 | 40 | 75% | 0 |
| Bodo | 8 | 40 | 80% | 0 |
| Santali | 8 | 40 | 78% | 0 |
| Manipuri | 8 | 40 | 72% | 0 |
| Sindhi | 8 | 40 | 80% | 0 |
| Kashmiri | 8 | 40 | 78% | 0 |
| English | 1331 | 7,727 | 83% | 45 |
| Korean | 100 | 500 | 63% | 7 |
| Japanese | 8 | 40 | 88% | 0 |
| Chinese | 8 | 40 | 100% | 0 |
| Arabic | 8 | 40 | 72% | 0 |
| Russian | 88 | 360 | 44% | 3 |
| French | 8 | 40 | 95% | 0 |
| German | 8 | 40 | 98% | 0 |
| Spanish | 8 | 40 | 88% | 0 |
| Portuguese | 200 | 1,145 | 52% | 24 |
| Indonesian | 199 | 638 | 85% | 5 |

For 27 of these languages we made simple shop bills ourselves, eight each, and no native speaker has checked our wording. For 33 kinds of paper we made four each. That is a first look, not proof. **Only the 1,060 real pages** (Malaysia, Indonesia, Portugal, USA, Russia): 70% accepted, 98.1% right. `python scripts/make_pages.py` repeats these tables.

## Repeat every number

```bash
pip install numpy pillow rapidfuzz requests
python reproduce.py
```

This scores the saved Patram answers in `runs/` with the same function the tool uses. No GPU, no download, under a minute. It prints every table and rewrites the ones above.

- `python eval/compare.py` repeats the comparison with simpler ways and draws the graph.
- `python eval/learn6.py` learns the trees and the three limits again from the practice pages (needs scikit-learn).
- `python reproduce.py --live 5` asks a running Patram server again and compares with the saved answers.
- `for t in scripts/test_*.py; do python $t; done` runs the tests.

## Run it on your own paper

You need Linux, one NVIDIA GPU, [Docker](https://docs.docker.com/engine/install/ubuntu/) with the [NVIDIA container toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), Python 3.10 or newer, and about 60 GB of free disk. We used an L40S with 48 GB.

**1. Get the code**

```bash
git clone https://github.com/Nipurn123/100x-check.git
cd 100x-check
pip install -r requirements.txt
```

**2. Get Patram 1.5** (16 GB). First press "Agree" on [its page](https://huggingface.co/bharatgenai/Patram1.5-7B) with a free Hugging Face account; access is given at once.

```bash
pip install -U huggingface_hub
hf auth login
hf download bharatgenai/Patram1.5-7B --local-dir ~/Patram1.5-7B
```

**3. Start Patram.** The first time it also downloads the vLLM image, about 30 GB on disk. After that it takes 2 to 5 minutes.

```bash
bash scripts/serve.sh
```

On a card with 24 GB use smaller settings: `MAXLEN=6144 SEQS=16 GPUUTIL=0.95 bash scripts/serve.sh`. An early version ran like that on an L4; the final one we ran only on bigger cards.

**4. Open the tool** at http://localhost:8080

```bash
python app.py
```

Without the screen:

```bash
python check.py bill.jpg "consumer name, due date, amount payable"
python check.py scan.pdf         # finds the values itself
```

It takes PDF, JPG, PNG and WebP. Papers never leave your machine: the only thing it talks to is your own Patram server.

## How it decides

Patram does all the reading. Everything else is ordinary code that checks Patram.

1. **Prepare.** A phone photo is cut out, turned upright and flattened. A clean scan is left alone.
2. **Look eight times, each time differently.** All values at once, each value alone, the printed line it sits on, every number on the page, a copy of the whole page, a sharper picture, the registered name, and *whose value is it*: every other value on the page that could be meant.
3. **Check with things Patram cannot talk its way out of.** Do the items add up to the total? Does the amount in words match? Is the check letter of the GSTIN right? Is the date possible? Does the value sit on the same line as its name?
4. **Decide.** 54 clues go into six small forests of 160 trees each, learned on practice pages and averaged. They are saved as plain numbers in `verify/trust.json`, so the tool needs no machine-learning library. Hard proof against a value, such as a GSTIN with a wrong check letter or sums that do not work, sends it to a person whatever the score says.

### Patram's limits, and how we get round them

| Patram's limit | our way round it |
|---|---|
| It does not say when it is wrong, and its own confidence is not enough: no limit on it kept 1 in 100 on the practice pages | eight different looks at the same paper, then sums, amount in words, GSTIN check letter and dates |
| It reads the right number for the wrong person | one look asks *whose value is it* and lists every other value that could be meant |
| Crumpled, tilted or sideways photos | two small open models prepare the picture first: **UVDoc** flattens it, **PP-LCNet** finds which way is up |
| Small or faint print | one look uses a sharper picture |
| A line on the paper that tries to give the AI orders | 24 papers with planted false instructions, 168 values: no wrong value let in |

**Patram does all the reading.** The two open models only prepare the picture. They never read the text.

**You choose how careful it is.** The paper is read once; the switch only moves the limit.

| mode | wrong among accepted, on practice pages held out from learning | for |
|---|---|---|
| **Strict** | at most 2 in 1,000 | payments, tax, health |
| **Careful** (default) | at most 1 in 100 | everyday office work |
| **Fast** | at most 2 in 100 | sorting a big pile |

**On a new kind of paper these limits are not a promise.** The results by kind of paper show where they hold and where they do not.

## Where it fails

See the [report](docs/report.pdf) for examples.

- **Two people on one paper.** Patram reads both phone numbers correctly and gives the wrong one. The tool looks for a second value that could be meant and shows both, but it misses some when the question does not use the words on the paper.
- **Shop names and addresses.** A paper often shows a brand and a legal name.
- **Charts and patents.** Few values are accepted.
- **All eight looks can be wrong together**, for example when a smudge turns a 3 into an 8 in every copy.

## What is in here

| | |
|---|---|
| `check.py`, `app.py`, `web/` | the tool and its screen |
| `verify/` | the checks, one small file each |
| `eval/` | scoring, learning, and the scripts that make our test papers |
| `runs/` | every saved Patram answer |
| `data/` | the questions and the right answers. Pictures come from their owners, see [data/README.md](data/README.md) |
| `locked/` | the frozen limits with fingerprints and times, and the first scoring of every sealed set |
| `site/`, `deploy/` | the website |

## Credits

Patram 1.5 7B by BharatGen (Apache 2.0). Page flattening: UVDoc (MIT). Page direction: PP-LCNet from PaddleOCR, packaged by RapidOrientation (Apache 2.0). Damage for test papers: Augraphy (MIT). Test pages: SROIE and CORD (CC BY 4.0), InvoicesReceiptsPT (Apache 2.0), Indian GST invoices by Divya52 (CC BY 4.0), OCR benchmark by OmniAI (MIT), Korean receipts by dongho0927 (CC BY 4.0), Russian receipts by CDEK (MIT), US advertising contracts from the public files of the FCC, collected in VRDU by Google Research. `scripts/launch_patram.sh` comes from the Patram 1.5 model. Every other Indian paper here is invented; no real person's paper is included.

Code: MIT.
