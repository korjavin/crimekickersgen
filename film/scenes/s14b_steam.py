"""Scene 14e: blender -b --python scenes/s14b_steam.py -- <out dir> [half] [first-last | frame frame ...]
Pho-boman boils over, the steam blinds the robots and Windman too; Primm takes his hand and leads him through it."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s14b_extras import WALK, ahead, begin, fuss, speed, walker
from s14a_army import Army
from s12a_extras import R, STAGE, Quaternion, Vector, X, Yt, Zt, away, between, look, pick, put, stance, where
import fx, hands, kit, motion
from heroes import phoboman, primm, rtv02, windman
from scene import ease, jumps, key, lerp, render, shot, steps

out, want, place = begin(sys.argv)
C = dict(boil=1, robot=40, lost=74, lead=124, stop=188)
SAY = 28                                                                    # "blinds Windman" falls on his picture, "friends" on the last
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
knight, wind, blob, robot, army = primm.build(), windman.build(), phoboman.build(), rtv02.build(), Army(8)
spin = windman.hold(wind)
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
steam = fx.Steam(.62, 2.0, life=34, count=30, spread=.55, seed=3, name="boil")
jets = [fx.Steam(.50, 1.7, life=26, count=12, spread=.30, seed=5 + s, name=f"jet{s}") for s in (0, 1)]
low = fx.Cloud((0, 4.75, STAGE + .02), (3.9, .30, .16), .62, 44, 2, "low")
back = fx.Cloud((0, 7.35, STAGE + .35), (3.9, .35, .75), 1.05, 50, 4, "back")
high = fx.Cloud((0, 8.9, 2.3), (4.2, .5, .7), 1.25, 34, 6, "high")
wisp = fx.Cloud((0, 5.9, 1.4), (1.25, .12, .22), .42, 13, 8, "wisp")

SPEED = .80                                                                 # Primm walks with care for the one behind him
V, V2 = speed(knight), speed(wind)
GAP = .98
TURN = R(82)                                                                # both walk to the right of the picture, a little towards us


def pair(f):
    """Primm and Windman walking hand in hand: spots, seconds of each, the point where the hands meet."""
    t = (f - C["lead"]) / 24 * SPEED + .3
    way, side = ahead(TURN), Vector((-ahead(TURN).y, ahead(TURN).x, 0))
    k = Vector((-1.55, 5.62, STAGE)) + way * walker(knight, t)[2]
    w = Vector((-1.55, 5.62, STAGE)) - way * GAP - side * .26 + way * walker(wind, t * V / V2 + .5)[2] - way * walker(wind, .5)[2]
    return k, w, t, t * V / V2 + .5, (k + w) / 2 + side * .0 + way * .02 + Vector((0, 0, .99 + .015 * math.sin(f * .3)))


def clasp(h, f, a, r, W, side, at, forward):
    """One of the two joined hands: pointing `forward` in the room, palm to the other's palm."""
    n = Vector((-forward.y, forward.x, 0)).normalized()
    out_ = n * (.022 if side == "R" else -.022)
    I = W.inverted().to_3x3()
    s = 1 if side == "L" else -1
    hands.shape(h, side, fist=.55)
    return motion.touch(h, f, a, r, side, W.inverted() @ (at + forward * .075 + out_), 1, I @ (forward + Vector((0, 0, -.12))), (s * .5, .3, -1), palm=I @ -out_)


def blob_at(f):
    now, n = cut(f), f - C[cut(f)]
    a, r = motion.idle(blob, f, f / 24), Vector((0, 0, -.05))
    press = ease(f, 6, 16) * (1 - ease(f, 18, 23)) if now == "boil" else 0        # breathes in, then lets go
    go = ease(f, 18, 23) if now == "boil" else 1
    buzz = .014 * math.sin(f * 2.3) * go
    r.z -= .06 * press
    a["spine"], a["chest"], a["head"] = X(.16 * press - .10 * go), X(.14 * press - .14 * go) @ Yt(buzz), X(.12 * press - .10 * go) @ Yt(-buzz)
    a = stance(blob, a, r, {"L": (.10, 0, 0), "R": (-.10, 0, 0)})
    z = blob.joints["arm.L"][0][2]
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(blob, k, fist=1 - go, open=.9 * go)
        a = motion.touch(blob, f, a, r, k, (s * (.40 + .24 * go), -.30, z - .12 + .30 * go + buzz * 2), 1, (s * (.05 + .5 * go), -.5, .9), (s, .3, -.6), palm=(0, -1, 0))
    return a, r


