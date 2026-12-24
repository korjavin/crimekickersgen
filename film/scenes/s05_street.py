"""Scene 5 in the street (05a, 05f): blender -b --python scenes/s05_street.py -- <out dir> <first|again> [half] [first-last | frame frame ...]
first: dusk, Windman puts a hand on Marcel's shoulder; Marcel turns away and presses his badge. again: night, all three trust him, and he does it again."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import lab, street
from spark import Spark

args = sys.argv[sys.argv.index("--") + 1:]
out, part, half, want = args[0], args[1], "half" in args, [a for a in args[2:] if a != "half"]
again = part == "again"
look = "night" if again else "evening"
s = kit.stage(bg="#101018", night=street.LOOK[look])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = street.build(look)
C = dict(press=1, stop=112) if again else dict(walk=1, press=88, stop=190)
PRESS = C["press"] + (56 if again else 50)                              # his finger is on the badge
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted({PRESS, *map(int, want)} if want and "-" not in want[0] else {PRESS, *range(max(1, first - 12), last + 1)})
WALK, STAND = mocap.Move("104_19"), mocap.Move("19_08")
R = math.radians
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
at = lambda spot, turn: Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")

if again:
    knight, blob = primm.build(), phoboman.build()
dad, wind = tiebi.build(), windman.build()
badge = things.wear(dad, things.badge(), .085, 1.36)
cam = kit.camera((-7, -5, 1.5), (-7, 0, 1.4))
P = street.PAVE
flakes = fx.Snow((-6.5, 2, 3), (9, 14, 6), 260, .018)
bpy.context.view_layer.update()
PIN = dad.rest["chest"].inverted() @ (dad.rig.matrix_world.inverted() @ badge.matrix_world @ Vector((0, -.006, .033)))      # the middle of the badge, seen from the chest

# 05a, walking: side by side towards us.
DAD_X, WIND_X, FROM, RATE = -7.55, -6.72, 1.75, .92
# Pressing: he has stopped by the wall, his back to the others.
DAD, DAD_TURN = Vector((-7.62, -4.6, P)), R(-38)
WIND, WIND_TURN = Vector((-6.05, -2.2, P)), R(6)
KNIGHT, BLOB = Vector((-5.02, -1.95, P)), Vector((-6.95, -1.1, P))
glow = lab.light("glow", (-6.2, -8.2, 2.9), (-7.4, -4.4, 1.3), 620, 60)
back = lab.light("back glow", (-7.4, -5.6, 3.6), (-6.0, -1.8, 1.0), 500, 62)


def dad_at(f):
    if f < C["press"]:
        a, r = WALK.at(dad, FROM + f / 24 * RATE, .12)
        see = ease(f, 14, 26) * (1 - ease(f, 44, 58))                       # a glance at the man beside him, then away
        a["head"] = Zt(.55 * see - .42 * ease(f, 52, 70)) @ X(.16 * ease(f, 52, 70)) @ a["head"]
        return a, r, Vector((DAD_X, 0, P)), 0
    t = f - C["press"]
    q = PRESS - C["press"]
    a, r = STAND.at(dad, 1 + t / 24 * .7, .02)
    a, r = motion.calm(dad, a, .95), Vector((r.x * .4, r.y * .4, r.z))
    over = ease(t, 4, 14) - ease(t, q - 22, q - 12)                         # over his shoulder: does anybody look?
    down = ease(t, q - 20, q - 9) * (1 - ease(t, q + 5, q + 16))
    up = ease(t, q + 6, q + 18)
    a["chest"] = X(.09 + .10 * down - .06 * up) @ Zt(.10 * over) @ a["chest"]
    a["neck"] = X(.30 * down) @ a["neck"]
    a["head"] = Zt(.92 * over + .16 * down + .30 * up) @ X(.03 + .58 * down - .34 * up)
    go = ease(t, q - 20, q - 5)
    away = ease(t, q + 20, q + 38)
    M = dad.pose(f, a, r)
    hands.shape(dad, "R", point=go * (1 - away))
    tap = .045 * (1 - ease(t, q - 5, q)) + .03 * ease(t, q + 5, q + 9)
    pin = M["chest"] @ PIN
    a = motion.touch(dad, f, a, r, "R", pin + Vector((-.01, -.012 - tap, 0)), go * (1 - away), (.80, .45, .10), (-.8, -.1, -.7), palm=(0, 1, -.35))
    return a, r, DAD, DAD_TURN


def wind_at(f, shoulder):
    if f < C["press"]:
        a, r = WALK.at(wind, FROM + .57 + f / 24 * RATE, .2)
        pat = ease(f, 6, 22)
        a["head"] = Zt(-.40 * ease(f, 8, 22) + .30 * ease(f, 54, 70)) @ X(-.10) @ a["head"]
        spot = at((WIND_X, 0, P), 0).inverted() @ shoulder
        tap = .03 * max(0, math.sin((f - 24) * .55)) * (24 < f < 48)
        a = motion.touch(wind, f, a, r, "R", spot + Vector((-.07, -.045, .045 + tap)), pat, (-.9, -.30, -.20), (-.5, .5, -1), palm=(.1, 0, -1))
        return a, r, Vector((WIND_X, 0, P)), 0
    t = f - C["press"]
    a, r = motion.mix(wind, (motion.idle(wind, f, f / 24), Vector()), STAND.at(wind, 1 + t / 24 * .8, .1), .3)
    a["head"] = Zt(.35 * math.sin(t * .05) if again else .30 - .55 * ease(t, 20, 40)) @ X(-.16)
    return a, r, WIND, WIND_TURN


for f in frames:
    now = "press" if f >= C["press"] else "walk"
    a, r, spot, turn = dad_at(f)
    M = dad.pose(f, a, r)
    W = at(spot, turn)
    key(dad.rig, f, location=spot, rotation_euler=(0, 0, turn))
    a, r2, spot, turn = wind_at(f, W @ M["arm.L"].to_translation())
    wind.pose(f, a, r2)
    key(wind.rig, f, location=spot, rotation_euler=(0, 0, turn))
    if again:
        t = f / 24
        for h, spot, turn, d in ((knight, KNIGHT, R(-30), 2.0), (blob, BLOB, R(26), 8.0)):
            a, r3 = STAND.at(h, d + t * .8, .05)
            a = motion.calm(h, a, .8)
            a["head"] = (Zt(-.30 + .25 * math.sin(f * .06)) if h is knight else Zt(.35 + .2 * math.sin(f * .05 + 1)) @ X(-.12)) @ a["head"]
            h.pose(f, primm.clear(h, a) if h is knight else a, Vector((r3.x * .3, r3.y * .3, r3.z)))
            key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
    if now == "walk":
        y, u = r.y, f / C["press"]
        shot(cam, f, (-7.0 - .1 * u, y - 2.95 + .25 * u, 1.62), (-7.10, y, 1.36), 34)
    else:
        u = (f - C["press"]) / (C["stop"] - C["press"])
        rise = ease(f, PRESS + 10, PRESS + 34)
        shot(cam, f, lerp((-7.25, -6.75, 1.52), (-7.18, -6.45, 1.50), u), lerp((-6.92, -3.6, 1.50), (-6.95, -3.6, 1.85), rise), 33)
    flakes.at(f)

# The spark: from the badge, once round towards us, then straight up.
s.frame_set(PRESS)
b = badge.matrix_world @ Vector((0, -.01, .033))
light = Spark(kit.smooth([tuple(b + Vector(d)) for d in ((0, 0, 0), (.06, -.16, .02), (.22, -.20, .10), (.34, -.05, .34), (.40, .10, .9), (.44, .2, 1.8), (.5, .3, 3.4), (.55, .4, 6))], 70), .0052)
for f in frames:
    if f >= PRESS:
        light.at(f, max(0, (f - PRESS - 3) / 30) ** 2.0, cam, head=ease(f, PRESS, PRESS + 4))
    for o in (*light.head, *light.lines):
        key(o, f, hide_render=f < PRESS)

GUILT = dict(tender=0, scared=.5, blink=.25)
q = C["press"]
for f, k in ((1, dict(tender=0 if again else .5, scared=0, blink=0, left=0)), (50, {}), (68, GUILT)) if not again else ((1, {**GUILT, "left": 0}),):
    dad.face.set(f, **k)
for f in ((24, 78, 104, PRESS + 30, PRESS + 46) if not again else (22, PRESS + 28)):
    low = .25 if again or f > 60 else 0
    for d, v in ((-2, low), (0, 1), (1, 1), (4, low)):
        dad.face.set(f + d, blink=v)
for f, left in ((q + 5, 0), (q + 10, 1), (PRESS - 22, 1), (PRESS - 16, 0)):
    dad.face.set(f, left=left)
for f, wide in ((1, .6), (10, 1), (40, 1), (60, .7), (q, .8), (C["stop"], .8)):       # he smiles all the time
    wind.face.set(f, a=.25 * wide, e=.42 * wide, up=wide)
if again:
    blob.face.set(1, happy=1)
    primm.coat(knight, frames[0], frames[-1])
sounds = [("board/fx/spark", PRESS, .8)]
if again:
    sounds = [("board/music/lonely", 1, .34)] + sounds
else:
    sounds = [("board/music/team", 1, .30), ("board/05a_0", 30, 1.0)] + sounds
    steps(sounds, WALK, 1, C["press"], FROM, RATE, "fx/step", .6)
    steps(sounds, WALK, 1, C["press"], FROM + .57, RATE, "fx/step", .6)
jumps(cam, cam.data, dad.rig, wind.rig, *((knight.rig, blob.rig) if again else ()), *light.head, *(o.data for o in light.lines), *light.lines)
render(out, C["stop"], sounds, want)
