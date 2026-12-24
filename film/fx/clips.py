"""Test clips of fx.py: blender -b --python-exit-code 1 --python fx/clips.py -- <clip> <out dir> [frames of stills | first-last]"""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion
from heroes import phoboman, primm, rtv02, windman
from kit import hexc
from mathutils import Quaternion, Vector
from scene import ease, key, lerp, shot
from sets import street

clip, out, *want = sys.argv[sys.argv.index("--") + 1:]
WALK, RUN, STAND = (mocap.Move(n) for n in ("104_19", "16_35", "19_08"))
END = 60


def stage(kind=None, bg="#5f6b66", **k):
    s = kit.stage(1280, 720, bg=bg, **k)
    return street.build(kind) if kind else s


def room(brick=True):
    """A corner with a brick wall at x = 0 that runs along y; the room is at x < 0."""
    kit.sun((.35, .72, -.75), 3)
    kit.mesh("floor", ([(-9, -9, 0), (9, -9, 0), (9, 3, 0), (-9, 3, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#b98a5c"), hexc("#7d5636")), False)
    kit.mesh("back", ([(-9, 1.9, 0), (0, 1.9, 0), (0, 1.9, 4), (-9, 1.9, 4)], [(0, 1, 2, 3)]), kit.toon("back", hexc("#cfc4b4"), hexc("#9a8d86")), False)
    wall = kit.box("wall", (0, .24), (-1.1, 1.9), (0, 4), kit.toon("wall", hexc("#a5523c"), hexc("#743527")))
    joints = [fx._join([street.cube((-.004, .001), (-1.1, 1.9), (z - .006, z + .006)) for z in [i * .14 + .14 for i in range(28)]]),
              fx._join([street.cube((-.004, .001), (y - .006, y + .006), (i * .14, i * .14 + .14)) for i in range(28) for y in [-.95 + .32 * j + .16 * (i % 2) for j in range(9)]])]
    kit.mesh("joints", fx._join(joints), kit.flat("joints", hexc("#5c281d")), False).visible_shadow = False
    return wall


def walk(h, f, t, spot, turn, move=WALK, wrap=lambda h, a: a):
    a, r = move.at(h, t, .1)
    M = h.pose(f, wrap(h, a), r)
    key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
    return M


def phase_wall():
    stage()
    room()
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), primm.build()
    for f in range(1, END + 1):
        walk(h, f, .9 + f / 24, (.62, .3, 0), math.radians(-90), wrap=primm.clear)
        u = f / END
        shot(cam, f, lerp((-3.6, -3.6, 1.5), (-3.2, -3.3, 1.45), u), lerp((-.4, .4, 1.05), (-.8, .4, 1.05), u), 32)
    primm.coat(h, 1, END)
    see = fx.Phase(h, wall=((-.004, 0, 0), (-1, 0, 0)))
    for f in range(1, END + 1):
        see.at(f, 1 - ease(f, 46, 58))


def phase_night():
    kit_night = street.LOOK["night"]
    stage(night=kit_night)
    lamp = kit.sun((.5, .5, -.7), 4)
    lamp.data.color = (0, 0, 1)
    street.light("lamp", (-1.8, -.9, 3.2), 420)
    kit.mesh("floor", ([(-20, -9, 0), (9, -9, 0), (9, 30, 0), (-20, 30, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#7d8598")), False)
    kit.box("wall", (0, .24), (-3, 9), (0, 5), kit.toon("wall", hexc("#a5523c")))
    kit.mesh("joints", fx._join([street.cube((-.004, .001), (-3, 9), (z - .006, z + .006)) for z in [i * .14 + .14 for i in range(34)]]), kit.flat("joints", hexc("#5c281d")), False).visible_shadow = False
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), primm.build()
    for f in range(1, END + 1):
        walk(h, f, .9 + min(f, 44) / 24, (.5, .3, 0), math.radians(-90), wrap=primm.clear)
        shot(cam, f, (-2.7, -3.4 + .2 * f / END, 1.4), (-.75, .4, 1.0), 32)
    primm.coat(h, 1, END)
    see = fx.Phase(h, wall=((-.004, 0, 0), (-1, 0, 0)), fade=.55)
    for f in range(1, END + 1):
        see.at(f, 0, near=1)


def phase_tips():
    stage(bg="#4a3a40")
    kit.sun((.45, .75, -.6), 3)
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), primm.build()
    for f in range(1, END + 1):
        a, r = motion.idle(h, f, f / 24), Vector()
        hands.shape(h, "R", open=.8)
        a = motion.touch(h, f, a, r, "R", (-.17, -.52, 1.42), 1, (.05, -.35, 1), (-.7, .3, -1), palm=(0, 1, .3))
        a["head"] = Quaternion((0, 0, 1), -.25) @ Quaternion((1, 0, 0), .30)
        h.pose(f, a, r)
        shot(cam, f, (.12 - .1 * f / END, -1.75, 1.58), (-.06, -.1, 1.45), 42)
    primm.coat(h, 1, END)
    see = fx.Phase(h)
    for f in range(1, END + 1):
        n = fx.stutter(f, 6, 48)
        see.at(f, .0, tips=n)


def frost():
    place = stage("day")
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), phoboman.build()
    h.face.set(1, surprised=0)
    h.face.set(18, surprised=1)
    for f in range(1, END + 1):
        a, r = motion.idle(h, f, min(f, 40) / 24), Vector()
        a = motion.touch(h, f, a, r, "L", (.52, -.42, .86), 1, (.5, -.8, -.5), (.4, .5, -1), palm=(0, 0, -1))
        a["thigh.R"], a["shin.R"] = (-.1, .35, -1), (-.05, .7, -.8)
        h.pose(f, a, r)
        key(h.rig, f, location=(-6.9, 4.1, street.PAVE), rotation_euler=(0, 0, math.radians(18)))
        shot(cam, f, lerp((-7.5, .75, 1.35), (-7.2, 1.0, 1.3), f / END), (-6.75, 4.1, .98), 34)
    ice = fx.Frost(h, "L", frame=44)
    for f in range(1, END + 1):
        ice.at(f, ease(f, 8, 50))


def frost_night():
    stage("night", night=street.LOOK["night"])
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), phoboman.build()
    for f in range(1, END + 1):
        walk(h, f, 1.2, (-6.4, 3.4, street.PAVE), math.radians(10 + f))
        shot(cam, f, (-7.0, .2, 1.3), (-6.3, 3.3, .95), 34)
    ice = fx.Frost(h, "R", frame=1)
    for f in range(1, END + 1):
        ice.at(f, .55 + .45 * ease(f, 1, 30))


def steam():
    """A manhole, a hot walker, and a cloud that hides Windman and lets him go."""
    place = stage("day")
    cam, w, p = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build(), phoboman.build()
    hole = place["manhole"]
    jet = fx.Steam(size=.62, reach=2.2, life=34, count=20, seed=1)
    hot = fx.Steam(size=.17, reach=.55, life=22, count=9, seed=2)
    big = fx.Cloud(hole + Vector((-.95, -.5, 1.0)), (.85, .55, 1.0), .72)
    for f in range(1, END + 1):
        a, r = STAND.at(w, 1 + f / 24)
        w.pose(f, a, r)
        key(w.rig, f, location=hole + Vector((-.95, -.3, -.03)), rotation_euler=(0, 0, .2))
        M = walk(p, f, 1 + f / 24, (-.4, 3.2, 0), math.radians(-12))
        head = p.rig.matrix_basis @ (M["head"].translation + Vector((0, 0, .62)))
        shot(cam, f, lerp((-2.0, -3.4, 1.7), (-1.6, -3.2, 1.6), f / END), (-1.4, 4, 1.25), 34)
        jet.at(f, ease(f, 1, 8) * (1 - .6 * ease(f, 40, 58)), hole, (.25, 0, 1))
        hot.at(f, .9, head)
        big.at(f, ease(f, 4, 26) * (1 - ease(f, 38, 58)))


def wind():
    place = stage("day")
    cam, w = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build()
    spin = windman.hold(w)
    ring = fx.Wind(fx.around((0, 0, 0), .85, .3, 2.1, 9, .9, seed=4), width=.03, speed=.8, long=.8)
    past = fx.Wind(fx.around(place["lamp"].location, .55, .8, 3.2, 5, 1.1, seed=2) + fx.stream([(-3.4, -2, 1.2), (-3, 4, 1.1), (-3.6, 10, 1.6), (-3.2, 20, 1.3)], 4, .5, 1)
                   + fx.stream([(1.0, -1, 1.0), (1.4, 3.5, 1.1), (2.6, 5.6, 1.65), (2.4, 9, 1.1), (1.2, 16, 1.3)], 5, .3, 2), width=.035)
    for f in range(1, END + 1):
        a, r = RUN.on(w, .3 + f / 24, .1)
        w.pose(f, windman.carry(w, a), r)
        key(w.rig, f, location=(-1.2, 6.5, 0), rotation_euler=(0, 0, 0))
        key(spin, f, rotation_euler=(0, math.radians(31 * f), 0))
        at = Vector((-1.2 + r.x, 6.5 + r.y, 0))
        ring.root.location = at
        ring.root.keyframe_insert("location", frame=f)
        shot(cam, f, (-1.9, at.y - 4.7, 1.2), (-1.0, at.y, 1.15), 28)
        ring.at(f, ease(f, 1, 10))
        past.at(f, ease(f, 1, 10))


def storm():
    stage("steep", night=street.LOOK["steep"])
    cam, w = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build()
    spin = windman.hold(w)
    for f in range(1, END + 1):
        a, r = motion.idle(w, f, f / 24), Vector((0, 0, -.03))
        a["thigh.L"], a["thigh.R"], a["shin.R"] = (.25, -.35, -1), (-.25, .25, -1), (-.15, .5, -1)
        w.pose(f, windman.carry(w, a), r)
        key(w.rig, f, location=(-1.9, -1.2, 0), rotation_euler=(0, 0, math.radians(90)))
        key(spin, f, rotation_euler=(0, math.radians(37 * f), 0))
        shot(cam, f, lerp((.2, -6.6, 1.5), (.6, -6.4, 1.5), f / END), (.5, -1, 1.25), 28)
    bpy.context.scene.frame_set(20)
    gale = fx.Wind(fx.storm(spin.matrix_world.translation + Vector((.1, 0, 0)), (3.6, -.6, 1.4), 1.15, 26), width=.05, speed=1.5, long=.6)
    for f in range(1, END + 1):
        gale.at(f, ease(f, 6, 16) * (1 - ease(f, 50, 60)))


def sight():
    place = stage("day")
    cam, w = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build()
    spin = windman.hold(w)
    hole = Vector((.35, 5.6, .03))
    ring = fx.Wind(fx.around((0, 0, 0), .8, .3, 2.1, 5, .8, seed=4) + fx.around((-3.5, 1.5, 0), .7, .5, 3, 4, 1, seed=9), width=.026, speed=.8)
    jet = fx.Steam(size=1.0, reach=3.4, life=40, count=30, spread=.2, seed=3)
    see = fx.Sight(keep=[w])
    for f in range(1, 73):
        t = f if f < 50 else 50 + (f - 50) * .1
        a, r = WALK.at(w, 1.2 + t / 24, .2)
        w.pose(f, windman.carry(w, a), r)
        key(w.rig, f, location=(-1.2, 7.2, 0), rotation_euler=(0, 0, 0))
        key(spin, f, rotation_euler=(0, math.radians(31 * f), 0))
        at = Vector((-1.2, 7.2 + r.y, 0))
        ring.root.location = at
        ring.root.keyframe_insert("location", frame=f)
        shot(cam, f, (-1.6, at.y - 4.6, 1.3), (-.8, at.y, 1.2), 28)
        ring.at(f, ease(f, 8, 20))
        jet.at(f, ease(f, 34, 48), hole, (.12, -.1, 1))
        see.at(f, ease(f, 1, 9), reach=60 * ease(f, 4, 34) ** 2, centre=at + Vector((0, 0, 1)), wipe=9 * ease(f, 40, 72), steam=hole + Vector((.3, 0, 1)))


def twin(light=False):
    if light:
        stage(bg="#23242e")
        kit.mesh("floor", ([(-20, -9, 0), (20, -9, 0), (20, 6, 0), (-20, 6, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#565a6b"), hexc("#363947")), False)
    else:
        stage(bg="#fdfbf4")
    kit.sun((-.42, .72, -.75), 3)
    cam, a, b = kit.camera((0, -5, 1.5), (0, 0, 1)), windman.build(), primm.build()
    cam.data.lens = 34
    spots = []
    for f in range(1, END + 1):
        one = 1 - ease(f, 6, 52) if not light else .88 * ease(f, 6, 48)
        apart = (.32 + 1.15 * (1 - one)) if not light else .95 - .25 * one
        for h, s in ((a, -1), (b, 1)):
            q, r = WALK.at(h, 1.1 + f / 24 * .8, .15) if not light else STAND.at(h, 1 + f / 24 * .6, .05)
            if light:
                q = motion.calm(h, q, 1)
            h.pose(f, primm.clear(h, q) if h is b else q, Vector((r.x, 0 if not light else r.y, r.z)))
            key(h.rig, f, location=(s * apart, 0, 0), rotation_euler=(0, 0, s * (.45 if not light else .1)))
        shot(cam, f, lerp((-.5, -6.2, 1.5), (.3, -5.9, 1.5), f / END), (0, 0, 1.5), 34)
        spots.append((f, one, a.rig.location.copy(), b.rig.location.copy(), cam.location.copy()))
    primm.coat(b, 1, END)
    two = fx.Twin(a, b, light=light)
    for f, one, p, q, eye in spots:
        a.rig.location, b.rig.location, cam.location = p, q, eye
        two.at(f, one, cam)


def twin_light():
    twin(True)


def soup():
    """A pour into a pot with a splash, then a flood over the floor."""
    stage(bg="#8d929c")
    kit.sun((.42, .72, -.75), 3)
    kit.mesh("floor", ([(-20, -9, 0), (20, -9, 0), (20, 6, 0), (-20, 6, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8f95a3"), hexc("#5f6474")), False)
    steel = kit.toon("steel", hexc("#c3c8d2"), hexc("#7f8594"))
    pot = kit.mesh("pot", street.lathe([(.28, .0), (.30, .02), (.30, .5), (.33, .52), (.33, .54), (.27, .54), (.27, .42), (.0, .42)], 40), steel, True)
    kit.ink_outline(pot, .006)
    pot.location = (-.9, 0, 0)
    bpy.data.objects["pot.ink"].location = pot.location
    cam = kit.camera((0, -5, 1.5), (0, 0, 1))
    fall = fx.Pour((-.25, 0, 1.55), (-.9, 0, .43), way=(-.5, 0, .1), thick=.035)
    drops = [fx.Burst((-.9, 0, .5), "soup", seed=i) for i in range(3)]
    bowl = fx.Steam(size=.2, reach=.8, life=36, count=10, seed=4)
    wave = fx.Flood((1.9, 1.6, .002), (-.35, -1, 0), 3.2, 4.2)
    for f in range(1, END + 1):
        shot(cam, f, lerp((0, -4.6, 1.8), (.2, -4.8, 1.9), f / END), (.35, 0, .6), 34)
        fall.at(f, ease(f, 2, 12) ** 2 if f < 12 else 1, ease(f, 40, 52) ** 2)
        for i, d in enumerate(drops):
            d.at(f, (f - 11 - 11 * i) / 19)
        bowl.at(f, 1, (-.9, 0, .55))
        wave.at(f, ease(f, 8, 60), .07 + .08 * ease(f, 8, 24))


def impact():
    """Primm meets a steel door: stars and dust; and snow from a lamp post."""
    stage(bg="#5b5560")
    kit.sun((.4, .72, -.75), 3)
    kit.mesh("floor", ([(-9, -9, 0), (9, -9, 0), (9, 1, 0), (-9, 1, 0)], [(0, 1, 2, 3)]), kit.toon("floor", hexc("#8a8494"), hexc("#5b5566")), False)
    kit.box("door", (-1.6, 1.6), (.3, .5), (0, 3.1), kit.toon("door", hexc("#8d9099"), hexc("#5d606b")), .02)
    cam, h = kit.camera((0, -5, 1.5), (0, 0, 1)), primm.build()
    stars, dust, white = fx.Burst((0, -.12, 1.85), "stars", (0, -1, .5), speed=2.0), fx.Burst((0, .1, .3), "dust", (0, -1, .15)), fx.Burst((0, .1, .05), "snow", (0, -1, .8), size=.035)
    for f in range(1, END + 1):
        a, r = motion.idle(h, f, 0), Vector()
        shake = .03 * math.sin(f * 2.2) * (1 - ease(f, 10, 24)) * (f >= 10)
        for s, k in ((1, "L"), (-1, "R")):
            hands.shape(h, k, open=1)
            a["arm." + k], a["fore." + k], a["hand." + k] = (s, 0, .25), (s, 0, .4), (s, 0, .5)
            a["thigh." + k], a["shin." + k] = (s * .45, 0, -1), (s * .4, 0, -1)
        h.pose(f, a, r)
        key(h.rig, f, location=(shake, -.02 - 1.6 * (1 - ease(f, 1, 10) ** 1.5), 0), rotation_euler=(0, 0, 0))
        shot(cam, f, (.5, -3.9, 1.4 + shake), (0, 0, 1.15), 34)
    primm.coat(h, 1, END)
    for f in range(1, END + 1):
        shot(cam, f, (.5, -3.9, 1.4), (0, 0, 1.15), 34)
        for b, a_, n in ((stars, 10, 26), (dust, 10, 24), (white, 12, 20)):
            b.at(f, (f - a_) / n, cam)


def snow():
    stage("night", night=street.LOOK["night"])
    cam = kit.camera((0, -5, 1.5), (0, 0, 1))
    fall = fx.Snow((-3, 6, 0), (16, 20, 8), 3600, .032, color="#cfdcff")
    for f in range(1, END + 1):
        shot(cam, f, lerp((-2.5, -4, 1.6), (-1.8, -3, 1.7), f / END), (-3.5, 6, 1.8), 30)
        fall.at(f, ease(f, 1, 20) if f < 20 else 1)


globals()[clip]()
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 72 if clip == "sight" else END
if want and "-" not in want[0]:
    for f in map(int, want):
        kit.shoot(f"{out}/{clip}_{f:04d}.png", f)
else:
    if want:
        s.frame_start, s.frame_end = map(int, want[0].split("-"))
    s.render.filepath = f"{out}/{clip}/f_"
    bpy.ops.render.render(animation=True)
