import sys; sys.path.insert(0,'.')
from verify.signals import on_page, page_lines
A={"kind":"amount","label":"marks in science","key":"x"}
for t in ("Science | 100 | 99\nHindi | 100 | 55","<table><tr><th>Subject</th><th>Max</th><th>Got</th></tr><tr><td>Science</td><td>100</td><td>99</td></tr><tr><td>Hindi</td><td>100</td><td>55</td></tr></table>","Subject\nMax Marks\nMarks Obtained\nScience\n100\n99\nHindi\n100\n55"):
    assert on_page(A,"99",t)==(True,True), page_lines(t); assert on_page(A,"55",t)==(True,False); assert on_page(A,"12",t)==(False,False)
assert on_page({"kind":"text","label":"roll number","key":"x"},"890","Roll No: 890\nA: 1")==(True,True); assert on_page({"kind":"text","label":"father's name","key":"x"},"Ravi","Father's Name:\nRavi")==(True,None)
assert on_page({"kind":"date","label":"date of birth","key":"x"},"6 Dec 2010","Date of Birth: 06/12/2010")==(True,True); assert on_page({"kind":"amount","label":"total amount","key":"x"},"45,500","TOTAL Rp 45,500\nCASH 50,000")==(True,True)
print("same-line check: all good")
