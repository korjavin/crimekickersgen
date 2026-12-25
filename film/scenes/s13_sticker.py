"""Scene 13 after s12.py (13b, 13c): blender -b --python scenes/s13_sticker.py -- <out dir> [half] [first-last | frame frame ...]
Tiny Marcel climbs the boss's tie and leaves the sticker on the boss's chest; the robot obeys the rule and boxes the boss; the buyers go cold."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s12a_extras import R, ROW, SEAT, STAGE, Quaternion, Vector, X, Yt, Zt, away, begin, between, facing, look, onto, pick, put, sit, stance, talk_time, to, where
import hands, kit, mocap, motion, things
from heroes import boss, daughter, rtv02, tiebi
from scene import ease, jumps, key, lerp, render, shot, steps

out, want, place = begin(sys.argv, ("lady", "suit", "jumper", "grey", "purple"))
C = dict(run=1, climb=45, order=170, catch=246, fold=322, cold=412, stop=492)
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
people = place["people"]
dad, girl, chief, robot = tiebi.build(), daughter.build(), boss.build(), rtv02.build()
old, new = things.stick(dad, "T-04"), things.stick(chief, "T-04", width=.32, z=1.40)
card = things.sticker("T-04")
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
RUN = mocap.Move("16_35")
TINY, CHIEF, TURN = .085, Vector((-.48, 5.55, STAGE)), R(-6)               # as at the end of s12.py
FLOOR = Vector((.34, 2.70, 0))
BOX = Vector((1.35, 6.0, STAGE))                                          # the robot has put the box back on the stage
place["box"].location = BOX
desk = kit.box("console", (-.19, .19), (-.16, .16), (0, .34), kit.toon("console", kit.hexc("#5b5d68")))
desk.location, desk.visible_shadow = (1.95, 5.33, STAGE), False
things.button("ALL").location = desk.location + Vector((0, 0, .34))

# The sticker on the boss is small when tiny Marcel presses it on and springs to its full size.
new.shape_key_add(name="Basis")
small = new.shape_key_add(name="small")
mid = sum((v.co for v in new.data.vertices), Vector()) / len(new.data.vertices)
SPOT = Vector((.0, min(v.co.y for v in new.data.vertices), 1.40))         # where he presses it on
for v, k in zip(new.data.vertices, small.data):
    k.co = SPOT + (v.co - mid) * TINY + Vector((0, -.004, 0))
small.slider_min, small.slider_max = -.3, 1

LEAP = 34
UP, PEEL, SLAP, OFF, SEES = (C["climb"] + n for n in (0, 42, 58, 66, 84))  # climbs; takes the sticker off; presses it on; jumps; the boss looks down
LINE, ORDER, NARRATOR = C["catch"] + 24, C["order"] + 24, C["cold"] + 20
CLANG, SHUT = C["fold"] + 26, C["fold"] + 68


def chief_at(f):
    now, n = cut(f), f - C[cut(f)]
    a, r = motion.idle(chief, f, f / 24), Vector()                         # no recorded sway: somebody climbs on him
    spot, turn = CHIEF, TURN
    W = where(spot, turn)
    if now == "fold":
        return boxed_at(f)
    if now == "catch":
        spot, turn = CHIEF, TURN + .10
        W = where(spot, turn)
        fear = ease(n, 4, 14)
        shake = .012 * math.sin(f * 1.7) * fear
        a["spine"], a["chest"] = X(.06) @ Yt(.05 * fear), X(-.04 * fear) @ Yt(.07 * fear + shake * .5)
        aim = between(f, [(1, (1.2, 5.7, 2.3)), (LINE - 2, (.2, -2, 1.7)), (LINE + 22, (1.0, 5.4, 2.4)), (LINE + 34, (.0, -2, 1.7))], 6)
        a = look(chief, a, r, W, aim, .85, .8, .1)
        for sd, k in ((1, "L"), (-1, "R")):                                # palms up: "wait!"
            hands.shape(chief, k, open=.9 * fear)
            a = motion.touch(chief, f, a, r, k, (sd * .34 + shake, -.34, 1.36 + shake), fear, (sd * .15, -.25, 1), (sd * .7, .2, -1), palm=(0, -1, 0))
        return a, r, spot, turn
    # he looks for Marcel over the heads of the people, then down at himself
    seek = [(1, (-3, -1, .8)), (C["run"] + 16, (2.5, -1, .6)), (UP + 8, (-2.5, -2, 1.0)), (UP + 34, (2.0, -2, .8)), (UP + 52, (-1.0, -2, 1.0))]
    a = look(chief, a, r, W, between(f, seek, 10), .8, .7, .04)
    down = ease(f, SEES, SEES + 8)
    if down:
        a["neck"], a["head"] = a["neck"].slerp(X(.22), down), a["head"].slerp(X(.42), down)
    tickle = math.exp(-max(f - SLAP, 0) * .25) * (f >= SLAP)
    a["chest"] = X(-.05 * tickle) @ a["chest"]
    hip = ease(f, SEES + 10, SEES + 22)
    for sd, k in ((1, "L"), (-1, "R")):                                    # hands go up beside the sticker, do not dare to touch it
        if hip:
            hands.shape(chief, k, open=.9 * hip)
            a = motion.touch(chief, f, a, r, k, (sd * .27, -.30, 1.42), hip, (-sd * .15, -.2, 1), (sd, .2, -.8), palm=(-sd, 0, 0))
    return a, r, spot, turn


def boxed_at(f):
    """In the box on his back, head at the robot's right, legs over the short side; the lid folds him in."""
    n = f - C["fold"]
    kick = 1 - ease(f, CLANG, CLANG + 6)
    fold = ease(f, SHUT - 24, SHUT - 8)
    a, r = motion.idle(chief, f, f / 24), Vector((0, 0, 0))
    lean = 1.02 + .10 * fold
    a["hips"] = X(-lean)
    a["spine"] = a["chest"] = X(.16 + .12 * fold)
    a["neck"], a["head"] = X(.30), Zt(-.55 * (1 - fold) + .25 * math.sin(n * .3) * (1 - fold)) @ X(.25 + .2 * fold)
    for sd, k in ((1, "L"), (-1, "R")):
        w = math.sin(n * .75 + (0 if sd > 0 else math.pi)) * kick
        a["thigh." + k] = Vector((sd * .10, -1, .62 + .12 * w)).lerp(Vector((sd * .08, -.35, 1)), fold)
        a["shin." + k] = Vector((sd * .06, -1, -.10 + .45 * w)).lerp(Vector((sd * .04, -.35, -1)), fold)
        a["foot." + k] = Vector((sd * .15, -.45, 1)).lerp(Vector((0, -1, -.2)), fold)
        up = Vector((sd * .5, -.75, .75 + .35 * w))
        a["arm." + k], a["fore." + k] = up.lerp(Vector((sd * .3, -.6, -.5)), fold), Vector((sd * .15, -.4, 1 + .3 * w)).lerp(Vector((-sd * .5, -1, 0)), fold)
        a["hand." + k] = a["fore." + k]
        hands.shape(chief, k, open=.8 * (1 - fold))
    hip = chief.joints["hips"][0]
    return a, r, BOX + Vector((-.17 - .02 * fold, 0, .19 - hip[2] - .16 * ease(f, SHUT - 16, SHUT) - .30 * ease(f, SHUT - 20, SHUT - 5))), R(90)


