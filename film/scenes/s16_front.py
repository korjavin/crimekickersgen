"""Scene 16, "Closed": blender -b --python scenes/s16_front.py -- <out dir> [half] [first-last | frame frame ...]
seal: an official smooths the paper on the door. line: the officials carry the firm out in boxes and queue for soup. taste: one of them gets a bowl, and wants another."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import children, lunchlady
from mathutils import Vector
from s07_people import X, Zt, between, look, moods, where
from s09_common import Stroll, cutter, parse, span
from scene import ease, jumps, key, lerp, render, shot
from sets import front, lab, street

out, _, half, want = parse(sys.argv)
s = kit.stage(night=street.LOOK["day"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
old = set(bpy.data.objects)                                                # shortcut: builds the whole laboratory for its soup trolley, move the trolley to things.py when a third scene needs it
trolley = lab.build()["trolley"]
for o in set(bpy.data.objects) - old - {trolley, *trolley.children_recursive}:
    bpy.data.objects.remove(o)
place = front.build("morning")
C = dict(seal=1, line=94, taste=174, stop=442)
frames = span(want, C["stop"])
now, far = cutter(C)

one, man = children.inspectors()
two = children._figure("inspector2", children.ADULT, "#d98e4e", "#7a4524", "#4b4d5c", "#c9a040", "#33333d", "tail", "coat", adult=True)
cook = lunchlady.build()
spoon = lunchlady.hold(cook)
for h in (one, man):
    things.show(h.folder, False)
for h in (one, two, man):
    moods(h.face, 1)
boxes = {h: things.carton() for h in (one, two, man)}
cup, paper = things.bowl(), things.seal()
SEAL = Vector((-.86, .005, 1.24))
key(paper, 1, location=SEAL)
cam = kit.camera((0, -9, 1.6), (0, 0, 2.4), 30)

CART = Vector((2.30, -4.75, 0))
trolley.location, trolley.rotation_euler = CART, (0, 0, 0)
KETTLE = CART + Vector((-.08, 0, 1.08))
COOK, COOK_TURN = CART + Vector((.30, .64, 0)), -.85
MAN, MAN_TURN = Vector((1.42, -4.62, 0)), math.radians(62)
AT_DOOR = Vector((-1.36, -.50, 0))
OVER = KETTLE + Vector((-.01, .13, .19))                                   # her bowl while she pours
HAND = Vector((2.08, -4.48, 1.22))                                         # where the bowl changes hands
DIP, POUR, GIVE, SIP, AGAIN = 142, 186, 288, 316, 384
W = {cook: where(COOK, COOK_TURN), man: where(MAN, MAN_TURN)}
CHEST, LIPS = W[man] @ Vector((0, -.36, 1.16)), W[man] @ Vector((0, -.175, 1.475))
walkers = {one: Stroll(one, (-3.9, -4.55, 0), (-1.72, -4.55, 0), C["line"] - 14, 1.0), two: Stroll(two, (-5.7, -4.75, 0), (-3.05, -4.75, 0), C["line"] - 14, 1.05, t0=1.55)}
W.update({h: where(w.end, 0) for h, w in walkers.items()})
FACE = lambda h, z=1.6: W[h].translation + Vector((0, 0, z))
US = Vector((0, -.8, 0))                                                 # a little towards the camera, or we see only ears
steam = fx.Steam(.07, .32, seed=2, count=8)
sip = fx.Steam(.05, .16, seed=7, count=5, name="s16.sip")
stream = fx.Pour(OVER + Vector((.05, -.02, .22)), OVER + Vector((0, 0, .07)), .012, noodles=2)
flakes = fx.Snow((0, -5, 0), (22, 14, 7), 500, .016, seed=3)


def cup_at(f):
    p = between(f, [(1, OVER), (GIVE - 14, HAND), (GIVE + 14, CHEST), (SIP, LIPS + Vector((0, 0, -.06))), (SIP + 34, CHEST), (AGAIN, HAND + Vector((-.13, 0, .02)))], 16)
    return p, .75 * ease(f, SIP + 10, SIP + 22) * (1 - ease(f, SIP + 32, SIP + 40))


def cook_at(f):
    a, r = motion.idle(cook, f, f / 24, .8), Vector()
    up, over = KETTLE + Vector((.02, .02, .36)), OVER + Vector((.06, -.02, .24))
    want_ = between(f, [(1, up), (DIP, KETTLE + Vector((.02, .02, .02))), (DIP + 17, up), (POUR - 8, over), (POUR + 44, up)], 12)
    tip = ease(f, POUR, POUR + 10) * (1 - ease(f, POUR + 32, POUR + 42))
    see = between(f, [(1, KETTLE), (POUR - 6, OVER), (POUR + 42, FACE(man) + US), (GIVE - 14, HAND), (GIVE + 12, FACE(man) + US)], 12)
    a["spine"], a["chest"] = X(.04), X(.10 + .012 * math.sin(f * .08))
    a = look(cook, a, r, W[cook], see, chest=.2)
    p, _ = cup_at(f)
    inv = W[cook].inverted()
    hold = 1 - ease(f, GIVE + 6, GIVE + 18)
    rim = (inv @ KETTLE) + Vector((.16, .02, .06))
    a = motion.touch(cook, f, a, r, "L", rim.lerp((inv @ p) + Vector((-.02, -.05, -.012)), hold), 1, Vector((-.25, -1, -.1)), (.8, .4, -1), palm=Vector((0, -.1, -1)).lerp(Vector((0, .1, 1)), hold))
    goal = target = inv @ want_
    way = Vector((-.25 * tip, -.75 + .1 * tip, -.65 - .15 * tip))
    for _ in range(4):                                                     # move the hand until the bowl of the ladle is where it should be
        b = motion.touch(cook, f, a, r, "R", goal, 1, way, (-1, .1, .35), palm=(1, 0, 0))
        cook.pose(f, b, r)
        cook.rig.location, cook.rig.rotation_euler = (0, 0, 0), (0, 0, 0)
        bpy.context.view_layer.update()
        goal = goal + (target - spoon.matrix_world @ Vector((0, -.055, .394)))
    return b, r


def carrying(h, f, a, r, box, world):
    """Both hands under a carton; it goes with the body."""
    spot = Vector((r.x, r.y - .30, .90 + r.z * .7))
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=.3)
        a = motion.touch(h, f, a, r, k, spot + Vector((sd * .13, -.02, -.012)), 1, (-sd * .75, -1, .05), (sd, .6, -.8), palm=(0, 0, 1))
    key(box, f, location=world @ spot, rotation_euler=(0, 0, world.to_euler().z))
    return a


for f in frames:
    n, u = now(f), far(f)
    # The bald official: first at the door, then first in the queue.
    a, r = motion.idle(man, f, f / 24), Vector()
    a["chest"] = X(.04 + .012 * math.sin(f * .08))
    for k in "LR":
        hands.shape(man, k)
    if n == "seal":
        world = where(AT_DOOR, math.pi)
        rub = between(f, [(1, (-.17, 0, .50)), (8, (-.20, 0, .08)), (24, (.17, 0, .08)), (38, (.17, 0, .50)), (66, (-.42, -.30, -.10))], 14)
        tap = -.03 * math.sin(math.pi * ease(f, 53, 58)) - .03 * math.sin(math.pi * ease(f, 59, 64))
        p = world.inverted() @ (SEAL + rub + Vector((0, -.022 + tap, 0)))
        a = look(man, a, r, world, SEAL + rub, chest=.2)
        hands.shape(man, "R", open=.8)
        a = motion.touch(man, f, a, r, "R", p, 1, (-.1, -.35, 1), (-1, .3, -.6), palm=(0, -1, 0))
    else:
        world = W[man]
        p, tilt = cup_at(f)
        see = between(f, [(1, KETTLE), (POUR - 6, OVER), (GIVE - 30, FACE(cook, 1.5) + US), (GIVE - 12, HAND), (SIP - 4, CHEST + Vector((.2, 0, .1))), (SIP + 36, FACE(cook, 1.5) + US), (AGAIN, FACE(cook, 1.5) + US)], 12)
        a["chest"] = X(.04 + .08 * ease(f, POUR - 10, POUR + 10) * (1 - ease(f, GIVE + 10, GIVE + 24)) - .10 * tilt)
        a = look(man, a, r, world, see, chest=.15)
        a["head"] = a["head"] @ X(-.30 * tilt)
        cupped = world.inverted() @ p
        wait = world.inverted() @ HAND + Vector((0, .10, -.10))
        q = wait.lerp(cupped, ease(f, GIVE - 8, GIVE + 2))
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(man, k, hold=1)
            up = ease(f, C["line"] + 10, C["line"] + 30)
            low = Vector((sd * .20, -.16, .80))
            a = motion.touch(man, f, a, r, k, low.lerp(q + Vector((sd * .055, -.045, .035)), up), 1, Vector((sd * .1, -.4, -1)).lerp(Vector((-sd * .12, -1, .10)), up), (sd, .4, -1), palm=Vector((-sd, 0, 0)).lerp(Vector((-sd, .1, .45)), up))
        key(cup, f, location=p, rotation_euler=(tilt, 0, MAN_TURN))
    man.pose(f, a, r)
    key(man.rig, f, location=world.translation, rotation_euler=(0, 0, world.to_euler().z))
    key(boxes[man], f, location=(.86, -5.35, .0), rotation_euler=(0, 0, .3))
    for h in (one, two):
        i = h is two
        a, r, spot, turn = walkers[h].at(f)
        a["chest"] = X(-.06)                                               # the box pulls
        step = turn - .30 * ease(f, walkers[h].b - 4, walkers[h].b + 14)
        world = where(spot, step)
        see = between(f, [(1, spot + Vector((3, 0, 1.5))), (POUR + 10 + 8 * i, KETTLE), (SIP + 14, FACE(man)), (AGAIN + 8 + 6 * i, FACE(one if i else two, 1.6)), (AGAIN + 30, KETTLE)], 14)
        a = look(h, a, r, world, see, chest=0)
        a = carrying(h, f, a, r, boxes[h], world)
        h.pose(f, a, r)
        key(h.rig, f, location=spot, rotation_euler=(0, 0, step))
    cook.pose(f, *cook_at(f))
    key(cook.rig, f, location=COOK, rotation_euler=(0, 0, COOK_TURN))
    stream.at(f, ease(f, POUR + 6, POUR + 12), ease(f, POUR + 34, POUR + 42))
    steam.at(f, .6, KETTLE + Vector((.05, -.12, 0)), (.35, 0, 1))
    sip.at(f, .5 if f > POUR + 12 else 0, cup_at(f)[0] + Vector((0, 0, .08)))
    flakes.at(f, .7)
    eye, aim, lens = {
        "seal": lambda: (lerp((-.50, -2.15, 1.58), (-.62, -1.75, 1.57), u), lerp((-.93, 0, 1.55), (-.90, 0, 1.55), u), 36),
        "line": lambda: (lerp((-.60, -12.0, 1.35), (-.30, -11.5, 1.35), ease(f, C["line"], C["taste"])), lerp((-.50, 0, 2.95), (-.30, 0, 2.90), u), 27),
        "taste": lambda: (lerp((1.72, -7.15, 1.42), (1.76, -6.75, 1.40), u), (1.98, -4.5, 1.27), 36)}[n]()
    shot(cam, f, eye, aim, lens)

# Faces.
motion.speak(cook.face, json.load(open(FILM / "sound/board/16a_1.json"))["letters"], SIP + 48)
for f in frames:
    for h, a, b in ((one, SIP + 20, AGAIN + 40), (two, SIP + 26, AGAIN + 40)):
        h.face.set(f, smile=.8 * ease(f, a, a + 10))
    man.face.set(f, smile=ease(f, SIP + 38, SIP + 44), shocked=.7 * ease(f, SIP + 8, SIP + 12) * (1 - ease(f, SIP + 26, SIP + 30)))
    cook.face.set(f, one=ease(f, AGAIN + 14, AGAIN + 22))
for f, h in ((30, man), (118, one), (128, two), (150, cook), (190, one), (204, man), (240, cook), (296, man), (SIP + 14, man), (SIP + 28, man), (350, cook), (AGAIN + 6, one), (AGAIN + 30, cook), (AGAIN + 34, man)):
    motion.blink(h.face, f)

sounds = [("board/music/ending", 1, .30), ("board/16a_0", 8, 1.0), ("board/fx/tap", 54, .6), ("board/fx/tap", 60, .6), ("board/fx/pour", POUR + 4, .7), ("board/fx/bubble", C["line"], .2), ("board/16a_1", SIP + 48, 1.0),
          *(("fx/step", f, .25) for f in range(C["line"], walkers[two].b, 12))]
jumps(cam, cam.data, cup, *(h.rig for h in (one, two, man, cook)), *boxes.values())
render(out, C["stop"], sounds, want)
