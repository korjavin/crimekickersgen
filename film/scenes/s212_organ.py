"""Film two, scene 12, the organ: blender -b --python scenes/s212_organ.py -- <out dir> <note|boil|play|spark> [half] [first-last | frame frame ...]
note (212a, 212b): the boss whistles one note, Windman blows it into the one free pipe and it is loud; the others are frozen; Pho-boman could melt them, but his steam would blind Windman.
boil (212c-212e): tiny Tiebi flies up to the microphone on a column of air; "Boil."; steam, the ice cracks and runs, Windman sees nothing.
play (212f, 212fb): Primm guides his wrist, the boss whistles at his ear; then all pipes play the whole tune, each ring on its note. No music here: the tune must be heard.
spark (212fa, 212g): the rings shake the microphone, a blue spark, Tiebi pulls the switch; below the gate falls and the robots march in."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import boss, phoboman, primm, tiebi, windman
from mathutils import Quaternion, Vector
from organ_air import Gust, Notes, Rings, Star, brows, hub, lips, waves, whistled
from s07_people import X, Zt, between, look, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import cutter, parse, put, reach, span, stand, to
import tune

out, part, half, want = parse(sys.argv, ("note", "boil", "play", "spark"))
C = {"note": dict(duo=1, wide=87, soup=187, stop=309), "boil": dict(lift=1, top=79, boil=125, melt=191, stop=317),
     "play": dict(guide=1, grand=217, stop=409), "spark": dict(mic=1, gate=93, stop=197)}[part]
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build("dented")
P = place["pipes"]
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, 20, 1.4), (0, 30, 1), 30)
wind = lad = dad = pho = chief = army = None
if part != "spark":
    lad, dad, wind, pho, chief = primm.build(), tiebi.build() if part != "play" else None, windman.build(), phoboman.build(), boss.build()
    spin = windman.hold(wind)
    moods(wind.face, 5)
else:
    dad = tiebi.build()
    from s14a_army import Army
    from sets import rooftop
    army = Army(12, .3)
heroes = [h for h in (lad, dad, wind, pho, chief) if h]
for h in (lad, dad):
    if h:
        moods(h.face)
rings, notes = Rings(40), Notes()
gust = Gust(6, .030)
star = Star() if part == "spark" else None
FREE = 7                                                                   # the one pipe without ice
at_pipe = lambda i: P[i]["mouth"]
MIC = Vector((-.95, 34.33, 7.91))

# ---------- when things happen ----------
if part == "note":
    SAYS, WHIST, BLOW, ONE, MELT = 6, 63, 82, C["wide"] + 40, C["soup"] + 6
elif part == "boil":
    FIRST, SHRINK, UP, BOIL, STEAMS = 4, 8, 24, C["boil"] + 34, C["melt"] + 2
elif part == "play":
    LEFT, NARR, TUNE = 16, 82, C["grand"] + 10
    word = lambda w: LEFT + round(next(a for (c, a, _), i in zip(talk("212f_0"), range(99)) if "".join(l[0] for l in talk("212f_0"))[i:].startswith(w)) * 24)
    NOW, HIGH = word("Now"), word("Up")
    PIPE = {67: 7, 72: 6, 74: 5, 76: 4, 77: 3, 79: 2}                      # the longer the pipe, the lower the note
    SONG, t = [], 0.0
    for midi, long in tune.NOTES:
        a, t = t, t + long * tune.KINDS["organ"][5]
        SONG.append((TUNE + round(a * 24), TUNE + round(t * 24) - 2, PIPE[midi]))
else:
    REACH, SPARK, PULL, FALL = 6, 26, 46, 14


# ---------- people ----------
def aimed(h, f, spot, turn, tip, way, amount=1.0, aim=None, lean=0.0, much=1.0, left=None):
    """Windman with the fan: fingertips of the right hand at `tip` (his own space), blowing `way` (room)."""
    Wd, now_ = where(spot, turn), cut(f)
    a, r = stand(h, f, Wd, aim or Wd @ Vector((0, -3, 1.6)), lean, 3, much)
    a = windman.carry(h, a, .85 if now_ != "melt" else .25)
    q = Wd.to_3x3()
    a = reach(h, f, a, r, Wd, "R", Wd @ Vector(tip), amount, way, q @ Vector((1, 0, 0)), pole=(-.7, .3, -.7))
    if left:
        p, w, palm, m = left
        a = motion.touch(h, f, a, r, "L", p, m, w, (.8, .3, -.6), palm=palm)
    return a, r, Vector(spot), turn


GUIDE = Vector((2.45, 28.35, 0))                                           # where he plays


def target(f):
    """Where the fan points while they play."""
    if cut(f) == "guide":
        m = [at_pipe(i) for i in range(8)]
        return between(f, [(1, m[7]), (LEFT + 2, m[6] + Vector((0, .35, -.1))), (HIGH, m[5] + Vector((0, 0, .9))), (NARR + 22, m[6]), (NARR + 62, m[4]), (NARR + 100, m[5])], 11)
    return between(f, [(1, at_pipe(7))] + [(a - 5, at_pipe(i)) for a, _, i in SONG], 6)


def people(h, f):
    now, n = cut(f), f - C[cut(f)]
    sway = math.sin(f * .05)
    if part == "note":
        m = at_pipe(FREE)
        spot = Vector((3.43, 27.10, 0))
        if now in ("duo", "wide"):
            if h is wind:
                turn = to(spot, m)
                side = between(f, [(1, (2.8, 26.0, 1.75)), (SAYS + 26, m + Vector((-.1, -.7, -.3))), (ONE - 6, at_pipe(4) + Vector((0, 0, .4)))], 12)
                up = ease(f, SAYS + 28, SAYS + 46) * (1 - ease(f, ONE - 8, ONE + 10) * .5)
                return aimed(h, f, spot, turn, (.05, -.50, 1.22), (m - spot - Vector((0, 0, 1.55))).normalized(), up, side, .03)
            if h is chief:
                p = Vector((2.70, 27.42, 0))
                turn = to(p, (3.6, 26.6))
                Wd = where(p, turn)
                nod = math.exp(-abs(f - WHIST - 5) * .2) * .10
                a, r = stand(h, f, Wd, between(f, [(1, (3.43, 27.0, 1.65)), (BLOW - 2, P[FREE]["top"] - Vector((0, 0, 1.6)))], 9), .07 + nod, 1)
                return a, r, p, turn
            p, aim = {lad: (Vector((1.55, 28.6, 0)), 0), dad: (Vector((.75, 27.2, 0)), 1), pho: (Vector((1.75, 26.7, 0)), 2)}[h]
            if now == "duo":
                return None
            turn = to(p, (4.4, 25.6))
            a, r = stand(h, f, where(p, turn), between(f, [(1, m), (C["wide"] + 5 + 3 * aim, P[FREE]["top"] + Vector((0, 0, .3))), (ONE + 4 + 3 * aim, at_pipe(4) + Vector((0, 0, 1)))], 9), -.02, 4 + aim)
            return a, r, p, turn
        if h is pho:                                                       # looks at his soup, then sadly at Windman
            p = Vector((2.12, 26.75, 0))
            turn = to(p, (1.75, 24.2))
            Wd = where(p, turn)
            a, r = stand(h, f, Wd, between(f, [(1, (3.3, 25.6, 2.0)), (MELT + 20, (2.6, 24.6, 1.5)), (MELT + 52, (1.8, 25.2, .9)), (MELT + 72, (2.75, 25.2, 1.45))], 10), .03, 5)
            up = ease(f, MELT - 4, MELT + 8)
            for sd, k in ((1, "L"), (-1, "R")):                            # open hands: what can one do
                hands.shape(h, k, open=.7)
                a = motion.touch(h, f, a, r, k, (sd * .46, -.40, .98 + .012 * sway), up * (1 - .85 * ease(f, MELT + 44, MELT + 60)), (sd * .5, -.85, .25), (sd, .3, -.7), palm=(0, 0, 1))
            return a, r, p, turn
        if h is wind:
            turn = to(spot, (2.2, 25.2))
            Wd = where(spot, turn)
            a, r = stand(h, f, Wd, between(f, [(1, (2.2, 26.6, 1.5)), (MELT + 92, (2.6, 24.6, 1.9))], 10), .02, 3)
            return windman.carry(h, a, .8), r, spot, turn
        if h is chief:
            p = Vector((2.95, 28.35, 0))
            turn = to(p, (2.2, 25.8))
            a, r = stand(h, f, where(p, turn), (2.2, 26.6, 1.5), .02, 1)
            return a, r, p, turn
        return None
    if part == "boil":
        spot = Vector((1.35, 27.4, 0))
        if h is wind:
            if now == "top":
                return None
            if now == "lift":
                turn = to(spot, (.1, 25.6))
                aim = between(f, [(1, (.35, 26.7, 1.3)), (UP, dad_way(min(f + 3, UP + 16)))], 9)
                rise = ease(f, UP - 10, UP + 14)
                w = Vector((-.55, -.25, .15)).lerp(Vector((-.45, .1, 1)), rise)
                return aimed(h, f, spot, turn, (-.22, -.50, 1.05 + .45 * rise), w, ease(f, FIRST, FIRST + 14), aim, -.04 * rise)
            if now == "boil":
                turn = to(spot, (1.6, 25.4))
                Wd = where(spot, turn)
                a, r = stand(h, f, Wd, between(f, [(1, (.9, 25.2, 1.9)), (C["boil"] + 10, (2.3, 26.1, 1.5))], 12), .0, 3)
                return windman.carry(h, a, .75 - .6 * ease(f, C["boil"] + 4, C["boil"] + 26)), r, spot, turn
            turn = to(spot, (1.5, 25.2))                                    # sees nothing: arms half raised, the head searches
            up = ease(f, STEAMS + 34, STEAMS + 56)
            aim = between(f, [(1, (2.8, 26.8, 1.5)), (STEAMS + 40, (.2, 25.0, 1.9)), (STEAMS + 74, (2.6, 24.6, 1.8)), (STEAMS + 104, (1.0, 24.6, 1.7))], 16)
            hands.shape(h, "L", open=.9 * up)
            return aimed(h, f, spot, turn, (-.42, -.36, 1.12 + .02 * sway), (-.25, -.85, .35), .85 * up, aim, .03, 1, ((.40 + .05 * sway, -.44, 1.20 + .03 * math.sin(f * .11)), (.25, -.9, .4), (0, -.2, -1), up))
        if h is dad:
            return None if now not in ("lift", "top") else tiny(f)
        if h is pho:
            if now == "top":
                return None
            p = Vector((2.55, 26.95, 0)) if now == "lift" else Vector((2.32, 27.1, 0)) if now == "boil" else Vector((3.05, 26.75, 0))
            turn = to(p, (2.0, 25.0) if now != "melt" else (2.0, 24.2))
            aim = {"lift": lambda: dad_way(f), "boil": lambda: between(f, [(1, (1.5, 27.2, 1.6)), (BOIL + 16, (1.9, 25, 1.3))], 9), "melt": lambda: (2.3, 24.0, 1.5)}[now]()
            push = ease(f, STEAMS - 2, STEAMS + 12) if now == "melt" else 0
            a, r = stand(h, f, where(p, turn), aim, -.05 * push, 5)
            if push:                                                       # fists, his whole belly shakes
                a["chest"] = a["chest"] @ X(.02 * math.sin(f * 2.1))
                for sd, k in ((1, "L"), (-1, "R")):
                    hands.shape(h, k, fist=1)
                    a = motion.touch(h, f, a, r, k, (sd * .47, -.24, .98 + .01 * math.sin(f * 1.9 + sd)), push, (-sd * .35, -.8, .5), (sd, .5, -.4), palm=(-sd * .6, 0, .7))
            return a, r, p, turn
        if h is lad:
            if now in ("top", "melt"):
                return None
            p = Vector((.55, 28.35, 0)) if now == "boil" else Vector((2.15, 28.6, 0))
            turn = to(p, (1.2, 25.4))
            a, r = stand(h, f, where(p, turn), dad_way(f) if now == "lift" else between(f, [(1, (1.35, 27.2, 1.65)), (BOIL + 6, (2.4, 27.1, 1.4))], 9), 0, 4)
            return a, r, p, turn
        if now != "lift":
            return None
        p = Vector((-.85, 28.5, 0))
        turn = to(p, (.6, 26.0))
        a, r = stand(h, f, where(p, turn), dad_way(f), 0, 1)
        return a, r, p, turn
    if part == "play":
        d = target(f) - GUIDE
        flat = Vector((d.x, d.y, 0)).normalized()
        turn = to(GUIDE, GUIDE + Vector((.72, -.60, 0)).lerp(flat, .35))
        left_ = Vector((-math.sin(turn + math.pi / 2), math.cos(turn + math.pi / 2), 0)) * -1    # his left hand side in the room
        ahead = Vector((math.sin(turn), -math.cos(turn), 0))
        base = to(GUIDE, GUIDE + Vector((.72, -.60, 0)))
        fwd = Vector((math.sin(base), -math.cos(base), 0))
        side = Vector((math.cos(base), math.sin(base), 0))
        rel = where(GUIDE, turn).inverted().to_3x3() @ d.normalized()
        tip = Vector((.17 + .04 * rel.x, -.52, 1.08 + rel.z * .24) if cut(f) == "guide" else (.06 + .10 * rel.x, -.52, 1.12 + rel.z * .42))
        if h is wind:
            aim = GUIDE + ahead * 2 + left_ * .1 + Vector((0, 0, 1.95 + .1 * sway))      # the face stays straight ahead: he listens
            hands.shape(h, "L", open=.7)
            return aimed(h, f, GUIDE, turn, tip, d - Vector((0, 0, 1.9)), 1, aim, .02, .8, ((.34, -.40, 1.10 + .015 * sway), (.1, -.95, .3), (-.2, 0, -1), .9))
        if h is lad:
            p = GUIDE - side * .52 + fwd * .20
            t2 = to(p, p + fwd * 1.5 + side * .2)
            Wd = where(p, t2)
            a, r = stand(h, f, Wd, between(f, [(1, at_pipe(6)), (LEFT + 24, wrist["at"]), (NARR + 4, at_pipe(5)), (NARR + 50, wrist["at"]), (NARR + 78, at_pipe(4))], 9), .10, 4)
            hands.shape(h, "L", hold=1)
            a = reach(h, f, a, r, Wd, "L", wrist["at"] + wrist["over"], 1, wrist["way"], wrist["palm"], pole=(.5, .5, -1))
            return a, r, p, t2
        if h is chief:
            p = GUIDE + side * .74 - fwd * .20 if now == "guide" else GUIDE - fwd * .72 + side * .1
            ear = GUIDE + Vector((0, 0, 1.66))
            t2 = to(p, GUIDE + fwd * .5)
            nod = .03 * math.sin(f * .45)
            a, r = stand(h, f, where(p, t2), ear + fwd * .10, .12 + nod, 1)
            return a, r, p, t2
        p = Vector((.95, 27.7, 0))                                         # Pho-boman still steams behind them
        turn = to(p, (3.0, 27.0))
        a, r = stand(h, f, where(p, turn), (3.4, 28, 2.0), 0, 5)
        return a, r, p, turn
    return tiny(f)


SMALL_, FOOT = .24, Vector((.30, 26.55, 0))                                 # mouse-small; where Tiebi stands before


def dad_way(f):
    """His way on the column of air: from the floor in front of the fan up toward the aerial."""
    u = ease(f, UP, UP + 58) ** 1.25
    p = FOOT.lerp(Vector((.55, 30.6, 6.2)), u)
    p.z = .55 * ease(f, SHRINK + 4, UP + 4) + 6.2 * u
    return p + Vector((.30 * math.sin(u * 9) * min(1, 6 * u), 0, 0))


def tiny(f):
    now, n = cut(f), f - C[cut(f)]
    if now == "lift":
        size = 1 - (1 - SMALL_) * ease(f, SHRINK, SHRINK + 14)
        p = dad_way(f)
        turn = to(FOOT, (1.0, 25.0)) + 2.4 * ease(f, UP + 8, UP + 50)
        a, r = stand(dad, f, where(p, turn, size), p + Vector((.4, -2, .4)), 0, 2)
        fly = ease(f, SHRINK + 6, UP + 6)
    elif now == "top":
        u = ease(n, -8, 30)
        p = Vector((.05, 32.5, 5.3)).lerp(Vector((.12, 33.75, 7.75)), u)
        p = p.lerp(Vector((.22, 34.05, warehouse.PLAT)), ease(n, 26, 38))
        turn, size = .5, SMALL_
        a, r = stand(dad, f, where(p, turn, size), (1.0, 32, 7.2), 0, 2)
        fly = 1 - ease(n, 32, 40)
    else:                                                                  # hangs on the switch and pulls it down
        g, tilt = grip(f)
        p, turn, size = g + Vector((0, -.05, -.37 * SMALL_ / .18)), .72, SMALL_
        Wd = where(p, turn, size)
        a = motion.idle(dad, f, f / 24)
        effort = ease(f, PULL - 14, PULL)
        kick = math.sin(f * .7) * (1 - .4 * effort)
        a = look(dad, a, Vector(), Wd, between(f, [(1, MIC + Vector((0, 0, .3))), (PULL - 3, cam_mic)], 6), .9, 1.2, .1)
        for sd, k in ((1, "L"), (-1, "R")):
            a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .12, -.45 * effort - .22 * sd * kick, -1), (sd * .05, .25 + .55 * effort + .2 * sd * kick, -1), (0, -.7, -.7)
            hands.shape(dad, k, hold=1)
            a = reach(dad, f, a, Vector(), Wd, k, g + Vector((sd * .010, .0, .025)), 1, Vector((0, .25, 1)), (0, 1, 0), pole=(sd, .1, .1))
        return a, Vector(), p, turn, size
    for sd, k in ((1, "L"), (-1, "R")):                                    # arms wide, legs kick
        kick = math.sin(f * .6 + sd)
        for b, v in (("arm.", (sd, -.15, .25 + .2 * kick)), ("fore.", (sd, -.2, .45 + .2 * kick)), ("hand.", (sd, -.2, .4)), ("thigh.", (sd * .25, -.35 + .3 * kick * sd, -1)), ("shin.", (sd * .1, .5, -1)), ("foot.", (0, -.6, -.8))):
            rest = a.get(b + k, Quaternion())
            J = dad.joints[b + k]
            q = rest if isinstance(rest, Quaternion) else (Vector(J[1]) - Vector(J[0])).rotation_difference(Vector(rest))
            a[b + k] = q.slerp((Vector(J[1]) - Vector(J[0])).rotation_difference(Vector(v)), fly)
        hands.shape(dad, k, open=fly * .8)
    return a, r, p, turn, size


cam_mic = Vector((1.35, 32.30, 7.50))


def grip(f):
    """(place of the grip, turn of the lever)."""
    tilt = warehouse.LEVER[0] + (warehouse.LEVER[1] - warehouse.LEVER[0]) * ease(f, PULL, PULL + 9) ** 1.5 + .025 * math.sin(f * .5) * (f < PULL)
    return place["lever"].location + .64 * Vector((math.sin(tilt), 0, math.cos(tilt))), tilt


# ---------- steam, water, ice ----------
fx._puffs.__defaults__ = ("#b9c8e6", "#7284b4")                             # steam at night: not whiter than the faces
if part == "boil":
    jet, mist = fx.Steam(.85, 3.4, life=40, count=24, spread=.34, seed=2, name="jet"), fx.Steam(.30, 1.2, life=26, count=12, spread=.3, seed=6, name="jet low")
    clouds = [fx.Cloud(c, z, p, n, i, f"cloud {i}") for i, (c, z, p, n) in enumerate((((3.2, 30.8, 1.4), (1.3, 2.4, 1.4), .72, 80), ((-.6, 29.4, .8), (2.2, 1.0, 1.1), .68, 72), ((.2, 25.9, .1), (2.2, .4, .34), .45, 40), ((3.6, 25.0, .1), (1.2, .5, .36), .45, 26)))]
if part == "play":
    clouds = [fx.Cloud(c, z, p, n, i, f"cloud {i}") for i, (c, z, p, n) in enumerate((((1.0, 31.6, .8), (3.2, 1.3, 1.15), .72, 90), ((-1.2, 28.4, .4), (1.4, 1.8, .7), .66, 56), ((2.3, 26.9, .05), (1.9, .5, .32), .45, 34), ((-1.2, 24.2, .15), (1.6, 1.6, .4), .6, 42)))]
    breath = fx.Steam(.6, 2.6, life=44, count=14, spread=.4, seed=2, name="helmet")
if part in ("boil", "play"):
    runs = []
    for i in range(0, 7):
        top = P[i]["top"]
        for j in range(3):
            x, y = top.x - .30 - .05 * j, top.y - .22 + .2 * j
            runs.append([Vector((x, y + .02 * math.sin(k * 1.3 + j), top.z - .1 - (top.z - 1.55) * k / 14)) for k in range(15)])
            if j < 2:                                                      # and off the edge of the shelf
                runs.append([Vector((4.10, y + .3, 1.42 - 1.4 * k / 8)) for k in range(9)])
    water = fx.Wind(runs, width=.045, speed=.9, long=.5, seed=3, color="#a7c8ff", halo="#4f86d8", name="water")
if part == "boil":
    lump = kit.toon("fx.lump", kit.hexc("#cfe2ff"), kit.hexc("#7fa2dd"))
    lumps = [kit.box(f"fx.lump {i}", (-.09 - .02 * (i % 3), .09), (-.08, .10 + .02 * (i % 2)), (-.13, .13 + .03 * (i % 4)), lump, .012) for i in range(18)]
    for o in lumps:
        o.visible_shadow = False


def melted(f, i):
    if i == FREE or part in ("play", "spark"):
        return 1
    return 0 if part == "note" or cut(f) != "melt" else ease(f, STEAMS + 22 + 7 * (6 - i), STEAMS + 66 + 7 * (6 - i))


def lumps_fall(f):
    for j, o in enumerate(lumps):
        i = 6 - j % 7
        t = (f - STEAMS - 26 - 7 * (6 - i) - 13 * (j // 7)) / 24
        on = cut(f) == "melt" and t > 0 and t < 1.6
        key(o, f, hide_render=not on)
        for c in o.children:
            key(c, f, hide_render=not on)
        if on:
            m = P[i]["mouth"]
            z = m.z + .5 + .5 * (j % 3) - 4.9 * t * t
            hop = 0
            if z < .1:                                                     # one small hop on the floor
                t0 = math.sqrt((m.z + .4 + .5 * (j % 3)) / 4.9)
                hop = max(0, 1.3 * (t - t0) - 4.9 * (t - t0) ** 2)
                z = .1 + hop
            key(o, f, location=(m.x - .15 - .45 * t, m.y + .1 * (j % 3 - 1), z), rotation_euler=(j + 3 * t, j * 2 + 2.4 * t, j))

if part == "spark":
    dust = [fx.Burst((x, 34.2, .15), "dust", (x * .2, -.7, .8), count=12, size=.8, speed=2.4, seconds=1.4, seed=i) for i, x in enumerate((-1.8, 0, 1.8))]
    body = rooftop.light_robot("far robot", .14)
    far = []
    for i in range(24):                                                    # those behind only bob; nobody sees their feet
        o = body.copy()
        bpy.context.collection.objects.link(o)
        o["glow"] = 1.0
        far.append((o, ((i % 6 - 2.5) * 1.5 + .3 * (i // 6 % 2), 46.0 + 2.1 * (i // 6), i % 2 * 1.57)))
    body.hide_render = True


# ---------- the loop ----------
def spinning(f):
    """How fast the fan turns at frame f."""
    if part == "note":
        return .12 + 1.0 * ease(f, BLOW - 12, BLOW) * (1 - ease(f, ONE - 14, ONE + 6))
    if part == "boil":
        return .12 + 1.0 * ease(f, SHRINK, SHRINK + 10) * (1 - ease(f, C["boil"], C["boil"] + 12))
    return .15 + 1.0 * max(ease(f, NOW - 8, NOW) * (1 - ease(f, NOW + 34, NOW + 46)), ease(f, C["grand"] - 34, C["grand"] - 20))


def pipe_path(i, bend=.0, low=0):
    """The way of a ring: out of the pipe, up, and over to the microphone."""
    a, up = P[i]["top"], Vector((-.35, 0, 1))
    c, b = a + up * (2.2 - low), Vector((.6 - low * .5, 32.6, 9.2 - low)).lerp(a + up * 4.6, 1 - bend)
    return lambda w: a * (1 - w) ** 2 + c * 2 * w * (1 - w) + b * w * w


angle, was = 0.0, 0
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    if part != "spark":
        angle, was = angle + sum(spinning(g) for g in range(was + 1, f + 1)), f
        key(spin, f, rotation_euler=(0, -angle, 0))
    M, wrist = {}, {}
    for h in ([wind] if wind else []) + [h for h in heroes if h is not wind]:              # Windman first: Primm holds his wrist
        got = people(h, f) if part != "spark" or now == "mic" else None
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        M[h] = put(h, f, *got)
        if h is wind and part == "play":
            B, Wd = M[h]
            arm, hand = Wd @ B["fore.R"].to_translation(), Wd @ B["hand.R"].to_translation()
            way = (hand - arm).normalized()
            out_ = Vector((0, 0, 1)).cross(way).normalized() * -1            # to his right, where Primm stands
            wrist = dict(at=arm.lerp(hand, .72), way=(way * .75 + Vector((0, 0, .15)) - out_ * .55).normalized(), palm=(-out_ * .8 - Vector((0, 0, .5))).normalized(), over=out_ * .035 + Vector((0, 0, .05)) + way * .075 - out_ * .06)
    # ---------- the camera ----------
    drift = Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07)))
    if part == "note":
        eye, aim, lens = {"duo": lambda: (lerp((3.55, 23.2, 1.55), (3.55, 23.45, 1.57), u), lerp((3.50, 27.0, 1.74), (3.62, 27.0, 1.84), u), 38),
                          "wide": lambda: (lerp((-.6, 20.6, 1.25), (-.45, 20.9, 1.30), u), (2.05, 32, 4.75), 20),
                          "soup": lambda: (lerp((.95, 23.7, 1.52), (1.05, 23.95, 1.52), u), (2.72, 26.9, 1.50), 33)}[now]()
    elif part == "boil":
        eye, aim, lens = {"lift": lambda: (lerp((.45, 22.6, 1.25), (.40, 22.9, 1.20), u), Vector((.80, 27.4, 1.45)).lerp(Vector((.45, 31, 4.9)), ease(f, UP + 8, UP + 46)), 26),
                          "top": lambda: (lerp((1.30, 31.5, 7.45), (1.22, 31.7, 7.42), u), (-.12, 34.3, 7.38), 23),
                          "boil": lambda: (lerp((1.30, 24.75, 1.55), (1.32, 25.0, 1.56), u), (1.72, 27.4, 1.53), 36),
                          "melt": lambda: (lerp((.55, 22.6, 1.35), (.75, 22.9, 1.40), u), (2.45, 28, 1.95), 25)}[now]()
    elif part == "play":
        eye, aim, lens = {"guide": lambda: (lerp((3.42, 24.55, 1.72), (3.28, 25.05, 1.74), u), lerp((3.02, 28.2, 1.72), (2.92, 28.2, 1.72), u), 39),
                          "grand": lambda: (lerp((-1.35, 19.2, 1.7), (-1.55, 17.9, 3.9), kit.smoothstep(u)), lerp((2.0, 31, 3.9), (1.75, 31, 4.9), kit.smoothstep(u)), 21)}[now]()
    else:
        eye, aim, lens = {"mic": lambda: (cam_mic.lerp(Vector((1.35, 32.45, 7.45)), u), lerp((-.05, 34.33, 7.72), (.25, 34.33, 7.78), ease(f, PULL - 14, PULL + 8)), 22),
                          "gate": lambda: (lerp((.75, 25.3, 1.15), (.72, 24.9, 1.2), u), (.0, 36, 4.45), 20)}[now]()
    if part == "spark" and now == "mic":                                   # close to tiny Tiebi while he pulls, then back to the spark
        near = ease(f, SPARK + 4, PULL - 4) * (1 - ease(f, PULL + 13, PULL + 27))
        hold = grip(f)[0]
        eye, aim, lens = Vector(eye).lerp(Vector((hold.x + .25, hold.y - 1.15, place["lever"].location.z + 1.0)), near), Vector(aim).lerp(hold + Vector((0, 0, -.12)), near), lens + 8 * near
    eye = tuple(Vector(eye) + drift)
    shot(cam, f, eye, aim, lens)
    place["light"](f, eye, aim)
    fallen = now == "gate"
    place["state"](f, "fallen" if fallen else "dented")
    blow = 0 if fallen else max(math.exp(-(f - b) * .5) for b in range(-40, f + 1, 40))      # the gate jumps under every blow
    place["dent"](f, .45 if fallen else .85 + .15 * blow)
    place["glow"](f, 0 if fallen else .75 + .25 * blow)
    for i in range(8):
        place["melt"](f, i, melted(f, i))
    # ---------- the air ----------
    air, sung = [], []
    if wind and wind in M:
        tip, blows = hub(wind, spin, *M[wind])
    if part == "note":
        air = waves(f, BLOW + 2, BLOW + 34, pipe_path(FREE, .95, 1), .42, 1.5, .06, 58, 6)
        gust.at(f, ease(f, BLOW - 5, BLOW + 1) * (1 - ease(f, BLOW + 32, BLOW + 42)), tip, blows, at_pipe(FREE) + Vector((.10, 0, 0)), .07, 2.4)
        if chief in M:
            sung = whistled(f, (WHIST, WHIST + 7), *lips(chief, *M[chief]), size=.11)
    elif part == "boil":
        if now == "lift":
            gust.at(f, ease(f, SHRINK, SHRINK + 8), tip, blows, dad_way(f) + Vector((0, 0, .25)), .26, 1.5, .35)
        elif now == "top":
            at = M[dad][1].translation
            gust.at(f, 1 - ease(n, 28, 38), (.6, 31.2, 2.0), (-.05, .3, 1), at + Vector((0, 0, .02)), .12, 1.5, .5)
        else:
            gust.at(f, 0)
        hot = 1 if now == "melt" else 0
        crown = Vector((2.5, 26.9, 1.6))                                   # he is not posed while the camera is up on the platform
        if pho in M:
            B, Wd = M[pho]
            crown = Wd @ B["head"] @ Vector((0, (Vector(pho.joints["head"][1]) - Vector(pho.joints["head"][0])).length, 0))
        push = ease(f, STEAMS, STEAMS + 14) * hot
        jet.at(f, push, crown, (-.05, .12, 1)), mist.at(f, .25 * (now in ("lift", "boil")) + push, crown, (.0, .0, 1))
        for i, c in enumerate(clouds):
            c.at(f, hot * ease(f, STEAMS + 16 + 9 * i, STEAMS + 78 + 9 * i))
        water.at(f, hot * ease(f, STEAMS + 34, STEAMS + 74))
        lumps_fall(f)
    elif part == "play":
        for c in clouds:
            c.at(f, 1)
        water.at(f, .8)
        breath.at(f, .7, M[pho][1] @ M[pho][0]["head"].to_translation() + Vector((0, 0, .5)))
        if now == "guide":
            gust.at(f, ease(f, NOW - 3, NOW + 2) * (1 - ease(f, NOW + 32, NOW + 42)), tip, blows, at_pipe(6), .08, 2.4)
            air = waves(f, NOW + 2, NOW + 30, pipe_path(6), .36, 1.2, .045, 40, 5)
            sung = whistled(f, (3, 9, NARR + 8, NARR + 15, NARR + 22, NARR + 52, NARR + 59, NARR + 96, NARR + 103), lips(chief, *M[chief], .10)[0], Vector((.8, -.1, .7)), size=.075, far=.42)
        else:
            on = next((x for x in SONG[::-1] if f >= x[0] - 2), None)
            gust.at(f, 1 if on else 0, tip, blows, at_pipe(on[2]) if on else tip, .16, 2.6)
            for k, (a, b, i) in enumerate(SONG):
                air += waves(f, a, max(b, a + 10), pipe_path(i, .85), .42, 2.1, .085, 58, 7)
            for i in range(8):                                             # on the last long note the whole wall answers
                if i != SONG[-1][2]:
                    air += waves(f, SONG[-1][0] + 4 + 2 * i, SONG[-1][0] + 32, pipe_path(i, .85), .40, 1.8, .065, 52, 13)
            air = sorted(air, key=lambda x: -x[3])[:40]
    elif now == "mic":
        from_ = Vector((-2.2, 31.4, 6.2))
        air = waves(f, -30, 60, lambda w: from_.lerp(MIC + Vector((.1, -.1, .1)), w), .85, .50, .026, 40, 9)
        shake = ease(f, REACH, REACH + 14) * (1 - .5 * ease(f, PULL + 10, PULL + 30))
        key(place["mic"], f, rotation_euler=(.035 * shake * math.sin(f * 2.3), .055 * shake * math.sin(f * 2.9), 0))
        tip_ = place["mic"].location + Vector((.055 * shake * math.sin(f * 2.9) * .6, 0, .70))
        size = .24 * ease(f, SPARK, SPARK + 8) * (1 + .35 * math.exp(-max(f - SPARK - 6, 0) * .25)) + .14 * ease(f, PULL + 8, PULL + 14)
        star.at(f, tip_, size, eye)
        key(place["lever"], f, rotation_euler=(0, grip(f)[1], 0))
    else:
        key(place["lever"], f, rotation_euler=(0, warehouse.LEVER[1], 0)), key(place["mic"], f, rotation_euler=(0, 0, 0))
        climb = ease(n, 34, 100)                                           # the spark climbs from the microphone up the aerial
        star.at(f, (MIC + Vector((0, 0, .72))).lerp(Vector((0, 35.0, 10.1)), climb), .52, eye)
        drop = min(1, max(0, (n - 1) / FALL)) ** 2.2                        # the leaves come down
        for l, at_, turn_ in zip(place["leaves"], ((-1.1, 35.5, .02), (4.02, 35.45, .10)), ((1.50, .0, .08), (.17, 0, -1.02))):
            bounce = .05 * math.exp(-max(0, n - FALL) * .3) * math.sin(max(0, n - FALL) * .9)
            key(l, f, location=Vector((math.copysign(warehouse.GATE[0] / 2, at_[0]), 35.98, 0)).lerp(Vector(at_), drop), rotation_euler=Vector(turn_) * drop - Vector((bounce, 0, 0)))
        for d_ in dust:
            d_.at(f, min(1, max(0, (n - FALL + 2) / 34)), cam)
        for i in range(len(army)):
            col, row = i % 3, i // 3
            army.walk(i, f, (( -1.25, .15, 1.55)[col] + .12 * (row % 2), 38.7 + 1.9 * row + (.35 if col != 1 else 0), 0), (.06, 0, -.05)[col], 1.0 + n / 24 + .31 * col + .17 * row)
        for o, (x, y, k) in far:
            key(o, f, location=(x, y - 1.1 * n / 24, .03 * abs(math.sin(n * .36 + k))), rotation_euler=(0, .025 * math.sin(n * .36 + k), 0), hide_render=False)
    if part == "spark":
        if now == "mic":
            for i in range(len(army)):
                for o in army.men[i].values():
                    key(o, f, location=(0, 0, -60))
        gust.at(f, 0)
    rings.at(f, air), notes.at(f, sung, eye)

# ---------- cloth, faces, voices ----------
bounds = [*C.values()]
if lad:
    if want and "-" not in want[0]:
        for f in frames:
            primm.coat(lad, f, f)
    else:
        for name, a, b in zip(C, bounds, bounds[1:]):                      # once per shot
            a, b = max(a, frames[0]), min(b - 1, frames[-1])
            if a <= b and name in ("wide", "lift", "boil", "guide", "grand"):
                primm.coat(lad, a, b)
for h in (dad, lad, wind):
    if h:
        h.face.set(1, laugh=0, smile=0, sad=0)
if pho:
    pho.face.set(1, calm=1)
if chief:                                                                  # the salesman's smile stays away; lips are pointed while he whistles
    chief.face.set(1, cold=1, scared=0, o=0)
    brows(chief.face, 1, .35, .1)
S = "board/"
if part == "note":
    motion.speak(wind.face, talk("212a_0"), SAYS), motion.speak(wind.face, talk("212a_1"), ONE), motion.speak(pho.face, talk("212b_0"), MELT)
    for f, v in ((WHIST - 5, 0), (WHIST, 1), (WHIST + 14, 1), (WHIST + 20, 0)):
        chief.face.set(f, o=v)
    for f, v in ((C["wide"] + 4, 0), (C["wide"] + 10, .9), (ONE, .9), (ONE + 14, 0)):
        dad.face.set(f, smile=v), lad.face.set(f, smile=v), wind.face.set(f, smile=v * .7 * (f < ONE))
    pho.face.set(C["soup"], happy=0, sad=0), pho.face.set(MELT + 40, sad=0), pho.face.set(MELT + 52, sad=1)
    blinks = {chief: (30, 100, 150, 220, 280), dad: (110, 160), lad: (118, 150), pho: (C["soup"] + 30, C["soup"] + 96)}
    boiled = C["stop"] + 124                                               # the held breath before the steam in the next part: the music ends there
    sounds = [("board/music/two_choice", 1, .28, boiled), ("fx/hall", 1, .5), ("board/212a_0", SAYS, 1.0), ("board/fx/tune_cut", WHIST, .5, WHIST + 1), ("board/fx/wind", BLOW - 6, .35, BLOW + 30), ("board/fx/tune_note", BLOW + 2, .9), ("board/212a_1", ONE, 1.0),
              ("board/fx/gate", C["soup"] - 4, .14, C["soup"] + 40), ("board/212b_0", MELT, 1.0)]
elif part == "boil":
    motion.speak(wind.face, talk("212c_0"), FIRST), motion.speak(wind.face, talk("212d_0"), BOIL)
    dad.face.set(1, scared=0), dad.face.set(SHRINK + 10, scared=.7), dad.face.set(C["top"] + 24, scared=.7), dad.face.set(C["top"] + 36, scared=0)
    pho.face.set(C["boil"], sad=1, angry=0), pho.face.set(BOIL + 8, sad=1), pho.face.set(BOIL + 18, sad=0, angry=0), pho.face.set(STEAMS - 2, angry=0), pho.face.set(STEAMS + 6, angry=1)
    wind.face.set(STEAMS + 40, up=0), wind.face.set(STEAMS + 50, up=1)
    blinks = {lad: (C["boil"] + 20,), chief: (30,), pho: (C["boil"] + 24,)}
    sounds = [("fx/hall", 1, .5), ("board/212c_0", FIRST, 1.0), ("board/fx/shrink", SHRINK, .4), ("board/fx/wind", UP - 6, .5, C["top"] + 40), ("board/212d_0", BOIL, 1.0), ("board/fx/gate", C["boil"] + 2, .12, C["boil"] + 30),
              ("board/fx/steam", C["melt"], .7), ("board/fx/steam", C["melt"] + 56, .45), ("board/fx/melt", C["melt"] + 24, .8)]
elif part == "play":
    motion.speak(lad.face, talk("212f_0"), LEFT)
    for a, b in ((1, 14), (NARR + 6, NARR + 30), (NARR + 50, NARR + 66), (NARR + 94, C["grand"])):
        for f, v in ((a, 0), (a + 3, 1), (b - 4, 1), (b, 0)):
            chief.face.set(f, o=v)
    chief.face.set(C["grand"] + 1, o=1)
    blinks = {lad: (12, 70, 120, 176), chief: (40, 100, 160)}
    sounds = [("fx/hall", 1, .5), ("board/fx/steam", 1, .22), ("board/fx/melt", 1, .25), ("board/fx/tune_cut", 3, .30, 8), ("board/212f_0", LEFT, 1.0), ("board/fx/tune_note", NOW + 2, .45), ("board/212f_1", NARR, 1.0), ("board/fx/melt", NARR + 20, .16),
              ("board/fx/tune_cut", NARR + 100, .10), ("board/fx/tune_organ", TUNE, .95)]
else:
    motion.speak(dad.face, talk("212fa_0"), PULL - 4)
    dad.face.set(1, scared=.3), dad.face.set(PULL - 10, scared=.3), dad.face.set(PULL - 6, scared=0)
    blinks = {dad: (18, 70)}
    g = C["gate"]
    sounds = [("fx/hall", 1, .5), ("board/fx/wind", 1, .25), ("board/fx/spark", SPARK, .7), ("board/212fa_0", PULL - 4, 1.0), ("fx/key", PULL + 8, .7), ("board/fx/gatefall", g, .9), ("board/fx/army", g + 16, .7), *[("fx/heavy", g + 20 + 13 * i, .4) for i in range(6)]]
for h, at in blinks.items():
    for f in at:
        motion.blink(h.face, f)
moved = [cam, cam.data, place["key"], *place["rims"], *(h.rig for h in heroes)]
jumps(*moved, *([spin] if wind else []), *([o for man in army.men for o in man.values()] + [o for o, _ in far] if army else []))
render(out, C["stop"] - 1, sounds, want)
