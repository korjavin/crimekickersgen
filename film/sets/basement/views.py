"""Test pictures of the basement: blender -b --python-exit-code 1 --python sets/basement/views.py -- <out dir> [09b 09c 10a 10b 10c 10d 10e 10f]"""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(FILM))
import bpy
import kit
import motion
from heroes import phoboman, primm, tiebi, windman
from mathutils import Quaternion, Vector
from sets import basement

out, *want = sys.argv[sys.argv.index("--") + 1:]
want = want or ["09b", "09c", "10a", "10b", "10c", "10d", "10e", "10f"]
AWAY = (0, -60, 0)


def stand(h, at, turn=0, size=1.0, aims=None):
    h.pose(1, aims if aims is not None else motion.idle(h, 1, 0), Vector())
    if h.rig.name.startswith("primm"):
        primm.coat(h, 1, 1)
    h.rig.location, h.rig.rotation_euler.z, h.rig.scale = at, turn, (size,) * 3


def shoot(name, shot=None):
    kit.camera(*basement.SHOTS[shot or name])
    kit.shoot(f"{out}/{name}.png")


if set(want) & {"09b", "09c"}:
    kit.stage(960, 540, bg="#0c0c14", night=basement.NIGHT)
    place, dad = basement.stairs(), tiebi.build()
    if "09b" in want:
        a = motion.idle(dad, 1, 0)
        a["thigh.L"], a["shin.L"], a["thigh.R"], a["shin.R"] = (.06, -.45, -1), (.03, .10, -1), (-.04, .0, -1), (-.03, .35, -1)
        stand(dad, basement.step(3) + Vector((0, 0, .02)), aims=a)
        shoot("09b")
    if "09c" in want:
        place["key"].data.energy, place["below"].data.energy = 4, 0
        stand(dad, (2.55, -1.0, 0), math.radians(105))
        shoot("09c")
if [w for w in want if w[:2] == "10"]:
    kit.stage(960, 540, bg="#0c0c14", night=basement.NIGHT)
    place = basement.build()
    dad, blade = tiebi.build(), primm.build()
    wind = windman.build() if set(want) & {"10d", "10e", "10f"} else None
    pho = phoboman.build() if wind else None
    for h in (wind, pho):
        if h:
            stand(h, AWAY)
    bpy.context.view_layer.update()
    cell, turn = place["inside"].matrix_world.translation, place["inside"].matrix_world.to_euler().z
    a = motion.touch(blade, 1, motion.idle(blade, 1, 0), Vector(), "L", (.42, -.42, 1.35), 1, (0, 0, 1), palm=(0, -1, 0))
    stand(blade, cell, turn, aims=a)
    stand(dad, (.35, -.55, 0), math.pi - .35)
    if "10a" in want:
        shoot("10a")
    place["deal"].hide_render = True
    if "10b" in want:
        bpy.context.view_layer.update()
        spot = place["slot"].matrix_world.translation
        at = Vector((1.62, .55, 0))
        q = math.pi - .3
        goal = Quaternion((0, 0, 1), -q) @ (spot - at)
        stand(dad, at, q, aims=motion.touch(dad, 1, motion.idle(dad, 1, 0), Vector(), "R", goal, 1))
        shoot("10b", "10a")
    if "10c" in want:
        place["door"].rotation_euler.z = -1.25
        stand(dad, (1.2, -.1, 0), -1.4, 1.9)
        shoot("10c")
        place["door"].rotation_euler.z = 0
    if "10e" in want:
        for o in place["soup"]:
            o.hide_render = False
        stand(pho, (-1.75, -.9, 0)), stand(wind, (-.65, -.5, 0)), stand(blade, (.55, -.5, 0)), stand(dad, (2.0, -.3, 0))
        shoot("10e", "10a")
        for o in place["soup"]:
            o.hide_render = True
    if "10f" in want:
        place["inner"].data.energy = 0
        for h, x in ((wind, -.55), (blade, .75)):
            stand(h, (x, -1.9, .16), 0)
            h.rig.rotation_euler = (-math.pi / 2, 0, 0)
        stand(pho, AWAY), stand(dad, AWAY)
        shoot("10f")
    if "10d" in want:
        place["inner"].data.energy = basement.INNER_POWER
        for h in (wind, blade):
            h.rig.rotation_euler = (0, 0, 0)
        stand(dad, AWAY), stand(blade, AWAY)
        stand(wind, (.62, -6.2, 0), math.pi), stand(pho, (-.55, -6.1, 0), math.pi)
        place["key"].rotation_euler = Vector(basement.SUN["10d"]).to_track_quat("-Z", "Y").to_euler()
        place["door_light"].data.energy = basement.DOOR_POWER
        shoot("10d")
