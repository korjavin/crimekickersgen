#!/usr/bin/env python3
"""Does every sound stand where its scene put it?  sound_places.py <work dir> <out dir> [two]      Needs numpy: Blender's own python.
ffmpeg once mixed a clip with all sounds after the first 20 seconds in the wrong place (scene 212), and gave the right mix on the second try. Mend: join.py again."""
import json, subprocess, sys
from pathlib import Path

import numpy as np

from film import FILM, SCENES, TWO
from subtitles import R, load

work, out = map(Path, sys.argv[1:3])
film, start, bad = load(out / "film.mp4"), 0.0, 0
for n, parts in (TWO if "two" in sys.argv else SCENES).items():
    done, ok, all_ = 0, 0, 0
    for i in range(1, len(parts) + 1):
        plan = json.loads((work / n / str(i) / "sound.json").read_text())
        for name, f, loud, *last in plan["sounds"]:
            v = load(FILM / "sound" / (name + ".mp3"))[:3 * R]
            if last:
                v = v[:max(int((last[0] - f) / 24 * R), R // 5)]
            at = start + (done + f - 1) / 24
            a = int((at - .15) * R)
            part = film[max(a, 0):max(a, 0) + len(v) + int(.3 * R)]
            if len(part) <= len(v) or not v.any():
                continue
            c = np.correlate(part, v, "valid") if len(v) < 4000 else np.fft.irfft(np.fft.rfft(part, 1 << 17) * np.conj(np.fft.rfft(v, 1 << 17)), 1 << 17)[:len(part) - len(v)]
            like = c.max() / np.sqrt(np.sum(part * part) * np.sum(v * v) + 1e-9)
            voice = name.startswith("board/2") or name.split("/")[-1][:1].isdigit()
            all_ += 1
            ok += like > .3
            if voice and like < .3:
                bad += 1
                print(f"NOT AT ITS PLACE {n} part {i} {at:7.2f} s  {like:.2f}  {name}")
        done += plan["frames"]
    long = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", str(out / f"s{n}_full.mp4")], capture_output=True, text=True, check=True).stdout)
    print(f"{n}: {start:7.2f} s, {ok} of {all_} sounds heard clearly at their place")
    start += long
sys.exit(bool(bad))
