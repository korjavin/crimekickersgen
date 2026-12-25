"""Film two, scene 13, the empty box: blender -b --python scenes/s213_empty.py -- <out dir> [half] [first-last | frame frame ...]
stops (213a): the robot with the ear protectors pushes an empty box up to Windman, who sees nothing for steam: "Box. Empty." gift (213b): he opens his hand and blows, T-04 sticks on its forehead.
rule: "Sticker. Item. Box." lid (213c): it sits down in the box and pulls it shut; the four watch.
The crossing of the hall, seen to -Y: Windman stands at +X (left in the picture), the robot comes from -X. The box is turned, its front looks to the camera."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import phoboman, primm, rtv02, tiebi, windman
from mathutils import Vector
from s07_people import X, Yt, between, look, moods, pin, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import WALK, cutter, parse, put, reach, show, span, stand, to

out, _, half, want = parse(sys.argv)
C = dict(stops=1, gift=100, rule=212, lid=284, stop=402)
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
O = Vector((-.10, .60, 0))                                                 # where the box stops
BW, BD, BH = warehouse.BIG
box = warehouse.transport("transport", O, math.pi)
lad, dad, wind, pho, robot = primm.build(), tiebi.build(), windman.build(), phoboman.build(), rtv02.build()
for h in (dad, lad, wind):
    moods(h.face, 5 if h is wind else 3)
windman.hold(wind)
things.muffs(robot)
rtv02.crisp(robot, place["key"])
low, top = (Vector(robot.joints["head"][i]) for i in (0, 1))
BROW = low.z + (top.z - low.z) * .60
stuck = things.stick(robot, "T-04", width=.25, z=BROW, bones=("head",))
flier = things.sticker("T-04", .25)
kit.clean_light()
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, 6, 1.4), (0, 0, 1), 36)

HALT, EMPTY = 46, 60                                                       # the box stands; the voice
KEPT, BLOW = C["gift"] + 14, C["gift"] + 58
HIT = BLOW + 14
SAYS = C["rule"] + 6
DUCK, BACK, GRAB, PULL, SHUT = (C["lid"] + n for n in (16, 40, 46, 58, 70))
NARR = SHUT + 14

GAIT = rtv02.Gait(robot, WALK)
T0, PACE = 1.2, .8
RSPOT = O + Vector((-BW / 2 - .98, -.05, 0))
WSPOT, WTURN = Vector((1.32, .55, 0)), -math.pi / 2 - .45
FACE = WSPOT + Vector((0, 0, 1.6))
P_OPEN = (1.13, .95, 1.0, 1.16)                                            # front, back, left, right in the box's own words; right is the robot's side
haze = [fx.Cloud((2.6, -3.4, .30), (1.3, .9, .22), .55, 9, 1, "haze0"), fx.Cloud((-2.6, -3.6, .28), (1.3, .9, .20), .55, 9, 2, "haze1")]
wisp = fx.Steam(.34, 1.7, life=80, count=12, spread=.4, seed=5)


def pushed(f):
    n = min(max(f - 1, 0), HALT - 1)
    return GAIT.at(T0 + n / 24 * PACE)[1].y - GAIT.at(T0 + (HALT - 1) / 24 * PACE)[1].y


def forehead(M, Wd):
    """Lower edge of the sticker's place on its lid, and where the lid looks there, in the room."""
    q = Wd @ M["head"] @ robot.rest["head"].inverted()
    v = [q @ p.co for p in stuck.data.vertices]
    mid = sum(v, Vector()) / len(v)
    return mid, (q.to_3x3() @ Vector((0, -1, .18))).normalized()


