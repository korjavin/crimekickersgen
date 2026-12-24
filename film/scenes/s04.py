"""Scene 4, "T-04": blender -b --python scenes/s04.py -- <out dir> [half] [first-last | frame frame ...]
Writes <out dir>/sound.json for mix.py. Night, security desk. Metres and frames (24 a second)."""
import json, math, os, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import kit, mocap, motion
from heroes import rtv02, tiebi
from kit import box, hexc
from mathutils import Matrix, Vector
from sets import lobby

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#0a1430", night=lobby.NIGHT)
s.render.resolution_percentage = 50 if half else 100
place = lobby.build(sorted((FILM / "scenes" / "s04").glob("*.png")))
h, robot = tiebi.build(), rtv02.build()
badge = box("badge", (-.030, .030), (.0, .088), (-.0015, .0015), kit.toon("badge", hexc("#f3eee0")), .003)
stripe = box("badge stripe", (-.030, .030), (.055, .07), (-.0019, .0019), kit.toon("badge stripe", hexc("#f0a631")), 0)
stripe.parent = badge

WALK, STAND = mocap.Move("104_19"), mocap.Move("19_08")
GAIT = rtv02.Gait(robot, WALK)
LINE = json.load(open(FILM / "sound" / "s04_tiebi.json"))["letters"]
sounds = [("fx/hall", 1, .9), ("fx/hall", 440, .9), ("fx/hall", 880, .9)]
CUTS = dict(enter=1, badge=146, through=212, desk=292, record=436, face=606, choice=736, robot=888, end=1112, stop=1232)
C = CUTS
ease = lambda f, a, b: kit.smoothstep(min(max((f - a) / (b - a), 0), 1))
lerp = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
cam = kit.camera((0, -5, 1.5), (0, 0, 1.4))


def key(o, f, **fields):
    for k, v in fields.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


def shot(f, eye, target, lens):
    kit.aim_camera(cam, eye, target)
    key(cam, f, location=cam.location, rotation_euler=cam.rotation_euler)
    key(cam.data, f, lens=lens)


def steps(move, a, b, start, speed=1.0, name="fx/step", loud=1.0):
    """A sound each time a foot comes down between frames a and b."""
    was, last = {}, -99
    for f in range(a, b):
        p = move._frame(min(round((start + (f - a) / 24 * speed) * move.fps), len(move.data) - 1))[1]
        for k in ("LeftFoot", "RightFoot"):
            low = p[k].z < 1.0
            if low and was.get(k) is False and f - last > 8:          # a foot may tremble as it lands
                sounds.append((name, f, loud))
                last = f
            was[k] = low


READER = Vector((-1.95, .20, 1.17))
DESK, TURN = (1.72, 1.38, 0), math.radians(-20)
SWIPE = C["badge"] + 34                                            # the badge touches the reader
SAY = C["desk"] + 40
PRESS = C["choice"] + 118


def tiebi_at(f):
    """Pose, place and turn of the hero."""
    if f < C["badge"]:
        aims, root = WALK.at(h, .55 + (f - 1) / 24, .15)
        return aims, root, (-2.32, -5.05, 0), math.pi
    if f < C["through"]:
        aims, root = WALK.at(h, 0, .1)
        spot = Vector((-2.22, -.50, 0))
        d = READER - spot
        goal = (-d.x, -d.y + .075, d.z)                            # seen from the hero, who faces +Y; the card is longer than the fingers
        w = ease(f, C["badge"] + 6, SWIPE) - ease(f, SWIPE + 14, SWIPE + 32)
        return motion.touch(h, f, motion.calm(h, aims, .8), root, "R", goal, w), root, spot, math.pi
    if f < C["desk"]:
        aims, root = WALK.at(h, .75 + (f - C["through"]) / 24, .15)
        return aims, root, (-2.42, -.55, 0), math.pi
    aims, root = STAND.at(h, .3 + (f - C["desk"]) / 24 * .6, .02 if f < C["end"] else .02 + .2 * ease(f, C["end"] + 16, C["end"] + 34))
    return motion.calm(h, aims, .85), Vector((root.x * .5, root.y * .5, root.z)), DESK, TURN


