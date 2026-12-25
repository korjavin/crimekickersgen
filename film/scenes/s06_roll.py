"""Scene 6, the danger (06a): blender -b --python scenes/s06_roll.py -- <out dir> [half] [first-last | frame frame ...]
A company truck rolls down the hill, nobody in the cab; the children in the bus see it; the four hear it, look at each other and run."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s06_extras as x6
from s06_extras import Vector, X, Yt, Zt, R
import bpy
import fx, hands, kit, mocap, motion
from heroes import children, phoboman, primm, tiebi, windman
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import street

out, want, place = x6.begin(sys.argv)
C = dict(roll=1, cab=106, kids=158, four=214, stop=288)
frames = x6.pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
STAND, RUN = mocap.Move("19_08"), mocap.Move("16_35")
truck, bus = x6.Truck(), x6.Bus()
knight, dad, wind, blob = primm.build(), tiebi.build(), windman.build(), phoboman.build()
FOUR = (dad, wind, knight, blob)
x6.badge_on(dad)
spin = windman.hold(wind)
cam, sun = kit.camera((0, -12, 4), (0, 0, 2)), place["sun"]

# Behind the truck: lines of speed and snow from the rear wheels.
rows = [[(s * (1.32 + .22 * (i % 3)), -2.6 + 1.1 * (i % 4) + u * 5.2, .5 + .42 * i) for u in (0, .33, .66, 1)] for s in (-1, 1) for i in range(8)]
speed = fx.Wind([kit.smooth(r, 30) for r in rows], width=.13, speed=1.7, long=.7, color="#ffffff", halo="#e9d8ea", name="speed")
speed.root.parent = truck.root
puffs = [fx.Steam(1.0, 2.0, life=22, count=12, spread=.35, seed=i, name=f"snow dust {i}") for i in range(2)]

DOWN = {"roll": lambda t: 39 - 4.6 * t - .62 * t * t, "cab": lambda t: 40 - 8.5 * t, "kids": lambda t: 28 - 7 * t, "four": lambda t: 34 - 5 * t}
ROW = ((dad, 0.0, 0), (wind, -.95, 4), (knight, .95, 7), (blob, 1.95, 11))       # metres to the left in the picture, frames later than Marcel
HEAR, LOOK, GO = 16, 34, 52
SPOT = Vector((8.3, .55, 0))


def four_at(f, h, side, late):
    """They stand in the side street, hear it, look up the hill, look at each other, and run."""
    t = f - C["four"]
    a, r = STAND.at(h, 1.5 + late * .3 + t / 24, .03)
    a, r = motion.calm(h, a, .9), Vector((r.x * .3, r.y * .3, r.z))
    up = ease(t, HEAR + late * .5, HEAR + 7 + late * .5)
    mate = ease(t, LOOK + late * .4, LOOK + 6 + late * .4) * (1 - ease(t, GO - 4, GO + 3))
    toward = {dad: .75, wind: -.55, knight: .55, blob: .85}[h]
    hill_ = -1.05                                                         # they look to -X, the hill is on their right
    a["chest"] = Zt((.35 * hill_) * up * (1 - .5 * mate)) @ a["chest"]
    a["head"] = Zt(hill_ * up * (1 - mate) + toward * mate) @ X(-.14 * up * (1 - mate) + (.14 if h is not blob else -.2) * mate) @ a["head"]
    if h is wind:
        a = windman.carry(h, a)
    go = ease(t, GO + late * .25, GO + 7 + late * .25)
    if go:
        b, q = RUN.on(h, .3 + max(t - GO - late * .25, 0) / 24 * 1.1, .3, .12)
        q = Vector((q.x, q.y - RUN.on(h, .3, .3)[1].y, q.z))
        if h is wind:
            b = windman.carry(h, b)
        a, r = motion.mix(h, (a, r), (b, q), go)
    if h is knight:
        a = primm.clear(h, a)
    return a, r


def kid_at(f, n, h):
    """They chat; then one after the other sees it."""
    t = f - C["kids"]
    see = ease(t, 10 + 4 * (n * 2 % 5), 17 + 4 * (n * 2 % 5))
    a = motion.idle(h, f, f / 24 + n)
    side = (1 if n % 2 else -1) * .75
    a["head"] = Zt(side * (1 - see)) @ X(.10 * math.sin(f * .3 + n) * (1 - see) - .12 * see)
    a["spine"], a["chest"] = X(.22 * see), X(.30 * see)
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=.6 * see)
        if n % 3 == 0:                                                   # both hands to the cheeks
            a = motion.touch(h, f, a, (0, 0, 0), k, (s * .085, -.20, 1.03), see, (0, .1, 1), (s, -.1, -.6), palm=(-s, .2, 0))
        elif n % 3 == 1:                                                 # hands on the sill
            a = motion.touch(h, f, a, (0, 0, 0), k, (s * .17, -.08 - .25 * max(0, 2 * see - 1), .69 + .16 * math.sin(math.pi * see)), min(1, 2 * see), (0, -1, -.1), (s, .3, -.4), palm=(0, 0, -1))
        elif k == "R":                                                   # points at it
            a = motion.touch(h, f, a, (0, 0, 0), k, (-.10, -.55, 1.0), see, (.1, -1, .12), (-1, .1, -.6), palm=(1, 0, 0))
            hands.shape(h, k, point=see)
    return a


for f in frames:
    now = cut(f)
    t = (f - C[now]) / 24
    u = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    y = DOWN[now](t)
    M = truck.at(f, y, -.7 + .5 * math.sin(f * .07) if now == "roll" else -.5, shake=.022, yaw=.07 + .09 * math.sin(f * .07 + 1.2) if now == "roll" else 0)
    for i, p in enumerate(puffs):
        p.at(f, 1, M @ Vector((.95 - 1.9 * i, 2.9, .15)), (0, 1, .55))
    speed.at(f, 1 if now == "roll" else 0)
    for n, h in enumerate(bus.kids):
        bus.kid(f, n, n + 1 if now != "roll" else n, kid_at(f if now == "kids" else C["kids"], n, h), now != "roll")
    for h, side, late in ROW:
        if now != "four":
            x6.away(h, f)
            continue
        a, r = four_at(f, h, side, late)
        h.pose(f, a, r)
        x6.put(h, f, SPOT + Vector((.35 * abs(side), side, 0)), -math.pi / 2)
    key(spin, f, rotation_euler=(0, R(29 * f), 0))
    look = {"roll": lambda: (lerp((1.2, -12.6, 4.6), (.9, -12.1, 4.3), u), lerp((-.4, 4, 3.4), (-.4, 4, 3.0), u), 25),
            "cab": lambda: (M @ Vector(lerp((1.5, -6.3, 2.5), (1.1, -5.7, 2.45), u)) + Vector((0, 0, .018 * math.sin(f * 2.1))), M @ Vector((.10, -2.2, 2.02)), 40),
            "kids": lambda: (lerp((-1.6, 2.5, 1.95), (-1.5, 1.9, 1.95), u), (-1.5, -1.05, 1.95), 31),
            "four": lambda: (lerp((4.75, .95, 1.42), (4.45, 1.0, 1.42), u), (8.3, .95, 1.22), 27)}[now]()
    shot(cam, f, *look)
    way = {"roll": (-.45, .75, -.55), "cab": (-.45, .75, -.55), "kids": (-.35, -.75, -.45), "four": (.72, .40, -.50)}[now]
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

for n, h in enumerate(bus.kids):
    k = C["kids"] + 10 + 4 * (n * 2 % 5)
    for f, v in ((1, 0), (k, 0), (k + 5, 1)):
        h.face.set(f, unsure=v)
    motion.blink(h.face, k + 3)
    motion.blink(h.face, k + 26)
q = C["four"]
for f, v in ((q, 0), (q + HEAR + 4, 0), (q + HEAR + 9, .8), (q + LOOK + 4, .8), (q + LOOK + 9, .2)):
    dad.face.set(f, scared=v)
for f, v in ((q + LOOK + 6, 0), (q + LOOK + 12, 1)):
    dad.face.set(f, down=v), knight.face.set(f, down=v)
for f, v in ((q + HEAR + 4, 0), (q + HEAR + 10, .5), (q + LOOK + 6, .5), (q + LOOK + 10, 0)):
    wind.face.set(f, o=v), knight.face.set(f, o=.7 * v)
for f, v in ((q + HEAR + 8, 0), (q + HEAR + 13, 1)):
    blob.face.set(f, surprised=v)
for h, f in ((dad, q + 8), (dad, q + LOOK + 2), (knight, q + LOOK + 4), (blob, q + LOOK + 8)):
    motion.blink(h.face, f)
if frames[-1] >= C["four"]:
    primm.coat(knight, max(C["four"], frames[0]), frames[-1])
sounds = [("board/music/truck_long", 1, .30), ("board/fx/truck", 1, .32, C["cab"]), ("board/06a_0", 26, 1.0), ("board/fx/truck", C["cab"], .42, C["kids"]), ("board/fx/truck", C["kids"], .28, C["four"] + 10), ("board/fx/truck", C["four"], .18)]
sounds += [("fx/step", q + GO + 4 + 5 * i, .5) for i in range(4)]
jumps(cam, cam.data, sun, truck.root, *(h.rig for h in (*FOUR, *bus.kids)))
render(out, C["stop"], sounds, want)
