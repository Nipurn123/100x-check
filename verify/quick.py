"""client.ask for live use. One difference: on a form with an empty table Patram can copy empty rows until its limit, half a minute long.
So the two long copying jobs are followed while they are written, and stopped after 800 characters without a letter or a number. The answer counts as cut off, as it did before."""
import json, math, re
from . import client

def empty(t):
    """Are the last 800 characters only tags, bars and spaces?"""
    return len(t) > 800 and not re.search(r"\w", re.sub(r"<[^<>]*(>|$)", "", t[-800:].split(">", 1)[-1]))

def ask(img, prompt, max_tokens=512):
    if max_tokens < 1200: return client.ask(img, prompt, max_tokens)
    content = [{"type": "image_url", "image_url": {"url": client.data_url(img)}}, {"type": "text", "text": prompt}]; t, toks, end = "", [], None
    with client._session().post(f"{client.URL}/v1/chat/completions", timeout=300, stream=True, json={
            "model": "patram", "messages": [{"role": "user", "content": content}],
            "max_tokens": max_tokens, "temperature": 0, "seed": 0, "logprobs": True, "top_logprobs": 0, "stream": True}) as r:
        r.raise_for_status(); n = 0; r.encoding = "utf-8"
        for l in r.iter_lines(decode_unicode=True):
            if not l.startswith("data: ") or l == "data: [DONE]": continue
            for c in json.loads(l[6:])["choices"]:
                t += c["delta"].get("content") or ""; toks += [(x["token"], math.exp(x["logprob"])) for x in ((c.get("logprobs") or {}).get("content") or [])]; end = c.get("finish_reason") or end
            n += 1
            if n % 20 == 0 and empty(t): end = "length"; break
    return {"text": t.strip(), "tokens": toks, "cut": end == "length"}
