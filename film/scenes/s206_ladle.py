"""Film two, scene 6, the ladle: blender -b --python scenes/s206_ladle.py -- <out dir> [half] [first-last | frame frame ...]
206a Pho-boman takes a kettle out of a box, the robot comes up behind him. 206b "Box. Empty.": it puts in what is nearest, his ladle. 206c he swaps them back.
206d he shouts at an ear protector and knocks on it; the robot hears nothing. The box stands low, on a closed one, because his arms are short; robot and Pho-boman look to -Y."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import lunchlady, phoboman, rtv02
from kit import hexc
from mathutils import Matrix, Vector
from s07_people import X, between, pin
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from sets.lab import lathe
from two_common import WALK, cutter, look, parse, put, reach, span, stand, to

out, _, half, want = parse(sys.argv)
C = dict(kettle=1, empty=89, swap=203, deaf=289, stop=474)
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
O = Vector((1.0, -13.0, 0))
LOW, SIZE = .24, (.56, .50, .40)                                          # the closed box below, the open one
RIM = LOW + SIZE[2]
under = warehouse.carton("under", (.62, .56, LOW), O, .06)
box = warehouse.carton("kettle box", SIZE, O + Vector((0, 0, LOW + .002)))
EARSIDE, BUSY, AWAY = Vector((-.34, -12.80, 0)), Vector((.26, -12.36, 0)), .9          # shot d: where Pho-boman stands, on a box; the robot, turned so that we see the ear protector
perch = warehouse.carton("perch", (.66, .60, .74), EARSIDE, .1)
pho, robot = phoboman.build(), rtv02.build()
things.muffs(robot)
rtv02.crisp(robot, place["key"])
GAIT = rtv02.Gait(robot, WALK)


def make_kettle():
    """An old enamel kettle, green so that it stands out from the boxes; its origin is the middle of the bar on top."""
    root = bpy.data.objects.new("kettle", None)
    bpy.context.collection.objects.link(root)
    brass, dark = kit.toon("kettle enamel", hexc("#3fc6b4"), hexc("#1d7a78")), kit.toon("kettle bar", hexc("#5a3626"), hexc("#321c16"))
    arch = [(.105 * math.cos(a), 0, -.125 + .125 * math.sin(a), .011, .011) for a in [math.pi * i / 16 for i in range(17)]]
    for n, geo, m in (("body", lathe((0, 0, -.30), (0, 0, 1), [(0, .02), (0, .095), (.015, .122), (.075, .132), (.125, .112), (.155, .070), (.162, .066), (.170, .030), (.172, 0)]), brass),
                      ("knob", kit.ball((0, 0, -.115), (.018,) * 3), dark), ("arch", kit.tube(arch, 40, 12, (0, 1, 0)), dark),
                      ("spout", kit.tube([(.10, 0, -.25, .030, .030), (.165, 0, -.225, .024, .024), (.195, 0, -.165, .017, .017), (.225, 0, -.135, .019, .019)], 24, 16, (0, 1, 0)), brass)):
        o = kit.mesh("kettle." + n, geo, m)
        o.parent, o.visible_shadow = root, False
        kit.ink_outline(o, .004)
    return root


kettle, spoon = make_kettle(), lunchlady.ladle()
LONG = 1.5                                                                # his is a long one: 68 cm
MOUTH, NEAR = Vector((.12, -13.02, 1.84)), Vector((.40, -13.04, 1.86))         # what he shouts, drawn as lines that end at the ear protector
shout = fx.Wind([[MOUTH.lerp(NEAR, v) + Vector((0, 0, i * (.05 + .035 * v))) for v in (0, .25, .5, .75, 1)] for i in (-2, -1, 0, 1, 2)], .022, 3.0, 1.3, 3, "#ffe2a8", "#ff9a3c", "shout")
kit.clean_light()
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)
talk = lambda n: json.loads((FILM / "sound/board" / (n + ".json")).read_text())["letters"]

NICE = 40
B = C["empty"]
STOPS, EMPTY, GRAB, IN, HEY = B + 8, B + 14, B + 44, B + 72, B + 70       # last step, line, hand at the ladle, ladle in the box, Pho-boman sees it
S = C["swap"]
FINE, OUT, DOWN = S + 12, S + 22, S + 44                                  # line, ladle is out, kettle is in
D = C["deaf"]
NARR, KNOCKS, UP = D + 8, (D + 78, D + 90, D + 102), D + 128              # narrator, ladle on the ear protector, the robot has finished

SHOUTS = (10, 26, 40, 56, 68)

REST = {"kettle": O + Vector((-.06, .02, LOW + .33)), "spoon": O + Vector((.42, .10, .672)), "in": O + Vector((.07, .10, LOW + .690))}      # the bar in the box; the hook end of the ladle beside and in the box
LEAN, STAND = Vector((.10, .02, -1)), Vector((.12, .10, -1))
LET, THROWN = S + 34, Vector((.327, -13.409, .770))                         # the kettle leaves his hand, and where
HOME = Vector((.31, -13.06, 0))
T1 = 5.3                                                                  # second of the recorded walk in which the robot stands


def robot_at(f):
    now = cut(f)
    spot, turn = (Vector((1.12, -12.02, 0)), 0.0) if now != "deaf" else (BUSY.copy(), AWAY)
    a, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    if f < STOPS + 6:
        t = T1 - max(STOPS - f, 0) / 24
        g, gr = GAIT.at(t)
        spot.y += gr.y - GAIT.at(T1)[1].y
        a, r = motion.mix(robot, (g, Vector((gr.x * .5, 0, gr.z))), (a, r), ease(f, STOPS - 4, STOPS + 6))
    bow = ease(f, STOPS - 2, STOPS + 12) * (1 - .55 * ease(f, IN + 4, IN + 20)) if f < S else .75 if f < D else 1 - ease(f, UP, UP + 22)
    a["spine"], a["chest"] = X(.42 * bow), X(.62 * bow)
    Wd = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
    into = O + Vector((0, 0, RIM - .1))
    aim = between(f, [(1, O + Vector((0, -3, .9))), (STOPS - 8, into), (EMPTY + 26, REST["spoon"]), (GRAB + 4, into), (UP, O + Vector((.9, -3, 1.2)))], 9)
    a = look(robot, a, r, Wd, aim, 1, 1, 0)
    rtv02.grip(robot, "L", .9 if GRAB <= f < IN else -.3), rtv02.grip(robot, "R", -.2)
    if B < f < IN + 24:
        p = REST["spoon"].copy() if f < GRAB else ladle_way(f)
        p += Vector((0, -.09, -.10 + .35 * ease(f, IN + 2, IN + 14)))
        a = reach(robot, f, a, r, Wd, "L", p, ease(f, GRAB - 20, GRAB - 3) * (1 - ease(f, IN + 4, IN + 22)), (0, -.8, -.6), None, pole=(1, .3, -.3))
    if f >= D:                                                            # both hands on the rim: busy
        for sd, k in ((1, "L"), (-1, "R")):
            a = reach(robot, f, a, r, Wd, k, O + Vector((sd * .30, .20, RIM + .02)), 1 - ease(f, UP, UP + 18), (0, -.7, -.7), None, pole=(sd, .3, -.3))
    return a, r, spot, turn


def ladle_way(f):
    """The robot: up from its place, over the rim, into the box. Hook end."""
    a, b = REST["spoon"], REST["in"]
    p = a.lerp(b, ease(f, GRAB + 8, GRAB + 18))
    p.z += .60 * ease(f, GRAB, GRAB + 10) * (1 - ease(f, GRAB + 16, IN - 1))
    return p


def pho_at(f):
    now, n = cut(f), f - C[cut(f)]
    spot = Vector(HOME)
    if now in ("kettle", "empty"):
        turn = .30
        Wd = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
        rise = ease(f, 6, 26)
        aim = between(f, [(1, REST["kettle"]), (12, (.75, -14.2, 1.1)), (EMPTY + 4, (1.1, -12.4, 1.9)), (EMPTY + 30, REST["spoon"] + Vector((0, 0, .5))), (IN - 6, REST["in"]), (HEY + 14, (1.1, -12.4, 1.8))], 8)
        a, r = stand(pho, f, Wd, aim, .10 * (1 - rise), 1)
        p = REST["kettle"].lerp(spot + Vector((.40, -.24, .99 + .02 * math.sin(f * .16))), rise)
        p.z += .16 * math.sin(math.pi * rise)
        p.z -= .22 * ease(f, IN - 6, IN + 6)
        hands.shape(pho, "L", fist=.75)
        a = reach(pho, f, a, r, Wd, "L", p + Vector((0, -.02, -.035 + .03 * rise)), 1, Vector((.35, -.1, -1)).lerp(Vector((.35, -.95, .25)), rise), Vector((0, 1, 0)).lerp(Vector((-.2, 0, -1)), rise), pole=(1, .5, -.3))
        gasp = ease(f, HEY - 8, HEY)
        hands.shape(pho, "R", open=.9 * max(gasp, .5 * rise))
        wave = .05 * math.sin(f * .7) * ease(f, HEY, HEY + 6)
        a = motion.touch(pho, f, a, r, "R", (-.44, -.30, .88 + .10 * gasp + wave), max(.55 * rise * (1 - ease(f, 60, 74)), gasp), (-.35, -.4, 1), (-1, .3, -.6), palm=(0, -1, 0))
        return a, r, spot, turn
    if now == "swap":                                                     # left: the ladle comes out; right: the kettle flies in, his arms are too short to do it nicely
        turn = .50
        Wd = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
        a, r = stand(pho, f, Wd, between(f, [(1, REST["in"]), (OUT + 2, O + Vector((0, 0, RIM))), (DOWN + 6, (1.1, -12.4, 1.8))], 8), .16 * (1 - ease(f, OUT - 8, OUT + 4)), 1)
        p = REST["in"] + Vector((0, 0, -.06 + .30 * ease(f, S + 1, OUT - 6)))
        p = p.lerp(spot + Vector((.46, -.08, .96)), ease(f, OUT - 8, OUT + 6))
        hands.shape(pho, "L", fist=.75)
        a = reach(pho, f, a, r, Wd, "L", p + Vector((.04, 0, 0)), 1, (.9, -.1, .2), (-.1, .9, -.2), pole=(.7, .6, -.6))
        swing, throw = ease(f, DOWN - 26, DOWN - 14), ease(f, DOWN - 14, DOWN - 8)
        free = ease(f, DOWN - 9, DOWN - 7)
        hands.shape(pho, "R", fist=.75 * (1 - free), open=.9 * free)
        a = motion.touch(pho, f, a, r, "R", Vector((-.30, -.32, .62)).lerp(Vector((-.42, -.05, .52)), swing).lerp(Vector((-.02, -.46, .86)), throw), 1, Vector((.2, -.6, -.7)).lerp(Vector((.6, -.7, .3)), throw), (-1, .2, -.5), palm=(.8, .3, .1))
        return a, r, spot, turn
    # On a closed box, at its ear.
    swing = ease(f, KNOCKS[0] - 14, KNOCKS[0] - 5) * (1 - ease(f, KNOCKS[2] + 6, KNOCKS[2] + 16))
    spot, turn = EARSIDE + Vector((.06 + .12 * swing - .18 * ease(f, UP - 4, UP + 14), 0, .742)), .95      # his feet are below the picture
    jerk = sum(math.exp(-((n - t) / 5) ** 2) for t in SHOUTS)
    tired = ease(f, UP + 6, UP + 24)
    Wd = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
    a, r = stand(pho, f, Wd, between(f, [(1, EAR), (UP + 8, EAR + Vector((.1, .2, .5))), (UP + 30, (.4, -15.6, 1.65))], 9), .05 + .13 * jerk + .16 * swing, 1)
    a["neck"] = X(-.10 * jerk) @ a["neck"]
    hands.shape(pho, "L", open=.75, fist=.1)
    face = spot + Vector((.48 + .03 * jerk, .02, 1.02))
    a = reach(pho, f, a, r, Wd, "L", face, 1 - tired, (.35, -.1, 1), (.3, -1, 0), pole=(.5, .9, -.6))
    hit = max(math.exp(-abs(f - t) / 2.2) for t in KNOCKS)
    hands.shape(pho, "R", fist=.75)
    a = reach(pho, f, a, r, Wd, "R", spot + Vector((.24, -.40, .60)).lerp(Vector((.18 + .04 * hit, -.44, .94)), swing), 1, (.75, -.5, .3), (-.2, .2, -1), pole=(-.5, -.3, -1))
    return a, r, spot, turn


EAR = Vector((.45, -12.95, 1.8))


def palm(h, k, much=.62):
    M, W = P[h]
    b = M["hand." + k]
    size = (Vector(h.joints["hand." + k][1]) - Vector(h.joints["hand." + k][0])).length
    return W @ (b @ Vector((0, size * much, 0)))


def put_spoon(f, top, way):
    """top: where the hand is, .10 below the hook; way: to its bowl."""
    z = Vector(way).normalized()
    y = Vector((0, 1, 0))
    y = (y - z * y.dot(z)).normalized()
    key(spoon, f, location=Vector(top), rotation_euler=Matrix((y.cross(z), y, z)).transposed().to_euler(), scale=(LONG,) * 3)


for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    P = {}
    for h, at in ((robot, robot_at), (pho, pho_at)):
        got = at(f)
        P[h] = put(h, f, *got)
        if h is robot and now == "deaf":
            M, W = P[h]
            EAR = W @ (M["head"] @ robot.rest["head"].inverted() @ Vector((-.40, 0, 2.0)))
    box["fold"](f, (.86, .62, .74, .80)), under["fold"](f, 0), perch["fold"](f, 0)
    for o in (perch["root"], *perch["root"].children_recursive):
        key(o, f, hide_render=now != "deaf")
    # The kettle: in his fist, or in the box.
    held = palm(pho, "L" if now != "swap" else "R")
    hang, front = held, (.25, -1, 0)
    if now == "kettle":
        hang = REST["kettle"].lerp(held, ease(f, 3, 9))
    elif f >= LET:
        fly = min((f - LET) / (DOWN - LET), 1)
        hang, front = THROWN.lerp(REST["kettle"], fly) + Vector((0, 0, 1.1 * fly * (1 - fly))), (0, -1, 0)
    pin(kettle, f, hang, front)
    # The ladle: beside the box, robot, in the box, Pho-boman.
    if f < GRAB:
        put_spoon(f, REST["spoon"], LEAN)
    elif f < IN:
        p = palm(robot, "L") + Vector((0, 0, .15))
        w = ease(f, GRAB, GRAB + 6) * (1 - ease(f, IN - 6, IN - 1))
        put_spoon(f, ladle_way(f).lerp(p, w), LEAN.lerp(STAND, ease(f, GRAB, IN - 4)))
    elif f < S + 1:
        put_spoon(f, REST["in"], STAND)
    elif f < D:
        way = STAND.lerp(Vector((.55, .10, .80)), ease(f, OUT - 6, OUT + 8))
        p = palm(pho, "L") - way.normalized() * .12
        put_spoon(f, REST["in"].lerp(p, ease(f, S, S + 6)), way)
    else:
        swing = ease(f, KNOCKS[0] - 14, KNOCKS[0] - 5) * (1 - ease(f, KNOCKS[2] + 6, KNOCKS[2] + 16))
        hit = max(math.exp(-abs(f - t) / 2.2) for t in KNOCKS)
        p = palm(pho, "R")
        rest, aim = Vector((.55, -.70, .25)).normalized(), (EAR + Vector((-.02, -.10, .02)) - p).normalized()
        way = rest.lerp((aim + Vector((-.35, -.2, .45)) * (1 - hit)).normalized(), swing).normalized()
        slide = min(max(LONG * .39 - (EAR - p).length, .04), .45)            # the handle slides in his fist until the bowl meets the cup
        put_spoon(f, p - way * (.12 + (slide - .12) * swing), way)
    loud = max(math.exp(-((n - t) / 5) ** 2) for t in SHOUTS) if now == "deaf" else 0
    shout.at(f, loud if loud > .25 else 0)
    sway = Vector((.010 * math.sin(f * .05), 0, .008 * math.sin(f * .07)))
    eye, target, lens = {"kettle": lambda: (lerp((.72, -16.3, 1.10), (.76, -16.0, 1.08), u), (.86, -13.0, .92), 34),
                         "empty": lambda: (lerp((.55, -17.1, 1.12), (.60, -16.9, 1.12), u), (.86, -12.6, 1.08), 33),
                         "swap": lambda: (lerp((1.00, -16.1, 1.22), (.96, -15.9, 1.22), u), (.80, -12.8, 1.13), 32),
                         "deaf": lambda: (lerp((.42, -15.9, 1.80), (.40, -15.6, 1.80), u), (.16, -12.9, 1.64), 40)}[now]()
    eye = tuple(Vector(eye) + sway)
    shot(cam, f, eye, target, lens)
    place["light"](f, eye, target)

pho.face.set(1, calm=1)
for f, v in ((6, dict(calm=1, happy=0)), (20, dict(calm=1, happy=1)), (EMPTY + 6, dict(calm=1, happy=1)), (EMPTY + 16, dict(calm=1)), (IN - 8, dict(calm=1)), (IN - 1, dict(calm=1, surprised=1)), (S - 1, dict(calm=1, surprised=1)), (S, dict(calm=1, angry=.6)), (DOWN + 10, dict(calm=1, angry=.6)),
             (DOWN + 22, dict(calm=1, happy=.6)), (D - 1, dict(calm=1, happy=.6)), (D, dict(calm=1, angry=1)), (UP + 4, dict(calm=1, angry=1)), (UP + 18, dict(calm=1, sad=.7))):
    pho.face.set(f, **v)
motion.speak(pho.face, talk("206a_0"), NICE), motion.speak(pho.face, talk("206b_1"), HEY), motion.speak(pho.face, talk("206c_0"), FINE)
for t in SHOUTS:                                            # his leaf jumps with every shout
    for d, v in ((-5, 0), (0, 1), (6, 0)):
        pho.face.set(D + t + d, a=v)
for t in (32, 76, B + 30, DOWN + 28, UP + 26, UP + 34):
    motion.blink(pho.face, t)
for f, x in ((1, 0), (STOPS, 0), (EMPTY, -.7), (EMPTY + 16, .7), (GRAB, 0), (S, 0), (DOWN + 4, 0), (DOWN + 12, -.7), (DOWN + 24, .7), (DOWN + 32, 0), (D, -.3), (D + 50, .3), (UP, 0), (UP + 20, .7)):
    rtv02.scan(robot, f, glow=1, spot=x)
jumps(cam, cam.data, place["key"], *place["rims"], pho.rig, robot.rig, kettle, spoon)

sounds = [("board/music/two_ladle", 1, .30), ("fx/hall", 1, .35), ("board/fx/tap", 5, .3), ("board/206a_0", NICE, 1.0), *[("fx/heavy", STOPS - 14 * i, .42 - .06 * i) for i in range(5)], ("board/206b_0", EMPTY, 1.0), ("board/fx/tap", GRAB, .4),
          ("board/fx/clang", IN - 2, .22, IN + 16), ("board/206b_1", HEY, 1.0), ("board/fx/tap", S + 4, .3), ("board/206c_0", FINE, 1.0), ("board/fx/tap", DOWN, .5), ("fx/beep", DOWN + 14, .4), ("board/206d_0", NARR, 1.0), *[("board/fx/tap", t, .55) for t in KNOCKS], ("fx/heavy", UP + 20, .25)]
render(out, C["stop"] - 1, sounds, want)
