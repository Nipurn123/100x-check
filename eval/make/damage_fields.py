"""Real-life damage for the new exam (Augraphy, MIT): a third stays clean, a third becomes a phone photo on a table, a third a tired photocopy."""
import json, os, random, sys, warnings; warnings.filterwarnings("ignore")
import cv2, numpy as np
from augraphy import AugraphyPipeline, BadPhotoCopy, Brightness, Folding, InkBleed, LightingGradient, ShadowCast, SubtleNoise
NAME, SEED = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[0].endswith("damage_fields.py") else ("fields", 500)
def photo(im, r):
    im = AugraphyPipeline(ink_phase=[InkBleed(p=.5)], paper_phase=[], post_phase=[Folding(fold_count=r.randint(1, 3), fold_noise=0, fold_deviation=(0, 0), gradient_width=(.1, .2), gradient_height=(.005, .015), p=.8), LightingGradient(p=.6), ShadowCast(p=.5)])(im)
    h, w = im.shape[:2]; H, W = int(h * 1.35), int(w * 1.3); base = np.array(r.choice([(60, 88, 122), (70, 70, 74), (92, 110, 96), (44, 52, 88)]), np.float32); rng = np.random.default_rng(r.randint(0, 10 ** 6)); t = np.clip(base + rng.normal(0, 7, (H, W, 1)) + 10 * np.sin(np.arange(W) / 37)[None, :, None], 0, 255).astype(np.uint8)
    j = lambda a, b: r.uniform(a, b); d = np.float32([[W * j(.06, .15), H * j(.05, .13)], [W * j(.85, .94), H * j(.05, .14)], [W * j(.84, .95), H * j(.86, .95)], [W * j(.05, .15), H * j(.86, .95)]]); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), d)
    out = cv2.warpPerspective(im, M, (W, H), dst=t.copy(), borderMode=cv2.BORDER_TRANSPARENT, flags=cv2.INTER_AREA); out = cv2.GaussianBlur(out, (0, 0), j(.5, 1.1)); return out if r.random() < .8 else cv2.rotate(out, cv2.ROTATE_90_CLOCKWISE)
def copy(im, r):
    im = AugraphyPipeline(ink_phase=[InkBleed(p=.7)], paper_phase=[], post_phase=[BadPhotoCopy(noise_sparsity=(.4, .7), noise_concentration=(.05, .25), noise_value=(60, 160), p=.8), SubtleNoise(p=1), Brightness(brightness_range=(.9, 1.15), p=.6)])(im); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) if im.ndim == 3 else im
    h, w = g.shape; a = r.uniform(-2.2, 2.2); return cv2.warpAffine(g, cv2.getRotationMatrix2D((w / 2, h / 2), a, 1), (w, h), borderValue=245)
def one(a):
    i, r = a; cv2.setNumThreads(1); q = SEED + i; rnd = random.Random(q); np.random.seed(q); random.seed(q); im = cv2.imread(r["img"]); n = i % 15; how = "phone photo" if n in (1, 5, 7, 11, 13) else "photocopy" if n in (2, 4, 8, 10, 14) else "clean"
    try: im = photo(im, rnd) if how == "phone photo" else copy(im, rnd) if how == "photocopy" else im
    except Exception as e: print("left clean:", i, str(e)[:80], flush=True); how = "clean"
    p = f"data/docs/{NAME}d_img/{i:03d}.jpg"; cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 82]); return dict(r, img=p, damage=how)
if __name__ == "__main__":
    import collections, concurrent.futures as cf
    rows = json.load(open(f"data/docs/{NAME}.json")); os.makedirs(f"data/docs/{NAME}d_img", exist_ok=True)
    with cf.ProcessPoolExecutor(6) as ex: out = list(ex.map(one, enumerate(rows)))
    json.dump(out, open(f"data/docs/{NAME}d.json", "w"), ensure_ascii=False); print("DAMAGED", collections.Counter((o["damage"], o["hand"]) for o in out))
