"""Scene 6, it takes four (06b): blender -b --python scenes/s06_four.py -- <out dir> [half] [first-last | frame frame ...]
Windman's storm, Pho-boman's mud, Primm's swords; Marcel looks at the children and grows; together they stop the truck a step from the bus."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s06_extras as x6
from s06_extras import SLOPE, Vector, X, Yt, Zt, R
import bpy
import fx, hands, kit, mocap, motion
from heroes import children, phoboman, primm, tiebi, windman
from scene import ease, jumps, key, lerp, render, shot
from sets import street

out, want, place = x6.begin(sys.argv)
C = dict(wind=1, mud=64, swords=130, grow=194, catch=284, hold=354, stop=432)
frames = x6.pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
STAND = mocap.Move("19_08")
truck, bus = x6.Truck(), x6.Bus()
knight, dad, wind, blob = primm.build(), tiebi.build(), windman.build(), phoboman.build()
FOUR = (knight, dad, wind, blob)
x6.badge_on(dad)
spin = windman.hold(wind)
cam, sun = kit.camera((0, -12, 4), (0, 0, 2)), place["sun"]
hill, UP = street.hill, math.pi                                          # UP: they face the hill
BIG = 1.62


def brake(t, t0, y0, v0, v1, tau):
    """Rolls at v0, from t0 on it is slowed to v1."""
    s = max(t - t0, 0)
    return y0 - v0 * min(t, t0) - v1 * s - (v0 - v1) * tau * (1 - math.exp(-s / tau))


BLOW, MELT, JAM, GROW, HIT = 16, 14, 12, 36, 9                          # frames into the shots
STOP_Y = 3.0
REACH = 1.0                                                              # from his root to the front of the truck
DOWN = {"wind": lambda t: brake(t, BLOW / 24, 25.5, 9.0, 1.6, .35), "mud": lambda t: brake(t, .9, 18.2, 4.6, .9, .35), "swords": lambda t: brake(t, JAM / 24, 11.6, 3.6, .25, .30),
        "grow": lambda t: 16 - 1.5 * t, "catch": lambda t: brake(t, HIT / 24, 6.95, 4.6, 0, .50), "hold": lambda t: STOP_Y + .02}
END = DOWN["catch"](99)
DOWN["catch"] = (lambda g: lambda t: g(t) + STOP_Y - END)(DOWN["catch"])

# ---------- effects ----------
WIND_AT = Vector((.75, 9.0, hill(9.0)))
nose = WIND_AT + Vector((.16, .75, 1.40))
gale = fx.Wind(fx.storm(nose, (-.4, 17.5, hill(17.5) + 1.9), 1.7, 26, seed=2), width=.085, speed=1.7, long=.6)
WIND_2 = Vector((-1.3, -.30, 0))
gale2 = fx.Wind(fx.storm(WIND_2 + Vector((.45, .60, 1.42)), (-.1, 3.2, 2.35), .8, 18, seed=5), width=.045, speed=1.9, long=.6, name="wind2")
flurry = [fx.Burst((0, 0, 0), "snow", (.15, .9, .5), count=30, size=.10, speed=5, seconds=.8, seed=i) for i in range(3)]
SLAB = x6.mud("s06.mud", 2.0, 4.6, 3)
SLAB_AT = Vector((0, 8.62, hill(8.62) + .015))
POOL = x6.mud("s06.pool", 2.7, 7.2, 5, hill)
steams = [fx.Steam(.42, 1.1, life=26, count=10, spread=.4, seed=i, name=f"mud steam {i}") for i in range(3)]
sparks = [fx.Burst((0, 0, 0), "stars", (.75, -.45, .5), count=9, size=.05, speed=3.0, seconds=.55, seed=i) for i in range(4)]
splash = [fx.Burst((0, 0, 0), "soup", (.3, -.6, 1), count=16, size=.05, speed=2.6, seconds=.7, seed=i) for i in range(3)]
for b in splash:                                                         # these drops are mud
    for o in b.bits:
        o.data.materials[0] = bpy.data.materials["s06.mud"]
snowy = [fx.Burst((0, 0, 0), "snow", (.2, -.8, .7), count=20, size=.06, speed=2.4, seconds=.7, seed=9 + i) for i in range(3)]
sigh = fx.Steam(.40, 1.3, life=30, count=10, spread=.35, seed=8, name="sigh")


# ---------- the four ----------

def wind_pose(f, push, slope=0.0, sway=0.0):
    """Feet apart, the fan thrust at the truck. push -1..1: drawn back, thrust."""
    k = max(push, 0)
    a = motion.idle(wind, f, f / 24)
    a["hips"], a["spine"], a["chest"] = X(.12 * k), X(.16 * push) @ Zt(-.18 * (1 - k)), X(.24 * push + sway) @ Zt(.22 * k - .30 * (1 - k))
    a["head"] = X(.10 * k) @ Zt(-.05)
    root = Vector((0, .10 - .20 * k, -.13))
    a = x6.stance(wind, a, root, {"L": (.05, -.34, .34 * slope, -SLOPE * (slope > 0)), "R": (-.05, .36, -.36 * slope + .02, .12 - SLOPE * (slope > 0), -.4)})
    a = motion.touch(wind, f, a, root, "R", (-.30 + .14 * k, -.38 - .52 * k, 1.20 + .22 * k + .012 * math.sin(f * 2.2) * k), 1, (0, -1, .10), (-1, .3, -.7), palm=(1, 0, 0))
    a = motion.touch(wind, f, a, root, "L", (.52, -.10 + .20 * k, 1.05), 1, (.35, -.7, -.5), (1, .3, -.4))
    return a, root


def blob_pose(f, down, look=0.0):
    """Hands high, then flat on the road."""
    a = motion.idle(blob, f, f / 24)
    a["spine"], a["chest"] = X(.45 * down - .12 * (1 - down)), X(.85 * down - .18 * (1 - down))
    a["head"] = X(.22 * down - .15 * (1 - down) - .30 * look)
    root = Vector((0, .16 * down, -.17 * down))
    a.update(motion.planted(blob, root, .07))
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(blob, k, open=.9)
        press = Vector((s * .27, -.60, .05 + .012 * math.sin(f * .9 + s) * down))
        a = motion.touch(blob, f, a, root, k, Vector((s * .50, -.42, 1.25)).lerp(press, down), 1, Vector((s * .15, -.3, 1)).lerp(Vector((s * .12, -1, -.18)), down), (s, .3, .1), palm=Vector((0, -1, 0)).lerp(Vector((0, 0, -1)), down))
    return a, root


def knight_pose(f, W, wheel, cross, slope):
    """On one knee beside the front wheel; both blades cross in front of the tyre. cross 0..1: from drawn back to jammed. Returns pose matrices."""
    a = motion.idle(knight, f, f / 24)
    a["hips"], a["spine"], a["chest"] = X(.10), X(.20 + .08 * cross), X(.22 + .12 * cross) @ Zt(.10)
    a["head"] = X(-.05) @ Zt(-.12)
    root = Vector((0, .06 - .06 * cross, -.54))
    lift = lambda x: -x * slope
    a = x6.stance(knight, a, root, {"L": (.10, -.30, lift(.24), 0, .3), "R": (-.06, .42, lift(-.20) + .05, .85, -.2)})
    inv = W.inverted()
    goal = inv @ wheel
    for s, k, grip in ((1, "L", Vector((.16, -.40, .36))), (-1, "R", Vector((-.10, -.40, .82)))):
        hands.shape(knight, k, fist=1)
        grip = grip + Vector((s * .10, .22, .22)) * (1 - cross)
        way = Vector((-s * .30, -.30, -.90 if k == "R" else .15)).normalized()
        a = motion.touch(knight, f, a, root, k, grip + way * .11, 1, way, (s, .5, -.3), palm=(-s, 0, 0))
    M = knight.pose(f, a, root)
    for s, k in ((1, "L"), (-1, "R")):
        palm = M["hand." + k] @ Vector((0, .055, 0))
        x6.blade(knight, f, k, M, palm, goal - palm)
    return M


def giant_pose(f, W, front, load, rise):
    """He leans against the cab with both hands. front: function side -> world point for the fingertips; rise: the ground under his front foot."""
    a = motion.idle(dad, f, f / 24)
    shake = .010 * math.sin(f * 2.7) * load
    a["hips"], a["spine"], a["chest"], a["neck"] = X(.38), X(.62 + shake), X(.79 + shake), X(.42)
    a["head"] = X(.20 - .15 * load + 2 * shake) @ Zt(.10)
    root = Vector((0, -.02, -.20 + shake))
    a = x6.stance(dad, a, root, {"L": (.03, -.26, rise, 0, .1), "R": (-.04, .60, .055, .55, -.15)})
    inv = W.inverted()
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(dad, k, open=1)
        a = motion.touch(dad, f, a, root, k, inv @ front(s), 1, (-s * .12, -1, .42), (s * .9, .2, -.5), palm=(0, -.4, -.9))
    P = dad.pose(f, a, root)
    if want and "-" not in want[0]:                                      # stills: how far the fingertips are from the truck
        print("PALM", f, [round((W @ P["hand." + k] @ Vector((0, math.dist(*dad.joints["hand." + k][:2]), 0)) - front(s)).length, 3) for s, k in ((1, "L"), (-1, "R"))])


def marcel(f):
    """Between the truck and the children: fear, one look back at them, then he grows."""
    t = f - C["grow"]
    a, r = STAND.at(dad, 1 + t / 24, .02)
    a, r = motion.calm(dad, a, 1), Vector((0, r.y * .2, 0))
    fear = 1 - ease(t, 24, 34)
    back = ease(t, 5, 13) * (1 - ease(t, 25, 33))
    big = ease(t, GROW, GROW + 26)
    ready = ease(t, GROW + 24, GROW + 36)
    a["spine"], a["chest"] = X(-.05 * fear + .06 * ready), Zt(-.42 * back) @ X(-.10 * fear - .12 * big * (1 - ready) + .16 * ready)
    a["head"] = Zt(-.85 * back) @ X(.06 * back - .10 * fear * (1 - back) + .14 * big)
    r = r + Vector((0, 0, -.10 * ready - .03))
    a = x6.stance(dad, a, r, {"L": (.05 + .06 * big, -.10 * ready, 0, 0, .1), "R": (-.05 - .06 * big, .12 * ready, 0, 0, -.1)})
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(dad, k, open=max(.9 * fear * (1 - back), ready), fist=min(1 - ready, .95 * ease(t, 26, 34)))
        a = motion.touch(dad, f, a, r, k, (s * .30, -.36, 1.22), fear * (1 - .6 * back), (s * .15, -.3, 1), (s * .8, .2, -1), palm=(0, -1, 0))
        a = motion.touch(dad, f, a, r, k, (s * .40, -.16, .92), ease(t, 26, 36) * (1 - ready), (-s * .1, -.6, -.6), (s, .4, .1), palm=(-s, 0, 0))
        a = motion.touch(dad, f, a, r, k, (s * .27, -.60, 1.32), ready, (s * .1, -.4, 1), (s * .9, .2, -.6), palm=(0, -1, 0))
    dad.pose(f, a, r)
    size = 1 + (BIG - 1) * big + .06 * math.sin(math.pi * ease(t, GROW + 14, GROW + 36))
    x6.put(dad, f, (0, .55, 0), UP, size)
    return size


def kid_at(f, n, h, calm=0.0):
    a = motion.idle(h, f, f / 24 + n)
    bob = .03 * math.sin(f * .5 + n * 1.7)
    a["spine"], a["chest"], a["head"] = X(.22), X(.30 + bob), X(-.12) @ Yt(.10 * math.sin(f * .13 + n))
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=.6)
        if n % 2 == 0:
            a = motion.touch(h, f, a, (0, 0, 0), k, (s * .085, -.20, 1.03 + .5 * bob), 1, (0, .1, 1), (s, -.1, -.6), palm=(-s, .2, 0))
        else:
            a = motion.touch(h, f, a, (0, 0, 0), k, (s * .17, -.33, .69), 1, (0, -1, -.1), (s, .3, -.4), palm=(0, 0, -1))
    return a

MEET = truck.at(0, DOWN["catch"](HIT / 24), 0, .06)

for f in frames:
    now, n = cut(f), f - C[cut(f)]
    t, u = n / 24, n / ([*C.values()][list(C).index(cut(f)) + 1] - C[cut(f)])
    y = DOWN[now](t)
    sink = {"mud": .13 * (1 - ease(y, 13.0, 14.6)), "swords": .06, "catch": .06, "hold": .06}.get(now, 0)
    hit = max(0, n - HIT) if now == "catch" else 99
    nod = {"wind": .025 * ease(n, BLOW, BLOW + 8) * math.sin(n * 1.3), "catch": .035 * math.exp(-hit / 7) * math.cos(hit * .8) * (n >= HIT)}.get(now, 0)
    shake = {"wind": .03, "mud": .02, "swords": .02, "catch": .02 * math.exp(-hit / 20), "hold": .012 * (1 - ease(n, 28, 44))}.get(now, .01)
    M = truck.at(f, y, 0, sink, nod, {"swords": DOWN["swords"](JAM / 24), "catch": 99, "hold": 99}.get(now), shake)
    tyre = M @ Vector((1.02, -2.62 - .51, .42 + sink * .5))               # in front of its left front wheel
    held = MEET if now == "catch" and n < HIT else M                      # until it comes his hands wait where it will be
    front = lambda s: held @ Vector((-s * .42, -3.16, 1.59))              # he faces it: his left is at its -X
    face = (held @ Vector((0, -3.53, 1.26))).y
    show = {"wind": (wind,), "mud": (blob,), "swords": (knight,), "grow": (dad,)}.get(now, FOUR)
    for h in FOUR:
        if h not in show:
            x6.away(h, f)
    if wind in show:
        if now == "wind":
            a, r = wind_pose(f, -ease(n, 1, 8) + 2 * ease(n, BLOW - 5, BLOW), .42, .03 * math.sin(f * .7))
            spot, turn = WIND_AT, UP - .06
        else:
            a, r = wind_pose(f, 1, 0, .03 * math.sin(f * .7))
            spot, turn = WIND_2, UP - R(20)
        wind.pose(f, a, r)
        x6.put(wind, f, spot, turn)
    key(spin, f, rotation_euler=(0, R(41 * f), 0))
    if blob in show:
        if now == "mud":
            a, r = blob_pose(f, ease(n, MELT - 5, MELT), ease(n, 30, 42))
            spot, tilt = Vector((.30, 8.5, hill(8.5))), -SLOPE
        else:
            a, r = blob_pose(f, 1, .5 + .5 * math.sin(f * .08))
            spot, tilt = Vector((2.75, 5.0, hill(5.0) - .01)), -.10
        blob.pose(f, a, r)
        x6.put(blob, f, spot, UP - .38 if now == "mud" else UP + R(42), 1, tilt)
    if knight in show:
        yp = tyre.y if now != "swords" or n > JAM else (M @ Vector((1.02, -3.13, .42))).y if n > JAM else DOWN["swords"](JAM / 24) - .50
        spot, turn = Vector((1.82, yp + .02, hill(yp))), -1.25
        x6.put(knight, f, spot, turn)
        aim = tyre if now != "swords" or n >= JAM else Vector((tyre.x, yp, hill(yp) + .40))
        knight_pose(f, x6.where(spot, turn), aim, ease(n, JAM - 8, JAM - 1) if now == "swords" else 1, .42 if now == "swords" else 0)
    size = 1
    if dad in show:
        if now == "grow":
            size = marcel(f)
        else:
            yg = face - REACH
            spot = Vector((0, yg, hill(yg)))
            x6.put(dad, f, spot, UP, BIG)
            giant_pose(f, x6.where(spot, UP, BIG), front, 1 if now == "hold" else ease(n, HIT - 1, HIT + 3), (hill(yg + .42) - hill(yg)) / BIG)
    for i, h in enumerate(bus.kids):
        bus.kid(f, i, i, kid_at(f, i, h))
    # effects
    gale.at(f, ease(n, BLOW - 3, BLOW + 3) if now == "wind" else 0)
    gale2.at(f, 1 if now == "catch" else 1 - ease(n, 40, 54) if now == "hold" else 0)
    for i, b in enumerate(flurry):
        q = n - BLOW - 5 - 9 * i
        b.at(f, q / 19 if now == "wind" else 0, cam, M @ Vector((-.6 + .6 * i, -4.2, .3)))
    grown = ease(n, MELT, MELT + 28) if now == "mud" else 1
    key(SLAB, f, location=SLAB_AT if now == "mud" and n >= MELT else (0, 0, -40), rotation_euler=(SLOPE, 0, 0), scale=(.25 + .75 * grown, .08 + .92 * grown, .5 + .5 * grown))
    for i, p in enumerate(steams):
        if now == "mud":
            p.at(f, .6 * (n >= MELT), Vector((-.5 - .3 * i, 9.7 + 1.1 * i * grown, hill(9.7 + 1.1 * i * grown) + .1)), (0, .2, 1))
        else:
            p.at(f, .55 if now in ("catch", "hold") else 0, Vector((1.9 + .3 * i, 4.6 + 1.0 * i, hill(4.6 + i) + .1)), (0, 0, 1))
    for i, b in enumerate(sparks):
        q = n - JAM - 7 * i if now == "swords" else n - HIT - 9 * i if now == "catch" else -1
        b.at(f, q / 13, cam, tyre + Vector((.06, -.02, .02)))
    for i, b in enumerate(splash):
        q = n - MELT - 2 - 8 * i if now == "mud" else n - HIT - 3 - 10 * i if now == "catch" else -1
        b.at(f, q / 17, cam, Vector((.3 - .5 * i, 9.6 + .8 * i, hill(9.6 + .8 * i) + .1)) if now == "mud" else M @ Vector((.9, -2.9, .1)))
    for i, b in enumerate(snowy):
        q = n - HIT - 1 - 7 * i if now == "catch" else -1
        b.at(f, q / 17, cam, Vector((.25 - .3 * i, face - 2.0, .05)))
    sigh.at(f, ease(n, 40, 46) if now == "hold" else 0, M @ Vector((.75, -3.4, 1.5)), (.25, -.1, 1))
    g = ease(n, GROW, GROW + 28)
    rattle = .03 * math.sin(n * 2.1) * math.exp(-hit / 6) * (now == "catch" and n >= HIT)
    look = {"wind": lambda: (lerp((3.75, 7.0, hill(7.0) + 1.35), (3.7, 7.5, hill(7.5) + 1.3), u), (-.2, 12.6, hill(12.6) + 1.15), 24),
            "mud": lambda: (lerp((4.1, 8.7, hill(8.7) + 1.5), (3.95, 8.9, hill(8.9) + 1.4), u), (0, 10.35, hill(10.35) + .60), 22),
            "swords": lambda: (Vector((2.75, yp - 2.75, hill(yp - 2.75) + 1.05)), Vector((1.38, yp, hill(yp) + .60)), 36),
            "grow": lambda: (lerp((-.75, 5.3, 1.45), (-.75, 6.6, 1.1), g), lerp((-.05, .4, 1.40), (-.05, .4, 1.72), g), 31),
            "catch": lambda: (lerp((8.3, 3.3, 2.0 + rattle), (8.0, 3.1, 1.9 + rattle), u), lerp((0, 2.1, 1.45), (0, 1.9, 1.35), u), 28),
            "hold": lambda: (lerp((6.6, -.5, 1.75), (6.2, -.4, 1.7), u), (0, 2.55, 1.40), 23)}[now]()
    shot(cam, f, *look)
    way = {"wind": (-.55, .55, -.55), "mud": (-.55, .45, -.60), "swords": (-.70, .45, -.55), "grow": (-.45, -.75, -.50), "catch": (-.70, -.20, -.55), "hold": (-.50, .70, -.50)}[now]
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())
POOL.location = (0, 1.75, .012)
for f, k in ((1, True), (C["catch"], False)):                            # the pool on the crossing comes with the last two shots
    for o in (POOL, bpy.data.objects["s06.pool.ink"]):
        key(o, f, hide_render=k)

for h in bus.kids:
    h.face.set(1, unsure=1)
for i, h in enumerate(bus.kids):
    for f in (C["grow"] + 12 + 9 * i, C["catch"] + 30 + 8 * i):
        motion.blink(h.face, f)
q = C["grow"]
for f, v in ((1, dict(scared=0, tender=0, down=0)), (q, dict(scared=1, tender=0, down=0)), (q + 10, dict(scared=.8, tender=0)), (q + 17, dict(scared=0, tender=.7)), (q + 26, dict(tender=.7, down=0)), (q + 33, dict(tender=0, down=1)),
             (C["catch"] + HIT - 2, dict(down=1, e=0)), (C["catch"] + HIT + 3, dict(down=1, e=.9)), (C["hold"] + 40, dict(down=1, e=.9)), (C["hold"] + 52, dict(down=.2, e=.3))):
    dad.face.set(f, **v)
for f in (q + 5, q + 26, q + 50):
    dad.face.set(f - 2, blink=0), dad.face.set(f, blink=1), dad.face.set(f + 3, blink=0)
for f, o in ((1, 0), (BLOW - 8, .5), (BLOW, .2), (C["catch"], .2)):
    wind.face.set(f, o=o, down=1)
knight.face.set(1, down=1, e=.5)
blob.face.set(C["mud"], angry=.8), blob.face.set(C["mud"] + 40, angry=.8), blob.face.set(C["mud"] + 50, angry=.3, happy=.4), blob.face.set(C["catch"], angry=.7, happy=0)
for a, b in ((C["swords"], C["grow"] - 1), (C["catch"], C["stop"])):
    if frames[-1] >= a and frames[0] <= b:
        primm.coat(knight, max(a, frames[0]), min(b, frames[-1]))
sounds = [("board/music/truck_long", 1, .30), ("board/fx/truck", 1, .22, C["grow"]), ("board/fx/wind", BLOW - 4, .70, C["mud"] + 4), ("board/fx/steam", C["mud"] + MELT - 2, .8, C["swords"] + 4), ("board/fx/bubble", C["mud"] + MELT, .70, C["swords"] + 4),
          ("fx/swords", C["swords"] + JAM - 2, .9), ("board/fx/grind", C["swords"] + JAM, .55, C["grow"] + 2), ("board/fx/truck", C["grow"], .16, C["catch"]), ("board/fx/grow", C["grow"] + GROW - 2, .70),
          ("board/fx/clang", C["catch"] + HIT - 1, .40), ("board/fx/skid", C["catch"] + HIT - 2, .50), ("board/fx/wind", C["catch"], .35, C["hold"] + 50), ("board/06b_0", C["hold"] + 8, 1.0), ("board/fx/steam", C["hold"] + 40, .4)]
jumps(cam, cam.data, sun, truck.root, SLAB, *(h.rig for h in (*FOUR, *bus.kids)))
render(out, C["stop"], sounds, want)
