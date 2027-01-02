"""Frame-accurate edit map for Part Eight cut 2. Numbers start at 1 inclusive."""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "board"))
from eight import base, rows, voices
from eight_changes import revision
from eight_open import beats, duration, out


def plan():
    first = 1
    for _, _, d, k, speaker, words in beats:
        voice = out / ("birthday.mp3" if k == "who" else k + ".mp3")
        count = math.ceil(24 * max(d, duration(voice) + 0.42 if speaker else 0))
        yield k, first, count, voice.stem if speaker else ""
        first += count
    for k, d, v, _, clip in revision(rows):
        if v in voices and k not in ("operator", "climb"):
            d = max(d, duration(clip) + 0.42)
        count = math.ceil(24 * d)
        yield k, first, count, clip.stem if v in voices else ""
        first += count
    assert first == 7528


if __name__ == "__main__":
    items = list(plan())
    (base / "cut2/plan.json").write_text(json.dumps(items))
    for k, f, n, s in items:
        print(k, f, n, s)
