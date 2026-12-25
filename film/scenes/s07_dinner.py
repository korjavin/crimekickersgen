"""Scene 7, dinner: blender -b --python scenes/s07_dinner.py -- <out dir> <table|door> [half] [first-last | frame frame ...]
table (07a-07d): Pho-boman serves, everybody laughs; Marcel looks at badge and photo, does not press, puts the badge away; it fires by itself.
door (07e, 07f): the signal falls into the head of the robot in the doorway; the three turn to Marcel, one after the other. Nobody speaks."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, spark as sparks, things
from heroes import lunchlady, phoboman, primm, rtv02, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Yt, Zt, between, look, moods, pin, seated, tips, where
from scene import ease, jumps, key, lerp, render, shot
from sets import cafe, home

args = sys.argv[sys.argv.index("--") + 1:]
out, part, half, want = args[0], args[1], "half" in args, [a for a in args[2:] if a != "half"]
TABLE = part == "table"
s = kit.stage(bg="#14265c", night=cafe.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = cafe.build()
lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
robot = None if TABLE else rtv02.build()
cam, sun = kit.camera((.1, -2.35, 1.3), (.1, 1, 1.2), 36), kit.sun(cafe.SUN, 3)
R = math.radians
C = dict(serve=1, badge=130, pocket=272, glow=352, fly=386, stop=486) if TABLE else dict(door=1, face=140, wind=246, pho=292, lad=338, dad=392, stop=482)
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
SEAT = {dad: ((-.95, .28), 60), wind: ((-.46, 1.24), 14), pho: ((.46, 1.24), -14), lad: ((.95, .28), -60)}
ORDER = [dad, wind, pho, lad]
BOWLS = [Vector((x, .4 + y, .762)) for x, y in ((-.42, -.10), (-.20, .32), (.20, .32), (.42, -.10))]
STOOL = .465                                                               # the cook is short: he stands on his chair

# The pot, and the ladle in the cook's hand.
POT = Vector((.40, .86, .762))
steel, steel_d = home.tone("s07.pot", "#c3c8d2", "#7f8594"), home.tone("s07.pot in", "#6d7280", "#4c5160")


def pot():
    home.inked("pot", home.solid([(0, .115), (.01, .125), (.16, .125), (.17, .132), (.17, .120), (.14, .118)], 40), steel, .005)
    home.inked("pot soup", home.solid([(.135, .118), (.139, .118)], 32), home.tone("s07.soup", "#f08a24", "#b9500f"), .002)
    for sd in (1, -1):
        home.inked("pot ear", kit.tube([(sd * .122, -.035, .125, .009, .009), (sd * .165, -.03, .13, .009, .009), (sd * .165, .03, .13, .009, .009), (sd * .122, .035, .125, .009, .009)], 16, 10, (0, 0, 1)), steel_d, .003)


pan = home.group("pot", pot, POT)
for o, h in zip((place["chairs"][0], place["chairs"][3]), (dad, lad)):
    key(o, 1, location=(*SEAT[h][0], 0), rotation_euler=(0, 0, R(SEAT[h][1])))
key(place["bowls"][2], 1, location=(.10, .22, .762))                       # his own bowl makes room for the pot
ladle = lunchlady.ladle()
moods(dad.face), moods(lad.face), moods(wind.face, 5)
badge, held, photo = things.wear(dad, things.badge(), .085, 1.36), things.badge(), things.photo()
spoon = things.spoon()

POCKET = Vector((-.205, -.12, .575))                                       # of the sitting Marcel, on our side
W = {h: where((*SEAT[h][0], STOOL if h is pho else 0), R(SEAT[h][1])) for h in ORDER}
FACE = {dad: Vector((-.86, .26, 1.28)), wind: Vector((-.43, 1.12, 1.30)), pho: Vector((.43, 1.12, 1.52)), lad: Vector((.86, .26, 1.25))}


def ladle_at(f):
    """(bowl of the ladle, tilt): dips into the pot, carries, pours into Windman's bowl, comes back."""
    t = (min(f, 399) - 1) % 200                                              # when the spark flies he forgets the soup
    dip, up, over = POT + Vector((0, 0, .13)), POT + Vector((-.02, -.02, .30)), BOWLS[1] + Vector((.05, .03, .24))
    p = between(t, [(0, up), (0, dip), (22, up), (34, over), (92, up), (108, dip)], 14)
    return p, 1.15 * (ease(t, 46, 56) - ease(t, 80, 90))


