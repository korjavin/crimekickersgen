"""The flight of the signal (scenes 4, 5, 7): blender -b --python scenes/signal.py -- <out dir> <up|far|near|touch> [half] [first-last | frame ...]
up: out of the company roof at dusk. far, near, touch: over the map from the stratosphere, the two points closer each time."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kit
from mathutils import Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import roofs, sky
from spark import Spark

args = sys.argv[sys.argv.index("--") + 1:]
out, part, half, want = args[0], args[1], "half" in args, [a for a in args[2:] if a != "half"]
s = kit.stage(bg="#3b3560" if part == "up" else "#02040f")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
cam = kit.camera((0, 0, 100), (0, 1, 0), 30)
cam.data.clip_end = 900

if part == "up":
    stop, sounds = 54, [("board/music/lonely", 1, .30), ("board/fx/spark", 4, .9)]
    city = roofs.build()
    kit.sun((.75, .45, -.55), 3)
    a, b = Vector(city["roof"]), Vector((-19, -52, 135))
    spark = Spark([a.lerp(b, t / 40) for t in range(41)], .13)
    home = [(c, c.location.copy(), c.rotation_euler.z) for c in city["cars"]]
    for f in range(1, stop + 1):
        t = f / stop
        shot(cam, f, lerp((-24, -62, 122), (-27, -70, 146), ease(f, 1, stop)), lerp((3, 1, 10), (-2, -8, 10), t), 34)
        spark.at(f, max(0, (f - 6) / 40) ** 1.7, cam, head=ease(f, 3, 8))              # speeds up, then leaves the picture past the camera
        for c, p, turn in home:
            key(c, f, location=p + Vector((math.cos(turn), math.sin(turn), 0)) * f * .28)
else:
    a, b, high, stop, eye, eye2, aim = {
        "far": ((-5.2, 2.2), (5.2, 2.2), 4.0, 96, (-1.0, -6.6, 4.9), (.5, -6.0, 4.6), (0, 5, .35)),
        "near": ((-1.9, 2.9), (2.3, 3.4), 1.5, 72, (-.6, -4.6, 3.6), (.3, -4.0, 3.3), (.1, 4.2, -.1)),
        "touch": ((-.62, 3.5), (.72, 3.7), .55, 66, (-.3, -2.4, 2.5), (.1, -1.7, 2.2), (.05, 3.7, -.1))}[part]
    sounds = [("board/fx/wind", 1, .5), ("board/fx/spark", 6, .7), ("board/fx/lock", stop - 26, .8)]
    if part == "far":
        sounds += [("board/music/lonely", 1, .30), ("board/04g_0", 22, 1.0)]
    size, light = {"far": (.0105, .8), "near": (.0115, .5), "touch": (.0085, .42)}[part]
    sky.build(light)
    spark = Spark(sky.arc(a, b, high), size)
    rings = [sky.ring("from", *a, r=size * 16), sky.ring("to", *b, r=size * 16)]
    hit = stop - 26
    for f in range(1, stop + 1):
        shot(cam, f, lerp(eye, eye2, f / stop), aim, 30)
        spark.at(f, ease(f, 6, hit), cam, head=1 + 1.1 * max(0, 1 - abs(f - hit - 1) / 5))
        beat = .12 * math.sin(f * .45)
        key(rings[0], f, scale=(1 + beat,) * 3)
        key(rings[1], f, scale=(.75 + beat + 1.6 * max(0, 1 - abs(f - hit - 4) / 8),) * 3)
    jumps(*rings)
jumps(cam, cam.data, *spark.head, *(l.data for l in spark.lines))
render(out, stop, sounds, want)
