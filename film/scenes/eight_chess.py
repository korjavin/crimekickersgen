"""Part 8, scene 804, board beats 190–193. 193 frames at 24 fps.

blender -b --python-exit-code 1 --python scenes/eight_chess.py -- DIR [half] [1-193 | frame ...]
The mix comes from the approved board starting on 190. Pawn push, getting up
to change seats, the magnetic reply and Roti's first unguarded smile.
"""

import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Quaternion
from mathutils import Vector as V
from s07_people import X, Yt, Zt, seated, where
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import roti, rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_lab as lab

STOP = 193
out, _, half, want = parse(sys.argv)
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#172f45")
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.68, -1), 2.65)
cam = kit.camera((0, -3, 1.4), (0, 0, 1.13), 43)
pieces = lab.build()
# Nested pulses make the gap between a metal chess piece and the palm readable.
field = [
    lab.mesh(rtv02.torus((0, 0, 0), 0.021, 0.002, (0, 0, 1)), "*#ffc127")
    for _ in range(3)
]
inventor = roti.build()
unit = rtv02.build()
rtv02.crisp(unit)
white = (-0.673, 0, 0)
black = (0.746, 0, 0)
halfturn = math.pi / 2
W = where(white, halfturn)
B = where(black, -halfturn)
sq = lab.square


def arm(h, a, m, k, wrist, pole):
    def size(n):
        j = h.joints[n + "." + k]
        return (V(j[1]) - V(j[0])).length

    shoulder = m["arm." + k].translation
    hi, lo = kit.reach(shoulder, wrist, size("arm"), size("fore"), pole)
    a["arm." + k] = hi
    a["fore." + k] = lo
    return (shoulder + hi + lo - wrist).length


def player(f, pawn):
    h = inventor
    rise = ease(f, 56, 94) - ease(f, 140, 175)
    turn = ease(f, 49, 81) - ease(f, 111, 135)
    dip = ease(f, 42, 61) - ease(f, 62, 83)
    push = 1 - ease(f, 32, 55)
    smile = ease(f, 143, 169)
    amazed = ease(f, 117, 129) - ease(f, 144, 167)
    lift = ease(f, 129, 148)
    lean = 0.07 + 0.30 * push + 0.27 * dip + 0.062 * rise + 0.012 * math.sin(f * 0.115)
    a, r = seated(h, motion.idle(h, f, f / 24), 0.495, 0.19)
    r.z += 0.295 * rise
    r.y -= 0.088 * rise
    # Hold the feet under the knees as he begins to stand.
    for sign, k in ((1, "L"), (-1, "R")):
        foot = V((sign * 0.207, -0.331, 0.097))
        hip = V(h.joints["thigh." + k][0]) + r
        a["thigh." + k], a["shin." + k] = kit.reach(
            hip, foot, 0.472, 0.438, (sign * 0.37, -1, 0)
        )
    yaw = -0.48 * turn
    a["spine"] = Zt(yaw * 0.35) @ X(lean * 0.68)
    a["chest"] = Zt(yaw) @ X(lean)
    a["neck"] = Zt(yaw * 0.86) @ X(0.21 - 0.2 * lift)
    a["head"] = (
        Zt(-0.135 - 0.65 * turn - 0.12 * amazed + 0.1 * lift)
        @ X(0.47 - 0.54 * lift - 0.15 * turn + 0.028 * math.sin(f * 0.11))
        @ Yt(0.102 * amazed - 0.075 * smile)
    )
    hands.shape(h, "R", point=push, open=0.69 * (1 - push))
    hands.shape(h, "L", open=0.68)
    m = h.pose(f, a, r)
    # Right index fingertip contacts the rear of the pawn cap, never the base.
    direction = V((0.15, -0.63, -0.76)).normalized()
    palm = V((0.0, 0.76, -0.63))
    hand = hands.turned(h, "R", direction, palm)
    offset = V()
    rot = hand.copy()
    for i in range(3):
        bone = f"index{i}.R"
        o, t, _ = h.joints[bone]
        if i == 0:
            offset = rot @ (V(o) - V(h.joints["hand.R"][0]))
        rot = rot @ h.bend[bone]
        offset += rot @ (V(t) - V(o))
    release = ease(f, 26, 38)
    target = W.inverted() @ (
        pawn
        + V(
            (
                -0.019 - 0.022 * release,
                -0.001,
                0.061 + 0.097 * release + 0.065 * (1 - ease(f, 1, 11)),
            )
        )
    )
    wrist = target - offset
    for sign, k in ((1, "L"), (-1, "R")):
        rest = V((sign * 0.348, -0.087, 0.746 + 0.083 * rise))
        arm(h, a, m, k, rest, (sign * 0.6, 0.9, -0.6))
        a = motion.wrist(h, a, k, (0, -1, -0.045), (-sign * 0.31, 0, -1))
    reach = dict(a)
    err = arm(h, reach, m, "R", wrist, (-0.85, 0.35, -0.67))
    reach = motion.wrist(h, reach, "R", direction, palm)
    a = motion.mix(h, (a, r), (reach, r), push)[0]
    if 0 < push < 1:
        arc = V((-0.348, -0.087, 0.746 + 0.083 * rise)).lerp(wrist, push)
        arc.z += 0.123 * math.sin(math.pi * push) + 0.057 * (
            ease(f, 44, 48) - ease(f, 51, 54)
        )
        arm(h, a, m, "R", arc, (-0.77, 0.5, -0.4))
    if 11 <= f <= 26 and err > 0.002:
        print("Pawn miss", f, err)
    put(h, f, a, r, white, halfturn)
    h.face.set(
        f,
        cold=0.63 * (1 - amazed) * (1 - smile),
        scared=amazed * 0.72,
        o=amazed * 0.4,
        down=0.58 * (1 - lift),
        right=0.46 * turn,
    )
    # Relax the eyebrows independently of the smile.
    for side in ("R", "L"):
        brow = h.face.parts["brow." + side].data.shape_keys.key_blocks["sad"]
        brow.value = 0.52 * smile
        brow.keyframe_insert("value", frame=f)