def spark_path():
    """Out of the pocket, low over the bowls, round the lamp, through the ceiling."""
    q = W[dad] @ POCKET
    p = [tuple(q), (q.x + .05, q.y - .10, .74), (-.45, -.20, .92), (.0, .05, .98), (.42, .35, 1.04), (.40, .82, 1.22), (-.05, .98, 1.55), (-.42, .55, 1.95), (-.36, .25, 2.5), (-.35, .25, 3.3)]
    return [Vector(q) for q in kit.smooth(p, 90)]


laugh = lambda f, i: .5 + .5 * math.sin(f * .62 + i * 1.9)                 # shoulders shake
WAKE, OPEN, HIT = 0, 22, 74                                                 # door part: leaves open, spark in his head
TURNS = {wind: C.get("face", 0) + 14, pho: C.get("face", 0) + 34, lad: C.get("face", 0) + 54}      # one after the other they turn to him
fly = lambda f: ((f - C["fly"] - 2) / 52 if TABLE else (f - 40) / (HIT - 40))
if TABLE:
    line = sparks.Spark(spark_path(), .006)
else:
    HEAD = place["waiting"] + Vector((0, -.10, 2.0))
    line = sparks.Spark(kit.smooth([(-.35, .25, 3.3), (-.33, .30, 2.45), (.05, .75, 2.0), (.8, 1.6, 1.9), (1.5, 2.5, 1.98), tuple(HEAD)], 70), .006)
fire = lambda f: line.point(min(max(fly(f), 0), 1))


