# The test pages

Here are the questions and the right answers. The pictures belong to their makers, so the scripts fetch them from there. The scores (`python reproduce.py`) do not need the pictures.

`eval/sets.py` lists every set. The names in brackets are the ones used in the results.

| set | pages | what | from | licence |
|---|---|---|---|---|
| `sroie/test` (exam/receipts) | 361 | receipts, Malaysia | ICDAR 2019 SROIE, official test part | CC BY 4.0 |
| `cord/test` (exam/bills) | 100 | receipts, Indonesia | CORD v2, official test part | CC BY 4.0 |
| `docs/exam` (exam/indian) | 60 | Indian invoices, property tax, courier slips, land papers | made by us, `eval/make/make_docs.py` | MIT |
| `hidden/gst`, `regional`, `trick` (exam/gst, exam/regional, exam/trick) | 164 | Indian GST invoices, also Hindi and Kannada, some with a planted false instruction | Divya52/indian-gst-invoices | CC BY 4.0 |
| `docs/life` (exam/life) | 120 | hospital bills, lab reports, discharge papers, claim forms, policies, loan forms; two thirds damaged | made by us, `eval/make/make_fields.py`, `eval/make/damage_fields.py` | MIT |
| `mixed/hidden` (exam/mixed) | 124 | any paper: charts, forms, tables, notices | getomni-ai/ocr-benchmark | MIT |
| `hidden/pt2` (exam/photos) | 100 | phone photos of Portuguese invoices | Francisco-Cruz/InvoicesReceiptsPT | Apache 2.0 |
| `stress/*` | 7 × 40 | SROIE test pages we damaged ourselves | `eval/make/make_stress.py` | CC BY 4.0 |

| `v6/*_fresh` (fresh/receipts, bills, mixed, photos, indian) | 510 | sealed pages, drawn 28 December, scored once | the same five collections, pages never read before; not from the official SROIE and CORD test parts | as above |
| `v6/korean_fresh` (fresh/korean) | 100 | Korean receipts, made by computer | dongho0927/korean-receipt-synth, test part | CC BY 4.0 |
| `v6/tongues_fresh` (fresh/tongues) | 120 | shop bills in 15 languages | made by us, `eval/make/make_tongues.py` | MIT |
| `v6/tongues2_fresh` (fresh/tongues2) | 96 | shop bills in the other 12 official languages of India, eight each | made by us, `eval/make/make_tongues.py india`; wording not checked by native speakers | MIT |
| `v6/kinds_fresh` (fresh/kinds) | 132 | 33 more kinds of paper: tickets, letters, certificates, labels, slips | made by us, `eval/make/make_kinds.py` | MIT |
| `v6/usa_real` (real/usa) | 100 | real contracts for TV spots, first pages | public files of the US regulator FCC, collected in google-research-datasets/vrdu | public records |
| `v6/russia_real` (real/russia) | 100, 80 with answers | real till receipts, photographed, black and white | cdek-ocr/receipt-ocr-ru, test part | MIT |

Practice pages, used for learning the trees and the limits: `sroie/train`, `cord/validation`, `docs/practice`, `mixed/practice`, `hidden/pt`, and the four `v6/*_practice` sets.

Every Indian paper made by us is invented: names, phone numbers, addresses and ID numbers belong to nobody. From the OCR benchmark we left out bank, card, patient-intake and driving-licence pages.

`eval/errata.json` lists official answers we found to be wrong by looking at the picture. Only practice pages are corrected with it, before learning. In the exam sets we count every official answer as it is, also where it is wrong.
