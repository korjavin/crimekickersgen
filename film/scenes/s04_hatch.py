"""Scene 4, dusk (04a): blender -b --python scenes/s04_hatch.py -- <out dir> [half] [first-last | frame frame ...]
The door for people does not know Marcel any more; the hatch for goods opens by itself."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import hands, kit, motion, things
from heroes import tiebi
from kit import hexc
from mathutils import Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import front, street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(night=street.LOOK["evening"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = front.build("dusk")
dad = tiebi.build()
things.wear(dad, things.badge(), .085, 1.36)
cam = kit.camera((0, -9, 1.6), (0, 0, 2), 30)
C = dict(door=1, hatch=92, stop=184)
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
AT = {"door": (Vector((-1.72, -.98, 0)), math.pi), "hatch": (Vector((3.75, -2.05, 0)), math.radians(-122))}
local = lambda p, now: Quaternion((0, 0, 1), -AT[now][1]) @ (Vector(p) - AT[now][0])
HANDLE = Vector((-1.31, -.13, 1.14))
TUGS = (34, 52)
OPENS = C["hatch"] + 10


def dad_at(f, now):
    a, r = motion.idle(dad, f, f / 24, 1.1), Vector()
    if now == "door":
        go = ease(f, 6, 24) * (1 - ease(f, 70, 84))
        tug = sum(math.sin(math.pi * ease(f, t, t + 12)) for t in TUGS)
        r = Vector((0, .05 * tug, -.02 * tug))
        a.update(motion.planted(dad, r))
        a["chest"] = X(-.10 * tug)
        up = ease(f, 62, 72)
        a["head"] = X(.10 * go * (1 - up) - .34 * up) @ Zt(-.16 * up)                       # up at the red light
        hands.shape(dad, "R", hold=.9 * go)
        a = motion.touch(dad, f, a, r, "R", local(HANDLE, now) + Vector((0, .03 * tug, 0)), go, (0, -1, .1), (-.8, .2, -.8), palm=(1, -.1, 0))
    else:
        t = f - C["hatch"]
        d = ease(t, 34, 60)
        r = Vector((0, .20, -.12)) * d
        a.update(motion.planted(dad, r))
        a["hips"], a["spine"], a["chest"] = X(.34 * d), X(.66 * d), X(.90 * d)
        a["neck"], a["head"] = X(.60 * d), Zt(-.10 * ease(t, 8, 16) * (1 - d) + .16 * math.sin(max(t - 62, 0) * .11) * d) @ X(.22 * ease(t, 10, 20) * (1 - d) + .30 * d)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=.4 * d)
            a = motion.touch(dad, f, a, r, k, (sd * .13, -.20, .56), d, (sd * .1, -.35, -1), (sd * .8, .3, -.3), palm=(0, 1, -.2))
    return a, r


for f in frames:
    now = "door" if f < C["hatch"] else "hatch"
    dad.pose(f, *dad_at(f, now))
    key(dad.rig, f, location=AT[now][0], rotation_euler=(0, 0, AT[now][1]))
    swing = ease(f, OPENS, OPENS + 16) + .06 * math.sin((f - OPENS - 14) * .7) * math.exp(-max(f - OPENS - 14, 0) * .12) * (f > OPENS + 14)
    h = place["hatch"].rotation_euler
    key(place["hatch"], f, rotation_euler=(front.OPEN * swing, h.y, h.z))
    if now == "door":
        v = ease(f, 1, C["hatch"])
        shot(cam, f, lerp((.50, -3.7, 1.45), (.25, -3.3, 1.42), v), lerp((-1.35, 0, 1.86), (-1.4, 0, 1.86), v), 29)
    else:
        v = ease(f, C["hatch"], C["stop"])
        shot(cam, f, lerp((1.3, -7.0, 1.45), (1.9, -5.9, 1.3), v), lerp((1.7, 0, 1.55), (2.35, 0, 1.25), v), 29)


def lamp(mat, keys):
    c = next(n for n in mat.node_tree.nodes if n.type == "EMISSION").inputs[0]
    for f, on in keys:
        c.default_value = (*hexc(on), 1)
        c.keyframe_insert("default_value", frame=f)
    jumps(mat.node_tree)


lamp(place["door_light"], [(1, front.RED)] + [(t + d, c) for t in TUGS for d, c in ((2, front.OFF), (6, front.RED), (10, front.OFF), (14, front.RED))])
lamp(place["hatch_light"], [(1, front.OFF), (OPENS - 4, front.GREEN)])
for f in (28, 66, C["hatch"] + 22, C["hatch"] + 74):
    motion.blink(dad.face, f)
for f, v in ((1, 0), (54, 0), (64, 1)):
    dad.face.set(f, down=v)
jumps(cam, cam.data, dad.rig)
sounds = [("board/music/lonely", 1, .30), ("board/04a_0", 26, 1.0)] + [("fx/buzz", t + 2, .30) for t in TUGS] + [("fx/beep", OPENS - 4, .3), ("board/fx/grind", OPENS, .25, OPENS + 18)]
render(out, C["stop"], sounds, want)
