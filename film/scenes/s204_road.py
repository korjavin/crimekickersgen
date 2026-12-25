"""Film two, scene 4, after the fifth bowl: blender -b --python scenes/s204_road.py -- <out dir> <road|hatch> [half] [first-last | frame frame ...]
road (204c): the Lunch Lady pushes the steaming bowl along the harbour, the four follow in single file. hatch (204d): put: she sets it on the belt and it rides into the dark; ask: "He is in there?" "Sufficient." and they go after it."""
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
from sets import harbour, lab, street
from two_common import Stroll, cutter, parse, put, reach, show, span, stand, to

out, part, half, want = parse(sys.argv, ("road", "hatch"))
ROAD = part == "road"
C = dict(road=1, stop=102) if ROAD else dict(put=1, ask=74, stop=222)
s = kit.stage(night=harbour.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
old = set(bpy.data.objects)                                                # shortcut: builds the whole laboratory for its soup trolley, as s16_front.py does
LAB = lab.build()
trolley, pot = LAB["trolley"], [o for r in (LAB["pot"], LAB["lid"]) for o in (r, *r.children_recursive)]
for o in set(bpy.data.objects) - old - {trolley, *trolley.children_recursive}:
    bpy.data.objects.remove(o)
for o in pot:
    o.hide_render = True
place = harbour.build("night", army=False)
lad = primm.build()
dad, wind, pho, cook = tiebi.build(), windman.build(), phoboman.build(), lunchlady.build()
FILE = (dad, wind, lad, pho)
for h in (dad, lad, wind):
    moods(h.face, 5 if h is wind else 3)
cup = things.bowl()
steam = fx.Steam(.10, .34, life=18, seed=2, count=9) if ROAD else fx.Steam(.10, .50, seed=2, count=12)
for o in steam.puffs:                                                      # it travels with the bowl, otherwise the wind of the ride hides it
    o.parent = cup
frames, (now, far) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -9, 1.6), (0, 0, 2.4), 30)
cam.data.clip_end = 1500
flakes = fx.Snow((-29, -5, 0) if ROAD else (5, -4, 0), (18, 14, 7), 450, .016, seed=3)
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]

if ROAD:
    street.light("road.faces", (-22.5, -9.5, 5.2), 1500, (-29.6, -4.3, 1.0), 60)
    A, B = Vector((-41.0, -7.2, 0)), Vector((-24.0, -2.6, 0))               # the way they all go, slanting over the road
    way = (B - A).normalized()
    TURN = math.atan2(way.x, -way.y)
    ahead = dict(zip((cook, *FILE), (10.0, 8.55, 7.45, 6.35, 5.35)))        # metres along the way at frame 1
    pace = {cook: 1.0, dad: 1.0, wind: 1.0, lad: 1.0, pho: 1.0}
    walks = {h: Stroll(h, A + way * d, A + way * (d + 30), 1, 1.0, t0=1.4 + .37 * i, go=False, stop=False, quiet=.25 if h is not cook else 0) for i, (h, d) in enumerate(ahead.items())}
    speed = {h: w.gone(101) / 100 for h, w in walks.items()}
    prints = harbour.footprints(A.xy, B.xy) + harbour.footprints(A.xy + Vector((.1, -.16)), B.xy + Vector((.1, -.16)), step=.43)
    marks = [(o, (o.data.vertices[0].co - A).dot(way)) for o in prints]
else:
    street.light("hatch.faces", (8.6, -10.5, 5.6), 1700, (4.9, -3.2, 1.0), 74)
    near = street.light("hatch.cook", (3.4, -5.8, 4.2), 700, (7.2, -1.4, 1.2), 90)
    SET, OFF, RUN = 20, 27, 28                                             # the bowl stands, her hand leaves it, the belt goes
    COOK, COOK_TURN = Vector((7.42, -1.30, 0)), -math.pi / 2
    DOWN = Vector((6.97, -1.27, harbour.ground(0, 0) + .808))
    POINT, SUFF = C["ask"] + 8, C["ask"] + 47
    NARR, GO = SUFF + 26, SUFF + 14
    SPOTS = {dad: Vector((5.05, -3.40, 0)), wind: Vector((4.08, -3.50, 0)), lad: Vector((3.25, -3.70, 0)), pho: Vector((2.55, -4.05, 0))}
    walks = {dad: Stroll(dad, SPOTS[dad], (6.36, -3.00, 0), GO, 1.0, t0=1.4), wind: Stroll(wind, SPOTS[wind], (5.15, -3.42, 0), GO + 12, 1.0, t0=1.7), lad: Stroll(lad, SPOTS[lad], (4.30, -3.75, 0), GO + 20, 1.0, t0=1.4), pho: Stroll(pho, SPOTS[pho], (3.50, -4.25, 0), GO + 26, 1.0, t0=1.6)}
    leave = Stroll(cook, COOK, (8.5, -5.6, 0), SUFF + 30, 1.0, t0=1.4)
    IN = Vector((6.45, .5, 1.3))
