"""Windman's walk: walk.py -- <frames dir> [stills...]  Side view, then front three-quarter."""
import math, os, sys
F = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, F)
import bpy, kit, mocap
from kit import hexc
from heroes import windman
args = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
kit.sun((-.42, .72, -.75), 3)
def plate(n, x0, x1, z0, z1, y, c, d):
    return kit.mesh(n, ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)
kit.mesh("floor", ([(-16, -6, 0), (16, -6, 0), (16, 1.3, 0), (-16, 1.3, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8f9a92"), hexc("#5f6b68")), False)
plate("wall", -16, 16, 0, 3.4, 1.3, "#d3cdb4", "#a19b88")
plate("dado", -16, 16, .14, 1.05, 1.295, "#7f9c86", "#5d7568")
plate("skirting", -16, 16, 0, .14, 1.29, "#4c5650", "#363d3a")
for x in (-9.5, -3.6, 2.3):
    plate("frame", x - .56, x + .56, 0, 2.22, 1.28, "#3a403d", "#2a2e2c")
    plate("door", x - .5, x + .5, 0, 2.16, 1.27, "#b7b39c", "#8d8977")
    plate("window", x - .2, x + .2, 1.35, 1.95, 1.26, "#2b3f49", "#1e2c34")
h = windman.build()
spin = windman.hold(h)
M = mocap.Move("104_19")
print("LENGTH", M.length)
END, CUT, FROM = 144, 73, 1.75                      # both views use the steady stretch of the walk, before he slows down
cam = kit.camera((0, -7, 1.3), (0, 0, 1), lens=42)
for f in range(1, END + 1):
    aims, root = M.at(h, FROM + (f - 1) % (CUT - 1) / 24, .2)
    h.pose(f, windman.carry(h, aims), root)
    h.rig.location, h.rig.rotation_euler.z = (-3.4, 0, 0), math.radians(90)
    x = -3.4 - root[1]
    if f == 1 or f == CUT: x0 = x
    if f < CUT:
        cx = x0 + (x - x0) * .92 + .1
        kit.aim_camera(cam, (cx, -5.0, 1.2), (cx, 0, .98))
    else:
        cx = x0 + (x - x0) * .95 + .1
        cam.data.lens = 42
        kit.aim_camera(cam, (cx + 3.1, -3.5, 1.45), (cx, 0, 1.0))
    spin.rotation_euler.y = math.radians(23 * f)
    for o in (h.rig, cam, spin):
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
for o in (h.rig, cam):
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"
s.frame_start, s.frame_end = 1, END
if args[1:]:
    for f in map(int, args[1:]):
        kit.shoot(f"{args[0]}/still_{f:04d}.png", f)
else:
    s.render.filepath = args[0] + "/f_"
    bpy.ops.render.render(animation=True)
