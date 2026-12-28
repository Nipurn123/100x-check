"""What sort of value it is, once Patram has answered."""
import sys; sys.path.insert(0, ".")
import check
C = [("sodium", "220mg", "amount"), ("sodium", "220", "amount"), ("lease months", "24", "amount"), ("rent security deposit", "$1,250.00", "amount"), ("by gender male pct", "48%", "amount"), ("answer", "60", "amount"), ("sum insured", "7,50,000.00", "amount"),
     ("page number", "5", "text"), ("sample id", "6420833", "text"), ("patient phone", "9423408085", "text"), ("pin code", "302022", "text"), ("blood group", "O+", "text"), ("diagnosis", "Dengue fever", "text"), ("uhid", "0091827", "text"), ("captcha number", "48213", "text"),
     ("admitted on", "19.10.2026", "date"), ("collected on", "2 Dec 2026", "date"), ("valid until", "March 3, 2027", "date"), ("total amount", "three hundred only please", "text"), ("total amount", "3,300.00", "amount"), ("is accident ticked", "Yes", "yesno"), ("weight", "79 kg", "amount"), ("paid on", "10 Oct 2024", "date"), ("total paid", "5,169.10", "amount"), ("fee paid on", "10/10/2024", "date"), ("haemoglobin result", "9.3 g/dL", "amount"), ("tsh", "6.75 uIU/mL", "amount"), ("platelet count", "164000 /uL", "amount"), ("ratio", "a/b", "text"), ("flat", "12B", "text"), ("rating", None, "text")]
bad = [(l, v, w, k) for l, v, w in C for k in [check.settle({"label": l, "kind": check.kind(l)}, v)] if k != w]
print(*bad, sep="\n") if bad else print("type from the answer: all good", len(C)); sys.exit(bool(bad))
