"""Pictures of the model as drawn: blender -b --python rtv02/check.py -- <out dir>"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit
from heroes import rtv02
out = sys.argv[sys.argv.index("--") + 1]
s = kit.stage(800, 1152, bg="#c4c4c5")
lamp = kit.sun((.45, .75, -.75), 3)
h = rtv02.build()
rtv02.crisp(h, lamp)
h.pose(1, h.hang)
h.scan["point"] = 0.0
MID = 1115 / 497 - 576 / 497                       # same framing as the reference: 497 px = 1 m, floor at row 1115
views = dict(front=(0, -8, 0), side=(-8, 0, 0), back=(0, 8, 0), three=(-4.6, -6, .6))
for v, e in views.items():
    lamp.rotation_euler = (kit.Vector(-kit.Vector((e[0], e[1], 0)).normalized()) + kit.Vector((-e[1], e[0], 0)).normalized() * .6 + kit.Vector((0, 0, -.8))).to_track_quat("-Z", "Y").to_euler()
    kit.camera((e[0], e[1], MID + e[2]), (0, 0, MID), ortho=1152 / 497)
    kit.shoot(f"{out}/{v}.png")
s.render.resolution_x, s.render.resolution_y = 680, 1152
s.render.resolution_y = 460
for v, e in dict(h_front=(0, -8), h_three=(-5.66, -5.66), h_side=(-8, 0)).items():
    kit.camera((e[0], e[1], 2.0), (0, 0, 2.0), ortho=.68)
    kit.shoot(f"{out}/{v}.png")
s.render.resolution_x = s.render.resolution_y = 700
x, y, z = h.joints["hand.L"][0]
kit.camera((x - 1.2, y - 5, z), (x, y, z - .12), ortho=.5)
kit.shoot(f"{out}/hand.png")
print("HEIGHT", max(v.co.z for o, _ in h.parts for v in o.data.vertices), "LOW", min(v.co.z for o, _ in h.parts for v in o.data.vertices), "PARTS", len(h.parts))
