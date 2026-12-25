"""Scenes 14h and 14i: blender -b --python scenes/s14b_fall.py -- <out dir> [half] [first-last | frame frame ...]
All robots go dark. The cracked ceiling breaks over four children, the girl throws herself over the smallest: "Dad!" Marcel leaps, grows, and carries it on his back."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s14b_extras import GIANT, HELD, K, RUBBLE, Beams, Heap, Roof, begin, laid, lamps_off, litter, pale, rock
from s12a_extras import R, STAGE, Quaternion, Vector, X, Yt, Zt, away, between, look, onto, pick, put, stance, talk_time, to, where
import bpy
import fx, hands, kit, motion
from heroes import children, daughter, tiebi
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv, True)
C = dict(dark=1, look=37, dad=88, catch=112, hold=160, stop=262)
OFF, FIRST, CALL, HIT = 10, C["look"] + 13, C["look"] + 33, C["catch"] + 15
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
dad, girl, boy, pals = tiebi.build(), daughter.build(), children.build(2), [children.build(1), children.build(3)]
heap, roof, light = Heap(), Roof(), Beams()
snow = fx.Snow((0, 2.4, .1), (3.6, 2.6, 6), 260, .020, wind=(.10, 0))
stones = litter(RUBBLE)
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
chips = [rock("chip", .07 + .03 * (i % 4), 40 + i) for i in range(26)]
dust = [fx.Burst((0, 0, 0), "dust", (0, 0, -1), count=10, size=.36, speed=.8, seconds=1.4, seed=i) for i in range(4)]
pale(dust)
puffs = [fx.Burst((0, 0, 0), "dust", (0, 0, 1), count=12, size=.55, speed=1.6, seconds=1.1, seed=20 + i) for i in range(5)]

GIRL, BOY = Vector((.16, 1.76, 0)), Vector((-.12, 1.58, 0))
PALS = ((Vector((-.78, 1.80, 0)), .25), (Vector((.74, 1.62, 0)), -.35))
SMALL = .86


# ---------- children ----------

def squat(h, a, low, lean, f, seed=0):
    """Down on the heels, feet stay. low 0..1."""
    J = h.joints
    leg = J["thigh.L"][0][2] - J["foot.L"][0][2]
    r = Vector((0, (.10 + .04 * seed) * low, -.66 * leg * low))
    a["spine"], a["chest"] = X(lean * .5 * low), X(lean * .5 * low)
    return stance(h, a, r, {"L": (.05, -.06 * low, .02 * low, .25 * low, .15), "R": (-.05, .02, .03 * low, .35 * low, -.15)}), r


def boy_at(f):
    fear = ease(f, FIRST, FIRST + 8)
    low = ease(f, FIRST + 5, FIRST + 16)
    calm = ease(f, C["hold"] + 26, C["hold"] + 46)
    a, r = squat(boy, motion.idle(boy, f, f / 24), low, .55 - .25 * calm, f)
    W = where(BOY, .10, SMALL)
    head = Vector(boy.joints["head"][0])
    M = boy.pose(f, a, r)
    top = M["head"] @ boy.rest["head"].inverted() @ (head + Vector((0, -.02, .20)))
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(boy, k, open=.6)
        a = motion.touch(boy, f, a, r, k, top + Vector((s * .09, -.03, -.02)), low * (1 - calm), (-s * .3, .3, 1), (s, -.2, -.5), palm=(-s, .3, -.4))
        a = motion.touch(boy, f, a, r, k, (s * .10, r.y - .25, .30), low * calm, (-s * .4, -1, -.1), (s, .2, -.4), palm=(0, 0, -1))
    a = look(boy, a, r, W, between(f, [(1, (.0, 2.2, 3.7)), (FIRST + 6, (-.1, .9, .0)), (C["hold"] + 26, (0, 2.0, 2.5))], 10), 1, 1.0, .1)
    shake = .012 * math.sin(f * 1.9) * fear * (1 - calm)
    return a, r + Vector((shake, 0, 0)), BOY, .10, SMALL


def girl_at(f):
    """Looks up, sees the small one, pulls him under her; later she looks up again."""
    see, over = ease(f, FIRST + 2, FIRST + 8), ease(f, FIRST + 8, FIRST + 18)
    calm = ease(f, C["hold"] + 14, C["hold"] + 34)
    spot = Vector((.62, 1.86, 0)).lerp(GIRL, over)
    turn = lerp((-.15,), (-.75 + .35 * calm,), over)[0]
    hop = .04 * math.sin(math.pi * over)
    a, r = squat(girl, motion.idle(girl, f, f / 24), over, .95 - .70 * calm, f, .5)
    r.z += hop
    W = where(spot, turn)
    B = where(BOY, .10, SMALL)
    round_ = B @ Vector((-.17, .02, .62))
    near = B @ Vector((.03, -.21, .66))
    for k, p, way, palm in (("R", round_, Vector((-.8, -.45, -.1)), Vector((.4, -.8, -.2))), ("L", near, Vector((-1, -.05, .1)), Vector((0, 1, 0)))):
        s = 1 if k == "L" else -1
        hands.shape(girl, k, open=.35)
        I = W.inverted().to_3x3()
        a = motion.touch(girl, f, a, r, k, W.inverted() @ p, over, I @ way, (s, .1, -.4), palm=I @ palm)
    goal = between(f, [(1, (0, 2.4, 3.7)), (FIRST + 2, BOY + Vector((0, 0, .8))), (CALL - 7, (-.35, 5.2, 2.0)), (CALL + 15, BOY + Vector((-.1, -.2, .5))), (C["hold"] + 14, (0, 2.0, 2.6))], 8)
    a = look(girl, a, r, W, goal, 1, 1.35, .15)
    return a, r, spot, turn, 1


def pal_at(i, f):
    h, (spot, turn) = pals[i], PALS[i]
    low = ease(f, FIRST + 3 + 4 * i, FIRST + 15 + 4 * i)
    calm = ease(f, C["hold"] + 30 + 8 * i, C["hold"] + 50 + 8 * i)
    a, r = squat(h, motion.idle(h, f, f / 24 + i), low, .55 - .3 * calm, f)
    M = h.pose(f, a, r)
    top = M["head"] @ h.rest["head"].inverted() @ (Vector(h.joints["head"][0]) + Vector((0, 0, .20)))
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=.6)
        a = motion.touch(h, f, a, r, k, top + Vector((s * .10, -.02, -.03)), low * (1 - calm), (-s * .3, .3, 1), (s, -.2, -.5), palm=(-s, .3, -.4))
        a = motion.touch(h, f, a, r, k, (s * .11, r.y - .27, .34), low * calm, (-s * .4, -1, -.1), (s, .2, -.4), palm=(0, 0, -1))
    a = look(h, a, r, where(spot, turn, .95), between(f, [(1, (0, 2.3, 3.7)), (FIRST + 8, spot + Vector((0, -.6, .1))), (C["hold"] + 30 + 8 * i, (0, 2.0, 2.5))], 10), 1, 1.0, .1)
    return a, r, spot, turn, .95


# ---------- Marcel ----------

def carry(f):
    """On one knee, bent under the load, both hands beside his shoulders against the concrete. Returns (aims, root, height of the load over his root): the load slopes, z = height - SLOPE * y."""
    down = ease(f, C["catch"], HIT)
    hit = math.exp(-max(f - HIT, 0) * .16) * (f >= HIT)
    ease_ = ease(f, C["hold"] + 16, C["hold"] + 44)
    shake = .004 * math.sin(f * 2.3) * (f >= HIT) * (1 - .7 * ease_)
    a, r = motion.idle(dad, f, f / 24), Vector((0, .02, -.455 - .035 * hit * math.cos((f - HIT) * .5) + shake))
    a["hips"], a["spine"], a["chest"], a["neck"] = X(.35), X(.72 + .04 * hit), X(.98 + .05 * hit), X(.80)
    up = ease(f, HIT + 6, HIT + 18) * (1 - ease(f, C["hold"] + 12, C["hold"] + 28))
    a["head"] = X(.40 - .22 * up + .16 * ease_) @ Yt(.06 * math.sin(f * .05)) @ Zt(.10 * ease_)
    a = stance(dad, a, r, {"L": (.30, -.34, 0, 0, .35), "R": (-.16, .42, .05, 1.25, -.10)}, (0, -1, .1))
    M = dad.pose(f, a, r)
    top = dad.joints["head"][1][2]
    over = [M[b] @ dad.rest[b].inverted() @ Vector((x, y, z)) for b, x, y, z in (("chest", 0, .13, 1.36), ("chest", 0, .14, 1.28), ("chest", 0, .13, 1.18), ("chest", 0, .10, 1.42), ("head", 0, 0, top + .06), ("head", 0, -.10, top + .03), ("head", .1, 0, top + .05), ("head", -.1, 0, top + .05), ("head", 0, .1, top + .02))]
    back = max(p.z + SLOPE * p.y for p in over)
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(dad, k, open=.9)
        a = motion.touch(dad, f, a, r, k, (s * .60, -.40, back + SLOPE * .40 - .006), down, (s * .45, -.55, .55), (s, .35, -.7), palm=(0, -SLOPE, 1))
    return a, r, back


SLOPE = .42                                                                 # the plate on his back rises to the front, over his head
SPOT = Vector((-1.30, 5.42, STAGE))


def dad_at(f):
    now = cut(f)
    if now in ("dark", "look"):
        a, r = motion.idle(dad, f, f / 24), Vector((0, 0, -.02))
        a["spine"], a["chest"] = X(.06), X(.04)
        return look(dad, a, r, where(SPOT, 0), (0, 2.4, 3.4), 1, .8, .2), r, SPOT, 0, 1
    if now == "dad":
        n = f - C["dad"]
        turn = to(SPOT, GIRL)
        push, leap = ease(n, 9, 15), ease(n, 15, 24)
        a, r = motion.idle(dad, f, f / 24), Vector((0, .03 * push * (1 - leap), -.02 - .20 * push * (1 - leap)))
        a["spine"], a["chest"] = X(.06 + .28 * push), X(.02 + .22 * push)
        a = stance(dad, a, r, {"L": (.06, -.10 - .25 * leap, .22 * leap), "R": (-.06, .10 + .2 * leap, .04 * push, .6 * push)})
        for s, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=.9)
            a = motion.touch(dad, f, a, r, k, Vector((s * .30, -.42, 1.24)).lerp(Vector((s * .22, -.66, 1.36)), push), ease(n, 2, 8), (s * .1, -.6, .8), (s, .3, -.6), palm=(0, -1, 0))
        a = look(dad, a, r, where(SPOT, turn), GIRL + Vector((0, 0, .8)), 1, 1.0, .1)
        spot = SPOT + (GIRL - SPOT).normalized() * 1.1 * leap + Vector((0, 0, .18 * math.sin(math.pi * leap * .7)))
        spot.z = max(spot.z, STAGE + .18 * leap)
        return a, r, spot, turn, 1 + .25 * leap
    t = ease(f, C["catch"], HIT - 1)
    a, r, back = carry(f)
    if t < 1:
        b, q = motion.idle(dad, f, 0), Vector((0, 0, -.12))
        b["spine"], b["chest"] = X(.35), X(.25)
        b = stance(dad, b, q, {"L": (.08, -.36, .10), "R": (-.08, .30, .10, .6)})
        for s, k in ((1, "L"), (-1, "R")):
            b = motion.touch(dad, f, b, q, k, (s * .34, -.55, 1.40), 1, (s * .2, -.6, .9), (s, .3, -.6), palm=(0, -.4, 1))
        a, r = motion.mix(dad, (b, q), (a, r), t)
    grow = ease(f, C["catch"], HIT)
    return a, r, Vector((-.55, 4.55, .55)).lerp(GIANT, t) + Vector((0, 0, .15 * math.sin(math.pi * t))), 0, 1.35 + (K - 1.35) * grow


# ---------- pieces ----------

def fallen(name, f, load):
    """Place and turn of a piece of the ceiling."""
    home, flat = roof.home[name], Quaternion()
    sag = .10 * ease(f, FIRST, FIRST + 40) * (1.4 if name in ("front", "mid") else .8)
    n = list(roof.pieces).index(name)
    tilt = Quaternion((math.cos(n * 2.1), math.sin(n * 2.1), 0), .10 * ease(f, FIRST, FIRST + 40))
    p = home - Vector((0, 0, sag + (.008 * math.sin(f * 2 + n) if FIRST < f < C["catch"] else 0)))
    if f < C["catch"]:
        return p, tilt
    t = max(f - C["catch"] - 5 - (n % 3 if name not in HELD else 0), 0) / 24
    if name in HELD:
        lean = Quaternion((1, 0, 0), -math.atan(SLOPE)) @ Quaternion((math.cos(n * 2.1), math.sin(n * 2.1), 0), .05 if name != "mid" else 0)
        rest = min(load - SLOPE * (home.y - GIANT.y) + .16 + (0 if name == "mid" else .05), home.z + .25)
        z = max(p.z - 4.9 * t * t, rest)
        w = ease(f, HIT - 6, HIT)
        slide = Vector((0, .10 if name == "front" else 0, 0))
        return Vector((home.x, home.y, z)) + slide * w, tilt.slerp(lean, w)
    goal, q = laid(name)
    long = math.sqrt(2 * (home.z - goal.z) / 9.8)
    u = min(t / long, 1)
    hop = .05 * abs(math.sin((t - long) * 11)) * math.exp(-(t - long) * 6) if t > long else 0
    x, y = home.x + (goal.x - home.x) * min(1, u * 1.15), home.y + (goal.y - home.y) * min(1, u * 1.15)
    return Vector((x, y, max(p.z - 4.9 * t * t, goal.z) + hop)), tilt.slerp(q, u * u)


for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    a, r, spot, turn, k = dad_at(f)
    M = dad.pose(f, a, r)
    put(dad, f, spot, turn, k)
    load = spot.z + k * carry(f)[2] if f >= C["catch"] else 9
    if f >= C["catch"]:
        dad.pose(f, a, r)
        if f in (HIT, C["hold"] + 60):
            print("INFO load", f, round(load, 3), "head top", round((where(spot, turn, k) @ M["head"] @ dad.rest["head"].inverted() @ Vector(dad.joints["head"][1])).z, 3))
    if now == "dad":
        for h in (girl, boy, *pals):
            away(h, f)
    else:
        for h, (a, r, p, turn, k) in ((boy, boy_at(f)), (girl, girl_at(f)), *[(h, pal_at(i, f)) for i, h in enumerate(pals)]):
            h.pose(f, a, r)
            put(h, f, p, turn, k)
    for name, o in roof.pieces.items():
        p, q = fallen(name, f, load)
        key(o, f, location=p, rotation_quaternion=q)
    heap.lie(f, math.exp(-max(f - OFF, 0) * .2) * (f >= OFF))
    heap.glow(f, 1 if f < OFF - 3 else .3 if f == OFF - 1 else 1 if f < OFF else 0)
    for i, o in enumerate(chips):
        t0 = FIRST - 8 + 5.5 * i if i < 12 else HIT - 4 + 1.6 * (i - 12)
        t = (f - t0) / 24
        z = 3.60 - 4.9 * t * t if t > 0 else -9
        x, y = (-1.25 + .23 * i, .95 + .20 * (i * 5 % 7)) if i < 12 else ((-1) ** i * (1.35 + .10 * (i * 3 % 9)), 1.0 + .22 * (i * 5 % 9))
        z = z if z > .04 else .04 if t > 0 else -9
        key(o, f, location=(x, y, z), rotation_euler=(min(t, .85) * 8, i, 0))
    for i, o in enumerate(stones):
        x, y, size = RUBBLE[i]
        t = (f - C["catch"] - 6 - i % 5) / 24
        z = 3.6 - 4.9 * t * t if t > 0 else -9
        key(o, f, location=(x, y, max(z, size * .20) if t > 0 else -9), rotation_euler=(max(0, .86 - t) * 6 if t > 0 else 0, 0, i * 1.7))
    for i, b in enumerate(dust):
        b.at(f, (f - FIRST + 4 - 9 * i) / 34, cam, Vector((-1.2 + .8 * i, 1.6 + .5 * (i % 2), 3.55)))
    for i, (b, at) in enumerate(zip(puffs, ((-2.4, 1.0, .2), (2.4, .9, .2), (-3.2, 2.7, .2), (3.3, 2.6, .2), (0, 3.6, 2.7)))):
        b.at(f, (f - (C["catch"] + 23 + i if i < 4 else HIT)) / 28, cam, Vector(at))
    light.at(f, .85 * ease(f, HIT + 12, HIT + 40) if f >= C["catch"] else 0)
    snow.at(f, .8 * ease(f, HIT + 16, HIT + 50) if f >= C["catch"] else 0)
    s = .035 * math.sin(f * 2.5) * math.exp(-max(f - HIT, 0) * .16) * (f >= HIT) + .010 * math.sin(f * 2.1) * (FIRST < f < C["catch"])
    e = ease(f, C["catch"], C["stop"])
    see = {"dark": lambda: (lerp((1.9, -.9, 1.75), (2.15, -.5, 1.70), u), (5.0, 3.6, 1.05), 29),
           "look": lambda: (lerp((.10, -1.75, 1.0 + s), (.05, -.50, .92 + s), ease(f, FIRST - 2, FIRST + 20)), lerp((.05, 2.3, 2.05 + s), (.02, 1.9, .98 + s), ease(f, FIRST - 2, FIRST + 18)), 25),
           "dad": lambda: (lerp((-.62, 2.95, 1.80), (-.66, 3.1, 1.75), u), lerp((-1.25, 5.42, 2.02), (-1.05, 5.0, 2.10), u), 36),
           "catch": lambda: ((0, -2.45 + .25 * u, 1.05 + s), (0, 2.6, 1.62 + s), 24),
           "hold": lambda: (lerp((.0, -2.2, 1.05), (.10, -1.35, .92), ease(u, 0, 1)), lerp((0, 2.6, 1.62), (0, 2.3, 1.52), ease(u, 0, 1)), 24)}[now]()
    shot(cam, f, *see)
    key(sun, f, rotation_euler=Vector((-.42, .72, -.75)).to_track_quat("-Z", "Y").to_euler())
roof.crack(0)
roof.broken(C["catch"] + 5)
lamps_off(OFF)
q = C["dad"]
for f, v in ((1, dict(scared=0, up=.4)), (q - 1, dict(scared=0, up=.4)), (q, dict(scared=.4, up=0)), (q + 4, dict(scared=1, a=0)), (q + 10, dict(scared=1, down=0, a=0)), (q + 15, dict(scared=.1, down=.9, a=.5)), (C["catch"], dict(scared=0, down=1, a=.4)), (HIT - 1, dict(down=1, a=.3, e=0)), (HIT + 2, dict(down=1, a=0, e=.9, blink=.6)),
             (HIT + 9, dict(e=.9, blink=0)), (C["hold"] + 16, dict(down=1, e=.8, tender=0)), (C["hold"] + 32, dict(down=.3, e=.35, tender=0)), (C["hold"] + 54, dict(down=0, e=.1, tender=.5)), (C["stop"], dict(e=.1, tender=.5))):
    dad.face.set(f, **v)
for f, v in ((1, dict(amazed=.6, worried=0)), (FIRST, dict(amazed=1, worried=0)), (FIRST + 8, dict(amazed=0, worried=1)), (CALL - 2, dict(worried=.7)), (C["hold"] + 14, dict(worried=.8, blink=0, amazed=0)), (C["hold"] + 34, dict(worried=.2, amazed=.55)), (C["stop"], dict(worried=.1, amazed=.6))):
    girl.face.set(f, **v)
girl.face.set(CALL + 16, blink=0), girl.face.set(CALL + 20, blink=.9), girl.face.set(C["hold"] + 6, blink=.9), girl.face.set(C["hold"] + 14, blink=0)
motion.speak(girl.face, talk_time("board/14h_0"), CALL)
for h in (boy, *pals):
    h.face.set(1, unsure=1), h.face.set(C["hold"] + 50, unsure=.8), h.face.set(C["hold"] + 70, unsure=.3)
for i, h in enumerate((boy, *pals)):
    h.face.set(FIRST + 14, blink=0), h.face.set(FIRST + 18, blink=1), h.face.set(C["hold"] + 20 + 6 * i, blink=1), h.face.set(C["hold"] + 25 + 6 * i, blink=0)
    motion.blink(h.face, C["hold"] + 70 + 9 * i)
motion.blink(girl.face, C["hold"] + 62), motion.blink(dad.face, C["hold"] + 48), motion.blink(dad.face, C["hold"] + 84), motion.blink(dad.face, q + 7)
jumps(cam, cam.data, sun, *(h.rig for h in (dad, girl, boy, *pals)), *roof.pieces.values(), *chips, *stones)
sounds = [("board/music/fight", 1, .30), ("board/fx/off", OFF - 2, .7, OFF + 26), ("board/fx/clang", OFF + 4, .25), ("board/fx/crack", FIRST - 9, .9), ("fx/creak", FIRST - 4, .7), ("board/fx/crack", FIRST + 22, .35), ("board/14h_0", CALL, 1.15), ("board/fx/grow", C["dad"] + 14, .8), ("board/fx/ceiling", C["catch"] + 3, .8), ("board/fx/boom", HIT - 1, .6), ("fx/creak", C["hold"] + 8, .35)]
render(out, C["stop"], sounds, want)
