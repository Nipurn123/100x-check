import sys; sys.path.insert(0, ".")
from verify.normalize import amount, iso_date, same
A = [("RM 193.00", 193.0), ("1,193.50", 1193.5), ("Rp 25.000", 25000.0), ("60.000", 60000.0), ("12,50", 12.5), ("$ 8 .20", 8.2), ("null", None), ("1 x 2.00", None), (4842, 4842.0), ("1.591.600", 1591600.0), ("-5.00", -5.0), ("25 000", 25000.0), ("50.000", 50000.0), ("1 200 500", 1200500.0)]
D = [("15/01/2019", "2019-01-15"), ("15 Jan 2019", "2019-01-15"), ("2019-01-15", "2019-01-15"), ("25-12-18", "2018-12-25"), ("DEC 25, 2018", "2018-12-25"), ("31/02/2019", None), ("03/28/2018", "2018-03-28"), ("20180328", "2018-03-28"), ("16-MAY-2018", "2018-05-16"), ("25032018", "2018-03-25"), ("17/01/2018 4 21 53", "2018-01-17")]
bad = [(v, amount(v), e) for v, e in A if amount(v) != e] + [(v, iso_date(v), e) for v, e in D if iso_date(v) != e]
assert not same("text", None, None) and same("text", "Ojc Marketing Sdn. Bhd", "OJC MARKETING SDN BHD") and not same("amount", "193.00", "198.00")
print("problems:", bad if bad else "none"); sys.exit(bool(bad))
