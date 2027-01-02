"""Game around the first move. DIR arrival|rug|resign [half] [frames].
180–183 arrival, 200–202 rug, 212–213 resign, all include the reply 182.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import bpy
import draft_review
from mathutils import Vector as V
from s07_people import X, Yt, Zt, where
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import roti, rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_crate
from sets import eight_lab as lab

LENGTH = {"arrival": 212, "rug": 249, "resign": 175}
out, part, half, want = parse(sys.argv, tuple(LENGTH))
stop = LENGTH[part]
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#172f45")
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.68, -1), 2.65)
cam = kit.camera((0, -3, 1.4), (0, 0, 1.13), 43)

pieces = lab.build()
chair = bpy.data.objects["eightLab.robotChair"]
h = roti.build()
bot = rtv02.build()
rtv02.crisp(bot)
halfturn = math.pi / 2
white = lab.WHITE
black = lab.BLACK
W = where(white, halfturn)
frames = list(span(want, stop))


def speak(n, at):
    letters = json.loads((root.parent / f"out/film8/board/line{n}.json").read_text())[
        "letters"
    ]
    h.face.set(at + 2, a=0, e=0, o=0)
    motion.speak(h.face, letters, at + 3)


def soften(f, weight):
    for side in ("R", "L"):
        key(
            h.face.parts["brow." + side].data.shape_keys.key_blocks["sad"],
            f,
            value=weight,
        )


def close(f, z=1.373):
    shot(cam, f, (0.66, -1.32, 1.52), (-0.602, 0, z + 0.042), 51)


def reply(f):
    shot(cam, f, (-0.69, -1.52, 1.59), (0.705, 0, 1.426), 48)


def arrival():
    # A roll-up crate front leaves the aisle clear between the chair and crate.
    x, y = 2.73, -0.29
    _, shutter = eight_crate.build((x, y, 0))
    speak(40, 73)
    for f in frames:
        up = ease(f, 8, 50)
        key(shutter, f, location=(-0.715, 0, 2.42 * up))
        show = ease(f, 170, 202)
        hide = ease(f, 33, 69) - show
        key(chair, f, location=(0.839, 0.27 * hide, 0))
        a = motion.idle(h, f, f / 24, 0.073)
        a["head"] = Zt(-0.193 - 0.64 * show) @ X(-0.103 + 0.53 * show)
        a["chest"] = Zt(-0.37 * show) @ X(0.086)
        hands.shape(h, "R", hold=0.47)
        spot = (1.295, 0.193 + 0.225 * hide, 0)
        rot = halfturn - 0.42 * show
        # The chair back stays immediately behind his elbow.
        a = motion.touch(
            h,
            f,
            a,
            V(),
            "R",
            where(spot, rot).inverted() @ V((1.158, 0.27 * hide - 0.37, 1.24)),
            0.98,
            (0, -0.8, -0.52),
            (-1, 0.58, -1),
            (-1, 0.17, -0.23),
        )
        put(h, f, a, V(), spot, rot)
        h.face.set(
            f,
            cold=0.78 * (1 - show),
            scared=0.49 * (ease(f, 139, 164) - show),
            down=0.25 * show,
        )
        soften(f, 0.43 * show)
        b = motion.idle(bot, f, f / 24)
        ask = ease(f, 117, 143) - ease(f, 165, 204)
        b["head"] = Zt(-0.18) @ X(0.19 * ask + 0.04) @ Yt(0.098 * ask)
        b["neck"] = X(0.04)
        b["arm.R"] = (-0.25, -0.05, -1)
        b["fore.R"] = (-0.13, -0.09 - 0.86 * ask, -1)
        b["hand.R"] = (-0.13, -0.1 - 0.85 * ask, -1)
        put(bot, f, b, V(), (x, y, 0), -halfturn + 0.69)
        if f <= 72:
            shot(cam, f, (0.49, -5.24, 1.61), (1.73, -0.11, 1.24), 41 + 3 * up)
        elif f <= 120:
            shot(cam, f, (1.62, -1.15, 1.81), (1.35, 0.14, 1.776), 49)
        elif f <= 168:
            shot(cam, f, (0.93, -2.35, 1.87), (x - 0.11, y, 1.83), 52)
        else:
            shot(cam, f, (0.31, -4.34, 1.74), (1.53, 0.03, 1.34), 38)
    motion.blink(h.face, 113)


def diamond(d):
    c = sum((v.co for v in d.data.vertices), V()) / len(d.data.vertices)
    d.rotation_euler.z = math.pi / 4
    d.location = c - d.rotation_euler.to_matrix() @ c


def rug():
    pieces["e2"].location = lab.square("e4")
    pieces["g8"].location = lab.square("f6")
    # Ceiling rug mirrors the floor medallion. The lamp hangs clear of its centre.
    lab.box(0, 0, 3.535, 10, 8, 0.068, lab.TEAL)
    for i, c in enumerate((lab.GOLD, "#851538", lab.BRASS, "#4e1931")):
        lab.box(
            -0.68, -0.58, 3.49 - 0.008 * i, 2.07 - 0.131 * i, 1.58 - 0.131 * i, 0.012, c
        )
    for i in range(-4, 5):
        d = lab.box(-0.68 + i * 0.173, -0.58, 3.455, 0.118, 0.118, 0.01, lab.GOLD)
        diamond(d)
        for sign in (-1, 1):
            d = lab.box(
                -0.68 + i * 0.173,
                -0.58 + sign * 0.316,
                3.455,
                0.09,
                0.09,
                0.01,
                lab.BRASS,
            )
            diamond(d)
    for side in (-1, 1):
        for j in range(-8, 9):
            lab.box(
                -0.68 + side * 1.065,
                -0.58 + j * 0.087,
                3.473,
                0.094,
                0.035,
                0.025,
                lab.GOLD,
            )
    speak(47, 1)
    speak(49, 99)
    for f in frames:
        point = ease(f, 4, 36) - ease(f, 92, 118)
        laugh = ease(f, 173, 187) - ease(f, 213, 236)
        grin = ease(f, 211, 242)
        a, r = lab.seat_pose(h, f)
        a["head"] = X(-0.058 - 0.56 * point - 0.032 * math.sin(f * 0.19)) @ Yt(
            0.124 * grin
        )
        a["chest"] = X(0.066 - 0.16 * point)
        hands.shape(h, "L", point=point, open=0.69 * (1 - point))
        b = dict(a)
        b["arm.L"] = (0.55, -0.89, -0.25)
        b["fore.L"] = (0.055, -0.05, 1)
        b = motion.wrist(h, b, "L", (0.05, 0.13, 1), (-1, 0.24, 0))
        a = motion.mix(h, (a, r), (b, r), point)[0]
        put(h, f, a, r, white, halfturn)
        h.face.set(f, up=0.51 * point, scared=0.54 * (ease(f, 176, 207) - grin))
        soften(f, 0.46 * (1 - point))
        a, r = lab.seat_pose(bot, f, True)
        a["head"] = X(0.074 - 0.57 * point - laugh * (0.37 + 0.08 * math.sin(f * 0.6)))
        a["chest"] = X(0.035 - laugh * (0.21 + 0.068 * math.sin(f * 0.6)))
        put(bot, f, a, r, black, -halfturn)
        if f < 40:
            shot(cam, f, (0.38, -2.14, 1.468), (-0.50, 0, 1.392), 48)
        elif f < 73:
            shot(cam, f, (-0.68, -1.34, 0.82), (-0.68, -0.58, 3.50), 22)
        elif f < 99:
            reply(f)
        elif f < 178:
            close(f)
        elif f < 214:
            reply(f)
        else:
            close(f)
    motion.blink(h.face, 127)
    motion.blink(h.face, 221)


def resign():
    lab.finale(pieces, tipped=False)
    speak(55, 1)
    speak(57, 97)
    for f in frames:
        tip = (
            0.41 * ease(f, 12, 24)
            + (halfturn - 0.41) * ease(f, 24, 33)
            - 0.069 * math.sin(math.pi * ease(f, 33, 40))
        )
        pivot = lab.square("e1") + V((0.024, 0, 0))
        axis = Yt(tip)
        centre = pivot + axis @ V((-0.024, 0, 0))
        key(pieces["e1"], f, location=centre, rotation_euler=(0, tip, 0))
        a, r = lab.seat_pose(h, f)
        move = 1 - ease(f, 33, 62)
        look = ease(f, 49, 89)
        warm = ease(f, 127, 162)
        a["head"] = X(0.46 - 0.51 * look) @ Yt(0.098 * warm)
        a["chest"] = X(0.07 + 0.248 * move)
        m = h.pose(f, a, r)
        hands.shape(h, "R", point=move, open=0.69 * (1 - move))
        direction = V((0.14, -0.694, -0.71)).normalized()
        palm = V((0, 0.71, -0.694))
        rot = hands.turned(h, "R", direction, palm)
        offset = V()
        for i in range(3):
            bone = f"index{i}.R"
            o, t, _ = h.joints[bone]
            if i == 0:
                offset = rot @ (V(o) - V(h.joints["hand.R"][0]))
            rot = rot @ h.bend[bone]
            offset += rot @ (V(t) - V(o))
        point = pivot + Yt(min(0.41, tip)) @ V((-0.051, 0, 0.079))
        point.z += 0.071 * (1 - ease(f, 1, 12) + ease(f, 24, 34))
        point.x -= 0.04 * ease(f, 25, 36)
        wrist = W.inverted() @ point - offset
        final = V((-0.348, -0.087, 0.744)).lerp(wrist, move)
        final.z += 0.134 * math.sin(math.pi * move)
        reach = dict(a)
        reach = motion.wrist(h, reach, "R", direction, palm)
        a = motion.mix(h, (a, r), (reach, r), move)[0]
        a["arm.R"], a["fore.R"] = kit.reach(
            m["arm.R"].translation, final, 0.246, 0.235, (-0.7, 0.6, -0.5)
        )
        put(h, f, a, r, white, halfturn)
        h.face.set(f, down=0.62 * (1 - look), scared=0.39 * (look - warm))
        soften(f, 0.13 + 0.5 * warm)
        a, r = lab.seat_pose(bot, f, True)
        a["head"] = X(0.21 - 0.175 * look) @ Yt(
            0.10 * (ease(f, 50, 69) - ease(f, 90, 120))
        )
        put(bot, f, a, r, black, -halfturn)
        if f <= 48:
            shot(cam, f, (-0.103, -0.78, 1.171), (-0.21, 0, 0.90), 59)
        elif f <= 96:
            reply(f)
        else:
            close(f)
    motion.blink(h.face, 113)


{"arrival": arrival, "rug": rug, "resign": resign}[part]()
jumps(cam, cam.data)
if not want:
    draft_review.review(out, part, frames, {"roti": h, "robot": bot}, cam)
render(out, stop, [], want)
