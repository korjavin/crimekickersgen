"""Scene 2, the laboratory before the flash (02c-02e): blender -b --python scenes/s02_lab.py -- <out dir> [half] [first-last | frame frame ...]
The boss skips the safety check, Lunch Lady pours soup into the robot's helmet, Marcel comes too late."""
import json, math, random, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion
from spark import clear
from heroes import boss, lunchlady, tiebi
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import lab

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#8e93ab")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = lab.build()
chief, cook, dad = boss.build(), lunchlady.build(), tiebi.build()
spoon = lunchlady.hold(cook)
cam, sun = kit.camera(*lab.SHOTS["02c"]), kit.sun((.35, .75, -.75), 3)
C = dict(check=1, soup=112, run=214, stop=292)
SAY = dict(skip=("02c_0", 34), lunch=("02d_0", 172), madame=("02e_0", 222))
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
sounds = [("board/music/trouble", 1, .30), ("board/fx/pour", 150, .8), ("board/fx/sparks", 184, .6), ("board/fx/sparks", 226, .7), ("board/fx/flash", 270, .9)] + [("board/" + n, f, 1.0) for n, f in SAY.values()]

X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
at = lambda p, turn: Matrix.Translation(p) @ Matrix.Rotation(turn, 4, "Z")
CHIEF, CHIEF_TURN = Vector((-1.12, -1.0, 0)), .25
COOK, COOK_TURN = Vector((2.20, .02, 0)), -1.25
MOUTH = Vector((1.5, .60, 1.40))                                       # the open front of the helmet
KETTLE = Vector((1.86, -.62, 1.06))
TIP = Vector((1.56, .40, 1.66))
RUN = mocap.Move("09_01")

# The clipboard hangs on his left forearm and hand; the list looks at us.
BOARD = Matrix.Translation((.11, -.37, 1.33)) @ Matrix.Rotation(.10, 4, "Y") @ Matrix.Rotation(.22, 4, "X")
board = bpy.data.objects.new("board", None)
bpy.context.collection.objects.link(board)
board.parent, board.matrix_local = chief.rig, BOARD
wood = kit.toon("board", kit.hexc("#a8693a"), kit.hexc("#6b3f22"))
clip = kit.toon("clip", kit.hexc("#b9bdc6"), kit.hexc("#777b88"))
for o in (kit.box("board.back", (-.135, .135), (0, .008), (-.18, .19), wood, .004), kit.box("board.clip", (-.05, .05), (-.012, .0), (.165, .205), clip, .003),
          kit.picture("board.list", (-.12, .12), (-.165, .160), -.003, FILM / "sets/lab/check.png")):
    o.parent = board
line = lambda i: BOARD @ Vector((-.12 + 66 / 480 * .24, -.012, .160 - (150 + 95 * i) / 640 * .325))

place["trolley"].location = (1.94, -.62, 0)
for o in place["broth"]:
    for f, off in ((1, True), (174, True), (175, False)):
        key(o, f, hide_render=off)
steam = [fx.Steam(.10, .35, seed=1, count=7), fx.Steam(.22, .7, seed=5, name="helmet steam")]
stream = fx.Pour(TIP + Vector((.03, .0, -.04)), MOUTH + Vector((0, .10, -.12)), .020)
stream2 = fx.Pour(TIP + Vector((.03, .0, -.04)), MOUTH + Vector((0, .10, -.12)), .020, seed=3)
rnd = random.Random(4)
bolt = kit.flat("bolt", kit.hexc("#dff6ff"), glow=True)
zap = []
for i in range(6):                                                     # crooked lightning from the cables to the helmet's rim
    a, b = Vector((1.5 + rnd.uniform(-.05, .10), .78, 1.98 + rnd.uniform(0, .25))), Vector((1.5 + rnd.choice((-1, 1)) * rnd.uniform(.16, .5), .55, rnd.uniform(1.5, 1.95)))
    way = [a.lerp(b, k / 6) + Vector((rnd.uniform(-.06, .06), 0, rnd.uniform(-.06, .06))) * (0 < k < 6) for k in range(7)]
    o = kit.mesh("zap", lab.merge([kit.tube([(*p, .010 - .001 * k, .010 - .001 * k), (*q, .009 - .001 * k, .009 - .001 * k)], 2, 6) for k, (p, q) in enumerate(zip(way, way[1:]))]), bolt, False)
    o.visible_shadow = False
    zap.append(o)
