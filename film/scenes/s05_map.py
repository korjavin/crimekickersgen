"""The flights of scene 5 (05b, 05g): blender -b --python scenes/s05_map.py -- <out dir> <first|again> [half] [first-last | frame ...]
As in scenes/signal.py, but when the signal has arrived the robot's point sets out toward Marcel's: this is what the signal does."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import math

import kit
from scene import ease, jumps, key, lerp, render, shot
from sets import sky
from spark import Spark

args = sys.argv[sys.argv.index("--") + 1:]
out, part, half, want = args[0], args[1], "half" in args, [a for a in args[2:] if a != "half"]
s = kit.stage(bg="#02040f")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
cam = kit.camera((0, 0, 100), (0, 1, 0), 30)
cam.data.clip_end = 900
# Marcel's point, the robot's, where it goes to, height of the arc, cameras, light of the city, size.
a, b, goal, high, eye, eye2, aim, light, size = {
    "first": ((-1.9, 2.9), (2.9, 3.4), (1.5, 3.3), 1.6, (-.4, -4.6, 3.6), (.2, -4.1, 3.3), (.3, 4.2, -.1), .5, .0115),
    "again": ((-1.0, 3.3), (1.25, 3.55), (.35, 3.45), .85, (-.3, -3.2, 2.9), (.1, -2.6, 2.6), (.1, 3.8, -.1), .45, .0100)}[part]
stop, hit = 96, 46
sky.build(light)
spark = Spark(sky.arc(a, b, high), size)
way = Spark([sky.ground(*lerp(b, goal, t / 30), .035) for t in range(31)], size * .55, "way")      # what the robot has already walked
rings = [sky.ring("from", *a, r=size * 16), sky.ring("to", *b, r=size * 16)]
for f in range(1, stop + 1):
    shot(cam, f, lerp(eye, eye2, f / stop), aim, 30)
    spark.at(f, ease(f, 6, hit), cam, tail=.999 * ease(f, hit + 6, hit + 22), head=(1 + 1.1 * max(0, 1 - abs(f - hit - 1) / 5)) * (1 - ease(f, hit + 4, hit + 12)))
    go = ease(f, hit + 14, stop + 6)
    way.at(f, go, cam, head=0)
    beat = .12 * math.sin(f * .45)
    key(rings[0], f, scale=(1 + beat,) * 3)
    key(rings[1], f, location=sky.ground(*lerp(b, goal, go), .03), scale=(.75 + beat + 1.6 * max(0, 1 - abs(f - hit - 4) / 8) + .35 * go,) * 3)
sounds = [("board/music/" + ("team" if part == "first" else "lonely"), 1, .30), ("board/fx/wind", 1, .4), ("board/fx/spark", 6, .7), ("board/fx/lock", hit, .8)]
sounds += [("fx/heavy", f, .5) for f in range(hit + 18, stop - 4, 13)]
if part == "again":
    sounds.append(("board/05f_0", hit + 6, 1.0))
jumps(*rings, cam, cam.data, *spark.head, *way.head, *(l.data for l in (*spark.lines, *way.lines)))
render(out, stop, sounds, want)
