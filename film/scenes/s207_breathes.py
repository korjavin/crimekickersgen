"""Film two, scene 7, one box breathes: blender -b --python scenes/s207_breathes.py -- <out dir> <harder|still> [half] [first-last | frame frame ...]
harder (207a, 207b): his wind breaks on closed boxes, he blows harder, the shelf falls, Tiebi dives clear by a hair. still (207c-207e): the fan is folded, "do not breathe", three hold their breath, far away one box breathes.
Everybody looks along -Y; the shelf that falls stands at the right, y -11.4 to -8.6."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Zt, between, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from spark import clear
from two_common import brace, cutter, look, parse, put, reach, span, stand, to

out, part, half, want = parse(sys.argv, ("harder", "still"))
HARD = part == "harder"
C = dict(blows=1, falls=129, stop=229) if HARD else dict(shame=1, cheeks=119, box=189, stop=323)
s = kit.stage(bg="#02040a" if HARD else "#000000", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
lad = None if HARD else primm.build()
dad, wind = tiebi.build(), windman.build()
pho = None if HARD else phoboman.build()
heroes = [h for h in (lad, dad, wind, pho) if h]
for h in (lad, dad):
    if h:
        moods(h.face)
moods(wind.face, 5)
spin = windman.hold(wind)
talk = lambda n: json.loads((FILM / "sound/board" / (n + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)
UPRIGHT = {h: h.joints["hips"][0][2] for h in heroes}


def beret(f, M=None, W=None, goal=None):
    """The beret on his head, or loose in the room at goal (a matrix of the bone's lower end)."""
    b, rest = dad.rig.pose.bones["beret"], dad.rest
    b.matrix_basis = (M["head"] @ rest["head"].inverted() @ rest["beret"]).inverted() @ W.inverted() @ goal @ rest["beret"].to_3x3().to_4x4() if goal else Matrix()
    b.keyframe_insert("location", frame=f), b.keyframe_insert("rotation_quaternion", frame=f)


# ---------- the shelf falls ----------
if HARD:
    A, B = C["blows"], C["falls"]
    STAND = Vector((-1.45, -12.5, 0))
    GUSTS, LAND = (A + 14, A + 58, A + 98), B + 44                         # when the fan swings; the shelf hits the floor
    ASK, NARR, SHOUT = A + 8, A + 38, B + 3
    LEAP, DOWN = B + 31, B + 46                                            # Tiebi
    FROM, FLAT = Vector((.75, -10.9, 0)), Vector((-.05, -13.25, 0))
    HUB = STAND + Vector((.75, .10, 1.45))
    paths, rnd = [], __import__("random").Random(4)
    for i in range(30):                                                    # to the boxes, and off them again to every side
        hit = Vector((2.50, rnd.uniform(-11.9, -8.4), rnd.uniform(.25, 3.7)))
        off = (hit - Vector((2.5, -10.6, 1.7))).normalized() * rnd.uniform(.7, 1.3)
        a0, side = HUB + Vector((0, rnd.uniform(-.10, .10), rnd.uniform(-.14, .14))), Vector((0, rnd.uniform(-.4, .4), rnd.uniform(-.3, .3)))
        paths.append([Vector(p) for p in kit.smooth([tuple(p) for p in (a0, a0.lerp(hit, .35) + side, a0.lerp(hit, .75) + side * .4, hit, hit + off * .5 + Vector((-.10, 0, 0)), hit + off + Vector((-.55, 0, .1)), hit + off * 1.15 + Vector((-.95, 0, .35)))], 46)])
    gale = fx.Wind(paths, .030, 1.5, .55, 2, name="gale")
    dust = [fx.Burst((x, y, .15), "dust", way=(-.2, -.4, 1), count=12, size=.62, speed=1.7, seconds=1.9, seed=i) for i, (x, y) in enumerate(((-1.2, -11.2), (.2, -11.6), (1.5, -11.4), (-.6, -9.6), (1.0, -10.4)))]
    kit.clean_light()
    sight = fx.Sight(keep=[wind, spin.parent], dim=40)


def swing(f):
    """0: the arm is drawn back, 1: it has struck."""
    v = 0.0
    for g in GUSTS:
        v = v * (1 - ease(f, g - 16, g - 3)) + ease(f, g - 2, g + 5) * (f >= g - 2)
    return min(v, 1)


def hard_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if h is wind:
        turn = 1.28
        Wd = where(STAND, turn)
        if now == "blows":
            v = swing(f)
            r = Vector((0, .10 - .26 * v, -.10 - .05 * v))
            a = motion.idle(wind, f, f / 24)
            a.update(brace(wind, a, r, {"L": (.22, -.30, 0), "R": (-.22, .26, 0)}))
            a["spine"], a["chest"] = Zt(-.25 + .35 * v) @ X(-.10 + .26 * v), Zt(-.60 + .85 * v) @ X(-.12 + .34 * v)
            a = look(wind, a, r, Wd, (2.6, -11.6, 1.5), .85, 1.0, 0)
            a = motion.touch(wind, f, a, r, "R", Vector((-.62, .10, 1.72)).lerp(Vector((.02, -.80, 1.38)), v), 1, Vector((-.35, -.55, .75)).lerp(Vector((.06, -1, .05)), v), (-.8, .5, -.4), palm=Vector((.7, -.6, 0)).lerp(Vector((1, 0, .1)), v))
            hands.shape(wind, "L", fist=.7)
            a = motion.touch(wind, f, a, r, "L", Vector((.42, -.42, 1.12)).lerp(Vector((.50, .22, .98)), v), 1, (.1, -.8, .3), (.8, .5, -.6), palm=(-1, 0, 0))
            return a, r, STAND, turn
        shock = ease(f, LAND - 4, LAND + 3)
        jolt = math.exp(-max(f - LAND, 0) * .16) * (f >= LAND)
        r = Vector((0, -.16 + .30 * shock, -.13 - .03 * jolt))
        a = motion.idle(wind, f, f / 24)
        a.update(brace(wind, a, r, {"L": (.22, -.30 + .34 * shock, .05 * math.sin(math.pi * shock)), "R": (-.22, .26, 0)}))
        a["spine"], a["chest"] = X(.16 - .26 * shock), Zt(.25 * (1 - shock)) @ X(.22 - .34 * shock)
        a = look(wind, a, r, Wd, between(f, [(1, (2.6, -11.6, 1.5)), (LAND - 2, (.6, -11.5, .8)), (LAND + 16, (-.05, -13.6, .5))], 6), .95, 1.2, .1)
        a = motion.touch(wind, f, a, r, "R", Vector((.02, -.80, 1.38)).lerp(Vector((-.60, -.26, .98)), shock), 1, Vector((.06, -1, .05)).lerp(Vector((-.5, -.8, .1)), shock), (-.8, .5, -.4), palm=Vector((1, 0, .1)).lerp(Vector((.2, 0, 1)), shock))
        hands.shape(wind, "L", open=.9 * shock, fist=.6 * (1 - shock))
        a = motion.touch(wind, f, a, r, "L", Vector((.50, .22, .98)).lerp(Vector((.42, -.52, 1.42)), shock), 1, Vector((.1, -.8, .3)).lerp(Vector((.2, -.3, 1)), shock), (.8, .5, -.6), palm=Vector((-1, 0, 0)).lerp(Vector((0, -1, 0)), shock))
        return a, r, STAND, turn
    if now == "blows":
        return None
    # Tiebi under the shelf: shouts at Windman, hears it, dives towards us.
    fly = ease(f, LEAP, DOWN) if f < DOWN else 1.0
    u = min(max((f - LEAP) / (DOWN - LEAP), 0), 1)
    spot = FROM.lerp(FLAT, u)
    turn = lerp((to(FROM, STAND), 0, 0), (to(FROM, FLAT) + .12, 0, 0), ease(f, LEAP - 7, LEAP + 1))[0]
    Wd = where(spot, turn)
    a, r = stand(dad, f, Wd, between(f, [(1, STAND + Vector((0, 0, 1.6))), (B + 21, (2.4, -10.2, 3.0)), (LEAP - 4, FLAT + Vector((0, 0, .8)))], 6), .06, 2)
    duck = ease(f, LEAP - 8, LEAP)
    if u == 0:
        r = Vector((0, .10 * duck, -.26 * duck))
        a.update(motion.planted(dad, r))
        a["spine"], a["chest"] = X(.35 * duck) @ a["spine"], X(.45 * duck) @ a["chest"]
        for sd, k in ((1, "L"), (-1, "R")):                                # both arms up: stop!
            hands.shape(dad, k, open=.9)
            a = motion.touch(dad, f, a, r, k, Vector((sd * .36, -.44, 1.62 + .05 * math.sin(n * .8 + sd))).lerp(Vector((sd * .40, .25, .95)), duck), ease(f, B - 6, B + 4), (sd * .15, -.3, 1), (sd, .3, -.6), palm=(0, -1, 0))
        return a, r, spot, turn
    slide = ease(f, DOWN, DOWN + 12)
    tilt = lerp((.45, 0, 0), (1.52, 0, 0), ease(u, .05, .75))[0]
    high = .70 + .62 * u - 1.16 * u * u                                     # height of the hips: up, and down to the floor
    raise_ = ease(f, DOWN + 18, DOWN + 34)
    r = Vector((0, 0, max(high, .155) - UPRIGHT[dad]))
    a = motion.idle(dad, f, f / 24)
    a["hips"], a["spine"], a["chest"] = X(tilt), X(tilt - .10 - .12 * raise_), X(tilt - .18 - .25 * raise_)
    a["neck"], a["head"] = X(tilt - .6), Zt(-.5 * raise_) @ X(tilt - 1.0 - .15 * raise_)
    back = lambda x, k: X(tilt + k) @ Vector((x, 0, -1))
    for sd, k in ((1, "L"), (-1, "R")):
        bend = .25 * math.sin(math.pi * u) + .10
        a["thigh." + k], a["shin." + k], a["foot." + k] = back(sd * .20, -.05 - .35 * (1 - u) * (sd > 0)), back(sd * .10, .5 * (1 - u) * (sd > 0) + .04), X(tilt) @ Vector((sd * .3, -.25 - .75 * (1 - u), -1))
        a["arm." + k], a["fore." + k] = Vector((sd * .45, -1, .25)).lerp(Vector((sd * .75, -.8, -.12)), u), Vector((sd * .1, -1, .2)).lerp(Vector((-sd * .25, -1, -.10)), u)
        hands.shape(dad, k, open=.8)
        a = motion.wrist(dad, a, k, Vector((-sd * .1, -1, .05)), (0, 0, -1))
    spot = spot + Vector((0, -.35 * slide, 0))
    return a, r, spot, turn


# ---------- still ----------
if not HARD:
    P, D, E = C["shame"], C["cheeks"], C["box"]
    FOLD, PLEASE = P + 22, P + 46                                          # the fan closes, he asks
    BREATH, THERE = E + 18, E + 92
    LONE = Vector((1.55, -8.4, 0))
    box = warehouse.transport("lone box", LONE, -.12)
    black = [kit.mesh(f"fx.veil{i}", ([(-1.5, 0, -.1), (1.5, 0, -.1), (1.5, 0, 2.2), (-1.5, 0, 2.2)], [(0, 1, 2, 3)]), clear(f"fx.veil{i}", "#000000", .60), False) for i in range(4)]
    for i, o in enumerate(black):
        o.location, o.visible_shadow = LONE + Vector((0, -.95 - .03 * i, 0)), False
    breath = fx.Breath(size=4.2, seed=3)
    HALL = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("warehouse") and not o.name.startswith("warehouse.lone")]


