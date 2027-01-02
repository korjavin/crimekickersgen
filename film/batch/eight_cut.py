"""Pack Part Eight rendered frames in order. Never delete sources or previous cuts."""

import json
import subprocess as sp
import sys

from eight_plan import base, root

shots = json.loads((base / "cut2/plan.json").read_text())
cache = base / "packed"
cache.mkdir(exist_ok=True)


def run(*a, **kw):
    sp.run([str(x) for x in a], check=True, **kw)


def ff(*a):
    run("ffmpeg", "-nostdin", "-v", "error", "-y", *a)


def count(path):
    return int(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_entries",
                "stream=nb_frames",
                "-of",
                "csv=p=0",
                path,
            ]
        )
    )


def pack(name, src, n, first=1):
    p = cache / (name + ".mp4")
    paths = [src / f"f_{i:04d}.png" for i in range(first, first + n)]
    stamp = max(f.stat().st_mtime for f in paths)
    if not p.exists() or p.stat().st_mtime < stamp or count(p) != n:
        ff(
            "-framerate",
            "24",
            "-start_number",
            first,
            "-i",
            src / "f_%04d.png",
            "-frames:v",
            n,
            "-vf",
            "scale=1920:1080,setsar=1,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            4,
            "-crf",
            15,
            p,
        )
    assert count(p) == n
    return p


def join(key, paths, start, n):
    movie = base / f"{key}.mp4"
    listing = base / f"{key}.list"
    listing.write_text("".join(f"file '{p}'\n" for p in paths))
    ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        listing,
        "-ss",
        (start - 1) / 24,
        "-t",
        n / 24,
        "-i",
        base / "cut2/sound.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        movie,
    )
    assert count(movie) == n
    ff("-xerror", "-i", movie, "-f", "null", "-")


def opening():
    paths = []
    audit = []
    for k, f, n, _ in shots[:16]:
        folder = (
            base
            / ("monitor" if k in ("who", "eight", "shrink", "years") else "heist")
            / k
        )
        paths.append(pack(k, folder, n))
        audit.append([k, f, n, str(folder / "review.json"), folder.parent.name])
    p = cache / "opening.json"
    p.write_text(json.dumps(audit))
    with (cache / "cuts.json").open("w") as stream:
        r = sp.run(["python3", root / "batch/review_cuts.py", p], check=False, stdout=stream)
        if r.returncode not in (0, 1):
            r.check_returncode()
    join("opening-3d", paths, 1, 902)


if __name__ == "__main__":
    if "opening" in sys.argv:
        opening()
    if "chess" in sys.argv:
        join("chess-3d", [pack("knight", base / "chess/pilot4", 193)], 3800, 193)