for f in range(1, C["stop"] + 1):
    aims, root, spot, turn = tiebi_at(f)
    M = h.pose(f, aims, root)
    key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
    held = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z") @ M["hand.R"]
    reach = (Vector(h.joints["hand.R"][1]) - Vector(h.joints["hand.R"][0])).length
    m = held @ Matrix.Translation((0, reach * .82, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    key(badge, f, location=m.to_translation(), rotation_euler=m.to_euler(), hide_render=f >= C["through"])
    stripe.hide_render = f >= C["through"]
    stripe.keyframe_insert("hide_render", frame=f)

    # Cameras.
    if f < C["badge"]:
        u = ease(f, 1, C["badge"])
        shot(f, lerp((.75, -6.4, 1.5), (.35, -5.7, 1.5), u), lerp((-1.0, 0, 1.4), (-1.15, 0, 1.3), u), 27)
    elif f < C["through"]:
        shot(f, (-1.25, -1.0, 1.52), (-2.05, .12, 1.13), 42)
    elif f < C["desk"]:
        u = ease(f, C["through"], C["desk"])
        shot(f, (-1.2, 4.0 + .5 * u, 1.35), (-2.1, 0, 1.2), 32)
    elif f < C["record"]:
        u = (f - C["desk"]) / (C["record"] - C["desk"])
        shot(f, lerp((2.75, -1.5, 1.62), (2.65, -1.2, 1.62), u), (1.55, 1.3, 1.48), 40)
    elif f < C["face"] or C["choice"] <= f < C["robot"]:
        a, b = (C["record"], C["face"]) if f < C["face"] else (C["choice"], C["robot"])
        mid, out_way = Vector((1.35, .42, 1.43)), Vector((math.sin(.35), math.cos(.35), .10))
        shot(f, mid + out_way * (1.02 - .2 * (f - a) / (b - a)), mid, 40)
    elif f < C["choice"]:
        u = (f - C["face"]) / (C["choice"] - C["face"])
        shot(f, lerp((2.0, .02, 1.58), (1.97, .14, 1.58), u), (1.74, 1.38, 1.60), 55)
    elif f < C["end"]:
        u = ease(f, C["robot"], C["end"])
        shot(f, lerp((2.42, .60, 1.60), (2.36, .70, 1.60), u), lerp((.62, 4, 1.42), (.72, 4, 1.42), u), 33)
    else:
        u = (f - C["end"]) / (C["stop"] - C["end"])
        shot(f, lerp((1.95, .10, 1.57), (1.90, .30, 1.58), u), (1.74, 1.38, 1.61), 55)

# Gate: green light, then the bar gives way.
light = place["gate_light"].node_tree.nodes
light = next(n for n in light if n.type == "EMISSION").inputs[0]
for f, c in ((1, "#ff5a3c"), (SWIPE, "#8dff4a")):
    light.default_value = (*hexc(c), 1)
    light.keyframe_insert("default_value", frame=f)
waves = next(n for n in place["reader"].node_tree.nodes if n.type == "EMISSION").inputs[0]
for f, c in ((1, "#6fd0ff"), (SWIPE, "#8dff4a"), (C["desk"], "#6fd0ff")):
    waves.default_value = (*hexc(c), 1)
    waves.keyframe_insert("default_value", frame=f)
place["arm"].rotation_mode = "QUATERNION"
axis = Vector((1, 0, -1)).normalized()
for f in range(C["through"], C["desk"]):
    key(place["arm"], f, rotation_quaternion=Matrix.Rotation(-ease(f, C["through"] + 8, C["through"] + 40) * 2 * math.pi / 3, 3, axis).to_quaternion())
sounds += [("fx/beep", SWIPE, .35), ("fx/gate", C["through"] + 10, .5)]

# Monitor.
pages = [(1, 0), (C["record"] + 20, 1), (C["record"] + 44, 2), (C["record"] + 92, 3), (C["record"] + 116, 4), (C["choice"] + 10, 5), (PRESS, 6)]
for i, p in enumerate(place["screens"]):
    for f, n in pages:
        key(p, f, hide_render=n != i)
sounds += [("fx/blip", f, .22) for f, n in pages[1:6]] + [("fx/key", PRESS, .6)]

# Robot: from the dark hall to the doors.
R0, R1 = C["robot"] + 44, C["end"]
a, b = Vector((-2.0, 5.2, 0)), Vector((-1.0, 10.2, 0))
turn = math.atan2(b.x - a.x, -(b.y - a.y))
robot.rig.rotation_euler.z = turn
robot.rig.location = a
for f in range(R0, R1 + 1):
    aims, root = GAIT.at(1.2 + (f - R0) / 24 * .56)
    robot.pose(f, aims, root)
for o in robot.rig.children_recursive:
    for f, hide in ((1, True), (C["robot"], False), (C["end"], True)):
        if o.name.split(".")[-1] != "still":
            key(o, f, hide_render=hide)
for i, o in enumerate(place["doors"]):
    side = -1 if i == 0 else 1
    for f in range(R0 + 66, R0 + 107):
        key(o, f, location=(side * 1.15 * ease(f, R0 + 66, R0 + 106), 0, 0))
sounds.append(("fx/doors", R0 + 66, .35))
steps(WALK, R0, R1, 1.2, .56, "fx/heavy", 1.6)
steps(WALK, 1, C["badge"], .55)
steps(WALK, C["through"], C["desk"], .75)

# Face and voices.
for f in (170, 330, 372, 416, 640, 700, 930, 1010, 1070, 1130, 1190):
    motion.blink(h.face, f)
motion.speak(h.face, LINE, SAY)
for f, up, down in ((1, 0, 0), (SAY - 8, 0, 0), (SAY, .8, 0), (C["record"] - 1, .4, 0), (C["face"], .3, 0), (C["face"] + 60, 0, 0), (C["end"] + 14, 0, 0), (C["end"] + 34, 0, 1)):
    h.face.set(f, up=up, down=down)
sounds += [("s04_tiebi", SAY, 1.0), ("s04_narrator", C["face"] + 52, 1.5)]

for o in (h.rig, cam, badge, cam.data, place["arm"], place["gate_light"].node_tree, place["reader"].node_tree):   # a cut is a jump, not a glide
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in c.keyframe_points:
            p.interpolation = "CONSTANT"

os.makedirs(out, exist_ok=True)
json.dump({"frames": C["stop"], "sounds": sounds}, open(out + "/sound.json", "w"))
s.frame_start, s.frame_end = 1, C["stop"]
if want and "-" in want[0] or not want:
    if want:
        s.frame_start, s.frame_end = map(int, want[0].split("-"))
    s.render.filepath = out + "/f_"
    bpy.ops.render.render(animation=True)
else:
    for f in map(int, want):
        kit.shoot(f"{out}/still_{f:04d}.png", f)