def cheeks(h):
    """Two round cheeks that swell: set the shape "puff"."""
    mouth = [Vector(v.co) for v in h.face.parts["mouth"].data.vertices]
    at, front = sum(mouth, Vector()) / len(mouth), things._front(h)
    skin = kit.toon("cheeks", *((primm.SKIN, primm.SKIN_D) if h is lad else (tiebi.SKIN, kit.hexc("#a85a2a"))))
    out_ = []
    for sd in (1, -1):
        c = Vector((sd * .046, front(sd * .046, at.z) + .016, at.z + .004))
        o = kit.mesh(f"cheek.{sd}", kit.ball(c, (.040, .036, .038)), skin)
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="flat")
        k.data.foreach_set("co", [x for v in o.data.vertices for x in (c + (v.co - c) * .3 + Vector((0, .05, 0)))])
        h.skin(o, ["head"])
        kit.ink_outline(o, .003)
        out_.append((o, k))
    return out_


PUFF = [] if HARD else [c for h in (lad, dad) for c in cheeks(h)]


def still_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now == "box":                                                       # alone in the black; he hears it, lifts his head, points
        if h is not wind:
            return None
        spot, turn = Vector((-.78, -14.2, 0)), .42
        Wd = where(spot, turn)
        found = ease(f, THERE - 26, THERE - 8)
        a, r = stand(wind, f, Wd, between(f, [(1, (-.3, -15.6, .7)), (THERE - 26, LONE + Vector((0, 0, 1.2)))], 16), .05 * (1 - found), 3, .95)
        a["head"] = a["head"] @ Quaternion((0, 1, 0), .16 * (1 - found) * ease(n, 6, 24))
        point = ease(f, THERE - 10, THERE + 4)
        hands.shape(wind, "L", point=point)
        return reach(wind, f, a, r, Wd, "L", spot + Vector((.75, .42, 1.42)), point, (.8, .7, .06), (0, 0, -1), pole=(.8, .3, -.8)), r, spot, turn
    if now == "cheeks":
        shy = .010 * math.sin(f * .9) * ease(n, 30, 60)                    # they begin to tremble
        big = ease(n, 2, 14)
        spot, turn = {dad: (Vector((-.66, -14.0, 0)), .16), lad: (Vector((.02, -14.06, -.06)), 0), pho: (Vector((.74, -14.0, .52)), -.14)}[h] if h is not wind else (None, 0)
        if spot is None:
            return None
        Wd = where(spot, turn)
        aim = between(f, [(1, (spot.x * .6, -17.5, 1.6)), (D + 34 + 5 * heroes.index(h), (spot.x * -.4, -16.4, 1.62)), (D + 54, (spot.x * .6, -17.5, 1.62))], 7)
        a, r = stand(h, f, Wd, aim, 0, heroes.index(h), .9)
        r = r + Vector((shy, 0, .025 * big))
        a.update(motion.planted(h, r))
        if h is pho:                                                       # his palms shut the grilles of the helmet
            for sd, k in ((1, "L"), (-1, "R")):
                hands.shape(pho, k, open=.5)
                a = motion.touch(pho, f, a, r, k, (sd * .43, -.10, 1.08), ease(n, 0, 10), (-sd * .12, -.2, 1), (sd, .2, -.8), palm=(-sd, 0, 0))
        if h is lad:                                                       # holds his nose
            m = lad.joints["head"][0]
            hands.shape(lad, "R", hold=.9)
            a = motion.touch(lad, f, a, r, "R", NOSE + Vector((-.012, -.006, .010)), ease(n, 3, 13), (.45, .35, .8), (-1, .2, -.7), palm=(.3, .9, -.3))
        return a, r, spot, turn
    if h is wind:
        spot, turn = Vector((-1.30, -13.6, 0)), .42
        Wd = where(spot, turn)
        shame = 1 - ease(f, PLEASE - 12, PLEASE)
        a, r = stand(wind, f, Wd, between(f, [(1, (-.7, -14.8, .2)), (PLEASE - 10, (.2, -15.2, 1.35)), (PLEASE + 30, (.9, -14.6, 1.4))], 11), .10 * shame, 3, 1)
        a = windman.carry(wind, a, .55 * (1 - ease(f, P + 2, P + 20)))
        ask = ease(f, PLEASE - 6, PLEASE + 6)
        hands.shape(wind, "L", open=.8 * ask)
        a = motion.touch(wind, f, a, r, "L", (.34, -.46, 1.18 + .03 * math.sin(f * .3)), ask, (.15, -.55, .8), (.8, .4, -.7), palm=(0, -.9, -.4))
        return a, r, spot, turn
    face = Vector((-1.30, -13.6, 1.6))
    if h is dad:                                                           # on the floor, the beret in his hand
        spot = Vector((.15, -14.35, 0))
        turn = -.42
        Wd = where(spot, turn)
        r = Vector((0, 0, .15 - dad.joints["thigh.L"][0][2]))
        a = motion.idle(dad, f, f / 24)
        a.update(brace(dad, a, r, {"L": (.20, -.56, 0), "R": (-.16, -.66, 0)}, .35))
        a["hips"], a["spine"], a["chest"] = X(-.12), X(.02), X(.10 + .02 * math.sin(f * .16))
        a = look(dad, a, r, Wd, between(f, [(1, (1.2, -11.8, .9)), (P + 14, face)], 10), 1, 1.2, .2)
        hands.shape(dad, "L", open=.5), hands.shape(dad, "R", hold=1)
        a = motion.touch(dad, f, a, r, "L", (.40, .20, .03), 1, (.35, .1, -.6), (.6, .9, .2), palm=(0, 0, -1))
        a = motion.touch(dad, f, a, r, "R", (-.17, -.46, .56), 1, (.2, -.9, -.2), (-1, .2, -.4), palm=(.2, -.2, -1))
        return a, r, spot, turn
    i = heroes.index(h)
    spot = {lad: Vector((.72, -13.05, 0)), pho: Vector((1.55, -13.75, 0))}[h]
    turn = to(spot, face + Vector((.5, -2.2, 0)))
    a, r = stand(h, f, where(spot, turn), between(f, [(1, (.3, -14.3, .8)), (P + 18 + 6 * i, face)], 10), .03, i)
    if h is pho:
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(pho, k, hold=.6)
            a = motion.touch(pho, f, a, r, k, (sd * .10, -.44, .66), 1, (-sd * .8, -.2, .3), (sd, .3, -.7), palm=(0, 1, 0))
    return a, r, spot, turn


