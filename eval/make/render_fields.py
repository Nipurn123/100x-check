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
        for f in sorted(glob.glob(f"data/docs/{__import__('sys').argv[1]}/*.html")):
            await c("Emulation.setDeviceMetricsOverride", width=860, height=700, deviceScaleFactor=1.6, mobile=False)
            await c("Page.navigate", url="file://" + os.path.abspath(f)); await asyncio.sleep(.08)
            h = (await c("Runtime.evaluate", expression="document.documentElement.scrollHeight"))["result"]["value"]
            await c("Emulation.setDeviceMetricsOverride", width=860, height=int(h) + 10, deviceScaleFactor=1.6, mobile=False)
            open(f[:-5] + ".png", "wb").write(base64.b64decode((await c("Page.captureScreenshot", format="png"))["data"]))
    p.terminate()
asyncio.run(main())
