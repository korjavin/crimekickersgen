#!/usr/bin/env python3
"""One reference picture from ElevenLabs: picture.py <out.png> <aspect, e.g. 16:9> <prompt file> [reference.png ...]
The key is taken from stash, never from a file."""
import base64, json, subprocess, sys, time, urllib.error, urllib.request

out, aspect, prompt, *refs = sys.argv[1:]
KEY = subprocess.run(["kv", "get", "secrets/tmp_11labs"], check=True, capture_output=True, text=True).stdout.strip()


def call(path, body=None):
    r = urllib.request.Request("https://api.elevenlabs.io/v1" + path, data=json.dumps(body).encode() if body else None,
                               headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(r, timeout=120))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{e.code} {e.read()[:600]}")


body = {"model_id": "gpt-image-2.6-sunburst", "prompt": open(prompt).read(), "aspect_ratio": aspect, "quality": "high", "resolution": "2K"}
if refs:
    body["images"] = [{"type": "inline_base64", "content_base64": base64.b64encode(open(p, "rb").read()).decode(), "mime_type": "image/png"} for p in refs]
job = call("/flows/image", body)["id"]
for _ in range(90):
    time.sleep(4)
    got = call("/flows/image/" + job)
    if got["status"] == "completed":
        urllib.request.urlretrieve(got.get("content_url") or got["content_urls"][0], out)
        break
    if got["status"] == "failed":
        raise SystemExit(str(got)[:600])
else:
    raise SystemExit("timeout, job " + job)
print(out)
