"""Pack Part Eight rendered frames in order. Never delete sources or previous cuts."""

import itertools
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
    archive = src / "frames-rgba.mkv"
    if archive.is_file():
        if not p.exists() or count(p) != n:
            video(name, archive, n, first)
        return p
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
        r = sp.run(
            ["python3", root / "batch/review_cuts.py", p], check=False, stdout=stream
        )
        if r.returncode not in (0, 1):
            r.check_returncode()
    join("opening-3d", paths, 1, 902)


def video(name, source, n, first=1):
    p = cache / (name + ".mp4")
    if not p.is_file() or source.stat().st_mtime > p.stat().st_mtime or count(p) != n:
        ff(
            "-i",
            source,
            "-vf",
            f"trim=start_frame={first - 1},setpts=PTS-STARTPTS,scale=1920:1080,setsar=1,format=yuv420p",
            "-frames:v",
            n,
            "-r",
            24,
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


def sequence():
    for k, f, n, _ in shots[:16]:
        yield f, k, n, 1
    strip = [
        (903, "birthday"),
        (1841, "deal"),
        (2304, "call"),
        (2399, "deal"),
        (2437, "call"),
        (2485, "chip"),
        (2655, "call"),
        (2734, "deal"),
        (2762, "tram"),
        (3050, "call"),
        (3122, "again"),
        (3218, "call"),
        (3372, "deal"),
        (3420, "call"),
        (3468, "deal"),
        (3588, "arrival"),
        (3800, "knight"),
        (3993, "rug"),
        (4226, "operator"),
        (4404, "resign"),
        (4579, "silence"),
        (4896, "operator"),
        (4984, "silence"),
        (5081, "operator"),
        (5173, "silence"),
        (5245, "operator"),
        (5308, "silence"),
        (5414, "return"),
        (5658, "revenge"),
        (5718, "call"),
        (5794, "revenge"),
        (6047, "call"),
        (6110, "revenge"),
        (6208, "call"),
        (6249, "revenge"),
        (6538, "chip"),
        (6586, "call"),
        (6658, "legs"),
        (6702, "spider"),
        (6774, "trip"),
        (7060, "end8"),
        (7132, "tag"),
        (7528, "stop"),
    ]
    used = {}
    for (f, k), (end, _) in itertools.pairwise(strip):
        n = end - f
        yield f, k, n, f - 4578 if k == "silence" else 1 + used.get(k, 0)
        used[k] = used.get(k, 0) + n
    assert (
        used["operator"],
        used["call"],
        used["chip"],
        used["deal"],
        used["revenge"],
    ) == (421, 748, 218, 697, 700)


def assemble(start=1, end=7527, title="eight-3d"):
    files = []
    for f, k, n, first in sequence():
        if f < start or f > end:
            continue
        name = (
            f"{k}-{first}"
            if k in ("operator", "call", "chip", "deal", "revenge", "silence")
            else k
        )
        if k in ("tram", "again", "spider", "legs"):
            src = (
                base.parent / "film7/render/legs/shot.mp4"
                if k == "legs"
                else base / "feeds" / ("tram.mp4" if k == "again" else k + ".mp4")
            )
            p = video(name, src, n)
        else:
            folder = (
                base / "render" / {"operator": "signal", "trip": "journey"}.get(k, k)
            )
            if f < 903:
                folder = (
                    base
                    / (
                        "monitor"
                        if k in ("who", "eight", "shrink", "years")
                        else "heist"
                    )
                    / k
                )
            if k == "end8":
                folder = base / k
            if k == "knight":
                folder = base / "chess/pilot4"
            if k == "silence":
                folder = base / "silence/v2"
            if k == "revenge":
                folder = base / "render/rise"
                name = f"rise-{first}"
            if k == "birthday" and any(
                (base / "render/button" / f).is_file()
                for f in ("f_0190.png", "frames-rgba.mkv")
            ):
                files.append(pack("button", base / "render/button", 190))
                first, n, name = 191, n - 190, "party"
            p = pack(name, folder, n, first)
        files.append(p)
    join(title, files, start, end - start + 1)


if __name__ == "__main__":
    if "opening" in sys.argv:
        opening()
    if "chess" in sys.argv:
        assemble(3800, 3992, "chess-3d")
    if "radio" in sys.argv:
        assemble(3588, 5413, "radio-3d")
    if "intro" in sys.argv:
        assemble(1, 1840, "birthday-3d")
    if "all" in sys.argv:
        assemble()
