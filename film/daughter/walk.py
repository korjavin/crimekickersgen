"""The daughter walks, from the side, then three-quarter front: blender -b --python daughter/walk.py -- <frames dir> [stills: 12 40 ...]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, kit, mocap, motion
from kit import hexc
from heroes import daughter

out, *stills = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
kit.sun((-.42, .72, -.75), 3)
def plate(n, x0, x1, z0, z1, y, c, d):
    return kit.mesh(n, ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)
kit.mesh("floor", ([(-16, -6, 0), (16, -6, 0), (16, 1.1, 0), (-16, 1.1, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8f9a92"), hexc("#5f6b68")), False)
plate("wall", -16, 16, 0, 3.4, 1.1, "#d3cdb4", "#a19b88")
plate("dado", -16, 16, .14, 1.05, 1.095, "#7f9c86", "#5d7568")
plate("skirting", -16, 16, 0, .14, 1.09, "#4c5650", "#363d3a")
for x in (-9.5, -3.6, 2.3):
    plate("frame", x - .56, x + .56, 0, 2.22, 1.08, "#3a403d", "#2a2e2c")
    plate("door", x - .5, x + .5, 0, 2.16, 1.07, "#b7b39c", "#8d8977")

h = daughter.build()
WALK, FROM, CUT, END = mocap.Move("104_19"), 1.6, 73, 144      # both views use the steady stretch
cam = kit.camera((0, -7, 1), (0, 0, 1), lens=42)
h.rig.location, h.rig.rotation_euler.z = (-3.0, 0, 0), math.radians(90)
for f in range(1, END + 1):
    aims, root = WALK.at(h, FROM + (f - 1) % (CUT - 1) / 24, .2)
    if f == CUT:
        h.flow.clear()                                         # the skirt starts afresh after the cut
    h.pose(f, aims, root)
    x = -3.0 - root[1]
    if f in (1, CUT):
        x0 = x
    cx = x0 + (x - x0) * .94 + .06
    if f < CUT:
        kit.aim_camera(cam, (cx, -3.7, .70), (cx, 0, .66))
    else:
        kit.aim_camera(cam, (cx + 2.2, -2.5, 1.0), (cx, 0, .67))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
h.face.set(1, happy=.6)
for f in (30, 100):
    motion.blink(h.face, f)
for o in (h.rig, cam):
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"
s.frame_start, s.frame_end = 1, END
if stills:
    for f in map(int, stills):
        kit.shoot(f"{out}/still_{f:04d}.png", f)
else:
    s.render.filepath = out + "/f_"
    bpy.ops.render.render(animation=True)
