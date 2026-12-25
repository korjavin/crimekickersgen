"""Scene 11, "What do you want?": blender -b --python scenes/s11_edge.py -- <out dir> [half] [first-last | frame frame ...]
wide (11a): four on the edge of the roof; Marcel asks, Windman and Primm answer. think, wait, dinner (11b): Pho-boman thinks for a very long time.
glow: light comes up from below. hall (11c): a hundred robots under tablecloths, ready to be sold."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import phoboman, primm, tiebi, windman
from mathutils import Vector
from s07_people import X, Yt, between, look, moods, seated, where
from s09_common import cutter, parse, span
from scene import ease, jumps, key, lerp, render, shot
from sets import rooftop, street

out, _, half, want = parse(sys.argv)
s = kit.stage(night=rooftop.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = rooftop.build()
lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
cam = kit.camera(*rooftop.SHOTS["11a"])
C = dict(wide=1, think=262, wait=376, dinner=430, glow=528, hall=624, stop=800)
frames = span(want, C["stop"])
now, far = cutter(C)
ORDER = [dad, wind, lad, pho]
SPOT = {h: Vector((x, .04 if h is pho else .22, 0)) for h, x in zip(ORDER, rooftop.SEATS)}
STAND = {h: Vector((x, .95, 0)) for h, x in zip(ORDER, rooftop.STAND)}
ASK, ONE, TWO = 34, 142, 176                                               # the three lines of 11a
HMM = C["dinner"] + 18                                                     # "Hmm. Dinner."
LIGHT = C["glow"] + 34
letters = lambda x: json.load(open(FILM / f"sound/board/{x}.json"))["letters"]

# Winter: snow instead of the puddles.
for o in bpy.data.objects:
    if o.name.startswith(("rooftop.puddles", "rooftop.reflections")):
        o.hide_render = True
TOP, LOW = rooftop.KERB - .01, rooftop.LOW
drifts = [street.ridge((a, .56, 0), (b, .60, 0), .16, .10, i) for i, (a, b) in enumerate(((-22, -2.9), (2.9, 22)))]
drifts += [street.patch(x, y, rx, ry, 0, i, .05) for i, (x, y, rx, ry) in enumerate(((-1.6, 4.6, 3.2, 1.6), (3.4, 4.4, 2.4, 1.1), (.5, 9, 6, 2.6), (7, 9, 3, 2.4), (-9.5, 6, 2.2, 3), (1, 16, 9, 3.5)))]
drifts += [street.ridge((a, .24, TOP), (b, .26, TOP), .20, .07, 20 + i) for i, (a, b) in enumerate(((-9, -2.45), (2.45, 9)))]
drifts += [street.ridge((-7.1, y, 2.85), (-3.0, y, 2.85), .75, .16, 30 + i) for i, y in enumerate((4.2, 5.4, 6.4))] + [street.ridge((-4.85, 1.3, .61), (-3.75, 1.3, .61), .36, .10, 40)]
drifts += [street.ridge((-13, y, LOW), (13, y, LOW), .16, .07, 50 + i) for i, y in enumerate((-1.3, -9.54, -17.6))]
street.snow("s11.snow", drifts)
flakes = fx.Snow((0, 4, -1.3), (16, 22, 9), 700, .016, wind=(.18, 0), seed=4)
warm = rooftop.lamp_sun("s11.warm", (.1, .75, .66), 0, (1, 0, 0))          # out of the glass roof on to their faces
rooftop.spare(warm, bpy.data.collections["rooftop.hall"])
puff = fx.Steam(size=.10, reach=.38, life=44, count=8, seed=3, name="s11.steam")

moods(dad.face), moods(lad.face), moods(wind.face, 5)
FACE = {h: SPOT[h] + Vector((0, -.05, .85)) for h in ORDER}
OUT = Vector((0, -30, -4))
TEMPLE = Vector((.297, -.10, .99))                                         # of the helmet, where his finger presses


def sit(h, f, n):
    i, t = ORDER.index(h), f - C[n]
    a, r = seated(h, motion.idle(h, f, f / 24 + i * 1.7), rooftop.KERB)
    for sd, k in ((1, "L"), (-1, "R")):                                    # legs hang and swing a little
        q = .10 * math.sin(f * (.055 + .012 * i) + i * 2 + sd * .9)
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * (.30 if h is pho else .13), -1, -.16), (sd * .02, -.10 + q, -1), (sd * .1, -1, -.45)
        hands.shape(h, k)
    tired = 1 - ease(f, C["glow"] + 10, LIGHT + 10)
    a["spine"], a["chest"] = X(.10 * tired), X(.08 * tired + .014 * math.sin(f * .075 + i))
    # Who looks where.
    if n == "wide":
        away = OUT + Vector((i * 3 - 4, 0, 0))
        plan = {dad: [(1, away), (16, FACE[wind]), (64, FACE[lad]), (ONE - 6, FACE[wind]), (TWO - 2, FACE[lad]), (224, FACE[pho])],
                wind: [(1, away), (44, FACE[dad]), (108, away + Vector((0, 0, 4))), (ONE - 4, FACE[dad]), (TWO + 6, FACE[lad]), (236, FACE[pho])],
                lad: [(1, away), (52, FACE[dad]), (112, away), (ONE + 8, FACE[wind]), (TWO - 3, FACE[dad]), (TWO + 26, FACE[wind]), (230, FACE[pho])],
                pho: [(1, away), (48, FACE[dad]), (ONE + 2, FACE[wind]), (TWO + 4, FACE[lad]), (240, away + Vector((0, 0, 9)))]}[h]
    elif n == "glow":
        deep = Vector((SPOT[h].x * .6, -4.5, LOW - 2))
        plan = {dad: [(1, FACE[pho]), (LIGHT + 4, deep)], wind: [(1, FACE[pho]), (C["glow"] + 14, FACE[lad]), (LIGHT + 9, deep)],
                lad: [(1, FACE[pho]), (C["glow"] + 16, FACE[wind]), (LIGHT + 6, deep)], pho: [(1, FACE[lad]), (LIGHT + 14, deep)]}[h]
    elif h is pho:                                                         # the answer may be up there, or there
        up = lambda x, z: Vector((SPOT[pho].x + x, -6, z))
        plan = [(1, up(0, 3.4)), (C["think"] + 26, up(-3.4, 3.0)), (C["think"] + 62, up(3.2, 2.7)), (C["think"] + 96, up(0, 3.6)), (C["dinner"] + 10, up(.3, 1.2))]
    else:
        plan = [(1, FACE[pho])]
    a = look(h, a, r, where(SPOT[h], 0), between(f, plan, 14), chest=.2 if h is pho else .32, tilt=.09 * math.sin(f * .045) if h is pho and n in ("think", "wait") else 0)
    if n == "wait" and h is not pho:                                       # three heads lean in to hear him
        a["spine"] = a["spine"] @ X(.10 + .07 * ease(t, 0, 40)) @ Yt((.02, .05, .02)[i])
    if n == "wide" and h in (wind, lad):                                   # a small nod with the answer
        said = ONE if h is wind else TWO
        a["head"] = a["head"] @ X(.16 * math.sin(math.pi * ease(f, said + 4, said + 22)))
    if n == "glow" and h is not pho:                                       # they laugh, until the light comes
        fun = 1 - ease(f, LIGHT - 6, LIGHT + 4)
        a["chest"] = a["chest"] @ X((.05 * math.sin(f * .62 + i * 1.9) - .05) * fun)
    for sd, k in ((1, "L"), (-1, "R")):
        lap = Vector((sd * (.13 if h is lad else .17), r.y - .36, .33))
        if h is pho:
            up = ease(f, 236, 256) * (1 - ease(f, HMM + 6, HMM + 16))
            hands.shape(h, k, point=up)
            temple = h.pose(f, a, r)["head"] @ h.rig.data.bones["head"].matrix_local.inverted() @ Vector((sd * (TEMPLE.x + .008 + .008 * math.sin(f * .45 + sd)), TEMPLE.y, TEMPLE.z))
            p, way, palm = Vector((sd * .20, -.27, .36)).lerp(temple, up), Vector((-sd * .4, -1, -.2)).lerp(Vector((-sd * .8, .1, .6)), up), Vector((0, .2, -1)).lerp(Vector((-sd * .3, 1, .1)), up)
            a = motion.touch(h, f, a, r, k, p, 1, way, (sd, .1, -.5), palm=palm)
        elif h is wind:                                                    # leans on the stone
            a = motion.touch(h, f, a, r, k, Vector((sd * .33, -.12, rooftop.KERB + .015)), 1, (sd * .25, -1, -.25), (sd * .8, .8, -.2), palm=(0, 0, -1))
        else:                                                              # an open hand asks with Marcel
            ask = ease(f, ASK - 8, ASK + 6) * (1 - ease(f, ASK + 78, ASK + 96)) if h is dad and k == "L" else 0
            hands.shape(h, k, open=.7 * ask)
            a = motion.touch(h, f, a, r, k, lap.lerp(Vector((.34, -.42, .56)), ask), 1, Vector((-sd * .2, -1, -.2)).lerp(Vector((.5, -1, .1)), ask), (sd, .4, -.7), palm=Vector((0, .1, -1)).lerp(Vector((-.2, -.2, 1)), ask))
    return a, r


def stand(h, f):
    """Seen from behind: they stand at the edge and look down."""
    i, t = ORDER.index(h), f - C["hall"]
    a = motion.idle(h, f, f / 24 + i * 1.7)
    a["spine"], a["chest"] = X(.10 + .05 * ease(t, 20, 60)), X(.06 + .014 * math.sin(f * .075 + i))
    friend = STAND[ORDER[(1, 0, 3, 2)[i]]] + Vector((0, 0, 1.5))
    see = between(f, [(1, Vector((STAND[h].x, -7, -7))), (C["hall"] + 60 + 9 * i, Vector((STAND[h].x * .5, -26, -8))), (C["hall"] + 128 + 6 * i, friend)], 22)
    for k in "LR":
        hands.shape(h, k, fist=.8 * ease(t, 60 + 6 * i, 80 + 6 * i))
    return look(h, a, Vector(), where(STAND[h], 0), see, chest=.2), Vector()


for f in frames:
    n, u = now(f), far(f)
    for h in ORDER:
        up = n == "hall"
        a, r = stand(h, f) if up else sit(h, f, n)
        M, spot = h.pose(f, a, r), STAND[h] if up else SPOT[h]
        key(h.rig, f, location=spot, rotation_euler=(0, 0, 0))
        if not up:
            FACE[h] = where(spot, 0) @ (M["head"] @ Vector((0, .25 if h is pho else .10, 0)))
        if h is pho:
            if f == C["hall"]:                                             # the steam of the last shot stays there
                puff.past.clear()
            puff.at(f, .9 if n in ("think", "wait", "dinner") else .25, where(spot, 0) @ (M["head"] @ Vector((0, .53, 0))))
    eye, aim, lens = {
        "wide": lambda: (lerp((0, -4.55, .98), (0, -4.15, .94), u), (0, 0, .42), 35),
        "think": lambda: (lerp((1.55, -2.3, .98), (1.55, -1.95, .96), u), (1.55, 0, .80), 36),
        "wait": lambda: (lerp((.95, -2.15, .86), (.88, -2.05, .86), u), (-.50, .1, .72), 40),
        "dinner": lambda: (lerp((1.55, -1.95, .96), (1.55, -1.75, .95), u), (1.55, 0, .80), 36),
        "glow": lambda: (lerp((0, -4.15, .94), (0, -4.0, .80), u), (0, 0, .42), 35),
        "hall": lambda: (lerp((0, 6.7, 4.6), (0, 5.9, 4.3), u), lerp((0, -6.0, -2.0), (0, -7.2, -2.5), u), 35)}[n]()
    shot(cam, f, eye, aim, lens)
    flakes.at(f, .8)
    key(warm.data, f, energy=2.6 * ease(f, LIGHT, LIGHT + 8) if n == "glow" else 0)
primm.coat(lad, frames[0], frames[-1]) if not want or "-" in want[0] else [primm.coat(lad, f, f) for f in frames]
rooftop.open_panes(place, C["hall"] + 16, 8)

# Faces.
for h, x, a in ((dad, "11a_0", ASK), (wind, "11a_1", ONE), (lad, "11a_2", TWO)):
    motion.speak(h.face, letters(x), a)
for f in frames:
    n = now(f)
    glad = {"wide": ease(f, TWO + 26, TWO + 40), "think": 1, "wait": 0, "dinner": 1, "glow": 1 - ease(f, LIGHT, LIGHT + 8), "hall": 0}[n]
    for h in (dad, wind, lad):
        h.face.set(f, smile=.9 * glad * (n != "glow"), laugh=.8 * glad * (n == "glow"), up=.7 * (n == "wait" or f > LIGHT))
    gaze = math.sin(f * .07) * (n == "think")
    pho.face.set(f, slosh=.35 * math.sin(f * .06), up=.5 * (n in ("think", "wait")), left=max(0, gaze), right=max(0, -gaze))
for f, m in ((1, {}), (HMM + 8, {}), (HMM + 16, {"happy": 1}), (LIGHT + 10, {"happy": 1}), (LIGHT + 18, {"surprised": 1})):
    pho.face.set(f, calm=1, **m)
word = [(p, q) for c, p, q in letters("11b_0") if c.isalpha()]
for f in range(HMM - 2, HMM + 30):                                         # his mouth is a leaf that bobs
    pho.face.set(f, bob=max(math.sin(math.pi * min(max(((f - HMM) / 24 - p) / (q - p), 0), 1)) for p, q in word))
for f, h in ((20, dad), (120, dad), (ONE + 14, lad), (210, dad), (222, lad), (C["think"] + 30, pho), (C["think"] + 36, pho), (C["think"] + 88, pho), (C["wait"] + 14, dad), (C["wait"] + 30, lad), (C["wait"] + 34, dad), (C["glow"] + 22, lad), (LIGHT + 24, dad)):
    motion.blink(h.face, f)

T = C["think"]
sounds = [("board/music/roof", 1, .30, C["glow"] + 40), *(("board/fx/wind", f, .22) for f in (1, 92, 184)), ("board/11a_0", ASK, 1.0), ("board/11a_1", ONE, 1.0), ("board/11a_2", TWO, 1.0),
          *(("board/fx/bubble", f, .4, HMM - 2) for f in (T, T + 92)), ("board/11b_0", HMM, 1.0), ("fx/laugh", C["glow"] - 14, .35, LIGHT), ("board/fx/lock", LIGHT - 2, .35),
          *(("board/fx/lock", C["hall"] + 16 + 8 * i, .30) for i in range(6)), ("board/music/show", C["hall"] - 6, .30), ("board/11c_0", C["hall"] + 72, 1.0)]
jumps(cam, cam.data, *(h.rig for h in ORDER))
render(out, C["stop"], sounds, want)