def flaps(f):
    """front, back, left, right: 1 as wide open as at first, 0 shut."""
    if cut(f) != "lid":
        return P_OPEN
    side = 1 - ease(f, DUCK, DUCK + 20) ** 1.2
    slot = .13 * (1 - ease(f, SHUT - 6, SHUT))                             # the two lower ones stay ajar as long as a hand is out
    back = 1 - ease(f, BACK - 4, BACK + 10) * .93 - .07 * ease(f, SHUT - 6, SHUT)
    front = 1 - ease(f, PULL - 4, SHUT)
    return P_OPEN[0] * front, P_OPEN[1] * back, max(P_OPEN[2] * side, slot), max(P_OPEN[3] * side, slot)


def tip(i, amount, along_=.85, over=0.0):
    """A point on a flap, in the room (the box is turned by half)."""
    e, l = 3.95 * amount, (BD / 2 - .003) * along_
    x, y, z = {0: (0, -BD / 2 + l * math.cos(e), l * math.sin(e)), 2: (-BW / 2 + l * math.cos(e), 0, l * math.sin(e)), 3: (BW / 2 - l * math.cos(e), 0, l * math.sin(e))}[i]
    return O + Vector((-x, -y, BH + z + over))


def robot_at(f):
    now, n = cut(f), f - C[cut(f)]
    if now == "lid":                                                       # legs and hips go through the floor, nobody sees it behind the cardboard
        down = ease(f, DUCK, DUCK + 16)
        gone = ease(f, SHUT - 6, SHUT)
        a, r = dict(robot.hang), Vector((0, .05, -.62 - .52 * down))
        spot, turn = O + Vector((0, -.05, 0)), math.pi
        Wd = where(spot, turn)
        a["spine"], a["chest"] = X(.04), X(.04)
        a = look(robot, a, r, Wd, between(f, [(1, O + Vector((.5, 4, 1.7))), (C["lid"] + 7, O + Vector((-2.5, 4, 1.7)))], 7), .7, .5, 0)
        am = flaps(f)
        for k, i in (("L", 3), ("R", 2)):                                  # it faces the camera: its left is -X, the flap the box calls right
            sd = 1 if k == "L" else -1
            rtv02.grip(robot, k, .3)
            rim = O + Vector((-sd * .50, .12, BH + .08))
            hold = rim.lerp(tip(i, am[i], .92) + Vector((0, .1, 0)), ease(f, C["lid"] + 6, DUCK - 1))
            inside = O + Vector((-sd * .22, .1, .75))
            p = hold.lerp(inside, ease(f, DUCK + 12, DUCK + 19))
            if k == "R" and f >= GRAB - 8:                                 # one hand comes out once more, for the last flap
                out_ = ease(f, GRAB - 8, GRAB + 2)
                p = inside.lerp(O + Vector((.0, .18, BH + .26)), out_)
                flap = tip(0, am[0], .95, .02)
                flap = Vector((flap.x, min(flap.y, O.y + BD / 2 - .06), max(flap.z, BH + .10)))         # over the edge, never through the cardboard
                p = p.lerp(flap, ease(f, GRAB + 2, PULL - 4))
                p = p.lerp(O + Vector((0, 0, .70)), gone)
            a = reach(robot, f, a, r, Wd, k, p, 1, (sd * .15, .35, .9), None, pole=(sd, .3, -.5))
        return a, r, spot, turn
    spot, turn = RSPOT.copy(), math.pi / 2 + .10 * ease(f, HALT, HALT + 12)
    if f < HALT + 8:
        a, r = GAIT.at(T0 + min(f - 1, HALT - 1) / 24 * PACE)
        r = Vector((r.x * .5, 0, r.z))
        a, r = motion.mix(robot, (a, r), (dict(robot.hang), Vector()), ease(f, HALT - 4, HALT + 8))
        spot.x -= pushed(f)
    else:
        a, r = dict(robot.hang), Vector((0, 0, .005 * math.sin(f * .12)))
    Wd = where(spot, turn)
    lean = 1 - ease(f, HALT + 4, HALT + 18)
    bow = ease(f, HALT + 4, HALT + 12) * (1 - ease(f, EMPTY + 14, EMPTY + 26))
    jolt = math.exp(-max(f - HIT, 0) * .22) * (f >= HIT)
    a["spine"], a["chest"] = X(.16 * lean + .10 * bow - .05 * jolt), X(.16 * lean + .14 * bow - .07 * jolt)
    if now in ("stops", "gift"):
        see = between(f, [(1, FACE), (HALT + 4, O + Vector((0, 0, .5))), (EMPTY + 14, FACE), (KEPT + 6, FACE + Vector((-.4, .1, -.2))), (HIT + 8, FACE)], 9)
    else:                                                                  # the sticker, itself, the box
        see = between(f, [(1, FACE), (SAYS + 14, spot + Vector((1.2, .5, 1.1))), (SAYS + 32, O + Vector((0, 0, 1.15)))], 8)
    a = look(robot, a, r, Wd, see, 1 if now != "rule" else .6, 1.0, 0)
    a["head"] = X(-.16 * jolt) @ a["head"]
    for k, sd in (("L", 1), ("R", -1)):
        rtv02.grip(robot, k, -.6 * lean)
        if lean:
            a = reach(robot, f, a, r, Wd, k, Vector((spot.x + .98 - .06, O.y - sd * .40, .92)), lean, (.75, 0, .65), None, pole=(sd, .4, -.6))
    if now == "rule":                                                      # one word, one finger
        rtv02.grip(robot, "R", .5)
        q = Wd.inverted()
        up = Vector((-.05, -.36, 1.96))
        chest = Vector((-.05, -.52, 1.28))
        down = q @ (O + Vector((-.35, .1, 1.22)))
        p = up.lerp(chest, ease(f, SAYS + 14, SAYS + 24)).lerp(down, ease(f, SAYS + 32, SAYS + 42))
        way_ = Vector((.25, .25, .9)).lerp(Vector((.6, .5, .2)), ease(f, SAYS + 14, SAYS + 24)).lerp(Vector((.1, -.8, -.6)), ease(f, SAYS + 32, SAYS + 42))
        a = motion.touch(robot, f, a, r, "R", p, ease(f, C["rule"] - 6, SAYS + 2), way_, (-1, .2, -.4))
    return a, r, spot, turn