def sitting(h, f, now):
    i, t, world = ORDER.index(h), f - C[now], W[h]
    a = motion.idle(h, f, f / 24 + i * 1.3)
    a["spine"], a["chest"] = X(.05), X(.06 + .012 * math.sin(f * .09 + i))
    if h is pho:
        a, r = a, Vector((0, 0, 0))
    else:
        a, r = seated(h, a, knees=.24 if h is wind else .12)
    for k in "LR":
        hands.shape(h, k)
    loc = lambda p: world.inverted() @ Vector(p)
    glad = 0.0
    lap = lambda sd: Vector((sd * .13, r.y - .36, .60 if h is lad else .62))
    top = lambda sd, y=-.44, x=.17: Vector((sd * x, y, .80))
    goal = {"L": (top(1), (-.3, -1, .1), (0, .1, -1)), "R": (top(-1), (.3, -1, .1), (0, .1, -1))}
    if TABLE:
        fun = now in ("serve", "badge", "pocket", "glow")
        glad = 1.0 if fun else 1 - ease(f, C["fly"], C["fly"] + 5)
        others = {dad: [(1, FACE[pho]), (60, FACE[wind]), (100, FACE[pho])], wind: [(1, FACE[pho]), (70, FACE[dad]), (110, FACE[pho]), (300, FACE[lad])],
                  pho: [(1, BOWLS[1]), (96, FACE[wind]), (120, POT), (200, BOWLS[1])], lad: [(1, FACE[wind]), (76, FACE[pho]), (150, FACE[wind]), (300, FACE[pho])]}[h]
        see = between(f, others, 12)
        see = see - Vector((0, {"serve": 1.15, "pocket": .7 + .8 * ease(f, C.get("pocket", 0) + 44, C.get("pocket", 0) + 60), "glow": 1.5, "fly": .5}.get(now, 0) * (.5 if h is wind else .35 if h is pho else 1), 0))      # a little towards us, or we see only ears
        if now == "fly":
            see = see.lerp(fire(f), ease(f, C["fly"] + 3 + i, C["fly"] + 10 + i))
        shake = glad * laugh(f, i) * (.45 if h is pho else 1)
        a["spine"], a["chest"] = X(.05 - .05 * glad + .02 * shake), X(.05 - .10 * glad + .035 * shake)
        r.z += .008 * shake
    if h is dad and TABLE:
        if now == "badge":
            down, up = ease(t, 0, 8), ease(t, 72, 88)
            hand_l, hand_r = Vector((-.36, .02, 1.02)), Vector((-.52, -.10, .98))
            see = between(t, [(0, hand_l + Vector((0, 0, .06))), (40, hand_r + Vector((0, 0, .04))), (74, FACE[pho]), (104, FACE[lad])], 12)
            a["spine"], a["chest"] = X(.10), X(.10 - .05 * up)
            low = .16 * ease(t, 116, 138)
            goal["L"] = (loc(hand_l), (-.25, -.35, 1), (-.55, .85, .1))
            goal["R"] = (loc(hand_r - Vector((0, 0, low))), (.35, -.45, 1), (.2, .95, .1))
            hands.shape(dad, "L", hold=1), hands.shape(dad, "R", hold=1)
        elif now in ("pocket", "glow"):
            put, take = ease(t, 2, 20), ease(t, 34, 50) if now == "pocket" else 1
            hip = W[dad] @ (POCKET + Vector((-.01, .03, .02)))
            see = between(f, [(C["pocket"], hip), (C["pocket"] + 30, BOWLS[0]), (C["pocket"] + 48, (.5, -.9, 1.3))], 12)       # up, and half towards us: this smile is the point
            a["spine"], a["chest"] = X(.06), X(.05)
            eat = ease(t, 54, 66) if now == "pocket" else 0
            on, off = Vector((-.62, .06, .92)), Vector((-.57, .12, .95))
            way = hip.lerp(on, take).lerp(off, eat) if now == "pocket" else off
            if now == "pocket" and t < 22:
                way = Vector((-.62, -.08, .95)).lerp(hip + Vector((.02, -.05, .06)), put)
            hands.shape(dad, "R", hold=1)
            goal["R"] = (loc(way), Vector((.25, -.6, -.75)).lerp(Vector((.25, -1, .1)), take), Vector((1, .2, 0)).lerp(Vector((.9, .1, -.4)), take))
        elif now == "fly":
            jump = ease(t, 2, 8)
            a["spine"], a["chest"] = X(-.10 * jump), X(-.16 * jump) @ Zt(-.12 * jump)
            r = r + Vector((0, .05 * jump, .02 * jump))
            hands.shape(dad, "R", open=.7), hands.shape(dad, "L", open=jump)
            grab = POCKET + Vector((-.02, .01, .02))
            goal["R"] = (goal["R"][0].lerp(grab, ease(t, 4, 11)), Vector((.3, -1, -.3)), (1, .1, -.3))
            goal["L"] = (Vector((.26, -.40, 1.18)), (.2, -.4, 1), (-.2, -1, 0))
    elif h is pho and TABLE:
        p, tip = ladle_at(f)
        grip = p + Vector((.22, .17, .13))
        goal["R"] = (loc(grip + Vector((-.02, -.03, .0))), (.55, -.8, -.1), (0, -.25, -1))
        hands.shape(pho, "R", fist=.9)
        goal["L"] = (loc(POT + Vector((.16, .06, .16))), (-.4, -1, -.1), (-.5, 0, -1))
    elif h is wind and TABLE:
        belly = .05 * laugh(f, i) * glad
        goal["L"] = (Vector((.05, -.33 - belly, .93)), (-1, -.25, .05), (0, 1, .1))
        if now == "fly":
            up = ease(t, 4, 12)
            goal = {k: (p.lerp(Vector((sd * .30, -.42, 1.02)), up), Vector(w).lerp(Vector((sd * .2, -.5, 1)), up), Vector(q).lerp(Vector((0, -1, 0)), up)) for (k, (p, w, q)), sd in zip(goal.items(), (1, -1))}
            for k in "LR":
                hands.shape(wind, k, open=up)
    elif h is lad and TABLE:
        goal["L"] = (lap(1), (-.1, -1, -.2), (0, 0, -1))
        goal["R"] = (Vector((-.12, -.40, .82)), (.4, -1, .3), (0, .2, -1))
        if now == "fly":
            up = ease(t, 5, 13)
            hands.shape(lad, "R", open=up)
            goal["R"] = (goal["R"][0].lerp(Vector((-.18, -.34, 1.08)), up), Vector((.2, -.5, 1)), (0, -1, .1))
    if not TABLE:
        see = fire(f) if h is not dad else fire(f)
        if f > HIT:
            see = HEAD
        if f < 40:
            see = Vector((-.35, .25, 3.1)).lerp(Vector((1.9, 2.7, 1.5)), ease(f, OPEN - 4 + 2 * i, OPEN + 10 + 2 * i))
            see = see.lerp(fire(f), ease(f, 40, 46))
        if h in TURNS:
            see = see.lerp(FACE[dad], ease(f, TURNS[h], TURNS[h] + 22))
        else:
            see = see.lerp(FACE[wind], ease(f, C["face"] + 40, C["face"] + 60))
            see = see.lerp(FACE[lad], ease(f, C["dad"] + 14, C["dad"] + 28)).lerp(Vector((-.45, .2, .72)), ease(f, C["dad"] + 44, C["dad"] + 66))
        shut = ease(f, 100, 130)
        for k, sd in (("L", 1), ("R", -1)):
            goal[k] = (top(sd, -.42, .16), (-sd * .55, -1, .1), (0, .1, -1))
            hands.shape(h, k, open=.6 * (1 - shut))
        droop = ease(f, C["dad"] + 30, C["dad"] + 66) if h is dad else 0
        a["spine"], a["chest"] = X(.04 + .14 * droop), X(.02 + .18 * droop)
    if h is dad and TABLE and now == "glow":                               # he feels it
        see = see.lerp(world @ POCKET, ease(t, 13, 20))
    if h is dad and TABLE and now == "badge":                              # no
        see = see + Vector((0, .30 * math.sin((t - 104) * .42) * ease(t, 104, 108) * (1 - ease(t, 126, 134)), 0))
    a = look(h, a, r, world, see, chest=.15 if h is pho or (h is dad and now == "glow") else .30)
    if TABLE and glad and now != "fly" and not (h is dad and now != "serve"):
        a["head"] = a["head"] @ X(-.16 * glad + .05 * laugh(f, i + .4)) @ Yt(.05 * math.sin(f * .1 + i))
    for sd, k in ((1, "L"), (-1, "R")):
        p, way, palm = goal[k]
        a = motion.touch(h, f, a, r, k, Vector(p), 1, way, (sd * .25, .35, -1) if h is dad and now in ("pocket", "glow") and k == "R" else (sd * .8, .5, -.8), palm=palm)
    return a, r


