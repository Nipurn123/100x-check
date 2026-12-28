"""Cutting the paper out of a photo must never cut print away, also when a dark shadow lies over the print."""
import sys; sys.path.insert(0, ".")
import cv2, numpy as np
from PIL import Image
from verify.flatten import cut_out
def photo(shadow, table, wide):
    p = np.full((900, 700, 3), 250, np.uint8)
    for y in range(60, 860, 40): cv2.putText(p, f"Item {y}  Qty 2  Rate 640.00   1,280.00" + ("  Paid 1,280.00" if wide else ""), (30, y), cv2.FONT_HERSHEY_SIMPLEX, .8, (20, 20, 20), 2)
    if shadow: p = (p * np.linspace(1, shadow, 700)[None, :, None]).astype(np.uint8)
    T = np.full((1200, 1000, 3), table, np.uint8); T[150:1050, 150:850] = p; return Image.fromarray(T)
def letters(im):          # count letters, not dots: turning a page softens the edges of the print
    n, _, st, _ = cv2.connectedComponentsWithStats((np.asarray(im.convert("L")) < 50).astype(np.uint8)); return int((st[1:, 4] > 25).sum())
bad, n, cut = [], 0, 0
for shadow in (0, .5, .28):
    for table in ((122, 88, 60), (70, 74, 70), (88, 52, 44)):
        for wide in (0, 1):
            im = photo(shadow, table, wide); o = cut_out(im); n += 1; cut += o.size != im.size
            if letters(o) < .96 * letters(im): bad.append((shadow, table, wide, round(letters(o) / letters(im), 2), o.size))
print(*bad, sep="\n") if bad else print(f"cutting: no print lost in {n} photos, paper cut out in {cut}"); sys.exit(bool(bad))
