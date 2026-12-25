"""Film two, scene 12, the end of the organ: blender -b --python scenes/s212_beach.py -- <out dir> <gate|beach> [half] [first-last | frame frame ...]
gate (212g): in the hall; the gate falls, robots march in over it, high above them the blue spark burns on the aerial and shoots up through the roof.
beach (212h): from high above the roof; the spark leaves the aerial, blue rings run over the beach, and row by row the amber stripes go out."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import kit
from heroes import rtv02
from mathutils import Quaternion, Vector
from s09_common import parse, put, span
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour, warehouse
from two_army import March, Ring, blue_spark, without

out, part, half, want = parse(sys.argv, ("gate", "beach"))
GATE = part == "gate"
STOP = 97 if GATE else 193
s = kit.stage(bg="#02040a", night=warehouse.NIGHT) if GATE else kit.stage(night=harbour.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
frames = span(want, STOP - 1)
cam = kit.camera((0, 15, 1.4), (0, 36, 4), 24)
cam.data.clip_end = 1500

if GATE:
    place = warehouse.build("fallen")
    leaf = lambda x, y: .14 if -3.0 < x < -.2 and 29.6 < y < 35.8 else 0
    xs, ys = [-30, -3.01, -2.99, -.21, -.19, 30], [5, 29.59, 29.61, 35.79, 35.81, 120]
    bed = harbour.grid("bed", xs, ys, lambda x, y: leaf(x, y), kit.flat("bed", (0, 0, 0)))
    bed["look"], bed.hide_render, bed.visible_shadow = "night", True, False
    COLS, FIRST = (-1.66, .14, 1.94), 37.4
    spots = [(x + 1.8 * k, FIRST + 2.5 * r, 0, r) for r in range(12) for k in ((0,) if r < 3 else range(-7, 8, 3)) for x in COLS]
    army = harbour.Army(spots, 12, 0.0, bed)
    without(army, lambda x, y: abs(x - .14) < .1 and y < FIRST + .1)
    robot = rtv02.build()
    robot.scan["glow"] = 1.0
    march = March(robot, army.speed)
    rtv02.crisp(robot, place["key"])
    tip = place["aerial_tip"].location.copy()
    spark = blue_spark([tip, tip + Vector((0, 0, 4))], .022)
    LANDS, FLIES = 10, 76
    for i in range(8):
        for f in frames:
            place["melt"](f, i, 1)
else:
    place = harbour.build("night")
    army = place["army"]
    place["sun"].data.shadow_maximum_resolution = .02
    robot = rtv02.build()
    robot.scan["glow"] = 1.0
    march = March(robot, army.speed)
    harbour.dress(robot)
    tip = place["aerial"]
    TOP = tip + Vector((0, 0, 6.0))
    spark = blue_spark([tip, TOP], .075)
    rings = [Ring(f"ring{i}") for i in range(6)]
    FLIES, BURST, END = 14, 32, 158
    way = Vector((math.sin(place["turn"]), -math.cos(place["turn"]), 0))
    first = place["first"]
    near = (Vector((tip.x, tip.y, 0)) - first).dot(way)                     # metres from the aerial to the row of the first robot
    lead = -min((Vector((*v.co.xy, 0)) - first).dot(-way) for v in army.body.data.vertices)      # the foremost row stands so far before it


def wave(f):
    """Radius of a ring born at BURST: it runs faster and faster, because the far rows are small in the picture."""
    u = max(0, (f - BURST) / (END - BURST))
    return 205 * (.16 * u + .84 * u ** 1.9)


for f in frames:
    if GATE:
        sec = f / 24 * 1.55
        army.at(f, sec, 0, 0, 0, .45)
        a, r, gone = march.at(sec)
        put(robot, f, a, r, Vector((.14, FIRST - gone, leaf(.14, FIRST - gone))), 0)
        fall = min(1, (f - 1) / (LANDS - 1)) ** 2
        hop = .10 * abs(math.sin((f - LANDS) * .55)) * math.exp(-(f - LANDS) * .22) if f > LANDS else 0
        one, two = place["leaves"]
        key(one, f, location=lerp((-1.4, 35.98, 0), (-1.6, 35.6, .06), fall), rotation_euler=(1.5 * fall - hop, .03 * fall, .05 * fall))
        key(two, f, location=lerp((1.4, 35.98, 0), (4.02, 35.45, .10), fall), rotation_euler=lerp((0, 0, 0), (.17, 0, -1.02), fall))
        shake = .06 * math.exp(-max(f - LANDS, 0) * .16) * math.sin(f * 2.1) * (f >= LANDS)
        eye, target, lens = Vector((-1.3, 22.0 + .004 * f, 1.0 + shake)), Vector((.25, 36, 5.7 + shake)), 18
        shot(cam, f, eye, target, lens)
        place["light"](f, eye, target)
        up = ease(f, FLIES, FLIES + 16)
        spark.at(f, up, cam, max(0, up - .5), 1 + .5 * ease(f, FLIES - 14, FLIES))
    else:
        go = min(f, BURST + 26)                                             # the first ring stops them all
        sec = (go - max(0, go - BURST) ** 2 / 52) / 24 + 1
        r0 = wave(f)
        dark = 0 if f < BURST else max(0, math.ceil((r0 - near + lead) / 2.8 + .5))
        army.at(f, sec, min(dark, army.rows), 0, 0, .4)
        a, r, gone = march.at(sec)
        spot = first + way * gone
        put(robot, f, a, r, Vector((spot.x, spot.y, harbour.ground(spot.x, spot.y))), place["turn"])
        rtv02.scan(robot, f, glow=float(r0 < near))
        up = ease(f, FLIES, BURST) ** .8
        swell = 1 + .9 * math.sin(math.pi * ease(f, BURST - 3, BURST + 12))
        for i, ring in enumerate(rings):
            r1 = wave(f - 9 * i)
            fall = ease(r1, 0, 26)
            ring.at(f, (tip.x, tip.y, tip.z - .6 + (.9 - tip.z) * fall), r1, (.10 + .0045 * r1) * (1 - .10 * i) * ease(r1, 0, 3) * (1 - ease(r1, 165, 200)))
        u = f / STOP
        shot(cam, f, lerp((25, 9, 25), (24, 8.6, 24.4), u), (-10.5, -13, 10.6), 23)
        spark.at(f, up, cam, max(0, min(1, (f - BURST) / 12)) * up, swell * (1 - ease(f, BURST + 40, BURST + 70)))
jumps(cam, cam.data, robot.rig)
sounds = [("board/fx/gatefall", 1, .9), ("board/fx/army", 12, .55), ("fx/heavy", 30, .5), ("fx/heavy", 44, .5), ("fx/heavy", 58, .5), ("fx/heavy", 72, .5), ("board/fx/spark", FLIES - 6, .8)] if GATE else \
    [("board/fx/army", 1, .35, BURST + 24), ("board/fx/wind", 1, .15), ("board/fx/spark", FLIES - 2, .9), ("board/fx/powerdown", BURST - 2, 1.0)]
render(out, STOP - 1, sounds, want)