def put_ladle(f, M):
    """The handle runs through his fist to the bowl of the ladle."""
    p, tip = ladle_at(f)
    g = W[pho] @ (M["hand.R"] @ Vector((0, .055, 0)))
    z = (p - g).normalized()
    up = (Vector((0, 0, 1)) - z * z.z).normalized()
    up = Quaternion(z, tip) @ up
    turn = Matrix((up.cross(z) * -1, -up, z)).transposed()
    if turn.determinant() < 0:
        turn = Matrix((up.cross(z), -up, z)).transposed()
    key(ladle, f, location=p - turn @ Vector((0, 0, .394)), rotation_euler=turn.to_euler())


for f in frames:
    now = cut(f)
    for h in ORDER:
        if not TABLE and h is pho:                                         # he sinks down on his chair
            W[pho] = where((.46, 1.24, STOOL - .24 * ease(f, HIT + 16, HIT + 50)), R(-14))
        a, r = sitting(h, f, now)
        M = h.pose(f, a, r)
        size = 1 - .40 * ease(f, C["dad"] + 34, C["dad"] + 72) if h is dad and not TABLE else 1      # fear makes him small
        key(h.rig, f, location=W[h].translation + Vector((0, 0, .46 * (1 - size))), rotation_euler=(0, 0, R(SEAT[h][1])), scale=(size,) * 3)
        if h is pho:
            if TABLE:
                put_ladle(f, M)
        if h is dad and TABLE:
            pin(photo, f, tips(dad, W[dad], M, "L"), (.75, -.62, .28), (.10, .05, 1))
            pin(held, f, tips(dad, W[dad], M, "R"), (.70, -.66, .30), (-.06, .05, 1))
            pin(spoon, f, tips(dad, W[dad], M, "R"), (0, 0, 1), (.93, .20, -.30))
        FACE[h] = W[h] @ (M["head"] @ Vector((0, .10, 0)))
    if robot:
        a = dict(robot.hang)
        jolt = math.exp(-max(f - HIT, 0) * .18) * (f >= HIT)
        a["head"] = X(.24 * (1 - ease(f, HIT, HIT + 8)) + .10 * jolt) @ Zt(-.35 * ease(f, HIT + 20, HIT + 40))
        robot.pose(f, a, Vector((0, 0, .004 * math.sin(f * .1))))
        key(robot.rig, f, location=place["waiting"], rotation_euler=(0, 0, 0))
    u = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    eye, aim, lens = {
        "serve": lambda: (lerp((.05, -2.75, 1.36), (.05, -2.45, 1.34), u), (.0, 1, 1.10), 35),
        "badge": lambda: (lerp((.62, -.75, 1.22), (.50, -.62, 1.22), u), lerp((-.74, .22, 1.06), (-.76, .22, 1.08), u), 40),
        "pocket": lambda: (lerp((-.28, -1.95, 1.05), (-.34, -1.85, 1.03), u), (-.66, .4, .92), 40),
        "glow": lambda: (lerp((-.36, -1.55, 1.00), (-.44, -1.40, .98), u), (-.80, .2, .95), 33),
        "fly": lambda: (lerp((.05, -2.75, 1.36), (.05, -2.60, 1.30), u), lerp((.0, 1, 1.10), (.0, 1, 1.34), ease(f, C["fly"] + 22, C["fly"] + 50)), 33),
        "door": lambda: (lerp((1.05, -3.5, 1.42), (1.10, -3.2, 1.42), u), (.48, 1, 1.22), 35),
        "face": lambda: (lerp((-.12, -2.15, 1.36), (-.12, -1.95, 1.34), u), (.13, 1.0, 1.18), 35),
        "wind": lambda: (lerp((-.74, -.20, 1.42), (-.72, -.08, 1.42), u), (-.42, 1.2, 1.33), 42),
        "pho": lambda: (lerp((-.16, -.12, 1.40), (-.12, -.02, 1.40), u), (.46, 1.24, 1.32), 38),
        "lad": lambda: (lerp((-.36, -.02, 1.24), (-.26, .02, 1.24), u), (.93, .28, 1.21), 42),
        "dad": lambda: (lerp((.42, .42, 1.34), (.66, .46, 1.40), u), lerp((-.95, .28, 1.14), (-.95, .28, 1.02), u), 38)}[now]()
    shot(cam, f, eye, aim, lens)
    way = {"pocket": (-.25, .80, -.60), "glow": (-.25, .80, -.60), "badge": (-.35, .75, -.60), "dad": (-.75, .15, -.60), "wind": (.35, .75, -.60)}.get(now, cafe.SUN)
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

