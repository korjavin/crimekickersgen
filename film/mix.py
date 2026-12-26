#!/usr/bin/env python3
"""Frames and sounds into a clip: mix.py <frames dir with f_0001.png... and sound.json> <out.mp4>
sound.json: {"frames": n, "sounds": [[name under sound/, frame, loudness, last frame (optional: fades out there)], ...]}"""
import json, subprocess, sys
from pathlib import Path

src, out = Path(sys.argv[1]), sys.argv[2]
plan = json.loads((src / "sound.json").read_text())
missing = [f for f in range(1, plan["frames"] + 1) if not (src / f"f_{f:04d}.png").exists()]
if missing:
    sys.exit(f"{len(missing)} frames missing, first {missing[0]}")
cmd, mix = ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", str(src / "f_%04d.png")], []
for i, (name, frame, loud, *last) in enumerate(plan["sounds"], 1):
    cmd += ["-i", str(Path(__file__).parent / "sound" / (name + ".mp3"))]
    long = (last[0] - frame) / 24 if last else 0
    fade = f"atrim=0:{long + .5},afade=t=out:st={max(long - .5, 0)}:d=1," if last else ""
    mix.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{fade}volume={loud},adelay={round((frame - 1) / 24 * 1000)}:all=1[s{i}]")
n = len(plan["sounds"])
mix.append("".join(f"[s{i}]" for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:duration=longest,apad,alimiter=limit=.9:level=0[a]")
# Keep video in a separate filter graph. Switching from rendered RGBA to
# restored RGB frames can reset a shared graph and replay audio from zero.
subprocess.run(cmd + ["-filter_complex", ";".join(mix), "-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv", "-map", "0:v", "-map", "[a]", "-t", str(plan["frames"] / 24), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "24", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
