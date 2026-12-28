"""HTML to PNG with one headless Chrome (DevTools), then damage two of every three so there are real mistakes to learn from."""
import asyncio, base64, glob, json, os, random, subprocess, tempfile, urllib.request
import websockets
from PIL import Image, ImageFilter, ImageEnhance
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
async def main():
    d = tempfile.mkdtemp(); p = subprocess.Popen([CH, "--headless=new", "--remote-debugging-port=9377", f"--user-data-dir={d}", "--hide-scrollbars", "about:blank"], stdout=-3, stderr=-3)
    for _ in range(50):
        try: t = [x for x in json.load(urllib.request.urlopen("http://127.0.0.1:9377/json")) if x["type"] == "page"][0]; break
        except Exception: await asyncio.sleep(.2)
    async with websockets.connect(t["webSocketDebuggerUrl"], max_size=2**27) as w:
        n = 0
        async def c(m, **a):
            nonlocal n; n += 1; k = n; await w.send(json.dumps({"id": k, "method": m, "params": a}))
            while True:
                r = json.loads(await w.recv())
                if r.get("id") == k: return r.get("result", r)
        for f in sorted(glob.glob("data/docs/*/*.html")):
            await c("Emulation.setDeviceMetricsOverride", width=860, height=700, deviceScaleFactor=1.6, mobile=False)
            await c("Page.navigate", url="file://" + os.path.abspath(f)); await asyncio.sleep(.08)
            h = (await c("Runtime.evaluate", expression="document.documentElement.scrollHeight"))["result"]["value"]
            await c("Emulation.setDeviceMetricsOverride", width=860, height=int(h) + 10, deviceScaleFactor=1.6, mobile=False)
            open(f[:-5] + ".png", "wb").write(base64.b64decode((await c("Page.captureScreenshot", format="png"))["data"]))
    p.terminate()
asyncio.run(main()); R = random.Random(3)
def soft(im): return im.filter(ImageFilter.GaussianBlur(R.uniform(1.4, 2.6))).rotate(R.uniform(-3, 3), expand=True, fillcolor=(190, 185, 175), resample=Image.BICUBIC)
def copy(im): g = im.convert("L").filter(ImageFilter.GaussianBlur(1.1)); return Image.blend(g, Image.effect_noise(im.size, 80), .3).point(lambda v: 255 if v > 146 else 0).convert("RGB")
for i, f in enumerate(sorted(glob.glob("data/docs/*/*.png"))):
    im = Image.open(f).convert("RGB"); im = [lambda x: x, soft, copy][i % 3](im); im.save(f)
print(len(glob.glob("data/docs/*/*.png")), "pictures")