ZAPS = (184, 197, 228, 246)
white = kit.flat("whiteout", (1, 1, 1), glow=True)
glare = kit.mesh("glare", kit.ball(MOUTH + Vector((0, .22, .02)), (1, 1, 1)), white, False)
glare.visible_shadow = False
glare.modifiers.new("round", "SUBSURF").render_levels = 2
glare.data.transform(Matrix.Translation(-(MOUTH + Vector((0, .22, .02)))))
glare.location = MOUTH + Vector((0, .22, .02))
veil = clear("veil", "#ffffff", 0)                                      # at the end the whole picture turns white
card = kit.mesh("veil", ([(-.2, -.12, -.2), (.2, -.12, -.2), (.2, .12, -.2), (-.2, .12, -.2)], [(0, 1, 2, 3)]), veil, False)
card.parent, card.visible_shadow = cam, False
fog = next(n for n in veil.node_tree.nodes if n.type == "MIX_SHADER").inputs[0]
rays = []
for i in range(18):
    a = i * 2 * math.pi / 18 + .13 * math.sin(i * 5)
    d, n, w = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))), .045 + .03 * (i % 3)
    o = kit.mesh("ray", ([d * .1 - n * .01, d * .1 + n * .01, d + n * w, d - n * w], [(0, 1, 2, 3)]), clear("ray", "#fffdf0", .85), False)
    o.visible_shadow, o.location = False, MOUTH + Vector((0, -.14, .02))
    rays.append(o)


def chief_at(f, now):
    a, r = motion.idle(chief, f, f / 24), Vector()
    hands.shape(chief, "L", hold=.8)
    hands.shape(chief, "R", point=1)
    a = motion.touch(chief, f, a, r, "L", BOARD @ Vector((.135, .03, -.06)), 1, (-.5, -.8, .2), (.6, .5, -1), palm=(-.6, -.6, .4))
    if now == "check":                                                 # down the list, a hop over one line, a tap on the last
        i = 1.6 + 1.0 * ease(f, 8, 24) + 1.15 * ease(f, 46, 60)
        hop = -.05 * math.sin(math.pi * ease(f, 46, 60)) - .02 * ease(f, 24, 30) * (1 - ease(f, 40, 46))
        tap = -.02 * math.sin(math.pi * ease(f, 66, 72))
        away = ease(f, 80, 100)
        p = line(i) + Vector((-.005, hop + tap - .03 * away, 0))
        a["head"] = Zt(.18 - .30 * ease(f, 78, 90)) @ X(.24 - .26 * ease(f, 78, 90))
    else:
        p = line(3.75) + Vector((0, -.03, 0))
        glad = ease(f, C["soup"] + 4, C["soup"] + 18)
        turn = ease(f, 176, 190)
        a["head"] = Zt(-.12 + .85 * turn) @ X(-.02 + .08 * turn)
    a = motion.touch(chief, f, a, r, "R", p, 1, (.55, -.35, -.55), (-1, .3, -.7), palm=(.3, .8, -.3))
    return a, r


bowl = Vector((0, -.055, .394))


def cook_at(f, now):
    a, r = motion.idle(cook, f, f / 24, .8), Vector()
    W = at(COOK, COOK_TURN)
    lift = .35 + .65 * ease(f, 120, 150)                              # the shot begins when the ladle is out of the pot
    if now == "run":
        lift = 1
    want_ = (KETTLE + Vector((0, 0, .10))).lerp(TIP, lift) + Vector((0, 0, .14 * math.sin(math.pi * lift)))
    a["head"] = Zt(.30 * (1 - lift)) @ X(.24 - .06 * lift)
    a["chest"] = X(.10 + .06 * (1 - lift)) @ Zt(.12 * (1 - lift))
    if now == "soup":
        a["head"] = a["head"] @ X(-.10 * ease(f, 168, 176) * (1 - ease(f, 186, 196)))
    tip = goal = W.inverted() @ want_
    carry = math.sin(math.pi * lift)                                   # on the way the bowl looks forward, over the helmet it is tipped
    way = Vector((0, -.55 - .5 * carry, -.8 + .9 * carry))
    for _ in range(4):                                                 # move the hand until the bowl of the ladle is where it should be
        b = motion.touch(cook, f, a, r, "R", goal, 1, way, (-1, .1, .35), palm=(1, 0, 0))
        cook.pose(f, b, r)
        cook.rig.location, cook.rig.rotation_euler = (0, 0, 0), (0, 0, 0)
        bpy.context.view_layer.update()
        goal = goal + (tip - spoon.matrix_world @ bowl)
    a = b
    a = motion.touch(cook, f, a, r, "L", W.inverted() @ Vector((2.22, -.36, 1.03)), .9, (-.2, -1, -.4), (.8, .4, -1), palm=(0, 0, -1))
    return a, r


def dad_at(f):
    """In through the door at a run, then he stops himself, both hands out."""
    t = (f - C["run"]) / 24
    brake = ease(f, C["run"] + 28, C["run"] + 44)
    a, r = RUN.on(dad, .2 + min(t, 1.5) * .95, .05)
    p = Vector((r.x, r.y, 0))
    b, q = motion.idle(dad, f, t), Vector((0, 0, -.05))
    for sd, k in ((1, "L"), (-1, "R")):
        b["thigh." + k], b["shin." + k] = (sd * .10, -.45 if sd > 0 else .25, -1), (sd * .06, .22 if sd > 0 else .5, -1)
    b["chest"] = X(-.16)
    a, r = motion.mix(dad, (a, Vector((0, 0, r.z))), (b, q), brake)
    if brake:
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=brake)
            a = motion.touch(dad, f, a, r, k, (sd * .20 + .05, -.56, 1.50 + sd * .05), ease(f, C["run"] + 20, C["run"] + 34), (sd * .1, -.45, 1), (sd * .7, .3, -1), palm=(0, -1, 0))
    return a, r, p


