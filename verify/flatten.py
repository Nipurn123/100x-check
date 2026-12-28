"""Flatten a photographed page (curved, folded, at an angle) before a second look. Reads nothing: it only bends the picture back.
Network and weights: UVDoc, Verhoeven et al. 2023, MIT licence, third_party/uvdoc."""
import os, sys, threading
import numpy as np
from PIL import Image, ImageOps
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "third_party", "uvdoc"); _net = None; _lock = threading.Lock()

def _load():
    global _net
    import torch
    with _lock:
        if _net is None:
            sys.path.insert(0, HERE); from model import UVDocnet; sys.path.remove(HERE)
            net = UVDocnet(num_filter=32, kernel_size=5); net.load_state_dict(torch.load(os.path.join(HERE, "best_model.pkl"), map_location="cpu", weights_only=True)["model_state"]); net.eval(); _net = net
    return _net

def flatten(img, safe=True):
    """PIL image or path -> flattened PIL image of the same size. With safe, the page comes back as it was when print would fall outside."""
    import torch, torch.nn.functional as F
    im = ImageOps.exif_transpose(img if isinstance(img, Image.Image) else Image.open(img)).convert("RGB"); net = _load()
    small = torch.from_numpy(np.asarray(im.resize((488, 712), Image.BILINEAR), np.float32).transpose(2, 0, 1) / 255).unsqueeze(0); big = torch.from_numpy(np.asarray(im, np.float32).transpose(2, 0, 1) / 255).unsqueeze(0)
    with torch.no_grad():
        grid, _ = net(small); up = F.interpolate(grid, size=(im.height, im.width), mode="bilinear", align_corners=True); out = F.grid_sample(big, up.permute(0, 2, 3, 1), align_corners=True)
    if safe:
        import cv2
        ink, _ = strokes(im, 1100, here=True); g = up[0].numpy(); H, W = ink.shape; seen = np.zeros(ink.shape, np.uint8); seen[np.clip(((g[1] + 1) / 2 * (H - 1)).round().astype(int), 0, H - 1), np.clip(((g[0] + 1) / 2 * (W - 1)).round().astype(int), 0, W - 1)] = 1
        if runs_through_print(lines_of_print(ink), cv2.morphologyEx(seen, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))): return im
    return Image.fromarray((out[0].numpy().transpose(1, 2, 0) * 255).clip(0, 255).astype(np.uint8))


def looks_like_photo(im):
    """A scan has a plain white edge. A photo shows a table, a hand or a shadow there."""
    g = np.asarray(im.convert("L").resize((200, 280)), np.float32); e = np.concatenate([g[:8].ravel(), g[-8:].ravel(), g[:, :8].ravel(), g[:, -8:].ravel()])
    return float(np.mean(e > 225)) < .8

