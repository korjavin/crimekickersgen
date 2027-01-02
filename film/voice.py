#!/usr/bin/env python3
"""One spoken line from ElevenLabs, made once and kept: voice.py <voice name or id> "<text>" <out.mp3>.
The name Tiebi is spelled Tybee for the voice, which otherwise says "tee-bee". Writes out.json next to it: [[letter, start, end], ...] for the mouth. Key: stash, secrets/tmp_11labs."""
import base64, json, re, subprocess, sys, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io"


def call(path, body=None):
    key = subprocess.run(["kv", "get", "secrets/tmp_11labs"], check=True, capture_output=True, text=True).stdout.strip()
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"xi-api-key": key, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=120))


def main():
    name, text, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    meta = out.with_suffix(".json")
    if out.exists() and meta.exists() and json.loads(meta.read_text())["said"] == [name, text]:
        return
    hits = [name] if re.fullmatch(r"[A-Za-z0-9]{20}", name) else [v["voice_id"] for v in call("/v2/voices?page_size=100")["voices"] if v["name"] == name or v["name"].startswith(name + " - ")]
    if len(hits) != 1:
        sys.exit(f"voice {name!r}: {len(hits)} matches")
    body = {"text": text.replace("Tiebi", "Tybee"), "model_id": "eleven_multilingual_v2"}
    if "--command" in sys.argv[4:]:
        body["voice_settings"] = dict(stability=0.65, similarity_boost=0.88, style=0.39, use_speaker_boost=True, speed=0.93)
    r = call(f"/v1/text-to-speech/{hits[0]}/with-timestamps", body)
    a = r["alignment"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(r["audio_base64"]))
    meta.write_text(json.dumps({"said": [name, text], "letters": list(zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]))}))


main()
