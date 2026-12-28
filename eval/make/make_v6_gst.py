"""Fresh Indian GST bills: the test pages of the public set that the first draw did not take."""
import json, os, sys; sys.path.insert(0, ".")
import eval.make.make_hidden as H
old = {os.path.basename(r["img"]) for r in json.load(open("data/hidden/gst.json"))}
import concurrent.futures as cf
H.random.Random = type("K", (), {"__init__": lambda s, *a: None, "sample": lambda s, R, n: [r for r in R if "synthetic_" + os.path.basename(r["file_name"]) not in old]})
P = H.india("synthetic", 1); json.dump(P, open("data/v6/indian_fresh.json", "w"), ensure_ascii=False)
sys.argv = ["x", "none"]; import eval.make.make_v6 as V; V.seal("v6/indian_fresh")