# ---------- the loop ----------
if not HARD:
    lip = [Vector(v.co) for v in lad.face.parts["mouth"].data.vertices]
    NOSE = sum(lip, Vector()) / len(lip) + Vector((0, -.028, .038))
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    M = {}
    for h in heroes:
        got = (hard_at if HARD else still_at)(h, f)
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        M[h] = put(h, f, *got)
    shake = Vector()
    if HARD:
        key(spin, f, rotation_euler=(0, f * (1.1 if now == "blows" else .8), 0), scale=(1, 1, 1))
        place["tip"](f, (.30 + .24 * math.sin(f * .9)) * ease(f, GUSTS[1], GUSTS[1] + 8) if now == "blows" else .34 + 1.48 * n / (LAND - B) if f < LAND else 1.82 + (f - LAND) / 24)
        blow = max([.35] + [ease(f, g - 2, g + 6) * (1 - ease(f, g + 26, g + 44)) for g in GUSTS])
        gale.at(f, blow if now == "blows" else 0)
        sight.at(f, 1 if now == "blows" else 0)
        for i, d in enumerate(dust):
            d.at(f, (f - LAND - 2 * i) / 56)
        if now == "falls":
            lose, fall = LEAP + 6, LEAP + 30
            if f < lose:
                beret(f)
            else:                                                          # it stays behind in the air
                v = min((f - lose) / (fall - lose), 1)
                p = Vector((.52, -12.0, 1.62)).lerp(Vector((.95, -13.95, .02)), v) + Vector((0, 0, 1.7 * v * (1 - v)))
                beret(f, *M[dad], Matrix.Translation(p) @ Matrix.Rotation(7.6 * v, 4, "Z") @ Matrix.Rotation(1.1 * math.sin(math.pi * v), 4, "Y"))
        else:
            beret(f)
        shake = Vector((.05 * math.sin(f * 2.3), 0, .06 * math.sin(f * 3.1))) * math.exp(-max(f - LAND, 0) * .14) * (f >= LAND)
    else:
        fold = ease(f, FOLD, FOLD + 5)
        key(spin, f, rotation_euler=(0, .5 * min(f, FOLD) * (1 - .4 * min(f, FOLD) / FOLD), 0), scale=(1 - .86 * fold, 1, 1 - .25 * fold))
        place["tip"](f, 6)
        if now == "shame":
            Md, Wd = M[dad]
            b = Md["hand.R"]
            p = Wd @ (b @ Vector((0, .17, 0)))
            beret(f, Md, Wd, Matrix.Translation(p + Vector((0, 0, -.02))) @ Matrix.Rotation(.45, 4, "X"))
        elif now == "cheeks":
            beret(f)
        puff = ease(n, 1, 13) * (1 + .06 * math.sin(f * .9) * ease(n, 30, 60)) if now == "cheeks" else 0
        for o, k in PUFF:
            k.value = 1 - puff
            k.keyframe_insert("value", frame=f)
            for q in (o, *[x for x in lad.rig.children + dad.rig.children if x.name.split(":")[-1].startswith("cheek")]):
                key(q, f, hide_render=now != "cheeks")
        for o in HALL:
            key(o, f, hide_render=now == "box")
        box["fold"](f, 0), box["burst"](f, -1)
        seen = f >= BREATH + 8
        for o in (box["root"], *box["root"].children_recursive):
            if o.type == "MESH" and "torn" not in o.name and "tongue" not in o.name and "scrap" not in o.name:
                key(o, f, hide_render=not (now == "box" and seen))
        for i, o in enumerate(black):
            key(o, f, hide_render=not (now == "box" and seen and f < BREATH + 14 + 5 * i))
        breath.at(f, ease(f, BREATH, BREATH + 10) if now == "box" else 0, LONE + Vector((.42, -1.35, 1.12)), .95)
    sway = Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07))) + shake
    eye, target, lens = {"blows": lambda: (lerp((-.30, -17.0, 1.40), (-.10, -16.6, 1.40), u), (.35, -11.0, 1.75), 27),
                         "falls": lambda: (lerp((-.30, -17.6, 1.25), (-.30, -17.4, 1.20), u), (.25, -11.0, 1.12), 26),
                         "shame": lambda: (lerp((-.05, -18.0, 1.45), (-.10, -17.6, 1.42), u), (.05, -13.0, 1.02), 33),
                         "cheeks": lambda: (lerp((.04, -16.75, 1.66), (.04, -16.6, 1.65), u), (.03, -14.0, 1.52), 45),
                         "box": lambda: (lerp((.05, -16.95, 1.55), (.02, -16.75, 1.55), u), (.16, -13.0, 1.36), 40)}[now]()
    eye = tuple(Vector(eye) + sway)
    shot(cam, f, eye, target, lens)
    place["light"](f, eye, target)