def lid_angle(f):
    a, b = R(-105), R(-47)                                                 # b: the lid lies on his shins
    first = a + (b - a) * ease(f, CLANG - 14, CLANG) ** 1.7
    again = R(9) * abs(math.sin((f - CLANG) * .5)) * math.exp(-(f - CLANG) * .10) if f > CLANG else 0
    return first - again * (f < SHUT - 26) + (0 - b) * ease(f, SHUT - 24, SHUT) ** 1.3


def bot_at(f):
    now, n = cut(f), f - C[cut(f)]
    a, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    if now in ("run", "climb", "order"):                                   # empty hand still in the air; finds the sticker again
        want_ = to(FLOOR, CHIEF)
        go = ease(n, 26, 60) if now == "order" else 0
        start = R(-68)
        turn = start + (want_ - start) * go
        W = where(FLOOR, turn)
        lift = 1 - ease(n, 12, 34) if now == "order" else 1
        rtv02.grip(robot, "R", .45 * lift)
        a["spine"], a["chest"] = X(.22 * lift), X(.26 * lift)
        a = motion.touch(robot, f, a, r, "R", (-.18, -.92, 1.45), lift, (0, -1, .25), (-.4, .3, -1))
        aim = between(f, [(1, W @ Vector((-.18, -.92, 1.2))), (C["order"] + 12, CHIEF + Vector((0, 0, 1.4)))], 9)
        a = look(robot, a, r, W, aim, 1, 1.2, 0)
        for k, p in (("L", 0), ("R", math.pi)):
            lifts = max(0, math.sin((n - 26) / 34 * math.tau * 1.5 + p)) if now == "order" and 26 < n < 60 else 0
            a = stance(robot, a, r, {"L": (0, 0, .07 * lifts * (k == "L"), 0, 0), "R": (0, 0, .07 * lifts * (k == "R"), 0, 0)}) if lifts else a
        return a, r, FLOOR, turn
    if now == "catch":                                                     # beside him: the hand comes down on the shoulder
        spot, turn = CHIEF + Vector((1.22, .27, 0)), R(-48)
        W = where(spot, turn)
        come = ease(n, -4, 14)
        a["spine"], a["chest"] = X(.16 + .22 * come) @ Yt(-.10 * come), X(.10 + .20 * come) @ Yt(-.10 * come)
        a = look(robot, a, r, W, CHIEF + Vector((0, -.1, 1.55)), 1, 1.0, 0)
        rtv02.grip(robot, "R", -.7 * (1 - ease(n, 10, 18)) + .30 * ease(n, 10, 18))
        a = motion.touch(robot, f, a, r, "R", W.inverted() @ (CHIEF + Vector((.16, -.03, 1.56))), .35 + .65 * come, (-.35, -.9, -.35), (-.6, .3, .2))
        return a, r, spot, turn
    # behind the box, both hands on the lid
    spot = Vector((1.35, 7.12, STAGE))
    W = where(spot, 0)
    q = lid_angle(f)
    push = ease(f, SHUT - 26, SHUT - 2)
    bend = .18 + .30 * ease(f, CLANG - 14, CLANG) + .30 * push - .35 * ease(f, SHUT + 6, SHUT + 18)
    a["spine"], a["chest"] = X(.45 * bend), X(.55 * bend)
    tilt = .30 * ease(f, CLANG + 6, CLANG + 12) * (1 - ease(f, SHUT - 30, SHUT - 24))    # puzzled: why does it not shut?
    a["head"] = Yt(tilt) @ X(.35)
    r.y -= .30 * ease(f, CLANG - 14, CLANG) + .12 * push
    r.z -= .05 * push
    a = stance(robot, a, r, {"L": (0, -.10, 0), "R": (0, -.10, 0)})
    let = ease(f, SHUT + 4, SHUT + 14)
    for sd, k in ((1, "L"), (-1, "R")):
        rtv02.grip(robot, k, -.35)
        reach_ = .40                                                       # how far from the hinge he holds it
        top = BOX + Vector((sd * .30, .36 - math.cos(q) * reach_ - .15 * math.sin(q), .58 - math.sin(q) * reach_ + .15 * math.cos(q)))
        a = motion.touch(robot, f, a, r, k, W.inverted() @ top, 1 - let, (0, -1, -.35), (sd, .2, .1))
    return a, r, spot, 0


