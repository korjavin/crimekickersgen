"""Scene 2, morning (02a): blender -b --python scenes/s02_front.py -- <out dir> [half] [first-last | frame frame ...]
Marcel goes to work; the new sign hangs over the old one. The narrator's line goes on over the kitchen (s02_kitchen)."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import kit, mocap, motion, things
from heroes import tiebi
from mathutils import Quaternion, Vector
from scene import ease, key, lerp, render, shot
from sets import front, street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(night=street.LOOK["day"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = front.build("morning")
dad = tiebi.build()
things.wear(dad, things.badge(), .085, 1.36)
cam = kit.camera((0, -9, 1.6), (0, 0, 2.4), 30)
STOP, WALK = 96, mocap.Move("104_19")
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, STOP)
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
FROM, TURN = Vector((-5.7, -5.6, 0)), math.radians(109)
r0 = WALK.at(dad, 1.3, .1)[1]
for f in frames:
    a, r = WALK.at(dad, 1.3 + f / 24, .1)
    a = motion.calm(dad, a, .15)
    up = ease(f, 26, 44) * (1 - ease(f, 66, 82))                                       # he looks up at the new sign
    a["head"] = Quaternion((0, 0, 1), .35 * up) @ Quaternion((1, 0, 0), -.32 * up) @ a["head"]
    dad.pose(f, a, r - Vector((r0.x, r0.y, 0)))
    key(dad.rig, f, location=FROM, rotation_euler=(0, 0, TURN))
    v = ease(f, 1, STOP)
    shot(cam, f, lerp((-1.0, -13.2, 1.5), (-.8, -11.9, 1.5), v), lerp((-1.0, 0, 2.45), (-.7, 0, 2.75), v), 30)
for f in (18, 60, 88):
    motion.blink(dad.face, f)
dad.face.set(1, tender=.5)
render(out, STOP, [("board/music/home", 1, .30), ("board/02a_0", 12, 1.0)], want)
