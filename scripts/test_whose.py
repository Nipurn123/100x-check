"""Whose value is it: the other values a page offers, without labels, e-mails or copies of the same value."""
import sys; sys.path.insert(0, ".")
from verify.whose import options, owners, rivals, twins
ph = dict(key="patient_phone", label="patient phone", kind="text"); am = dict(key="total", label="total amount", kind="amount"); dt = dict(key="bill_date", label="bill date", kind="date"); nm = dict(key="shop", label="shop name", kind="text")
C = [("two phones", '{"patient_phone": [["9423408085", "Patient Phone"], ["8619091115", "Hospital"]]}', ph, "9423408085", ["8619091115"]),
     ("same phone, other spacing", '{"patient_phone": [["94234 08085", "Patient"], ["9423408085", "Phone"]]}', ph, "9423408085", []),
     ("label is not a value", '{"patient_phone": [["Patient Phone", ""], ["9423408085", ""]]}', ph, "9423408085", []),
     ("same money written twice", '{"total": [["1,200.00", "Total"], ["Rs 1200", "Paid"]]}', am, 1200, []),
     ("other money", '{"total": [["50,000", "Loan"], ["30,000", "Paid"]]}', am, 50000, ["30,000"]),
     ("words are not money", '{"total": [["Total", ""], ["50,000", ""]]}', am, 50000, []),
     ("e-mail is not a shop", '{"shop": [["Asha Stores", ""], ["asha@shop.in", ""]]}', nm, "Asha Stores", []),
     ("same date, other writing", '{"bill_date": [["12/09/2026", ""], ["12 Sep 2026", ""]]}', dt, "12 Sep 2026", []),
     ("nothing there", '{"bill_date": []}', dt, "12 Sep 2026", []), ("broken answer", 'I cannot', ph, "9423408085", []), ("cut-off answer", '{"patient_phone": [["9423408085", "Patient"], ["86190', ph, "9423408085", [])]
bad = [(n, [a for a, _ in rivals(t, f, v)], want) for n, t, f, v, want in C if [a for a, _ in rivals(t, f, v)] != want]
LOAN = "LOAN APPLICATION FORM\nApplicant\nName: Rohan Nair | Phone: 9528564118\nCo-applicant\nName: Divya Nair | Phone: 9754390862\nLoan\nApplied On: 07/12/2026\nTotal: 500"; F = lambda l, k="text": dict(key="k", label=l, kind=k)
D = [("two phones on one form", twins(F("phone number"), LOAN), [("9528564118", "Applicant"), ("9754390862", "Co-applicant")]), ("the question says whose", twins(F("co-applicant phone"), LOAN), []), ("one date", twins(F("applied on", "date"), LOAN), []),
     ("date is not due date", twins(F("date", "date"), "Date: 01/02/2026\nDue Date: 09/02/2026"), []), ("two sorts of date, none plain", twins(F("date", "date"), "Bill Date: 01/02/2026\nDue Date: 09/02/2026"), [("01/02/2026", "Bill Date"), ("09/02/2026", "Due Date")]), ("same phone twice", twins(F("phone"), "Phone: 98765 43210\nPhone: 9876543210"), []), ("total never counts", twins(F("total amount", "amount"), "Total: 5\nTotal: 7"), []),
     ("two owners", len(owners('{"k": [["48,000", "Applicant"], ["71,000", "Co-applicant"]]}', F("monthly income", "amount"), 48000)), 2), ("owner named in the question", owners('{"k": [["9423408085", "Patient Phone"], ["8619091115", "Hospital"]]}', F("patient phone"), "9423408085"), [])]
bad += [(n, got, want) for n, got, want in D if got != want]; C += D
print(*bad, sep="\n") if bad else print("whose value: all good", len(C)); sys.exit(bool(bad))