def palm_at(f):
    """Middle of his open palm in his own space."""
    return Vector((.07, -.42, 1.37 + .006 * math.sin(f * .1)))


def wind_at(f):
    now = cut(f)
    Wd = where(WSPOT, WTURN)
    robo = RSPOT + Vector((0, 0, 1.75))
    if now == "stops":                                                     # sees nothing: he listens where it comes from
        see = between(f, [(1, (.6, 5, 1.7)), (14, (-2, 4.0, 1.4)), (HALT - 2, O + Vector((0, 0, 1.0))), (EMPTY + 10, robo)], 8)
        a, r = stand(wind, f, Wd, see, -.03 * ease(f, HALT, HALT + 6) * (1 - ease(f, HALT + 20, HALT + 30)), 3)
        a["head"] = a["head"] @ Yt(.12 * ease(f, HALT + 6, HALT + 16))
        return windman.carry(wind, a, .8), r, WSPOT, WTURN
    out_ = ease(f, C["gift"] - 4, C["gift"] + 10)
    puff = ease(f, BLOW - 12, BLOW - 2) * (1 - ease(f, BLOW - 1, BLOW + 4))     # breathes in, blows
    push = ease(f, BLOW - 1, BLOW + 4) * (1 - ease(f, BLOW + 14, BLOW + 26))
    a, r = stand(wind, f, Wd, robo if now != "gift" else between(f, [(1, robo), (C["gift"] + 4, Wd @ palm_at(f)), (KEPT + 6, robo)], 8), .05 * push - .03 * puff, 3)
    a["chest"] = X(-.10 * puff + .12 * push) @ a["chest"]
    a = windman.carry(wind, a, .8)
    gone = ease(f, HIT + 12, HIT + 28)
    hands.shape(wind, "L", open=.75 * out_ * (1 - gone))
    a = motion.touch(wind, f, a, r, "L", palm_at(f) + Vector((-.02, -.085, -.012)), out_ * (1 - gone), (-.15, -1, .10), (.7, .2, -1), palm=(0, 0, 1))
    return a, r, WSPOT, WTURN


