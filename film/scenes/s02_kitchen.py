"""Scene 2, the canteen kitchen that became a factory (02b): blender -b --python scenes/s02_kitchen.py -- <out dir> [half] [first-last | frame frame ...]"""
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, kit, motion
from heroes import rtv02
from mathutils import Quaternion, Vector
from scene import ease, key, lerp, render, shot
from sets import lab

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#ecd8b4")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = lab.kitchen()
robot = rtv02.build()
body = [o for o in bpy.data.objects if o == robot.rig or o.parent == robot.rig]
kit.sun((-.55, .75, -.8), 3)
eye, aim, lens = lab.SHOTS["02b"]
cam = kit.camera(eye, aim, lens)
STOP, SPEED = 96, .42 / 24                                             # metres of belt per frame
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, STOP)
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
home = bpy.data.collections.new("riders")                              # one robot, shown on every place of the belt
for o in body:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    home.objects.link(o)
riders, pots = [], [fx.Steam(.24, .9, seed=i, count=9, name=f"pot {i}") for i in range(len(place["pots"]))]
for at in place["spots"]:
    o = bpy.data.objects.new("rider", None)
    o.instance_type, o.instance_collection = "COLLECTION", home
    bpy.context.collection.objects.link(o)
    riders.append((o, Vector(at)))
trays = [(o, o.location.copy()) for o in place["trays"]]
ribs = [(o, o.location.copy()) for o in (place["belt"] if isinstance(place["belt"], (list, tuple)) else [place["belt"]])]
bpy.context.view_layer.update()
tops = [p.matrix_world.translation + Vector((0, 0, .45)) for p in place["pots"]]
for f in frames:
    go = Vector((0, -SPEED * f + .35, 0))
    up = {**robot.hang}
    nod = .16 * ease(f, 24, 32) * (1 - ease(f, 44, 54))
    up["head"] = Quaternion((1, 0, 0), .05 + nod) @ up.get("head", Quaternion())    # all four look down at their trays together
    for side, k in ((.27, "L"), (-.27, "R")):
        up = motion.touch(robot, f, up, Vector(), k, (side, -.52, 1.02), 1)
    robot.pose(f, up, Vector())
    for o, p in riders + trays:
        key(o, f, location=p + go)
    for o, p in ribs:
        key(o, f, location=p - Vector((0, (SPEED * f) % lab.RIB, 0)))
    for c, p in zip(pots, tops):
        c.at(f, .7, p)
    shot(cam, f, lerp(eye, Vector(eye) + Vector((-.35, .5, -.12)), f / STOP), aim, lens)
render(out, STOP, [("board/music/home", 1, .30)], want)
