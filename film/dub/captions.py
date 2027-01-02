"""Write UTF-8 subtitles from the measured takes in the requested language."""

import itertools
import json
import re
import sys
import textwrap

import eight_audio
import scout_audio
import seven_audio
from record import LANG, OUT, lines
from timeline import TOTAL, delivery, pending, with_opening

SOUNDS = {
    "de": ("Das Mädchen niest", "Primm niest", "Dreimal langsames Klatschen"),
    "ru": ("Девочка чихает", "Примм чихает", "Три медленных хлопка"),
}
REVEALS = {
    "seven_father",
    "seven_frost",
    "seven_more",
    "scout_scan",
    "scout_alone",
    "scout_free",
    "tries_17",
    "scout_sit",
    "tries_34",
    "tries_return",
    "tries_06",
    "tries_27",
    "tries_43",
    "scout_spectators",
    "501d_0",
    "02a_0",
    "04b_0",
    "209c_0",
    "310d_0",
    "309ca_0",
    "202c_1",
    "205b_1",
    "306da_0",
    "bolts",
    "206d_0",
}


def stamp(t):
    m = round(t * 1000)
    return f"{m // 3600000:02}:{m // 60000 % 60:02}:{m // 1000 % 60:02},{m % 1000:03}"


def passages(text, key):
    cuts = [0]
    if len(text) > 68 or key in REVEALS:
        for m in re.finditer(r"[.!?] +", text):
            if len(text) - m.end() > 3 and m.end() - cuts[-1] > 9:
                cuts.append(m.end())
    cuts.append(len(text))
    for a, b in itertools.pairwise(cuts):
        if len(textwrap.wrap(text[a:b], 42)) > 2:
            spaces = [i + 1 for i in range(a, b - 1) if text[i] == " "]
            mid = min(
                spaces,
                key=lambda i: abs((a + b) / 2 - i) - (9 if text[i - 2] == "," else 0),
            )
            yield a, mid
            a = mid
        yield a, b


def captions(n):
    rows = json.loads((OUT / f"{n}-timing.json").read_text())
    text = lines(n)
    if n == 5:
        start = TOTAL[4] - 332
        tag = json.loads((OUT / "4-timing.json").read_text())
        rows = [[a - start, k, l, s] for a, k, l, s in tag if a >= start] + rows
        text.update(lines(4))
    if n == 6:
        rows = with_opening(n, rows)
        text.update(lines(5))
    if n == 7:
        rows = with_opening(n, rows)
        text.update(lines(6))
    blocks = []
    for frame, key, length, speed in rows:
        k = key.rstrip("<>")
        raw = text[k]
        t = frame / 24
        duration = length / 48000
        if key.endswith("<"):
            raw = raw.rsplit(" ", 1)[0].rstrip() + "…"
        elif key.endswith(">"):
            raw = "…" + raw.rsplit(" ", 1)[1]
        a = json.loads((OUT / "takes" / f"{k}.json").read_text())["alignment"]
        starts = a["character_start_times_seconds"]
        for i, j in passages(raw, k):
            start = t + (starts[i] / speed if i else 0)
            end = t + (starts[j] / speed if j < len(raw) else duration)
            s = (
                raw[i:j]
                .strip()
                .replace("Taibi", "Tiebi")
                .replace("Fo-Boman", "Pho-boman")
            )
            blocks.append((start, end, s))
    if n == 5:
        effects = [(89.8, 90.8), (248.625, 249.625), (263.225, 266.325)]
        blocks.extend((a, b, f"[{s}]") for (a, b), s in zip(effects, SOUNDS[LANG]))
    if n == 6:
        blocks.extend(scout_audio.effects(LANG))
    if n == 7:
        blocks.extend(seven_audio.effects(LANG))
    if n == 8:
        blocks.extend(eight_audio.effects(LANG))
    assert delivery(n).is_file()
    write(n, blocks, delivery(n).with_suffix(".srt"))


def write(n, blocks, path):
    blocks.sort()
    result = []
    for i, (start, end, s) in enumerate(blocks):
        limit = blocks[i + 1][0] - 0.04 if i + 1 < len(blocks) else TOTAL[n] / 24
        stop = min(max(end + 0.28, start + 1.12, start + len(s) / 17), limit)
        assert 0 <= start < stop <= TOTAL[n] / 24, (start, stop, s)
        body = s
        if len(s) > 42:
            gaps = [
                i for i, c in enumerate(s) if c == " " and max(i, len(s) - i - 1) <= 42
            ]

            def cost(i, s=s):
                left = s[:i].split()[-1]
                penalty = (
                    12
                    if left.lower()
                    in ("в", "на", "к", "за", "у", "с", "и", "от", "по", "не", "из")
                    else 0
                )
                return abs(i - len(s) / 2) + penalty - (6 if s[i - 1] in ".,?!" else 0)

            cut = min(gaps, key=cost)
            body = s[:cut] + "\n" + s[cut + 1 :]
        assert body.count("\n") <= 1, body
        result.append(f"{i + 1}\n{stamp(start)} --> {stamp(stop)}\n{body}\n\n")
    path.write_text("".join(result), encoding="utf-8")
    print(n, len(result))


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]) if sys.argv[1:] else pending():
        captions(n)
