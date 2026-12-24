"""Scene 4, the deal (04b-04e): blender -b --python scenes/s04_deal.py -- <out dir> [half] [first-last | frame frame ...]
An arm makes Marcel an ITEM; the screen offers his way home for the other three; he presses, and his badge tells the robot where to look."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import hands, kit, motion, things
from heroes import tiebi
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import lobby
from spark import Spark

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#0a1430", night=lobby.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = lobby.build([FILM / "board/pics/04cc.png"])
for o in bpy.data.objects:
    if o.parent is None and o.name.split(".")[0] in ("seat", "stem", "leg", "back", "pen pot", "pencil"):
        o.location.y -= 30                                             # he stands: no chair behind the desk
dad = tiebi.build()
badge = things.wear(dad, things.badge(), .085, 1.46)
label = things.stick(dad, "T-04")
wallet = things.give(dad, things.wallet(), "L", "card")
wallet.matrix_basis = wallet.matrix_basis @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((.03, 0, .015))
arm, button = things.stamp(), things.button("")
cam = kit.camera((0, -5, 1.5), (0, 0, 1.4), 40)
C = dict(stamp=1, screen=146, offer=186, choice=256, spark=356, stop=416)
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
DESK = Vector((1.72, 1.34, 0))
TURN = dict(stamp=.62, screen=-.35, offer=-.35, choice=.10, spark=.30)
SLAP, PRESS, FLY = 14, C["choice"] + 78, C["spark"] + 10
FORGIVE = C["choice"] + 40
ARM = Vector((2.62, .36, 1.03))
BUTTON = Vector((1.78, .66, 1.03))
button.location, button.scale = BUTTON, (.85,) * 3
arm.location = ARM
local = lambda p, now: Quaternion((0, 0, 1), -TURN[now]) @ (Vector(p) - DESK)


def reach_arm(f, p, level=0.0):
    """Bend the arm so that the face of its stamp comes to p (world); level: how far the stamp looks down."""
    d = p - ARM
    flat = math.hypot(d.x, d.y) - .200 * math.cos(level)
    high = d.z - .34 + .200 * math.sin(level)
    D = min(math.hypot(flat, high), 1.175)
    a = math.atan2(high, flat) + math.acos((.62 ** 2 + D * D - .56 ** 2) / (2 * .62 * D))
    down = math.atan2(.62 * math.sin(a) - high, flat - .62 * math.cos(a))
    key(arm["base"], f, rotation_euler=(0, 0, math.atan2(d.x, -d.y)))
    for part, v in (("lower", math.pi / 2 - a), ("upper", down - (math.pi / 2 - a)), ("head", level - down)):
        key(arm[part], f, rotation_euler=(v, 0, 0))


def dad_at(f, now):
    a, r = motion.idle(dad, f, f / 24, 1.0), Vector()
    t = f - C[now]
    for k in "LR":
        hands.shape(dad, k)
    if now == "stamp":
        hit = math.exp(-max(f - SLAP, 0) * .16) * (f >= SLAP)
        r = Vector((0, .05 * hit, 0))
        a.update(motion.planted(dad, r))
        a["spine"], a["chest"] = X(-.10 * hit), X(-.16 * hit)
        see = ease(f, SLAP + 16, SLAP + 30) - ease(f, 104, 116)       # down at the sticker, then after the arm, insulted
        a["head"] = X(.10 - .30 * hit + .38 * see) @ Zt(.25 * ease(f, 106, 118))
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=.9 * hit, fist=.8 * ease(f, 92, 108))
            a["arm." + k] = Quaternion((0, 1, 0), 0) @ Vector((sd * (.24 + .35 * hit), -.06 - .3 * hit, -1))
            a["fore." + k] = (sd * (.12 + .3 * hit), -.35 - .5 * hit, -1)
    elif now in ("screen", "offer"):
        a["head"] = X(.16) @ Zt(.12 * math.sin(t * .07))
    elif now == "choice":
        look = ease(t, 0, 4) - ease(t, 30, 42)                        # at the photo, then at the button
        a["chest"] = X(.10 + .05 * ease(t, 60, 78))
        a["head"] = Zt(.42 * look - .10 * (1 - look)) @ X(.14 + .20 * (1 - look) + .10 * ease(f, PRESS, PRESS + 10))
        hands.shape(dad, "L", hold=1)
        a = motion.touch(dad, f, a, r, "L", (.40, -.30, 1.40), 1, (.90, -.30, .30), (.8, .3, -1), palm=(.15, -1, .15))
        cap = local(BUTTON + Vector((.0, .02, .118 * .85)), now)
        low = ease(f, PRESS - 8, PRESS)
        shake = .006 * math.sin(f * 1.7) * (1 - low)
        hands.shape(dad, "R", open=.35)
        a = motion.touch(dad, f, a, r, "R", cap + Vector((shake, -.03, .10 * (1 - low) - .018 * low + .02)), ease(t, 8, 30), (.10, -1, -.18), (-.8, .3, -.4), palm=(0, 0, -1))
    else:
        up = ease(f, FLY, FLY + 9)
        a["spine"], a["chest"] = X(-.05 * up), X(-.12 * up)
        a["neck"], a["head"] = X(.20 * (1 - up) - .20 * up), X(.26 * (1 - up) - .42 * up)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(dad, k, open=up)
            a["arm." + k], a["fore." + k] = (sd * (.24 + .40 * up), -.05 - .15 * up, -1), (sd * (.08 + .42 * up), -.30 - .5 * up, -1 + .45 * up)
    return a, r


for f in frames:
    now = cut(f)
    dad.pose(f, *dad_at(f, now))
    key(dad.rig, f, location=DESK - Vector((0, 30 * (now == "offer"), 0)), rotation_euler=(0, 0, TURN[now]))
    chest = DESK + Quaternion((0, 0, 1), TURN["stamp"]) @ Vector((0, -.165, 1.31))
    away = ARM + Vector((-.10, .25, .62))
    if now == "stamp":
        hit = ease(f, 5, SLAP) if f <= SLAP else 1 - ease(f, SLAP + 5, SLAP + 26)
        reach_arm(f, away.lerp(chest, hit), .35 * (1 - hit))
    else:
        reach_arm(f, away, .35)
    key(arm, f, location=ARM if now in ("stamp", "spark") else ARM - Vector((0, 30, 0)))
    key(button, f, location=BUTTON - Vector((0, 0 if now in ("choice", "spark") else 30, 0)))
    v = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    if now == "stamp":
        shot(cam, f, lerp((2.55, -1.75, 1.52), (2.45, -1.45, 1.50), v), lerp((1.92, 1.3, 1.38), (1.88, 1.3, 1.40), v), 38)
    elif now == "screen":
        shot(cam, f, lerp((2.95, 2.25, 1.72), (2.80, 2.05, 1.68), v), lerp((1.58, .5, 1.44), (1.52, .5, 1.44), v), 36)
    elif now == "offer":
        t = f - C["offer"]                                             # "Bring back three" is the left sign, "Go home" the right one
        mid, along, away_ = Vector((1.35, .42, 1.43)), Vector((-math.cos(.35), math.sin(.35), 0)), Vector((math.sin(.35), math.cos(.35), .02))
        x = -.165 * ease(t, 22, 32) + .330 * ease(t, 43, 53)
        near = ease(t, 22, 32)
        p = mid + along * x + Vector((0, 0, .035 * near))
        shot(cam, f, p + away_ * (.74 - .24 * near), p, 40)
    elif now == "choice":
        shot(cam, f, lerp((2.20, -.62, 1.74), (2.12, -.48, 1.72), v), (1.80, 1.3, 1.32), 32)
    else:
        shot(cam, f, lerp((2.35, -1.55, 1.30), (2.30, -1.35, 1.25), v), lerp((1.80, 1.3, 1.62), (1.80, 1.3, 1.85), ease(f, FLY, FLY + 14)), 26)

for o in label.children_recursive + [label]:
    for f, off in ((1, True), (SLAP + 1, False)):
        key(o, f, hide_render=off)
for o in wallet.children_recursive:
    for f, off in ((1, True), (C["choice"], False), (C["spark"], True)):
        key(o, f, hide_render=off)
cap = button["cap"]
top = cap.location.copy()
for f in range(PRESS - 3, PRESS + 14):
    key(cap, f, location=top - Vector((0, 0, .035 * (ease(f, PRESS - 2, PRESS) - ease(f, PRESS + 9, PRESS + 13)))))

s.frame_set(max(FLY, 1)) if not want or "-" in want[0] else None
start = DESK + Quaternion((0, 0, 1), TURN["spark"]) @ Vector((.085, -.20, 1.47))
spark = Spark([start.lerp(Vector((start.x + .10, start.y - .05, 4.6)), t / 30) for t in range(31)], .005)
for f in frames:
    if f >= C["spark"] - 1:
        spark.at(f, max(0, (f - FLY) / 16) ** 1.5 if f < FLY + 16 else 1, cam, tail=ease(f, FLY + 18, FLY + 40), head=ease(f, C["spark"] + 1, FLY))
    else:
        spark.at(f, 0, cam, head=0)

motion.speak(dad.face, json.load(open(FILM / "sound/board/04d_0.json"))["letters"], FORGIVE)
for f in (60, 100, C["screen"] + 20, C["choice"] + 34, C["choice"] + 70, FLY + 34):
    motion.blink(dad.face, f)
for f, down, scared, tender in ((1, 0, 0, 0), (SLAP - 1, 0, 0, 0), (SLAP, 0, 1, 0), (SLAP + 12, 0, 1, 0), (SLAP + 20, 1, 0, 0), (C["choice"] - 1, 1, 0, 0), (C["choice"], 0, 0, 1), (C["choice"] + 34, 0, 0, 1), (C["choice"] + 44, 0, .45, .3), (FLY, 0, .3, .2), (FLY + 6, 0, 1, 0)):
    dad.face.set(f, down=down, scared=scared, tender=tender)
jumps(cam, cam.data, dad.rig, arm, button)
sounds = [("board/music/lonely", 1, .30), ("fx/hall", 1, .6), ("board/fx/slap", SLAP, .8), ("board/04b_0", SLAP + 10, 1.0), ("board/04cc_0", C["offer"], 1.0),
          ("board/04d_0", FORGIVE, 1.0), ("board/fx/button", PRESS, .7), ("board/fx/spark", FLY, .8)]
render(out, C["stop"], sounds, want)
