#!/usr/bin/env python3
"""Checks a finished clip: check.py <clip.mp4> [folder for sheets] [subtitles.srt]      Needs numpy: run it with Blender's own python.
Lengths, black frames, silence, loudness, and jumps: single frames that differ from both neighbours while the neighbours agree (a flap of cloth or a shadow that flips).
A flash or a splash is a jump too: look at the sheets, one row for each jump (before, jump, after). With subtitles the clip is also sent to speech recognition (ElevenLabs),
and lines that are not heard at their time are named. This finds faults, not bad acting: somebody still has to watch the film."""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W, H, B = 192, 108, 12                                                     # small grey picture, and the squares it is compared in
JUMP = 14                                                                  # grey levels (of 255) by which one square must jump


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def jumps(clip):
    """[(strength, frame counted from 0), ...], strongest first; also the mean brightness of every frame."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clip), "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    three, light, found, n = [], [], [], 0
    while len(raw := p.stdout.read(W * H)) == W * H:
        g = np.frombuffer(raw, np.uint8).astype(np.int16).reshape(H, W)
        light.append(float(g.mean()))
        three = (three + [g])[-3:]
        if len(three) == 3:
            a, b, c = three
            odd = np.minimum(abs(b - a), abs(b - c)) - abs(a - c)
            much = float(odd.reshape(H // B, B, W // B, B).mean((1, 3)).max())
            if much > JUMP:
                found.append((much, n - 1))
        n += 1
    best = []
    for much, at in sorted(found, reverse=True):                           # one for each quarter of a second
        if all(abs(at - other) > 6 for _, other in best):
            best.append((much, at))
    return best, light


def heard(clip, srt):
    words = lambda t: re.findall(r"[a-z0-9']+", t.lower())
    with tempfile.TemporaryDirectory() as tmp:
        run("ffmpeg", "-v", "error", "-i", str(clip), "-vn", "-ac", "1", "-b:a", "64k", tmp + "/a.mp3")
        key = run("kv", "get", "secrets/tmp_11labs").stdout.strip()
        said = subprocess.run(["curl", "-sf", "https://api.elevenlabs.io/v1/speech-to-text", "-H", "@-", "-F", "model_id=scribe_v1", "-F", f"file=@{tmp}/a.mp3"],
                              input="xi-api-key: " + key, capture_output=True, text=True, check=True).stdout
    got = [(w["start"], "".join(words(w["text"]))) for w in json.loads(said)["words"] if w["type"] == "word"]
    lost = []
    for block in srt.read_text().strip().split("\n\n"):
        _, time, *text = block.split("\n")
        h, m, s = time.split(" --> ")[0].replace(",", ".").split(":")
        at, want = int(h) * 3600 + int(m) * 60 + float(s), words(" ".join(text))
        near = [w for t, w in got if at - .6 < t < at + 6]
        if sum(w in near for w in want) < len(want) / 2:
            lost.append(f"{at:.1f} s \"{' '.join(want)}\"")
    return lost


def main():
    clip, *rest = map(Path, sys.argv[1:])
    streams = {s["codec_type"]: s for s in json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", str(clip)).stdout)["streams"]}
    v, a = streams["video"], streams["audio"]
    rate = eval(v["r_frame_rate"], {})
    print(f"{v['width']}x{v['height']}, {v['nb_frames']} frames, picture {float(v['duration']):.2f} s, sound {float(a['duration']):.2f} s")
    if abs(float(v["duration"]) - float(a["duration"])) > .1:
        print("  PICTURE AND SOUND DIFFER IN LENGTH")
    pool = ThreadPoolExecutor()                                            # the slow parts at the same time
    seen = pool.submit(jumps, clip)
    speech = pool.submit(heard, clip, rest[1]) if len(rest) > 1 else None
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", str(clip), "-vn", "-af", "silencedetect=n=-60dB:d=0.5,ebur128=peak=true", "-f", "null", "-").stderr
    print("loudness", re.findall(r"I:\s+(\S+) LUFS", log)[-1], "LUFS, peak", re.findall(r"Peak:\s+(\S+) dBFS", log)[-1], "dBFS, silent at", re.findall(r"silence_start: (\S+)", log) or "no point")
    found, light = seen.result()
    print(f"darkest frame {int(np.argmin(light))} (brightness {min(light):.0f} of 255), black frames:", [i for i, x in enumerate(light) if x < 4] or "none")
    print(len(found), "jumps:", ", ".join(f"{n / rate:.2f} s ({much:.0f})" for much, n in found[:40]))
    if rest and found:
        rest[0].mkdir(parents=True, exist_ok=True)
        show = sorted(n for _, n in found[:40])
        for i in range(0, len(show), 8):
            pick = "+".join(f"between(n,{n - 1},{n + 1})" for n in show[i:i + 8])
            run("ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", f"select='{pick}',scale=480:-1,tile=3x8", "-fps_mode", "vfr", "-frames:v", "1", str(rest[0] / f"jumps_{i // 8 + 1}.png"))
            print(" ", rest[0] / f"jumps_{i // 8 + 1}.png", "rows:", [round(n / rate, 2) for n in show[i:i + 8]])
    if speech:
        print("lines that speech recognition did not hear:", ", ".join(speech.result()) or "none")


if __name__ == "__main__":
    main()
