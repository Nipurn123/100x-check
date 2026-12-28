import sys; sys.path.insert(0,'.')
from verify.normalize import amount, iso_date, same, text
from verify.signals import agree, named, page_lines
assert not same("text","राम Stores","श्याम Stores"); assert same("text","श्री गणेश ट्रेडर्स","श्री  गणेश ट्रेडर्स."); assert not same("text","कमल","कमला"); assert not agree("text","ಶ್ರೀ ರಾಮ","ಶ್ರೀ ರಾಮು")
assert same("text","Eléctrica São João, Lda","ELECTRICA SAO JOAO LDA"); assert amount("₹ १,२३४.५०")==1234.5; assert amount("Rs 1,20,000.00")==120000; assert amount("1.234,56 €")==1234.56; assert amount("12,30€")==12.3
assert not agree("text","Rita Singh","Ritu Singh"); assert agree("text","NO.12, JALAN SS4C/5, PETALING JAYA, SELANGOR DARUL EHSAN","No 12 Jalan SS4C/5 Petaling Jaya Selangor Darul Ehsan"); assert iso_date("27-11-2025")==iso_date("2025-11-27"); assert same("text","AEON CO. (519537-X)","AEON CO.")
print("all scripts and short names: all good")
