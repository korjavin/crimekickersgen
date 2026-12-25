"""Scene 5 in the cold store (05c, 05d): blender -b --python scenes/s05_store.py -- <out dir> [half] [first-last | frame frame ...]
Pho-boman warms the others until a gust freezes him; Primm carries him; the steel door stops Primm; Marcel, small as a key, opens the lock from inside."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import coldstore

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
lamp_, cool, dark = coldstore.NIGHT
s = kit.stage(bg="#05070d", night=(lamp_, tuple(c * k for c, k in zip(cool, (.66, .72, .84))), tuple(c * k for c, k in zip(dark, (.50, .52, .62, 1, 1, 1)))))      # darker than the set was painted for
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = coldstore.build()
knight, blob, dad, wind = primm.build(), phoboman.build(), tiebi.build(), windman.build()
things.wear(dad, things.badge(), .085, 1.36)
torch = things.give(dad, things.flashlight(), "L", "torch")
cam = kit.camera((0, -1, 1.3), (0, 2, 1.2))
C = dict(warm=1, carry=136, door=224, lock=340, open=432, stop=546)
GUST, ICE = 72, 112                                                     # the cold air comes, he is stiff
SHRINK = C["door"] + 84
THAW = C["open"] + 46                                                    # the door is open: he gets warm again
TURN = C["open"] + 8                                                    # the lock gives way
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted({*map(int, want), ICE}) if want and "-" not in want[0] else sorted({ICE, *range(max(1, first - 12), last + 1)})
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
WALK, STAND = mocap.Move("104_19"), mocap.Move("19_08")
R = math.radians
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
at = lambda spot, turn: Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
AWAY = Vector((0, -40, 0))

lamp = bpy.data.lights.new("soup glow", "POINT")                        # the warmth of Pho-boman
lamp.color, lamp.shadow_soft_size = (1, 0, 0), 0
warm = bpy.data.objects.new("soup glow", lamp)
bpy.context.collection.objects.link(warm)

SPOT = {"warm": dict(blob=((0, 1.75, 0), 0), dad=((-.86, 2.10, 0), R(50)), wind=((1.02, 2.02, 0), R(-52)), knight=((.34, 2.66, 0), R(-12))),
        "carry": dict(knight=((-.42, 2.05, 0), R(2)), dad=((.62, 1.45, 0), R(3)), wind=((.16, 3.25, 0), R(-2))),
        "door": dict(knight=((-.84, 4.42, 0), R(122)), dad=((.86, 4.15, 0), R(-62)), wind=((-1.98, 4.40, 0), R(24)), blob=((1.42, 4.46, 0), R(-24)))}
SPOT["open"] = SPOT["door"]


def shiver(a, f, k, amount=1.0):
    n = amount * .022 * math.sin(f * 2.3 + k)
    a["chest"] = X(.12 * amount) @ Zt(n) @ (a["chest"] if isinstance(a["chest"], Quaternion) else Quaternion())
    return a


def stand(h, f, d, quiet=.8):
    a, r = STAND.at(h, d + f / 24 * .7, .04)
    return motion.calm(h, a, quiet), Vector((r.x * .3, r.y * .3, r.z))


def warming(h, f, spot, turn, k, close=.42):
    """Both palms held out to the hot helmet; when it freezes they are pulled back."""
    a, r = stand(h, f, 1 + k * 3, 1)
    a = shiver(a, f, k)
    hot = at(spot, turn).inverted() @ Vector((0, 1.75, 1.10))
    back = ease(f, GUST + 14 + 3 * k, GUST + 24 + 3 * k)
    rub = .018 * math.sin(f * .32 + k)
    way = Vector((hot.x, hot.y, 0)).normalized()
    side = Vector((-way.y, way.x, 0))
    for sd, n in ((1, "L"), (-1, "R")):
        goal = Vector((hot.x, hot.y, hot.z + .06)) - way * close - side * sd * .13 * -1 + Vector((0, 0, rub * sd))
        goal = goal.lerp(Vector((sd * .24, -.30, 1.30)), back)
        hands.shape(h, n, open=.9)
        a = motion.touch(h, f, a, r, n, goal, ease(f, -20, -10), way * .5 + Vector((0, 0, .85)), (sd * .7, .3, -1), palm=way)
    look = ease(f, GUST + 16, GUST + 26)
    a["head"] = Zt((.12 - .24 * (k % 2)) * (1 - look)) @ X(.22 + .06 * look) @ Quaternion()
    return a, r


def pushing(f, t, give=0.0):
    """Primm against the door: one leg back, all his weight on both palms. give: the door opens and he falls after it."""
    h, J = knight, knight.joints
    heave = .5 + .5 * math.sin(t * .30)
    on = ease(t, 26, 40) if t < 400 else 1
    base = at(*SPOT["door"]["knight"])
    W = base.inverted()
    after = W.to_3x3() @ Vector((.28, .62, 0))                                          # the way he goes when nothing holds him any more
    lurch = math.sin(math.pi * min(give * 1.15, 1))
    rise = ease(f, TURN + 26, TURN + 46) if give else 0                                 # then he stands up straight again
    on *= 1 - rise
    bow = 1 - rise
    r = Vector((0, -.12 - .16 * on - .012 * heave * on, -.05 * bow - .13 * on)) + after * give
    lean = .20 * lurch
    a = {**motion.idle(h, f, f / 24), "hips": X(.18 * bow + .26 * on + lean), "spine": X(.28 * bow + .26 * on + lean), "chest": X(.34 * bow + .28 * on + .02 * heave * bow + lean), "neck": X(.08)}
    a["head"] = Zt(-.42 * ease(t, 6, 18) + .42 * ease(t, 24, 34) + .3 * give) @ X(.04 + .22 * on * heave * (1 - give))
    q = a["hips"]
    hip0 = Vector(J["hips"][0])
    for sd, k, y in ((1, "L", -.36), (-1, "R", .56)):
        j = hip0 + r + q @ (Vector(J["thigh." + k][0]) - hip0)
        go = ease(give, 0, .55) if k == "R" else ease(give, .45, 1)
        y *= .35 + .65 * (1 if give else on) * (1 - go)
        foot = Vector((sd * .12, y, J["foot." + k][0][2] + (.05 * on * (1 - go) if k == "R" else 0) + .10 * math.sin(math.pi * go))) + after * go + Vector((0, -.45 * go * (k == "R"), 0))
        up, lo = ((Vector(J[b + k][1]) - Vector(J[b + k][0])).length for b in ("thigh.", "shin."))
        a["thigh." + k], a["shin." + k] = kit.reach(j, foot, up, lo, (sd * .1, -1, 0))
        a["foot." + k] = X(.42 * on * (1 - go)) if k == "R" else Quaternion()
    into = W.to_3x3() @ Vector((0, 1, 0))
    for sd, k, x, z in ((1, "L", -.30, 1.42), (-1, "R", -.04, 1.34)):                       # both palms flat on the steel
        hands.shape(h, k, open=1)
        goal = W @ Vector((x, 4.945, z)) + after * give + Vector((sd * .10 * lurch, -.10 * lurch, .12 * lurch))
        a = motion.touch(h, f, a, r, k, goal, 1 - rise, into * .35 + Vector((0, 0, .9)), (sd * 1, .2, -.8), palm=into)
    return a, r


def lifting(f, t):
    """Close on the lock: his open palm is a lift for a man as small as a key."""
    h = knight
    up = ease(t, 0, 26)
    a, r = motion.idle(h, f, f / 24), Vector((0, 0, -.42))                # on bent knees, eyes at the height of the lock
    a.update(spine=X(.14), chest=X(.24))
    a.update(motion.planted(h, r))
    a["head"] = X(.12) @ Zt(-.12)
    hands.shape(h, "R", open=1)
    goal = Vector((HOLE.x + .015, HOLE.y - .075, HOLE.z - .035 - .24 * (1 - up) - .22 * ease(t, 66, 84)))
    a = motion.touch(h, f, a, r, "R", at(KN, KT).inverted() @ (goal + Vector((.10, .0, .036))), 1, at(KN, KT).to_3x3().inverted() @ Vector((1, .10, .02)), (-1, .3, -1), palm=(0, 0, 1))
    return a, r, goal


bpy.context.view_layer.update()
HOLE = place["keyhole"].matrix_world.translation.copy()
KN, KT = Vector((-.17, 4.47, 0)), R(140)
SMALL = coldstore.KEY
CARRY = None
smoke = [fx.Steam(.11, .32, life=26, count=6, seed=i, name=f"breath {i}") for i in range(3)]
hot = fx.Steam(.20, .7, life=34, count=12, seed=9, name="soup steam")
gust = fx.Wind(fx.storm((0, 4.2, 2.85), (0, 1.0, .55), .75, 16, 4), .020, .95, .5)
HOLD = Matrix.Translation((-.30, -.36, .93)) @ Matrix.Rotation(R(-24), 4, "Z") @ Matrix.Rotation(R(-74), 4, "Y") @ Matrix.Translation((0, 0, -.60))   # how he lies under Primm's arm


def blob_at(f, now):
    t = min(f, ICE) + max(0, f - THAW - 18)
    a = motion.idle(blob, t, t / 24, 0)
    r = Vector((0, 0, 0))
    bob = .05 * math.sin(t * .22) * (1 - ease(t, GUST, GUST + 10))
    a["chest"] = X(-.06 - .06 * ease(t, GUST, GUST + 14)) @ Yt(bob + .07 * math.sin(f * .9) * ease(f, THAW + 14, THAW + 20) * (1 - ease(f, THAW + 34, THAW + 46)))          # shakes the ice off
    a["head"] = Yt(-bob) @ Zt(.35 * math.sin(t * .055) * (1 - ease(t, GUST - 12, GUST + 4))) @ X(-.10 - .14 * ease(t, GUST, GUST + 12))
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(blob, k, open=.8)
        a = motion.touch(blob, t, a, r, k, (sd * .50, -.24, .44 + .04 * math.sin(t * .22 + sd)), 1, (sd * .7, -.5, .1), (sd * .3, .6, -1), palm=(0, -.5, .8))
    return a, r


for f in frames:
    now = cut(f)
    v = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    t = f - C[now]
    W = {h: (AWAY, 0) for h in ("knight", "dad", "wind", "blob")}
    W.update({k: (Vector(p), q) for k, (p, q) in SPOT.get(now, {}).items()})
    size = 1.0
    hands.shape(dad, "L", **(dict(open=.9) if now == "warm" else dict(fist=.92)))
    hide = now != "carry"
    if now == "warm":
        P = {k: warming(h, f, *W[k], n, c) for k, h, n, c in (("dad", dad, 0, .44), ("wind", wind, 1, .44), ("knight", knight, 2, .42))}
        P["knight"][0].update({"head": X(.45) @ Zt(.1)})
    elif now == "carry":
        a, r = WALK.at(knight, 1.75 + t / 24 * .68, .1)
        a = primm.clear(knight, a)
        a["chest"], a["spine"] = Yt(.10) @ a["chest"], Yt(.07) @ a["spine"]             # he leans away from the load
        P = {"knight": (a, r)}
        a, r = WALK.at(dad, 2.3 + t / 24 * .68, .1)
        a = shiver(a, f, 0, .6)
        sweep = .42 * math.sin(t * .075) + .15
        a["head"] = Zt(.55 * math.sin(t * .075 - .5) + .15) @ a["head"]
        a = motion.touch(dad, f, a, r, "L", (.36, r.y - .40, 1.12), 1, (.45 + sweep, -.8, .0), (.6, .5, -1), palm=(-.8, -.4, 0))
        P["dad"] = (a, r)
        a, r = WALK.at(wind, 1.95 + t / 24 * .68, .1)
        a = shiver(a, f, 1, .6)
        for sd, k in ((1, "L"), (-1, "R")):                              # arms wrapped round himself
            a = motion.touch(wind, f, a, r, k, (-sd * .13, r.y - .30, 1.12 + sd * .04), 1, (-sd * .95, -.25, .1), (sd * .9, -.2, -.6), palm=(0, 1, 0))
        P["wind"] = (a, r)
    elif now in ("door", "open"):
        give = ease(f, TURN + 14, TURN + 34) if now == "open" else 0
        P = {"knight": pushing(f, t if now == "door" else 500 + t, give)}
        a, r = stand(wind, f, 6, .9)
        a = shiver(a, f, 1, .7)
        a["head"] = Zt(.35 + .2 * ease(t, 78, 90)) @ X(.05)
        hands.shape(wind, "L", open=1)
        a = motion.touch(wind, f, a, r, "L", at(*W["wind"]).inverted() @ Vector((-1.52, 4.955, 1.50)), 1, (.55, .15, .9), (.6, -.3, -1), palm=at(*W["wind"]).to_3x3().inverted() @ Vector((0, 1, 0)))
        P["wind"] = (a, r)
        a, r = stand(dad, f, 3, 1)
        fear = ease(f, SHRINK - 24, SHRINK - 8)
        a = shiver(a, f, 0, 1)
        a["head"] = Zt(-.30 + .45 * fear) @ X(.18 * (1 - fear) + .02)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=.9 * fear)
            a = motion.touch(dad, f, a, r, k, (sd * .22, -.33, 1.26), fear, (sd * .1, -.3, 1), (sd * .8, .2, -1), palm=(0, -1, 0))
        size = 1 - (1 - SMALL) * ease(f, SHRINK, SHRINK + 12)
        if now == "open":                                                # he stands in the keyhole and rides on the door
            size, swing = SMALL, -1.25 * ease(f, TURN + 12, TURN + 40)
            hinge = place["door"].location
            W["dad"] = (Matrix.Translation(hinge) @ Matrix.Rotation(swing, 4, "Z") @ Vector((coldstore.HX - coldstore.DX, .03, coldstore.LOW)), swing)
            a, r = stand(dad, f, 3, 1)
            wave = ease(t, 44, 52)
            hands.shape(dad, "R", open=wave)
            a = motion.touch(dad, f, a, r, "R", (-.34 + .10 * math.sin(t * .7), -.22, 1.78), wave, (.2 * math.sin(t * .7), 0, 1), (-1, 0, -.4), palm=(0, -1, 0))
        P["dad"] = (a, r)
    else:                                                                # lock
        a, r, palm = lifting(f, t)
        P = {"knight": (a, r)}
        W["knight"] = (KN, KT)
        go = ease(t, 34, 74)
        into = Vector((0, -.075, 0)).lerp(Vector((0, .20, 0)), go)
        hop = SMALL * .16 * math.sin(math.pi * ease(t, 38, 50))
        a, r = STAND.at(dad, 2 + t / 24, .05)
        a = motion.calm(dad, a, .95)
        r = Vector((r.x * .2, r.y * .2, r.z))
        if 34 <= t < 80:
            b, q = WALK.at(dad, 1.7 + (t - 34) / 24, .1)
            k = ease(t, 34, 40)
            a, r = motion.mix(dad, (a, r), (b, Vector((q.x, 0, q.z))), k)
        look = ease(t, 8, 18) - ease(t, 22, 32)                          # one look back at the big ones: "all right"
        a["head"] = Zt(-1.0 * look) @ X(-.22 * look) @ a["head"]
        lift = max(0, HOLE.z - palm.z - .035) if t < 34 else 0
        W["dad"] = (Vector((HOLE.x, HOLE.y, HOLE.z - lift + hop - .012 * (1 - go))) + into, R(180))
        size = SMALL
        P["dad"] = (a, r)
    Pb = blob_at(f, now)
    if now == "carry":
        K = knight.pose(f, *P["knight"])
        body = at(*W["knight"]) @ K["chest"] @ knight.rest["chest"].inverted() @ HOLD
        spot = at(*W["knight"]).inverted() @ body
        grip = spot @ Vector((.02, -.22, .56))                            # his arm lies over the belly
        a, r = P["knight"]
        hands.shape(knight, "R", hold=1)
        a = motion.touch(knight, f, a, r, "R", grip, 1, (.75, -.25, -.55), (-1, -.1, .2), palm=(.1, 1, -.1))
        P["knight"] = (a, r)
    for k, h in (("knight", knight), ("dad", dad), ("wind", wind), ("blob", blob)):
        spot, turn = W[k]
        M = h.pose(f, *(P.get(k) or (motion.idle(h, f, 0), Vector())) if k != "blob" else Pb)
        if k == "blob" and now == "carry":
            key(h.rig, f, location=body.to_translation(), rotation_euler=body.to_euler("XYZ"))
        else:
            key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
        if k == "dad":
            key(h.rig, f, scale=(size,) * 3)
            D = at(spot, turn) @ Matrix.Diagonal((size, size, size, 1)) @ M["hand.L"]
        mouth = at(spot, turn) @ (M["head"] @ h.rest["head"].inverted()) @ Vector((0, -.17, 1.63 if k != "blob" else 1.4))
        if k == "blob":
            hot.at(f, (1 - ease(f, GUST, GUST + 12)) * (now == "warm") + ease(f, THAW, THAW + 10), at(spot, turn) @ Vector((0, 0, 1.42)))
        else:
            n = ("knight", "dad", "wind").index(k)
            fog = now != "lock" and size > .9 and (f + 13 * n) % 40 < 12
            smoke[n].at(f, .6 * fog, mouth, at(spot, turn).to_3x3() @ Vector((0, -1, .15)))
    # Light: his warmth goes out with a flicker; the flashlight is lit while Marcel leads.
    lit = 1 - ease(f, GUST + 2, GUST + 20)
    lit *= 1 - .5 * (GUST + 4 < f < GUST + 7 or GUST + 10 < f < GUST + 12)
    key(warm, f, location=(0, 1.75 - .62, 1.35) if now != "open" else (1.25, 3.80, 1.35))
    key(lamp, f, energy=130 * lit * (now == "warm") + 90 * ease(f, THAW + 6, THAW + 26))
    for o in torch.children_recursive:
        key(o, f, hide_render=hide)
    gust.at(f, ease(f, GUST - 8, GUST) * (1 - ease(f, ICE - 6, ICE + 10)))
    for i, o in enumerate(place["fans"]):
        key(o, f, rotation_euler=(0, f * (.35 + .5 * ease(f, GUST - 14, GUST) * (f < C["carry"])) + i, 0))
    key(place["key"], f, rotation_euler=Vector(coldstore.SUN["05d"] if now in ("door", "open") else (.45, .62, -.60) if now == "lock" else (-.15, .85, -.45)).to_track_quat("-Z", "Y").to_euler())
    key(place["handle"], f, rotation_euler=(0, .8 * ease(f, TURN, TURN + 9), 0))
    key(place["door"], f, rotation_euler=(0, 0, -1.25 * ease(f, TURN + 12, TURN + 40)))
    look = {"warm": lambda: (lerp((.05, -1.45, 1.72), (.05, -.95, 1.66), ease(v, 0, 1)), (.08, 2, 1.10), 29),
            "carry": lambda: (lerp((.05, -3.95, 1.25), (.05, -3.75, 1.25), v), (.02, 1, 1.10), 29),
            "door": lambda: (lerp((-.45, .45, 1.28), (-.35, .70, 1.24), v), lerp((-.28, 5, 1.14), (-.22, 5, 1.02), v), 31),
            "lock": lambda: (lerp((.02, 3.95, 1.20), (.10, 4.08, 1.16), v), (HOLE.x - .01, HOLE.y, HOLE.z + .10), 42),
            "open": lambda: (lerp((-.35, 1.05, 1.28), (.0, 1.75, 1.24), ease(v, 0, 1)), lerp((-.05, 5, 1.14), (.35, 5, 1.12), v), 34)}[now]()
    shot(cam, f, *look)

bpy.context.view_layer.update()
for f in frames:                                                          # the beam goes where the glass of the flashlight looks
    s.frame_set(f)
    m = torch.matrix_world
    key(place["torch"], f, location=m @ Vector((0, 0, .13)), rotation_euler=(m.to_quaternion() @ Quaternion((1, 0, 0), math.pi)).to_euler())
    key(place["torch"].data, f, energy=260 if cut(f) == "carry" else 0)
parts_ = [n for n in C if n != "stop"]
for n, e in zip(parts_, [*C.values()][1:]):                               # the coat starts at rest in every shot
    mine = [f for f in frames if C[n] <= f < e]
    if mine:
        primm.coat(knight, mine[0], mine[-1])
ice = fx.Frost(blob, "R", ICE)
for f in frames:
    ice.at(f, ease(f, GUST + 4, ICE) * (1 - ease(f, THAW, THAW + 30)))

# Faces.
blob.face.set(1, happy=1, surprised=0)
blob.face.set(GUST - 2, happy=1, surprised=0)
blob.face.set(GUST + 8, happy=0, surprised=1)
blob.face.set(THAW + 20, happy=0, surprised=1)
blob.face.set(THAW + 36, happy=1, surprised=0)
for f, k in ((1, dict(tender=.6, scared=0)), (GUST, dict(tender=.6, scared=0)), (GUST + 18, dict(tender=0, scared=1)), (C["carry"], dict(scared=.45)), (C["door"], dict(scared=.35)), (SHRINK - 24, dict(scared=.35)), (SHRINK - 10, dict(scared=1)), (C["lock"], dict(scared=.3, tender=0)), (C["lock"] + 20, dict(scared=0, tender=.5))):
    dad.face.set(f, **k)
for f in (40, 126, 170, 208, C["door"] + 40, C["lock"] + 26):
    motion.blink(dad.face, f)
for f, e, up in ((1, .4, .8), (GUST, .4, .8), (GUST + 20, 0, 0), (GUST + 24, 0, 1), (C["carry"], 0, .3)):
    wind.face.set(f, e=e, up=up)
for f, down, e in ((1, 0, 0), (C["door"] + 26, 0, 0), (C["door"] + 40, 1, .7), (C["lock"], 0, 0), (C["open"], 1, .4), (TURN + 14, 0, .2)):
    knight.face.set(f, down=down, e=e)
sounds = [("board/music/team", 1, .30), ("board/fx/bubble", 1, .5, GUST), ("board/fx/wind", GUST - 12, .7), ("board/fx/freeze", GUST + 4, .9), ("board/05c_0", C["carry"] - 27, 1.0),
          ("board/05d_0", C["door"] + 44, 1.0), ("board/fx/shrink", SHRINK - 3, .6), ("board/fx/lock", 420, .8), ("fx/gate", TURN - 4, .8), ("board/fx/lid", TURN, .5), ("fx/thaw", THAW, .8), ("board/fx/bubble", THAW + 26, .5)]
steps(sounds, WALK, C["carry"], C["door"], 1.75, .68, "fx/step", .8)
steps(sounds, WALK, C["carry"], C["door"], 2.3, .68, "fx/step", .5)
sounds += [("fx/step", C["lock"] + n, .18) for n in (42, 50, 58, 66)]
jumps(cam, cam.data, knight.rig, dad.rig, wind.rig, warm, lamp, place["key"], place["torch"], place["torch"].data, place["fans"][0], place["fans"][1])
render(out, C["stop"], sounds, want)
