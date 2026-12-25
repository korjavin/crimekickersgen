"""Scene 17 at the small table: blender -b --python scenes/s17_dinner.py -- <out dir> <table|phone> [half] [first-last | frame frame ...]
table (17a, 17b): the five laugh, Pho-boman pours; the girl shows her drawing on the fridge: CRIME KICKERS; the four look at it.
phone (17f): the telephone rings; Marcel straightens his beret, Pho-boman puts the lid on the pot and takes it with him, they get up."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import daughter, lunchlady, phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Yt, Zt, between, look, moods, seated, where
from s09_common import cutter, parse, show, span
from scene import ease, jumps, key, lerp, render, shot
from sets import home

out, part, half, want = parse(sys.argv, ("table", "phone"))
TABLE = part == "table"
s = kit.stage(bg="#2b1c26", night=home.EVENING)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = home.build()
lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
girl, ladle = daughter.build(), lunchlady.ladle()
cam, sun = kit.camera((-.6, -3.2, 1.05), (-.6, 0, 1.05), 37), kit.sun(home.SUN, 3)
C = dict(table=1, fridge=178, name=300, stop=396) if TABLE else dict(phone=1, stop=232)
frames = span(want, C["stop"])
now, far = cutter(C)
R = math.radians
ORDER = [dad, girl, wind, lad, pho]
SEAT = {dad: ((-1.34, .38), 62), girl: ((-.90, -.44), 80), wind: ((-.72, .92), 0), lad: ((-.04, .94), -5), pho: ((.34, .13), -78)}
STOOL = .19                                                                # so far above the floor is the cook when he sits
TOP = Vector((-.35, .10, .776))
BOWL = {dad: 0, girl: 1, wind: 2, lad: 3, pho: 4}
CUP = {h: place["bowls"][BOWL[h]].location + TOP for h in ORDER}
CUP[girl], CUP[pho] = Vector((-.56, -.15, .776)), Vector((-.02, .34, .776))
POT = Vector((-.12, .07, .776))
for o in home.bpy.data.objects:                                            # the mat goes with the pot
    if o.name.startswith("mat"):
        o.location = POT - TOP
W = {h: where((*SEAT[h][0], STOOL if h is pho else 0), R(SEAT[h][1])) for h in ORDER}
FACE = {h: W[h].translation + Vector((0, 0, {pho: 1.0, girl: .98}.get(h, 1.25))) for h in ORDER}
moods(dad.face), moods(lad.face), moods(wind.face, 5)
PHONE, SHEET = Vector((-.36, 2.24, 1.50)), Vector((2.28, 1.66, 1.38))         # the telephone hangs where nobody hides it
key(place["phone"], 1, location=PHONE + Vector((0, .06, 0)))
DOOR, US = Vector((.5, -3.4, 1.35)), Vector((-.4, -3.2, 1.3))               # the way out is behind the camera
POUR, POINT = 44, 132                                                      # table part
RING, HAT, LID, RISE, HOP = 26, 84, 78, 122, 146                           # phone part
laugh = lambda f, i: .5 + .5 * math.sin(f * .62 + i * 1.9)
glad_at = lambda f: 1 - .6 * ease(f, C["name"], C["name"] + 1) if TABLE else .5 * (1 - ease(f, RING, RING + 6))


def ladle_at(f):
    """(bowl of the ladle, tilt): out of the pot, over her bowl, back."""
    dip, up, over = POT + Vector((0, 0, .13)), POT + Vector((-.02, 0, .28)), CUP[girl] + Vector((.14, .05, .30))
    return between(f, [(1, dip), (12, up), (POUR - 16, over), (POUR + 46, up), (POUR + 62, dip)], 14), 1.15 * (ease(f, POUR, POUR + 10) - ease(f, POUR + 34, POUR + 44))


def cup_at(h, f):
    """Where a bowl stands or is held."""
    p = CUP[h].copy()
    if TABLE and h is girl:                                                # she holds it out to him
        p += Vector((.05, .02, .12)) * ease(f, 14, 28) * (1 - ease(f, POUR + 50, POUR + 66))
    if not TABLE and h is wind:                                            # he drinks when it rings
        p = p.lerp(W[wind] @ Vector((0, -.27, 1.14)), 1 - ease(f, RING + 8, RING + 26))
    return p


def eyes(h, f):
    if TABLE:
        return between(f, {dad: [(1, FACE[pho]), (60, FACE[wind]), (100, FACE[girl]), (POINT + 10, SHEET), (C["name"], SHEET), (C["name"] + 40, FACE[wind]), (C["name"] + 66, SHEET)],
                           wind: [(1, FACE[pho]), (54, FACE[dad]), (104, FACE[lad]), (POINT + 14, SHEET), (C["name"] + 34, FACE[lad]), (C["name"] + 60, SHEET)],
                           lad: [(1, FACE[girl]), (70, FACE[pho]), (112, FACE[wind]), (POINT + 12, SHEET), (C["name"] + 44, FACE[pho])],
                           pho: [(1, POT), (14, CUP[girl]), (POUR + 46, FACE[girl]), (POINT + 16, SHEET), (C["name"] + 52, FACE[lad])],
                           girl: [(1, FACE[pho]), (POUR - 4, CUP[girl]), (POUR + 42, FACE[pho]), (110, FACE[dad]), (POINT - 4, SHEET)]}[h], 12)
    i = ORDER.index(h)
    start = {dad: CUP[dad], girl: FACE[wind], wind: CUP[lad] + Vector((0, 0, .2)), lad: CUP[lad], pho: POT}[h]
    then = {dad: [(HAT - 16, US), (HAT + 34, FACE[pho]), (RISE + 34, DOOR)], girl: [(HAT - 20, FACE[dad]), (RISE + 60, FACE[dad] + US * .12)], wind: [(HAT - 16, FACE[dad]), (RISE + 44, DOOR)],
            lad: [(HAT - 12, FACE[dad]), (RISE + 50, DOOR)], pho: [(LID - 8, POT + Vector((0, 0, .1))), (HOP + 22, DOOR)]}[h]
    return between(f, [(1, start), (RING + (4, 2, 9, 5, 7)[i], PHONE), *then], 12)


def body(h, f, n):
    """(aims, root, spot, turn) of one of the five."""
    i, t = ORDER.index(h), f - C[n]
    (x, y), turn = SEAT[h][0], R(SEAT[h][1])
    spot, world = Vector((x, y, 0)), W[h]
    a = motion.idle(h, f, f / 24 + i * 1.3)
    fun = glad_at(f) * laugh(f, i) * (.45 if h is pho else 1)
    a["spine"], a["chest"] = X(.05 - .05 * glad_at(f) + .02 * fun), X(.05 - .10 * glad_at(f) + .035 * fun + .012 * math.sin(f * .08 + i))
    r, up = Vector(), 0
    for k in "LR":
        hands.shape(h, k)
    if h is pho:
        spot.z = STOOL
        lean = ease(f, POUR - 20, POUR - 4) * (1 - ease(f, POUR + 44, POUR + 58)) if TABLE else ease(f, LID, LID + 12) * (1 - ease(f, LID + 40, LID + 52))
        a["spine"] = X(.05 + .20 * lean)
        if not TABLE:                                                      # hops off his chair, the pot under his arm
            q = min(max((f - HOP) / 11, 0), 1)
            spot = spot.lerp(Vector((.50, -.52, 0)), q) + Vector((0, 0, .6 * q * (1 - q)))
            turn += R(86) * ease(f, HOP - 4, HOP + 14)
            r = Vector((0, 0, -.07 * ease(f, HOP + 9, HOP + 13) * (1 - ease(f, HOP + 14, HOP + 24))))
        down = 0 if TABLE else ease(f, HOP - 2, HOP + 8)
        legs, a = seated(h, a, knees=.35)[0], {**a, **motion.planted(h, r)}
        a = motion.mix(h, (legs, r), (a, r), down)[0]
    elif h is girl and n == "fridge":
        spot, turn = Vector((1.92, 1.41, 0)), R(158) - R(30) * ease(t, 40, 56)
        a["spine"], a["chest"] = X(-.03), X(-.05)
    else:
        a, r = seated(h, a, knees=.24 if h is wind else .10)
        r.z += .008 * fun
        if h is girl:
            for sd, k in ((1, "L"), (-1, "R")):                            # her feet do not reach the floor
                a["shin." + k] = (0, -.12 + .16 * math.sin(f * .16 + sd), -1)
        elif not TABLE:                                                    # one after the other they get up
            t0 = RISE + {dad: 0, wind: 14, lad: 20}[h]
            up = ease(f, t0, t0 + 22)
            bow = math.sin(math.pi * ease(f, t0 - 4, t0 + 20))
            b = motion.idle(h, f, f / 24 + i)
            b["spine"], b["chest"] = X(.02), X(.012 * math.sin(f * .08 + i))
            a, r = motion.mix(h, (a, r), (b, Vector()), up)
            a["spine"] = X(.30 * bow) @ a["spine"]
            spot += Vector((math.sin(turn), -math.cos(turn), 0)) * (.24 if h is dad else .12) * up
            turn += R({dad: -34, wind: 6, lad: 12}[h]) * ease(f, RISE + 34, RISE + 56)
            key(place["chairs"][ORDER.index(h)], f, location=Vector((x, y, 0)) - Vector((math.sin(turn), -math.cos(turn), 0)) * .16 * up)
    world = where(spot, turn)
    see = eyes(h, f) + Vector((0, -.7 if TABLE and n == "table" and f < POINT and h in (dad, girl, lad) else 0, 0)) if n != "fridge" or h is not girl else between(t, [(0, SHEET), (46, Vector((.9, -.6, 1.35)))], 12)
    a = look(h, a, r, world, see, chest=.15 if h is pho else .28)
    if TABLE and n == "table":
        a["head"] = a["head"] @ X(-.14 + .05 * laugh(f, i + .4)) @ Yt(.05 * math.sin(f * .1 + i))
    return a, r, spot, turn, world, up


def arms(h, f, n, a, r, world, up, M_dad):
    inv, t = world.inverted(), f - C[n]
    act = lambda k, p, way, pole, palm, amount=1: motion.touch(h, f, a, r, k, Vector(p), amount, way, pole, palm=palm)
    bowl = inv @ cup_at(h, f)
    near = {k: (bowl + Vector((sd * .072, .015, .045)), Vector((-sd * .15, -1, .05)), (sd, .3, -.8), Vector((-sd, 0, .15))) for sd, k in ((1, "L"), (-1, "R"))}      # a hand on each side of the bowl
    if h is girl and n == "fridge":
        hands.shape(h, "R", point=1)
        tap = .02 * math.sin(math.pi * ease(t, 14, 20)) + .02 * math.sin(math.pi * ease(t, 24, 30))
        a = motion.touch(h, f, a, r, "R", inv @ (SHEET + Vector((-.19, -.012 - tap, -.165))), 1, inv.to_3x3() @ Vector((.5, .7, .5)), (-1, .2, -.5), palm=(0, 0, -1))
        return a
    if h is girl:
        busy = ease(f, POINT - 16, POINT - 6) if TABLE else 0
        hands.shape(h, "L", point=ease(f, POINT, POINT + 8) if TABLE else 0, hold=.6 * (1 - busy))
        hands.shape(h, "R", hold=.6)
        a = motion.touch(h, f, a, r, "R", near["R"][0], 1, *near["R"][1:3], palm=near["R"][3])
        aim = (inv @ SHEET - Vector((.1, 0, .9))).normalized()
        p = near["L"][0].lerp(Vector((.10, -.02, r.z + .90)) + aim * .40, busy)
        return motion.touch(h, f, a, r, "L", p, 1, near["L"][1].lerp(aim, busy), (1, .3, -.8), palm=near["L"][3].lerp(Vector((0, 0, -1)), busy))
    if h is dad:
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(h, k, hold=.6)
            p, way, pole, palm = near[k]
            rest = ease(f, HAT - 24, HAT - 10) if not TABLE else 0
            if rest:                                                       # both hands to the beret, a small pull, down again
                hat = ease(f, HAT - 14, HAT) * (1 - ease(f, HAT + 26, HAT + 42))
                head = h.pose(f, a, r)["head"] @ h.rig.data.bones["head"].matrix_local.inverted()
                rim = head @ Vector((sd * .118, -.055, 1.775 - .012 * ease(f, HAT + 6, HAT + 12)))
                side = Vector((sd * .24, -.05 - .25 * (1 - up), .86 + r.z + .10 * (1 - up)))
                p = p.lerp(side, rest).lerp(rim, hat)
                way, palm = way.lerp(Vector((0, -.35, -1)), rest * up).lerp(Vector((-sd * .35, .1, 1)), hat), palm.lerp(Vector((-sd, 0, 0)), rest)
                pole = Vector(pole).lerp(Vector((sd * 1, -.3, -.5)), hat)
                hands.shape(h, k, hold=max(.6 * (1 - rest), hat), fist=.35 * up * (1 - hat))
            a = motion.touch(h, f, a, r, k, p, 1, way, pole, palm=palm)
        return a
    if h is wind:
        hands.shape(h, "L", hold=.6)
        off = up
        free = 1 - ease(f, RING + 22, RING + 40) if not TABLE else 1
        side = lambda sd: Vector((sd * .36, -.10, .84 + r.z * .6))
        a = motion.touch(h, f, a, r, "L", near["L"][0].lerp(side(1), off), 1, near["L"][1].lerp(Vector((0, -.2, -1)), off), (1, .4, -.8), palm=near["L"][3])
        if TABLE:                                                          # his arm lies on Marcel's shoulder
            sh = SEATED[dad] @ (M_dad["arm.L"].to_translation() + Vector((-.02, -.03, .062)))
            pat = .02 * abs(math.sin(f * .2)) * (60 < f < 92)
            return motion.touch(h, f, a, r, "R", inv @ (sh + Vector((0, 0, pat))), 1, inv.to_3x3() @ Vector((-.9, -.45, -.25)), (-.6, .8, -.2), palm=(0, 0, -1))
        hands.shape(h, "R", hold=.6 * free, fist=.5 * off)
        return motion.touch(h, f, a, r, "R", near["R"][0].lerp(side(-1), off), 1, near["R"][1].lerp(Vector((0, -.2, -1)), off), (-1, .4, -.8), palm=near["R"][3])
    if h is lad:
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(h, k, hold=.6 * (1 - up), fist=.5 * up)
            p, way, pole, palm = near[k]
            side = Vector((sd * .27, -.06, .82 + r.z * .6))
            a = motion.touch(h, f, a, r, k, p.lerp(side, up), 1, way.lerp(Vector((0, -.2, -1)), up), pole, palm=palm)
        return a
    # Pho-boman: ladle, or lid and pot.
    if TABLE:
        p, _ = ladle_at(f)
        hands.shape(h, "R", fist=.9)
        to = (world.translation + Vector((0, 0, .85)) - p)
        to.z = 0
        a = motion.touch(h, f, a, r, "R", inv @ (p + to.normalized() * .29 + Vector((0, 0, .11))), 1, (.25, -1, -.05), (-1, .3, -.4), palm=(0, -.2, -1))
        return motion.touch(h, f, a, r, "L", (.20, -.30, .52), 1, (-.8, -.6, .1), (1, .2, -.4), palm=(0, 1, 0))
    knob, take = LID_AT(f), ease(f, LID + 34, LID + 46)
    p, way, palm = inv @ (knob + Vector((0, 0, .055))), Vector((.1, -.8, -.6)), Vector((0, -.3, -1))
    free = ease(f, HOP - 6, HOP + 4)
    hands.shape(h, "R", hold=1 - free, fist=.6 * free)
    a = motion.touch(h, f, a, r, "R", p.lerp(Vector((-.42, -.10, .40)), free), 1, way.lerp(Vector((-.1, -.5, -1)), free), (-1, .2, -.4), palm=palm)
    ear = inv @ (POT_AT(f) + Vector((0, 0, .03)))
    q = Vector((.33, -.26, .42)).lerp(ear + Vector((.05, -.10, -.02)), ease(f, LID + 26, LID + 40))
    return motion.touch(h, f, a, r, "L", q, 1, (-.55, -.8, .05), (1, .4, -.4), palm=(-.5, .5, .8))


def POT_AT(f):
    """The pot on the table, then in the crook of his left arm."""
    if TABLE:
        return POT
    held = PHO[0] @ Vector((.27, -.33, .43))
    k = ease(f, LID + 40, LID + 58)
    p = POT.lerp(held, k) + Vector((0, 0, .10 * math.sin(math.pi * k)))
    p.z = max(p.z, POT.z + .03 * k - ease(f, HOP, HOP + 8))                # clear of the table until he is down
    return p


def LID_AT(f):
    """From behind his chair on to the pot."""
    low, high, on = PHO[0] @ Vector((-.42, -.16, .30)), POT + Vector((.10, .12, .34)), POT_AT(f) + Vector((0, 0, .144))
    return low.lerp(high, ease(f, LID, LID + 14)).lerp(on, ease(f, LID + 14, LID + 28))


def put_ladle(f, M):
    """The handle runs through his fist to the bowl of the ladle."""
    p, tip = ladle_at(f)
    z = (p - W[pho] @ (M["hand.R"] @ Vector((0, .055, 0)))).normalized()
    up = Quaternion(z, tip) @ (Vector((0, 0, 1)) - z * z.z).normalized()
    turn = Matrix((-up.cross(z), -up, z)).transposed()
    if turn.determinant() < 0:
        turn = Matrix((up.cross(z), -up, z)).transposed()
    key(ladle, f, location=p - turn @ Vector((0, 0, .394)), rotation_euler=turn.to_euler())


for h, c in zip(ORDER, place["chairs"]):
    key(c, 1, location=(*SEAT[h][0], 0), rotation_euler=(0, 0, R(SEAT[h][1])))
mist = fx.Steam(.05, .24, seed=4, count=7, name="s17.steam")
stream = fx.Pour(CUP[girl] + Vector((.11, .04, .25)), CUP[girl] + Vector((.05, .02, .18)), .014, noodles=2) if TABLE else None
SEATED, PHO = {}, [W[pho]]
for f in frames:
    n, u, M = now(f), far(f), {}
    for h in ORDER:
        girl.floor = 0.0 if n == "fridge" else None
        a, r, spot, turn, world, up = body(h, f, n)
        if h is pho:
            PHO[0] = world
        SEATED[h] = world
        a = arms(h, f, n, a, r, world, up, M.get(dad))
        if h is dad:                                                       # after all that laughing the beret sits askew
            h.bend["beret"] = Quaternion((0, 1, 0), -.20 * (1 - ease(f, HAT + 4, HAT + 14)) if not TABLE else -.10)
        M[h] = h.pose(f, a, r)
        key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
        FACE[h] = world @ (M[h]["head"] @ Vector((0, .25 if h is pho else .10, 0)))
        key(place["bowls"][BOWL[h]], f, location=cup_at(h, f) - TOP)
    if TABLE:
        put_ladle(f, M[pho])
    key(place["pot"], f, location=POT_AT(f) - TOP)
    if not TABLE:
        key(place["lid"], f, location=LID_AT(f) - POT_AT(f))
        ringing = ease(f, RING - 1, RING) * (math.sin((f - RING) * 2 * math.pi / 48) > -.35)
        key(place["handset"], f, rotation_euler=(0, .10 * ringing * (-1) ** f, 0))
        key(place["phone"], f, rotation_euler=(0, .05 * ringing * (-1) ** (f // 2), 0))
    if TABLE:
        stream.at(f, ease(f, POUR + 6, POUR + 12), ease(f, POUR + 32, POUR + 40))
    mist.at(f, .55 * (1 - ease(f, LID + 20, LID + 28)) if not TABLE else .55, POT + Vector((0, 0, .13)))
    eye, aim, lens = {
        "table": lambda: (lerp((-.62, -3.30, 1.10), (-.58, -3.05, 1.10), u), (-.50, 0, 1.02), 36),
        "fridge": lambda: (lerp((1.72, -.35, 1.32), (1.86, .10, 1.34), ease(f, C["fridge"], C["name"] - 30)), lerp((2.06, 1.6, 1.24), (2.16, 1.6, 1.32), ease(f, C["fridge"], C["name"] - 30)), 34),
        "name": lambda: (lerp((-.18, -2.75, 1.16), (-.24, -2.45, 1.16), u), (-.52, .3, 1.12), 36),
        "phone": lambda: (lerp((-.52, -3.25, 1.14), (-.36, -3.45, 1.16), ease(f, 1, 170)), lerp((-.46, 0, 1.04), (-.27, 0, 1.08), ease(f, RISE - 10, RISE + 50)), 34)}[n]()
    shot(cam, f, eye, aim, lens)
if TABLE:                                                                  # she is still at the fridge
    for o in girl.rig.children_recursive:
        if not o.hide_render:
            for f, off in ((1, False), (C["name"], True)):
                key(o, f, hide_render=off)
else:
    show(ladle, False, 1)
    show(place["lid"], False, 1), show(place["lid"], True, LID)
primm.coat(lad, frames[0], frames[-1]) if not want or "-" in want[0] else [primm.coat(lad, f, f) for f in frames]
if not TABLE:                                                              # yellow strokes round the ringing telephone
    rays = home.patches("s17.ring", home.facing([[tuple(PHONE + Vector((math.cos(b) * q, -.06, math.sin(b) * q)) + Vector((-math.sin(b), 0, math.cos(b))) * w) for q, w in ((.17, -.008), (.25, -.012), (.25, .012), (.17, .008))] for b in (.35, .75, 1.15, 2.0, 2.4, 2.8)], (0, -1, 0)), home.plain("s17.ring", "#ffd83a", True))
    for f in frames:
        key(rays, f, hide_render=f < RING or math.sin((f - RING) * 2 * math.pi / 48) < -.35 or f % 6 > 3)

# Faces.
if TABLE:
    motion.speak(girl.face, json.load(open(FILM / "sound/board/17b_0.json"))["letters"], C["fridge"] + 56)
for i, h in enumerate((dad, wind, lad)):
    for f in frames:
        if TABLE:
            on = (.45 + .55 * laugh(f, i)) * (1 - ease(f, POINT + 4, POINT + 16)) if f < C["name"] else .7 * laugh(f, i) * ease(f, C["name"] + 40, C["name"] + 54)
            h.face.set(f, laugh=on, smile=1 - on)
        else:
            on = 1 - ease(f, RING + 2, RING + 8)
            ready = ease(f, RISE + 30, RISE + 46)
            h.face.set(f, smile=max(.7 * on, .6 * ready), o=.45 * ease(f, RING + 6, RING + 10) * (1 - ease(f, RING + 30, RING + 40)) if h is not dad else 0, up=.8 * ease(f, RING + 2, RING + 8) * (1 - ready))
for f in frames:
    if TABLE:
        shut = ease(f, POINT - 14, POINT - 4)
        girl.face.set(f, laughing=1 - shut, happy=shut * (1 - ease(f, C["fridge"] + 52, C["fridge"] + 56) + ease(f, C["fridge"] + 80, C["fridge"] + 86)))
    else:
        amazed = ease(f, RING + 1, RING + 6) * (1 - ease(f, RISE + 20, RISE + 34))
        girl.face.set(f, happy=1 - amazed, amazed=amazed)
for f, m in ((1, "happy"), (C["stop"], "happy")) if TABLE else ((1, "happy"), (RING + 5, "happy"), (RING + 10, "surprised"), (LID - 10, "surprised"), (LID, None), (HOP + 14, None), (HOP + 24, "angry")):
    pho.face.set(f, calm=1, **({m: 1} if m else {}))
for f, h in ((160, dad), (166, lad), (C["fridge"] + 40, girl), (C["fridge"] + 94, girl), (C["name"] + 18, dad), (C["name"] + 38, lad)) if TABLE else ((RING + 24, dad), (RING + 34, girl), (HAT - 12, dad), (HAT + 40, lad), (LID + 30, pho), (RISE + 28, dad), (RISE + 40, girl), (HOP + 40, pho), (RISE + 74, lad), (RISE + 86, dad)):
    motion.blink(h.face, f)

F = C.get("fridge", 0)
sounds = [("board/music/home", 1, .30), ("board/17a_0", 18, 1.0), ("fx/laugh", 1, .5), ("fx/laugh", 84, .4, POINT + 20), ("fx/laugh", C.get("name", 0) + 6, .5), ("board/fx/pour", POUR + 2, .5), ("board/fx/bubble", 1, .2), ("board/fx/tap", F + 16, .4), ("board/fx/tap", F + 26, .4),
          ("board/17b_0", F + 56, 1.0), ("fx/laugh", C["name"] + 44, .35)] if TABLE else [
          ("board/fx/bubble", 1, .2), ("board/fx/phone", RING, .6), ("board/fx/phone", RING + 96, .25), ("board/fx/tap", LID + 27, .5), ("fx/step", HOP + 11, .8), ("fx/creak", RISE, .3), ("fx/ending_tail", 156, .40), ("board/17f_0", 190, 1.0)]
jumps(cam, cam.data, ladle, place["pot"], *(h.rig for h in ORDER)) if TABLE else jumps(cam, cam.data, place["pot"], place["lid"], *(h.rig for h in ORDER))
render(out, C["stop"], sounds, want)
