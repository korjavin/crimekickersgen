#!/usr/bin/env python3
"""The switch-off tune of film two, made from sums of sines: tune.py writes sound/board/fx/tune_*.mp3. Eight notes; everybody but the boss stops after five."""
import array, math, random, subprocess
from pathlib import Path

OUT, RATE = Path(__file__).resolve().parent / "sound/board/fx", 44100
NOTES = [(67, .3), (72, .3), (76, .3), (74, .3), (79, .75), (77, .3), (74, .3), (72, 1.1)]           # MIDI note, seconds. Five ask, three answer
NINTH = [(61, 2.2)]                                                                                  # the wrong note of the last shot
KINDS = {                                       # octave shift, partials (multiple, loudness), breath noise, vibrato depth, tremble, stretch
    "whistle": (12, [(1, 1), (2, .06)], .05, .006, 0, 1), "shaky": (12, [(1, .5), (2, .03)], .16, .02, .75, 1.25),
    "hum": (-24, [(1, 1), (2, .5), (3, .22), (4, .1)], .01, .004, 0, 1.1), "organ": (-12, [(.5, .6), (1, 1), (2, .7), (3, .3), (4, .35), (6, .12), (8, .1)], .04, .002, 0, 1.9)}


def play(kind, notes):
    shift, partials, breath, vib, shake, stretch = KINDS[kind]
    noise, out, phase = random.Random(1), array.array("h"), 0.0
    full = sum(a for _, a in partials) + breath
    for midi, length in notes:
        n, f = round(length * stretch * RATE), 440 * 2 ** ((midi + shift - 69) / 12)
        for i in range(n):
            t = i / RATE
            phase += 2 * math.pi * f * (1 + vib * math.sin(2 * math.pi * 5.5 * t)) / RATE
            env = min(1, t / .03, (n - i) / RATE / .06) * (1 - shake * (.5 + .5 * math.sin(2 * math.pi * 9 * t)))
            out.append(round(20000 * env * (sum(a * math.sin(m * phase) for m, a in partials) + breath * noise.uniform(-1, 1)) / full))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, kind, notes in (("tune_cut", "whistle", NOTES[:5]), ("tune_full", "whistle", NOTES), ("tune_hum", "hum", NOTES[:5]), ("tune_shaky", "shaky", NOTES),
                              ("tune_note", "organ", NOTES[4:5]), ("tune_organ", "organ", NOTES), ("tune_ninth", "whistle", NOTES + NINTH)):
        wave = play(kind, notes)
        assert abs(len(wave) / RATE - sum(l for _, l in notes) * KINDS[kind][5]) < .01 and max(map(abs, wave)) > 5000
        room = ["-af", "aecho=.8:.7:90|170|310:.4|.3|.2"] if kind == "organ" else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", *room, str(OUT / (name + ".mp3"))], input=wave.tobytes(), check=True)
        print(name, round(len(wave) / RATE, 2))


if __name__ == "__main__":
    main()
