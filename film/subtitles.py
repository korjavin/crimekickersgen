#!/usr/bin/env python3
"""Subtitles for the joined film: subtitles.py <out dir of film.py> <out.srt> [two | three]      Needs numpy: run it with Blender's own python.
The words and the time of every letter come from voice.py. Where a line sounds is found by listening for its recording in film.mp4, inside the scene that uses it."""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np

from film import FILM, chosen

R = 16000
LINE, LEAST, REST = 42, 1.2, .35                                           # letters in a row; seconds a subtitle stays at least, and after the last word


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def find(film, voice, times):
    """[(second, likeness 0..1), ...], the best places first."""
    loud = np.where(abs(voice) > .03 * abs(voice).max())[0]
    lead, v = loud[0], voice[loud[0]:loud[-1]]
    n = 1 << int(np.ceil(np.log2(len(film) + len(v))))
    c = np.fft.irfft(np.fft.rfft(film, n) * np.conj(np.fft.rfft(v, n)), n)[:len(film) - len(v)]
    power = np.concatenate([[0], np.cumsum(film * film)])
    like = c / np.sqrt(np.maximum(power[len(v):len(v) + len(c)] - power[:len(c)], 1e-3) * np.sum(v * v))
    out = []
    for _ in range(times):
        i = int(like.argmax())
        out.append(((i - lead) / R, float(like[i])))
        like[max(0, i - R):i + R] = 0
    return out


def cues(letters):
    """Whole sentences, joined while they fit into two rows and follow quickly; a longer sentence is cut at a comma or a space."""
    text = "".join(a for a, *_ in letters)
    bits = [(m.start(), m.end()) for m in re.finditer(r"\S.*?(?:[.!?]+(?=\s|$)|$)", text)]
    small = []
    for a, b in bits:
        while b - a > 2 * LINE:
            cut = max(text.rfind(", ", a, a + 2 * LINE) + 1, 0) or text.rfind(" ", a, a + 2 * LINE)
            small.append((a, cut))
            a = cut + 1
        small.append((a, b))
    out = []
    for a, b in small:
        if out and b - out[-1][0] <= 2 * LINE and letters[a][1] - letters[out[-1][1] - 1][2] < .6:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return [(letters[a][1], letters[b - 1][2], text[a:b]) for a, b in out]


def rows(text):
    if len(text) <= LINE:
        return text
    gaps = [m.start() for m in re.finditer(" ", text) if m.start() <= LINE and len(text) - m.start() - 1 <= LINE]
    best = min(gaps, key=lambda g: abs(len(text) / 2 - g) - (12 if text[g - 1] in ".!?," else 0))
    return text[:best] + "\n" + text[best + 1:]


def main():
    out, srt = Path(sys.argv[1]), Path(sys.argv[2])
    film, start, said, used = load(out / "film.mp4"), 0, [], set()
    scenes = chosen(sys.argv[3:])
    # Three uses Board.speak, so the individual filenames never occur in
    # the scene source. Do not look for unused takes from earlier drafts.
    expected = None
    if "300" in scenes:
        from scenes.three_common import Board, SHOTS
        expected = {f"{shot}_{j}" for shot, _, _, lines, _ in SHOTS for j in range(len(lines))}
    for n, parts in scenes.items():
        if expected is not None:
            board = Board(n)
        clip = out / f"s{n}_full.mp4"
        long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True).stdout)
        code = [(FILM / "scenes" / f"{p}.py").read_text() for p in sorted({p.split()[0] for p in parts})]
        for meta in sorted([*(FILM / "sound").glob("*.json"), *(FILM / "sound/board").glob("*.json")]):
            name = str(meta.relative_to(FILM / "sound"))[:-5]
            times = sum(bool(re.search(rf'["/]{meta.stem}"', c)) for c in code)
            if expected is not None:
                times = int(meta.stem in expected and meta.stem.startswith(n) and meta.parent.name == "board")
            if not times:
                continue
            letters = json.loads(meta.read_text())["letters"]
            sound = load(meta.with_suffix(".mp3"))
            lo, hi = 0, long
            if expected is not None:
                # The same short word may recur. Search near the planned cue.
                panel, line = meta.stem.split("_")
                target = (board.line(panel, int(line)) - 1) / 24
                lo, hi = max(0, target - .35), min(long, target + len(sound) / R + .35)
            for offset, like in find(film[int((start + lo) * R):int((start + hi) * R)], sound, times):
                at = offset + lo
                print(f"{start + at:8.2f}  {like:.2f}  {name}")
                if like < .35:                                             # named in the code of a part that is shared with another scene
                    continue
                used.add(name)
                said += [(start + at + a, start + at + b, t) for a, b, t in cues(letters)]
        start += long
    number = next(iter(chosen(sys.argv[3:])))[0].replace("0", "1")            # ids of film two are 2xx, of film three 3xx, of film one 01 to 17
    print("not heard anywhere:", *sorted(p.stem for p in (FILM / "sound/board").glob("*.json") if (expected is None or p.stem in expected) and f"board/{p.stem}" not in used and (p.stem[0] if p.stem[:3].isdigit() else "1") == number))
    said.sort()
    stamp = lambda t: "{:02d}:{:02d}:{:02d},{:03d}".format(*(lambda m: (m // 3600000, m // 60000 % 60, m // 1000 % 60, m % 1000))(round(t * 1000)))
    text = []
    for i, (a, b, t) in enumerate(said):
        end = max(b + REST, a + LEAST, a + len(t) / 17)                    # 17 letters a second can be read easily
        end = min(end, said[i + 1][0] - .08 if i + 1 < len(said) else start)
        assert end > b - .15, f"two lines at once: {t}"
        text.append(f"{i + 1}\n{stamp(a)} --> {stamp(end)}\n{rows(t.replace("Tybee", "Tiebi"))}\n")
    srt.write_text("\n".join(text))
    print(len(said), "subtitles", srt)


if __name__ == "__main__":
    main()