# ---------- cloth, faces, voices ----------
for h in (dad, lad, wind):
    if h:
        h.face.set(1, laugh=0, smile=0, sad=0)
if lad:
    if want and "-" not in want[0]:
        for f in frames:
            if cut(f) != "box":
                primm.coat(lad, f, f)
    else:
        for a, b in ((C["shame"], C["cheeks"] - 1), (C["cheeks"], C["box"] - 1)):
            a, b = max(a, frames[0]), min(b, frames[-1])
            if a <= b:
                primm.coat(lad, a, b)
if HARD:
    motion.speak(wind.face, talk("207a_0"), ASK), motion.speak(dad.face, talk("207b_0"), SHOUT)
    for f, v in ((A, .7), (LAND - 4, .7), (LAND + 2, 0)):
        wind.face.set(f, down=v)
    for f, v in ((LAND - 3, 0), (LAND + 3, 1)):
        wind.face.set(f, o=v * .8, up=v)
    for f, v in ((B + 18, 0), (B + 24, .9), (C["stop"], .9)):
        dad.face.set(f, scared=v)
    motion.blink(dad.face, DOWN + 26)
    jumps(cam, cam.data, spin, place["key"], *place["rims"], *(h.rig for h in heroes))
    sounds = [("board/music/two_harder", 1, .30, LAND), ("board/fx/wind", 1, .35), ("board/fx/wind", GUSTS[1] - 6, .5, GUSTS[2] + 20), ("board/207a_0", ASK, 1.0), ("board/207a_1", NARR, 1.0), ("fx/creak", GUSTS[2] - 6, .5), ("fx/creak", B + 2, .6), ("board/207b_0", SHOUT, 1.0),
              ("board/fx/crash", LAND - 7, .85), ("fx/hall", 1, .3), ("fx/heavy", DOWN, .35)]