def bot_at(f, W):
    """Blind: it feels about with both arms, its stripe runs from side to side."""
    n = f - C["robot"]
    a, r = dict(robot.hang), Vector((.03 * math.sin(n * .16), 0, .01 * math.sin(f * .4)))
    hit = math.exp(-(n - 21) * .22) * math.sin((n - 21) * .8) * (n >= 21)
    a["spine"], a["chest"] = X(.06) @ Yt(.10 * hit), Zt(.32 * math.sin(n * .15 + .4)) @ X(.05) @ Yt(.10 * hit)
    for s, k in ((1, "L"), (-1, "R")):
        rtv02.grip(robot, k, -.9)
        a = motion.touch(robot, f, a, r, k, (s * (.52 + .14 * math.sin(n * .19 + s)), -.62 + .08 * math.sin(n * .27 + 2 * s), 1.50 + .16 * math.sin(n * .21 + 1.4 * s)), 1, (s * .15, -1, .25), (s, .4, -.5))
    a["head"] = Zt(.55 * math.sin(n * .17)) @ X(.05)
    return a, r


def reaching(i):
    """Arms stretched into the white."""
    def much(a, r):
        for s, k in ((1, "L"), (-1, "R")):
            up = 1.05 + .30 * math.sin(now_f * .12 + i * 2 + s)
            for b in ("arm.", "fore.", "hand."):
                q = a[b + k]
                a[b + k] = X(-up * (1.0 if b != "arm." else .8)) @ (q if isinstance(q, Quaternion) else army.master.hang[b + k])
        return a
    return much


