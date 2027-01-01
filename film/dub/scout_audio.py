"""Use the approved Scout edit as a read-only source for both languages."""

import json
import subprocess
import sys
from pathlib import Path

from record import FILM, OUT

ROOT = FILM.parent / "out/film6/scout"
OPENING = 432
FRAMES = 8211
LOW = {"scout_back", "scout_back2", "scout_still", "scout_last"}


def plan():
    edit = json.loads((ROOT / "scout-final.json").read_text())
    assert sum(length for _, _, length in edit["picture"]) == FRAMES
    return edit


def cues():
    tracks = plan()["sound"]
    cuts = json.loads((ROOT / "times.json").read_text())
    starts = sorted(
        (a, Path(path))
        for name in ("Voices", "Narrator")
        for path, a, _ in tracks[name]["clips"]
    )
    assert len(starts) == 90
    for a, path in starts:
        name = path.stem
        if name.endswith("-low"):
            name = "scout_" + name.removesuffix("-low")
            assert name in LOW
        end = next(
            start + length
            for start, length in cuts.values()
            if start <= a < start + length
        )
        yield a, name, end


def effects(lang):
    labels = {
        "ru": (
            "Три медленных хлопка",
            "Треск картона",
            "Сигнал тревоги",
            "Тяжёлые шаги",
        ),
        "de": (
            "Dreimal langsames Klatschen",
            "Karton reißt",
            "Alarm piept",
            "Schwere Schritte",
        ),
    }
    clap, tear, alarm, steps = labels[lang]
    yield 116 / 24, 188 / 24, f"[{clap}]"
    cuts = json.loads((ROOT / "times.json").read_text())
    for k, s in [("rip", tear), ("answer", clap), ("grid", alarm), ("hall", steps)]:
        a, n = cuts[k]
        yield a / 24, (a + n - 2) / 24, f"[{s}]"


def backing():
    # Keep the picture list for the exact sequence length. Only export a WAV.
    edit = plan()
    assert set(edit["sound"]) == {
        "Narrator",
        "Voices",
        "Invitation",
        "Music",
        "Effects 1",
        "Effects 2",
    }
    for track in ("Narrator", "Voices", "Invitation"):
        del edit["sound"][track]
    target = OUT / "scout-bed.wav"
    manifest = target.with_suffix(".json")
    manifest.write_text(json.dumps(edit))
    subprocess.run([sys.executable, FILM / "cut.py", manifest, target], check=True)
    return target
