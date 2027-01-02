"""Assemble the English sound board after eight.py art, sound and the end8 render."""

import json
import math
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from eight import base, out, root, rows, voices
from eight_changes import new, revision
from eight_open import duration, mix

old = base.parent / "film7"
dest = base / "cut2"
dest.mkdir(exist_ok=True)
feeds = base / "feeds"
sources = {
    "rescue": feeds / "tram.mp4",
    "again": feeds / "tram.mp4",
    "taps": feeds / "spider.mp4",
    "climb": old / "render/legs/shot.mp4",
}


def ff(*args):
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def shot(row):
    i, k, n = row
    # Both cuts must show the same button on the box beside the radio.
    # Keep the second replay on Roti's reaction, not the earlier crate test.
    k = {"232": "223", "292": "170", "293": "241"}.get(k, k)
    path = dest / f"s{i:03}-{k}-{n}.mp4"
    vf = "scale=960:540,setsar=1,format=yuv420p"
    if k == "end":
        src = base / "end8/f_0001.png"
        args = ["-framerate", "24", "-i", base / "end8/f_%04d.png"]
    elif k in sources:
        src = sources[k]
        args = ["-i", src]
        vf += ",tpad=stop_mode=clone:stop=12"
    elif k in ("190", "191", "192", "193"):
        first = {"190": 1, "191": 49, "192": 83, "193": 122}[k]
        src = base / "chess/pilot" / f"f_{first:04d}.png"
        args = [
            "-framerate",
            "24",
            "-start_number",
            str(first),
            "-i",
            src.parent / "f_%04d.png",
        ]

    else:
        if k == "operator":
            k = "203"
        src = out / f"p{k[:2]}.png"
        if (new / src.name).exists():
            src = new / src.name
        args = ["-i", src]
        q = int(k[-1])
        detail = {
            "131": "crop=iw*0.48:ih*0.48:0:ih*0.05,",
            "132": "crop=iw*0.64:ih*0.64:0:ih*0.2,",
            "302": "crop=iw*0.57:ih*0.57:0:ih*0.13,",
            "281": "crop=iw*0.68:ih*0.68:iw*0.23:ih*0.17,",
            "253": "crop=iw*0.42:ih*0.42:iw*0.415:ih*0.27,",
        }.get(k, "")
        vf = (
            f"crop=iw/2:ih/2:{q % 2}*iw/2:{q // 2}*ih/2,crop=iw*0.97:ih*0.97,"
            + detail
            + vf
            + f",fps=24,tpad=stop_mode=clone:stop={n}"
        )
    if not path.exists() or path.stat().st_mtime < max(
        src.stat().st_mtime, Path(__file__).stat().st_mtime
    ):
        ff(
            *args,
            "-an",
            "-vf",
            vf,
            "-frames:v",
            str(n),
            "-r",
            "24",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-threads",
            "2",
            path,
        )
    return path


def build():
    mix(out / "p10.png", new)
    offset = duration(new / "cold.mp4")
    at = {}
    total = 0
    shots = []
    inputs = []
    filters = []
    labels = []

    def add(src, t, secs, volume=1, extra=""):
        i = len(labels)
        inputs.extend(["-i", src])
        filters.append(
            f"[{i}:a]aresample=48000,atrim=duration={secs},asetpts=PTS-STARTPTS,{extra}volume={volume},adelay={round(t * 1000)}:all=1[a{i}]"
        )
        labels.append(f"[a{i}]")

    add(new / "cold.mp4", 0, offset)
    for i, (k, d, v, text, clip) in enumerate(revision(rows)):
        t = total / 24
        at.setdefault(k, t)
        if v in voices:
            if k not in ("operator", "climb"):
                d = max(d, duration(clip) + 0.42)
            add(clip, offset + t + 0.14, max(d, duration(clip)), 0.7 if v == "N" else 1)
        if v == "!":
            cue = {"190": 25 / 24, "192": 28 / 24}.get(k, 0)
            add(
                out / (text + ".mp3"),
                offset + t + cue,
                2.15 if k == "201" else d,
                0.55 if text != "zap" else 0.27,
            )
        if k == "taps":
            for j in range(3):
                add(old / "board/knock.mp3", offset + t + 0.84 + j * 0.66, 0.35, 0.8)
        n = math.ceil(d * 24)
        shots.append((i, k, n))
        total += n
    length = total / 24
    print("seconds", length + offset, flush=True)
    (dest / "times.json").write_text(
        json.dumps({k: round(t + offset, 2) for k, t in at.items()}, indent=2)
    )
    for name, k, last in [
        ("party", "112", "150"),
        ("deal", "150", "180"),
        ("play", "180", "220"),
        ("return", "250", "end"),
        ("hook", "end", None),
    ]:
        secs = min(
            duration(out / f"{name}.mp3"), (at[last] if last else length) - at[k]
        )
        add(
            out / f"{name}.mp3",
            offset + at[k],
            secs,
            0.115,
            f"afade=t=in:d=0.35,afade=t=out:st={secs - 1.6}:d=1.6,",
        )
    for k, end in [("220", "223"), ("240", "242")]:
        secs = at[end] - at[k]
        add(
            out / "forecast.mp3",
            offset + at[k],
            secs,
            0.23,
            "aloop=loop=-1:size=94000,atrim=duration=" + str(secs) + ",",
        )
    filters.append(
        "".join(labels)
        + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.88:level=0,apad,atrim=duration={length + offset}[a]"
    )
    ff(
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[a]",
        "-ac",
        "2",
        dest / "sound.wav",
    )
    if sys.argv[-1] == "audio":
        return
    with ThreadPoolExecutor(4) as pool:
        paths = [new / "cold.mp4", *pool.map(shot, shots)]
    # Strip opening audio before concatenating picture-only streams.
    ff("-i", paths[0], "-an", "-c:v", "copy", dest / "first.mp4")
    paths[0] = dest / "first.mp4"
    (dest / "clips.txt").write_text("".join(f"file '{p}'\n" for p in paths))
    ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        dest / "clips.txt",
        "-i",
        dest / "sound.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        dest / "eight.mp4",
    )
    assert abs(duration(dest / "eight.mp4") - (length + offset)) < 0.15
    page = (root / "board/seven_review.html").read_text()
    jumps = [(0, "Сейф")] + [
        (at[k] + offset, title)
        for k, title in zip(
            ["110", "150", "rescue", "190", "220", "250", "climb", "end"],
            [
                "День рождения",
                "Заказ",
                "Камера трамвая",
                "Шахматы",
                "Тишина",
                "Возврат",
                "Три стука",
                "После титров",
            ],
        )
    ]
    buttons = "".join(f'<button data-at="{t}">{title}</button>' for t, title in jumps)
    page = (
        page.replace("07", "08")
        .replace("На двоих", "Настоящий друг")
        .replace("seven.mp4", "eight.mp4")
        .replace("Звуковая раскадровка", "Раскадровка 2 · с 3D-пробой")
        .replace("CHAPTER_BUTTONS", buttons)
        .replace("Что изменить?", "Что изменить? Если подходит, напишите «Одобрено».")
    )
    (dest / "review.html").write_text(page)


if __name__ == "__main__":
    build()