def dad_at(f, chest):
    """Tiny Marcel: (aims, root, spot, turn). chest(p): a point on the boss's chest in the room."""
    if f <= LEAP:
        a, r = RUN.on(dad, .3 + (f - 1) / 24 * 1.35, .1)
        end = RUN.on(dad, .3 + (LEAP - 1) / 24 * 1.35, .1)[1].y
        for k in "LR":
            hands.shape(dad, k, fist=.5)
        return a, Vector((r.x, r.y - end, r.z)), CHIEF + Vector((-.36, -.19, 0)), R(66)
    if f < C["climb"]:                                                     # leaps and holds on to the trouser leg
        t = (f - LEAP) / 7
        k_ = min(t, 1)
        a = motion.idle(dad, f, 0)
        for sd, k in ((1, "L"), (-1, "R")):
            a["arm." + k], a["fore." + k] = (sd * .25, -.8, .9), (sd * .1, -.6, 1)
            a["thigh." + k], a["shin." + k] = (sd * .3, -.8 * k_ - .1, -.8), (sd * .15, .5 - .4 * k_, -1)
        p = CHIEF + Vector((-.36, -.19, 0)).lerp(Vector((-.155, -.13, .17)), k_) + Vector((0, 0, .05 * math.sin(k_ * math.pi)))
        return a, Vector(), p, R(90)
    n = f - UP
    a = motion.idle(dad, f, f / 24)
    if f <= OFF:                                                           # hand over hand up the tie
        turn_in, press = ease(f, PEEL - 2, PEEL + 6), ease(f, SLAP - 5, SLAP)
        p = min(n, PEEL - UP) / 9
        done = math.floor(p) + ease(p % 1, .25, .95)
        z = 1.085 + .042 * done
        side = -R(128) * turn_in * (1 - .72 * press)                        # swings round, so that we see the sticker on his chest
        for sd, k, ph in ((1, "L", 0), (-1, "R", 1)):
            u = (p + ph) % 2
            high = ease(u, 0, .8) if u < 1 else 1 - ease(u, 1.2, 2)
            hold = Vector((sd * .10, -.62, .35 + .75 * high))
            free = sd < 0                                                  # his right hand takes the sticker off
            if free and turn_in:
                peel = Vector((.35, -.75, -.25)).lerp(Vector((-.35, -.9, .45)), ease(f, PEEL + 6, PEEL + 12)).lerp(Vector((.0, -1, .30)), press)
                hold = hold.lerp(peel, turn_in)
            elif turn_in:                                                  # the left one keeps hold of the tie beside him
                hold = hold.lerp(Vector((1, -.15, .75)), turn_in * (1 - press))
            a["arm." + k], a["fore." + k], a["hand." + k] = hold, hold + Vector((-sd * .1, -.25, .25)), hold + Vector((0, -.1, .2))
            a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .35, -.62 - .4 * high, -.75 + .5 * high), (sd * .05, .15, -1), (sd * .3, -1, -.4)
            hands.shape(dad, k, fist=.8 * (1 - turn_in if free else 1), hold=turn_in * .8 * free)
        a["head"] = X(-.35 * (1 - turn_in)) @ Zt(0) if not turn_in else X(-.3 + .8 * turn_in * (1 - ease(f, PEEL + 6, PEEL + 12))) @ Zt(-.3 * press)
        at = chest((.012 * math.sin(p * math.pi), 0, z))
        return a, Vector((0, 0, 0)), at + Vector((0, -.021 - .008 * turn_in, 0)), TURN + math.pi + side
    t = (f - OFF) / 24                                                     # pushed off by the big sticker: falls out of the picture, arms wide
    for sd, k in ((1, "L"), (-1, "R")):
        w = math.sin(f * 1.3 + sd)
        a["arm." + k], a["fore." + k] = (sd, -.2, .6 + .3 * w), (sd * .7, -.3, 1)
        a["thigh." + k], a["shin." + k] = (sd * .5, -.6 + .3 * w * sd, -.8), (sd * .2, .4, -1)
    at = chest((0, 0, 1.254)) + Vector((-.45 * t, -.021 - .50 * t, .55 * t - 3.2 * t * t))
    return a, Vector(), at, TURN + math.pi - R(36) - 3 * t


