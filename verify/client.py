"""Small client for a Patram 1.5 server (vLLM, OpenAI-compatible). Greedy decoding, so runs repeat."""
import base64, io, math, os, threading
import requests
from PIL import Image

URL = os.environ.get("PATRAM_URL", "http://localhost:8000")
_local = threading.local()


def _session():
    if not hasattr(_local, "s"):
        _local.s = requests.Session()
    return _local.s


def data_url(img):
    """Path or PIL image -> data URL (PNG, so nothing is lost). A data URL comes back as it is."""
    if isinstance(img, str) and img.startswith("data:"): return img
    if not isinstance(img, Image.Image):
        img = Image.open(img)
    b = io.BytesIO()
    img.convert("RGB").save(b, "PNG", compress_level=1)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def ask(img, prompt, max_tokens=512):
    """One question about one page. Returns text, per-token (token, probability) and whether it was cut off."""
    content = [{"type": "image_url", "image_url": {"url": data_url(img)}}, {"type": "text", "text": prompt}]
    r = _session().post(f"{URL}/v1/chat/completions", timeout=300, json={
        "model": "patram", "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens, "temperature": 0, "seed": 0, "logprobs": True, "top_logprobs": 0})
    r.raise_for_status()
    c = r.json()["choices"][0]
    toks = [(t["token"], math.exp(t["logprob"])) for t in ((c.get("logprobs") or {}).get("content") or [])]
    return {"text": (c["message"]["content"] or "").strip(), "tokens": toks, "cut": c.get("finish_reason") == "length"}
