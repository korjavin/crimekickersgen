"""Scene 2 after the flash (02g, 02h): blender -b --python scenes/s02_after.py -- <out dir> [half] [first-last | frame frame ...]
The soup gets up and looks at its hands; Marcel, frightened, becomes as small as a ladle."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion
from heroes import boss, lunchlady, phoboman, tiebi
from mathutils import Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import lab

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#101018", night=lab.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = lab.build()
blob, chief, dad, spoon = phoboman.build(), boss.build(), tiebi.build(), lunchlady.ladle()
cam = kit.camera(*lab.SHOTS["02c"])
near = lab.light("glow", (-1.6, -3.2, 1.6), (.3, -.9, .8), 260, 60)
low = lab.light("floor glow", (-.9, -4.3, .9), (.2, -3.2, .05), 60, 70)
C = dict(soup=1, small=100, stop=226)
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
sounds = [("board/music/powers", 1, .30), ("board/fx/bubble", 6, .7), ("board/02g_0", 34, 1.0), ("board/fx/shrink", C["small"] + 16, .7), ("board/02h_0", C["small"] + 20, 1.0)]
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)

place["trolley"].location.y -= 30
spoon.location, spoon.rotation_euler = (.34, -3.18, .062), (math.radians(-90), 0, math.radians(76))
puddle = fx.Flood((.3, .55, .002), (0, -1, 0), 2.7, 2.6, noodles=14)
smoke = [fx.Steam(.34, 1.5, life=70, count=12, seed=i, name=f"smoke {i}") for i in range(3)]
drops = [fx.Burst((.3, -.55, .5), "soup", seed=i, count=12, speed=1.5) for i in range(2)]
BLOB, SMALL = Vector((.32, -.75, 0)), .14
DAD = Vector((.24, -3.35, 0))
STAND = mocap.Move("19_08")


def blob_at(f):
    """Out of the puddle on his knees, up on his feet, then he finds his hands."""
    up = ease(f, 14, 46) * 1.0
    a = motion.idle(blob, f, f / 24, 1.2)
    r = Vector((0, .10 * (1 - up), -.30 * (1 - up) + .02 * math.sin(math.pi * ease(f, 40, 56))))
    a.update(motion.planted(blob, r, .05))
    a["chest"], a["head"] = X(.34 * (1 - up)), X(.30 * (1 - up) + .20 * ease(f, 48, 60)) @ Zt(.30 * math.sin((f - 56) * .09) * ease(f, 56, 66))
    seen = ease(f, 44, 60)
    turn = .5 + .5 * math.sin((f - 60) * .12)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(blob, k, open=.8 * seen)
        a = motion.touch(blob, f, a, r, k, (sd * .30, -.47, .30), 1 - ease(f, 26, 44), (sd * .1, -.5, -.6), (sd, .3, .2))
        a = motion.touch(blob, f, a, r, k, (sd * .42, -.44, .90 + .03 * math.sin(f * .16 + sd)), seen, (sd * .12, -.3, 1), (sd * .8, .2, -1), palm=(-sd * (.5 * turn), 1 - turn * .6, .1))
    return a, r


def dad_at(f):
    t = f - C["small"]
    a, r = STAND.at(dad, .4 + t / 24, .02)
    a = motion.calm(dad, a, 1)
    fear = ease(t, 4, 14)
    look = math.sin(max(t - 40, 0) * .085)
    a["head"] = Zt(.75 * look) @ X(-.25 * ease(t, 34, 48))
    a["chest"] = X(-.14 * fear)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(dad, k, open=fear)
        a = motion.touch(dad, f, a, r, k, (sd * .30, r.y - .32, 1.32 + .04 * sd + .012 * math.sin(f * 1.3)), fear, (sd * .15, -.25, 1), (sd * .8, .2, -1), palm=(0, -1, 0))
    return a, r


for f in frames:
    now = "soup" if f < C["small"] else "small"
    blob.pose(f, *blob_at(min(f, C["small"])))
    key(blob.rig, f, location=BLOB if now == "soup" else (0, -30, 0), rotation_euler=(0, 0, .12))
    chief.pose(f, motion.idle(chief, f, f / 24), Vector())
    key(chief.rig, f, location=(0, -30, 0) if now == "soup" else (-1.35, .3, 0), rotation_euler=(0, 0, .5))
    dad.pose(f, *dad_at(f))
    t = f - C["small"]
    k = 1 - (1 - SMALL) * ease(t, 16, 30) + .05 * math.sin(math.pi * ease(t, 28, 40)) * .5
    key(dad.rig, f, location=(0, -30, 0) if now == "soup" else DAD, rotation_euler=(0, 0, -.3), scale=(k,) * 3)
    key(spoon, f, location=(.34, -30 if now == "soup" else -3.18, .062))
    puddle.at(f, 1 if now == "soup" else 0, .035)
    for i, c in enumerate(smoke):
        c.at(f, .8 if now == "soup" else .5, ((1.5, .75, 1.75), (0, 1.0, 2.0), (-1.4, 1.6, .2))[i])
    for i, d in enumerate(drops):
        d.at(f, min(max((f - (16, 34)[i]) / 19, 0), 1), cam)
    key(near.data, f, energy=260 if now == "soup" else 90)
    if now == "soup":
        v = ease(f, 1, 90)
        shot(cam, f, lerp((-.25, -3.9, 1.15), (.05, -3.0, 1.18), v), lerp((.25, 0, .85), (.30, 0, 1.0), v), 31)
    else:
        v = ease(t, 20, 110)
        shot(cam, f, lerp((0, -4.55, .13), (.06, -4.25, .13), v), lerp((0, 0, .66), (.05, 0, .55), v), 26)

for f, b in ((37, blob), (78, blob), (C["small"] + 50, dad), (C["small"] + 92, dad)):
    motion.blink(b.face, f)
for f, v in ((1, 0), (46, 0), (58, 1), (C["small"], 1)):
    blob.face.set(f, surprised=v)
dad.face.set(1, scared=1)
jumps(cam, cam.data, dad.rig, blob.rig, chief.rig, spoon, near.data)
render(out, C["stop"], sounds, want)