print("built")
SHOW = {badge: [(1, True), (C.get("badge", 0), False)], held: [(1, False), (C.get("badge", 0), True), (C.get("pocket", 0) + 22, False)], photo: [(1, False), (C.get("badge", 0), True), (C.get("pocket", 0), False)], spoon: [(1, False), (C.get("pocket", 0) + 36, True), (C.get("fly", 0) + 3, False)]} if TABLE else {x: [(1, False)] for x in (badge, held, photo, spoon, ladle)}
for o, plan in SHOW.items():
    for f, on in plan:
        cafe.show(o, on, f)
for o in line.lines:                                                       # an unlit line still shows a small ring
    for f, on in ((1, False), (C["fly"] + 2 if TABLE else 40, True)):
        cafe.show(o, on, f)
for f in frames:
    if f < (C["fly"] if TABLE else 40):
        line.at(f, 0, cam, head=(.45 + .35 * math.sin((f - C["glow"]) * .55)) * ease(f, C["glow"] + 8, C["glow"] + 14) if TABLE else 0)
    else:
        d = fly(f)
        line.at(f, min(max(d, 0), 1), cam, tail=min(max(d - .55, 0) * (1 if TABLE else 1.2), .999), head=1 if d < 1 else 0)
primm.coat(lad, frames[0], frames[-1]) if not want or "-" in want[0] else [primm.coat(lad, f, f) for f in frames]
if robot:
    rtv02.crisp(robot, sun)
