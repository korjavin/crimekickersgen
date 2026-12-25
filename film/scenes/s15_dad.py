"""Scene 15, Dad: blender -b --python scenes/s15_dad.py -- <out dir> [half] [first-last | frame frame ...]
The ruined hall in the sun. He is afraid that she is afraid of him; she straightens a beret that she does not have; he straightens his own, grows calm and is himself again, without a machine. A hug."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s14b_extras import GIANT, K, RUBBLE, Beams, Heap, Roof, begin, laid, lamps_off, litter
from s12a_extras import R, Quaternion, Vector, X, Yt, Zt, between, look, pick, put, stance, talk_time, where

import fx, hands, kit, mocap, motion
from heroes import daughter, tiebi
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv, True)
C = dict(face=1, beret=119, his=235, size=361, hug=475, stop=690)
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
dad, girl = tiebi.build(), daughter.build()
roof, light, heap = Roof(), Beams(), Heap()
for name, o in roof.pieces.items():
    o.location, o.rotation_quaternion = laid(name)
heap.lie(1), heap.glow(1, 0)
roof.broken(0)
litter(RUBBLE)
lamps_off(1)
snow = fx.Snow((0, 2.4, .1), (3.8, 3.0, 6), 260, .020, wind=(.10, 0))
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
HER, HIM = Vector((0, .45, 0)), Vector((0, 1.32, 0))      # HIM: where he kneels at his own size
FINGERS, SAY = C["beret"] + 44, C["beret"] + 78
TUG, CALM = C["his"] + 42, C["his"] + 74
SHRINK, SMALL_ = C["size"] + 14, C["size"] + 56
MEET, DAD, NOTE = C["hug"] + 15, C["hug"] + 38, C["hug"] + 78
RUN = mocap.Move("16_35")
CROOKED = .24


def bow(f, back=0.0):
    """A giant on his knees and hands, his face down before her. back 0..1: he shrinks away from her."""
    J, a = dad.joints, motion.idle(dad, f, f / 24)
    T = (Vector(J["shin.L"][0]) - Vector(J["thigh.L"][0])).length
    breath = .012 * math.sin(f * .11)
    hip = .30 + .05 * back
    d = (hip - .080) / T
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = Vector((s * .34, -math.sqrt(1 - d * d), -d)), Vector((s * .08, 1, -.02)), Vector((s * .05, .55, -1))
    r = Vector((0, .16 + .10 * back, hip - J["thigh.L"][0][2]))
    a["hips"], a["spine"], a["chest"], a["neck"] = X(.85 - .12 * back), X(1.22 - .15 * back + breath), X(1.32 - .18 * back + breath), X(.80 - .15 * back)
    return a, r


def upright(f, lean=0.0):
    """Both knees on the floor, his own size."""
    J, a = dad.joints, motion.idle(dad, f, f / 24)
    T = (Vector(J["shin.L"][0]) - Vector(J["thigh.L"][0])).length
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = Vector((s * .22, -.12, -1)), Vector((s * .10, 1, -.02)), Vector((s * .05, .55, -1))
    a["spine"], a["chest"] = X(.06 + lean * .5), X(.05 + lean + .012 * math.sin(f * .11))
    return a, Vector((0, .02, -(J["thigh.L"][0][2] - T * .97 - .075)))


def on_floor(f, a, r, k, much=1.0):
    s = 1 if k == "L" else -1
    hands.shape(dad, k, open=.4 * much)
    return motion.touch(dad, f, a, r, k, (s * .36, -.66, .035), much, (s * .10, -1, -.12), (s, .5, .2), palm=(0, 0, -1))


def dad_at(f):
    """(aims, root, spot, turn, size)"""
    now, n = cut(f), f - C[cut(f)]
    if now in ("face", "beret", "his"):
        W = where(GIANT, 0, K)
        flinch = ease(n, 66, 82) if now == "face" else 1
        calm = ease(f, CALM - 6, CALM + 26) if now == "his" else 0
        a, r = bow(f, flinch * (1 - .5 * calm))
        a["chest"] = a["chest"] @ X(-.05 * math.sin(math.pi * ease(f, CALM - 4, CALM + 34)))     # one deep breath
        a = on_floor(f, a, r, "L")
        eye = Vector((0, HER.y, 1.06))
        a = look(dad, {**a, "head": Quaternion()}, a and r, W, eye, 0)
        dip = .12 * (1 - ease(n, 8, 24)) if now == "face" else 0
        a["neck"] = X(.80 - .15 * flinch)
        a["head"] = X(.26 + dip + .05 * flinch - .16 * calm) @ Yt((.10 if now == "face" else .07) * flinch * (1 - calm)) @ Zt(-.16 * flinch * (1 - calm))
        if now == "face":                                                  # the big hand comes, stops, goes back
            come, away_ = ease(n, 34, 54), ease(n, 66, 84)
            tremble = .004 * math.sin(f * 1.7) * ease(n, 52, 60)
            hands.shape(dad, "R", open=.5 * come * (1 - away_), fist=.75 * away_)
            p = Vector((-.36, -.66, .035)).lerp(Vector((-.13, -.84, .34)), come).lerp(Vector((-.22, -.50, .24)), away_)
            a = motion.touch(dad, f, a, r, "R", p + Vector((tremble, 0, tremble)), 1, Vector((-.1, -1, -.12)).lerp(Vector((.1, -1, .15)), come), (-1, .5, .1), palm=Vector((0, 0, -1)).lerp(Vector((.6, 0, .5)), come))
        elif now == "his":
            lift = ease(f, TUG - 16, TUG) * (1 - ease(f, TUG + 26, TUG + 44))
            fix = ease(f, TUG + 4, TUG + 18)
            tug = .010 * math.sin((f - TUG) * .8) * (TUG + 2 < f < TUG + 20)
            hands.shape(dad, "R", hold=.7 * lift, fist=.75 * (1 - lift))
            a = motion.touch(dad, f, a, r, "R", (-.22, -.50, .24), 1, (.1, -1, .15), (-1, .5, .1), palm=(.6, 0, .5))
            M = dad.pose(f, a, r)
            J = dad.joints["head"][0]
            p = M["head"] @ dad.rest["head"].inverted() @ Vector((-.125 + tug, -.085, J[2] + .225))
            a = motion.touch(dad, f, a, r, "R", p, lift, (.55, .05, .75), (-1, -.1, .0), palm=(1, .1, 0))
            dad.bend["beret"] = Quaternion((0, 1, 0), CROOKED * (1 - fix) + 2 * tug)
        else:
            a = on_floor(f, a, r, "R")
        if now != "his":
            dad.bend["beret"] = Quaternion((0, 1, 0), CROOKED)
        return a, r, GIANT, 0, K
    dad.bend["beret"] = Quaternion((0, 1, 0), 0)
    if now == "size":
        t = ease(f, SHRINK, SMALL_)
        a, r = bow(f, .5)
        a = on_floor(f, on_floor(f, a, r, "L"), r, "R")
        a["neck"], a["head"] = X(.55), X(.22)
        b, q = upright(f, .04)
        wonder = ease(f, SMALL_ + 4, SMALL_ + 14) * (1 - ease(f, SMALL_ + 28, SMALL_ + 38))
        for s, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=.4 * (1 - t) + .5 * wonder)
            b = motion.touch(dad, f, b, q, k, (s * .15, -.42, .86), wonder, (-s * .15, -1, .25), (s, .3, -.6), palm=(-s * .25, -.1, 1))
        b["neck"], b["head"] = X(.10 + .10 * wonder), X(.06 + .42 * wonder)
        a, r = motion.mix(dad, (a, r), (b, q), ease(f, SHRINK + 6, SMALL_ + 2))
        return a, r, GIANT.lerp(HIM, t), 0, K + (1 - K) * t
    lean = ease(f, MEET - 6, MEET + 10)
    a, r = upright(f, .03 * lean)
    open_ = ease(f, C["hug"] - 2, C["hug"] + 8) * (1 - ease(f, MEET - 6, MEET + 6))
    hold = ease(f, MEET - 6, MEET + 8)
    rock = .040 * math.sin((f - MEET) * .085) * ease(f, MEET + 14, MEET + 40)
    a["spine"], a["chest"] = Yt(rock * .6) @ a["spine"], Yt(rock) @ a["chest"]
    a["neck"], a["head"] = X(.26 * hold), Yt(-.08 * hold + rock) @ Zt(.42 * hold) @ X(.06 + .26 * hold)
    dad.bend["beret"] = Quaternion((0, 1, 0), .20 * ease(f, MEET + 2, MEET + 10))        # her hug knocks it askew again
    g = -(HIM.y - HUG.y)
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(dad, k, open=max(open_, .45 * hold))
        a = motion.touch(dad, f, a, r, k, (s * .46, -.46, .98), open_, (s * .35, -1, .1), (s * .8, .3, -.8), palm=(-s * .8, -.3, .4))
        pat = .012 * abs(math.sin((f - MEET) * .16)) * (k == "R") * (MEET + 20 < f < MEET + 100)
        a = motion.touch(dad, f, a, r, k, Vector((s * .035, g - .135 - pat, .80 if k == "L" else .64)), hold, (-s * .9, -.35, 0), (s, .1, -.5), palm=(-s * .15, 1, 0))
    return a, r, HIM, 0, 1


HUG = HIM + Vector((0, -.270, 0))                                          # where she stands in his arms
end = RUN.on(girl, 2, .3, .1)[1].y


def girl_at(f):
    now, n = cut(f), f - C[cut(f)]
    a, r = motion.idle(girl, f, f / 24), Vector((0, 0, -.012))
    if now != "hug":
        spot, turn = HER, math.pi
        W = where(spot, turn)
        sway = .010 * math.sin(f * .09)
        r.x = sway
        a = stance(girl, a, r, {"L": (.02, -.03, 0), "R": (-.02, .02, 0)})
        a["spine"], a["chest"] = X(.01), X(-.02 + .014 * math.sin(f * .16))
        face = Vector((0, 1.42, 1.50))
        if now == "face":
            hand = GIANT + K * Vector((-.13, -.84, .36))
            clutch = 1 - ease(n, 80, 100)
            for s, k in ((1, "L"), (-1, "R")):                             # both hands hold the hem of her sweater
                hands.shape(girl, k, fist=.55 * clutch)
                a = motion.touch(girl, f, a, r, k, (s * .055, -.175, .64), .9 * clutch, (-s * .6, -.35, -.5), (s, .5, -.3), palm=(0, 1, 0))
            a = look(girl, a, r, W, between(f, [(1, face), (44, hand), (74, face)], 10), 1, 1.0, .12)
        elif now == "beret":
            up = ease(f, FINGERS - 24, FINGERS) * (1 - ease(f, SAY + 18, SAY + 38))
            tilt = .10 * ease(f, C["beret"] + 14, C["beret"] + 30) * (1 - ease(f, FINGERS + 4, FINGERS + 22))
            push = .030 * (ease(f, FINGERS + 4, FINGERS + 10) - .6 * ease(f, FINGERS + 14, FINGERS + 18) + .6 * ease(f, FINGERS + 20, FINGERS + 27))
            a = look(girl, a, r, W, Vector((.05, 1.75, 1.42)), 1, 1.0, .12, tilt)
            hands.shape(girl, "R", point=up)
            for i in range(3):                                             # two fingers, not one
                girl.bend[f"middle{i}.R"] = girl.bend["middle%d.R" % i].slerp(girl.bend[f"index{i}.R"], up)
            M = girl.pose(f, a, r)
            J = girl.joints["head"][0]
            p = M["head"] @ girl.rest["head"].inverted() @ Vector((-.100 + push, -.135, J[2] + .185))
            t = max(0, (up - .22) / .78)                                   # up and down beside her, not across her face
            p = Vector((-.27, -.16, .74)).lerp(p, t) + Vector((-.13, -.06, 0)) * math.sin(math.pi * t)
            a = motion.touch(girl, f, a, r, "R", p, min(1, up / .22), Vector((-.15, -.35, -.9)).lerp(Vector((.62, -.10, .62)), t), (-1, -.05, -.45), palm=Vector((.9, .2, -.1)).lerp(Vector((.35, .75, -.4)), t))
        elif now == "size":
            t = ease(f, SHRINK, SMALL_)
            a = look(girl, a, r, W, Vector(lerp(tuple(face), (0, HIM.y - .1, 1.22), t)), 1, 1.0, .12)
        return a, r, spot, turn
    left = MEET - f
    if left > 0:
        go = .3 + (15 - left) / 24
        b, q = RUN.on(girl, max(go, .3), .3, .1)
        last = RUN.on(girl, .3 + 15 / 24, .3, .1)[1].y
        gap = (HUG.y - HER.y) / (RUN.on(girl, .3, .3, .1)[1].y - last)       # her steps as long as the way
        spot = HUG - Vector((0, (q.y - last) * gap, 0))
        a, r = b, Vector((q.x, 0, q.z))
        reach_ = ease(f, MEET - 12, MEET - 2)
    else:
        spot, reach_ = HUG, 1
    squeeze = ease(f, MEET - 2, MEET + 8)
    rock = .040 * math.sin((f - MEET) * .085) * ease(f, MEET + 14, MEET + 40)
    if left <= 0:
        sink = ease(f, MEET, MEET + 12)                                    # her knees give way, her head comes under his chin
        r = Vector((0, 0, -.012 - .115 * sink))
        a = stance(girl, a, r, {"L": (.02, .02, 0), "R": (-.02, .10, .04 * sink, .45 * sink)})
    a["chest"] = Yt(-rock) @ X(.10 * squeeze) @ (a["chest"] if isinstance(a.get("chest"), Quaternion) else Quaternion())
    if left <= 0:
        a["neck"], a["head"] = X(.05), Yt(-.10 * squeeze - rock) @ Zt(-1.12 * squeeze) @ X(-.04 * squeeze)
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(girl, k, open=.6 * reach_)
        a = motion.touch(girl, f, a, r, k, (s * .15, -.30, 1.02 + r.z), reach_, (-s * .15, -1, .12), (s, .3, -.4), palm=(-s, -.1, 0))
    return a, r, spot, math.pi


for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    a, r, spot, turn, k = dad_at(f)
    dad.pose(f, a, r)
    put(dad, f, spot, turn, k)
    a, r, spot, turn = girl_at(f)
    girl.pose(f, a, r)
    put(girl, f, spot, turn)
    light.at(f, 1), snow.at(f, 0 if now == "beret" else .8)                      # that camera stands in the snow: a flake at the lens is a white ball
    t = ease(f, SHRINK, SMALL_)
    back = ease(f, NOTE - 20, C["stop"])
    see = {"face": lambda: (lerp((3.45, 1.12, 1.36), (3.15, 1.12, 1.34), u), (0, 1.12, 1.27), 30),
           "beret": lambda: (lerp((.20, 2.32, 1.24), (.14, 1.90, 1.24), ease(u, 0, 1)), (.0, .45, .99), 38),
           "his": lambda: (lerp((.74, -.55, 1.22), (.62, -.30, 1.28), ease(u, 0, 1)), lerp((.02, 1.6, 1.62), (.02, 1.6, 1.68), u), 32),
           "size": lambda: (lerp((3.45, 1.12, 1.36), (2.75, .85, 1.12), t), lerp((0, 1.12, 1.27), (0, .92, .88), t), 30),
           "hug": lambda: (Vector(lerp((2.05, -.35, 1.12), (3.45, -1.75, 1.35), back)), Vector(lerp((0, 1.18, .92), (-.30, 1.75, 1.38), back)), lerp((38,), (26,), back)[0])}[now]()
    shot(cam, f, *see)
    way = {"face": (-.66, -.20, -.72), "size": (-.66, -.20, -.72), "beret": (-.35, -.62, -.70), "his": (-.42, .72, -.75), "hug": (-.62, .52, -.72)}[now]
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())
for f, v in ((1, dict(scared=0, tender=0, blink=.9, e=.3, down=.4)), (12, dict(blink=.9, e=.3, down=.4)), (17, dict(blink=0, e=0, down=0, scared=.3)), (30, dict(scared=.3, tender=.3)), (54, dict(scared=.4, tender=.3)), (66, dict(scared=1, tender=0)), (C["his"], dict(scared=.8, tender=0, up=0)), (C["his"] + 14, dict(scared=.8)), (C["his"] + 26, dict(scared=.35, tender=.3, up=.4)),
             (TUG + 20, dict(scared=.2, tender=.5, up=.2)), (CALM, dict(scared=.1, tender=.6, o=0)), (CALM + 10, dict(scared=0, tender=.7, o=.35, up=0)), (CALM + 26, dict(o=0, tender=1)), (SMALL_ + 6, dict(tender=1, scared=0)), (SMALL_ + 14, dict(tender=.5, up=.5)), (SMALL_ + 36, dict(tender=1, up=0)),
             (MEET - 2, dict(tender=1, blink=0)), (MEET + 8, dict(tender=1, blink=1)), (C["stop"], dict(tender=1, blink=1))):
    dad.face.set(f, **v)
for f in (28, 60, 94, C["his"] + 10, C["his"] + 22, TUG + 24, CALM + 18, C["size"] + 8, SMALL_ + 2, SMALL_ + 40):
    motion.blink(dad.face, f)
for f, v in ((1, dict(worried=.35, amazed=.3, happy=0, laughing=0, blink=0)), (40, dict(worried=.25, amazed=.2)), (90, dict(worried=.1, amazed=0)), (C["beret"], dict(worried=.1, amazed=0, happy=0)), (FINGERS + 20, dict(worried=0, happy=.10)), (SAY - 8, dict(happy=.35)), (SAY + 20, dict(happy=.45)), (C["size"], dict(happy=.4, amazed=0)), (SHRINK + 14, dict(happy=.3, amazed=.5)), (SMALL_ + 4, dict(happy=.8, amazed=0)),
             (MEET - 2, dict(happy=.9, blink=0, laughing=0)), (MEET + 8, dict(happy=.6, blink=1)), (C["stop"], dict(happy=.6, blink=1))):
    girl.face.set(f, **v)
for f in (22, 58, 100, C["beret"] + 12, FINGERS - 10, SAY + 28, C["size"] + 10, SMALL_ + 20):
    motion.blink(girl.face, f)
motion.speak(girl.face, talk_time("board/15b_0"), SAY), motion.speak(girl.face, talk_time("board/15c_0"), DAD)
jumps(cam, cam.data, sun, dad.rig, girl.rig)
sounds = [("board/music/dad", 1, .68), ("board/music/dad", 370, .68), ("board/fx/shrink", SHRINK, .30), ("board/15b_0", SAY, 1.1), ("board/15c_0", DAD, 1.1), ("board/15c_1", NOTE, 1.0), *[("fx/step", C["hug"] + 2 + 6 * i, .35) for i in range(3)]]
render(out, C["stop"], sounds, want)
