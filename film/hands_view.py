"""Close pictures of a hand with every prop and shape: blender -b --python hands_view.py -- <hero> <out dir> [plain]. Prints how deep the fingers are in the prop (mm).
plain: the fixed shapes of things.WAYS, without hands.grip."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hands, kit, things

name, out, *rest = sys.argv[sys.argv.index("--") + 1:]
TRY = {"torch": (lambda: things.flashlight(False), "torch"), "spoon": (things.spoon, "fist"), "badge": (things.badge, "card"), "clipboard": (things.clipboard, "card"), "bowl": (things.bowl, "palm")}
kit.stage(640, 640)
sun = kit.sun((.3, .9, -.5), 3)
h = importlib.import_module("heroes." + name).build()
o, w, m, d, size, _ = h.grids["R"]
mid = o + w * .10 * size
cam = kit.camera((0, -6, 1), mid, ortho=.36 * size)
VIEWS = {"palm": d, "back": -d, "thumb": m}
for n, (made, way) in TRY.items():
    t = things.give(h, made(), "R", way, **({"close": False} if "plain" in rest else {}))
    h.pose(1, {})
    print("HAND", name, n, hands.depth(h, "R", t))
    for v, eye in VIEWS.items():
        kit.aim_camera(cam, mid + (eye + w * .35).normalized() * 5, mid)
        sun.rotation_euler = (-(eye + w * .5 + m * .5)).to_track_quat("-Z", "Y").to_euler()
        for o in h.rig.children:                                        # only the arm: nothing of the body may stand in the way
            if o.type == "MESH" and not any(g.name in ("fore.R", "hand.R", "thumb0.R") for g in o.vertex_groups) and o.parent_type != "BONE":
                o.hide_render = True
        kit.shoot(f"{out}/{n}_{v}.png")
    for x in [t, *t.children_recursive]:
        bpy.data.objects.remove(x)
