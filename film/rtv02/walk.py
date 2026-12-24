"""Walk clip: blender -b --python rtv02/walk.py -- <frames dir> [stills: 12 40 ...]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import kit, mocap
from kit import hexc
from heroes import rtv02
args = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(bg="#5f6b66")
lamp = kit.sun((.45, .75, -.75), 3)


def sheet(n, pts, c, d):
    return kit.mesh(n, (pts, [(0, 1, 2, 3)]), kit.toon(n, hexc(c), hexc(d)), False)


def wall(n, x0, x1, z0, z1, y, c, d):
    return sheet(n, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, d)


WALL, LOW, SKIRT = ("#d3cdb4", "#a19b88"), ("#7f9c86", "#5d7568"), ("#4c5650", "#363d3a")
sheet("floor", [(-12, -6, 0), (12, -6, 0), (12, 1.5, 0), (-12, 1.5, 0)], "#8f9a92", "#5f6b68")
wall("wall", -12, 12, 0, 3.4, 1.5, *WALL)
wall("dado", -12, 12, .14, 1.05, 1.495, *LOW)
wall("skirting", -12, 12, 0, .14, 1.49, *SKIRT)
for x in (-6.6, -2.6, 1.4, 5.4):
    wall("frame", x - .56, x + .56, 0, 2.22, 1.48, "#3a403d", "#2a2e2c")
    wall("door", x - .5, x + .5, 0, 2.16, 1.47, "#b7b39c", "#8d8977")
    wall("window", x - .2, x + .2, 1.35, 1.95, 1.46, "#2b3f49", "#1e2c34")
far = [sheet("end" + str(i), [(-9 + i * .01, -6, z0), (-9 + i * .01, 1.5, z0), (-9 + i * .01, 1.5, z1), (-9 + i * .01, -6, z1)], *c)
       for i, (z0, z1, c) in enumerate(((0, 3.4, WALL), (.14, 1.05, LOW), (0, .14, SKIRT)))]
near = wall("near", -12, 12, 0, 3.4, -1.7, *WALL), wall("near.low", -12, 12, .14, 1.05, -1.695, *LOW)
top = sheet("ceiling", [(-12, -6, 3.4), (12, -6, 3.4), (12, 1.5, 3.4), (-12, 1.5, 3.4)], "#b9bdb4", "#969c94")
for o in (*far, *near, top):
    o.visible_shadow = False

h = rtv02.build()
rtv02.crisp(h, lamp)
G = rtv02.Gait(h, mocap.Move("104_19"))
FROM, SLOW, CUT, END = 1.95, .62, 63, 124          # recorded second to start at, speed, first frame of shot 2, last frame
cam = kit.camera((0, -7, 1.3), (0, 0, 1), lens=38)
h.rig.rotation_euler.z = math.radians(90)          # heads along +X
for f in range(1, END + 1):
    aims, root = G.at(FROM + f / 24 * SLOW)
    h.pose(f, aims, root)
    x = -root.y
    if f < CUT:                                    # from the side
        kit.aim_camera(cam, (x + .25, -5.2, 1.05), (x + .25, 0, 1.12))
    else:                                          # from the front, near the floor; it comes at us
        kit.aim_camera(cam, (7.5, -.85, .30), (x + .2, .02, .98))
    cam.data.lens = 38 if f < CUT else 27
    cam.data.keyframe_insert("lens", frame=f)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    rtv02.scan(h, f, spot=.72 * math.sin(f / 24 * 2 * math.pi / 2.6), glow=1, point=1)
    for o in near:
        o.hide_render = f < CUT
        o.keyframe_insert("hide_render", frame=f)
for d in (cam, cam.data):
    for c in d.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"
s.frame_start, s.frame_end = 1, END
if args[1:]:
    for f in map(int, args[1:]):
        kit.shoot(f"{args[0]}/still_{f:04d}.png", f)
else:
    s.render.filepath = args[0] + "/f_"
    bpy.ops.render.render(animation=True)