ROUND = {wind: (1.85, .20, 3), dad: (-1.20, -.05, 1), lad: (1.05, -.35, 4), pho: (-1.95, .45, 5)}      # where the four stand at the end


def watch(h, f):
    x, y, i = ROUND[h]
    spot = Vector((O.x + x, O.y + y - .15, 0))
    turn = to(spot, O + Vector((0, .75, 0)))
    turn = turn if h is not lad else math.pi + .25
    other = {wind: lad, lad: wind, dad: pho, pho: dad}[h]
    ox, oy, _ = ROUND[other]
    see = between(f, [(1, O + Vector((0, 0, 1.35))), (DUCK + 10, O + Vector((0, 0, 1.0))), (NARR + 4 + 3 * (i % 3), (O.x + ox, O.y + oy, 1.6 if other is not pho else 1.1))], 9)
    a, r = stand(h, f, where(spot, turn), see, .10 * ease(f, BACK, BACK + 14) * (1 - ease(f, NARR, NARR + 10)), i)
    if h is wind:
        a = windman.carry(wind, a, .8)
    return a, r, spot, turn


blast = None
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    M, Wr = put(robot, f, *robot_at(f))
    if now == "lid":
        for h in ROUND:
            put(h, f, *watch(h, f))
    else:
        put(wind, f, *wind_at(f))
        for h in (lad, dad, pho):
            put(h, f, motion.idle(h, f, 0), Vector(), Vector((0, 0, -60)), 0)
    box["fold"](f, flaps(f))
    shake = .012 * math.sin(n * 1.3) * (DUCK < f < DUCK + 14) + .02 * math.exp(-max(f - SHUT, 0) * .3) * math.sin((f - SHUT) * 1.5) * (f >= SHUT)
    key(box["root"], f, location=O + Vector((-pushed(f) + shake, 0, 0)), rotation_euler=(0, 0, math.pi))
    # The sticker: on his palm, through the air, on the lid.
    key(stuck, f, hide_render=f < HIT)
    flying = now == "gift" and C["gift"] <= f < HIT
    show(flier, flying, f)
    brow, front_ = forehead(M, Wr)
    Ww = where(WSPOT, WTURN)
    lies = Ww @ (palm_at(f) + Vector((0, -.05, .022)))
    if flying:
        go = min(max((f - BLOW) / (HIT - BLOW), 0), 1)
        ahead = (brow - lies).normalized()
        at = lies.lerp(brow, go) + Vector((0, 0, .22 * math.sin(math.pi * go)))
        face_ = Vector((0, .35, 1)).normalized().lerp(front_, ease(go, .3, 1)).normalized() if go else Vector((0, .45, 1)).normalized()
        roll = 2 * math.pi * go
        up = (Vector((0, 0, 1)) * math.cos(roll) + Vector((0, 1, 0)) * math.sin(roll)) if go else Vector((-.2, -1, .3))
        up -= up.dot(face_) * face_
        pin(flier, f, at - up.normalized() * .06, face_, up)
    if blast is None:
        lips = Ww @ Vector((0, -.22, 1.50))
        goal = Vector((RSPOT.x + .30, RSPOT.y, 1.98))
        curves = [[lips.lerp(goal, v) + Vector((0, .05 * i * math.sin(math.pi * v) + .03 * math.sin(v * 7 + i), .16 * math.sin(math.pi * v) + .045 * i * v)) for v in (x / 24 for x in range(25))] for i in (-2, -1, 0, 1, 2)]
        blast = fx.Wind(curves, width=.016, speed=1.5, long=.8, seed=3, name="blow")
    blast.at(f, ease(f, BLOW - 2, BLOW + 3) * (1 - ease(f, HIT + 2, HIT + 12)) if now == "gift" else 0)
    for c in haze:
        c.at(f, .85)
    wisp.at(f, .45, Vector((.9 if now != "lid" else 2.4, -1.3, .1)), (.2, 0, 1))
    eye, target, lens = {"stops": lambda: (lerp((-.10, 6.6, 1.50), (-.16, 6.2, 1.50), u), (-.42, .5, 1.12), 35),
                         "gift": lambda: (lerp((-.10, 5.3, 1.62), (-.14, 5.0, 1.64), u), (-.16, .5, 1.52), 38),
                         "rule": lambda: (lerp((.75, 3.3, 1.75), (.62, 3.1, 1.75), u), (-1.45, .50, 1.62), 38),
                         "lid": lambda: (lerp((-.10, 6.5, 1.62), (-.10, 6.0, 1.56), u), (-.18, .4, 1.05), 36)}[now]()
    shot(cam, f, eye, target, lens)
    place["light"](f, eye, target)

