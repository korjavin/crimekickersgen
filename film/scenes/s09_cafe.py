"""Scene 9, the wrecked cafe (09a): blender -b --python scenes/s09_cafe.py -- <out dir> [half] [first-last | frame frame ...]
home: Pho-boman puts a bowl before Marcel; Windman hears him in the doorway and goes without a word. soup: Marcel alone drinks it and looks up."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import hands, kit, motion, things
import spark as sparks
from heroes import phoboman, tiebi, windman
from mathutils import Matrix, Vector
from s09_common import Stroll, X, Yt, Zt, cutter, look, moods, parse, put, seated, span, where
from s07_people import between, pin
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import cafe

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#14265c", night=cafe.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = cafe.build(wrecked=True)
dad, wind, pho = tiebi.build(), windman.build(), phoboman.build()
moods(dad.face)
fan = windman.hold(wind, math.radians(68))                                  # hangs from his hand
cam, sun = kit.camera((.1, -2.35, 1.3), (.1, 1, 1.2), 36), kit.sun(cafe.SUN, 3)
cafe.only_people(sun)
R = math.radians
C = dict(home=1, soup=164, stop=254)
now, _ = cutter(C)
frames = span(want, C["stop"])

# Marcel has put the table and one chair on their feet again.
SEAT, FACING = Vector((-.98, .28, 0)), R(80)
place["table"].matrix_world = Matrix.Translation((0, .4, 0))
place["chairs"][0].matrix_world = where(SEAT, FACING)
bowl = things.bowl()
TOP = .762
SPOT = Vector((-.46, .50, TOP))
threads = []
mist = sparks.clear("s09.mist", "#fff4e0", .32)
for i in range(3):
    c = bpy.data.curves.new("steam", "CURVE")
    c.dimensions, c.bevel_depth = "3D", .007
    p = c.splines.new("POLY")
    p.points.add(15)
    c.materials.append(mist)
    o = bpy.data.objects.new("steam", c)
    bpy.context.collection.objects.link(o)
    o.visible_shadow = False
    for k, q in enumerate(p.points):
        q.co, q.radius = (.016 * math.sin(k * .55 + i * 2), 0, k * .017, 1), math.sin(math.pi * (k + .4) / 16)
    threads.append(o)

SAY, GO = 58, 112
to_door, away = Stroll(wind, (1.45, .75, 0), (1.93, 2.42, 0), -14), Stroll(wind, (1.93, 2.42, 0), (2.02, 6.0, 0), GO, stop=False)
W = where(SEAT, FACING)
BOX = .27                                                                    # a small man stands on a crate
PHO, PHO_TURN = Vector((-.20, 1.31, BOX)), R(-10)
WP = where(PHO, PHO_TURN)
place["doors"][0].rotation_euler.z, place["doors"][1].rotation_euler.z = -1.75, 1.9
kit.box("crate", (-.48, .08), (1.13, 1.59), (0, BOX), things.T("s09.crate", "#a8794a", "#6b4630"), .01)
LIFT, DRINK, DOWN = C["soup"] + 14, C["soup"] + 28, C["soup"] + 56


def bowl_at(f):
    """(centre of its foot, tilt towards Marcel)."""
    if now(f) == "home":
        near = Vector((-.23, .99, TOP + .17 * (1 - ease(f, 4, 16))))                # set down, then pushed: it slides to Marcel
        return near.lerp(SPOT, 1 - (1 - min(max((f - 20) / 20, 0), 1)) ** 2), 0
    up = ease(f, LIFT, DRINK) * (1 - ease(f, DOWN, DOWN + 12))
    gulp = .10 * math.sin((f - DRINK) * .55) * ease(f, DRINK, DRINK + 4) * (1 - ease(f, DOWN - 4, DOWN))
    mouth = W @ Vector((0, -.27, 1.185))
    return SPOT.lerp(mouth, up) + Vector((0, 0, .03 * math.sin(math.pi * up))), (.62 * ease(f, DRINK - 3, DOWN - 8) * (1 - ease(f, DOWN, DOWN + 8)) + gulp)


def marcel(f):
    a, r = seated(dad, motion.idle(dad, f, f / 24))
    at, tilt = bowl_at(f)
    breath = .012 * math.sin(f * .11)
    if now(f) == "home":
        up = ease(f, SAY - 12, SAY + 2) * (1 - ease(f, SAY + 46, SAY + 62))         # raises his head to say it, lets it sink
        a["spine"], a["chest"] = X(.20 - .04 * up), X(.24 - .08 * up + breath)
        a["neck"], a["head"] = X(.18 - .12 * up), Zt(.22 * up) @ X(.42 - .30 * up) @ Yt(.04)
        for k, p, w in (("R", (.10, -.50, .795), (.75, -.6, 0)), ("L", (-.12, -.43, .81), (-.85, -.45, -.03))):
            hands.shape(dad, k, relax=1)
            a = motion.touch(dad, f, a, r, k, p, 1, w, (1 if k == "L" else -1, .5, -.3), palm=(0, 0, -1))
    else:
        to = ease(f, LIFT - 12, LIFT) * (1 - ease(f, DOWN + 12, DOWN + 22))
        drink = ease(f, LIFT, DRINK) * (1 - ease(f, DOWN, DOWN + 10))
        rise = ease(f, DOWN + 8, DOWN + 22)
        a["spine"], a["chest"] = X(.16 - .12 * rise), X(.16 - .14 * rise + breath)
        a["neck"], a["head"] = X(.10 - .22 * drink - .1 * rise), Zt(.30 * rise) @ X(.30 * (1 - drink) * (1 - rise) - .16 * drink - .04 * rise)
        inv = W.inverted()
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, hold=to)
            lie, w0 = Vector((-.12 if sd > 0 else .10, -.43 if sd > 0 else -.50, .81 if sd > 0 else .795)), Vector((-.8 * sd, -.5, 0))
            grip = inv @ at + Vector((sd * .074, -.035, .055))
            a = motion.touch(dad, f, a, r, k, lie.lerp(grip, to), 1, w0.lerp(Vector((-sd * .25, -1, .25)), to), (sd, .4, -.7), palm=(-sd * to, 0, -1 + to))
    put(dad, f, a, r, SEAT, FACING)
    pin(bowl, f, at, (0, -1, 0), Matrix.Rotation(-tilt, 3, W.to_3x3() @ Vector((1, 0, 0))) @ Vector((0, 0, 1)))
    for i, o in enumerate(threads):
        key(o, f, hide_render=now(f) == "soup" and f > LIFT + 4, location=at + Vector((-.03 + .03 * i, .01 * i, .085)), scale=(1 + .3 * math.sin(f * .13 + i * 2), 1, 1 + .18 * math.sin(f * .1 + i)), rotation_euler=(0, .1 * math.sin(f * .08 + i), .5 * i + f * .03))


def boman(f):
    if now(f) == "soup":
        return key(pho.rig, f, location=(0, -60, 0))
    a = motion.idle(pho, f, f / 24)
    at, _t = bowl_at(f)
    inv, leave = WP.inverted(), ease(f, 26, 40)
    lean = ease(f, 14, 25) * (1 - ease(f, 34, 50))
    a["spine"], a["chest"] = X(.12 * lean), X(.16 * lean + .015 * math.sin(f * .13))
    root = Vector((0, -.05 * lean, -.01 * lean))
    a.update(motion.planted(pho, root))
    face, back = W @ Vector((0, -.10, 1.2)), Vector((1.9, 2.4, 1.5))
    see = between(f, [(1, at), (34, face), (GO - 2, back)], 12)
    a = look(pho, a, root, WP, see, chest=.12)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(pho, k, hold=1 - leave, relax=leave)
        side = inv.to_3x3() @ Vector((0, 0, 0)) + Vector((sd * .078, .035, .05))
        held = inv @ (at if f < 26 else bowl_at(26)[0]) + side
        table = Vector((sd * .20, -.27, .80 - BOX))
        a = motion.touch(pho, f, a, root, k, held.lerp(table, leave), 1, (-sd * .1 * (1 - leave), -1, -.05), (sd, .3, -.6), palm=(-sd * (1 - leave), 0, -.05 - leave))
    put(pho, f, a, root, PHO, PHO_TURN)


def windy(f):
    if now(f) == "soup":
        return key(wind.rig, f, location=(0, -60, 0))
    a, r, spot, turn = to_door.at(f) if f < GO else away.at(f)
    turn += (away.turn - to_door.turn) * ease(f, 22, 34) if f < GO else 0
    hear = ease(f, SAY + 8, SAY + 22) * (1 - ease(f, GO - 6, GO + 4))
    sink = ease(f, SAY + 30, SAY + 44)
    a["head"] = Zt(.75 * hear) @ X(.10 + .22 * sink) @ (a["head"] if not isinstance(a["head"], (tuple, Vector)) else X(0))
    a["arm.R"], a["fore.R"] = Vector((-.20, .02, -1)), Vector((-.06, -.10, -1))
    put(wind, f, a, r, spot, turn)


for f in frames:
    marcel(f), boman(f), windy(f)
    key(fan, f, rotation_euler=(0, 0, 0))
    if now(f) == "home":
        u = ease(f, 1, C["soup"])
        shot(cam, f, lerp((.30, -2.45, 1.38), (.26, -2.20, 1.36), u), (.26, 1, 1.12), 33)
    else:
        u = (f - C["soup"]) / 90
        shot(cam, f, lerp((.62, -.98, 1.30), (.50, -.88, 1.30), u), (-.76, .34, 1.10), 40)
    sway = .02 * math.sin(f * .06)
    key(place["lamp"], f, rotation_euler=(sway * .5, sway, 0))

for f, m in ((1, dict(sad=.8, down=1)), (SAY - 14, dict(sad=.8, down=1)), (SAY - 4, dict(sad=0, down=.2, tender=.5)), (SAY + 46, dict(down=.2, tender=.5, sad=0)), (SAY + 58, dict(down=1, sad=.8, tender=.3)), (C["soup"], dict(down=1, sad=.6, tender=0)),
             (DRINK - 4, dict(down=1, sad=0)), (DOWN + 10, dict(down=.6, blink=0)), (DOWN + 18, dict(down=0, left=.25))):
    dad.face.set(f, **m)
dad.face.set(DRINK, blink=0), dad.face.set(DRINK + 5, blink=1), dad.face.set(DOWN + 2, blink=1), dad.face.set(DOWN + 7, blink=0)
motion.speak(dad.face, json.load(open(FILM / "sound/board/09a_0.json"))["letters"], SAY)
for f in (20, SAY - 8, SAY + 52, C["soup"] + 8, DOWN + 24):
    motion.blink(dad.face, f)
for f, m in ((1, "happy"), (30, "happy"), (44, "sad"), (GO + 20, "sad")):
    pho.face.set(f, calm=.6, **{m: .6})
pho.face.set(30, sad=0), pho.face.set(44, happy=0)
for f in (40, 92):
    motion.blink(pho.face, f)
sounds = [("board/music/alone", 1, .60), ("board/09a_0", SAY, 1.0)]
steps(sounds, to_door.move, 1, to_door.b - 4, to_door.t0 + 15 / 24, 1, "fx/step", .5)
steps(sounds, away.move, GO, C["soup"] - 6, away.t0, 1, "fx/step", .45)
jumps(cam, cam.data, bowl, place["lamp"], *threads, *(h.rig for h in (dad, wind, pho)))
render(out, C["stop"], sounds, want)
