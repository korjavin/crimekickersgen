"""Pho-boman walks: blender -b --python phoboman/walk.py -- <frames dir> [stills: 12 40 ...]. Six seconds, two shots."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import kit, mocap, motion
from kit import hexc
from heroes import phoboman
from mathutils import Vector
out, *stills = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
kit.sun((-.4, .75, -.75), 3)


def plate(n, x0, x1, z0, z1, y, c, d):
    kit.mesh(n, ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)


kit.mesh("floor", ([(-30, -6, 0), (9, -6, 0), (9, 1.3, 0), (-30, 1.3, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8f9a92"), hexc("#5f6b68")), False)
plate("wall", -30, 9, 0, 7, 1.3, "#d3cdb4", "#a19b88")
plate("dado", -30, 9, .14, 1.05, 1.295, "#7f9c86", "#5d7568")
plate("skirting", -30, 9, 0, .14, 1.29, "#4c5650", "#363d3a")
for x in (-8.6, -5.6, -2.6, .4, 3.4):
    plate("frame", x - .56, x + .56, 0, 2.22, 1.28, "#3a403d", "#2a2e2c")
    plate("door", x - .5, x + .5, 0, 2.16, 1.27, "#b7b39c", "#8d8977")

h = phoboman.build()
MOVE, RATE, CUT, END = mocap.Move("104_19"), 1.1, 76, 144          # short legs step quicker
print("LENGTH", MOVE.length)
cam = kit.camera((0, -5, 1), (0, 0, .8), lens=42)
where, seen = [], []
for f in range(1, END + 1):
    t = 1.0 + (f - 1) / 24 * RATE
    if t > MOVE.length:
        print("OUT OF MOVE", f)
    aims, root = MOVE.at(h, t, .2)
    M = h.pose(f, aims, root)
    h.rig.location, h.rig.rotation_euler.z = (-1.2, 0, 0), math.radians(90)          # he walks along +x
    x = -1.2 - M["hips"].translation.y
    if f < CUT:
        kit.aim_camera(cam, (x * .9, -4.1, .95), (x * .9, 0, .78))
    else:
        near = kit.smoothstep((f - CUT) / 40)                      # from the whole figure to the face
        kit.aim_camera(cam, (x + 3.3 - 1.15 * near, -1.75 + .6 * near, 1.0), (x + .1, 0, .74 + .2 * near))
    for o in (h.rig, cam):
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    sole = {}
    for k in "LR":
        T = M["foot." + k] @ h.rest["foot." + k].inverted()
        sole[k] = [T @ Vector(p) for p in h.soles[k]]
    seen.append(sole)
for o in (h.rig, cam):
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"
# Feet: how deep, how high at the lowest, and how far a flat sole slips from frame to frame.
low = [min(p.z for k in "LR" for p in q[k]) for q in seen]
slip = [(b[k][0] - a[k][0]).xy.length for a, b in zip(seen, seen[1:]) for k in "LR" if all(p.z < .004 for q in (a, b) for p in q[k][:2])]
print(f"FEET lowest sole {min(low) * 1000:.1f}..{max(low) * 1000:.1f} mm, slip per frame max {max(slip, default=0) * 1000:.1f} mm, mean {sum(slip) / max(1, len(slip)) * 1000:.1f} mm over {len(slip)}")

F = h.face
F.set(1, calm=1)
F.set(92, surprised=0, happy=0)
F.set(97, surprised=1)
F.set(114, surprised=1, happy=0)
F.set(122, surprised=0, happy=1)
for f in (28, 60, 86):
    motion.blink(F, f)
for f in range(1, END + 1, 2):                                        # the broth answers the steps, a little late
    a = (f - 1) / 24 * RATE * 2 * math.pi
    F.set(f, slosh=.22 * math.sin(a * .95 - .8), swell=.18 * math.sin(a * 1.9))
s.frame_start, s.frame_end = 1, END
if stills:
    for f in map(int, stills):
        kit.shoot(f"{out}/still_{f:04d}.png", f)
else:
    s.render.filepath = out + "/f_"
    bpy.ops.render.render(animation=True)