a, b = max(C["lid"], frames[0]), frames[-1]
for q in ([(f, f) for f in frames if f >= a] if want and "-" not in want[0] else [(a, b)]):
    if q[0] <= q[1]:
        primm.coat(lad, *q)
for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1)
motion.speak(wind.face, talk("213b_0"), KEPT)
for f, v in ((EMPTY + 20, 0), (EMPTY + 30, .9), (KEPT - 4, .9), (KEPT, 0), (HIT + 6, 0), (HIT + 14, 1)):
    wind.face.set(f, smile=v)
for f, v in ((BLOW - 13, 0), (BLOW - 6, .5), (BLOW - 2, .8), (HIT, .8), (HIT + 5, 0)):
    wind.face.set(f, o=v)
for h in (dad, lad):
    h.face.set(SHUT + 4, smile=0), h.face.set(SHUT + 14, smile=.9)
pho.face.set(SHUT + 2, calm=1, happy=0), pho.face.set(SHUT + 12, happy=1)
for h, at in {dad: (C["lid"] + 14, NARR + 6), lad: (C["lid"] + 26, NARR + 14)}.items():
    for f in at:
        motion.blink(h.face, f)
for f, g, x in ((1, 1, 0), (HALT + 2, 1, 0), (HALT + 8, 1, -.8), (HALT + 14, 1, .8), (EMPTY, 1, 0), (HIT, 1, 0), (HIT + 8, 1, -.8), (HIT + 14, 1, .8), (HIT + 20, 1, -.8), (HIT + 26, 1, 0), (C["lid"], 1, 0), (C["lid"] + 7, 1, .8), (DUCK, 1, 0)):
    rtv02.scan(robot, f, glow=g, spot=x)
jumps(cam, cam.data, place["key"], *place["rims"], flier, *(h.rig for h in (lad, dad, wind, pho, robot)))
sounds = [("board/music/two_box", 1, .30), ("fx/hall", 1, .10), ("board/fx/roll", 1, .5, HALT + 4), ("fx/heavy", 14, .35), ("fx/heavy", 34, .35), ("board/213a_0", EMPTY, 1.0), ("board/213b_0", KEPT, 1.0),
          ("fx/sniff", BLOW - 14, .25), ("board/fx/wind", BLOW, .45, BLOW + 18), ("board/fx/slap", HIT, .8), ("fx/beep", HIT + 10, .4), ("board/213c_0", SAYS, 1.0), ("board/fx/tap", C["lid"] + 2, .5),
          ("board/fx/tap", DUCK + 18, .5), ("board/fx/tap", BACK + 8, .5), ("board/fx/lid", SHUT - 8, .8), ("board/213c_1", NARR, 1.0)]
render(out, C["stop"] - 1, sounds, want)