else:
    motion.speak(wind.face, talk("207c_0"), PLEASE), motion.speak(wind.face, talk("207e_0"), THERE)
    for f, v in ((P, .9), (PLEASE - 6, .9), (PLEASE, .3), (E, 0)):
        wind.face.set(f, sad=v, down=0, up=.5 * v)
    pho.face.set(P, calm=1, afraid=.7), pho.face.set(D - 1, calm=1, afraid=.7), pho.face.set(D, calm=1, surprised=1, swell=0), pho.face.set(D + 14, calm=1, surprised=1, swell=.9)
    dad.face.set(P, scared=.8), dad.face.set(P + 24, scared=.3), dad.face.set(D - 1, scared=.3), dad.face.set(D, scared=1)
    lad.face.set(D, up=0), lad.face.set(D + 10, up=1)
    for h, at in ((dad, (P + 30, P + 82, D + 28)), (lad, (P + 22, P + 70, D + 40)), (pho, (P + 40, P + 95, D + 50))):
        for f in at:
            motion.blink(h.face, f)
    jumps(cam, cam.data, spin, place["key"], *place["rims"], *(h.rig for h in heroes))
    sounds = [("fx/hall", 1, .55), ("board/fx/fansnap", FOLD, .35, FOLD + 14), ("fx/creak", 3, .2), ("board/207c_0", PLEASE, 1.0), ("board/fx/inhale", D, .9), ("fx/hall", D, .3), ("board/fx/onebreath", BREATH - 2, 1.0), ("board/207e_0", THERE, 1.0)]
render(out, C["stop"] - 1, sounds, want)
