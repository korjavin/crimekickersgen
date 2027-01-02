"""Frame genuine sensor views as recordings, never as grey memory inserts."""

import json
import subprocess as sp
from pathlib import Path

root = Path(__file__).resolve().parents[1]
folder = root.parent / "out/film8/feeds"
font = "/System/Library/Fonts/Supplemental/Andale Mono.ttf"


def run(*a):
    sp.run(a, check=True)


def ff(*a):
    run("ffmpeg", "-loglevel", "error", "-y", *a)


def matte(spider):
    key = "spider" if spider else "tram"
    color = "#ffbc43" if spider else "#84ebea"
    text = "SPIDER   /   07" if spider else "TRAM   /   CCTV 03"
    lines = [
        "magick",
        "-size",
        "960x540",
        "xc:none",
        "-fill",
        "none",
        "-stroke",
        "#0a1525",
        "-strokewidth",
        "34",
        "-draw",
        "roundrectangle 0,0 959,539 26,26",
        "-stroke",
        color,
        "-strokewidth",
        "2",
        "-draw",
        "roundrectangle 16,16 943,523 8,8",
        "-stroke",
        "none",
        "-fill",
        "#05111edc",
        "-draw",
        "rectangle 17,17 275,56 rectangle 797,17 942,56 rectangle 17,487 928,522",
        "-fill",
        color,
        "-font",
        font,
        "-pointsize",
        "21",
        "-annotate",
        "+36+44",
        text,
        "-annotate",
        "+827+44",
        "PLAY  >",
        "-pointsize",
        "17",
        "-annotate",
        "+35+511",
        "OPTICAL FEED" if spider else "DOOR  2",
        "-fill",
        "#616f7a",
        "-draw",
        "rectangle 211,503 901,506",
    ]
    if spider:
        for i in range(4):
            lines += [
                "-stroke",
                color,
                "-strokewidth",
                "3",
                "-fill",
                "none",
                "-draw",
                f"rotate 0 translate 480,270 rotate {90 * i} polyline -120,-76 -120,-120 -76,-120",
            ]
    run(*lines, folder / f"{key}.png")


def capture(key, sources, rate):
    listing = folder / f"{key}.list"
    pictures = [
        folder / k / f"f_{i:04d}.png" for k, n in sources for i in range(1, n + 1, 2)
    ]
    assert all(p.exists() for p in pictures)
    listing.write_text("".join(f"file '{p}'\n" for p in pictures))
    secs = len(pictures) / rate
    spider = key == "spider"
    filters = (
        "[0:v]setpts=N/("
        + str(rate)
        + "*TB),fps=24,scale=768:432,scale=924:504,setsar=1,pad=960:540:18:18,noise=alls=3:allf=t,drawgrid=w=960:h=4:t=1:c=black@0.12"
    )
    if spider:
        filters += ",vignette=angle=PI/4,drawbox=x=465:y=269:w=30:h=2:color=0xffbb33:t=fill,drawbox=x=479:y=255:w=2:h=30:color=0xffbb33:t=fill"
    filters += f"[panel];color=0x72f7ed:s=690x4:r=24[bar];[panel][bar]overlay=x='211-690+690*t/{secs}':y=503:shortest=1[track];[track][1:v]overlay,format=yuv420p"
    ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        listing,
        "-i",
        folder / f"{key}.png",
        "-filter_complex",
        filters,
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "16",
        folder / f"{key}.mp4",
    )


def audit():
    manifest = []
    start = 1
    for k, n in [("exit", 72), ("carry", 72), ("threshold", 192), ("tap", 72)]:
        manifest.append(
            [
                k,
                start,
                n,
                str(folder / k / "review.json"),
                "tram" if k != "tap" else "sensor",
            ]
        )
        start += n
    p = folder / "manifest.json"
    p.write_text(json.dumps(manifest))
    with (folder / "cuts.json").open("w") as stream:
        result = sp.run(
            ["python3", root / "batch/review_cuts.py", p], stdout=stream, check=False
        )
        if result.returncode not in (0, 1):
            result.check_returncode()
    findings = json.loads((folder / "cuts.json").read_text())
    for issue in findings:
        if issue["kind"] != "body/R/fore.L" or issue["shot"] not in ("exit", "carry"):
            raise RuntimeError(issue)
        print("Inspect carry contact", issue)


if __name__ == "__main__":
    audit()
    matte(False)
    matte(True)
    capture("tram", [("exit", 72), ("carry", 72), ("threshold", 144)], 12)
    capture("spider", [("tap", 72)], 12)
