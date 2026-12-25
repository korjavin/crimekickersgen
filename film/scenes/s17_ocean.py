"""17d: blender -b --python scenes/s17_ocean.py -- <out dir> [half] [first-last | frame frame ...]
high: the spark crosses the ocean, seen from the stratosphere (as in scenes/signal.py, over a map of its own). low: over the waves to a lit coast."""
import math, random, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import kit
import numpy as np
from kit import ball, hexc
from mathutils import Vector
from s09_common import parse, span
from scene import ease, jumps, key, lerp, render, shot
from sets import sky
from sets.home import join, patches
from spark import Spark, clear

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#02040f")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
cam = kit.camera((0, 0, 100), (0, 1, 0), 30)
cam.data.clip_end = 1500
LOW, STOP = 85, 157
F = lambda n, c: bpy.data.materials.get("sea." + n) or kit.flat("sea." + n, hexc(c), True)


def ocean_map(n=1536):
    """Map as sky.py lays it (x -16..16, y -4..28): two coasts with lights, the ocean between them."""
    rnd = np.random.default_rng(5)
    x, y = np.meshgrid(np.linspace(-16, 16, n), np.linspace(-4, 28, n))
    wave = sum(a * np.sin(y * k + p) for a, k, p in ((.8, .45, 1), (.35, 1.3, 2), (.16, 3.1, 4), (.07, 7.3, 0)))
    west, east = -4.1 + wave - x, x - 4.3 - .8 * wave - .25 * np.sin(y * 2.3)   # > 0: metres inland
    land = np.maximum(west, east)
    pic = np.ones((n, n, 4), np.float32)
    shine = np.exp(-((x + .3) / 3.2) ** 2) * .5
    for i, (a, b, c) in enumerate(zip((.020, .060, .16), (.06, .17, .36), (.045, .070, .10))):
        sea = a + (b - a) * shine + .05 * b * np.sin(y * 9 + np.sin(x * 3)) * shine
        pic[..., i] = np.where(land > 0, c * .8, np.where(land > -.10, b * 1.5, sea))
    for px, py, spread, count in ((-5.6, 2.4, .8, 900), (-6.6, 6.5, 1.2, 500), (-7.5, 11, 1.6, 500), (5.7, 3.1, .8, 1000), (6.9, 7, 1.3, 600), (8.5, 12, 1.8, 500), (-9, 4, 2, 400), (9.5, 4, 2, 400)):
        for u, v, big in zip(rnd.normal(px, spread, count), rnd.normal(py, spread, count), rnd.random(count)):
            j, i = int((v + 4) / 32 * n), int((u + 16) / 32 * n)
            if 1 < j < n - 3 and 1 < i < n - 3 and land[j, i] > .05:
                pic[j:j + 1 + (big > .6), i:i + 1 + (big > .6), :3] = ((1, .70, .25), (1, .86, .5), (.9, .5, .15))[int(big * 9) % 3]
    image = bpy.data.images.new("ocean", n, n)
    image.pixels.foreach_set((np.clip(pic, 0, 1)).ravel())
    image.pack()
    return image


sky.build(.9)
next(q for q in bpy.data.materials["sky.map"].node_tree.nodes if q.type == "TEX_IMAGE").image = ocean_map()
A, B = (-5.4, 2.3), (5.5, 3.0)
high = Spark(sky.arc(A, B, 3.6), .0115, "high")
rings = [sky.ring("from", *A, r=.17), sky.ring("to", *B, r=.17)]

# The low picture stands far away from the globe: everything in it shines by itself.
O, rnd = Vector((5000, 0, 0)), random.Random(2)
at = lambda o: setattr(o, "location", O) or o
FAR = 780
at(kit.box("sea", (-900, 900), (-20, FAR + 6), (-1, 0), F("water", "#0c2049"), 0))
at(kit.mesh("night", ([(-900, FAR + 5, 0), (900, FAR + 5, 0), (900, FAR + 5, 600), (-900, FAR + 5, 600)], [(0, 1, 2, 3)]), F("night", "#0a1433"), False))
at(kit.mesh("low sky", ([(-900, FAR + 4, 0), (900, FAR + 4, 0), (900, FAR + 4, 70), (-900, FAR + 4, 70)], [(0, 1, 2, 3)]), F("low sky", "#142350"), False))
MOON = Vector((-150, FAR, 205))
at(kit.mesh("moon halo", ball(MOON + Vector((0, 2, 0)), (62, .5, 62)), F("halo", "#1b2c5e")))
at(kit.mesh("moon", ball(MOON, (38, .5, 38)), F("moon", "#f4efd4")))
for x, z, r in ((-12, 9, 8), (10, -8, 6), (12, 12, 4), (-8, -14, 4)):
    at(kit.mesh("moon spot", ball(MOON + Vector((x, -2, z)), (r, .5, r)), F("moon spot", "#d6d2bc")))
clouds = []
for i, (x, z, w) in enumerate(((-250, 125, 260), (190, 235, 300), (-330, 235, 220), (90, 128, 190), (400, 150, 240), (-20, 285, 240))):
    q = random.Random(i)
    for up, y, c in ((0, -8, "#46567f"), (-.045, -12, "#25345f")):
        clouds.append(at(kit.mesh("cloud", join([ball((x + w * t, FAR + y, z + (up + q.uniform(-.02, .02)) * w), (w * .19 * (1.1 - abs(t)), .4, w * .085 * (1.25 - 1.6 * abs(t)))) for t in (-.5, -.36, -.22, -.08, .06, .2, .35, .5)]), F("cloud" + c, c))))


