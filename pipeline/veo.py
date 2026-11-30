"""Minimal Gemini API (Veo) client - generate one video clip per scene, with caching.

Auth: the API key is attached by the environment's network secret (x-goog-api-key on
generativelanguage.googleapis.com) or, if set, taken from the GEMINI_API_KEY environment variable.
The key is never printed or written to disk.
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"


def _headers():
    h = {"Content-Type": "application/json"}
    if os.environ.get("GEMINI_API_KEY"):
        h["x-goog-api-key"] = os.environ["GEMINI_API_KEY"]
    return h


def _req(method, url, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers=_headers())
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:800]
        raise RuntimeError(f"HTTP {e.code} on {url.split('?')[0]}: {msg}") from None


def list_veo_models():
    """Return Veo model ids this key can use (asks the API instead of guessing)."""
    out, token = [], ""
    while True:
        res = _req("GET", f"{API}/models?pageSize=200" + (f"&pageToken={token}" if token else ""))
        for m in res.get("models", []):
            name = m.get("name", "").split("/")[-1]
            if "veo" in name and "predictLongRunning" in m.get("supportedGenerationMethods", ["predictLongRunning"]):
                out.append(name)
        token = res.get("nextPageToken")
        if not token:
            return out


def pick_model(models, quality="fast"):
    """Newest version first; 'fast' prefers a fast variant (cheaper), 'best' prefers the full model."""
    def ver(n):
        import re
        m = re.search(r"veo-(\d+)(?:\.(\d+))?", n)
        return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)
    ranked = sorted(models, key=lambda n: (ver(n), "preview" not in n), reverse=True)
    want_fast = quality == "fast"
    for n in ranked:
        if ("fast" in n) == want_fast:
            return n
    return ranked[0] if ranked else None


def _find(obj, key):
    """Depth-first search for the first value under `key` (robust to response-shape changes)."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            r = _find(v, key)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _find(v, key)
            if r is not None:
                return r
    return None


def generate(model, prompt, out_path, aspect="9:16", negative="", first_frame=None, seconds=None, poll=10, log=print):
    """Start a Veo job, wait for it, download the mp4 to out_path. Returns out_path."""
    inst = {"prompt": prompt}
    if first_frame:
        mime = "image/png" if first_frame.lower().endswith(".png") else "image/jpeg"
        with open(first_frame, "rb") as f:
            inst["image"] = {"bytesBase64Encoded": base64.b64encode(f.read()).decode(), "mimeType": mime}
    params = {"aspectRatio": aspect}
    if negative:
        params["negativePrompt"] = negative
    if seconds:
        params["durationSeconds"] = seconds
    body = {"instances": [inst], "parameters": params}
    try:
        op = _req("POST", f"{API}/models/{model}:predictLongRunning", body)
    except RuntimeError as e:
        # some models only accept 16:9 or reject optional fields - retry once with the safest settings
        if "aspect" in str(e).lower() or "durationSeconds" in str(e) or "negativePrompt" in str(e):
            log(f"   model refused an option ({str(e)[:120]}...), retrying with defaults + 16:9")
            body["parameters"] = {"aspectRatio": "16:9"}
            op = _req("POST", f"{API}/models/{model}:predictLongRunning", body)
        else:
            raise
    name = op.get("name")
    log(f"   job started: {name}")
    t0 = time.time()
    while not op.get("done"):
        time.sleep(poll)
        op = _req("GET", f"{API}/{name}")
        log(f"   ... waiting ({int(time.time() - t0)}s)")
        if time.time() - t0 > 900:
            raise RuntimeError("Veo job took longer than 15 minutes")
    if op.get("error"):
        raise RuntimeError(f"Veo error: {op['error']}")
    uri = _find(op.get("response", {}), "uri")
    if not uri:
        b64 = _find(op.get("response", {}), "bytesBase64Encoded")
        if not b64:
            raise RuntimeError("Veo finished but returned no video (it may have been blocked by safety filters). "
                               f"Response keys: {list(op.get('response', {}).keys())}")
        data = base64.b64decode(b64)
    else:
        r = urllib.request.Request(uri, headers={k: v for k, v in _headers().items() if k != "Content-Type"})
        with urllib.request.urlopen(r, timeout=300) as resp:
            data = resp.read()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)
    log(f"   saved {out_path} ({len(data) // 1024} KB, {int(time.time() - t0)}s)")
    return out_path