def girl_at(f):
    a = motion.idle(girl, f, f / 24)
    a = look(girl, a, Vector(), where((-.62, 1.60, 0), R(150)), between(f, [(1, (-.2, 1.2, 0)), (C["order"] + 20, CHIEF + Vector((0, 0, 1.4)))], 10), 1, 1.2, .3)
    return a, Vector(), Vector((-.62, 1.60, 0)), R(150)


def guest_at(name, f):
    i = list(people).index(name)
    now, n = cut(f), f - C[cut(f)]
    h, (x, y) = people[name], SEAT[name]
    W = where((x, y, 0), facing(x, y))
    a, r = sit(h, f, i * 1.7, 0)
    aim = BOX + Vector((0, 0, .6)) if f >= C["fold"] else CHIEF + Vector((0, 0, 1.5))
    if now == "cold":
        aim = between(f, [(1, aim), (C["cold"] + 8 + 5 * i, (x + (.85 if name in ("jumper", "lady") else -.85), y, 1.15)), (C["cold"] + 24 + 5 * i, BOX + Vector((0, 0, .6)))], 7)
        back = ease(n, 2, 12)
        a["spine"], a["chest"] = X(-.10 * back), X(-.05 * back)
        if name == "grey":                                                 # the question: a hand goes up, slowly
            up = ease(n, 30, 52)
            hands.shape(h, "L", point=up)
            a = motion.touch(h, f, a, r, "L", (.33, -.24, 1.52 + .008 * math.sin(f * 1.3)), up, (.05, -.12, 1), (.9, .1, -.6), palm=(0, -1, 0))
    a = look(h, a, r, W, aim, 1, 1.2, .25)
    return a, r, Vector((x, y, 0)), facing(x, y)