def sliver(x, y, w, d):
    return [(x + w * math.cos(a), y + d * math.sin(a), .02) for a in (2 * math.pi * i / 12 for i in range(12))]


glitter, waves = [], []
for k in range(3):                                                         # three sets that take turns: water glitters
    path, dark = [], []
    for _ in range(90):
        y = 22 * (FAR / 22) ** rnd.random() * .93
        path.append(sliver(MOON.x * y / FAR + rnd.gauss(0, .030) * y, y, y * rnd.uniform(.008, .034), y * y * .00030 + .05))
    for _ in range(150):
        y = 16 * (FAR / 16) ** rnd.random() * .9
        dark.append(sliver(rnd.uniform(-.75, .75) * y, y, y * rnd.uniform(.02, .07), y * y * .00022 + .06))
    glitter.append(at(patches("glitter", path, F("glitter", "#e9e6c8"))))
    waves.append(at(patches("waves", dark, F("wave", "#1c3a72"))))

# The far coast: hills, a town with domes, its lights in the water.
hills = [(100, 2), (150, 10), (200, 16), (250, 30), (300, 34), (350, 52), (400, 58), (470, 82), (560, 90), (640, 110)]
at(kit.slab("coast", [(100, 0), *hills, (640, 0)], (600, 601), F("coast", "#0a1230"), 0))
at(kit.slab("coast far", [(20, 0), (90, 12), (170, 34), (260, 40), (330, 74), (450, 90), (640, 140), (640, 0)], (640, 641), F("coast far", "#101c42"), 0))
lamps, streaks = [], []
for _ in range(300):
    x = rnd.uniform(130, 420)
    top = np.interp(x, *zip(*hills))
    z, r = top * rnd.random() ** 1.6 + 1, rnd.uniform(.5, 1.3)
    lamps.append(([(x - r, 598, z), (x + r, 598, z), (x + r, 598, z + r * 1.4), (x - r, 598, z + r * 1.4)], [(0, 1, 2, 3)]))
for _ in range(34):
    x = rnd.uniform(140, 400)
    streaks += [sliver(x * k, y, y * rnd.uniform(.004, .010), y * y * .0004) for k in (.7, .45, .32, .25, .20, .165, .14, .12) for y in [597 * k] if rnd.random() < .7]
at(kit.mesh("town lights", join(lamps), F("town", "#ffb84a"), False))
at(patches("town water", streaks, F("town water", "#b9782f")))
for x, z, r in ((330, 44, 9), (314, 40, 5), (347, 47, 5)):
    at(kit.mesh("dome", ball((x, 598, z), (r, .5, r)), F("dome", "#e09a3c")))
for x, h in ((306, 74), (355, 80), (322, 66)):
    at(kit.mesh("minaret", ([(x - 1.2, 598, 34), (x + 1.2, 598, 34), (x + .8, 598, h), (x, 598, h + 7), (x - .8, 598, h)], [(0, 1, 2, 3, 4)]), F("dome", "#e09a3c"), False))
low = Spark([O + Vector(p) for p in kit.smooth([(-26, 8, 3.2), (-12, 24, 8.5), (6, 70, 20), (60, 200, 46), (170, 400, 74), (288, 590, 70), (330, 597, 52)], 120)], .26, "low")

for f in span(want, STOP):
    if f < LOW:
        shot(cam, f, lerp((-1.2, -6.6, 5.0), (.7, -6.0, 4.6), f / LOW), (0, 5, .35), 30)
    else:
        t = (f - LOW) / (STOP - LOW)
        shot(cam, f, O + Vector(lerp((0, -4, 5.4), (0, 5, 5.9), t)), O + Vector(lerp((0, 300, 34), (40, 300, 36), t)), 28)
    fly = ease(f, 5, LOW - 6)
    high.at(f, fly, cam, tail=max(0, fly - .75), head=1 + 1.1 * max(0, 1 - abs(f - LOW + 6) / 5))
    q = min(max((f - LOW + 3) / 60, 0), 1) ** .8
    low.at(f, q, cam, tail=max(0, (f - LOW - 40) / 60), head=1.5 + 1.2 * q)
    beat = .12 * math.sin(f * .45)
    key(rings[0], f, scale=(1 + beat,) * 3)
    key(rings[1], f, scale=(.75 + beat + 1.4 * max(0, 1 - abs(f - LOW + 3) / 6),) * 3)
    for k in range(3):
        key(glitter[k], f, hide_render=(f // 5 + k) % 3 == 0)
        key(waves[k], f, hide_render=(f // 8 + k) % 3 == 0)
    for i, c in enumerate(clouds):
        key(c, f, location=O + Vector((f * (.10 + .03 * (i // 2)), 0, 0)))
jumps(cam, cam.data, *rings, *high.head, *low.head, *(l.data for l in high.lines + low.lines))
render(out, STOP, [("board/music/hook", 1, .30), ("board/fx/wind", 1, .4), ("board/fx/spark", 4, .6), ("board/fx/wind", LOW, .5), ("board/fx/spark", LOW, .8)], want)