def strokes(im, side=900, here=False):
    """Where there is print: thin dark lines against their own surroundings, so a shadow does not count. Returns (mask, scale)."""
    import cv2
    k = side / max(im.size); g = np.asarray(im.convert("L").resize((max(round(im.width * k), 1), max(round(im.height * k), 1)), Image.BILINEAR))
    b = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, np.ones((9, 9), np.uint8)); m = (b > max(18, np.percentile(b, 90))).astype(np.uint8)
    if here:                    # contrast against the paper right here, so print in a dark shadow counts too
        near = cv2.dilate(cv2.GaussianBlur(g, (0, 0), 1), np.ones((15, 15), np.uint8)).astype(np.float32) + 1; m = ((b > 9) & (b / near > .22)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = (st[:, 4] >= 3) & (st[:, 2] < .5 * m.shape[1]) & (st[:, 3] < .5 * m.shape[0]); keep[0] = False
    return keep[lab], k

def lines_of_print(m):
    """Keep only strokes that sit together like words; lone specks and the weave of a table cloth are dropped."""
    import cv2
    d = cv2.boxFilter(m.astype(np.float32), -1, (31, 9)); return m & (d > .10)

def runs_through_print(ink, seen, band=.045):
    """Does the edge of the kept part run through printed lines? A good edge lies in the blank margin. Print on both sides of it, line after line, means part of the paper would be lost.
    ink: where there is print, seen: what is kept, both the same size."""
    seen = seen.astype(bool); ink = ink.astype(np.float32)
    for q, k in ((ink, seen), (ink[:, ::-1], seen[:, ::-1]), (ink.T, seen.T), (ink.T[:, ::-1], seen.T[:, ::-1])):
        n, w = q.shape; b = max(8, round(band * w)); has = k.any(1); first = np.where(has, k.argmax(1), 0); c = np.concatenate([np.zeros((n, 1), np.float32), q.cumsum(1)], 1); r = np.arange(n)
        inn = (c[r, np.minimum(first + b, w)] - c[r, first]) / b; low = np.maximum(first - b, 0); room = first - low; out = np.where(room >= b // 2, (c[r, first] - c[r, low]) / np.maximum(room, 1), 0)
        x, y = has & (inn > .08), has & (out > .08); both = int((x & y).sum())
        if both > .06 * max(has.sum(), 1) and both > .6 * max(int(x.sum()), int(y.sum()), 1): return True
    return False

def cut_out(im):
    """Cut the sheet of paper out of a photo and turn it upright. The photo itself when no clear sheet is found, or when print would be lost."""
    import cv2
    k = 700 / max(im.size); a = np.asarray(im.resize((round(im.width * k), round(im.height * k)), Image.BILINEAR)); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); v = cv2.GaussianBlur(hsv[..., 2], (0, 0), 3)
    lab_ = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32), (0, 0), 3); e = max(4, round(.02 * max(a.shape[:2]))); edge = np.concatenate([lab_[:e].reshape(-1, 3), lab_[-e:].reshape(-1, 3), lab_[:, :e].reshape(-1, 3), lab_[:, -e:].reshape(-1, 3)]); bg = np.median(edge, 0)
    w_ = np.array([.45, 1.6, 1.6]); far = np.sqrt((((lab_ - bg) * w_) ** 2).sum(2)); far = np.clip(far * 3, 0, 255).astype(np.uint8)          # unlike the table in colour, even where a shadow lies
    _, m1 = cv2.threshold(v, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); _, m2 = cv2.threshold(far, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); m = cv2.bitwise_or(m1, m2); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return im
    c = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); share = st[c, cv2.CC_STAT_AREA] / m.size
    if not .06 < share < .93: return im
    pts = cv2.findNonZero((lab == c).astype(np.uint8)); (cx, cy), (w, h), ang = cv2.minAreaRect(pts)
    if ang > 45: ang -= 90; w, h = h, w
    if st[c, cv2.CC_STAT_AREA] / (w * h) < .7 or abs(ang) > 30: ang = 0; x, y, w, h = st[c, :4]; cx, cy = x + w / 2, y + h / 2
    cx, cy, w, h = cx / k, cy / k, w / k * 1.03, h / k * 1.03; M = cv2.getRotationMatrix2D((cx, cy), ang, 1); M[0, 2] += w / 2 - cx; M[1, 2] += h / 2 - cy
    ink, k = strokes(im, 1100, here=True); back = cv2.invertAffineTransform(M); quad = (back[:, :2] @ np.array([[0, w, w, 0], [0, 0, h, h]]) + back[:, 2:]).T * k; seen = np.zeros(ink.shape, np.uint8); cv2.fillConvexPoly(seen, quad.round().astype(np.int32), 1)
    if runs_through_print(lines_of_print(ink), seen): return im
    return Image.fromarray(cv2.warpAffine(np.asarray(im), M, (round(w), round(h)), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255)))

_turner = None
def which_way_up(im):
    """Degrees to turn the page clockwise so that it stands up; 0 when it is not sure. A small open model (PP-LCNet from PaddleOCR) looks at the top, middle and
    bottom of the page, in all four directions, and the twelve answers are added up. It only knows directions, it reads nothing."""
    import cv2
    global _turner
    votes = np.zeros(4)
    with _lock:
        if _turner is None: _turner = cv2.dnn.readNetFromONNX(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "third_party", "orientation", "rapid_orientation.onnx"))
        for t in range(4):
            r = im.rotate(-90 * t, expand=True) if t else im; s = 256 / min(r.size); a = np.asarray(r.resize((max(round(r.width * s), 224), max(round(r.height * s), 224)), Image.LANCZOS), np.float32); h, w = a.shape[0] - 224, a.shape[1] - 224
            for k in (0, .5, 1):
                y, x = (round(h * k), w // 2) if h >= w else (h // 2, round(w * k)); v = (a[y:y + 224, x:x + 224] / 255 - (.485, .456, .406)) / (.229, .224, .225)
                _turner.setInput(v.transpose(2, 0, 1)[None].astype(np.float32)); votes[(np.arange(4) - t) % 4] += np.log(_turner.forward()[0] + 1e-4)       # class k: the page lies k quarter turns clockwise
    p = np.exp((votes - votes.max()) / 12); p /= p.sum(); k = int(p.argmax())
    return (4 - k) % 4 * 90 if p[k] >= .5 else 0

def prepare(img):
    """Make any page easy to read: stand it up, and if it is a photo cut out the sheet and flatten it. A clean upright scan comes back untouched."""
    im = ImageOps.exif_transpose(img if isinstance(img, Image.Image) else Image.open(img)).convert("RGB")
    if not looks_like_photo(im): t = which_way_up(im); return im.rotate(-t, expand=True) if t else im
    out = flatten(cut_out(im)); t = which_way_up(out); out = out.rotate(-t, expand=True) if t else out; s = min(2200 / max(out.size), 1.6)
    return out.resize((round(out.width * s), round(out.height * s)), Image.LANCZOS)
