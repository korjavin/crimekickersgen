"""Film two, scene 10, the hand: blender -b --python scenes/s210_hand.py -- <out dir> <ask|wall|out> [half] [first-last | frame frame ...]
ask (210a-c): he beats at the walls with wind, tires, sends one thin thread of air through a crack; it wanders to the crossing and tips Tiebi's beret.
wall (210d-f): Primm, blue, finds steel three times and then cardboard; inside a blue hand comes through the wall, Windman takes it, it shows him the free side.
out (210g-h): the cardboard side bursts, he steps out, they laugh; he pulls the sticker off his own back and keeps it.
The inside of the box is the cube of two_walls.py; the real box stands in the gap where scene 8 left it, its free side to +Y."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Yt, Zt, between, moods, pin, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import Stroll, brace, cutter, look, parse, put, reach, show, span, stand, to
import two_walls as tw
from two_walls import CD, CH, CW, WALL, at, way

out, part, half, want = parse(sys.argv, ("ask", "wall", "out"))
C = {"ask": dict(alone=1, please=97, beret=241, stop=397), "wall": dict(steel=1, waits=121, palm=229, stop=325), "out": dict(burst=1, mine=133, stop=245)}[part]
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
G = place["gap"]
lad = primm.build()
dad, wind, pho = tiebi.build(), windman.build(), phoboman.build()
heroes = [lad, dad, wind, pho]
moods(dad.face), moods(lad.face), moods(wind.face, 5)
spin = windman.hold(wind)
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)
cube = tw.cube() if part != "out" else []
box = warehouse.transport("transport", G, math.pi) if part != "ask" else None

if part == "ask":
    ALONE, GIVEUP, PLEASE, OUT = 26, C["please"] + 4, C["please"] + 42, C["please"] + 62
    TIPS, HIM, NARR = C["beret"] + 46, C["beret"] + 58, C["beret"] + 90
    HITS = [8, 24, 40, 56, 72, 86]
    round_ = lambda i: [at((CW - .07) * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), (CD - .06) * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)), .12 + (CH - .24) * min(1, max(0, (i + .5) / 15 + (.10 + .05 * (i % 3)) * math.sin(t * (1 if i % 2 else -1) + i)))) for t in [i * 1.7 + 7.4 * u / 60 for u in range(61)]]
    gale = fx.Wind([round_(i) for i in range(15)], width=.020, speed=1.5, long=.45, seed=5, name="gale")
    CRACK = (CW, -.10, CH - .30)
    slit = tw.lines([[(CW, -.10 + .018 * (-1) ** i, CH - .42 + .05 * i) for i in range(6)]], "crack", .005, 4)
    thread = fx.Thread([at(*p) for p in kit.smooth([(.02, -.56, .66), (.34, -.36, .84), (CW - .02, -.11, CH - .30), (.86, -.10, 1.08), (1.10, -.12, 1.14), (1.38, -.10, .98), (1.70, -.12, 1.06), (2.2, -.10, 1.28)], 70)], width=.014)
    HEAD = Vector((.95, -1.0, 1.80))                                       # over his beret
    wander = fx.Thread([Vector(p) for p in kit.smooth([(7.0, -2.2, 1.7), (5.2, -1.9, 2.05), (3.9, -1.5, 1.62), (2.9, -1.0, 2.12), (2.1, -.95, 1.98), (1.55, -1.05, 2.16), (1.24, -1.20, 1.94), (1.02, -1.16, 1.86)], 90)], width=.022, name="wander")
elif part == "wall":
    TELL = 6
    TAPS = [TELL + n for n in (3, 21, 38)]                                 # on each "Steel."
    THROUGH = TELL + 68
    COMES, NEAR, TAKES = C["waits"] + 8, C["waits"] + 34, C["waits"] + 70
    SHOW, HERE = C["palm"] + 6, C["palm"] + 22
    night = kit.mesh("fx.night", ([(x, y, z) for x in (CW + .03, CW + 3) for y in (-1.4, 1.4) for z in (-1.5, 3)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), kit.flat("fx.night", kit.hexc("#02040a"), glow=True), False)
    night.matrix_world = tw.K                                              # outside there is nothing: it hides the rest of Primm
    PALM = (CW - .015, -.06, .94)
    ring = lambda k: [(CW - .004, PALM[1] + k * .13 * math.cos(t), PALM[2] + k * .15 * math.sin(t)) for t in [i * math.tau / 40 for i in range(41)]]
    ripples = [tw.lines([ring(k)], f"ripple{i}", .0035, 3) for i, k in enumerate((1.0, 1.45, 1.95))]
    air = fx.Thread([G + Vector(p) for p in kit.smooth([(-.60, .60, 1.04), (-.64, .74, 1.16), (-.52, .82, 1.34), (-.66, .78, 1.52), (-.86, .86, 1.70), (-.80, .98, 1.92)], 50)], width=.016, name="air")
else:
    B0 = 10                                                                # the blow
    OUTSIDE = 34
    ASKED, NOBODY = 66, 96
    FRONT = G + Vector((0, warehouse.BIG[1] / 2, 0))
    blow = fx.Wind(fx.storm(FRONT + Vector((0, -.2, .55)), FRONT + Vector((-2.2, 4.2, 1.2)), 1.5, 20, 2), width=.03, speed=1.5, long=.5, seed=2, name="blow")
    puff = fx.Burst(FRONT + Vector((0, .1, .5)), "dust", (0, 1, .3), count=14, size=.36, speed=2.2, seconds=.9)
    back_tag = things.stick(wind, "T-04", back=True)
    tag = things.sticker("T-04")
    PULL, SHOWN, MINE, KEEP = C["mine"] + 8, C["mine"] + 24, C["mine"] + 38, C["mine"] + 84
kit.clean_light()


def nod(h, a, up):
    a["chest"] = X(-.10 * up) @ a["chest"] if isinstance(a["chest"], Quaternion) else a["chest"]
    return a


# ---------- ask ----------
def ask_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now == "beret":
        spot = {dad: Vector((.95, -1.05, 0)), lad: Vector((-.10, -1.45, 0)), pho: Vector((-1.15, -1.0, 0))}.get(h)
        if spot is None:
            return None
        end = air_end(f)
        turn = to(spot, {dad: (2.2, 3.2), lad: (1.2, 3.0), pho: (1.6, 3)}[h])
        Wd = where(spot, turn)
        i = heroes.index(h)
        aim = between(f, [(1, {dad: (-3, 3, 1.4), lad: (-4, 2, 1.5), pho: (0, 5, 1.2)}[h]), (C["beret"] + (30 if h is dad else 14 + 4 * i), end), *([(TIPS + 10, (1.4, 4, 1.75)), (HIM + 22, (6, -1.6, 1.5))] if h is dad else [(HIM + 6, HEAD), (HIM + 34, (6, -1.6, 1.6))])], 9)
        a, r = stand(h, f, Wd, aim, 0, i)
        if h is dad:
            tip = ease(f, TIPS, TIPS + 6)
            h.bend["beret"] = Quaternion((0, 1, 0), -.34 * tip * (1 - .75 * ease(f, TIPS + 40, TIPS + 54)) + .05 * math.sin(f * .7) * tip * (1 - ease(f, TIPS + 10, TIPS + 22)))
            hands.shape(h, "L", hold=.5)
            a = motion.touch(h, f, a, r, "L", (.105, -.10, 1.765), ease(f, TIPS + 6, TIPS + 18) * (1 - ease(f, NARR + 18, NARR + 34)), (-.35, .15, 1), (.9, -.2, -.5), palm=(-.8, .5, 0))
        elif h is lad:
            a = primm.clear(lad, a)
        return a, r, spot, turn
    if h is not wind:
        return None
    if now == "alone":                                                     # beats at the wall, one blow after the other
        beat = max(math.exp(-((f - t) / 4.0) ** 2) for t in HITS)
        far = math.sin(f * .39)
        a, r, spot, turn, Wd = tw.sits(h, f, -.14, .55, (1.0, -1.1 + .3 * far, .95 + .25 * math.sin(f * .2)), .10 + .16 * beat, .10 - .25 * beat, 2)
        hands.shape(h, "L", open=.7)
        a = reach(h, f, a, r, Wd, "L", at(CW - .04, .22, .98 + .06 * math.sin(f * .5)), .25 + .75 * beat, way(.25, .1, 1), way(1, 0, 0), pole=(1, .3, -.4))
        a = tw.fan(h, f, a, r, Wd, lerp((.14, -.46, .76), (.44, -.38, .76 + .10 * far), beat))
        return a, r, spot, turn
    tired = ease(f, GIVEUP, GIVEUP + 22)
    lift = ease(f, PLEASE - 14, PLEASE + 8)
    a, r, spot, turn, Wd = tw.sits(h, f, -.14, .55, tuple(Vector((.7, -1.2, .25)).lerp(Vector((1.0, -.75, .95)), lift)), .12 + .22 * tired * (1 - .7 * lift), 0, 2.2 - 1.6 * ease(f, GIVEUP + 10, PLEASE))
    a = tw.on_knee(h, f, a, r, Wd, "L")
    a = tw.fan(h, f, a, r, Wd, lerp((-.10, -.55, .34), (-.08, -.55, .42 + .012 * math.sin(f * .12)), lift), (.45, -.85, .1), palm=(.85, .45, 0))      # low, so that his mouth is free
    return a, r, spot, turn


def air_end(f):
    """The head of the thread in the hall."""
    P = [Vector(q) for q in ((7.0, -2.2, 1.7), (5.2, -1.9, 2.05), (3.9, -1.5, 1.62), (2.9, -1.0, 2.12), (2.1, -.95, 1.98), (1.55, -1.05, 2.16), (1.24, -1.20, 1.94), (1.02, -1.16, 1.86))]
    u = ease(f, C["beret"] - 12, TIPS) * 6.999
    return P[int(u)].lerp(P[int(u) + 1], u % 1)


# ---------- wall ----------
def wall_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now == "steel":
        if h is wind:
            return None
        if h is lad:
            half_ = .665 + .05
            goals = [(TAPS[0] - 5, G + Vector((-half_, .70, 1.42))), (TAPS[1] - 6, G + Vector((-half_, .70, 1.02))), (TAPS[2] - 7, G + Vector((half_, .70, 1.36))), (THROUGH - 14, G + Vector((-.10, .80, .90))), (THROUGH - 1, G + Vector((-.12, .22, .84)))]
            p = between(f, [(1, G + Vector((-.55, .95, 1.30))), *goals], 6)
            back = sum(math.exp(-((f - t - 3) / 2.2) ** 2) for t in TAPS)    # steel throws him back
            p = p + Vector((0, .07 * back, 0))
            low = ease(f, THROUGH - 20, THROUGH + 2)
            spot = G + Vector((.10, .96, 0))
            turn = -.10
            Wd = where(spot, turn)
            a, r = stand(h, f, Wd, p + Vector((0, -.1, .1)), .10 + .34 * low, 4)
            a["chest"] = Zt(.30 * low) @ a["chest"]
            hands.shape(h, "R", open=.8 - .5 * low), hands.shape(h, "L", open=.5)
            a = reach(h, f, a, r, Wd, "R", p, 1, (.05, -1, .25 * (1 - low)), (0, -.3, -1), pole=(-.8, .4, -.5))
            a = motion.touch(h, f, a, r, "L", (.42, .05, 1.0), .8, (.4, -.4, -.7), (.8, .5, -.4), palm=(0, 0, -1))
            return a, r, spot, turn
        spot = {dad: G + Vector((2.0, 2.15, 0)), pho: G + Vector((1.15, 2.85, 0))}[h]
        turn = to(spot, G + Vector((0, .4, 0)))
        a, r = stand(h, f, where(spot, turn), between(f, [(1, G + Vector((-.5, .7, 1.3))), (THROUGH - 8, G + Vector((0, .6, .8)))], 8), .10 if h is dad else .03, heroes.index(h))
        return a, r, spot, turn
    if h is wind:
        if now == "waits":
            seen = ease(f, COMES + 3, COMES + 15)
            a, r, spot, turn, Wd = tw.sits(h, f, -.06, .50, tuple(Vector((.5, -1.0, .50)).lerp(Vector((CW, -.02, .72)), seen)), .22 - .10 * seen, .12 * seen, .8)
            give = ease(f, NEAR, NEAR + 14)
            take = ease(f, TAKES, TAKES + 8)
            hands.shape(h, "L", hold=.35 + .4 * take, open=.30 * (1 - take))
            a = tw.on_knee(h, f, a, r, Wd, "L")
            back = .035 * math.sin((f - NEAR) * .22) * give * (1 - take)
            goal = Vector((.200 - back, -.02, .775 + .02 * math.sin(f * .3) * (1 - take))).lerp(Vector((.43, -.02, .700)), take)
            a = reach(h, f, a, r, Wd, "L", at(*goal), give, way(1, -.05, -.22), way(0, 0, -1), pole=(.8, .3, -1))
            return tw.fan(h, f, a, r, Wd, (-.10, -.55, .40), (.45, -.85, .1), palm=(.85, .45, 0)), r, spot, turn
        go = ease(f, SHOW, HERE)
        a, r, spot, turn, Wd = tw.sits(h, f, .40, .72, (CW, -.05, .9), .10, .10, .6)
        hands.shape(h, "L", open=.25 + .55 * go)
        p = Vector((CW - .16, -.10, .82)).lerp(Vector((CW - .012, -.06, 1.04)), go)
        a = reach(h, f, a, r, Wd, "L", at(*p), 1, way(.10, -.05, 1), way(1, 0, 0), pole=(1, .3, -.6))
        return tw.fan(h, f, a, r, Wd, (.30, -.50, .22), (.6, -.75, .1), palm=(.8, .5, 0)), r, spot, turn
    if h is lad:                                                           # outside, only his arm is seen
        spot, turn = at(CW + (.24 if now == "waits" else .44), .0, 0) + Vector((0, 0, -.55)), 0
        Wd = where(spot, turn)
        if now == "waits":
            come = ease(f, COMES - 4, COMES + 12)
            take = ease(f, TAKES + 2, TAKES + 9)
            a, r = stand(h, f, Wd, at(0, 0, .8), .12, 4)
            hands.shape(h, "R", open=.55 * (1 - take), hold=.8 * take)
            return reach(h, f, a, r, Wd, "R", at(*lerp((CW + .10, 0, .66), (.275, -.02, .672 + .006 * math.sin(f * .2)), come)), 1, way(-1, 0, .10), way(0, 0, 1), pole=(-.6, .4, -1)), r, spot, turn
        a, r = stand(h, f, Wd, at(0, 0, .8), .12, 4)
        B, Ww = M[wind]
        wrist = Ww @ B["hand.L"].to_translation()
        hands.shape(h, "R", hold=1)
        return reach(h, f, a, r, Wd, "R", wrist + way(-.055, -.055, .045), 1, way(-.75, -.45, .45), way(-.35, .75, .35), pole=(-.6, .4, -1)), r, spot, turn
    return None


# ---------- out ----------
step = Stroll(wind, FRONT + Vector((0, -.45, 0)), FRONT + Vector((-.15, .95, 0)), B0 + 13, 1.0, t0=1.0) if part == "out" else None


def out_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now == "burst":
        if h is wind:
            up = ease(f, B0 - 2, B0 + 14)
            a, r, spot, turn = step.at(f)
            if up < 1:
                a = {**motion.idle(h, f, f / 24), **motion.planted(h, (0, .10, -.62 * (1 - up)), .05)}
                r = Vector((0, .10, -.62 * (1 - up)))
                a["spine"], a["chest"] = X(.35 * (1 - up)), X(.55 * (1 - up))
            Wd = where(spot, turn)
            a = look(h, a, r, Wd, between(f, [(1, FRONT + Vector((-.4, 3, 1.3))), (ASKED - 4, FRONT + Vector((1.4, 1.6, 1.6))), (NOBODY - 6, FRONT + Vector((.1, 3.4, 1.5)))], 9), 1, 1.2, .2)
            high = ease(f, B0 + 2, B0 + 12) * (1 - ease(f, ASKED - 12, ASKED + 6))
            a = windman.carry(h, a, 1)
            a = motion.touch(h, f, a, r, "R", r + Vector((-.42, -.40, 1.72)), high, (-.35, -.75, .55), (-1, .3, -.3), palm=(.8, -.2, .3))
            finger = ease(f, NOBODY - 6, NOBODY + 5) * (1 - ease(f, NOBODY + 26, NOBODY + 36))
            hands.shape(h, "L", open=.6 * (1 - finger), point=finger)
            a = motion.touch(h, f, a, r, "L", (.20, -.52, 1.50 + .02 * math.sin(f * .8)), finger, (-.05, -.15, 1), (.9, .3, -.7), palm=(-1, -.2, 0))
            return a, r, spot, turn
        spot = {lad: FRONT + Vector((1.40, 1.15, 0)), dad: FRONT + Vector((1.95, 1.90, 0)), pho: FRONT + Vector((1.05, 2.45, 0))}[h]
        i = heroes.index(h)
        turn = to(spot, FRONT + Vector((-.9, .9, 0)))
        Wd = where(spot, turn)
        shield = ease(f, B0 - 1 + i, B0 + 6 + i) * (1 - ease(f, B0 + 28 + 3 * i, B0 + 40 + 3 * i))
        laugh = ease(f, B0 + 32 + 3 * i, B0 + 44 + 3 * i) * (1 - .6 * ease(f, NOBODY, NOBODY + 14))
        face = Vector((0, .3, .9)).lerp(step.at(f)[2] - FRONT + Vector((0, 0, 1.6)), ease(f, B0 + 8, B0 + 20))
        a, r = stand(h, f, Wd, FRONT + face, -.05 * shield + .04 * laugh, i)
        a["chest"] = X(-.14 * shield + .05 * laugh * math.sin(f * .95 + i)) @ a["chest"]
        if h is lad:
            a = primm.clear(lad, a)
        k = {lad: "L", dad: "R", pho: "R"}[h]
        sd = 1 if k == "L" else -1
        J = h.joints
        brow = Vector(J["head"][0]) + r + (Vector((sd * .06, -.36, .26)) if h is pho else Vector((sd * .02, -.22, .17)))
        hands.shape(h, k, open=.5 * shield)
        a = motion.touch(h, f, a, r, k, brow, shield, (-sd * .9, -.25, .35), (sd, -.1, -.4), palm=(0, -1, 0))
        if h is dad and laugh:                                             # holds his belly
            hands.shape(h, "L", hold=.4)
            a = motion.touch(h, f, a, r, "L", r + Vector((-.02, -.165, 1.10)), laugh, (-1, -.12, .1), (1, .3, -.5), palm=(0, 1, 0))
        return a, r, spot, turn
    if h in (dad, pho):
        return None
    S = FRONT + Vector((-.15, .95, 0))
    if h is wind:
        spot, turn = S, lerp((to((0, 0), (-1, .75)),), (to((0, 0), (-1, .10)),), ease(f, PULL + 4, SHOWN + 2))[0]
        Wd = where(spot, turn)
        a, r = stand(h, f, Wd, between(f, [(1, S + Vector((-1, 1.2, 1.5))), (SHOWN - 8, S + Vector((-.75, -.05, 1.15))), (KEEP + 6, S + Vector((-2, .3, 1.55)))], 9), .03, 3)
        a = windman.carry(h, a, .8, 0)
        hold = Vector((.055, -.40, 1.27 + .004 * math.sin(f * .13)))        # middle of the lower edge of the sticker, before his chest
        rub = Vector((.012 * math.sin(f * .42), 0, 0)) * (SHOWN < f < KEEP)
        path = between(f, [(1, (.16, .17, 1.45)), (PULL, (.30, .16, 1.62)), (PULL + 6, (.46, -.22, 1.52)), (SHOWN - 5, hold + Vector((.0, 0, .05))), (KEEP, (.02, -.265, 1.22))], 7)
        hands.shape(h, "L", hold=1)
        a = motion.touch(h, f, a, r, "L", path + rub, 1, Vector((-.2, .5, -.8)).lerp(Vector((-.80, -.35, .35)), ease(f, PULL, SHOWN - 4)), (1, .2, -.4), palm=Vector((0, -1, 0)).lerp(Vector((.0, 1, .1)), ease(f, PULL, SHOWN - 4)))
        return a, r, spot, turn
    spot = S + Vector((-.25, 1.02, 0))
    turn = to(spot, S + Vector((-1.2, -.35, 0)))
    a, r = stand(h, f, where(spot, turn), between(f, [(1, S + Vector((-.1, 0, 1.6))), (PULL + 2, S + Vector((.1, .1, 1.4))), (SHOWN - 2, S + Vector((-.5, 0, 1.30))), (KEEP + 4, S + Vector((-.1, 0, 1.65)))], 8), .05 + .06 * ease(f, SHOWN - 4, SHOWN + 8), 4)
    return primm.clear(lad, a), r, spot, turn


# ---------- the loop ----------
plan = {"ask": ask_at, "wall": wall_at, "out": out_at}[part]
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    M = {}
    for h in (wind, dad, pho, lad):                                        # Windman first: the blue hand holds his wrist
        got = plan(h, f)
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        M[h] = put(h, f, *got[:4])
    inside = now in ("alone", "please", "waits", "palm")
    for o in cube:
        key(o, f, hide_render=not inside)
    sway = Vector((.010 * math.sin(f * .05), 0, .007 * math.sin(f * .07)))
    if part == "ask":
        # The fan: wild, then dying, then a breath.
        turns = f * 1.35 if now == "alone" else 97 * 1.35 + 9 * (1 - math.exp(-n / 9)) + max(0, f - PLEASE + 10) * .16
        key(spin, f, rotation_euler=(0, turns, 0))
        gale.at(f, 1 if now == "alone" else .8 * (1 - ease(n, 2, 14)) if now == "please" else 0)
        for o in slit:
            key(o, f, hide_render=not (now == "please" and f > OUT - 14))
        thread.at(f, ease(f, OUT - 4, C["beret"] + 14) if now == "please" else 0)
        wander.at(f, ease(f, C["beret"] - 12, TIPS) if now == "beret" else 0, .55 * ease(f, HIM + 10, C["stop"]))
        shake = .010 * max(math.exp(-abs(f - t) * .5) for t in HITS) * math.sin(f * 2.4) if now == "alone" else 0
        eye, target, lens = {"alone": lambda: (at(.10 + shake, -4.1, .92), at(.02 + shake, 0, .67 + shake), 47),
                             "please": lambda: (at(*lerp((.12, -4.0, .86), (.48, -3.7, .88), ease(u, .1, 1))), at(*lerp((.04, 0, .66), (.42, 0, .74), ease(u, .3, 1))), 47),
                             "beret": lambda: (Vector(lerp((.30, 4.3, 1.50), (.42, 3.0, 1.56), ease(u, .1, 1))) + sway, Vector(lerp((.30, -1.2, 1.30), (.35, -1.2, 1.45), ease(u, .1, 1))), 36)}[now]()
    elif part == "wall":
        key(spin, f, rotation_euler=(0, .5 + f * .02, 0))
        box["fold"](f, .02), key(box["root"], f, location=G, rotation_euler=(0, 0, math.pi))
        key(night, f, hide_render=not inside)
        for i, r_ in enumerate(ripples):
            on = now == "palm" and f >= HERE - 2 and (f - HERE + 2 - 5 * i) % 26 < 17 and f >= HERE - 2 + 5 * i
            for o in r_:
                key(o, f, hide_render=not on)
        air.at(f, 1 if now == "steel" else 0)
        eye, target, lens = {"steel": lambda: (G + Vector(lerp((-3.35, 2.75, 1.45), (-3.10, 2.60, 1.40), u)) + sway, G + Vector((.2, 1.38, 1.02)), 32),
                             "waits": lambda: (at(*lerp((.16, -4.0, .90), (.22, -3.5, .86), u)), at(*lerp((.04, 0, .66), (.16, 0, .69), u)), 47),
                             "palm": lambda: (at(*lerp((.02, -1.80, 1.10), (.08, -1.66, 1.08), u)), at(.50, -.06, .90), 58)}[now]()
    else:
        since = (f - B0) / 24
        box["burst"](f, since)
        blown = ease(f, B0, B0 + 7)
        box["fold"](f, tuple(.02 + (k + .05 * math.sin(since * 9) * math.exp(-max(since, 0) * 3) - .02) * blown for k in (1.05, .62, .40, .40)))
        key(box["root"], f, location=G + Vector((.012 * math.sin(f * 2.3), 0, 0)) * (f < B0), rotation_euler=(0, 0, math.pi))
        blow.at(f, ease(f, B0 - 1, B0 + 3) * (1 - ease(f, B0 + 22, B0 + 40)) if now == "burst" else 0)
        puff.at(f, since / .9, cam)
        key(spin, f, rotation_euler=(0, f * 1.2 if f < B0 + 30 else (B0 + 30) * 1.2 + 14 * (1 - math.exp(-(f - B0 - 30) / 18)), 0))
        key(back_tag, f, hide_render=now == "mine" and f >= PULL)
        held = now == "mine" and f >= PULL
        show(tag, held, f)
        if held:
            B, Wd = M[wind]
            grip = Wd @ (B["thumb2.L"].to_translation() * .5 + B["index2.L"].to_translation() * .5)
            t = ease(f, PULL, SHOWN - 2)
            face_ = Wd.to_3x3() @ Vector((-.35, .25, 0)).lerp(Vector((-.12, -1, .34)), t)
            pin(tag, f, grip + Wd.to_3x3() @ Vector((-.10, -.012, -.045)), face_, Wd.to_3x3() @ Vector((0, .25, 1)))
        S = FRONT + Vector((-.15, .95, 0))
        eye, target, lens = {"burst": lambda: (FRONT + Vector(lerp((-3.5, 2.9, 1.42), (-3.1, 2.8, 1.45), u)) + sway, FRONT + Vector(lerp((.35, .80, 1.02), (.45, 1.0, 1.10), u)), 30),
                             "mine": lambda: (S + Vector(lerp((-3.0, .35, 1.56), (-2.65, .30, 1.52), u)) + sway, S + Vector((0, .38, 1.36)), 42)}[now]()
    shot(cam, f, tuple(eye), tuple(target), lens)
    tw.lit(place, f, eye, target, inside)

# ---------- cloth, faces, voices ----------
bounds = [*C.values()]
if want and "-" not in want[0]:
    for f in frames:
        if (part, cut(f)) != ("ask", "alone") and (part, cut(f)) != ("ask", "please"):
            primm.coat(lad, f, f)
else:
    for name, a, b in zip(C, bounds, bounds[1:]):
        a, b = max(a, frames[0]), min(b - 1, frames[-1])
        if a <= b and name not in ("alone", "please"):
            primm.coat(lad, a, b)
for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1)
if part == "ask":
    motion.speak(wind.face, talk("210a_0"), ALONE), motion.speak(wind.face, talk("210b_0"), PLEASE), motion.speak(dad.face, talk("210c_0"), HIM)
    for f, v in ((1, .9), (ALONE - 3, .9), (ALONE, 0), (ALONE + 36, 0), (ALONE + 40, .9), (C["please"] + 8, .7), (PLEASE - 2, .5), (PLEASE, 0), (PLEASE + 22, 0), (PLEASE + 30, .35)):
        wind.face.set(f, sad=v)
    for f, v in ((1, 1), (C["please"] + 4, .8), (PLEASE - 6, 0)):
        wind.face.set(f, down=v)
    for f, v in ((TIPS + 8, 0), (TIPS + 16, .8), (HIM - 3, .5), (HIM, 0), (HIM + 28, 0), (HIM + 34, 1)):
        dad.face.set(f, smile=v)
    for f, v in ((HIM + 6, 0), (HIM + 16, .9)):
        lad.face.set(f, smile=v)
    pho.face.set(C["beret"], calm=1, surprised=0), pho.face.set(C["beret"] + 20, calm=1, surprised=.8), pho.face.set(HIM + 8, calm=1, surprised=.8), pho.face.set(HIM + 18, calm=1, happy=1)
    blinks = {dad: (C["beret"] + 14, HIM + 40), lad: (C["beret"] + 30, HIM + 50)}
    sounds = [("board/fx/wind", 1, .75, 100), *[("board/fx/tap", t, .8) for t in HITS], ("board/210a_0", ALONE, 1.15), ("fx/hall", C["please"], .5), ("board/music/two_walls", C["please"] + 14, .30), ("board/210b_0", PLEASE, 1.15), ("board/fx/thread", OUT - 4, .45), ("board/fx/thread", C["beret"], .4, TIPS + 10),
              ("board/210c_0", HIM, 1.0), ("board/210c_1", NARR, 1.0), ("fx/hall", C["beret"], .5)]
elif part == "wall":
    motion.speak(lad.face, talk("210d_0"), TELL)
    for f, v in ((C["waits"], .7), (COMES + 6, .7), (COMES + 14, 0), (TAKES, 0), (TAKES + 12, 0)):
        wind.face.set(f, sad=v)
    for f, v in ((COMES + 4, 0), (COMES + 12, .8), (TAKES + 4, .5)):
        wind.face.set(f, up=v)
    for f, v in ((TAKES + 2, 0), (TAKES + 14, .8)):
        wind.face.set(f, smile=v)
    dad.face.set(THROUGH, smile=0), dad.face.set(THROUGH + 10, smile=.8)
    pho.face.set(C["steel"] + 1, calm=1, surprised=.6), pho.face.set(THROUGH + 4, calm=1, happy=1)
    blinks = {dad: (24, 66), lad: (30, 60)}
    sounds = [("board/music/two_hand", 1, .30), ("board/fx/phase", 1, .5), ("board/210d_0", TELL, 1.0), *[("board/fx/tap", t, .7) for t in TAPS], ("board/fx/phase", THROUGH - 4, .6), ("fx/hall", 1, .4), ("board/fx/phase", COMES - 4, .6), ("board/fx/tap", TAKES + 6, .35), ("board/fx/tap", HERE - 1, .6), ("board/210f_0", HERE + 4, 1.0)]
else:
    motion.speak(lad.face, talk("210g_0"), ASKED), motion.speak(wind.face, talk("210g_1"), NOBODY), motion.speak(wind.face, talk("210h_0"), MINE)
    for h, i in ((lad, 0), (dad, 1)):
        for f, v in ((B0 + 24 + 3 * i, 0), (B0 + 34 + 3 * i, 1), *(((ASKED - 5, 1), (ASKED - 1, 0), (ASKED + 24, 0), (ASKED + 30, .5)) if h is lad else ((NOBODY, 1), (NOBODY + 14, .6))), (C["mine"] - 1, .5), (C["mine"], 0)):
            h.face.set(f, laugh=v)
    for f, v in ((ASKED + 22, 0), (ASKED + 28, 1), (C["mine"], .5), (PULL, 0)):
        lad.face.set(f, smile=v)
    pho.face.set(B0, calm=1, surprised=1), pho.face.set(B0 + 34, calm=1, surprised=1), pho.face.set(B0 + 44, calm=1, happy=1)
    for f, v in ((1, 0), (B0 + 2, 0), (B0 + 10, 1), (ASKED - 6, 1), (ASKED + 6, .3), (NOBODY - 2, 0)):
        wind.face.set(f, laugh=v)
    for f, v in ((NOBODY + 28, 0), (NOBODY + 34, 1), (C["mine"] - 1, 1), (C["mine"], .3), (PULL, 0), (KEEP, 0), (KEEP + 10, .6)):
        wind.face.set(f, smile=v)
    for f, v in ((C["mine"], 0), (PULL + 4, 0), (PULL + 12, .9), (KEEP, .5)):
        lad.face.set(f, up=v)
    blinks = {dad: (B0 + 50, 104), lad: (B0 + 46, 100, SHOWN + 6, KEEP - 6)}
    sounds = [("board/music/two_hand", 1, .30), ("board/fx/burst", B0 - 1, .9), ("fx/laugh", B0 + 34, .35, ASKED + 6), ("board/210g_0", ASKED, 1.0), ("board/210g_1", NOBODY, 1.0), ("fx/hall", 1, .4), ("fx/step", B0 + 20, .4), ("fx/step", B0 + 34, .4), ("board/fx/tap", PULL, .6), ("board/210h_0", MINE, 1.0)]
for h, at_ in blinks.items():
    for f in at_:
        motion.blink(h.face, f)
if part == "wall":
    ghost = fx.Phase(lad, wall=((0, WALL + .004, 0), (0, 1, 0)))
    for f in frames:
        ghost.at(f, 1 if cut(f) != "steel" else .72 + .28 * ease(f, THROUGH - 10, THROUGH), near=1)
jumps(cam, cam.data, place["key"], *place["rims"], *(o.data for o in place["rims"]), *(h.rig for h in heroes))
render(out, C["stop"] - 1, sounds, want)
