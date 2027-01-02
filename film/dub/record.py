"""Generate translated takes, caching successful recordings outside git."""

import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parent
LANG = os.environ.get("DUB_LANG", "de")
CODE = {"de": "deu", "ru": "rus"}[LANG]
SCRIPT = HERE if LANG == "de" else HERE / LANG
OUT = FILM.parent / "out" / LANG
BOARD = FILM / "sound/board"


def source(k):
    if k.startswith("eight_"):
        name = k.removeprefix("eight_")
        folder = (
            "revisions"
            if name
            in {"explain", "watch", "mic", "radio", "eye", "tapcam", "rescue8", "why8"}
            else "board"
        )
        return OUT.parent / "film8" / folder / (name + ".mp3")
    if k.startswith("seven_"):
        name = k.removeprefix("seven_")
        return (
            OUT.parent
            / "film7/board"
            / ("lift.mp3" if name == "replay" else name + ".mp3")
        )
    root = (
        FILM / "sound"
        if k.startswith("s12_")
        else BOARD
        if k[0].isdigit() or k.startswith(("scout_", "tries_"))
        else BOARD / "dinner"
    )
    return root / (k + ".mp3")


def lines(n):
    return dict(
        row.split("\t") for row in (SCRIPT / f"{n}.tsv").read_text().splitlines()
    )


def request(path, data=None):
    key = subprocess.check_output(
        ["kv", "get", "secrets/tmp_11labs"], text=True
    ).strip()
    req = urllib.request.Request(
        "https://api.elevenlabs.io/" + path,
        json.dumps(data).encode() if data else None,
        {"xi-api-key": key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=100) as response:
        return json.load(response)


def take(row):
    k, text = row
    voice = json.loads(source(k).with_suffix(".json").read_text())["said"][0]
    dest = OUT / "takes" / f"{k}.mp3"
    meta = dest.with_suffix(".json")
    if (
        dest.exists()
        and meta.exists()
        and json.loads(meta.read_text())["said"] == [voice, text]
    ):
        return
    pilot = OUT.parent / "film/de" / dest.name
    if (
        LANG == "de"
        and pilot.exists()
        and "".join(json.loads(pilot.with_suffix(".json").read_text())["characters"])
        == text
    ):
        a = json.loads(pilot.with_suffix(".json").read_text())
        audio = pilot.read_bytes()
    else:
        vid = voice if re.fullmatch("[a-zA-Z0-9]{20}", voice) else voices[voice]
        for delay in (1, 3, 8, 16):
            try:
                result = request(
                    f"v1/text-to-speech/{vid}/with-timestamps",
                    {
                        "text": text,
                        "language_code": LANG,
                        "model_id": "eleven_multilingual_v2",
                    },
                )
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 and e.code < 500:
                    raise
                time.sleep(delay)
        else:
            raise RuntimeError(k)
        audio = base64.b64decode(result["audio_base64"])
        a = result["alignment"]
    dest.write_bytes(audio)
    meta.write_text(json.dumps({"said": [voice, text], "alignment": a}))
    print(k, a["character_end_times_seconds"][-1], text, flush=True)


if __name__ == "__main__":
    (OUT / "takes").mkdir(parents=True, exist_ok=True)
    voices = {
        v["name"].split(" - ")[0]: v["voice_id"]
        for v in request("v2/voices?page_size=100")["voices"]
    }
    with ThreadPoolExecutor(3) as pool:
        for n in sys.argv[1:]:
            jobs = {k: pool.submit(take, (k, s)) for k, s in lines(n).items()}
            errors = [(k, str(j.exception())) for k, j in jobs.items() if j.exception()]
            if errors:
                sys.exit(str(errors))
