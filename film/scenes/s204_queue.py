"""Film two, scene 4, five bowls: blender -b --python scenes/s204_queue.py -- <out dir> [half] [first-last | frame frame ...]
line (204a): snowy night at the closed building; four hold out empty bowls and the Lunch Lady fills the first. fifth (204b): her ladle fills a bowl that stands alone on the trolley. five: the four, soup in hand, look at it."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import lunchlady, phoboman, primm, tiebi, windman
from mathutils import Vector
from s07_people import X, between, look, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import front, harbour, lab, street
from two_common import cutter, parse, put, show, span, stand, to

out, _, half, want = parse(sys.argv)
street.LOOK["night"], front.KINDS["morning"] = harbour.LOOK["night"], "night"      # the closed house of scene 16 at night, in the light of the harbour that follows
s = kit.stage(night=street.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
old = set(bpy.data.objects)                                                # shortcut: builds the whole laboratory for its soup trolley, as s16_front.py does
LAB = lab.build()
trolley, pot, lid = LAB["trolley"], LAB["pot"], LAB["lid"]
for o in set(bpy.data.objects) - old - {trolley, *trolley.children_recursive}:
    bpy.data.objects.remove(o)
place = front.build("morning")
place["sun"].data.color = (0, 0, 1)
for m in bpy.data.materials:                                               # nobody is in: the lobby is dark
    if m.name in ("street.*#7e93a8", "street.*#a9b7c4", "street.*#5f7488", "street.*#93a6b8", "street.*#f4fbff", "street.*#8a5f42", "street.*#c4ccd4", "street.*#4a5668", "street.*#c9ced6", "street.*#4b7a55"):
        e = next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs[0]
        e.default_value = (*(c * k for c, k in zip(e.default_value, (.10, .13, .26))), 1)
for o in list(bpy.data.objects):                                          # fresh snow over the paving, the lamps of the working day are off
    if o.name.startswith(("front.seam", "front.door_light", "front.hatch_light")):
        bpy.data.objects.remove(o)
    elif o.name.startswith("front.ground") and o.type == "MESH":
        o.data.materials[0] = street.paint(street.SNOW)
CART = Vector((2.0, -4.9, 0))
street.lamp("queue.lamp", (3.75, -3.5, 0), shine=420)
street.light("queue.faces", (1.6, -9.6, 6.4), 1700, (.4, -4.8, .9), 46)
lad = primm.build()
dad, wind, pho, cook = tiebi.build(), windman.build(), phoboman.build(), lunchlady.build()
spoon = lunchlady.hold(cook)
QUEUE = (dad, wind, lad, pho)
for h in (dad, lad, wind):
    moods(h.face, 5 if h is wind else 3)
cups = [things.bowl() for _ in range(5)]                                   # the last one stands alone
food = [[o for o in c.children_recursive if o.name.split(".")[1] in ("soup", "noodles", "carrot", "herb", "egg", "yolk")] for c in cups]
assert all(len(x) >= 6 for x in food), [o.name for o in cups[0].children_recursive]
paper = things.seal()
key(paper, 1, location=(-.86, .005, 1.24))
kit.clean_light()
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]

C = dict(line=1, fifth=100, five=170, stop=214)
frames, (now, far) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -9, 1.6), (0, 0, 2.4), 30)
ASK, POUR, FIVE = 14, 40, C["five"] + 10
FIFTH = C["fifth"] + 12
trolley.location, pot.location.x = CART, .13                               # the pot stands on her side, the lonely bowl has the other end for itself
for o in (lid, *lid.children_recursive):
    o.hide_render = True
KETTLE = CART + Vector((.13, 0, 1.08))
HER = {"line": (CART + Vector((.71, .24, 0)), -1.18), "fifth": (CART + Vector((-.02, .62, 0)), -.30)}      # at the handle; behind the trolley
HER["five"] = HER["line"]
ALONE = CART + Vector((-.24, -.02, .836))
SPOTS = {dad: Vector((1.34, -4.62, 0)), wind: Vector((.02, -4.50, 0)), lad: Vector((-.98, -4.58, 0)), pho: Vector((-2.0, -4.55, 0))}
TURN = {dad: 1.30, wind: 1.08, lad: 1.05, pho: 1.05}
FILL = CART + Vector((-.17, .05, 1.23))                                    # Tiebi's bowl under the ladle
steam = fx.Steam(.07, .32, seed=2, count=8)
curls = [fx.Steam(.055, .22, seed=10 + i, count=6, name=f"cup{i}") for i in range(5)]
streams = {"line": fx.Pour(FILL + Vector((.04, -.01, .20)), FILL + Vector((0, 0, .06)), .012, noodles=2), "fifth": fx.Pour(ALONE + Vector((0, .005, .20)), ALONE + Vector((0, 0, .06)), .012, noodles=2)}
flakes = fx.Snow((0, -5, 0), (22, 14, 7), 600, .017, seed=3)
START = {"line": POUR, "fifth": FIFTH}


def cook_at(f):
    n = now(f)
    W[cook] = where(*HER[n])
    a, r = motion.idle(cook, f, f / 24, .8), Vector()
    up = KETTLE + Vector((.02, .02, .36))
    bowl, t = (FILL, POUR) if n == "line" else (ALONE, FIFTH)
    over = bowl + (Vector((.05, -.01, .225)) if n == "line" else Vector((0, .045, .19)))
    goal_ = between(f, [(1, KETTLE + Vector((.02, .02, .04))), (4, up), (t - 14, over), (t + 40, up)], 12) if n == "line" else over + Vector((0, 0, .10 * ease(f, t + 40, t + 54))) if n == "fifth" else KETTLE + Vector((.02, .02, .04))
    tip = ease(f, t, t + 10) * (1 - ease(f, t + 34, t + 44)) if n != "five" else 0
    us = Vector((1.2, -9, 1.7))
    see = between(f, [(1, KETTLE), (t - 14, bowl), (t + 40, us if n == "fifth" else SPOTS[dad] + Vector((0, 0, 1.6)))], 12)
    a["spine"], a["chest"] = X(.04), X(.10 + .012 * math.sin(f * .08))
    a = look(cook, a, r, W[cook], see, chest=.2)
    inv = W[cook].inverted()
    a = motion.touch(cook, f, a, r, "L", inv @ (KETTLE + Vector((.16, .08, .06)) if n == "fifth" else CART + Vector((.42, -.10, 1.025))), 1, (-.1, -1, -.1), (.8, .4, -1), palm=(0, 0, -1))
    goal = target = inv @ goal_
    way = Vector((-.25 * tip, -.75 + .1 * tip, -.65 - .15 * tip))
    palm = (1, 0, 0)
    if n == "fifth":                                                       # seen close: the ladle hangs from a high hand and tips forward
        way, palm = Vector((.1, -.8, .75 - .75 * tip)), (-1, 0, 0)
    for _ in range(6 if n == "fifth" else 4):                              # move the hand until the bowl of the ladle is where it should be
        b = motion.touch(cook, f, a, r, "R", goal, 1, way, (-1, .1, .35), palm=palm)
        cook.pose(f, b, r)
        cook.rig.location, cook.rig.rotation_euler = (0, 0, 0), (0, 0, 0)
        bpy.context.view_layer.update()
        goal = goal + (target - spoon.matrix_world @ Vector((0, -.055, .394)))
    return b, r


W = {h: where(SPOTS[h], TURN[h]) for h in QUEUE}
OUT = {dad: (0, -.50, 1.17), wind: (-.20, -.52, 1.10), lad: (0, -.47, 1.16), pho: (-.27, -.47, .83)}      # where each holds the bowl, hero's own space


def held(h, f):
    """Bowl of h in the room."""
    p = W[h] @ (Vector(OUT[h]) + Vector((0, 0, .008 * math.sin(f * .07 + QUEUE.index(h)))))
    return FILL if h is dad and now(f) == "line" else p


def queue_at(h, f):
    n, i = now(f), QUEUE.index(h)
    p = held(h, f)
    if n == "line":
        see = between(f, [(1, W[cook].translation + Vector((0, 0, 1.5))), (POUR + 4 + 5 * i, KETTLE + Vector((0, 0, .1)) if i else FILL), (ASK + 66, W[cook].translation + Vector((0, 0, 1.5)))], 10)
    else:                                                                  # their own soup, the lonely bowl, her
        see = between(f, [(C["five"], p), (C["five"] + 2 + 3 * (3 - i), ALONE), (FIVE + 22 + 2 * i, W[cook].translation + Vector((0, 0, 1.5)))], 8)
    a, r = stand(h, f, W[h], see, .04 + .03 * (i == 0), i, .9)
    q = W[h].inverted() @ p
    if h in (pho, wind):                                                   # their arms do not meet before the belly
        hands.shape(h, "R", open=.5)
        return motion.touch(h, f, a, r, "R", q + Vector((-.02, -.05, -.012)), 1, (.05, -1, .1), palm=(0, 0, 1)), r
    for sd, k in ((1, "L"), (-1, "R")):                                    # both hands under the rim
        hands.shape(h, k, hold=.9)
        a = motion.touch(h, f, a, r, k, q + Vector((sd * .055, -.045, .035)), 1, (-sd * .30, -1, .10), (sd, .4, -1), palm=(-sd, .1, .45))
    return a, r


for f in frames:
    n, u = now(f), far(f)
    W[cook] = where(*HER[n])
    for i, h in enumerate(QUEUE):
        on = n != "fifth"
        a, r = queue_at(h, f) if on else (motion.idle(h, f, 0), Vector())
        put(h, f, a, r, SPOTS[h] if on else Vector((0, 0, -60)), TURN[h])
        key(cups[i], f, location=held(h, f) if on else (0, 0, -60), rotation_euler=(0, 0, TURN[h]))
        for o in food[i]:
            key(o, f, hide_render=not (n == "five" or i == 0 and f >= POUR + 16))
        curls[i].at(f, .55 if n == "five" or i == 0 and n == "line" and f > POUR + 18 else 0, held(h, f) + Vector((0, 0, .08)))
        if not on:
            for o in curls[i].puffs:
                key(o, f, location=(0, 0, -60))
    key(cups[4], f, location=ALONE if n != "line" else (0, 0, -60))
    for o in food[4]:
        key(o, f, hide_render=not (n == "five" or f >= FIFTH + 16))
    curls[4].at(f, .7 if n == "five" or f > FIFTH + 18 else 0, ALONE + Vector((0, 0, .08)))
    put(cook, f, *cook_at(f), *HER[n])
    for k, st in streams.items():
        t = START[k]
        st.at(f, ease(f, t + 6, t + 12) if n == k else 0, ease(f, t + 36, t + 44) if n == k else 0)
    steam.at(f, .6, KETTLE + Vector((.05, -.12, 0)), (.35, 0, 1))
    flakes.at(f, .7)
    eye, aim, lens = {"line": lambda: (lerp((.35, -12.2, 1.35), (.45, -11.3, 1.35), u), lerp((.25, 0, 2.65), (.30, 0, 2.30), u), 33),
                      "fifth": lambda: (lerp((1.35, -7.75, 1.52), (1.42, -7.45, 1.50), u), (1.98, -4.6, 1.22), 48),
                      "five": lambda: (lerp((2.27, -7.05, 1.42), (2.22, -6.95, 1.42), u), (.25, -4.62, 1.10), 29)}[n]()
    shot(cam, f, eye, aim, lens)

bounds = [*C.values()]
for name, a, b in zip(C, bounds, bounds[1:]):
    if name != "fifth":
        for q in ([(f, f) for f in frames if a <= f < b] if want and "-" not in want[0] else [(max(a, frames[0]), min(b - 1, frames[-1]))]):
            if q[0] <= q[1]:
                primm.coat(lad, *q)

for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1, surprised=0), pho.face.set(C["five"] + 6, calm=1, surprised=0), pho.face.set(C["five"] + 12, calm=1, surprised=.8)
motion.speak(dad.face, talk("204a_0"), ASK), motion.speak(pho.face, talk("204b_0"), FIVE)
cook.face.set(1, one=0), cook.face.set(FIFTH + 46, one=0), cook.face.set(FIFTH + 54, one=1)
for h, at in {dad: (10, 60, 92, C["five"] + 24), lad: (24, 80, C["five"] + 18), cook: (30, 86, FIFTH + 38)}.items():
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, *cups, *(h.rig for h in (*QUEUE, cook)))
sounds = [("board/music/two_road", 1, .30), *(("board/fx/wind", f, .10) for f in range(1, C["stop"], 90)), ("board/204a_0", ASK, 1.0), ("board/fx/pour", POUR + 4, .45, C["fifth"] - 4), ("board/fx/pour", FIFTH + 4, .8, C["five"]), ("board/204b_0", FIVE, 1.0)]
render(out, C["stop"] - 1, sounds, want)
