"""Primm walks, first from the side, then from behind: blender -b --python primm/walk.py -- <frames dir> [stills: 12 40 ... | check | range: 1-80]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, kit, mocap
from kit import hexc
from heroes import primm
from mathutils.bvhtree import BVHTree

out, *what = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
kit.sun((.45, .75, -.75), 3)
def plate(n, x0, x1, z0, z1, y, c, d):
    return kit.mesh(n, ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)
kit.mesh("floor", ([(-9, -9, 0), (12, -9, 0), (12, 1.3, 0), (-9, 1.3, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#a3aca4"), hexc("#6d7975")), False)
plate("wall", -9, 12, 0, 3.4, 1.3, "#d3cdb4", "#a19b88")
plate("dado", -9, 12, .14, 1.05, 1.295, "#8ba791", "#5d7568")
plate("skirting", -9, 12, 0, .14, 1.29, "#4c5650", "#363d3a")
for x in (-3.6, 2.3, 6.5):
    plate("frame", x - .56, x + .56, 0, 2.22, 1.28, "#3a403d", "#2a2e2c")
    plate("door", x - .5, x + .5, 0, 2.16, 1.27, "#b7b39c", "#8d8977")

h = primm.build()
WALK, FROM, CUT, END = mocap.Move("104_19"), .9, 66, 144
cam = kit.camera((0, -7, 1.3), (0, 0, 1), lens=42)
h.rig.location, h.rig.rotation_euler.z = (-3.4, 0, 0), math.radians(90)
print("MOVE", WALK.length)
for f in range(1, END + 1):
    aims, root = WALK.at(h, FROM + (f - 1) / 24, .12)
    h.pose(f, primm.clear(h, aims), root)
    x = -3.4 - root[1]
    if f < CUT:
        kit.aim_camera(cam, (x * .9 + .1, -4.6, 1.15), (x * .9 + .1, 0, .93))
    else:
        kit.aim_camera(cam, (x * .8 - 2.5, -3.6, 1.6), (x * .97 + .1, 0, .93))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
for c in cam.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    for p in c.keyframe_points:
        p.interpolation = "CONSTANT"
primm.coat(h, 1, END)
s.frame_start, s.frame_end = 1, END

if what[:1] == ["check"]:                                    # where do legs, hands and swords cut through the coat?
    skirt, found = bpy.data.objects["coat.skirt"], {}
    middle = [p.center.copy() for p in skirt.data.polygons]
    for f in range(1, END + 1, 3):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cloth = BVHTree.FromObject(skirt, dg)
        for n in ("trousers", "boot.L", "boot.R", "glove.L", "glove.R", "sheath", "sheath.001"):
            hit = {i for i, _ in cloth.overlap(BVHTree.FromObject(bpy.data.objects[n], dg))}
            for place in {("front" if middle[i].y < 0 else "back") + f" {round(1112 - middle[i].z * 600, -2):.0f}px" for i in hit}:
                found.setdefault((n, place), []).append(f)
    for k, v in sorted(found.items()):
        print("CUT", *k, "frames", *v)
    print("CHECKED")
elif what and "-" not in what[0]:
    for f in map(int, what):
        kit.shoot(f"{out}/still_{f:04d}.png", f)
else:
    if what:
        s.frame_start, s.frame_end = map(int, what[0].split("-"))
    s.render.filepath = out + "/f_"
    bpy.ops.render.render(animation=True)
