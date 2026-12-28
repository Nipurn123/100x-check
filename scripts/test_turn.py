"""A page that lies on its side or upside down is stood up, an upright one is left alone, a blank one too."""
import sys; sys.path.insert(0, ".")
from PIL import Image
from verify.flatten import which_way_up
bad = []
for n in ("claim", "loan", "hindi", "trick", "lab"):
    im = Image.open(f"samples/{n}.jpg").convert("RGB")
    for t in (0, 90, 180, 270):          # laid down clockwise by t: it must be turned on by 360 - t
        g = which_way_up(im.rotate(-t, expand=True))
        if g != (360 - t) % 360: bad.append((n, t, g))
if which_way_up(Image.new("RGB", (900, 1200), "white")): bad.append("blank page turned")
print(*bad, sep="\n") if bad else print("turning: 20 pages stood up right, blank page left alone"); sys.exit(bool(bad))
