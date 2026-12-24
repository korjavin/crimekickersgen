"""Scene 4, the end (04h): blender -b --python scenes/s04_robot.py -- <out dir> [half] [first-last | frame frame ...]
The signal comes down between the roofs into the head of a robot; it wakes, turns and sets off. Pictures from above, then close."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import kit, mocap, motion
from heroes import rtv02
from mathutils import Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import street
from spark import Spark

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
lamp, sky, dark = street.LOOK["night"]
street.LOOK["night"] = (lamp, tuple(c * k for c, k in zip(sky, (.62, .62, .70, 1, 1, 1))), dark)      # darker than in the walks: the signal must be the brightest thing
s = kit.stage(night=street.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = street.build("night")
robot = rtv02.build()
GAIT = rtv02.Gait(robot, mocap.Move("104_19"))
C = dict(dive=1, wake=64, stop=158)
HIT, GO = 50, C["wake"] + 46
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
Zt = lambda a: Quaternion((0, 0, 1), a)
AT, TURN = Vector((1.3, -13.2, 0)), math.radians(-28)
HEAD = AT + Vector((0, 0, 1.98))
cam = kit.camera((-10.9, -4.8, 15.4), HEAD, 42)
sky_ = Vector((-26, 34, 62))
spark = Spark([sky_.lerp(HEAD, t / 40) + Vector((0, 0, 5 * math.sin(math.pi * t / 40))) for t in range(41)], .020)
for f in frames:
    if f < GO:
        a, r = dict(robot.hang), Vector()
        jolt = math.exp(-max(f - HIT, 0) * .18) * (f >= HIT)
        look = ease(f, C["wake"] + 18, C["wake"] + 34)
        a["head"] = Quaternion((1, 0, 0), .22 * (1 - ease(f, HIT, HIT + 8)) + .10 * jolt) @ Zt(.62 * look)
    else:
        a, r = GAIT.at(1.2 + (f - GO) / 24 * .6)
        k = ease(f, GO, GO + 10)
        a["head"] = Zt(.62 * (1 - k))
    robot.pose(f, a, r)
    key(robot.rig, f, location=AT, rotation_euler=(0, 0, TURN + .62 * ease(f, GO - 6, GO + 12)))
    spark.at(f, ease(f, 4, HIT) if f < C["wake"] else 1, cam, tail=ease(f, HIT + 4, C["wake"] + 16), head=1 + 1.6 * math.exp(-abs(f - HIT) * .35) if f < HIT + 12 else max(0, 1 - (f - HIT - 12) / 12))
    if f < C["wake"]:
        v = ease(f, 1, HIT)
        shot(cam, f, lerp((-10.9, -4.8, 15.4), (-6.8, -7.2, 10.2), v), lerp((.4, -13, 3.0), (1.2, -13.2, 1.5), v), 40)
    else:
        v = ease(f, C["wake"], GO)
        w = ease(f, GO, C["stop"])
        shot(cam, f, lerp(lerp((-.55, -17.0, 1.35), (-.35, -16.3, 1.45), v), (-.55, -17.6, 1.2), w), lerp((1.25, -13.2, 1.62), (1.15, -13.6, 1.45), w), 38)
rtv02.scan(robot, 1, glow=0, spot=0)
for f, g in ((HIT, 0), (HIT + 2, 1), (HIT + 8, .25), (HIT + 12, 1)):
    rtv02.scan(robot, f, glow=g, spot=0)
for f, x in ((C["wake"] + 8, 0), (C["wake"] + 18, -.8), (C["wake"] + 34, .8), (GO, 0)):
    rtv02.scan(robot, f, glow=1, spot=x)
jumps(cam, cam.data)
sounds = [("board/music/lonely", 1, .30), ("board/fx/spark", 6, .7), ("board/fx/lock", HIT, .6), ("fx/beep", C["wake"] + 16, .25)]
steps(sounds, mocap.Move("104_19"), GO, C["stop"], 1.2, .6, "fx/heavy", .45)
render(out, C["stop"], sounds, want)