cafe.only_people(*[l for l in bpy.data.objects if l.type == "LIGHT" and l.data.type == "SUN"])
mist = sparks.clear("s07.mist", "#fff4e0", .30)                             # thin threads of steam over the bowls
for i, p in enumerate([BOWLS[0], BOWLS[1], Vector((.10, .62, .762)), BOWLS[3], POT + Vector((0, 0, .06))] if TABLE else []):
    for n in range(2):
        o = kit.mesh("mist", kit.tube([(.022 * z * 10 * math.sin(z * 26 + 2.5 * n) * .6, .022 * z * 10 * math.cos(z * 26 + 2.5 * n) * .6, z, .010 * math.sin(math.pi * min(1, z / .26 + .08)) + .001, .010 * math.sin(math.pi * min(1, z / .26 + .08)) + .001) for z in (.26 * k / 14 for k in range(15))], 40, 8), mist)
        o.visible_shadow = False
        for f in (1, C["stop"]):
            key(o, f, location=p + Vector((.03 * (-1) ** n, .01, .08)), rotation_euler=(0, 0, -f * .085))
        for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for q in c.keyframe_points:
                q.interpolation = "LINEAR"
if TABLE:
    pour = [fx.Pour(BOWLS[1] + Vector((.02, .0, .20)), BOWLS[1] + Vector((0, 0, .07)), .010, noodles=2, seed=n) for n in range(1)]
    for f in frames:
        t = (min(f, 399) - 1) % 200
        pour[0].at(f, ease(t, 50, 56), ease(t, 82, 90))

# Faces.
for n, h in enumerate((dad, wind, lad)):
    for f in frames:
        if TABLE:
            now, t = cut(f), f - C[cut(f)]
            if now == "fly":
                h.face.set(f, laugh=0, smile=1 - ease(t, 2, 5), o=.9 * ease(t, 4, 8) if h is not dad else 0, up=ease(t, 3, 7))
            elif h is dad and now != "serve":
                calm = {"badge": ease(t, 84, 100), "pocket": 1, "glow": 1 - ease(t, 12, 17)}[now]
                h.face.set(f, laugh=0, smile=calm, tender=0)
            else:
                on = .45 + .55 * laugh(f, n)
                h.face.set(f, laugh=on, smile=1 - on)
        else:
            hurt = ease(f, TURNS.get(h, C["dad"] + 6), TURNS.get(h, C["dad"] + 6) + 26)
            h.face.set(f, sad=hurt if h is not dad else 0, o=.6 * ease(f, 24, 32) * (1 - ease(f, 92, 112)) if h is not dad else 0, up=1 - .4 * hurt if h is not wind else 1 - hurt)