HERE = Vector((.50, 5.62, STAGE))
BOT, W_LOST, K_LOST = Vector((-.95, 6.10, STAGE)), Vector((-2.18, 5.45, STAGE)), Vector((-1.30, 5.50, STAGE))
TAKE = C["lost"] + 26
for f in frames:
    now, n = cut(f), f - C[cut(f)]
    now_f = f
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    fuss(place, f)
    # Pho-boman
    if now in ("boil", "lead"):
        a, r = blob_at(f)
        M = blob.pose(f, a, r)
        spot, turn = (HERE, -.10) if now == "boil" else (Vector((1.75, 6.75, STAGE)), -.45)
        put(blob, f, spot, turn)
        W = where(spot, turn)
        head = W @ M["head"] @ blob.rest["head"].inverted()
        J = blob.joints["head"]
        top = head @ Vector((0, 0, J[1][2] + .05))
        steam.at(f, .15 + 1.0 * ease(f, 18, 24) if now == "boil" else .9, top)
        for s, j in zip((1, -1), jets):
            j.at(f, ease(f, 18, 24), head @ Vector((s * .26, -.02, (J[0][2] + J[1][2]) / 2)), (s, -.25, .15))
    else:
        away(blob, f)
        steam.at(f, 0, HERE + Vector((0, 0, 1.8)))
        for j in jets:
            j.at(f, 0, HERE)
    # robots
    if now == "robot":
        a, r = bot_at(f, None)
        robot.pose(f, a, r)
        put(robot, f, BOT, -.12)
    else:
        away(robot, f)
    plan = {"boil": [((x, y, 0), 0, n / 24 * (1 - .5 * ease(f, 20, 36)) + x) for x, y in ((-1.1, 9.6), (1.9, 9.5), (.45, 11.4), (-2.6, 11.2), (3.2, 11.6))],
            "robot": [((-.02, 8.45, 0), R(8), .3), ((-2.3, 8.7, 0), -.3, .9), ((.9, 10.6, 0), .5, .2), ((-3.2, 10.3, 0), -.8, .7)],
            "lost": [((-3.6, 8.6, 0), .6, .4), ((-.6, 9.0, 0), -.5, .8), ((-2.3, 10.4, 0), .2, 0)],
            "lead": [((-3.1, 8.5, 0), 1.0, .4), ((-.9, 8.7, 0), -.9, .8), ((.75, 8.45, 0), .3, 0), ((3.2, 8.6, 0), -.7, .3), ((-2.0, 10.4, 0), 2.2, .3), ((.0, 10.6, 0), -2.0, .6), ((2.2, 10.5, 0), .9, .1), ((4.6, 10.8, 0), -.2, .9)]}[now]
    for i in range(len(army)):
        if i >= len(plan):
            army.away(i, f)
            continue
        start, turn, late = plan[i]
        if now == "boil":
            army.walk(i, f, start, turn, max(late - start[0], 0) + .3, reaching(i))
        else:                                                               # on the spot, turning about
            aims = reaching(i)(dict(army.master.hang), None)
            aims["chest"] = Zt(.35 * math.sin(f * .10 + 2 * i)) @ X(.10)
            shove = .22 * ease(f, C["robot"] + 14, C["robot"] + 22) if now == "robot" and i == 0 else 0
            army.pose(i, f, aims, Vector((0, 0, 0)), Vector(start) + Vector((.07 * math.sin(f * .09 + i) - shove, 0, 0)), turn + .30 * math.sin(f * .07 + 1.7 * i))
    # Windman and Primm
    if now == "lost":
        got = ease(f, TAKE - 12, TAKE)
        meet = between(f, [(C["lost"], (-1.86, 5.02, STAGE + 1.12)), (TAKE - 3, (-1.70, 5.12, STAGE + 1.02))], 14)
        feel = (1 - got) * Vector((.10 * math.sin(n * .30), .05 * math.sin(n * .47), .09 * math.sin(n * .37 + 1)))
        W = where(W_LOST, .10)
        a, r = motion.idle(wind, f, f / 24), Vector((.02 * math.sin(n * .2), 0, -.05))
        start = math.exp(-(f - TAKE) * .25) * (f >= TAKE)
        a["spine"], a["chest"] = X(.08), X(.05 - .10 * start) @ Zt(.14 * math.sin(n * .17) * (1 - got))
        a = windman.carry(wind, a)
        a = stance(wind, a, r, {"L": (.10, -.10, 0), "R": (-.10, .12, 0)})
        fwd = Vector((.42, -.9, 0)).normalized()
        if f < TAKE - 2:
            hands.shape(wind, "L", open=.9)
            a = motion.touch(wind, f, a, r, "L", W.inverted() @ (meet + feel), 1, W.inverted().to_3x3() @ (fwd + Vector((0, 0, .25))), (.8, .3, -.8), palm=(0, -.4, -1))
        else:
            a = clasp(wind, f, a, r, W, "L", meet, fwd)
        a = look(wind, a, r, W, between(f, [(1, (-2.9, 3.0, 2.1)), (C["lost"] + 11, (-1.0, 3.4, 1.5)), (TAKE + 3, (-1.1, 5.2, 2.25))], 9), 1, 1.0, .25, .10 * math.sin(n * .2) * (1 - got))
        wind.pose(f, a, r)
        put(wind, f, W_LOST, .10)
        come = 1 - ease(f, C["lost"] + 4, TAKE - 5)
        ks = K_LOST + Vector((.75 * come, .10 * come, 0))
        W = where(ks, -.20)
        a, r = walker(knight, 1.0 * (1 - come))[:2] if come > 0 else (motion.idle(knight, f, f / 24), Vector())
        if come <= 0:
            r = Vector((0, 0, -.03))
            a = stance(knight, a, r, {"L": (.06, 0, 0), "R": (-.06, 0, 0)})
        a = primm.clear(knight, a)
        a["chest"] = X(.06)
        hands.shape(knight, "L", relax=0)
        back_ = Vector((-.75, -.65, 0)).normalized()
        b = clasp(knight, f, a, r, W, "R", meet + Vector((.03, 0, 0)), back_)
        a = motion.mix(knight, (a, r), (b, r), got)[0]
        a = look(knight, a, r, W, between(f, [(1, meet), (TAKE + 4, W_LOST + Vector((0, 0, 1.6)))], 8), 1, 1.0, .25)
        knight.pose(f, a, r)
        put(knight, f, ks, -.20)
    elif now == "lead":
        ks, ws, tk, tw, meet = pair(f)
        way = ahead(TURN)
        W = where(ks, TURN)
        a, r, _ = walker(knight, tk)
        a = primm.clear(knight, a)
        a["chest"] = Zt(-.30) @ X(.04)
        a = clasp(knight, f, a, r, W, "R", meet, -way)
        turn_back = ease(n, 14, 22) * (1 - ease(n, 40, 50))
        hands.shape(knight, "L", open=.5)
        a = motion.touch(knight, f, a, r, "L", (.30, -.62, 1.22), .8, (.1, -1, .25), (1, .3, -.5), palm=(0, -.3, -1))
        a = look(knight, a, r, W, Vector(lerp(ks + way * 4 + Vector((0, 0, 1.5)), ws + Vector((.1, -.55, 1.55)), turn_back)), 1, 1.25, .30)
        knight.pose(f, a, r)
        put(knight, f, ks, TURN)
        W = where(ws, TURN)
        a, r, _ = walker(wind, tw)
        a["spine"], a["chest"] = X(-.05), Zt(-.24) @ X(-.04)                # leans back a little: he cannot see the floor
        a = windman.carry(wind, a)
        a = clasp(wind, f, a, r, W, "L", meet, way)
        a = look(wind, a, r, W, ks + Vector((.6, -1.2, 1.9)), 1, .7, .1, .06 * math.sin(n * .2))
        wind.pose(f, a, r)
        put(wind, f, ws, TURN)
    else:
        away(wind, f), away(knight, f)
    key(spin, f, rotation_euler=(0, R(6 * f), 0))                           # it only idles
    # clouds
    roll = ease(f, 20, 40) if now == "boil" else 1
    x = {"boil": .5, "robot": -.95, "lost": -1.7, "lead": 0}[now]
    low.at(f, .95 * roll, (0, 4.75, STAGE + .02)), back.at(f, roll, (0, 7.6, STAGE + .20)), high.at(f, roll, (0, 9.4, 2.35))
    wisp.at(f, {"boil": 0, "robot": 1, "lost": .8, "lead": 0}[now], (x + (-.2 + .5 * u if now == "robot" else .1), 5.72 if now == "robot" else 6.5, 2.62 if now == "robot" else 1.75))
    cx = pair(f)[4].x if now == "lead" else 0
    see = {"boil": lambda: (lerp((.10, 2.75, 1.45), (.22, 2.35, 1.50), u), lerp((.50, 5.6, 1.80), (.50, 5.6, 1.92), u), 30),
           "robot": lambda: (lerp((-1.45, 2.85, 2.15), (-1.40, 2.65, 2.12), u), (-.88, 6.1, 2.02), 32),
           "lost": lambda: (lerp((-1.60, 2.70, 1.75), (-1.62, 2.95, 1.75), u), (-1.72, 5.5, 1.78), 34),
           "lead": lambda: ((cx * .75 - .10, 1.45, 1.55), (cx + .12, 5.5, 1.52), 31)}[now]()
    shot(cam, f, *see)
    key(sun, f, rotation_euler=Vector((-.42, .72, -.75)).to_track_quat("-Z", "Y").to_euler())