track = [RUN.on(dad, .2 + min((f - C["run"]) / 24, 1.5) * .95, .05)[1].y for f in range(C["run"], C["stop"] + 1)]
DAD_TURN = math.radians(6)
face_way = Vector((math.sin(DAD_TURN), -math.cos(DAD_TURN), 0))
STOP = Vector((-1.42, -.40, 0))
halt = C["run"] + 40
gone = abs(track[halt - C["run"]] - track[0])

for f in frames:
    now = cut(f)
    chief.pose(f, *chief_at(f, now))
    key(chief.rig, f, location=CHIEF if now == "check" else CHIEF + Vector((0, -30, 0)), rotation_euler=(0, 0, CHIEF_TURN))
    a, r = cook_at(f, now)
    cook.pose(f, a, r)
    key(cook.rig, f, location=COOK, rotation_euler=(0, 0, COOK_TURN))
    if now != "soup" and now != "run":
        key(cook.rig, f, location=(2.12, -30, 0))
        key(place["trolley"], f, location=(1.52, -30, 0))
    else:
        key(place["trolley"], f, location=(1.94, -.62, 0))
    if now == "run":
        a, r, _ = dad_at(f)
        dad.pose(f, a, r)
        done = min(abs(track[f - C["run"]] - track[0]), gone) / gone
        key(dad.rig, f, location=STOP - face_way * gone * (1 - done), rotation_euler=(0, 0, DAD_TURN + math.radians(58) * ease(f, C["run"] + 22, C["run"] + 44)))
        key(place["door"], f, rotation_euler=(0, 0, -1.6 * ease(f, C["run"] - 6, C["run"] + 6)))
    else:
        dad.pose(f, motion.idle(dad, f, 0), Vector())
        key(dad.rig, f, location=(0, -30, 0), rotation_euler=(0, 0, 0))
        key(place["door"], f, rotation_euler=(0, 0, 0))
    steam[0].at(f, .5 if now != "check" else 0, KETTLE + Vector((0, 0, .06)))
    boil = ease(f, 178, 200)
    steam[1].at(f, boil, MOUTH + Vector((0, .25, .40)))
    stream.at(f, ease(f, 154, 162), ease(f, 180, 190))
    stream2.at(f, ease(f, C["run"] - 8, C["run"]) * (f >= C["run"]), ease(f, 250, 258))
    live = any(z <= f < z + 9 for z in ZAPS) or f >= 252
    for i, o in enumerate(zap):
        key(o, f, hide_render=not live or (f // 2 + i) % 3 != 0)
    bang = ease(f, 258, 284)
    for i, o in enumerate(rays):
        k = bang * (1.6 + .7 * math.sin(i * 2.3)) * (1 + .06 * math.sin(f * 1.7 + i))
        key(o, f, scale=(k + .001,) * 3, hide_render=bang <= 0)
    key(glare, f, scale=((.17 * ease(f, 254, 266) + 1.9 * ease(f, 274, 290) ** 2 + .001),) * 3, hide_render=f < 254)
    fog.default_value = ease(f, 276, 289)
    fog.keyframe_insert("default_value", frame=f)
    u = lambda a_, b_: (f - a_) / (b_ - a_)
    eye, aim, lens = lab.SHOTS["02c"]
    if now == "check":
        v = ease(f, 14, 44)
        shot(cam, f, lerp(eye, (-.62, -2.75, 1.52), v), lerp(aim, (-.95, -1.0, 1.50), v), lens + 3 * v)
    elif now == "soup":
        v = ease(f, C["soup"], C["run"])
        shot(cam, f, lerp((.85, -3.1, 1.45), (1.0, -2.55, 1.50), v), lerp((1.35, 0, 1.36), (1.42, 0, 1.44), v), 34)
    else:
        shot(cam, f, lerp((-.02, -4.4, 1.40), (.06, -3.9, 1.42), u(C["run"], C["stop"])), (.05, 0, 1.22), 30)

for who, n in ((chief, "skip"), (cook, "lunch"), (dad, "madame")):
    name, f = SAY[n]
    motion.speak(who.face, json.load(open(FILM / "sound/board" / (name + ".json")))["letters"], f)
for f, h in ((20, chief), (84, chief), (150, chief), (128, cook), (166, cook), (204, cook), (238, cook), (246, dad)):
    motion.blink(h.face, f)
for f, sc in ((C["run"] - 1, 0), (C["run"], 1), (C["stop"], 1)):
    dad.face.set(f, scared=sc)
for f, one in ((1, 0), (178, 0), (186, 1), (206, 1)):
    cook.face.set(f, one=one)
jumps(cam, cam.data, dad.rig, cook.rig, chief.rig, place["trolley"], place["door"])
render(out, C["stop"], sounds, want)
