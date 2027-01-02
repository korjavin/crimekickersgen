"""Resumable Part Seven production. Run from film. Two Blender slots maximum."""

import concurrent.futures as cf
import json
import re
import subprocess as sp
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
work = root.parent / "out/film7"
dest = work / "render"
board = work / "board"
src = next((work.parent / "film6/scout-film").glob("Crime*.mp4"))
archive = {"last": 8070, "replay": 6714, "two": 7134, "send": 8142}


def plans():
    keys = re.findall(r"'([a-z]+)-(\d+).mp4'", (board / "seven-card.list").read_text())
    for k, n in keys:
        if k in ("closed", "chair", "bowls"):
            continue
        if k == "inside":
            k, n = "threshold", 192
        if k == "one":
            k, n = "cafe", 336
        unit = "base"
        if k in archive or k in ("credits",):
            unit = "existing"
        elif k == "cafe":
            unit = "cafe"
        elif k == "threshold":
            unit = "tram"
        elif k in [
            "invite",
            "dinner",
            "no",
            "teach",
            "blend",
            "lamp",
            "go",
            "occupied",
            "flight",
            "snow",
            "upwind",
            "boot",
            "lid",
            "gust",
            "swarm",
            "defend",
            "gaps",
        ]:
            unit = "invite"
        elif k in [
            "board",
            "cover",
            "blind",
            "frost",
            "wave",
            "safe",
            "exit",
            "carry",
            "legs",
            "tap",
            "chip",
            "new",
            "on",
            "again",
            "away",
        ]:
            unit = "stop"
        yield k, int(n), unit


shots = list(plans())
assert sum(n for k, n, u in shots) == 4673


def run(*a, **kwargs):
    sp.run(list(map(str, a)), check=True, cwd=root, **kwargs)


def ff(*a):
    run("ffmpeg", "-loglevel", "error", "-y", *a)


def make(plan):
    k, n, unit = plan
    d = dest / k
    d.mkdir(exist_ok=True, parents=True)
    file = d / "shot.mp4"
    if file.exists() and (d / "sheet.jpg").exists():
        return
    print("start", k, n, flush=True)
    if k in archive:
        args = ["-ss", archive[k] / 24, "-i", src]
        vf = "scale=1920:1080,setsar=1"
        if k in ("replay", "two"):
            vf += ",hue=s=0"
    else:
        folder = work / "end7" if k == "credits" else d
        frame_archive = folder / "frames-rgba.mkv"
        if (
            unit != "existing"
            and not frame_archive.is_file()
            and not all((folder / f"f_{i:04d}.png").is_file() for i in range(1, n + 1))
        ):
            with (d / "render.log").open("w") as log:
                run(
                    "blender",
                    "-b",
                    "--python-exit-code",
                    1,
                    "--python",
                    "scenes/seven_" + unit + ".py",
                    "--",
                    d,
                    *([] if unit in ("tram", "cafe") else [k, n]),
                    stdout=log,
                    stderr=sp.STDOUT,
                )
        if frame_archive.is_file():
            args = ["-i", frame_archive]
        else:
            assert all(
                (folder / f"f_{i:04d}.png").is_file() for i in range(1, n + 1)
            ), k
            args = ["-framerate", 24, "-start_number", 1, "-i", folder / "f_%04d.png"]
        vf = "setsar=1"
    tmp = d / "part.mp4"
    ff(
        *args,
        "-an",
        "-vf",
        vf,
        "-frames:v",
        n,
        "-r",
        24,
        "-c:v",
        "libx264",
        "-threads",
        3,
        "-preset",
        "fast",
        "-crf",
        15,
        "-pix_fmt",
        "yuv420p",
        tmp,
    )
    info = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", tmp])
    )["streams"][0]
    assert (info["width"], info["height"], int(info["nb_frames"])) == (1920, 1080, n), k
    tmp.replace(file)
    ff(
        "-i",
        file,
        "-vf",
        f"select='not(mod(n,9))',scale=240:135,tile=4x{(n + 35) // 36}:padding=1",
        "-frames:v",
        1,
        d / "sheet.jpg",
    )
    print("ready", k, flush=True)


def assemble():
    playlist = dest / "edit.list"
    playlist.write_text("".join(f"file '{k}/shot.mp4'\n" for k, n, u in shots))
    timeline = []
    start = 0
    for k, n, u in shots:
        report = (work / "end7" if k == "credits" else dest / k) / "review.json"
        timeline.append([k, start, n, str(report) if report.exists() else None, u])
        start += n
    (dest / "manifest.json").write_text(json.dumps(timeline, indent=2))
    ff(
        "-f",
        "concat",
        "-safe",
        0,
        "-i",
        playlist,
        "-i",
        board / "seven-card.mp4",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        dest / "Part-Seven.mp4",
    )


if __name__ == "__main__":
    if "join" in sys.argv:
        assemble()
    else:
        jobs = [p for p in shots if p[0] in sys.argv[1:] or p[2] in sys.argv[1:]]
        assert jobs
        # The scanner uses the shot through the tram window as its target photo.
        if any(k in ("on", "away") for k, _, _ in jobs):
            make(next(plan for plan in shots if plan[0] == "again"))
            jobs = [plan for plan in jobs if plan[0] != "again"]
        with cf.ThreadPoolExecutor(1 if "--single" in sys.argv else 2) as pool:
            runs = {pool.submit(make, p): p for p in jobs}
            bad = []
            for job in cf.as_completed(runs):
                if job.exception():
                    print("FAILED", runs[job], job.exception(), flush=True)
                    bad.append(runs[job][0])
        if bad:
            sys.exit(str(bad))
