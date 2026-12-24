"""Test pictures of the cold store: blender -b --python-exit-code 1 --python sets/coldstore/views.py -- <out dir> [05c 05d 05e]"""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(FILM))
import bpy
import kit
import motion
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Vector
from sets import coldstore

out, *want = sys.argv[sys.argv.index("--") + 1:]
want = want or ["05c", "05d", "05e"]
AWAY = (0, -60, 0)


def stand(h, at, turn=0, size=1.0, aims=None):
    h.pose(1, aims if aims is not None else motion.idle(h, 1, 0), Vector())
    if h.rig.name.startswith("primm"):
        primm.coat(h, 1, 1)
    h.rig.location, h.rig.rotation_euler, h.rig.scale = at, (0, 0, turn), (size,) * 3


def shoot(name):
    kit.camera(*coldstore.SHOTS[name])
    kit.shoot(f"{out}/{name}.png")


def reach(h, *hands):
    a = motion.idle(h, 1, 0)
    for side, point in hands:
        a = motion.touch(h, 1, a, Vector(), side, point, 1)
    return a


if set(want) & {"05c", "05d"}:
    kit.stage(960, 540, bg="#0a1020", night=coldstore.NIGHT)
    place = coldstore.build()
    dad, blade, wind, pho = tiebi.build(), primm.build(), windman.build(), phoboman.build()
    if "05c" in want:
        stand(wind, AWAY), stand(blade, (-.60, -.35, 0), .1), stand(dad, (.55, -.85, 0), .25, aims=reach(dad, ("L", (.42, -.45, 1.12))))
        stand(pho, (-.55, -.65, 1.05))
        pho.rig.rotation_euler = (0, math.radians(-68), 0)                # only to see the room it takes
        shoot("05c")
    if "05d" in want:
        stand(pho, AWAY)
        place["torch"].data.energy = 0
        place["key"].rotation_euler = Vector(coldstore.SUN["05d"]).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        q = math.radians(125)
        stand(blade, (-.62, 4.15, 0), q, aims=reach(blade, ("L", (.12, -.62, 1.45)), ("R", (-.18, -.60, 1.38))))
        stand(wind, (-1.75, 4.1, 0), .15, aims=reach(wind, ("L", (.75, .15, 1.55))))
        sill = place["keyhole"].matrix_world.translation
        stand(dad, sill + Vector((0, -.03, 0)), math.pi - .5, coldstore.KEY)
        shoot("05d")
if "05e" in want:
    kit.stage(960, 540, bg="#030408", night=coldstore.DARK)
    place = coldstore.corridor()
    dad, blade, wind, pho = tiebi.build(), primm.build(), windman.build(), phoboman.build()
    t = .62
    stand(wind, (1.35, -.75, 0), t, aims=reach(wind, ("L", (.35, -.45, 1.75))))
    stand(dad, (.35, -.35, 0), t, aims=reach(dad, ("L", (.35, -.52, 1.42))))
    stand(blade, (-.65, .0, 0), t, aims=reach(blade, ("L", (.35, -.52, 1.42))))
    stand(pho, (-1.65, -.1, 0), t, aims=reach(pho, ("L", (.45, -.35, 1.05))))
    shoot("05e")
