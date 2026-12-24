"""Pictures of Pho-boman: blender -b --python phoboman/check.py -- <out dir> [sheet] [heads] [faces] [slosh]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit
from heroes import phoboman as pho
out, *what = sys.argv[sys.argv.index("--") + 1:]
s = kit.stage(900, 1000, bg="#c8c8c8")
hero = pho.build()


def light(d):
    import bpy
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    kit.sun(d, 3)


def view(name, eye, z, ortho, frame=None):
    kit.camera((eye[0], eye[1], z + eye[2]), (0, 0, z), lens=36 * 6 / ortho)      # not ortho: its shadow edges are staircases
    kit.shoot(f"{out}/{name}.png", frame)


if "sheet" in what:
    for n, e in dict(front=(0, -6, 0), side=(-6, 0, 0), back=(0, 6, 0), three=(-4.2, -4.2, .6)).items():
        light((-e[0] * .12 + .35, -e[1] * .12 + .2, -.7))
        view(n, e, .73, 1.55)
light((.3, .9, -.6))
s.render.resolution_y = 900
if "heads" in what:
    for n, e in dict(h_front=(0, -6, 0), h_three=(-4.2, -4.2, 0), h_side=(-6, 0, 0)).items():
        light((-e[0] * .12 + .2, -e[1] * .12 + .1, -.6))
        view(n, e, 1.08, 1.02)
light((.3, .9, -.6))
moods = [("calm", dict(calm=1)), ("surprised", dict(surprised=1)), ("afraid", dict(afraid=1)), ("angry", dict(angry=1)), ("happy", dict(happy=1)), ("sad", dict(sad=1)),
         ("blink", dict(calm=1, blink=1)), ("happyblink", dict(happy=1, blink=1)), ("half", dict(surprised=.5, happy=.5)), ("slosh", dict(calm=1, slosh=1)), ("slosh2", dict(slosh=-1, swell=.6))]
if "faces" in what:
    s.render.resolution_y = 740
    for i, (n, d) in enumerate(moods):
        hero.face.set(10 * i + 1, **{**dict.fromkeys(hero.face.KNOBS, 0), **d})
    for i, (n, d) in enumerate(moods):
        view("f_" + n, (0, -6, 0), 1.068, .72, 10 * i + 1)