if TABLE:
    for f, scared, tender in ((1, 0, 1), (C["badge"] - 1, 0, 1), (C["badge"], 0, .5), (C["badge"] + 40, 0, 0), (C["badge"] + 90, 0, 0), (C["badge"] + 104, 0, .4), (C["glow"] + 10, 0, .4), (C["glow"] + 16, .5, 0), (C["fly"], 1, 0), (C["stop"], 1, 0)):
        dad.face.set(f, scared=scared, tender=tender)
    for f, m in ((1, "happy"), (C["fly"] + 2, "happy"), (C["fly"] + 8, "surprised")):
        pho.face.set(f, calm=1, **{m: 1})
else:
    dad.face.set(1, scared=1)
    for f, m in ((1, "surprised"), (TURNS[pho], "surprised"), (TURNS[pho] + 26, "sad")):
        pho.face.set(f, calm=1, **{m: 1})
    rtv02.scan(robot, 1, glow=0, spot=0)
    for f, g in ((HIT, 0), (HIT + 2, 1), (HIT + 8, .25), (HIT + 12, 1)):
        rtv02.scan(robot, f, glow=g, spot=0)
for f, h in ((40, dad), (C["badge"] + 36, dad), (C["badge"] + 80, dad), (C["pocket"] + 40, dad), (90, lad)) if TABLE else ((20, dad), (C["face"] + 60, lad), (C["pho"] + 22, pho), (C["lad"] + 26, lad), (C["dad"] + 12, dad), (C["dad"] + 40, dad)):
    motion.blink(h.face, f)

# The door.
if robot:
    for leaf, way in zip(place["doors"], (-1.75, 1.75)):
        for f in range(OPEN - 2, OPEN + 26):
            key(leaf, f, rotation_euler=(0, 0, way * ease(f, OPEN, OPEN + 18) * (1 + .04 * math.sin((f - OPEN) * .5))))
    ray = home.patches("amber ray", home.facing([[(1.30, 2.70, .012), (2.62, 2.70, .012), (2.05, -1.9, .012), (-.9, -.9, .012)]], (0, 0, 1)), sparks.clear("s07.amber", "#ffae34", .34))
    ray.visible_shadow = False
    for f, on in ((1, False), (HIT + 2, True), (HIT + 8, False), (HIT + 12, True)):
        cafe.show(ray, on, f)
    for o in bpy.data.objects:                                             # he stands in the dark: only his strip shines
        if o.type == "LIGHT" and o.light_linking.receiver_collection and "rtv02.meshes" in o.light_linking.receiver_collection.children and o != sun:
            o.data.energy = 0

heavy = [("fx/heavy", f, .45) for f in (4, 14)]
sounds = [("board/music/dinner", 1, .30, C["glow"] + 14), ("board/fx/bubble", 1, .25), ("board/fx/pour", 48, .6), ("fx/laugh", 6, .55), ("board/07a_0", 22, 1.0), ("board/07b_0", C["badge"] + 30, 1.0), ("fx/laugh", C["badge"] + 6, .12),
          ("fx/laugh", C["pocket"] + 40, .35, C["glow"] + 20), ("board/fx/spark", C["glow"] + 8, .25), ("board/fx/spark", C["fly"], .9), ("board/music/betrayal", C["fly"] + 8, .34)] if TABLE else [
          *heavy, ("fx/creak", OPEN - 4, .6), ("board/fx/spark", 40, .7), ("board/fx/lock", HIT, .25), ("fx/beep", HIT + 14, .20), ("board/fx/shrink", C["dad"] + 36, .30)]
jumps(cam, cam.data, *(h.rig for h in ORDER))
render(out, C["stop"], sounds, want)
