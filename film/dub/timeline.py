"""Reconstruct the approved sound timelines without changing picture or original audio."""

import json
import os
import sys

import eight_audio
import scout_audio
import seven_audio
from record import FILM, HERE, LANG, OUT, lines

sys.path.extend(str(FILM / p) for p in ["scenes", "board", "batch"])
TOTAL = [
    0,
    16060,
    10058,
    7119,
    6051,
    6633,
    scout_audio.FRAMES,
    seven_audio.FRAMES,
    eight_audio.FRAMES,
]
IDS = [
    "",
    "Bwq8cD5vGCU",
    "YG8TkYK6H24",
    "YxtPYmvsg3Y",
    "AvidRO2Ri9o",
    "BOHRowYiYds",
    "iLCz3Y1ji_g",
    os.getenv("CK_SEVEN_ID", "local-card"),
    os.getenv("CK_EIGHT_ID", "local-3d"),
]


def delivery(n):
    return FILM.parent / "languages" / f"Crime-Kickers-{n:02d}-{IDS[n]}-{LANG}.m4a"


def pending():
    episodes = [
        n
        for n in range(1, len(TOTAL))
        if delivery(n).is_file() or delivery(n).with_suffix(".srt").is_file()
    ]
    if not episodes:
        print(f"No {LANG} files in languages/")
    return episodes


def early(n):
    rows = []
    offset = 0
    if n == 3:
        from three_common import Board

        for i in range(300, 312):
            b = Board(str(i))
            if i == 311:
                b.sounds.append(("fx/hall", 1, 0.18))
            for name, f, g, *end in b.sounds:
                if name.endswith(("three_title", "three_end")):
                    g = 0.55
                rows.append(
                    (
                        offset + f - 1,
                        name,
                        g,
                        offset + min(b.stop, end[0] - 1) if end else offset + b.stop,
                        bool(end),
                    )
                )
            offset += b.stop
    else:
        plans = json.loads((HERE / f"sound{n}.json").read_text())
        for scene in sorted({p.split("/")[0] for p in plans}):
            start = len(rows)
            music = None
            parts = [p for p in plans if p.startswith(scene + "/")]
            for part in sorted(parts, key=lambda p: int(p.split("/")[1])):
                data = plans[part]
                here = next((x[0] for x in data["sounds"] if "/music/" in x[0]), None)
                for name, f, g, *end in data["sounds"]:
                    if name == here:
                        if music == here:
                            continue
                        for r in rows[start:]:
                            if "/music/" in r[1] and r[3] is None:
                                r[3:] = [offset + f - 1, True]
                    rows.append(
                        [
                            offset + f - 1,
                            name,
                            g,
                            offset + end[0] - 1 if end else None,
                            bool(end),
                        ]
                    )
                offset += data["frames"]
                music = here or music
            for r in rows[start:]:
                if r[3] is None:
                    r[3] = offset
    assert offset == TOTAL[n], offset
    return sorted(rows)


def dinner():
    if "--escape" not in sys.argv:
        sys.argv.append("--escape")
    import dinner as d
    from tag4_cues import beats

    d.cut = [
        (row[0], "", 67 / 24, "") if row[0] == "picnic6 picnic7 picnic8" else row
        for row in d.cut
    ]
    d.cut.extend(
        (f"tag{i + 1}", k, f / 24, fx) + (() if i else ("-",))
        for i, (k, f, fx) in enumerate(beats)
    )
    return d


def cues(n):
    text = lines(n)
    if n <= 3:
        for at, name, g, end, fade in early(n):
            key = name.split("/")[-1]
            if key in text:
                yield at, key, end
            elif (
                (key[0].isdigit() and "/" in name and name.count("/") == 1)
                or name.startswith("s12_")
                and name != "s12_music"
            ):
                raise ValueError(name)
    elif n == 4:
        d = dinner()
        edit = iter(json.loads((d.out / "Dinner-pilot-edit.json").read_text()))
        for pics, k, *_ in d.cut:
            pos = [next(edit) for _ in pics.split()]
            a = pos[0][1]
            b = sum(pos[-1][1:])
            if k:
                shift = 144 if a >= 3378 else 0
                yield a + 7 + shift, k, b + shift
        assert b + 144 == TOTAL[n]
    elif n == 8:
        yield from eight_audio.cues()
    elif n == 7:
        yield from seven_audio.cues()
    elif n == 6:
        yield from scout_audio.cues()
    else:
        import encore_finish as e

        assert e.total == TOTAL[n]
        for k, f in e.START.items():
            for at, path, _ in e.timing(k)[1]:
                yield f + at - 1, path.stem, f + e.timing(k)[0]


def with_opening(n, rows):
    if n == 7:
        return seven_audio.opening() + rows
    if n == 6:
        start = TOTAL[5] - scout_audio.OPENING
        tag = json.loads((OUT / "5-timing.json").read_text())
        opening = [[a - start, k, l, s] for a, k, l, s in tag if a >= start]
        assert [x[:2] for x in opening] == [[226, "511c_0"], [322, "511d_0"]]
        return opening + rows
    return rows


def schedule(n):
    rows = list(cues(n))
    assert {k.rstrip("<>") for a, k, b in rows} == set(lines(n))
    for (a, k, b), nextrow in zip(rows, rows[1:] + [(TOTAL[n], "", 0)]):
        limit = (min(b, nextrow[0]) - a) / 24 - 0.065
        key = k.rstrip("<>")
        meta = json.loads((OUT / "takes" / f"{key}.json").read_text())
        assert meta["said"][1] == lines(n)[key], key
        alignment = meta["alignment"]
        pos = alignment["character_end_times_seconds"]
        cut = 0
        if key != k:
            i = meta["said"][1].rindex(" ")
            cut = (pos[i - 1] + pos[i]) / 2
        lo = cut if k.endswith(">") else 0
        hi = cut if k.endswith("<") else pos[-1]
        yield a, k, limit, lo, hi


if __name__ == "__main__":
    for n in map(int, sys.argv[1:]) if sys.argv[1:] else range(1, len(TOTAL)):
        rows = list(schedule(n))
        print(
            n,
            len(rows),
            [
                (k, round(hi - lo, 2), round(t, 2))
                for a, k, t, lo, hi in rows
                if hi - lo > t + 0.23
            ],
        )
