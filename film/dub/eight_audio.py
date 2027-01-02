"""Frame timings from the assembled Part Eight edit. Run directly for English SRT."""

import json
import subprocess as sp
import sys

from record import FILM, OUT, source

ROOT = OUT.parent / "film8"
FRAMES = 7527


def edit():
    plan = json.loads((ROOT / "cut2/plan.json").read_text())
    assert sum(n for _, _, n, _ in plan) == FRAMES
    return plan


def cues():
    takes = [(f - 1 + 3, "eight_" + key) for _, f, _, key in edit() if key]
    for (a, key), (b, _) in zip(takes, takes[1:] + [(FRAMES, "")]):
        yield a, key, min(b, 7060) if key == "eight_line99" else b


def effects(lang):
    labels = {
        "en": (
            "Doorbell",
            "Forced laughter",
            "Click. The radio goes silent.",
            "Pho-boman taps the glass three times",
        ),
        "ru": (
            "Звенит колокольчик",
            "Натянутый смех",
            "Щелчок. Радио замолкает.",
            "Фо-бомен трижды стучит в стекло",
        ),
        "de": (
            "Türglocke",
            "Gezwungenes Lachen",
            "Klick. Das Radio verstummt.",
            "Pho-boman klopft dreimal ans Fenster",
        ),
    }
    for (a, b), text in zip(
        [(371, 421), (4169, 4223), (4841, 4890), (6721, 6772)], labels[lang]
    ):
        yield a / 24, b / 24, "[" + text + "]"


def english():
    from captions import passages, write

    blocks = list(effects("en"))
    takes = []
    for f, k, _ in cues():
        clip = source(k)
        meta = json.loads(clip.with_suffix(".json").read_text())
        text = meta["said"][1]
        letters = meta["letters"]
        start = (f - 3) / 24 + (0.12 if f < 902 else 0.14)
        factor = 44100 / 55000 if k == "eight_tiny" else 1
        takes.append([k, start, str(clip.relative_to(ROOT)), text])
        for a, b in passages(text, k):
            blocks.append(
                (
                    start + factor * letters[a][1],
                    start + factor * letters[b - 1][2],
                    text[a:b].strip(),
                )
            )
    write(8, blocks, ROOT / "eight-3d.srt")
    (ROOT / "takes-en.json").write_text(json.dumps(takes, indent=2))


def backing(revised=False):
    sys.path.insert(0, str(FILM / "board"))
    from eight import rows
    from eight_changes import revision

    path = ROOT / ("v4/bed.wav" if revised else "cut2/bed.wav")
    board = ROOT / "board"
    lead = 3 if revised else 0
    args = []
    mix = []

    def add(src, t, secs, volume, extra=""):
        i = len(mix)
        args.extend(["-i", str(src)])
        mix.append(
            f"[{i}:a]aresample=48000,atrim=duration={secs},asetpts=PTS-STARTPTS,{extra}volume={volume},adelay={round((t + lead) * 1000)}:all=1[a{i}]"
        )

    if revised:
        add(ROOT / "v4/breach.mp3", -2.65, 1.8, 0.56)
        add(board / "bell.mp3", -1.7, 1.5, 0.28)
        for key, frame, seconds, gain in [
            ("servo", 5852, 1.1, 0.37),
            ("grip", 5922, 1.4, 0.51),
            ("servo", 6110, 1.1, 0.43),
            ("release", 6442, 0.65, 0.49),
            ("servo", 5515, 0.86, 0.27),
        ]:
            add(ROOT / ("v4/" + key + ".mp3"), (frame - 1) / 24, seconds, gain)
    plan = edit()
    time = {}
    for k, f, n, _ in plan:
        time.setdefault(k, (f - 1) / 24)
    add(
        board / "heist.mp3",
        0,
        902 / 24,
        0.135,
        f"afade=t=out:st={time['years'] - 0.7}:d=1.2,",
    )
    for k, fx in [("door", "bell"), ("flash", "zap"), ("hit", "zap")]:
        add(board / (fx + ".mp3"), time[k], 3, 0.38)
    for (k, f, n, _), (name, d, v, text, _) in zip(
        plan[16:], revision(rows), strict=True
    ):
        assert name == k
        if revised and k == "152":
            add(board / "click.mp3", 1993 / 24, 0.45, 0.45)
            add(board / "zap.mp3", 2054 / 24, 1.5, 0.29)
            continue
        if revised and k in ("270", "280"):
            continue
        if revised and k == "223" and f > 5000:
            add(board / "click.mp3", (5027 - 1) / 24, 0.44, 0.55)
            continue
        if v == "!":
            cue = {"190": 25, "192": 28}.get(k, 0)
            add(
                board / (text + ".mp3"),
                (f - 1 + cue) / 24,
                2.15 if k == "201" else d,
                0.55 if text != "zap" else 0.27,
            )
    for j in range(3):
        add(
            ROOT.parent / "film7/board/knock.mp3",
            time["taps"] + 0.84 + j * 0.66,
            0.35,
            0.8,
        )
    for name, k, last in [
        ("party", "112", "150"),
        ("deal", "150", "180"),
        ("play", "180", "220"),
        ("return", "250", "end"),
        ("hook", "end", None),
    ]:
        src = board / (name + ".mp3")
        duration = float(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    src,
                ]
            )
        )
        secs = min(duration, time.get(last, FRAMES / 24) - time[k])
        add(
            src,
            time[k],
            secs,
            0.115,
            f"afade=t=in:d=0.35,afade=t=out:st={secs - 1.6}:d=1.6,",
        )
    for k, end in [("220", "223"), ("240", "242")]:
        if revised and k == "240":
            time[k] = (5030 - 1) / 24
        secs = time[end] - time[k]
        add(
            board / "forecast.mp3",
            time[k],
            secs,
            0.23,
            f"aloop=loop=-1:size=94000,atrim=duration={secs},",
        )
    count = len(mix)
    mix.append(
        "".join(f"[a{i}]" for i in range(count))
        + f"amix=inputs={count}:normalize=0,alimiter=limit=0.88:level=0,apad,atrim=end_sample={2000 * (FRAMES + lead * 24)}[a]"
    )
    sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            *args,
            "-filter_complex",
            ";".join(mix),
            "-map",
            "[a]",
            "-ac",
            "2",
            path,
        ],
        check=True,
    )
    return path


if __name__ == "__main__":
    english()