def magnet(h):
    # The factory magnet is 44 px down the hand and 30 px inside its palm.
    j = h.joints["hand.L"]
    axis = (V(j[1]) - V(j[0])).normalized()
    normal = Quaternion(axis, -0.38) @ (V((1, 0, 0)) - axis * axis.x).normalized()
    q = axis.rotation_difference(V((0, -1, 0)))
    after = q @ normal
    roll = math.atan2(-after.x, after.z)
    return Quaternion((0, -1, 0), -roll) @ q @ h.hang["hand.L"]


def machine(f, knight):
    h = unit
    act = ease(f, 49, 80) - ease(f, 117, 153)
    a, r = seated(h, motion.idle(h, f, f / 24), 0.509, 0.24)
    r.z += 0.05
    bend = ease(f, 99, 107) - ease(f, 119, 150)
    a["spine"] = X(-0.055 + 0.074 * bend)
    a["chest"] = Zt(-0.39 * act) @ X(-0.085 + 0.102 * bend)
    a["head"] = X(0.24 + 0.065 * act - 0.16 * ease(f, 137, 156))
    a["neck"] = X(0.10)
    rtv02.grip(h, "R", 0.12)
    rtv02.grip(h, "L", 0.15 - 1.15 * act)
    # Fold the thumb towards the outer row of fingers when the palm flattens.
    for j, angle in enumerate((0.59, -0.20)):
        n = f"gript{j}.L"
        h.bend[n] = h.bend[n].slerp(Quaternion(h.grip["tL"], angle), act)
    m = h.pose(f, a, r)
    for sign, k in ((1, "L"), (-1, "R")):
        arm(h, a, m, k, V((sign * 0.558, -0.265, 0.847)), (sign, 0.0, -1))
        a["hand." + k] = (
            V((0, 0, -1)).rotation_difference(V((-sign * 0.45, -1, -0.18)))
            @ h.hang["hand." + k]
        )
    angle = 0.97 - 0.45 * ease(f, 100, 111)
    hand = Zt(-angle) @ magnet(h)
    aim = knight + V(
        (
            rtv02.S(44) * math.cos(angle),
            -rtv02.S(44) * math.sin(angle),
            0.105
            + rtv02.S(30)
            + 0.133
            + 0.088 * (1 - ease(f, 74, 88) + ease(f, 111, 123)),
        )
    )
    b = dict(a)
    error = arm(h, b, m, "L", B.inverted() @ aim, (1, -0.93, 0.48))
    b["hand.L"] = hand
    a = motion.mix(h, (a, r), (b, r), act)[0]
    if 0 < act < 1:
        travel = V((0.558, -0.265, 0.847)).lerp(B.inverted() @ aim, act)
        travel.y -= 0.107 * math.sin(math.pi * act)
        travel.z += 0.14 * math.sin(math.pi * act)
        arm(h, a, m, "L", travel, (1, -0.93, -0.32 + act * 0.80))
    if 89 <= f <= 111 and error > 0.001:
        print("Knight miss", f, error)
    put(h, f, a, r, black, -halfturn)