for a, b in ((C["lost"], C["lead"] - 1), (C["lead"], C["stop"])):
    if frames[-1] >= a and frames[0] <= b:
        primm.coat(knight, max(a, frames[0]), min(b, frames[-1]))
blob.face.set(1, angry=.5), blob.face.set(18, angry=1)
for f, v in ((1, dict(o=0, down=.6, up=0)), (C["lost"], dict(o=.35, up=.6, down=0)), (TAKE - 1, dict(o=.35, up=.6)), (TAKE + 3, dict(o=.6, up=1)), (TAKE + 14, dict(o=0, up=.5)), (C["lead"] + 10, dict(up=.3, a=0)), (C["lead"] + 30, dict(up=.4))):
    wind.face.set(f, **v)
knight.face.set(1, down=.3), knight.face.set(C["lead"] + 20, down=0, up=.3)
for f in (TAKE + 12, C["lead"] + 16, C["lead"] + 44):
    motion.blink(knight.face, f)
rtv02.scan(robot, 1, glow=1, spot=0)
for i, x in enumerate((0, -1, 1, -1, 1, -.6, .8)):
    rtv02.scan(robot, C["robot"] + 5 * i, glow=1 if i % 3 != 2 else .35, spot=x)
jumps(cam, cam.data, sun, *(h.rig for h in (knight, wind, blob, robot)), *(o for m in army.men for o in m.values()))
sounds = [("board/music/fight", 1, .30), ("board/fx/steam", 17, .8, 80), ("board/fx/steam", 78, .30, C["stop"]), ("fx/heavy", 8, .35), ("fx/heavy", 22, .35), ("fx/heavy", C["robot"] + 4, .40), ("fx/heavy", C["robot"] + 24, .35), ("board/fx/clang", C["robot"] + 21, .22, C["robot"] + 40),
          ("board/fx/slap", TAKE - 1, .15), ("board/14e_0", SAY, 1.1)]
steps(sounds, WALK, C["lead"], C["stop"], 1.5, SPEED, "fx/step", .6)
render(out, C["stop"], sounds, want)
