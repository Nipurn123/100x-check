"""The screen.  python app.py [port]   then open http://localhost:8080
Runs next to the Patram server and calls nothing else, so papers never leave your own machine. Nothing that is uploaded is written to disk.

For a public page set SITE to its address:  SITE=https://example.com python app.py
Then only that page may ask, each visitor gets a few papers in ten minutes, and few are read at the same time."""
import base64, collections, io, json, os, sys, threading, time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageOps
import check
HERE = os.path.dirname(os.path.abspath(__file__)); MAX = 20_000_000
SAMPLES = json.load(open(f"{HERE}/samples/samples.json")) if os.path.exists(f"{HERE}/samples/samples.json") else []

SITE = [x for x in os.environ.get("SITE", "").split(",") if x]; PUBLIC = bool(SITE); LOCAL = ("http://localhost:8096", "http://127.0.0.1:8096")
AT_ONCE, EACH, WINDOW, PAGES = threading.Semaphore(3), 12, 600, 3 if PUBLIC else 10; seen, guard = collections.defaultdict(collections.deque), threading.Lock()
def too_many(who):
    """Has this visitor sent more than EACH papers in the last ten minutes?"""
    with guard:
        q, now = seen[who], time.time()
        while q and now - q[0] > WINDOW: q.popleft()
        if len(q) >= EACH: return True
        q.append(now)
        for k in [k for k, v in seen.items() if not v or now - v[-1] > WINDOW]: del seen[k]
        return False

class H(BaseHTTPRequestHandler):
    def cors(self):
        o = self.headers.get("Origin")
        if o and o in (*SITE, *LOCAL): self.send_header("Access-Control-Allow-Origin", o); self.send_header("Vary", "Origin")
    def do_OPTIONS(self): self.send_response(204); self.cors(); self.send_header("Access-Control-Allow-Methods", "POST, GET"); self.send_header("Access-Control-Allow-Headers", "Content-Type"); self.send_header("Access-Control-Max-Age", "86400"); self.send_header("Content-Length", "0"); self.end_headers()
    def send(self, body, kind="application/json", code=200):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.cors()
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: blob:; object-src blob:; frame-src blob:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/health": return self.send({"awake": awake()})
        if p == "/": return self.send(open(f"{HERE}/web/index.html", "rb").read(), "text/html; charset=utf-8")
        if p == "/api/samples": return self.send(SAMPLES)
        if p == "/api/results" and os.path.exists(f"{HERE}/results/results.json"): return self.send(json.load(open(f"{HERE}/results/results.json")))
        name = os.path.basename(p)
        if p.startswith("/samples/") and name in {s["file"] for s in SAMPLES}: return self.send(open(f"{HERE}/samples/{name}", "rb").read(), "image/png" if name.endswith("png") else "image/jpeg")
        self.send({"error": "not found"}, code=404)
    def do_POST(self):
        if self.path != "/api/check": return self.send({"error": "not found"}, code=404)
        n = int(self.headers.get("Content-Length") or 0); who = self.headers.get("CF-Connecting-IP") or self.client_address[0]
        if PUBLIC and self.headers.get("Origin") not in SITE: return self.send({"error": "Please use the website."}, code=403)
        if PUBLIC and too_many(who): return self.send({"error": "That is a lot of papers. Please wait ten minutes and try again."}, code=429)
        if n > MAX * 1.4: return self.send({"error": "This file is too big. Use a picture under 20 MB."}, code=413)
        started = False
        try:
            d = json.loads(self.rfile.read(n)); labels = list(dict.fromkeys(x.strip()[:80] for x in d["fields"] if x.strip()))[:20]
            try: pages = check.pages_of(base64.b64decode(d["image"].split(",", 1)[-1]), PAGES)
            except Exception: return self.send({"error": "We cannot open this file. Use a PDF, JPG, PNG or WebP."}, code=400)
            for p in pages:
                if max(p.size) > 4000: p.thumbnail((4000, 4000), Image.LANCZOS)
            t = time.time(); self.send_response(200); self.send_header("Content-Type", "application/x-ndjson"); self.send_header("Cache-Control", "no-store"); self.cors(); self.end_headers(); started = True
            talk, over = threading.Lock(), threading.Event()
            def line(x):
                with talk: self.wfile.write((json.dumps(x) + "\n").encode()); self.wfile.flush()
            if not AT_ONCE.acquire(blocking=False): line({"wait": "Other papers are being read. Yours is next."}); AT_ONCE.acquire()
            try:
                notes = []
                def still():
                    try:
                        while not over.wait(25): line({"wait": "This is a big paper. Still reading."})          # also keeps the connection open
                    except OSError: pass
                threading.Thread(target=still, daemon=True).start()
                line({"values": check.check_all(pages, labels, early=lambda e: line({"early": e}), note=notes.append), "notes": notes, "seconds": round(time.time() - t, 1), "limits": check.TRUST["limits"]})
            finally: over.set(); AT_ONCE.release()
        except Exception:
            traceback.print_exc(); say = {"error": "Patram did not answer. Check that the Patram server is running, then try again."}
            if started: self.wfile.write((json.dumps(say) + "\n").encode()); return
            self.send(say, code=502)
    def log_message(self, *a): pass

def awake():
    """Is the Patram server answering?"""
    import requests
    from verify.client import URL
    try: return requests.get(URL + "/health", timeout=2).ok
    except requests.RequestException: return False

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080; print(f"open http://localhost:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