frames = list(span(want, STOP))
for f in frames:
    pawn = sq("e2").lerp(sq("e4"), ease(f, 11, 26))
    knight = sq("g8").lerp(sq("f6"), ease(f, 94, 105))
    knight.z += 0.125 * (ease(f, 89, 96) - ease(f, 104, 111))
    key(pieces["e2"], f, location=pawn)
    key(pieces["g8"], f, location=knight)
    for i, pulse in enumerate(field):
        t = ((f - 88) / 12 + i / 3) % 1
        radius = 0.61 + 0.82 * t
        key(
            pulse,
            f,
            location=knight + V((0, 0, 0.108 + 0.125 * t)),
            scale=(radius, radius, 1),
            hide_render=not 88 <= f <= 111,
        )
    player(f, pawn)
    machine(f, knight)
    if f < 35:
        shot(cam, f, (0.19, -0.785, 1.275), (-0.113, -0.043, 0.924), 51)
    elif f < 83:
        shot(cam, f, (-0.08, -3.18, 1.63), (0, 0, 1.233), 42)
    elif f < 122:
        shot(cam, f, (0.052, -1.02, 1.137), (0.142, -0.132, 1.004), 42)
    else:
        z = 0.29 * (1 - ease(f, 140, 175))
        shot(
            cam,
            f,
            (0.712, -1.20, 1.50 + z),
            (-0.599, 0, 1.406 + z - 0.032 * (1 - ease(f, 129, 148))),
            52 + 3 * ease(f, 127, 193),
        )
motion.blink(inventor.face, 44)
motion.blink(inventor.face, 147)
jumps(cam, cam.data)


def measure():
    """Check arm-to-torso contacts against the posed mesh, including robot hardware."""
    import json

    import bpy
    from mathutils.bvhtree import BVHTree

    checks = {}

    def record(label, dist):
        if label not in checks or checks[label]["mm"] > 1000 * dist:
            checks[label] = {"mm": round(dist * 1000, 3), "frame": f}

    for f in frames:
        sc.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        for h, torso, prefix in (
            (inventor, "jacket", "Roti"),
            (unit, "barrel", "robot"),
        ):
            rig = h.rig.evaluated_get(deps)
            mat = rig.matrix_world
            parts = [
                o
                for o in h.rig.children
                if o.type == "MESH"
                and ".ink" not in o.name
                and "caster" not in o.name
                and not o.hide_render
            ]
            obj = next(o for o in parts if torso in o.name)
            tree = BVHTree.FromObject(obj, deps)
            for o in parts:
                groups = o.vertex_groups.keys()
                if not any(
                    n.startswith(
                        (
                            "hand.",
                            "grip",
                            "thumb",
                            "ring",
                            "pinky",
                            "index",
                            "middle",
                            "fore.",
                        )
                    )
                    for n in groups
                ):
                    continue
                if any(n.startswith("arm.") for n in groups):
                    continue
                label = prefix + "/" + o.name.split(":")[-1]
                mesh = o.evaluated_get(deps)
                if tree.overlap(BVHTree.FromObject(o, deps)):
                    record(label + "/torsoMesh", 0.0)
                if prefix == "Roti":
                    vertices = mesh.data.vertices
                    local = mat.inverted_safe() @ mesh.matrix_world
                    points = [local @ v.co for v in vertices[:][::16]]
                    record(
                        label + "/jacket", min(tree.find_nearest(v)[3] for v in points)
                    )
                    world = [mat @ v for v in points]
                    record(
                        label + "/table",
                        min(
                            max(math.hypot(*v.xy) - 0.469, v.z - 0.79, 0.703 - v.z)
                            for v in world
                        ),
                    )
                    record(
                        label + "/armrest",
                        min(
                            max(
                                abs(abs(v.y) - 0.348) - 0.045,
                                abs(v.x + 0.678) - 0.267,
                                v.z - 0.696,
                                0.33 - v.z,
                            )
                            for v in world
                        ),
                    )
                elif o.name.startswith("thumb"):
                    record(
                        label + "/barrel",
                        min(
                            tree.find_nearest(v.co)[3]
                            for v in mesh.data.vertices[:][::10]
                        ),
                    )
    Path(out, "clearance.json").write_text(json.dumps(checks, indent=2))


if not want or len(frames) > 4:
    measure()
if not want:
    draft_review.review(out, "chess", frames, {"roti": inventor, "unit": unit}, cam)
render(out, STOP, [], want)
