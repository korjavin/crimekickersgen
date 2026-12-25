"""Film two, scene 8, the boss and the sticker: blender -b --python scenes/s208_boss.py -- <out dir> <box|robot> [half] [first-last | frame frame ...]
box (208a-208c): the boss sits in the box; Windman puts the sticker on its edge; the boss is out, promises everything, his breath shakes.
robot (208d-208f): "Box. Empty." The boss pats Windman's back; the robot finds the sticker, puts him into the box and pushes it between the steel.
The box stands at O with its front to -Y. In `robot` the friends look to -Y, over the box, at the robot; then Windman turns to look for the boss, his back to the robot."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import boss, phoboman, primm, rtv02, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Yt, Zt, between, look, moods, pin, where
from s09_common import WALK, brace, cutter, parse, put, show, span
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse

out, part, half, want = parse(sys.argv, ("box", "robot"))
BOX = part == "box"
C = dict(sits=1, slap=127, out=251, stop=407) if BOX else dict(empty=1, pat=97, finds=193, takes=331, steel=447, stop=577)
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
sun = place["key"]
O = Vector((0, -14, 0))
W, D, H = warehouse.BIG
box = warehouse.transport("transport", O)
lad, dad, wind, pho, chief = primm.build(), tiebi.build(), windman.build(), phoboman.build(), boss.build()
robot = None if BOX else rtv02.build()
heroes = [h for h in (lad, dad, wind, pho, chief, robot) if h]
moods(dad.face), moods(lad.face), moods(wind.face, 5)
windman.hold(wind)
to = lambda a, b: math.atan2(b[0] - a[0], a[1] - b[1])                    # turn of a rig at a that looks at b
talk = lambda name: motion_letters("board/" + name)
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)


def motion_letters(name):
    import json
    return json.loads((FILM / "sound" / (name + ".json")).read_text())["letters"]


def reach(h, f, a, r, Wd, k, p, much=1.0, way=(0, 0, -1), palm=None, pole=(0, .5, -1)):
    """motion.touch with point, way and palm given in the room."""
    q = Wd.inverted()
    turn = q.to_3x3()
    return motion.touch(h, f, a, r, k, q @ Vector(p), much, turn @ Vector(way), pole, palm=turn @ Vector(palm) if palm else None)


def stand(h, f, Wd, aim, lean=0.0, seed=0.0, much=1.0):
    """Standing with weight and breath; bends forward by `lean` with the feet where they are."""
    a, r = motion.idle(h, f, f / 24 + seed), Vector((.012 * math.sin(f * .045 + seed), .22 * lean, -.10 * lean))
    a["spine"], a["chest"] = X(.75 * lean), X(1.0 * lean + .010 * math.sin(f * .07 + seed))
    a = {**a, **motion.planted(h, r)}
    return look(h, a, r, Wd, aim, much, 1.2, .25), r


def knees(h, f, a, r, much=1.0):
    """Hands on the thighs: a man who looks down into a box."""
    for sd, k in ((1, "L"), (-1, "R")):
        if h is wind and k == "R":                                         # holds the fan
            continue
        t = Vector(h.joints["shin." + k][0])
        a = motion.touch(h, f, a, r, k, t + Vector((sd * .02, -.16, .10)), much, (-sd * .2, -.35, -1), (sd, .5, -.2), palm=(0, 1, -.1))
    return a


if BOX:
    chest_tag = things.stick(chief, "T-04", width=.27, z=1.46)
    soup = things.bowl()
    MOUTH = Vector((.04, -12.68, 1.66))                                    # his breath: a jagged thread, as in the kitchen
    curl = [[MOUTH + Vector((-.30 * v, -.42 * v, .10 * v + .05 * i * v + (.040 if j % 2 else -.040) * min(1, 5 * v))) for j, v in enumerate([x / 16 for x in range(17)])] for i in (-1, 0, 1)]
    breath = fx.Wind(curl, width=.012, speed=.8, long=.8, seed=4, name="breath")
else:
    back_tag = things.stick(wind, "T-04", back=True)
    things.muffs(robot)
    rtv02.crisp(robot, sun)
tag = things.sticker("T-04")
kit.clean_light()

# ---------- when things happen ----------
if BOX:
    HI, NAME = C["sits"] + 20, C["sits"] + 78
    PEEL, NOT, STICK = C["slap"], C["slap"] + 18, C["slap"] + 46
    PROMISE, SHAKES = C["out"] + 14, C["out"] + 96
    COMES = SHAKES + 38                                                    # heavy steps behind us: they all turn
    THERE = (.3, -20, 1.75)
else:
    EMPTY = C["empty"] + 34
    PAT, GOOD, HUSH = C["pat"] + 20, C["pat"] + 34, C["pat"] + 58
    SEES, ITEM = C["finds"] + 34, C["finds"] + 48
    GRAB, LIFT = C["finds"] + 96, C["finds"] + 104                         # hands on him; up he goes
    LINE, SHUT = C["takes"] + 14, C["takes"] + 66
    NARR = C["steel"] + 70
    THUMPS = [C["steel"] + n for n in (84, 92, 118)]


# ---------- shots a to c ----------
def boss_sits(f):
    """On something low in the box: knees at his ears, the bowl between them."""
    J = chief.joints
    a, r = motion.idle(chief, f, f / 24), Vector((0, .16, .74 - J["thigh.L"][0][2]))
    Wd = where(O, 0)
    a["spine"], a["chest"] = X(.02), X(.02 + .012 * math.sin(f * .09))
    for sd, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .62, -.62, .55), (sd * .06, .05, -1), (sd * .2, -1, -.2)
        hands.shape(chief, k, hold=.8)
    if cut(f) == "sits":
        aim = between(f, [(1, (-.2, -18, 1.5)), (HI - 6, (-1.3, -14.6, 1.6)), (NAME + 34, (-1.0, -15.2, 1.4))], 9)
    else:
        aim = between(f, [(1, (-1.1, -15.0, 1.4)), (STICK - 2, (-.4, -14.7, .9)), (STICK + 16, (-1.1, -15.0, 1.5))], 7)
    a = look(chief, a, r, Wd, aim, .9, 1.0, .15)
    cup = O + Vector((0, -.36, 1.06 + .006 * math.sin(f * .2)))
    for sd, k in ((1, "L"), (-1, "R")):
        a = reach(chief, f, a, r, Wd, k, cup + Vector((sd * .055, -.03, .030)), 1, (-sd * .55, -.8, .1), (-sd, 0, .35), pole=(sd * .8, .2, -.8))
    pin(soup, f, cup, (0, -1, 0))
    return a, r, O, 0


FLAP = Vector((0, -D / 2 - .10, .80))                                      # the front flap hangs down, the sticker goes on it
OPEN = (1.13, .95, .95, .95)


def box_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    face = O + Vector((0, 0, 1.45))
    if h is chief:
        if now != "out":
            return boss_sits(f)
        spot, turn = Vector((.24, -12.60, 0)), to((.24, -12.60), (-.50, -12.70))
        Wd = where(spot, turn)
        aim = between(f, [(1, (-.6, -12.7, 1.6)), (PROMISE + 26, (1.4, -13.4, 1.5)), (PROMISE + 44, (-.6, -12.7, 1.6)), (SHAKES + 4, (-1.6, -13.4, 1.6)), (COMES + 5, THERE)], 8)
        a, r = stand(chief, f, Wd, aim, .05, 1)
        grab = Vector((-.13, -12.78, 1.10 + .045 * math.sin(n * .85) * (1 - ease(n, 58, 74))))
        hands.shape(chief, "R", hold=.9), hands.shape(chief, "L", open=.3)
        a = reach(chief, f, a, r, Wd, "R", grab + Vector((-.09, .02, 0)), 1, (-1, -.12, -.05), (0, -1, 0), pole=(-.5, .5, -1))
        a = reach(chief, f, a, r, Wd, "L", grab + Vector((-.06, -.06, .06)), ease(n, 6, 20), (-.9, .35, -.10), (0, .35, -1), pole=(.9, .3, -.6))
        return a, r, spot, turn
    if h is dad:
        if now == "out":
            spot, turn = Vector((-.50, -12.70, 0)), to((-.50, -12.70), (.24, -12.60))
            Wd = where(spot, turn)
            a, r = stand(dad, f, Wd, between(f, [(1, (.4, -12.6, 1.65)), (SHAKES + 12, (-1.6, -13.4, 1.6)), (COMES + 3, THERE)], 8), .03, 2)
            grab = Vector((-.13, -12.78, 1.10 + .045 * math.sin(n * .85) * (1 - ease(n, 58, 74))))
            hands.shape(dad, "R", hold=.9)
            a = reach(dad, f, a, r, Wd, "R", grab + Vector((.09, -.02, 0)), 1, (1, .12, -.05), (0, 1, 0), pole=(-.5, .5, -1))
            return a, r, spot, turn
        spot = Vector((-1.62, -14.35, 0))
        turn = to(spot, O)
        Wd = where(spot, turn)
        lean = .42 * (1 - .8 * ease(f, NAME - 6, NAME + 8))                 # he straightens up to say his name
        a, r = stand(dad, f, Wd, face if now == "sits" else between(f, [(1, face), (PEEL + 8, O + Vector((-.3, -.6, .9)))], 8), lean, 2)
        return knees(dad, f, a, r, 1 - ease(f, NAME - 8, NAME + 6) if now == "sits" else 0), r, spot, turn
    if h is wind:
        if now == "out":                                                   # behind them; only he hears the breath
            spot = Vector((-1.62, -13.10, 0))
            turn = to(spot, (-.4, -15.2))
            Wd = where(spot, turn)
            a, r = stand(wind, f, Wd, between(f, [(1, (-1.8, -16, 1.5)), (SHAKES - 12, (.24, -12.60, 1.7)), (COMES, THERE)], 5), 0, 3)
            return windman.carry(wind, a), r, spot, turn
        if now == "slap":
            spot = Vector((-.80, -15.10, 0))
            turn = to(spot, O + Vector((.1, 0, 0)))
            Wd = where(spot, turn)
            goal = O + FLAP + Vector((-.40, 0, .08))
            a, r = stand(wind, f, Wd, between(f, [(1, face - Vector((0, 0, .2))), (PEEL + 10, goal), (NOT + 4, face), (STICK - 8, goal), (STICK + 14, face)], 7), .20 + .38 * ease(f, STICK - 14, STICK - 2) * (1 - ease(f, STICK + 6, STICK + 20)), 3)
            a = windman.carry(wind, a, .25)
            hands.shape(wind, "L", hold=.8 * (1 - ease(f, STICK - 4, STICK)), open=.55 * ease(f, STICK - 4, STICK))
            hit = .05 * math.exp(-max(f - STICK, 0) * .4) * (f >= STICK)
            p = lerp((-.10, -14.75, 1.42), (-.30, -15.02, 1.36), ease(f, PEEL, PEEL + 12))
            p = Vector(lerp(p, tuple(goal + Vector((.02, -.035 - hit * .2, .0))), ease(f, STICK - 9, STICK) ** 1.5))
            a = reach(wind, f, a, r, Wd, "L", p, 1 - .8 * ease(f, STICK + 22, STICK + 40), Vector((.9, .55, -.1)).lerp(Vector((.95, .25, -.15)), ease(f, STICK - 9, STICK)), (0, 1, 0), pole=(.6, .3, -1))
            return a, r, spot, turn
        spot = Vector((-.98, -12.95, 0))
        turn = to(spot, O)
        a, r = stand(wind, f, where(spot, turn), face, .34, 3)
        return knees(wind, f, windman.carry(wind, a, .8), r), r, spot, turn
    if h is lad:
        spot = Vector((1.02, -12.75, 0)) if now != "out" else Vector((1.15, -12.1, 0))
        aim = face if now != "out" else between(f, [(1, (0, -12.6, 1.5)), (SHAKES + 14, (-1.6, -13.4, 1.6)), (COMES + 4, THERE)], 8)
        turn = to(spot, O if now != "out" else (-.4, -13.6))
        a, r = stand(lad, f, where(spot, turn), aim, .38 if now != "out" else 0, 4)
        return knees(lad, f, a, r) if now != "out" else a, r, spot, turn
    spot = Vector((1.58, -13.72, 0)) if now != "out" else Vector((1.62, -13.0, 0))
    aim = face if now != "out" else between(f, [(1, (0, -12.6, 1.5)), (SHAKES + 18, (-1.6, -13.4, 1.6)), (COMES + 7, THERE)], 8)
    turn = to(spot, O if now != "out" else (-.2, -13.8))
    a, r = stand(pho, f, where(spot, turn), aim, .14 if now != "out" else 0, 5)
    return a, r, spot, turn


# ---------- shots d to f ----------
BACK = Vector((0, -12.05, 0))                                              # where Windman stands from 208da on


def robot_at(f):
    now, n = cut(f), f - C[cut(f)]
    a, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    if now == "empty":                                                     # bends over the box, looks into it, looks up
        spot, turn = O + Vector((.42, -1.25, 0)), math.pi - .12
        Wd = where(spot, turn)
        bow = ease(n, 6, 20) * (1 - ease(n, 62, 78))
        a["spine"], a["chest"] = X(.10 + .20 * bow), X(.10 + .22 * bow)
        a = look(robot, a, r, Wd, between(f, [(1, O), (C["empty"] + 64, (0, -11.4, 1.5))], 10), 1, 1, 0)
        for sd, k in ((1, "L"), (-1, "R")):                                # taps the empty box
            rtv02.grip(robot, k, -.4)
            a = reach(robot, f, a, r, Wd, k, O + Vector((.30 - sd * .30, -D / 2 - .03, H + .03)), bow, (0, .8, -.6), None, pole=(sd, .3, -.5))
        return a, r, spot, turn
    if now == "finds":                                                     # comes round the box, sees the orange on his back
        near = ease(f, SEES + 24, GRAB - 4)
        spot = Vector((-.80, -13.75, 0)).lerp(Vector((-.26, -12.98, 0)), near)
        if 0 < near < 1:
            g, gr = GAIT.at(1.2 + near * 1.1)
            a.update({k: v for k, v in g.items() if k[:4] in ("thig", "shin", "foot")})
            r.z += gr.z
        turn = to(spot, BACK)
        Wd = where(spot, turn)
        goal = BACK + Vector((0, -.25, 1.31))
        up = ease(f, SEES + 6, SEES + 26)
        a["spine"], a["chest"] = X(.10 * up), X(.12 * up)
        a = look(robot, a, r, Wd, between(f, [(1, (1.4, -13.6, 1.2)), (SEES - 14, goal)], 10), 1, 1.3, 0)
        for sd, k in ((1, "L"), (-1, "R")):
            rtv02.grip(robot, k, -.8 * up)
            a = motion.touch(robot, f, a, r, k, (sd * .42, -.86, 1.42 + .05 * math.sin(n * .2 + sd)), up, (-sd * .1, -1, .12), (sd, .4, -.6))
            hold = ease(f, GRAB - 14, GRAB)
            if hold:
                side = Wd.to_3x3() @ Vector((sd, 0, 0))                        # to the robot's left and right of him
                a = reach(robot, f, a, r, Wd, k, BACK + side * .37 + Vector((0, .06, 1.12 + rise(f))), hold, (-sd * .12, -1, .05), None, pole=(sd, .4, -.6))
        return a, r, spot, turn
    if now == "takes":                                                     # behind the box: presses him down, folds the flaps
        spot, turn = O + Vector((0, 1.22, 0)), 0
        Wd = where(spot, turn)
        push = ease(n, 0, 22)
        a["spine"], a["chest"] = X(.16 + .20 * push), X(.18 + .22 * push)
        r.y -= .10 * push
        r.z -= .04 * push
        a.update(motion.planted(robot, r))
        a = look(robot, a, r, Wd, O + Vector((0, 0, .9)), 1, 1, 0)
        for sd, k in ((1, "L"), (-1, "R")):
            rtv02.grip(robot, k, -.5)
            e = 3.95 * OPEN[1] * flap_open(f)[1]                            # palms behind the back flap, over it goes
            flap = Vector((sd * .34, D / 2 - .36 * math.cos(e) + .07 * math.sin(e), H + .36 * math.sin(e) + .07 * math.cos(e)))
            hold = Vector((sd * .24, .10, 1.62 - .42 * push)).lerp(flap, ease(n, 24, 34))
            a = reach(robot, f, a, r, Wd, k, O + hold, 1, (-sd * .1, -.8, -.45), None, pole=(sd, .3, .1))
        return a, r, spot, turn
    slide = pushed(f)                                                      # pushes the box along -Y, turns and goes
    lean = 1 - ease(n, STOP - 2, STOP + 10)
    turn = -math.pi / 2 * ease(n, STOP + 12, STOP + 30)
    spot = place["gap"] + Vector((0, slide + D / 2 + .98, 0))
    if n < STOP + 24:
        a, r = GAIT.at(T0 + min(n, STOP) / 24 * PACE)
        r = Vector((r.x * .5, 0, r.z))
        a, r = motion.mix(robot, (a, r), (dict(robot.hang), Vector()), ease(n, STOP - 6, STOP + 6))
    else:
        t = T0 + (n - STOP - 24) / 24
        a, r = GAIT.at(t)
        spot += Vector((GAIT.at(t)[1].y - GAIT.at(T0)[1].y, 0, 0))
        r = Vector((r.x * .5, 0, r.z))
        a, r = motion.mix(robot, (dict(robot.hang), Vector()), (a, r), ease(n, STOP + 24, STOP + 32))
    if lean:
        a["spine"], a["chest"], a["head"] = X(.20 * lean), X(.20 * lean), X(.12 * lean)
    Wd = where(spot, turn)
    for sd, k in ((1, "L"), (-1, "R")):
        rtv02.grip(robot, k, -.7 * lean)
        if lean:
            a = reach(robot, f, a, r, Wd, k, place["gap"] + Vector((sd * .40, slide + D / 2 + .05, .92)), lean, (0, -.75, .65), None, pole=(sd, .4, -.6))
    return a, r, spot, turn


def flap_open(f):
    """front, back, left, right: 1 open, 0 shut. The back one is last, the robot pushes it."""
    n = f - C["takes"]
    return [1 - ease(n, a, b) ** 1.3 for a, b in ((34, 48), (40, SHUT - C["takes"]), (22, 36), (26, 40))]


GAIT = None if BOX else rtv02.Gait(robot, WALK)
T0, PACE, STOP = 1.2, .8, 46                                               # seconds of the recording, how fast it goes while it pushes, frame it stands


def rise(f):
    """How high the robot holds him."""
    return .34 * ease(f, LIFT, LIFT + 18)


def pushed(f):
    """How far the box still is from its place between the beams: as far as its feet still go."""
    n = min(max(f - C["steel"], 0), STOP)
    return GAIT.at(T0 + n / 24 * PACE)[1].y - GAIT.at(T0 + STOP / 24 * PACE)[1].y


def wind_boxed(f):
    """Sits folded in the box; one hand is the last to go."""
    n = f - C["takes"]
    J = wind.joints
    down = ease(n, 0, 24)
    a, r = motion.idle(wind, f, f / 24), Vector((0, .16, .62 - .56 * down - J["thigh.L"][0][2]))
    a["spine"], a["chest"] = X(.12 + .22 * down), X(.10 + .25 * down) @ Yt(.10 * math.sin(n * .6) * (1 - down * .6))
    a["neck"], a["head"] = X(.10 * down), X(.30 * down) @ Zt(.35 * math.sin(n * .35) * (1 - down))
    for sd, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .35, -.75, .62), (sd * .05, .35, -1), (sd * .1, -1, -.2)
        a["arm." + k], a["fore." + k] = (sd * .35, -.55, -.8), (-sd * .25, -1, .1)
        a["hand." + k] = a["fore." + k]
    Wd = where(O, 0)
    gone = ease(f, SHUT - 12, SHUT - 2)
    wave = .06 * math.sin(n * .7) * (1 - gone)
    hands.shape(wind, "L", open=.9 * (1 - gone), fist=.8 * gone)
    a = reach(wind, f, a, r, Wd, "L", O + Vector((.30 + wave, -.20, 1.62 - .30 * down - .75 * gone)), 1, (.15 + wave * 2, -.1, 1), (0, -1, 0), pole=(1, .2, -.3))
    return a, r, O, 0


def rest_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now in ("empty", "pat"):
        if h is chief:
            if now == "empty":
                return None
            spot = BACK + Vector((-.60, .52, 0))                            # beside and behind Windman, face to us
            turn = to(spot, spot + Vector((.62, 1, 0)))
            Wd = where(spot, turn)
            goal = BACK + Vector((-.02, .25, 1.31))
            a, r = stand(chief, f, Wd, between(f, [(1, goal), (GOOD - 8, BACK + Vector((0, .1, 1.7))), (HUSH - 6, (-.15, -9.0, 1.62))], 9), .06, 1)
            hands.shape(chief, "R", open=.35)
            pat = .035 * abs(math.sin((f - PAT) * .5)) * (PAT < f < PAT + 26)
            p = Vector(lerp((-.40, -11.35, 1.12), tuple(goal + Vector((-.02, .035 + pat, -.02))), ease(f, C["pat"] + 4, PAT)))
            a = reach(chief, f, a, r, Wd, "R", p, 1 - .9 * ease(f, HUSH - 8, HUSH + 6), (.9, -.42, .12), (0, -1, 0), pole=(-.3, .6, -1))
            hush = ease(f, HUSH - 6, HUSH + 6)
            hands.shape(chief, "L", point=hush)
            if hush:
                mouth = Vector((.0, chief.joints["head"][0][1] - .145, 1.70))
                a = motion.touch(chief, f, a, r, "L", mouth, hush, (-.12, -.05, 1), (.8, .1, -.8), palm=(-1, .3, 0))
            return a, r, spot, turn
        spot = {wind: BACK, dad: Vector((-1.72, -12.1, 0)), lad: Vector((1.52, -11.90, 0)), pho: Vector((-.90, -11.75, 0))}[h] if now == "empty" else BACK
        if now == "pat" and h is not wind:
            return None
        i = heroes.index(h)
        turn = to(spot, O + Vector((0, -1.2, 0)))
        a, r = stand(h, f, where(spot, turn), O + Vector((0, -1.25, 1.7)), 0, i)
        if now == "empty":
            back = ease(n, 30 + 3 * i, 40 + 3 * i)                          # the voice makes them start
            a["spine"] = X(-.06 * back) @ a["spine"]
        else:
            jolt = .05 * math.exp(-max(f - PAT, 0) * .3) * (f >= PAT)
            a["chest"] = X(jolt) @ a["chest"]
        return windman.carry(wind, a, .85) if h is wind else a, r, spot, turn
    if now == "finds":
        if h is wind:                                                      # has turned round: where is the boss?
            turn = to(BACK, BACK + Vector((.25, 2, 0)))
            Wd = where(BACK, turn)
            a, r = stand(wind, f, Wd, between(f, [(1, (1.6, -9, 1.5)), (C["finds"] + 40, (-.6, -9, 1.5)), (ITEM + 10, (1.4, -12.4, 1.6))], 9), 0, 3)
            up = ease(f, LIFT - 2, LIFT + 6)
            if up:                                                         # his feet leave the floor and kick
                r = r + Vector((0, 0, rise(f)))
                for i, k in enumerate("RL"):
                    kick = math.sin(f * .75 + i * math.pi)
                    leg = dict(zip(("thigh." + k, "shin." + k, "foot." + k), (Vector((0, -.35 - .35 * kick, -1)), Vector((0, .35 + .35 * kick, -1)), Vector((0, -.8, -.6)))))
                    a.update({b: Vector(a[b]).lerp(v, up) if b in a and not isinstance(a[b], Quaternion) else v for b, v in leg.items()})
            return windman.carry(wind, a, .85), r, BACK, turn
        if h is chief:                                                     # on tiptoe into the dark
            t = n / 24
            a, r = WALK.on(chief, 1.0 + t * .62, .1)
            r = Vector((r.x * .5, 0, r.z - .05))
            a["spine"], a["chest"] = X(.16), X(.18)
            y = -12.55 + .62 * t
            spot, turn = Vector((-2.05, y, 0)), math.pi
            hush = 1.0
            hands.shape(chief, "L", point=hush)
            a = look(chief, a, r, where(spot, turn), (2.2, -14.0, 1.6), .9, 1.35, .3)
            a = motion.touch(chief, f, a, r, "L", (.0, chief.joints["head"][0][1] - .20, 1.63), 1, (-.12, -.05, 1), (.8, .1, -.8), palm=(-1, .3, 0))
            return a, r, spot, turn
        return None
    if now == "takes":
        if h is wind:
            return wind_boxed(f) if f < SHUT - 1 else None
        tug = math.sin(n * .42)
        if h is dad:                                                       # on one knee at the robot's leg
            spot, turn = O + Vector((-1.35, 1.00, 0)), to((-1.35, 1.0), (-.25, 1.2))
            Wd = where(spot, turn)
            r = Vector((0, .20 + .05 * tug, -.34))
            a = motion.idle(dad, f, f / 24)
            a.update(motion.planted(dad, r, .06))
            a["spine"], a["chest"] = X(.10 - .10 * tug), X(.12 - .10 * tug)
            a = look(dad, a, r, Wd, O + Vector((0, 1.0, 1.5)), .9, 1.1, .2)
            for sd, k in ((1, "L"), (-1, "R")):
                hands.shape(dad, k, hold=1)
                a = reach(dad, f, a, r, Wd, k, O + Vector((-.44 - .02 * tug, 1.22 + .12 * sd, .62 + .10 * sd)), 1, (1, -.05 * sd, -.05), (0, -sd * .3, -1) if sd > 0 else (0, .4, 1), pole=(sd, .4, -.5))
            return a, r, spot, turn
        if h is lad:                                                       # hangs on its arm
            B, Rw = M[robot]
            arm = (Rw @ B["fore.L"].to_translation()).lerp(Rw @ B["hand.L"].to_translation(), .35)
            spot, turn = O + Vector((.80, .80, 0)), to((.80, .80), (.36, .62))
            Wd = where(spot, turn)
            r = Vector((0, .10 + .05 * tug, -.12))
            a = motion.idle(lad, f, f / 24)
            a.update(motion.planted(lad, r, .05))
            a["spine"], a["chest"] = X(-.12 - .08 * tug), X(-.08 - .06 * tug)
            a = look(lad, a, r, Wd, O + Vector((.1, .8, 1.7)), .9, 1.1, .1)
            for sd, k in ((1, "L"), (-1, "R")):
                hands.shape(lad, k, hold=1)
                a = reach(lad, f, a, r, Wd, k, arm + Vector((-.05, .09 * sd, .11)), 1, (-1, 0, .1), (0, 0, -1), pole=(sd, .3, -.6))
            return a, r, spot, turn
        if h is pho:
            spot, turn = O + Vector((1.85, -.75, 0)), to((1.85, -.75), (0, .2))
            Wd = where(spot, turn)
            a, r = stand(pho, f, Wd, O + Vector((0, .3, 1.2)), .06, 5)
            for sd, k in ((1, "L"), (-1, "R")):
                hands.shape(pho, k, open=.9)
                a = motion.touch(pho, f, a, r, k, (sd * .40, -.42, 1.18 + .10 * math.sin(n * .5 + sd)), 1, (sd * .2, -.5, 1), (sd, .3, -.7), palm=(0, -1, 0))
            return a, r, spot, turn
    return None


# ---------- the loop ----------
if not BOX:
    show(tag, False, 1)
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    M = {}
    for h in reversed(heroes):                                             # the robot first: Primm hangs on its arm
        got = box_at(h, f) if BOX else robot_at(f) if h is robot and now != "pat" else rest_at(h, f) if h is not robot else None
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        M[h] = put(h, f, *got)
    if BOX:
        box["fold"](f, OPEN)
        key(box["root"], f, location=O, rotation_euler=(0, 0, 0))
        breath.at(f, ease(f, PROMISE + 8, PROMISE + 24) * (1 - ease(f, SHAKES + 34, SHAKES + 44)) if now == "out" else 0)
        for o in (chest_tag,):
            key(o, f, hide_render=not (now == "sits"))
        for o in soup.children_recursive:
            key(o, f, hide_render=now == "out")
        flying = now == "slap" and f >= PEEL or now == "out"
        show(tag, flying, f)
        if flying:
            home = O + FLAP + Vector((-.42, 0, .05))
            if now == "slap" and f < STICK:
                B, Wd = M[wind]
                tip = Wd @ B["middle1.L"].to_translation()
                pin(tag, f, tip + Vector((.02, -.02, -.11)), (.1 - .5 * (1 - ease(f, STICK - 9, STICK)), -1, 0), (.12 * (1 - ease(f, STICK - 9, STICK)), 0, 1))
            else:
                pin(tag, f, home, (0, -1, 0))
    else:
        if now == "steel":
            bump = sum(math.exp(-(f - t) * .35) * math.sin((f - t) * 1.6) for t in THUMPS if f >= t)
            hop = sum(math.sin(math.pi * (f - t) / 9) for t in THUMPS if 0 <= f - t < 9)      # the lid jumps and falls back
            box["fold"](f, tuple(.012 * k + .11 * hop for k in (1, 2, 1, 1)))
            key(box["root"], f, location=place["gap"] + Vector((.035 * bump, pushed(f), .02 * abs(bump))), rotation_euler=(0, .045 * bump, math.pi))
        elif now == "takes":
            box["fold"](f, tuple(o * v for o, v in zip(OPEN, flap_open(f))))
            key(box["root"], f, location=O + Vector((.010 * math.sin(n * 1.1) * (n < 60), 0, 0)), rotation_euler=(0, 0, 0))
        else:
            box["fold"](f, OPEN)
            key(box["root"], f, location=O, rotation_euler=(0, 0, 0))
        on = f >= PAT
        key(back_tag, f, hide_render=not on)
        carried = now == "pat" and C["pat"] + 2 <= f < PAT
        show(tag, carried, f)
        if carried:
            B, Wd = M[chief]
            tip = Wd @ B["middle1.R"].to_translation()
            pin(tag, f, tip + Vector((.03, -.03, -.07)), (-.2 * (1 - ease(f, PAT - 8, PAT)), 1, 0))
    sway = Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07)))
    eye, target, lens = {"sits": lambda: (lerp((.30, -18.3, 1.80), (.18, -17.8, 1.74), u), (.05, -13.6, 1.10), 34),
                         "slap": lambda: (lerp((1.05, -17.7, 1.52), (.95, -17.4, 1.48), u), (-.30, -14.5, 1.14), 38),
                         "out": lambda: (lerp((.10, -17.4, 1.48), (.02, -16.9, 1.50), u), lerp((.10, -12.6, 1.22), (-.12, -12.6, 1.30), ease(f, SHAKES - 14, SHAKES + 10) if BOX else 0), 38),
                         "empty": lambda: (lerp((.72, -7.6, 1.85), (.66, -8.0, 1.82), u), (-.05, -13.6, 1.20), 38),
                         "pat": lambda: (lerp((.10, -9.75, 1.58), (.02, -9.95, 1.58), u), (-.26, -12.0, 1.53), 38),
                         "finds": lambda: (lerp((2.40, -14.3, 1.72), (2.34, -14.1, 1.70), u), (-.62, -12.75, 1.22), 27),
                         "takes": lambda: (lerp((.45, -18.0, 1.70), (.35, -17.5, 1.66), u), (.05, -13.2, 1.12), 34),
                         "steel": lambda: (tuple(place["gap"] + Vector(lerp((3.7, 3.4, 1.68), (3.4, 3.1, 1.60), u))), tuple(place["gap"] + Vector((-.05, .60, 1.0)).lerp(Vector((-.05, .30, .72)), ease(n, 58, 88))), 27 + 15 * ease(n, 58, 92))}[now]()
    eye = tuple(Vector(eye) + sway)
    shot(cam, f, eye, target, lens)
    place["light"](f, eye, target)

# ---------- cloth, faces, voices ----------
bounds = [*C.values()]
if want and "-" not in want[0]:
    for f in frames:
        primm.coat(lad, f, f)
else:
    for name, a, b in zip(C, bounds, bounds[1:]):                          # once per shot
        a, b = max(a, frames[0]), min(b - 1, frames[-1])
        if a <= b and name not in ("pat", "finds", "steel"):
            primm.coat(lad, a, b)

for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1)
if BOX:
    motion.speak(chief.face, talk("208a_0"), HI), motion.speak(dad.face, talk("208a_1"), NAME)
    motion.speak(wind.face, talk("208b_0"), NOT), motion.speak(chief.face, talk("208c_0"), PROMISE), motion.speak(wind.face, talk("208c_1"), SHAKES)
    for f, v in ((C["out"], 0), (C["out"] + 6, .7), (SHAKES - 4, .7), (SHAKES + 12, 0)):
        dad.face.set(f, smile=v), lad.face.set(f, smile=v)
    for f, v in ((STICK - 1, 0), (STICK + 3, 1), (STICK + 24, .4), (C["out"] - 1, .4), (C["out"], 0), (SHAKES + 2, 0), (SHAKES + 8, .8), (COMES + 8, .8), (COMES + 14, 1)):
        chief.face.set(f, scared=v)
    blinks = {chief: (12, 70, 112, 170, 240, 290, 350), dad: (30, 90, 160, 230, 285, 340), lad: (22, 84, 150, 262, 330)}
else:
    motion.speak(chief.face, talk("208da_0"), GOOD)
    dad.face.set(EMPTY, scared=0), dad.face.set(EMPTY + 8, scared=.8)
    dad.face.set(C["takes"], scared=.6)
    wind.face.set(GRAB - 2, sad=0, a=0), wind.face.set(GRAB + 3, sad=.8, a=.7), wind.face.set(C["steel"], sad=.8, a=.7)
    pho.face.set(EMPTY, calm=1, surprised=0), pho.face.set(EMPTY + 8, calm=1, surprised=1)
    blinks = {chief: (C["pat"] + 10, HUSH + 20), dad: (C["takes"] + 30,), lad: (C["takes"] + 40,)}
    for f, g, x in ((1, 1, 0), (EMPTY - 14, 1, -.8), (EMPTY - 4, 1, .8), (EMPTY + 4, 1, 0), (C["finds"], 1, -.8), (SEES - 12, 1, .8), (SEES, 1, 0), (C["steel"], 1, 0)):
        rtv02.scan(robot, f, glow=g, spot=x)
for h, at in blinks.items():
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, place["key"], *place["rims"], *(h.rig for h in heroes))

if BOX:
    sounds = [("board/music/two_boss", 1, .30), ("board/208a_0", HI, 1.0), ("board/208a_1", NAME, 1.0), ("fx/sniff", 4, .2), ("board/208b_0", NOT, 1.0), ("board/fx/slap", STICK, .7), ("board/208c_0", PROMISE, 1.0), ("board/208c_1", SHAKES, 1.0), ("fx/heavy", COMES - 4, .45), ("fx/heavy", COMES + 9, .6)]
else:
    sounds = [("board/fx/roll", 1, .25, 40), ("board/fx/tap", C["empty"] + 20, .5), ("board/208d_0", EMPTY, 1.0), ("board/fx/tap", PAT, .7), ("board/208da_0", GOOD, .9), *[("fx/step", C["finds"] + 6 + 17 * i, .12) for i in range(5)], ("fx/heavy", C["finds"] + 72, .4), ("fx/heavy", C["finds"] + 2, .4),
              ("fx/heavy", C["finds"] + 44, .4), ("fx/beep", SEES, .5), ("board/208db_0", ITEM, 1.0), ("board/fx/tap", GRAB - 1, .6), ("board/208e_0", LINE, 1.0), ("board/fx/lid", SHUT - 10, .8), ("board/fx/squeak", C["steel"], .5, C["steel"] + 48), ("fx/heavy", C["steel"] + 12, .35), ("fx/heavy", C["steel"] + 32, .35),
              ("board/fx/clang", C["steel"] + 47, .6), *[("board/fx/tap", t, .8) for t in THUMPS], ("board/208f_0", NARR, 1.0)]
render(out, C["stop"] - 1, sounds, want)
