"""Scene 2, the flash (02f): blender -b --python scenes/s02_split.py -- <out dir> [half] [first-last | frame frame ...]
One huge black shape in the white tears down the middle; Windman and Primm walk apart."""
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, kit, mocap, motion
from heroes import primm, windman
from mathutils import Vector
from scene import ease, jumps, key, lerp, render, shot

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#fdfbf4")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
kit.sun((-.42, .72, -.75), 3)
STOP = 92
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, STOP)
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cam, a, b = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build(), primm.build()
WALK = mocap.Move("104_19")
spots = []
for f in frames:
    one = 1 - ease(f, 14, 60)                                                          # first the whole giant stands there
    apart = .32 + 1.15 * (1 - one)
    for h, side in ((a, -1), (b, 1)):
        q, r = WALK.at(h, 1.1 + f / 24 * .8, .15)
        h.pose(f, primm.clear(h, q) if h is b else q, Vector((r.x, 0, r.z)))
        key(h.rig, f, location=(side * apart, 0, 0), rotation_euler=(0, 0, side * .45))
    shot(cam, f, lerp((-.4, -6.2, 1.5), (.2, -4.5, 1.05), ease(f, 26, 84)), lerp((0, 0, 1.5), (0, 0, .95), ease(f, 26, 84)), 34)
    spots.append((f, one, a.rig.location.copy(), b.rig.location.copy(), cam.location.copy()))
primm.coat(b, frames[0], frames[-1])
two = fx.Twin(a, b)
for f, one, p, q, eye in spots:
    a.rig.location, b.rig.location, cam.location = p, q, eye
    two.at(f, one, cam)
for f, h in ((70, a), (76, b)):
    if getattr(h, "face", None):
        motion.blink(h.face, f)
jumps(cam, cam.data)
render(out, STOP, [("board/fx/split", 10, .8), ("board/02f_0", 40, 1.0)], want)
