"""Scene 3, Marcel at home (03h, 03i): blender -b --python scenes/s03_home.py -- <out dir> [half] [first-last | frame frame ...]
Joy makes him a giant and the ceiling comes down beside her; fear makes him a stamp, and he leaves by the window sill."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion
from heroes import daughter, tiebi
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import home

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#dba876")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = home.build()
dad, girl = tiebi.build(), daughter.build()
cam, sun = kit.camera((-.6, -3.2, 1.05), (0, 0, 1), 37), kit.sun(home.SUN, 3)
cam.data.clip_start = .02
WALK, RUN, STAND = (mocap.Move(n) for n in ("104_19", "16_35", "19_08"))
C = dict(hug=1, sill=186, stop=366)
MEET, GROW, BUMP, SHRINK = 36, 58, 98, 142
SAY = dict(dad=("03h_0", 10), where=("03i_0", C["sill"] + 14), home=("03i_1", C["sill"] + 62))
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: "hug" if f < C["sill"] else "sill"
sounds = [("board/music/powers", 1, .30, SHRINK), ("board/music/lonely", SHRINK + 14, .40), ("board/fx/grow", GROW, .7), ("board/fx/crack", BUMP, 1.0), ("board/fx/shrink", SHRINK, .8)] + [("board/" + n, f, 1.0) for n, f in SAY.values()]
R = math.radians
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
spin = lambda a: Matrix.Rotation(a, 3, "Z")

# He kneels here; the point where his belly meets her stays where it is while he grows.
TOUCH, BIG, SMALL = Vector((.16, .80, 0)), 1.70, .05
DAD_TURN, GIRL_TURN = R(56), R(-100)
size = lambda f: 1 + (BIG - 1) * (ease(f, GROW, BUMP) ** 1.2 + .05 * math.sin((f - GROW) * .55) * (GROW < f < BUMP)) if f < SHRINK else BIG + (SMALL - BIG) * ease(f, SHRINK, SHRINK + 13)
dad_spot = lambda k: TOUCH - spin(DAD_TURN) @ Vector((0, -.150 * k, 0))
top = dad_spot(BIG) + spin(DAD_TURN) @ Vector((0, .02, 0))                # his beret meets the ceiling here
off = Vector((top.x, top.y, place["hole"].z)) - place["hole"]
for o in (place["cracks"], *place["crumbs"]):
    o.location += off
place["cracks"].scale = (1.35, 1.35, 1)
GIRL = TOUCH + spin(DAD_TURN) @ Vector((0, -.118, 0))
place["rubble"].location = GIRL + Vector((.52, -.18, 0))
for o in (place["cracks"], place["rubble"], *place["crumbs"]):
    home.show(o, False, 1)
home.show(place["cracks"], True, BUMP)
home.show(place["rubble"], True, BUMP + 24)
falls = [(o, o.location.copy(), BUMP + 1 + 3 * i, Vector(((.5 + .09 * (i % 5)) * (1 if i % 3 else -.5), -.30 - .07 * (i % 4), 0))) for i, o in enumerate(place["crumbs"])]
falls[2][0].scale = falls[5][0].scale = (2.2, 2.2, 2.2)                   # two real lumps
for o, *_ in falls:
    home.show(o, True, BUMP + 1)
dust = [fx.Burst(GIRL + Vector((.48, -.25, .05)), "dust", (.2, -.2, 1), count=8, size=.22, seed=3), fx.Burst(place["hole"] + off, "dust", (0, 0, -1), count=9, size=.20, seed=5)]
table0, chairs = place["table"].location.copy(), place["chairs"]
chairs[1].location, chairs[1].rotation_euler.z = (-1.05, 1.85, 0), 0         # it stood where he kneels
chair0 = [(c.location.copy(), c.rotation_euler.copy()) for c in chairs]


def kneel(h, aims, up=0.0):
    """Both knees on the floor, body upright. up: 1 is standing again."""
    J = h.joints
    a = dict(aims)
    thigh = (Vector(J["shin.L"][0]) - Vector(J["thigh.L"][0])).length
    for sd, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .22, -.12, -1), (sd * .10, 1, -.02), (sd * .05, .55, -1)
    return a, Vector((0, .02, -(J["thigh.L"][0][2] - thigh * .97 - .075)))


def dad_at(f):
    a = motion.idle(dad, f, f / 24)
    if cut(f) == "sill":
        t = f - C["sill"]
        go = t - 134
        if go > 0:                                                       # he turns away and leaves
            b, r = WALK.on(dad, 1.2 + go / 24 * .9, 1.2)
            r = Vector((r.x, r.y - WALK.on(dad, 1.2, 1.2)[1].y, r.z))
            b = motion.calm(dad, b, .5)
            b["head"] = X(.38) @ b["head"]
            b["chest"] = X(.14) @ b["chest"]
            return motion.mix(dad, (a, Vector()), (b, r), ease(go, 0, 8))[0], r
        a, r = STAND.at(dad, 1 + t / 24 * .8, .02)
        a = motion.calm(dad, a, 1)
        call = ease(t, 34, 46) * (1 - ease(t, 66, 84))                    # he stretches a hand out to her; she cannot see it
        sad = ease(t, 70, 90)
        back = ease(t, 98, 110) * (1 - ease(t, 124, 134))                 # one look back over his shoulder
        a["head"] = Zt(.95 * back) @ X(-.22 * (1 - sad) + (.34 - .40 * back) * sad) @ a["head"]
        a["chest"] = Zt(.40 * back) @ X(.16 * sad) @ a["chest"]
        hands.shape(dad, "R", open=call)
        a = motion.touch(dad, f, a, r, "R", (-.16, r.y - .50, 1.62 + .03 * math.sin(t * .5)), call, (0, -.7, .7), (-1, .2, -.6), palm=(.3, -1, 0))
        return a, r
    k = size(f)
    a, r = kneel(dad, a)
    hold = ease(f, MEET - 10, MEET + 8)
    open_ = ease(f, 1, 8) * (1 - hold)
    joy = ease(f, GROW, BUMP) * (1 - ease(f, BUMP, BUMP + 8))
    bump, fear = ease(f, BUMP - 2, BUMP + 4), ease(f, BUMP + 10, BUMP + 20)
    rock = .05 * math.sin(f * .32) * hold * (1 - bump)
    a["spine"], a["chest"] = X(.06 + .05 * hold - .10 * joy), Yt(rock) @ X(.05 + .10 * hold - .14 * joy + .12 * bump)
    look = ease(f, BUMP + 6, BUMP + 14) * (1 - ease(f, BUMP + 20, BUMP + 28))      # up to the crack, then down to her
    a["head"] = Zt(.18 * hold * (1 - fear) - .75 * joy - .30 * fear) @ X(.26 * hold * (1 - joy) - .16 * joy + .30 * bump - .42 * look + .20 * fear) @ Yt(rock)
    for sd, n in ((1, "L"), (-1, "R")):
        hands.shape(dad, n, open=max(open_, .5 * hold))
        a = motion.touch(dad, f, a, r, n, (sd * .46, -.46, .98), open_, (sd * .35, -1, .1), (sd * .8, .3, -.8), palm=(-sd * .8, -.3, .4))
        g = spin(-DAD_TURN) @ (GIRL + Vector((0, 0, 0)) - dad_spot(k)) / k          # round her back
        h = (1.0 if n == "L" else .72) / k
        spread = .5 * (1 - ease(f, SHRINK - 6, SHRINK + 2)) + .5
        a = motion.touch(dad, f, a, r, n, Vector((sd * .035, g.y - .135 / k, h)), hold * (1 - ease(f, SHRINK - 8, SHRINK)), (-sd * .9, -.35, 0), (sd * 1, .1, -.5), palm=(-sd * .15, 1, 0))
    guard = ease(f, BUMP + 14, BUMP + 24) * (1 - ease(f, SHRINK - 8, SHRINK))      # one hand becomes a roof over her
    if guard:
        g = spin(-DAD_TURN) @ (GIRL - dad_spot(k)) / k
        a = motion.touch(dad, f, a, r, "L", Vector((.02, g.y - .10, 1.52 / k)), guard, (-.55, -.8, -.05), (1, .1, .2), palm=(0, 0, -1))
    return a, r


run_end = RUN.on(girl, 2, .3, .1)[1].y


def girl_at(f):
    if cut(f) == "sill":                                                 # she looks for him: hand over the eyes, one side, then the other
        t = f - C["sill"]
        a, r = STAND.at(girl, 1 + t / 24, .02)
        a = motion.calm(girl, a, 1)
        side = math.sin((t - 8) * .058)
        low = .5 + .5 * math.sin(t * .045)
        r = Vector((.02 * side, .05 * low, -.05 * low))
        a.update(motion.planted(girl, r, .05))
        a["spine"], a["chest"] = X(.14 * low), Zt(.35 * side) @ X(.18 * low)
        a["head"] = Zt(.70 * side) @ X(.10 * low)
        brow = ease(t, -20, -10) * (1 - ease(t, 120, 134))
        hands.shape(girl, "R", open=.4 * brow)
        d = Zt(.70 * side)
        a = motion.touch(girl, f, a, r, "R", d @ Vector((.045, -.160, 1.155)) + Vector((0, r.y - .03 * low, r.z)), brow, d @ Vector((1, -.10, .10)), (-1, -.2, -.3), palm=d @ Vector((.1, .2, -1)))
        return a, r, Vector((-.92, .44, 0)), R(-36)
    if f < MEET:                                                         # she flies at him
        a, r = RUN.on(girl, 2 - (MEET - f) / 24 * 1.15, .3, .1)
        reach_ = ease(f, MEET - 16, MEET - 3)
        r = Vector((r.x, r.y - run_end, r.z))
    else:
        a, r, reach_ = motion.idle(girl, f, f / 24), Vector(), 1
    away = ease(f, SHRINK + 4, SHRINK + 16)                               # her arms close on nothing
    k = size(f) if f < SHRINK else BIG
    wide = min(k * .17, .25)
    squeeze = ease(f, MEET, MEET + 8) * (1 - away)
    up = ease(f, BUMP + 3, BUMP + 12) * (1 - away)
    a["chest"] = X(.10 * squeeze - .10 * up)
    a["head"] = (Zt(.42 * squeeze * (1 - up)) @ X(.10 * squeeze * (1 - up) - .42 * up + .45 * away) @ Zt(.5 * math.sin((f - SHRINK - 16) * .22) * ease(f, SHRINK + 18, SHRINK + 24))) if f >= MEET else a["head"]
    for sd, n in ((1, "L"), (-1, "R")):
        hands.shape(girl, n, open=.7 * reach_)
        front = Vector((sd * wide, r.y - .26 + .05 * away, .93 - .06 * away))
        a = motion.touch(girl, f, a, r, n, front, reach_ * (1 - ease(f, SHRINK + 22, SHRINK + 34) * .4), (-sd * .15 * (1 - away), -1, .1), (sd, .3, -.4), palm=(-sd, -.1, 0) if not away else (-sd * (1 - away), -.1, away))
    return a, r, GIRL, GIRL_TURN + .0


ON_SILL = place["sill"] + Vector((.09, -.09, 0))
# A reel of thread beside him tells his size.
reel = home.group("reel", lambda: [home.inked("reel end", home.solid([(z, .019), (z + .006, .019)], 28), home.tone("s03.reel", "#c98a4a", "#8a5a30"), .0008) for z in (0, .040)]
                  + [home.inked("thread", home.solid([(.006, .014), (.012, .0165), (.034, .0165), (.040, .014)], 28), home.tone("s03.thread", "#d2432f", "#8f2a26"), .0008)], place["sill"] + Vector((.142, -.13, 0)))
for f in frames:
    now, t = cut(f), f - C["sill"]
    k = size(f) if now == "hug" else SMALL
    a, r = dad_at(f)
    dad.pose(f, a, r)
    if now == "hug":
        key(dad.rig, f, location=dad_spot(k) + Vector((-.32, -.42, 0)) * ease(f, SHRINK + 3, SHRINK + 13), rotation_euler=(0, 0, DAD_TURN), scale=(k,) * 3)
    else:
        turn = R(125) + R(-113) * ease(t, 80, 98)                  # first towards her, then off along the sill
        key(dad.rig, f, location=ON_SILL, rotation_euler=(0, 0, turn), scale=(k,) * 3)
    a, r, spot, turn = girl_at(f)
    girl.pose(f, a, r)
    key(girl.rig, f, location=spot, rotation_euler=(0, 0, turn))
    for o, p, start, to in falls:
        u = max(0, (f - start) / 24)
        z = max(p.z - 4.9 * u * u, .04 * o.scale.x)
        flat = min(1, u / math.sqrt((p.z - .05) / 4.9))
        key(o, f, location=(p.x + to.x * flat, p.y + to.y * flat, z), rotation_euler=(7 * min(u, .67) + start, 5 * min(u, .67), start))
    dust[0].at(f, (f - BUMP - 24) / 24, cam), dust[1].at(f, (f - BUMP) / 26, cam)
    key(place["table"], f, location=table0 if now == "hug" else (-1.35, 1.55, 0))
    for c, (p, q) in zip(chairs, chair0):
        key(c, f, location=p, rotation_euler=q)
    if now == "hug":
        q = math.sin((f - BUMP) * 2.2) * math.exp(-(f - BUMP) / 6) * .035 if f >= BUMP else 0
        v = ease(f, 40, BUMP)
        shot(cam, f, lerp((-.30, -2.75, 1.02 + q), (-.25, -3.10, .98 + q), v), lerp((.30, .8, .86 + q), (.18, .8, 1.20 + q), v), lerp((33,), (28.5,), v)[0])
    else:
        v = ease(t, 0, 170)
        eye = Vector((-2.18, -.42, place["sill"].z + .058))
        shot(cam, f, eye, eye + Vector(lerp((.71, .70, .115), (.72, .69, .125), v)), 27)

for who, n in ((girl, "dad"), (girl, "where")):
    name, f = SAY[n]
    motion.speak(who.face, json.load(open(FILM / "sound/board" / (name + ".json")))["letters"], f)
for f, v in ((1, dict(happy=1, laughing=0, amazed=0)), (MEET - 4, dict(happy=1, laughing=0)), (MEET + 6, dict(happy=.2, laughing=.8)), (BUMP, dict(happy=.2, laughing=.8, amazed=0)), (BUMP + 6, dict(happy=0, laughing=0, amazed=1)),
             (SHRINK + 14, dict(amazed=1, worried=0)), (SHRINK + 26, dict(amazed=.2, worried=.8)), (C["sill"], dict(amazed=0, worried=1)), (C["stop"], dict(worried=1))):
    girl.face.set(f, **v)
for f, v in ((1, dict(tender=1, scared=0, a=0)), (GROW, dict(tender=1, a=0)), (GROW + 16, dict(tender=1, a=.9)), (BUMP - 1, dict(tender=1, a=.9, scared=0)), (BUMP + 3, dict(tender=0, a=0, scared=1)), (C["sill"] - 1, dict(scared=1, tender=0)), (C["sill"], dict(scared=.0, tender=.8)), (C["stop"], dict(tender=.8))):
    dad.face.set(f, **v)
for f, w in ((24, dad), (52, girl), (78, dad), (BUMP + 26, girl), (SHRINK + 22, girl), (C["sill"] + 50, girl), (C["sill"] + 96, girl), (C["sill"] + 92, dad), (C["sill"] + 126, dad), (C["sill"] + 150, girl)):
    motion.blink(w.face, f)
jumps(cam, cam.data, dad.rig, girl.rig, place["table"], *chairs)
render(out, C["stop"], sounds, want)
