"""Remote control and the Budapest coda, Blender -- DIR return|trip [half] [frames].
Each cut starts at frame 1. Audio offsets in cut2/plan.json: 5414 and 6774.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import bpy
import draft_review
from mathutils import Quaternion
from mathutils import Vector as V
from s07_people import X, Zt, where
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import eight_thieves as thieves
from heroes import roti, rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_crate
from sets import eight_lab as lab
from sets import eight_receiver as receiver
from sets.home import group, show

LENGTH = {"return": 244, "trip": 286}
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
cam.data.clip_start = 0.01
frames = list(span(want, stop))
pieces = lab.build()
lab.finale(pieces)
h = roti.build()
review = {"roti": h}
box, ball, disc = lab.box, lab.ball, lab.disc
gold, dark, wood, brass = lab.GOLD, lab.DARK, lab.WOOD, lab.BRASS
glow = "*#65eaff"
halfturn = math.pi / 2
away = (18, 0, 0)


def arm(hero, f, a, side, target, direction, palm, pole):
    origin = hero.pose(f, a, V())["arm." + side].translation

    def length(k):
        start, end, _ = hero.joints[k + "." + side]
        return (V(end) - V(start)).length

    upper, lower = kit.reach(origin, target, length("arm"), length("fore"), pole)
    a["arm." + side] = upper
    a["fore." + side] = lower
    if (origin + upper + lower - target).length > 0.004:
        print(
            "short reach", part, f, round((origin + upper + lower - target).length, 3)
        )
    return motion.wrist(hero, a, side, direction, palm)


def console():
    disc(0, 0, 0, 0.196, 0.035, dark)
    disc(0, 0, 0.035, 0.038, 1.20, brass)
    box(0, 0, 1.228, 0.32, 0.28, 0.05, wood, 0.004)
    box(0, 0, 1.304, 0.263, 0.15, 0.116, dark, 0.004)
    box(0, -0.076, 1.306, 0.25, 0.006, 0.083, brass)
    for i in range(4):
        box(-0.093 + 0.017 * i, -0.083, 1.306, 0.009, 0.005, 0.052, glow)
    disc(0.032, 0, 1.357, 0.071, 0.013, gold)
    for i in range(-4, 5):
        a = i * 0.45
        disc(
            0.032 + 0.086 * math.sin(a),
            -0.086 * math.cos(a),
            1.361,
            0.005,
            0.004,
            lab.GLOW,
        )
    disc(-0.092, 0.044, 1.36, 0.009, 0.209, brass)
    ball((-0.092, 0.044, 1.573), (0.015,) * 3, glow)


def knob():
    disc(0, 0, 0, 0.054, 0.04, dark)
    disc(0, 0, 0.04, 0.055, 0.005, brass)
    box(0, -0.036, 0.046, 0.01, 0.03, 0.004, lab.GLOW)
    disc(0, -0.041, 0.046, 0.008, 0.024, gold)


def schematic():
    box(0, 0, 0, 0.58, 0.051, 0.451, brass, 0.005)
    box(0, -0.031, 0, 0.55, 0.027, 0.41, dark)
    box(0, -0.049, 0, 0.519, 0.019, 0.381, "*#153f56")
    # Match the antenna, four signal bars and knob of the physical console.
    cyan, amber = "*#79fbff", "*#ffce42"
    box(-0.151, -0.064, -0.027, 0.149, 0.007, 0.102, cyan)
    box(-0.151, -0.069, -0.027, 0.133, 0.005, 0.086, dark)
    box(-0.205, -0.065, 0.070, 0.009, 0.006, 0.097, cyan)
    ball((-0.205, -0.067, 0.119), (0.015, 0.005, 0.015), cyan)
    for i in range(4):
        box(-0.199 + i * 0.013, -0.075, -0.028, 0.007, 0.005, 0.028 + i * 0.009, cyan)
    ball((-0.121, -0.074, -0.028), (0.031, 0.004, 0.031), amber)
    ball((-0.121, -0.079, -0.028), (0.021, 0.004, 0.021), dark)
    box(-0.121, -0.084, -0.014, 0.006, 0.004, 0.019, amber)
    kit.slab(
        "radio link",
        [
            (-0.055, -0.014),
            (0.009, -0.014),
            (0.009, -0.042),
            (0.059, 0),
            (0.009, 0.042),
            (0.009, 0.014),
            (-0.055, 0.014),
        ],
        (-0.078, -0.072),
        lab.mat(amber),
        0,
    )
    box(0.166, -0.066, -0.106, 0.084, 0.006, 0.025, cyan)
    box(0.166, -0.066, -0.136, 0.067, 0.006, 0.019, cyan)


def hand_icon():
    # The pivot is the wrist, 8 cm below the horizontal centre of the display.
    white = "*#e0fdff"
    kit.slab(
        "receiver palm",
        [(-0.038, 0), (0.038, 0), (0.057, 0.079), (-0.055, 0.079)],
        (-0.007, -0.002),
        lab.mat(white),
        0,
    )
    for i, height in enumerate((0.074, 0.095, 0.086, 0.055)):
        x = -0.041 + 0.028 * i
        box(x, -0.004, 0.089 + height * 0.25, 0.021, 0.005, height * 0.5, white)
        box(x, -0.004, 0.095 + height * 0.75, 0.021, 0.005, height * 0.5, white)
        ball((x, -0.004, 0.095 + height), (0.0105, 0.003, 0.01), white)
    kit.slab(
        "receiver thumb",
        [
            (-0.039, 0.014),
            (-0.081, 0.065),
            (-0.081, 0.089),
            (-0.054, 0.078),
            (-0.037, 0.054),
        ],
        (-0.008, -0.002),
        lab.mat(white),
        0,
    )
    ball((0, -0.011, 0.043), (0.022, 0.003, 0.022), dark)
    ball((0, -0.016, 0.043), (0.014, 0.003, 0.014), "*#ffce42")


def trolley():
    box(0, 0, -0.025, 1.576, 1.834, 0.05, "#526078", 0.006)
    for x in (-0.54, 0.54):
        for y in (-0.776, 0.776):
            ball((x, y, -0.097), (0.062, 0.04, 0.062), dark, 0.003)
            ball((x, y, -0.097), (0.032, 0.045, 0.032), brass)


def send():
    bot = rtv02.build()
    review["unit"] = bot
    rtv02.crisp(bot)
    for panel in bpy.data.objects:
        if (
            panel.name.startswith("eightLab.panel")
            and panel.dimensions.z > 5
            and panel.dimensions.y > 6
        ):
            key(panel, 1, hide_render=False)
            key(panel, 173, hide_render=True)
    radio = receiver.build()
    # The free receiver reaches its socket before the attached copy takes over.
    old = set(bpy.data.objects)
    receiver.build(bot)
    attached = set(bpy.data.objects) - old
    for o in attached:
        key(o, 1, hide_render=True)
        key(o, 41, hide_render=False)
    show(radio, True, 1)
    show(radio, False, 41)
    stand = group("controls", console)
    wheel = group("dial", knob)
    screen = group("screen", schematic)
    palm = group("receiver hand", hand_icon, (0.166, -0.071, -0.084), parent=screen)
    crate, _ = eight_crate.build(turn=1.032)
    group("trolley", trolley, parent=crate)
    # The body stays frozen, only the left wrist responds.
    for f in frames:
        press = ease(f, 8, 40)
        remove = ease(f, 47, 70)
        drive = ease(f, 83, 103) - 0.62 * ease(f, 108, 124)
        second = ease(f, 137, 156)
        key(palm, f, rotation_euler=(0, -0.24 * second, 0))
        load = f >= 173
        loc = V((1.928, -0.21, 0)) if not load else V(away)
        b = dict(bot.hang)
        b["head"] = X(0.14)
        if f > 76:
            b["fore.L"] = (0.14, -1, -0.03)
            b["hand.L"] = (
                Quaternion((0, -1, 0), 1.36 * drive) @ X(-1.43) @ bot.hang["hand.L"]
            )
        put(bot, f, b, V(), loc, 0)
        rtv02.scan(bot, f, glow=0.22 + 0.78 * press, spot=0.27 * drive, point=1)
        p = loc + receiver.MOUNT + V((0.129, 0, 0.149)) * (1 - press)
        key(radio, f, location=p)
        org = V((3.088, -0.745, 0)) if 76 < f < 173 else V(away)
        key(stand, f, location=org)
        dial = org + V((0.032, 0, 1.37))
        key(wheel, f, location=dial, rotation_euler=(0, 0, 1.47 * drive + second))
        key(
            screen,
            f,
            location=(3.698, -0.69, 1.739) if 124 < f < 173 else away,
            rotation_euler=(0, 0, -0.78),
        )
        key(
            crate,
            f,
            location=(2.687 + 3.67 * ease(f, 173, 252), -0.19, 0.16) if load else away,
        )
        a = motion.idle(h, f, f / 24, 0.15)
        if f <= 76:
            spot = V((2.885, -0.007, 0.274))
            yaw = -halfturn + 0.16
            target = p + V(
                (0.094 + 0.225 * remove, -0.059 - 0.105 * remove, 0.121 - 0.19 * remove)
            )
            hands.shape(h, "L", hold=0.84 - 0.53 * remove)
            a = arm(
                h,
                f,
                a,
                "L",
                where(spot, yaw).inverted() @ target,
                (0.08, -1, 0.063),
                (0, 0, -1),
                (1, 0.11, -1),
            )
            a["head"] = X(0.27 + 0.085 * press)
            if f < 24:
                shot(cam, f, (2.127, -2.32, 2.194), (2.495, -0.16, 1.948), 51)
            else:
                shot(cam, f, (2.377, -0.95, 2.156), (2.44, -0.162, 1.973), 55)
        elif f <= 172:
            spot = V((3.35, -0.303, 0))
            yaw = -0.19
            hands.shape(h, "R", hold=0.74)
            a = arm(
                h,
                f,
                a,
                "R",
                where(spot, yaw).inverted()
                @ (
                    dial
                    + V((0.031, -0.002, 0.08))
                    + Zt(drive * 1.03 + second * 0.55) @ V((0, 0.091, 0))
                ),
                Zt(drive * 1.03 + second * 0.55) @ V((0, -1, -0.29)),
                (0, 0, -1),
                (-1, 0.3, -1),
            )
            a["head"] = Zt(-0.82 + 1.49 * ease(f, 112, 135)) @ X(
                0.405 - 0.32 * ease(f, 112, 135)
            )
            if f <= 124:
                shot(cam, f, (2.617, -2.19, 1.951), (2.815, -0.731, 1.374), 46)
            else:
                shot(cam, f, (2.976, -1.899, 1.844), (3.553, -0.507, 1.739), 46)
        else:
            spot = (1.38, -0.183, 0.008)
            yaw = 1.017
            a["head"] = Zt(0.12 + ease(f, 175, 236) * 0.392) @ X(-0.072)
            shot(cam, f, (1.522, -5.76, 1.428), (2.2, 0, 1.32), 39)
        h.face.set(
            f, cold=0.97 * (1 - ease(f, 139, 159)), down=0.33 * (1 - ease(f, 120, 143))
        )
        put(h, f, a, V(), spot, yaw)
    motion.blink(h.face, 136)


def dialogue(hero, n, start):
    stem = "why8" if n == 95 else f"line{n}"
    folder = root.parent / "out/film8"
    source = folder / "v4/en" / f"{stem}.json"
    if want and not source.exists():
        source = folder / ("revisions" if n == 95 else "board") / f"{stem}.json"
    letters = json.loads(source.read_text())["letters"]
    hero.face.set(start + 2, a=0, e=0, o=0)
    motion.speak(hero.face, letters, start + 3)


def doors():
    # Looking north from the gang's card table through sliding shutters.
    box(2.238, -4.523, 1.707, 7, 0.14, 4, "#52283c")
    for j in range(13):
        box(-0.8 + j * 0.504, -4.417, 1.37, 0.47, 0.06, 2.77, "#803d39")
        box(-0.8 + j * 0.504, -4.369, 1.278, 0.422, 0.048, 2.517, wood)
    box(2.28, -4.315, 1.395, 7, 0.063, 0.042, gold)
    box(2.28, -4.327, 1.295, 7, 0.063, 0.11, brass)
    for x in (1.266, 3.246):
        box(x, -1.47, 1.337, 0.18, 0.21, 2.688, dark)
        box(x, -1.583, 1.337, 0.12, 0.021, 2.688, brass)
        box(x, -1.596, 1.337, 0.051, 0.021, 2.688, gold)

    def panel(s):
        box(0.45 * s, 0, 1.3, 0.9, 0.09, 2.6, lab.TEAL)
        for j in range(21):
            box(
                0.45 * s,
                -0.052,
                0.074 + 0.124 * j,
                0.805,
                0.025,
                0.113,
                "#174954",
                0.003,
            )
        box(0.037 * s, -0.068, 1.31, 0.074, 0.037, 2.585, "#102637")
        box(0.114 * s, -0.091, 1.41, 0.039, 0.037, 0.293, gold)

    return [(s, group("sliding door", lambda s=s: panel(s))) for s in (-1, 1)]


def cards():
    disc(2.71, -2.631, 0.02, 0.078, 1, brass)
    for z, col, r in [(1, wood, 0.51), (1.034, gold, 0.518), (1.068, "#11604d", 0.5)]:
        disc(2.71, -2.631, z, r, 0.034, col)
    for i in range(3):
        disc(2.7 + 0.05 * i, -2.317, 1.102, 0.021, 0.022 * (i + 1), brass)
    for i in range(2):
        for j in range(3):
            box(
                2.54 + 0.082 * j,
                -2.63 + (0.172 if i else -0.1),
                1.105,
                0.075,
                0.105,
                0.004,
                lab.GLOW,
            )
            box(
                2.54 + 0.082 * j,
                -2.63 + (0.172 if i else -0.1),
                1.108,
                0.066,
                0.094,
                0.002,
                "#942939",
            )
    box(2.886, -2.56, 1.124, 0.075, 0.111, 0.044, lab.GLOW)


def partner():
    box(0, 0, -0.052, 0.137, 0.009, 0.11, "#3f4157", 0.002)
    box(0, -0.004, 0, 0.145, 0.012, 0.016, "#21243a", 0.001)
    ball((0, -0.009, -0.026), (0.008, 0.003, 0.008), gold)


def trip():
    slim = thieves.build("slim")
    big = thieves.build("big")
    review.update(slim=slim, big=big)
    panels = doors()
    cards()
    patch = group("patch", partner)
    horse = pieces["g8"]
    start = lab.square("f6")
    # Reverse the warm key in the card room for the punch line.
    for light in [o for o in bpy.data.objects if o.type == "LIGHT" and not o.parent]:
        key(light.data, 221, use_shadow=True)
        key(light.data, 222, use_shadow=False)
        key(light, 221, rotation_euler=light.rotation_euler.copy())
        key(
            light,
            222,
            rotation_euler=V((0.28, -0.85, -0.37)).to_track_quat("-Z", "Y").to_euler(),
        )
    screen = group("video", lambda: box(0, 0, 0, 0.546, 0.05, 0.391, "#344355", 0.004))
    for f in frames:
        walk = ease(f, 147, 172)
        for s, o in panels:
            key(o, f, location=(2.256 + s * 0.921 * walk, -1.47, 0))
        key(
            screen,
            f,
            location=(2.88, -1.035, 1.56) if f <= 72 else away,
            rotation_euler=(0, 0, -0.267),
        )
        if f <= 72:
            spot = V((3.35, -0.303, 0))
            yaw = -0.19
            a = motion.idle(h, f, f / 24, 0.15)
            a["head"] = Zt(-0.12 - 0.46 * ease(f, 54, 72)) @ X(
                0.15 + 0.19 * ease(f, 54, 72)
            )
            h.face.set(f, cold=0.88 - 0.36 * ease(f, 4, 43), down=0.25)
            shot(
                cam,
                f,
                (3.697, -1.724, 1.853),
                (3.274, -0.434, 1.781),
                51 + 3 * ease(f, 1, 59),
            )
        elif f <= 149:
            take = ease(f, 80, 103)
            study = ease(f, 99, 117)
            down = ease(f, 122, 142)
            lower = ease(f, 137, 147)
            lean = 1 - ease(f, 82, 101)
            spot = V((0.278, 0.532, 0.007 - 0.077 * lean))
            yaw = 0
            a = motion.idle(h, f, f / 24, 0.1)
            a["hips"] = X(0.85 * lean)
            a["spine"] = X(0.14 + 0.85 * lean)
            a["chest"] = X(0.152 + 0.914 * lean)
            a["neck"] = X(0.155 + 0.485 * lean)
            a["head"] = Zt(-0.39 + 0.29 * ease(f, 47, 83)) @ X(
                0.077 + 1.013 * lean + 0.288 * take + 0.222 * down
            )
            # Bend at the knees as he leans over the board. The ankles stay planted.
            pose = h.pose(f, a, V())
            for sign, side in thieves.SIDES:
                thigh, shin = "thigh." + side, "shin." + side

                def length(bone):
                    base, end, _ = h.joints[bone]
                    return (V(end) - V(base)).length

                ankle = V(h.joints["foot." + side][0]) + V((0, 0, 0.077 * lean))
                a[thigh], a[shin] = kit.reach(
                    pose[thigh].translation,
                    ankle,
                    length(thigh),
                    length(shin),
                    (sign * 0.5, -1, 0),
                )
            lift = start.lerp(spot + V((-0.133, -0.469, 1.536)), take)
            lift.z += 0.049 * math.sin(math.pi * take)
            point = lift.lerp(spot + V((-0.091, -0.139, 1.191)), down)
            point.z -= 0.116 * lower
            turn = Zt(1.34 * ease(f, 118, 138))
            delta = turn @ V((0.041, -0.112, -0.037))
            wrist = point - spot - delta
            wrist.z += 0.084 * (1 - ease(f, 72, 79)) + 0.061 * lower
            wrist.x -= 0.011 * lower
            hands.shape(h, "R", fist=(0.105 + 0.391 * ease(f, 73, 82)) * (1 - lower))
            a = arm(
                h,
                f,
                a,
                "R",
                wrist,
                turn @ V((0.05, -1, 0.014)),
                turn @ V((1, 0, 0)),
                (-1, 0.58, -1),
            )
            key(horse, f, location=point if f < 144 else away)
            h.face.set(
                f,
                cold=0.88 - 0.67 * study + 0.63 * lower,
                down=0.14 + 0.46 * take,
                sad=0.34 * study,
            )
            if f <= 97:
                shot(
                    cam,
                    f,
                    (0.382, -0.732, 1.079),
                    (0.096, -0.074, 0.909 + 0.65 * take),
                    61,
                )
            elif f <= 120:
                shot(
                    cam,
                    f,
                    (0.934, -0.724, 1.604),
                    (0.155, 0.213, 1.64 + 0.038 * study),
                    45,
                )
            else:
                shot(
                    cam,
                    f,
                    (0.285, -0.818, 1.387),
                    (0.16, 0.276, 1.534 - 0.36 * down),
                    48,
                )
        else:
            spot = V((2.179, -1.109, 0))
            yaw = 0.102
            a = motion.idle(h, f, f / 24)
            a["head"] = Zt(0.216 - 0.12 * ease(f, 177, 197)) @ X(
                0.035 + 0.104 * math.sin(f * 0.18)
            )
            a["chest"] = X(0.128 * math.sin(math.pi * walk))
            a["arm.L"] = (0.72, -0.161, -0.86)
            a["fore.L"] = (0.017, -0.558, -0.893)
            h.face.set(f, cold=0.539, down=0.19)
            if f <= 176:
                shot(cam, f, (1.76, -3.167, 1.488), (2.251, -1.287, 1.637), 42)
            else:
                shot(cam, f, (2.726, -2.361, 1.658), (2.204, -1.168, 1.787), 49)
        put(h, f, a, V(), spot, yaw)
        # Reverse to the gamblers. The passenger pops up on 'us'.
        indicate = ease(f, 215, 236)
        pop = ease(f, 241, 259)
        b = motion.idle(slim, f, f / 24, 0.057)
        b["head"] = Zt(-0.126 + 0.285 * indicate) @ X(-0.14 + 0.518 * (indicate - pop))
        hands.shape(slim, "R", point=indicate)
        thieves.glasses(slim, 0.97 * indicate)
        b = motion.touch(
            slim,
            f,
            b,
            V(),
            "R",
            (0.018, -0.224, 1.312),
            indicate,
            (1, -0.03, 0.095),
            (-1, 0.31, -1),
            (0, 0.3, -1),
        )
        slim.face.set(f, scared=0.42 * indicate)
        m, w = put(slim, f, b, V(), (2.668, -3.301, 0), math.pi - 0.165)
        outer = w @ m["chest"] @ slim.rest["chest"].inverted()
        lip = outer @ (slim.pocket + V((0, -0.041, 0)))
        key(patch, f, location=lip, rotation_euler=outer.to_euler())
        at = outer @ (slim.pocket + V((0.018, -0.018, -0.078 + 0.041 * pop)))
        thieves.glasses(big, 1)
        c = motion.idle(big, f, f / 24)
        c["head"] = Zt(0.363 * math.sin(f * 0.265)) @ X(-0.183)
        for s, k in thieves.SIDES:
            c["arm." + k] = (s * 0.733, -0.042, -0.74 + 1.43 * pop)
            c["fore." + k] = (
                s * 0.47 + 0.388 * math.sin(f * 0.476),
                -0.176,
                -0.79 + 1.644 * pop,
            )
        big.face.set(f, scared=0.76 * pop)
        put(big, f, c, V(), at, outer.to_euler().z, 0.046)
        if 222 <= f <= 249:
            shot(
                cam, f, (2.1, -1.547, 1.811), (2.666, -3.167, 1.343), 35 + 9 * indicate
            )
        elif f >= 250:
            shot(
                cam,
                f,
                lip + V((-0.081, 0.281, 0.052)),
                lip + V((-0.012, 0.001, 0.025)),
                55 + 12 * pop,
            )
    for n, start in ((95, 1), (98, 150)):
        dialogue(h, n, start)
    dialogue(slim, 99, 222)
    motion.blink(h.face, 52)
    motion.blink(h.face, 113)


if part == "return":
    send()
else:
    trip()
jumps(cam, cam.data)
if not want:
    draft_review.review(out, part, frames, review, cam)
render(out, stop, [], want)
