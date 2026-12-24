#!/usr/bin/env python3
"""One sound effect from ElevenLabs, made once and kept: sfx.py <out.mp3> <seconds> "<what it sounds like>". Key: stash, secrets/tmp_11labs."""
import json, subprocess, sys, urllib.request
from pathlib import Path

out, seconds, text = Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
note = out.with_suffix(".txt")
if out.exists() and note.exists() and note.read_text() == f"{seconds} {text}\n":
    sys.exit()
key = subprocess.run(["kv", "get", "secrets/tmp_11labs"], check=True, capture_output=True, text=True).stdout.strip()
r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps({"text": text, "duration_seconds": seconds, "prompt_influence": .6}).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
data = urllib.request.urlopen(r, timeout=120).read()
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(data)
note.write_text(f"{seconds} {text}\n")
