"""Test pictures of the laboratory: blender -b --python-exit-code 1 --python sets/lab/views.py -- <out dir> [02b 02c 02d 02e 02g 02h]"""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(FILM))
import bpy
import kit
import motion
from heroes import boss, lunchlady, phoboman, rtv02, tiebi
from mathutils import Quaternion, Vector
from sets import lab

out, *want = sys.argv[sys.argv.index("--") + 1:]
want = want or ["02b", "02c", "02d", "02e", "02g", "02h"]


def stage(**k):
    s = kit.stage(960, 540, **k)
    return s


def stand(h, at, turn=0, size=1.0, aims=None):
    h.pose(1, aims if aims is not None else motion.idle(h, 1, 0), Vector())
    h.rig.location, h.rig.rotation_euler.z, h.rig.scale = at, turn, (size,) * 3


def shoot(name, shot=None):
    kit.camera(*lab.SHOTS[shot or name])
    kit.shoot(f"{out}/{name}.png")


if "02b" in want:
    stage(bg="#ecd8b4")
    place = lab.kitchen()
    r = rtv02.build()
    old = [o for o in bpy.data.objects if o == r.rig or o.parent == r.rig]
    up = {**r.hang}
    aims = motion.touch(r, 1, motion.touch(r, 1, up, Vector(), "L", (.27, -.52, 1.02), 1), Vector(), "R", (-.27, -.52, 1.02), 1)
    r.pose(1, aims, Vector())
    home = bpy.data.collections.new("riders")                      # one robot, shown four times
    for o in old:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        home.objects.link(o)
    for at in place["spots"]:
        o = bpy.data.objects.new("rider", None)
        o.instance_type, o.instance_collection, o.location = "COLLECTION", home, at
        bpy.context.collection.objects.link(o)
    kit.sun((-.55, .75, -.8), 3)
    shoot("02b")
if set(want) & {"02c", "02d", "02e", "02h"}:
    stage(bg="#8e93ab")
    place = lab.build()
    kit.sun((.35, .75, -.75), 3)
    chief, cook, dad = boss.build(), lunchlady.build(), tiebi.build()
    away = (0, -30, 0)
    show = lambda o, on: [setattr(c, "hide_render", not on) for c in o.children_recursive]
    stand(cook, away), stand(dad, away)
    stand(chief, (-1.12, -1.0, 0), .25)
    show(place["trolley"], False)
    if "02c" in want:
        shoot("02c")
    show(place["trolley"], True)
    for o in place["broth"]:
        o.hide_render = False
    if "02d" in want:
        a = motion.touch(cook, 1, motion.idle(cook, 1, 0), Vector(), "R", (-.42, -.42, 1.5), 1)
        stand(cook, (1.95, -.55, 0), -.6, aims=a)
        shoot("02d", "02c")
    if "02e" in want:
        place["door"].rotation_euler.z = -1.6
        place["trolley"].location.y = -30
        stand(chief, away), stand(cook, (.75, -.45, 0), .5)
        a = motion.touch(dad, 1, motion.idle(dad, 1, 0), Vector(), "L", (.1, -.7, 1.45), 1)
        stand(dad, (-1.1, -.3, 0), .9, aims=a)
        shoot("02e")
    if "02h" in want:
        place["trolley"].location.y = -30
        for o in place["broth"]:
            o.hide_render = True
        place["door"].rotation_euler.z = 0
        stand(chief, (-1.35, .3, 0), .25), stand(cook, away)
        stand(dad, (.24, -3.35, 0), -.3, .14)
        spoon = lunchlady.ladle()
        spoon.location, spoon.rotation_euler = (.34, -3.18, .062), (math.radians(-90), 0, math.radians(76))
        shoot("02h")
if "02g" in want:
    stage(bg="#101018", night=lab.NIGHT)
    place = lab.build()
    for o in place["trolley"].children_recursive:
        o.hide_render = True
    f = phoboman.build()
    stand(f, (.35, -.9, 0), .1)
    lab.light("glow", (-1.6, -3.2, 1.6), (.3, -.9, .8), 260, 60)
    shoot("02g", "02c")
