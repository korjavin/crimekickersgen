"""Scene 1, breakfast: blender -b --python scenes/s01.py -- <out dir> [half] [first-last | frame frame ...]
His daughter straightens Marcel's beret, he straightens hers, which is not there; he promises to come tomorrow."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import hands, kit, mocap, motion, things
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
wallet = things.give(dad, things.wallet(), "L", "card")
wallet.matrix_basis = wallet.matrix_basis @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((.03, 0, .015))      # the photo upright
cam, sun = kit.camera((-.6, -3.2, 1.05), (0, 0, 1), 37), kit.sun(home.SUN, 3)
STAND = mocap.Move("19_08")
C = dict(beret=1, hers=124, fridge=236, stop=392)
SAY = dict(crooked=("01c_0", 26), merci=("01c_1", 88), yours=("01d_0", 172), there=("01e_0", 266), promise=("01e_1", 326))
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
sounds = [("board/music/home", 1, .30)] + [("board/" + n, f, 1.0) for n, f in SAY.values()]

R = math.radians
SPOT = {"beret": ((-.18, .40), 16, (.165, .235, .462), -70), "hers": ((-.44, .42), 74, (.24, .36, 0), -62), "fridge": ((-.78, .50), 24, (-.13, .36, 0), 12)}
at = lambda spot, turn: Matrix.Translation((*spot, 0)[:3]) @ Matrix.Rotation(R(turn), 4, "Z")
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
crown = lambda M: (M["head"] @ dad.rest["head"].inverted()) @ Vector(dad.joints["beret"][0])

chairs = place["chairs"]
key(chairs[1], 1, location=(.215, .22, 0), rotation_euler=(0, 0, R(-70)))
key(chairs[1], C["hers"], location=(.98, .95, 0), rotation_euler=(0, 0, R(-60)))
fridge = place["fridge"]
key(fridge, 1, location=fridge.location, rotation_euler=fridge.rotation_euler)
key(fridge, C["fridge"], location=(.66, .20, 0), rotation_euler=(0, 0, -.25))
NOTE = Vector((.56, -.12, 1.46))                                       # the invitation, on the fridge brought forward


def dad_at(f, now):
    a, r = STAND.at(dad, .3 + f / 24 * .5, .02)
    a, r = motion.mix(dad, (motion.idle(dad, f, f / 24), Vector()), (motion.calm(dad, a, 1), Vector((r.x, r.y, r.z))), .22)
    for k in "LR":
        hands.shape(dad, k)
    if now == "beret":                                                # he holds still, very serious; the eyes follow her hands
        r = Vector((.02, 0, -.17))                                      # knees bent below the picture: her arms are short
        a.update(motion.planted(dad, r))
        crook = .30 * (1 - ease(f, 34, 44)) - .16 * ease(f, 36, 44) * (1 - ease(f, 58, 68))
        dad.bend["beret"] = Quaternion((0, 1, 0), crook)
        nod = ease(f, 86, 92) * (1 - ease(f, 94, 104))
        a["head"] = Zt(.05 + .55 * ease(f, 80, 92)) @ X(.02 + .16 * nod)
    elif now == "hers":
        dad.bend["beret"] = Quaternion()
        d = ease(f, C["hers"] - 24, C["hers"] + 22) * (1 - .25 * ease(f, C["hers"] + 86, C["hers"] + 110))
        r = Vector((0, .16, -.10)) * d
        a.update(motion.planted(dad, r))
        a["hips"], a["spine"], a["chest"], a["neck"], a["head"] = X(.30 * d), X(.60 * d), X(.80 * d), X(.62 * d), X(.34 * d)
        for k, sd in (("L", 1), ("R", -1)):
            a["arm." + k], a["fore." + k], a["hand." + k] = (sd * .22, -.10 * d, -1), (sd * .06, -.35 * d - .1, -1), (0, -.4 * d - .05, -1)
        tug = .022 * math.sin((f - C["hers"] - 36) * .55) * (C["hers"] + 36 < f < C["hers"] + 70)
        go = ease(f, C["hers"] + 12, C["hers"] + 32) * (1 - ease(f, C["hers"] + 78, C["hers"] + 98))
        hands.shape(dad, "R", hold=.8 * go)
        a = motion.touch(dad, f, a, r, "R", brim + Vector((tug, 0, .3 * abs(tug))), go, (0, -1, -.30), (-.8, .3, -.6), palm=(.45, 0, -1))
    else:
        t = f - C["fridge"]
        look = ease(t, 4, 20) - .75 * ease(t, 44, 58)
        nod = sum(ease(t, n, n + 6) - ease(t, n + 6, n + 13) for n in (64, 78))
        a["head"] = Zt(.55 * look + .45 * ease(t, 44, 58)) @ X(.05 + .16 * ease(t, 44, 58) + .16 * nod)
        heart = ease(t, 58, 78)
        hands.shape(dad, "R", open=.35 * heart)
        show = ease(t, 40, 60)                                         # her photo in the open wallet
        hands.shape(dad, "L", hold=1)
        a = motion.touch(dad, f, a, r, "L", (.27, r.y - .33, 1.27), show, (.75, -.70, .10), (.8, .3, -1), palm=(-.70, -.75, .1))
        a = motion.touch(dad, f, a, r, "R", (.09, r.y - .150, 1.31), heart, (.9, .05, .30), (-1, -.1, -.5), palm=(.1, 1, 0))
    return a, r


def girl_at(f, now, M):
    a = motion.idle(girl, f, f / 24)
    r = Vector((0, 0, 0))
    if now == "beret":
        W = at(*SPOT["beret"][:2])
        c = at(SPOT["beret"][2], SPOT["beret"][3]).inverted() @ (W @ crown(M))
        up = ease(f, 6, 24) * (1 - ease(f, 72, 88))
        sway = .03 * (ease(f, 34, 44) - ease(f, 58, 68))
        a["spine"], a["chest"], a["head"] = X(.10 * up), X(.16 * up), Quaternion((0, 1, 0), .22 * (1 - ease(f, 60, 72)) * ease(f, 8, 20)) @ X(.02)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(girl, k, hold=.7 * up)
            a = motion.touch(girl, f, a, r, k, c + Vector((sd * .105, .06, -.045 + sd * sway)), up, (-sd * .10, -.75, .7), (sd * 1, .2, -.6), palm=(-sd * 1, -.1, -.1))
    elif now == "hers":                                               # attention: arms at the sides, chin up
        t = f - C["hers"]
        up = ease(t, 0, 14)
        a["chest"], a["head"] = X(-.09 * up), X(-.26 * up + .05 * math.sin(t * .5) * (36 < t < 70))
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(girl, k)
            a["arm." + k], a["fore." + k] = (sd * .26, .08, -1), (sd * .05, .02, -1)
            a = motion.wrist(girl, a, k, (0, .02, -1), (-sd, .1, 0))
    else:
        t = f - C["fridge"]
        aim = ease(t, 2, 20) * (1 - ease(t, 72, 90))
        turn = ease(t, 24, 36)
        a["head"] = Zt(.75 * (1 - turn) * ease(t, 0, 12) - .85 * turn) @ X(-.24 * turn)
        a["chest"] = Zt(.20 * (1 - turn))
        hands.shape(girl, "L", point=aim)
        target = at(*SPOT["fridge"][2:]).inverted() @ NOTE
        shoulder = Vector(girl.joints["arm.L"][0])
        way = (target - shoulder).normalized()
        a = motion.touch(girl, f, a, r, "L", shoulder + way * min(.46, (target - shoulder).length - .03), aim, way, (.4, .4, -1), palm=(0, .1, -1))
        hop = max(0, math.sin((t - 112) * .42)) * .035 * (112 < t < 142)
        r.z = hop
    return a, r


bpy.context.view_layer.update()
for f in frames:
    now = cut(f)
    dspot, dturn, gspot, gturn = SPOT[now]
    u = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    if now == "hers":
        G = at(gspot, gturn)
        G0 = girl.pose(f, *girl_at(f, now, None))
        brim = at(dspot, dturn).inverted() @ (G @ (G0["head"] @ girl.rest["head"].inverted() @ Vector(daughter.P(-30, 945, 104))))
    a, r = dad_at(f, now)
    M = dad.pose(f, a, r)
    key(dad.rig, f, location=(*dspot, 0), rotation_euler=(0, 0, R(dturn)))
    a, r = girl_at(f, now, M)
    girl.floor = 0.0 if not r.z else None
    girl.pose(f, a, r)
    key(girl.rig, f, location=(*gspot, 0)[:3], rotation_euler=(0, 0, R(gturn)))
    look = {"beret": lambda: (lerp((-.30, -1.95, 1.42), (-.24, -1.62, 1.46), u), lerp((.04, .40, 1.40), (.0, .40, 1.47), u), 37),
            "hers": lambda: (lerp((-.28, -2.35, 1.12), (-.22, -2.05, 1.12), u), (-.10, .40, 1.05), 37),
            "fridge": lambda: (lerp((-.55, -2.75, 1.15), (-.50, -2.35, 1.22), u), lerp((-.10, .30, 1.10), (-.16, .30, 1.18), u), 34)}[now]()
    shot(cam, f, *look)

for o in wallet.children_recursive:
    for f, off in ((1, True), (C["fridge"] + 30, True), (C["fridge"] + 31, False)):
        key(o, f, hide_render=off)
for who, n in ((girl, "crooked"), (dad, "merci"), (dad, "yours"), (girl, "there"), (dad, "promise")):
    name, f = SAY[n]
    motion.speak(who.face, json.load(open(FILM / "sound/board" / (name + ".json")))["letters"], f)
for f, h in ((48, dad), (78, girl), (112, dad), (C["hers"] + 24, girl), (C["hers"] + 74, dad), (C["fridge"] + 40, girl), (C["fridge"] + 52, dad), (C["fridge"] + 120, dad), (C["fridge"] + 128, girl)):
    motion.blink(h.face, f)
for f, happy in ((1, 0), (68, 0), (80, .8), (C["hers"] + 10, .5), (C["hers"] + 40, 1), (C["fridge"], 1), (C["fridge"] + 28, .3), (C["fridge"] + 98, .3), (C["fridge"] + 110, 1)):
    girl.face.set(f, happy=happy)
for f, laugh in ((1, 0), (C["hers"] + 40, 0), (C["hers"] + 54, .7), (C["hers"] + 100, .7), (C["fridge"], .2), (C["fridge"] + 22, 0), (C["fridge"] + 98, 0), (C["fridge"] + 112, .8)):
    girl.face.set(f, laughing=laugh)
for f, tender in ((1, 0), (84, 0), (94, 1), (C["stop"], 1)):
    dad.face.set(f, tender=tender)
for f, right in ((1, .0), (8, .6), (70, .6), (80, 0)):
    dad.face.set(f, right=right)
jumps(cam, cam.data, dad.rig, girl.rig, chairs[1], fridge)
render(out, C["stop"], sounds, want)
