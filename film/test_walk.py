"""Walk test: blender -b --python test_walk.py -- <frames dir> <line.json> [stills: 12 40 ... | range: 1-80]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, mocap, motion
from kit import hexc
from heroes import tiebi
args = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
kit.sun((.45, .75, -.75), 3)
box = lambda n, x0, x1, y0, y1, z0, z1, c, d: kit.mesh(n, kit.stack([(z0, (x0 + x1) / 2, (x1 - x0) / 2, y0, y1), (z1, (x0 + x1) / 2, (x1 - x0) / 2, y0, y1)], n=2, m=4, power=2), kit.toon(n, hexc(c), hexc(d)), False)
def plate(n, x0, x1, z0, z1, y, c, d):
    return kit.mesh(n, ([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)
kit.mesh("floor", ([(-9, -6, 0), (9, -6, 0), (9, 1.3, 0), (-9, 1.3, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8f9a92"), hexc("#5f6b68")), False)
plate("wall", -9, 9, 0, 3.4, 1.3, "#d3cdb4", "#a19b88")
plate("dado", -9, 9, .14, 1.05, 1.295, "#7f9c86", "#5d7568")
plate("skirting", -9, 9, 0, .14, 1.29, "#4c5650", "#363d3a")
for x in (-3.6, 2.3):
    plate("frame", x - .56, x + .56, 0, 2.22, 1.28, "#3a403d", "#2a2e2c")
    plate("door", x - .5, x + .5, 0, 2.16, 1.27, "#b7b39c", "#8d8977")
    plate("window", x - .2, x + .2, 1.35, 1.95, 1.26, "#2b3f49", "#1e2c34")

h = tiebi.build()
WALK, TALK = mocap.Move("104_19"), mocap.Move("19_08")
FROM, CUT, TALK_FROM = .6, 158, .3     # seconds, frame of the cut, seconds
line = json.load(open(args[1]))["letters"]
SAY = CUT + 12
END = SAY + int(line[-1][2] * 24) + 16

# Shot 1: he walks in and stops. Shot 2: close on him, speaking with his hands.
cam = kit.camera((0, -7, 1.3), (0, 0, 1), lens=42)
for f in range(1, END + 1):
    wide = f < CUT
    aims, root = WALK.at(h, FROM + f / 24, .2) if wide else TALK.at(h, TALK_FROM + (f - CUT) / 24, .22)
    if not wide:
        aims = motion.calm(h, aims, .35)
    h.pose(f, aims, root)
    h.rig.location = (-3.4, 0, 0) if wide else (.6, 0, 0)
    h.rig.rotation_euler.z = math.radians(90 if wide else 14)
    if wide:
        x = -3.4 - root[1]
        kit.aim_camera(cam, (x * .85 + .35, -5.0, 1.25), (x * .85 + .35, 0, 1.0))
    else:
        kit.aim_camera(cam, (.25, -2.5 + .15 * (f - CUT) / 60, 1.5), (.75, 0, 1.42))
    for o in (h.rig, cam):
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
for o in (h.rig, cam):                            # a cut is a jump, not a glide
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"
for f in (30, 96, SAY + 26, END - 8):
    motion.blink(h.face, f)
for f, up in ((1, 0), (SAY - 4, 0), (SAY + 3, 1), (END - 14, 1), (END - 6, 0)):
    h.face.set(f, up=up)
motion.speak(h.face, line, SAY)
s.frame_start, s.frame_end = 1, END
print("CLIP", END, "SAY", SAY)
if args[2:] and "-" in args[2]:
    s.frame_start, s.frame_end = map(int, args[2].split("-"))
    s.frame_end = min(s.frame_end, END)
    s.render.filepath = args[0] + "/f_"
    import bpy
    bpy.ops.render.render(animation=True)
elif args[2:]:
    for f in map(int, args[2:]):
        kit.shoot(f"{args[0]}/still_{f:04d}.png", f)
else:
    s.render.filepath = args[0] + "/f_"
    import bpy
    bpy.ops.render.render(animation=True)
