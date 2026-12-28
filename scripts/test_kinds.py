import json,sys; sys.path.insert(0,'.')
import check
W={"text":["what is GSTR-3B about","GST number","tax invoice number","who is mom","address of taxpayer","company name","father's name","GSTIN","customer id","payment mode","bank account number","class and section","who has to pay this bill?","receipt number"],"amount":["total GST","CGST amount","how much has to be paid?","number of items","unit price","total marks","marks in Hindi","units consumed","net pay","basic pay","provident fund","rebate","tax","what is the total amount?","taxable value","cash paid","present meter reading"],"date":["due date","tax invoice date","date of birth","when was this issued?","registration date"]}
bad=[(l,k,check.kind(l)) for k,v in W.items() for l in v if check.kind(l)!=k]
rows=[r for s in ("practice","exam") for r in json.load(open(f"data/docs/{s}.json"))]; seen={}
for r in rows:
    for f in r["fields"]: seen[f["label"]]=f["kind"]
bad+=[(l,k,check.kind(l)) for l,k in seen.items() if check.kind(l)!=k]; print("kinds wrong:",bad or "none","| checked",sum(map(len,W.values()))+len(seen))
