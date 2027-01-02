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
from sets.home import group

LENGTH = {"arrival": 212, "rug": 249, "resign": 175}
out, part, half, want = parse(sys.argv, tuple(LENGTH))
stop = LENGTH[part]
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#172f45")
sc.render.dither_intensity = 0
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
    folder = root.parent / "out/film8"
    source = folder / f"v4/en/line{n}.json"
    if want and not source.exists():
        source = folder / f"board/line{n}.json"
    letters = json.loads(source.read_text())["letters"]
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


def timepiece():
    """The gift from the brass safe, seen from the dial side.
    The local origin is the centre of its suspension ring."""
    metal = "#f4ae3f"
    z = -0.106
    lab.ball((0, 0, z), (0.088, 0.017, 0.088), metal, 0.003)
    lab.mesh(rtv02.torus((0, 0, 0), 0.017, 0.005, (0, 1, 0)), metal)
    lab.disc(0, 0, z + 0.079, 0.012, 0.014, metal)
    lab.mesh(rtv02.torus((0, -0.015, z), 0.079, 0.006, (0, 1, 0)), "#fff2a1")
    lab.ball((0, -0.016, z), (0.074, 0.006, 0.074), "*#ffedac")

    def stroke(angle, start, end, width, colour=lab.DARK):
        v = V((math.sin(angle), 0, math.cos(angle)))
        mid = V((0, -0.025, z))
        lab.mesh(
            kit.tube(
                [(*(mid + v * d), width, width) for d in (start, end)], wide=(0, 1, 0)
            ),
            colour,
        )

    for i in range(12):
        stroke(
            i * math.tau / 12,
            0.051 if i % 3 == 0 else 0.058,
            0.066,
            0.0029 if i % 3 == 0 else 0.002,
        )
    stroke(10.17 * math.tau / 12, 0, 0.043, 0.005)
    stroke(2 * math.tau / 12, 0, 0.054, 0.003)
    lab.ball((0, -0.03, z), (0.007, 0.005, 0.007), metal)


def rug():
    """Keep the original cut identifier for the birthday joke."""
    pieces["e2"].location = lab.square("e4")
    pieces["g8"].location = lab.square("f6")
    watch = group("birthday.gift", timepiece)
    speak(47, 1)
    speak(49, 99)
    for f in frames:
        lift = ease(f, 74, 100) - ease(f, 161, 201)
        tease = ease(f, 10, 42) - ease(f, 65, 84)
        glance = ease(f, 93, 106) - ease(f, 115, 131)
        beat = ease(f, 127, 148) - ease(f, 153, 176)
        laugh = ease(f, 173, 187) - ease(f, 213, 236)
        grin = ease(f, 211, 242)
        a, r = lab.seat_pose(h, f)
        a["head"] = (
            Zt(0.38 * glance - 0.08 * tease)
            @ X(-0.058 + 0.24 * glance + 0.103 * beat - 0.03 * math.sin(f * 0.19))
            @ Yt(0.124 * grin + 0.117 * tease)
        )
        a["chest"] = X(0.066 + 0.105 * tease + 0.088 * beat)
        hands.shape(h, "L", point=1)
        # Keep the watch suspended on his index finger throughout the lift.
        target = V((0.213, -0.561, 1.432 + 0.037 * beat))
        b = motion.touch(
            h,
            f,
            a,
            r,
            "L",
            target,
            point_way=(-0.47, -0.9, 0.172),
            palm=(-0.82, 0.38, 0),
            pole=(1, 0.45, -1),
        )
        a = motion.mix(h, (a, r), (b, r), lift)[0]
        m, w = put(h, f, a, r, white, halfturn)
        loop = w @ m["index1.L"].translation
        swing = 0.14 * math.sin((f - 93) * 0.245) * math.exp(-max(f - 101, 0) * 0.023)
        key(watch, f, location=loop, rotation_euler=(0, swing, 0.653))
        h.face.set(
            f,
            left=0.42 * glance,
            down=0.31 * glance,
            scared=0.54 * (ease(f, 176, 207) - grin),
        )
        soften(f, 0.32 + 0.18 * tease + 0.23 * grin)
        a, r = lab.seat_pose(bot, f, True)
        a["head"] = (
            Zt(0.17 * glance)
            @ X(0.074 + 0.118 * glance - laugh * (0.37 + 0.08 * math.sin(f * 0.6)))
            @ Yt(0.161 * (ease(f, 70, 83) - ease(f, 99, 111)))
        )
        a["chest"] = X(0.035 - laugh * (0.21 + 0.068 * math.sin(f * 0.6)))
        put(bot, f, a, r, black, -halfturn)
        if f < 73:
            t = ease(f, 8, 68)
            shot(
                cam, f, (0.447, -1.69 + 0.22 * t, 1.479), (-0.593, 0, 1.409), 51 + 4 * t
            )
        elif f < 99:
            reply(f)
        elif f < 125:
            shot(cam, f, (0.33, -0.49, 1.514), (-0.203, 0.226, 1.31), 60)
        elif f < 178:
            shot(cam, f, (0.265, -1.719, 1.461), (-0.416, 0.039, 1.385), 52)
        elif f < 214:
            reply(f)
        else:
            close(f)
    motion.blink(h.face, 54)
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
