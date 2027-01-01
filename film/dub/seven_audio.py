"""Approved Part Seven card cut. Work only in private output folders."""

import json
import subprocess as sp
import sys

from record import FILM, OUT, source

ROOT = OUT.parent / "film7"
BOARD = ROOT / "board"
FRAMES = 4673
OPENING = 138
RECAP_START = 8070


def plan():
    sys.path.insert(0, str(FILM / "board"))
    from seven_mix import rows, speech

    cuts = {
        k: round(float(t) * 24)
        for t, k in (
            r.split() for r in (BOARD / "seven-card.txt").read_text().splitlines()
        )
    }
    assert list(cuts) == [r[0] for r in rows]
    assert (
        cuts["last"] == 0 and cuts["replay"] == OPENING and cuts["more"] + 120 == FRAMES
    )
    result = []
    for (name, _, _, _, voice, line), stop in zip(
        rows, list(cuts.values())[1:] + [FRAMES]
    ):
        if not voice:
            continue
        take = "scout_report" if name == "no" else "seven_" + name
        path = speech(name)
        assert path == source(take)
        meta = json.loads(path.with_suffix(".json").read_text())
        assert meta["said"] == [voice, line]
        result.append((cuts[name], take, stop, line, meta["letters"]))
    assert len(result) == 33
    return cuts, result


def cues():
    for frame, take, end, _, _ in plan()[1]:
        yield frame + 8, take, end


def opening():
    rows = json.loads((OUT / "6-timing.json").read_text())
    tag = [
        [a - RECAP_START, k, length, speed]
        for a, k, length, speed in rows
        if a >= RECAP_START
    ]
    assert [r[:2] for r in tag] == [[2, "scout_refuse"], [74, "scout_last"]]
    return tag


def backing():
    # Match seven_mix without importing its English dialogue or re-encoding picture.
    frames, _ = plan()
    cuts = {k: f / 24 for k, f in frames.items()}
    files = []
    filters = []

    def add(name, start, gain, duration=None, fade=0):
        i = len(filters)
        files.extend(
            [
                "-i",
                FILM / "sound/fx/blip.mp3"
                if name == "blip"
                else BOARD / (name + ".mp3"),
            ]
        )
        chain = "aresample=48000,aformat=channel_layouts=stereo"
        if duration:
            chain += f",atrim=duration={duration},asetpts=PTS-STARTPTS"
        if fade:
            chain += f",afade=t=out:st={duration - fade}:d={fade}"
        filters.append(
            f"[{i}:a]{chain},volume={gain},adelay={round(start * 1000)}:all=1[a{i}]"
        )

    for music, a, b, g in [
        ("order", "replay", "invite", 0.16),
        ("friends", "invite", "occupied", 0.2),
        ("chase", "snow", "wave", 0.17),
        ("empty", "chip", "return", 0.21),
        ("order", "return", "more", 0.2),
    ]:
        add(music, cuts[a], g, cuts[b] - cuts[a], 1)
    for k, s, offset, g in [
        ("go", "pigeon", -0.45, 0.58),
        ("dust", "skitter", 0, 0.6),
        ("snow", "wind", 0, 0.48),
        ("swarm", "skitter", 0, 0.6),
        ("gaps", "tram", 0, 0.55),
        ("wave", "wind", 0, 0.5),
        ("closed", "shut", 0, 0.7),
        ("legs", "skitter", 0, 0.42),
        ("one", "bowl", 0.35, 0.8),
        ("bowls", "bowl", 0.45, 0.8),
        ("cross", "wind", 0, 0.22),
        ("safe", "wind", 0, 0.19),
        ("on", "blip", 0, 0.32),
        ("return", "skitter", 0, 0.32),
    ]:
        add(s, cuts[k] + offset, g)
    add("wind", cuts["away"], 0.18, 4, 0.9)
    for k in ("tap", "again"):
        for delay in (0.3, 1, 1.7):
            add("knock", cuts[k] + delay, 0.8, 0.62)
    mix = (
        "".join(f"[a{i}]" for i in range(len(filters)))
        + f"amix=inputs={len(filters)}:normalize=0,apad,atrim=end_sample={FRAMES * 2000}[mix]"
    )
    dest = OUT / "bed7.wav"
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            *files,
            "-filter_complex",
            ";".join(filters + [mix]),
            "-map",
            "[mix]",
            "-c:a",
            "pcm_f32le",
            dest,
        ],
        check=True,
    )
    return dest


def effects(lang):
    index = {"en": 0, "de": 1, "ru": 2}[lang]
    cuts, _ = plan()
    for name, offset, length, en, de, ru in [
        (
            "dust",
            0.04,
            1.85,
            "Tiny legs skitter",
            "Winzige Beine trippeln",
            "Топот крошечных лапок",
        ),
        (
            "swarm",
            0.04,
            1.9,
            "Skittering grows louder",
            "Das Trippeln wird lauter",
            "Топот нарастает",
        ),
        (
            "gaps",
            0,
            1.92,
            "Tram pulls up",
            "Die Straßenbahn hält",
            "Подъезжает трамвай",
        ),
        ("wave", 0.02, 2, "Wind howls", "Wind heult", "Завывает ветер"),
        ("closed", 0, 1.37, "Doors shut", "Türen schließen sich", "Двери закрываются"),
        ("legs", 0.04, 1.55, "Skittering", "Trippeln", "Топот лапок"),
        (
            "tap",
            0.3,
            1.89,
            "Three taps on glass",
            "Dreimal Klopfen am Fenster",
            "Три стука по стеклу",
        ),
        ("on", 0, 1.27, "Beep", "Piepton", "Писк"),
        (
            "again",
            0.3,
            1.89,
            "Three more taps",
            "Noch dreimal Klopfen",
            "Ещё три стука",
        ),
        ("one", 0.35, 1.3, "Bowl clinks", "Eine Schale klappert", "Звякнула миска"),
        (
            "bowls",
            0.45,
            1.38,
            "Another bowl clinks",
            "Eine zweite Schale klappert",
            "Звякнула вторая миска",
        ),
        ("return", 0, 1.37, "Skittering", "Trippeln", "Топот лапок"),
    ]:
        start = cuts[name] / 24 + offset
        yield start, start + length, "[" + (en, de, ru)[index] + "]"
