"""Scene 12, "He is my dad": blender -b --python scenes/s12.py -- <out dir> [half] [first-last | frame frame ...]
Family Day: the boss sends the robot for Marcel, his daughter stands in the way, Marcel shrinks out of its hand."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import kit, mocap, motion
from heroes import boss, daughter, rtv02, tiebi
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import hall

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#d8b8a0")
s.render.resolution_percentage = 67 if half else 100
place = hall.build()
dad, girl, chief, robot = tiebi.build(), daughter.build(), boss.build(), rtv02.build()
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
WALK, STAND, RUN = (mocap.Move(n) for n in ("104_19", "19_08", "16_35"))
GAIT = rtv02.Gait(robot, WALK)
said = lambda n: json.load(open(FILM / "sound" / f"s12_{n}.json"))["letters"]
C = dict(wide=1, boss=50, come=100, run=196, no=246, dad=322, robot=384, grab=462, floor=572, stop=652)
# Only what will be drawn is posed: a part, or single stills.
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
sounds = [("board/fx/applause", 1, .30), ("board/fx/applause", 78, .30), ("s12_boss", 12, 1.0), ("s12_girl", C["no"] + 12, 1.15), ("s12_robot", C["robot"] + 8, 1.0), ("s12_music", 1, .5)]

DAD, DAD_TURN = Vector((-1.15, 2.1, 0)), math.radians(62)
GIRL, GIRL_TURN = Vector((-.52, 1.72, 0)), math.radians(66)
BOT, BOT_TURN = Vector((.55, 2.75, 0)), math.radians(-68)
CHIEF = Vector((-.20, 5.55, .62))
place["box"].location, place["box"].rotation_euler.z = (1.30, 1.45, 0), math.radians(-24)
SHRINK, TINY = C["grab"] + 46, .085
tilt = lambda a, x=0, z=0: a @ Quaternion((0, 0, 1), z) @ Quaternion((1, 0, 0), x)      # x > 0: chin down

# The sticker lies on the shirt.
bpy.context.view_layer.update()
shirt = lambda x, z: min(h[1].y for o in dad.rig.children if o.type == "MESH" and ".ink" not in o.name for h in [o.ray_cast((x, -1, z), (0, 1, 0))] if h[0])
rows = [(x, z) for z in (1.24, 1.29, 1.34, 1.39) for x in (-.15, -.10, -.05, 0, .05, .10, .15)]
label = kit.picture("sticker", (0, 1), (0, 1), 0, FILM / "sets/hall/sticker.png")
label.data.clear_geometry()
label.data.from_pydata([(x, shirt(x, z) - .008, z) for x, z in rows], [], [(r * 7 + i, r * 7 + i + 1, r * 7 + i + 8, r * 7 + i + 7) for r in range(3) for i in range(6)])
uv = label.data.uv_layers.new()
for loop in label.data.loops:
    i = loop.vertex_index
    uv.data[loop.index].uv = (i % 7 / 6, i // 7 / 3)
dad.skin(label, ["chest"])

REST = {**robot.hang}
RUN_FROM, RUN_LAST = .30, C["no"] - 1
path = [RUN.at(girl, RUN_FROM + (f - C["run"]) / 24)[1].y for f in range(C["run"], C["no"])]


def girl_at(f):
    if f < C["run"]:
        a, r = STAND.at(girl, 1 + f / 24)
        return motion.calm(girl, a, 1), r, Vector((-1.6, -.2, -9)), 0                 # not in the picture yet
    if f < C["no"]:
        a, r = RUN.at(girl, RUN_FROM + (f - C["run"]) / 24)
        return a, r, GIRL + Vector((.15, path[-1] - .1, 0)), math.pi
    w = ease(f, C["no"], C["no"] + 7) + .10 * math.sin(math.pi * ease(f, C["no"] + 4, C["no"] + 14))
    low = ease(f, SHRINK + 14, SHRINK + 40)                                            # her arms sink when he has gone
    a = motion.idle(girl, f, f / 24)
    say = .03 * math.sin((f - C["no"]) * .55) * (C["no"] + 12 < f < C["no"] + 66)
    for sd, k in ((1, "L"), (-1, "R")):
        wide = Vector((sd * 1, -.22, .10 + say)).lerp(Vector((sd * .45, -.1, -1)), max(1 - w, low))
        a["arm." + k], a["fore." + k], a["hand." + k] = wide, wide + Vector((0, -.12, .02)), wide + Vector((0, -.1, .08))
        a["thigh." + k], a["shin." + k] = (sd * .20, -.03, -1), (sd * .17, .05, -1)
    a["head"] = tilt(Quaternion(), -.16 + say * 1.5 + .62 * low, -.10)
    a["chest"] = Quaternion((1, 0, 0), -.05 + .16 * low)
    return a, Vector((0, 0, -.012)), GIRL, GIRL_TURN


def dad_at(f):
    if f >= C["floor"]:
        a, r = RUN.at(dad, .25 + (f - C["floor"] - 22) / 24 * 1.05) if f > C["floor"] + 22 else STAND.at(dad, 2 + f / 24)
        if f <= C["floor"] + 22:
            a = motion.calm(dad, a, .8)
            a["head"] = tilt(a["head"], -.35 * ease(f, C["floor"] + 2, C["floor"] + 12), .5 * math.sin((f - C["floor"]) * .3))
        return a, r, Vector((-.62, 1.10, 0)), math.radians(62 if f <= C["floor"] + 22 else 84)
    a, r = STAND.at(dad, .3 + f / 24 * .6, .02)
    a = motion.calm(dad, a, .9)
    back = ease(f, C["come"] + 30, C["come"] + 80)
    down = ease(f, C["dad"] - 30, C["dad"] + 16)
    a["head"] = tilt(a["head"], .52 * down - .08 * back, -.18 * down)
    a["neck"] = tilt(a["neck"], .22 * down)
    if f < C["no"]:                                                                       # both hands half up: "wait"
        for sd, k in ((1, "L"), (-1, "R")):
            a = motion.touch(dad, f, a, Vector((r.x * .4, r.y * .4, r.z)), k, (sd * .24, -.42, 1.22 + .02 * math.sin(f * .5)), .9 * back, (sd * .1, -.25, 1))
    elif f >= C["dad"]:                                                                   # his hand finds her shoulder
        a = motion.touch(dad, f, a, Vector((r.x * .4, r.y * .4, r.z)), "L", (.10, -.55, 1.03), ease(f, C["dad"] + 8, C["dad"] + 34) * (1 - ease(f, C["grab"] + 8, C["grab"] + 24)), (0, -1, -.25))
    return a, Vector((r.x * .4, r.y * .4, r.z)), DAD, DAD_TURN


def bot_at(f):
    if f < C["run"]:
        t = .9 + (f - C["come"]) / 24 * .62
        a, r = GAIT.at(max(t, .9))
        end = GAIT.at(.9 + (C["run"] - C["come"]) / 24 * .62)[1].y
        back = Matrix.Rotation(math.radians(-88), 3, "Z") @ Vector((0, end, 0))
        return a, r, BOT - back + Vector((.25, 0, 0)), math.radians(-88)
    a, r = dict(REST), Vector((0, 0, .006 * math.sin(f * .12)))
    lift = ease(f, C["robot"] + 40, C["robot"] + 74) * .55 if f < C["grab"] else .55 + .45 * ease(f, C["grab"], SHRINK - 6)
    place_ = Matrix.Translation(BOT) @ Matrix.Rotation(BOT_TURN, 4, "Z")
    goal = place_.inverted() @ (DAD + Vector((.30, .12, 1.30)))
    a["spine"] = Quaternion((1, 0, 0), .20 * lift)
    a = motion.touch(robot, f, a, r, "R", goal, lift, (0, -1, .05), (-.4, .3, -1)) if lift else a
    a["head"] = Quaternion((0, 0, 1), .10 * math.sin(f * .05)) @ Quaternion((1, 0, 0), .34 * ease(f, SHRINK + 14, SHRINK + 34))
    return a, r, BOT, BOT_TURN


def chief_at(f):
    a, r = STAND.at(chief, 4 + f / 24 * .8)
    a = motion.calm(chief, a, 1)
    r = Vector((r.x * .3, r.y * .3, r.z))
    go = ease(f, 6, 22)
    a = motion.touch(chief, f, a, r, "L", (.78, -.22, 1.35), go * (1 - .6 * ease(f, 60, 72)), (1, -.2, .5))
    a = motion.touch(chief, f, a, r, "R", (-.55, -.62, 1.38 + .05 * math.sin(f * .45) * (f > 48)), ease(f, 36, 48), (-.6, -.75, -.05))
    a["head"] = tilt(a["head"], .04 + .05 * math.sin(f * .5) * (12 < f < 84), -.25 * ease(f, 40, 52))
    return a, r, CHIEF, math.radians(-6)


for f in frames:
    now = cut(f)
    for h, at in ((dad, dad_at), (girl, girl_at), (robot, bot_at), (chief, chief_at)):
        a, r, spot, turn = at(f)
        h.pose(f, a, r)
        size = 1 - (1 - TINY) * ease(f, SHRINK, SHRINK + 9) if h is dad else 1
        key(h.rig, f, location=spot, rotation_euler=(0, 0, turn), scale=(size,) * 3)
    u = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    look = {"wide": lambda: (lerp((.05, -3.9, 1.75), (.0, -3.4, 1.7), u), (-.05, 3, 1.42), 30),
            "boss": lambda: (lerp((-.80, 3.45, 1.80), (-.73, 3.75, 1.83), u), (-.27, 5.5, 2.14), 38),
            "come": lambda: (lerp((-2.15, .35, 1.5), (-2.3, .55, 1.5), u), lerp((1.2, 3.0, 1.35), (.7, 2.6, 1.35), u), 30),
            "run": lambda: (lerp((-.10, 3.5, .85), (-.05, 3.9, .95), u), lerp((-.35, -1.2, .75), (-.4, 1.2, .85), u), 32),
            "no": lambda: (lerp((1.05, .72, 1.02), (.80, .88, 1.03), u), lerp((-.62, 1.85, 1.14), (-.60, 1.82, 1.13), u), 36),
            "dad": lambda: (lerp((.42, .52, 1.28), (.30, .64, 1.28), u), lerp((-.88, 1.95, 1.38), (-.88, 1.95, 1.34), u), 40),
            "robot": lambda: (lerp((-.62, .95, 1.10), (-.52, 1.08, 1.12), u), (.52, 2.75, 1.66), 30),
            "grab": lambda: (lerp((.05, -1.35, 1.35), (.0, -1.05, 1.28), ease(f, C["grab"], C["floor"])), lerp((.0, 2.1, 1.12), (-.12, 2.0, 1.0), ease(f, C["grab"], C["floor"])), 33),
            "floor": lambda: (lerp((-.35, .40, .10), (-.18, .42, .11), u), lerp((-.60, 1.12, .10), (-.40, 1.15, .11), u), 32)}[now]()
    shot(cam, f, *look)
    way = {"run": (-.15, -.42, -.95), "no": (-.62, .55, -.62), "dad": (-.62, .55, -.62), "robot": (.55, .62, -.70), "come": (.25, .75, -.75)}.get(now, (-.42, .72, -.75))
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

for i, o in enumerate(o for o in bpy.data.objects if o.instance_type == "COLLECTION"):                    # guests breathe and lean
    x, z = 0, o.rotation_euler.z
    for f in range(1, C["stop"] + 1, 12):
        key(o, f, rotation_euler=(.02 * math.sin(f * .05 + i * 2.1), 0, z + .05 * math.sin(f * .031 + i * 1.3)))

# Faces.
motion.speak(chief.face, said("boss"), 12)
motion.speak(girl.face, said("girl"), C["no"] + 12)
for f, h in ((40, dad), (130, dad), (170, dad), (C["dad"] + 14, dad), (C["dad"] + 44, dad), (C["no"] + 5, girl), (C["no"] + 70, girl), (C["grab"] + 30, girl), (SHRINK + 30, girl), (66, chief)):
    motion.blink(h.face, f)
for f, up in ((1, 0), (C["come"], 0), (C["come"] + 24, 1), (C["no"], 1), (C["dad"], 1), (C["dad"] + 30, .5), (C["grab"], .6), (C["grab"] + 20, 1)):
    dad.face.set(f, up=up)
for f, down, happy in ((1, 0, 0), (C["run"], 1, 0), (SHRINK + 14, 1, 0), (SHRINK + 24, 0, 0), (SHRINK + 36, 0, 1)):
    girl.face.set(f, down=down, happy=happy)
for f, glow in ((1, .6), (C["robot"], .6), (C["robot"] + 8, 1), (C["robot"] + 70, 1), (C["robot"] + 76, .6)):
    rtv02.scan(robot, f, glow=glow)
steps(sounds, WALK, C["come"], C["run"], .9, .62, "fx/heavy", 1.5)
steps(sounds, RUN, C["run"], C["no"], RUN_FROM, 1.0, "fx/step", 1.0)
steps(sounds, RUN, C["floor"] + 23, C["stop"], .25, 1.05, "fx/step", .35)
sounds += [("board/fx/shrink", SHRINK - 3, .55)]
jumps(cam, cam.data, sun, *(h.rig for h in (dad, girl, robot, chief)))
render(out, C["stop"], sounds, want)