SEEN = dict(run="cd", climb="cd", order="rg", catch="cr", fold="cr", cold="")
at_chest = dict(z=[(z, things._front(chief)(0, z)) for z in (1.0 + .02 * i for i in range(30))])


def depth(z):
    """How far forward tie and shirt reach at a height."""
    i = min(max((z - 1.0) / .02, 0), 28.99)
    a, b = at_chest["z"][int(i)][1], at_chest["z"][int(i) + 1][1]
    return a + (b - a) * (i % 1)


for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    M = None
    if "c" in SEEN[now] and not (now == "fold" and f >= SHUT - 4):
        a, r, spot, turn = chief_at(f)
        M = chief.pose(f, a, r)
        put(chief, f, spot, turn)
        W = where(spot, turn)
        chest = lambda p: onto(W, M, chief, "chest", (p[0], depth(p[2]), p[2]))
    else:
        away(chief, f)
    if "d" in SEEN[now] and f < OFF + 20:
        a, r, spot, turn = dad_at(f, chest)
        D = dad.pose(f, a, r)
        put(dad, f, spot, turn, TINY)
        hand = where(spot, turn, TINY) @ D["hand.R"] @ Vector((0, .12, 0))
    else:
        away(dad, f)
    for h, at, k in ((robot, bot_at, "r"), (girl, girl_at, "g")):
        if k in SEEN[now]:
            a, r, spot, turn = at(f)
            h.pose(f, a, r)
            put(h, f, spot, turn)
        else:
            away(h, f)
    for name, h in people.items():
        a, r, spot, turn = guest_at(name, f)
        h.pose(f, a, r)
        put(h, f, spot, turn)
    held = PEEL + 6 <= f < SLAP
    key(old, f, hide_render=f >= PEEL + 6)
    for o in card.children_recursive:
        key(o, f, hide_render=not held)
    if held:
        key(card, f, location=hand + Vector((0, -.004, -.006)), scale=(TINY,) * 3, rotation_euler=(0, .3 * (1 - ease(f, SLAP - 6, SLAP)), TURN))
    t = f - SLAP - 2
    key(small, f, value=1 if t <= 0 else 1 - ease(t, 0, 5) - .16 * math.sin(max(t - 4, 0) * .9) * math.exp(-max(t - 4, 0) * .22))
    for o in (new, *[c for c in chief.rig.children if c.name.startswith(new.name + ".")]):
        key(o, f, hide_render=f < SLAP)
    key(place["lid"], f, rotation_euler=(lid_angle(f), 0, 0))
    bang = .02 * math.sin(f * 2.6) * sum(math.exp(-(f - b) * .35) * (f >= b) for b in (CLANG, SHUT))
    look_ = {"run": lambda: (lerp((-1.02, 4.72, .76), (-.86, 4.72, .80), u), lerp((-.92, 5.42, .70), (-.68, 5.5, .80), ease(n, 0, 34)), 32),
             "climb": lambda: (lerp(lerp((-.62, 4.72, 1.84), (-.60, 4.76, 1.98), ease(f, UP, PEEL)), (-.60, 4.02, 2.12), ease(f, SLAP + 3, SEES)),
                               lerp(lerp((-.51, 5.5, 1.80), (-.52, 5.5, 1.99), ease(f, UP, PEEL)), (-.49, 5.5, 2.17), ease(f, SLAP + 3, SEES)), 42),
             "order": lambda: (lerp((-.02, 5.05, 1.62), (-.10, 4.75, 1.70), u), lerp((.20, 2.7, 1.42), (.24, 2.7, 1.62), ease(n, 4, 30)), 32),
             "catch": lambda: (lerp((-.10, 3.45, 1.95), (-.10, 3.70, 1.98), u), (-.02, 5.6, 2.10), 38),
             "fold": lambda: (lerp((1.95, 2.65, 1.95), (1.90, 2.95, 1.90), u), (1.42, 6.2, 1.66 + bang), 32),
             "cold": lambda: (lerp((1.05, 2.75, 1.42), (1.20, 2.35, 1.40), u), (2.02, -.5, 1.0), 36)}[now]()
    shot(cam, f, *look_)
    way = {"order": (-.50, -.55, -.68), "cold": (-.35, -.62, -.70)}.get(now, (-.42, .72, -.75))
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

