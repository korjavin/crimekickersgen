"""Check the deliverables independently of voice generation."""

import json
import re
import subprocess
import sys

import eight_audio
import seven_audio
from record import CODE, LANG, OUT
from timeline import TOTAL, delivery, pending, with_opening


def probe(path):
    data = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_packets",
            "-show_streams",
            "-of",
            "json",
            path,
        ]
    )
    (stream,) = json.loads(data)["streams"]
    return stream


def millis(stamp):
    h, m, s, ms = map(int, re.split("[:,]", stamp))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def check(n):
    path = delivery(n)
    audio = probe(path)
    assert audio["codec_name"] == "aac" and audio["channels"] == 2
    assert audio["tags"]["language"] == CODE and int(audio["sample_rate"]) == 48000
    duration = TOTAL[n] / 24
    assert abs(float(audio["duration"]) - duration) < 0.002
    sub = path.with_suffix(".srt")
    cues = sub.read_text(encoding="utf-8").strip().split("\n\n")
    assert int(probe(sub)["nb_read_packets"]) == len(cues)
    previous = 0
    starts = []
    for i, block in enumerate(cues, 1):
        index, interval, *body = block.splitlines()
        a, b = map(millis, interval.split(" --> "))
        assert int(index) == i and previous <= a < b <= round(duration * 1000)
        assert 1 <= len(body) <= 2 and all(0 < len(line) <= 42 for line in body)
        if LANG == "ru":
            assert not re.search("[a-zA-Z]", block), block
        starts.append(a)
        previous = b
    timing = json.loads((OUT / f"{n}-timing.json").read_text())
    if n == 5:
        tag = json.loads((OUT / "4-timing.json").read_text())
        timing = [
            [a - TOTAL[4] + 332, k, l, s] for a, k, l, s in tag if a >= TOTAL[4] - 332
        ] + timing
    timing = with_opening(n, timing)
    for frame, key, length, speed in timing:
        assert round(frame * 1000 / 24) in starts, key
    if n == 8:
        for start, _, label in eight_audio.effects(LANG):
            assert round(start * 1000) in starts, label
    if n == 7:
        for start, _, label in seven_audio.effects(LANG):
            assert round(start * 1000) in starts, label
    print(n, duration, "seconds,", len(timing), "spoken cues,", len(cues), "captions")


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]) if sys.argv[1:] else pending():
        check(n)
