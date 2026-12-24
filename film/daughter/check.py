"""Pictures of the daughter for comparing: blender -b --python daughter/check.py -- <out dir> [body] [heads] [size] [cuts]

body: the three views of daughter/c.png at its scale, and three-quarter. heads: close-ups, moods, the family sign.
size: next to Tiebi. cuts: where hands, legs and tights come through the clothes in the recorded moves."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, kit, mocap, motion
from heroes import daughter
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

out, *what = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(880, 1152, bg="#c3c3c3")
lamp = kit.sun((-.35, .8, -.55), 3)
h = daughter.build()


def shoot(name, eye, at, ortho, w, hgt, frame=None):
    s.render.resolution_x, s.render.resolution_y = w, hgt
    eye, at = Vector(eye), Vector(at)
    ahead = (at - eye).normalized()                      # the light comes over the left shoulder of whoever looks, as on the reference
    lamp.rotation_euler = (ahead * .8 + ahead.cross(Vector((0, 0, 1))) * .30 + Vector((0, 0, -.5))).to_track_quat("-Z", "Y").to_euler()
    kit.camera(eye, at, ortho=ortho).data.clip_end = 20      # with the default 1000 m Eevee gives an ortho camera coarse, blocky shadows
    kit.shoot(f"{out}/{name}.png", frame)


stand = lambda t=2.0: mocap.Move("19_08").at(h, t)
mid = (1094 - 576) / 820
if "body" in what:
    for n, eye in dict(front=(0, -6, mid), side=(6, 0, mid), back=(0, 6, mid), three=(3.6, -4.8, mid + .5)).items():
        shoot("m_" + n, eye, (0, 0, mid), 1152 / 820, 880, 1152)
    h.pose(1, {})
    h.pose(500, *stand())
    shoot("m_stand", (3.6, -4.8, mid + .5), (0, 0, mid), 1152 / 820, 880, 1152, 500)
    s.frame_set(1)
if "heads" in what:
    mid = (1094 - 188) / 820
    views = dict(front=(0, -6, mid), three=(3.6, -4.8, mid + .4), side=(6, 0, mid), right=(-3.6, -4.8, mid + .4), back=(0, 6, mid))
    for n, eye in views.items():
        shoot("h_" + n, eye, (0, .02, mid), .36, 800, 800)
    for i, mood in enumerate(("happy", "worried", "amazed", "laughing")):
        f = 10 * (i + 1)
        for m in ("happy", "worried", "amazed", "laughing"):
            h.face.set(f, **{m: float(m == mood)})
        shoot("h_" + mood, (1.6, -5.8, mid + .2), (0, .02, mid), .36, 800, 800, f)
    for f, k in ((60, dict(blink=1)), (70, dict(blink=0, a=1)), (80, dict(a=0, e=1)), (90, dict(e=0, o=1)), (100, dict(o=0, left=1)), (110, dict(left=0, happy=.7))):
        h.face.set(f, laughing=0, happy=0) if "happy" not in k else h.face.set(f, laughing=0)
        h.face.set(f, **k)
        shoot("h_" + "".join(k)[-5:] + str(f), (0, -6, mid), (0, .02, mid), .36, 800, 800, f)
    h.pose(105, {})
    aims, root = motion.idle(h, 110, 0), (0, 0, 0)
    aims["head"] = Quaternion((0, 1, 0), math.radians(5))
    h.pose(110, daughter.sign(h, 110, aims, root), root)
    shoot("h_sign", (-1.8, -5.6, mid + .2), (-.03, 0, 1.02), .62, 800, 800, 110)
    shoot("h_sign2", (1.8, -5.6, mid + .2), (-.03, 0, 1.02), .62, 800, 800, 110)
    h.pose(200, {})
    h.face.set(190, happy=0)
    motion.speak(h.face, [["p", 0, .15], ["a", .15, .4], ["p", .4, .5], ["a", .5, .8], ["o", .8, 1.1]], 200)
    motion.blink(h.face, 212)
    for f in (206, 212, 215, 222, 230):
        shoot(f"s_{f}", (1.6, -5.8, mid + .2), (0, .02, mid), .36, 500, 500, f)
if "size" in what:
    from heroes import tiebi
    t = tiebi.build()
    t.rig.location.x = -.75
    shoot("size", (0, -6, .95), (-.4, 0, .95), 2.2, 1000, 1000)
if "cuts" in what:
    M, f, floor = {}, 0, []
    for move, first, last in (("104_19", 1.3, 5.6), ("19_08", 0, 12)):
        rec = mocap.Move(move)
        n = int((min(last, rec.length) - first) * 24)
        for i in range(n):
            f += 1
            h.pose(f, *rec.at(h, first + i / 24, .1))
            if i % 4:
                continue
            s.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            tree = lambda n_: BVHTree.FromObject(bpy.data.objects[n_], dg)
            low = min((bpy.data.objects['sole.' + k].evaluated_get(dg).matrix_world @ v.co).z for k in 'LR' for v in bpy.data.objects['sole.' + k].evaluated_get(dg).data.vertices)
            floor.append(round(low * 1000))
            for a, b in (("skirt", "tights"), *((c, d + k) for c in ("skirt", "hem") for d in ("arm.", "cuff.", "finger0.", "finger3.", "thumb.") for k in "LR")):
                shown = bpy.data.objects[a].data
                k = len({i for i, _ in tree(a).overlap(tree(b)) if a != "skirt" or shown.polygons[i].center.z < .555})      # higher up the sweater hides it
                if k:
                    M.setdefault((move, a, b), []).append((f, k))
    for k, v in M.items():
        print("CUT", *k, v)
    print("CHECKED", f, "frames; lowest sole, mm:", min(floor), "to", max(floor))