# ---------- faces ----------
motion.speak(chief.face, talk_time("board/13b_0"), LINE)
for f, v in ((1, dict(scared=0, down=0)), (SEES - 2, dict(scared=0, down=0)), (SEES + 4, dict(scared=0, down=1)), (SEES + 16, dict(scared=0, down=1)), (SEES + 21, dict(scared=1, down=.6)), (C["order"], dict(scared=1, down=0))):
    chief.face.set(f, **v)
for f in (UP + 20, SEES + 10, C["catch"] + 12, LINE + 38):
    motion.blink(chief.face, f)
for f, v in ((1, dict(scared=0, down=0)), (PEEL - 4, dict(down=0)), (PEEL + 2, dict(down=1)), (PEEL + 10, dict(down=0)), (OFF, dict(scared=0)), (OFF + 3, dict(scared=1))):
    dad.face.set(f, **v)
for f, v in ((1, dict(happy=.3, amazed=0)), (C["order"] + 24, dict(happy=0, amazed=1))):
    girl.face.set(f, **v)
for i, (name, p) in enumerate(people.items()):
    for f, v in ((C["cold"], .35), (C["cold"] + 40, .35), (C["cold"] + 48, 0 if name == "grey" else .5)):
        p.face.set(f, shocked=v)
    for k in range(3):
        motion.blink(p.face, C["cold"] + 12 + 5 * i + 27 * k)
for f, g, x in ((1, .6, 0), (C["order"] + 10, .6, 0), (C["order"] + 16, 1, 0), (C["order"] + 20, 1, -.8), (C["order"] + 26, 1, .8), (C["order"] + 32, 1, 0), (C["fold"] + 8, 1, 0), (CLANG + 6, .7, 0), (CLANG + 12, 1, -.8), (CLANG + 20, 1, .8), (CLANG + 26, 1, 0), (C["cold"], .6, 0)):
    rtv02.scan(robot, f, glow=g, spot=x)
jumps(cam, cam.data, sun, *(h.rig for h in (dad, girl, robot, chief, *people.values())))

sounds = [("board/music/sticker", 1, .60), ("fx/hall", 1, .5), *[("fx/step", 3 + 6 * i, .3) for i in range(6)], ("board/fx/tap", LEAP + 6, .5), *[("board/fx/tap", UP + 8 + 9 * i, .35) for i in range(4)], ("board/fx/slap", SLAP, .8), ("board/fx/grow", SLAP + 1, .5, SLAP + 26),
          ("board/fx/shrink", OFF + 2, .3, OFF + 22), ("fx/beep", C["order"] + 14, .5), ("s12_robot", ORDER, 1.0), ("fx/heavy", C["order"] + 34, .4), ("fx/heavy", C["order"] + 50, .4), ("fx/heavy", C["catch"] + 1, .45), ("board/fx/tap", C["catch"] + 14, .8),
          ("board/13b_0", LINE, 1.0), ("board/fx/clang", CLANG, .9), ("fx/creak", CLANG + 14, .5), ("board/fx/lid", SHUT - 3, .9), ("board/13c_0", NARRATOR, 1.0)]
render(out, C["stop"], sounds, want)
