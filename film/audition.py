#!/usr/bin/env python3
"""New narrator voices made from a description: audition.py. Previews go to sound/narrator/new_<name>.mp3 with new_<name>.json (the id that keeps the voice)."""
import base64, json, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent / "sound/narrator"
TEXT = ("Marcel guarded a school canteen. Then the canteen started to make robots. Nobody changed the pots. That morning, Marcel had a name, a desk and insurance. By evening, he had a number. "
        "The offer was simple. Bring back three. Go home. Primm was out. Nobody could have stopped him. He came back. They had been one, once. It felt like coming home.")
WHO = {
    "detective": "A tired, dry detective from an old black-and-white film. Male, fifties, American, gravelly low voice, slow, deadpan humour, close to the microphone. Studio quality.",
    "grandma": "A wise old woman with a sly sense of humour telling a story she saw with her own eyes. Female, seventies, slight European accent, warm, slightly raspy, unhurried, deadpan. Studio quality.",
    "nature": "A gentle elderly British narrator of nature films, hushed, curious and amused, as if watching rare animals. Male, seventies, soft breathy voice, precise. Studio quality.",
    "frenchman": "A charming Frenchman telling a story in a small cafe. Male, forties, light French accent, playful, ironic, lively melody, warm smile in the voice. Studio quality.",
    "young": "A quick-witted young woman telling her friends an unbelievable true story. Female, late twenties, neutral American, dry, lively, sarcastic but kind. Studio quality.",
    "comics": "A bold narrator of a superhero cartoon who takes everything a bit too seriously. Male, forties, American, big rich theatrical voice, comic timing. Studio quality.",
}


def make(name):
    key = subprocess.run(["kv", "get", "secrets/tmp_11labs"], check=True, capture_output=True, text=True).stdout.strip()
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-voice/design", data=json.dumps({"voice_description": WHO[name], "text": TEXT, "model_id": "eleven_multilingual_ttv_v2"}).encode(),
                               headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        p = json.load(urllib.request.urlopen(r, timeout=180))["previews"][0]
    except urllib.error.HTTPError as e:
        return name, e.code, e.read()[:300]
    (OUT / f"new_{name}.mp3").write_bytes(base64.b64decode(p["audio_base_64"]))
    (OUT / f"new_{name}.json").write_text(json.dumps({"id": p["generated_voice_id"], "description": WHO[name]}))
    return name, p["duration_secs"]


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(make, WHO):
        print(*r)
