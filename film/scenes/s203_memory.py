"""Film two, scene 3, the memory (203a, 203b): blender -b --python scenes/s203_memory.py -- <out dir> [half] [first-last | frame frame ...]
The laboratory in faded brown. The boss whistles eight notes, the robot goes out; another day he sees Tiebi at the door, stops after five, covers his mouth and smiles: the robot stays on."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import hands, kit, motion
from heroes import boss, rtv02, tiebi
from mathutils import Vector
from s07_people import X, Zt, between, look, moods, where
from s09_common import cutter, parse, put, show, span
from scene import ease, jumps, key, lerp, render, shot
from sets import home, lab
from tune import NOTES
from two_common import reach, stand, to

out, _, half, want = parse(sys.argv)
C = dict(sleep=1, cut=169, stop=281)
s = kit.stage(bg="#8e93ab")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = lab.build()
chief, dad, robot = boss.build(), tiebi.build(), rtv02.build()
sun = kit.sun((.35, .80, -.55), 3)
rtv02.crisp(robot, sun)
moods(dad.face)
cam = kit.camera((0, -4.3, 1.45), (0, 0, 1.28), 34)
frames = span(want, C["stop"])
now, far = cutter(C)
V, R = Vector, math.radians
for o in (place["robot"], place["helmet"], place["trolley"], *place["tables"], *[o for o in bpy.data.objects if "stand" in o.name or "cable" in o.name]):
    show(o, False, 1)

# The colours of an old photograph: grey, warmed, with a fifth of the real colour left; and a dark frame with round corners.
g = s.compositing_node_group = bpy.data.node_groups.new("memory", "CompositorNodeTree")
g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N, L = g.nodes, g.links
grey, warm, mix = (N.new("ShaderNodeVectorMath") for _ in range(3))
grey.operation, warm.operation, mix.operation = "DOT_PRODUCT", "MULTIPLY_ADD", "MULTIPLY_ADD"
layers = N.new("CompositorNodeRLayers")
L.new(layers.outputs["Image"], grey.inputs[0]), L.new(grey.outputs["Value"], warm.inputs[0]), L.new(layers.outputs["Image"], mix.inputs[0]), L.new(warm.outputs[0], mix.inputs[2]), L.new(mix.outputs[0], N.new("NodeGroupOutput").inputs[0])
grey.inputs[1].default_value, warm.inputs[1].default_value, warm.inputs[2].default_value, mix.inputs[1].default_value = (.34, .52, .14), (1.12, .80, .47), (.035, .022, .010), (.24, .20, .16)
wide, high = .2 * 18 / 38, .2 * 18 / 38 * 9 / 16
rim, edge = [], []
for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
    for i in range(9):
        a = math.pi / 2 * (q + i / 8)
        rim.append((sx * (wide * .965 - .012) + .012 * math.cos(a), sy * (high * .945 - .012) + .012 * math.sin(a), -.2))
        edge.append((sx * wide * 1.2, sy * high * 1.2, -.2))
n = len(rim)
frame_ = kit.mesh("frame", (rim + edge, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), kit.flat("frame", kit.hexc("#2a1c12"), glow=True), False)
frame_.parent, frame_.visible_shadow = cam, False

# The notes: made of light, they fly from his lips to the robot.
glow = kit.flat("note", kit.hexc("#fff1b8"), glow=True)
START = [sum(l for _, l in NOTES[:i]) for i in range(8)]
notes = [home.group(f"note{i}", lambda: kit.ink_outline(kit.mesh("note", home.join([kit.ball((0, 0, 0), (.040, .020, .030)), kit.tube([(.034, 0, .01, .0075, .0075), (.034, 0, .17, .0075, .0075)], 4, 8),
                                                                                    kit.tube([(.034, 0, .165, .012, .009), (.075, 0, .125, .012, .009), (.078, 0, .075, .005, .005)], 8, 8, (0, 1, 0))]), glow), .005)) for i in range(8)]
for p in notes:
    for o in p.children_recursive:
        o.visible_shadow = False
FULL, HALF_ = 69, C["cut"] + 8                                            # where the two tunes begin
FLY = 20
SEEN = HALF_ + 36                                                         # he sees Tiebi during the fifth note
HUSH = HALF_ + 48

# The doorway of the second shot: a piece of wall at the left edge, Tiebi looks round it.
jamb = home.group("jamb", lambda: (kit.box("piece", (-1.62, -.98), (-2.12, -2.00), (0, 3.6), bpy.data.materials.get("wall") or kit.toon("piece", kit.hexc("#8e93ab"), kit.hexc("#6c7088"))),
                                   kit.box("post", (-.98, -.90), (-2.16, -1.96), (0, 3.6), kit.toon("post", kit.hexc("#6a6e84"), kit.hexc("#50546a")))))
for o in jamb.children_recursive:
    o.visible_shadow = False
kit.clean_light()
LIPS = [V(v.co) for v in chief.face.parts["mouth"].data.vertices]
LIPS = sum(LIPS, V()) / len(LIPS)
CHIEF = {"sleep": V((-.98, -.70, 0)), "cut": V((-.12, -.62, 0))}
ROBOT = {"sleep": V((.88, -.30, 0)), "cut": V((1.30, .25, 0))}
DAD = V((-.90, -1.55, 0))
FACE_D = V((-.80, -1.75, 1.62))


def whistles(f):
    """1 while a note sounds."""
    t = (f - (FULL if now(f) == "sleep" else HALF_)) / 24
    return max((1 for a, (_, l) in zip(START, NOTES[:8 if now(f) == "sleep" else 5]) if a <= t < a + l - .04), default=0)


for f in frames:
    nn, u, t = now(f), far(f), f - C[now(f)]
    show(jamb, nn == "cut", f)
    # The boss.
    spot = CHIEF[nn]
    turn = R(52) if nn == "sleep" else R(46) - R(62) * ease(f, SEEN + 6, SEEN + 22)
    Wd = where(spot, turn)
    eyes = ROBOT[nn] + V((0, -.2 if nn == "sleep" else -.75, 1.95))
    aim = eyes if nn == "sleep" else between(f, [(1, eyes), (SEEN, FACE_D), (HUSH + 26, V((-.75, -2.8, 1.6)))], 10)
    beat = whistles(f)
    a, r = stand(chief, f, Wd, aim, -.02 + .03 * math.sin(f * .30) * beat, 1, .95)
    a["head"] = a["head"] @ X(-.06 * beat)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(chief, k, hold=.5)
    behind = 1 if nn == "sleep" else 1 - ease(f, HUSH - 8, HUSH + 2)          # hands on his back
    for sd, k in ((1, "L"), (-1, "R")):
        a = motion.touch(chief, f, a, r, k, (-sd * .02, .20, .98 + .03 * sd), behind if k == "R" or nn == "sleep" else 1, (-sd, .10, -.25), (sd, 1, -.3), palm=(0, 1, 0))
    if nn == "cut":
        head = chief.pose(f, a, r)["head"] @ chief.rest["head"].inverted()
        up, away = ease(f, HUSH - 8, HUSH + 1), ease(f, HUSH + 20, HUSH + 31)
        hands.shape(chief, "R", hold=.35 * up, point=away * .6)
        goal = head @ (LIPS + V((.115, -.040, .012))).lerp(LIPS + V((-.03, -.05, -.125)), away)
        a = motion.touch(chief, f, a, r, "R", goal, up, head.to_3x3() @ V((.85, .1, .45)), (-1, .1, -.8), palm=head.to_3x3() @ V((0, 1, 0)))
    M, Wd = put(chief, f, a, r, spot, turn)
    mouth = Wd @ (M["head"] @ chief.rest["head"].inverted() @ LIPS)
    # The robot: three notes more, and it sleeps.
    arrive = lambda i: FULL + START[i] * 24 + FLY
    off = [ease(f, arrive(i) - 2, arrive(i) + 3) for i in (5, 6, 7)] if nn == "sleep" else [0, 0, 0]
    sink = ease(f, arrive(7) - 2, arrive(7) + 18) if nn == "sleep" else 0
    curious = .16 * ease(f, HUSH, HUSH + 14) if nn == "cut" else 0
    b, q = dict(robot.hang), V((0, 0, .006 * math.sin(f * .12) * (1 - sink) - .03 * sink))
    b["spine"], b["chest"] = X(.10 * sink), X(.16 * sink)
    b.update(motion.planted(robot, q))
    r_turn = R(-34) if nn == "sleep" else R(-30)
    b = look(robot, b, q, where(ROBOT[nn], r_turn), CHIEF[nn] + V((0, -.2, 1.65)), (1 - sink) * .8, 1.0, 0)
    b["head"] = b["head"] @ X(.42 * sink + .04 * sum(off)) @ Zt(0)
    Mr, Wr = put(robot, f, b, q, ROBOT[nn], r_turn)
    dip = .55 * sum(math.exp(-((f - HALF_ - START[i] * 24 - FLY) / 4) ** 2) for i in range(5)) if nn == "cut" else 0      # the five make it blink, no more
    rtv02.scan(robot, f, glow=max(0, 1 - sum(off) / 3 - min(dip, .7)), spot=-.3 + .5 * math.sin(f * .07) if sink == 0 else 0, point=1)
    ear = Wr @ Mr["head"].to_translation() + V((-.30, -.30, .20))
    # Tiebi looks in.
    if nn == "cut":
        near = ease(t, 6, 26)
        d_spot, d_turn = DAD + V((-.42, .10, 0)) * (1 - near), R(66)
        Wt = where(d_spot, d_turn)
        a, r = stand(dad, f, Wt, CHIEF["cut"] + V((0, -.1, 1.62)), .05, 2)
        hands.shape(dad, "R", hold=.6)
        a = reach(dad, f, a, r, Wt, "R", V((-.86, -1.93, 1.24)), near, (.35, -.55, .75), (-.2, -1, .1), pole=(-.6, .2, -1))
        put(dad, f, a, r, d_spot, d_turn)
    else:
        key(dad.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
    first, count = (FULL, 8) if nn == "sleep" else (HALF_, 5)
    for i, o in enumerate(notes):
        w = (f - first - START[i] * 24) / FLY if i < count else -1
        on = 0 <= w <= (1 if nn == "sleep" or i < 4 else 1.7)
        if nn == "cut" and i == 4:                                           # the fifth hangs in the air and goes out
            w = min(w, .5 + .12 * max(w - .5, 0))
        gone = (f - first - START[i] * 24) / FLY
        p = mouth.lerp(ear, w) + V((0, -.12, (.07 + .014 * (NOTES[i][0] - 67)) * math.sin(math.pi * min(max(w, 0), 1)) + .02 * math.sin(f * .5 + i)))
        size = 1.25 * ease(gone, 0, .2) * (1 - (ease(gone, .85, 1) if not (nn == "cut" and i == 4) else ease(gone, 1.3, 1.7)))
        key(o, f, location=p, rotation_euler=(0, .25 * math.sin(f * .3 + i), 0), scale=(max(size, .001),) * 3)
        show(o, on, f)
    eye, target, lens = {"sleep": lambda: (lerp((-.10, -4.75, 1.50), (.02, -4.25, 1.50), u), (0, 0, 1.42), 38),
                         "cut": lambda: (lerp((-.05, -4.45, 1.55), (-.12, -4.10, 1.56), u), (.16, 0, 1.46), 40)}[nn]()
    shot(cam, f, eye, target, lens)
    key(frame_, f, scale=(38 / lens, 38 / lens, 1))
    chief.face.set(f, o=.95 * beat, cold=.85 * beat if beat else 0)

for f, v in ((1, 0), (SEEN + 1, 0), (SEEN + 7, .8), (HUSH + 12, .8), (HUSH + 22, 0)):
    chief.face.set(f, up=v)
dad.face.set(1, laugh=0, smile=0, sad=0)
dad.face.set(C["cut"], up=.6)
for h, at in ((chief, (16, 44, 66, HUSH + 12, HUSH + 44)), (dad, (C["cut"] + 40, C["cut"] + 86))):
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, frame_, chief.rig, dad.rig, robot.rig, *notes)
render(out, C["stop"] - 1, [("fx/hall", 1, .3), ("fx/hall", 180, .3), ("board/203a_0", 8, 1.0), ("board/fx/tune_full", FULL, .7), ("board/fx/off", round(FULL + START[7] * 24 + FLY), .4), ("fx/beep", 30, .15), ("board/fx/tune_cut", HALF_, .8), ("fx/step", C["cut"] + 10, .3), ("fx/beep", HUSH + 16, .4)], want)