W = {}
kit.clean_light()


def cup_at(f):
    if f < SET:
        return Vector(lerp((7.08, -1.30, 1.16), DOWN, ease(f, 2, SET)))
    return DOWN + Vector((0, .046 * max(f - RUN, 0), 0))


def push(f):
    a, r, spot, _ = walks[cook].at(f)
    r = Vector((0, 0, r.z))
    a = look(cook, a, r, where(spot, TURN), spot + way * 6 + Vector((0, 0, 1.35)), .8)
    for k, sd in (("L", 1), ("R", -1)):
        hands.shape(cook, k, hold=1)
        a = motion.touch(cook, f, a, r, k, (sd * .15, -.55, 1.045), 1, (0, -1, -.10), (sd, .5, -.6), palm=(0, 0, -1))
    put(cook, f, a, r, spot, TURN)
    c = spot + way * 1.02
    key(trolley, f, location=c, rotation_euler=(0, 0, TURN + math.pi / 2))
    bowl = c + way * .05 + Vector((0, 0, .836))
    key(cup, f, location=bowl)
    return bowl, spot


for f in frames:
    n, u = now(f), far(f)
    if ROAD:
        bowl, front_ = push(f)
        steam.at(f, .9, (0, 0, .10), Vector((0, 0, 1)) - way * .45)
        for i, h in enumerate(FILE):
            a, r, spot, _ = walks[h].at(f)
            a = look(h, a, r, where(spot, TURN), between(f, [(1, bowl + Vector((0, 0, .1))), (30 + 14 * i, spot + way * 4 + Vector((.6, -3.0, 1.9))), (64 + 9 * i, bowl)], 14), .8, chest=.1)
            if h is lad:
                a = primm.clear(lad, a)
            put(h, f, a, r, spot, TURN)
        gone = (front_ - A).dot(way)
        for o, d in marks:
            key(o, f, hide_render=d > gone - (.0 if o in prints[:len(prints) // 2] else 1.5))
        eye, aim, lens = lerp((-24.6, -5.75, 1.58), (-23.7, -5.85, 1.60), u), lerp((-32.6, -4.55, 1.02), (-31.0, -4.25, 1.00), u), 30
    else:
        key(trolley, f, location=(9.5, -1.75, 0), rotation_euler=(0, 0, .15))
        key(near.data, f, energy=700 if n == "put" else 0)
        bowl = cup_at(f)
        harbour.run(place, f, .046 * max(f - RUN, 0))
        show(cup, bowl.y < .75, f)
        key(cup, f, location=bowl)
        steam.at(f, .8 if bowl.y < .3 else 0, (0, 0, .08), (0, -.4 * ease(f, RUN, RUN + 14), 1))
        W[cook] = where(COOK, COOK_TURN)
        see = between(f, [(1, bowl), (RUN + 16, bowl + Vector((0, .3, .2))), (C["ask"], IN), (POINT + 20, SPOTS[dad] + Vector((0, 0, 1.6))), (SUFF + 22, (8.5, -7, 1.3))], 9)
        a, r = stand(cook, f, W[cook], see, (.08 + .26 * ease(f, 4, SET)) * (1 - ease(f, OFF, OFF + 14)), 1)
        spot, turn = COOK, COOK_TURN
        if f >= leave.a:                                                   # her work is done
            a, r, spot, t2 = leave.at(f)
            turn = COOK_TURN + (t2 + (math.tau if t2 < COOK_TURN else 0) - COOK_TURN) * ease(f, leave.a - 2, leave.a + 12)
        else:
            on = 1 - ease(f, OFF, OFF + 14)
            hands.shape(cook, "R", hold=.8 * on), hands.shape(cook, "L", hold=.8 * on)
            for k, sd in (("L", 1), ("R", -1)):                            # left and right of the bowl; she faces -X
                a = reach(cook, f, a, r, W[cook], k, (cup_at(f) if f < RUN else DOWN) + Vector((-.08, -sd * .080, .015)), on, (-1, sd * .30, -.35), (0, sd, .1), pole=(sd, .4, -.6))
        put(cook, f, a, r, spot, turn)
        for i, h in enumerate(FILE):
            if n == "put":
                put(h, f, motion.idle(h, f, 0), Vector(), Vector((0, 0, -60)), 0)
                continue
            w = walks[h]
            spot, turn = SPOTS[h], to(SPOTS[h], IN) - .25
            see = between(f, [(1, IN), (POINT + 24 + 3 * i, COOK + Vector((0, 0, 1.45))), (SUFF + 18 + 4 * i, IN)], 9)
            a, r = stand(h, f, where(spot, turn), see, 0, i)
            if f >= w.a - 3:
                a, r, spot, t2 = w.at(f, (a, r)[0])
                turn += (t2 - turn) * ease(f, w.a - 3, w.a + 8)
                end = ease(f, w.b - 4, w.b + 10)
                if h is dad and end:                                       # bends down to the belt and looks into the hole
                    turn += (to(w.end, (6.45, 0, 0)) - turn) * end
                    b, rb = stand(h, f, where(spot, turn), IN, .46 * end, 0)
                    a, r = motion.mix(h, (a, r), (b, rb), end)
                    for k, sd in (("L", 1), ("R", -1)):
                        hands.shape(h, k, open=.5)
                        a = reach(h, f, a, r, where(spot, turn), k, (6.38 + sd * .22, -2.52, .82), end, (0, 1, -.15), (0, 0, -1), pole=(sd, .4, -.4))
                else:
                    a = look(h, a, r, where(spot, turn), IN if h is not pho else IN + Vector((0, 0, .3)), .8, chest=.1)
            if h is dad and f < w.a + 6:
                hands.shape(h, "L", point=1)
                up = ease(f, POINT - 6, POINT + 4) * (1 - ease(f, w.a - 8, w.a + 4))
                p = where(spot, turn) @ Vector((.05, 0, 1.45))
                d = (IN - p).normalized()
                a = reach(h, f, a, r, where(spot, turn), "L", p + d * .72, up, d, (0, 0, -1), pole=(.8, .3, -.8))
            if h is lad:
                a = primm.clear(lad, a)
            put(h, f, a, r, spot, turn)
        eye, aim, lens = {"put": lambda: (lerp((4.95, -4.05, 1.66), (5.10, -3.80, 1.62), u), lerp((6.88, -1.25, 1.12), (6.70, -.95, 1.12), u), 39),
                          "ask": lambda: (lerp((8.35, -7.4, 1.55), (8.25, -7.1, 1.53), u), (4.88, -2.4, 1.12), 30)}[n]()
    flakes.at(f, .6)
    shot(cam, f, eye, aim, lens)

for q in ([(f, f) for f in frames] if want and "-" not in want[0] else [(max(1 if ROAD else C["ask"], frames[0]), frames[-1])]):
    if q[0] <= q[1] and (ROAD or q[0] >= C["ask"]):
        primm.coat(lad, *q)
for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1)
wet = [*(("board/fx/sea", f, .10) for f in range(1, C["stop"], 100))]
if ROAD:
    blinks = {cook: (22, 80), dad: (14, 58, 92), lad: (30, 76)}
    sounds = [("board/music/two_road", 1, .30), *wet, ("board/fx/squeak", 1, .18), *(("fx/step", f, .12) for f in range(4, C["stop"], 13))]
else:
    motion.speak(dad.face, talk("204d_0"), POINT), motion.speak(cook.face, talk("204d_1"), SUFF)
    blinks = {cook: (12, 48, C["ask"] + 20, SUFF + 26), dad: (C["ask"] + 2, POINT + 34, SUFF + 20), lad: (C["ask"] + 30, SUFF + 30)}
    sounds = [("board/music/two_road", 1, .30), *wet, ("board/fx/tap", SET, .3), ("board/fx/belt", RUN, .35), ("board/fx/belt", RUN + 96, .22), ("board/204d_0", POINT, 1.0), ("board/204d_1", SUFF, 1.0), ("board/204d_2", NARR, 1.0),
              *(("fx/step", f, .12) for f in range(GO + 4, walks[pho].b, 12))]
for h, at in blinks.items():
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, cup, trolley, *(h.rig for h in (*FILE, cook)))
render(out, C["stop"] - 1, sounds, want)
