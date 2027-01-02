"""Part Eight. Roti’s side of two video calls. 748 frames at 24 fps.

blender -b --python-exit-code 1 --python scenes/eight_call.py -- DIR [half] [frames]
In cut2 / plan order. Local starts 1 96 144 223 295 362 449 497 573 636 677.
The second call takes place at the receiver console in eight_send.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s07_people import X, Yt, Zt, where
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import roti
from scene import ease, jumps, key, render, shot
from sets import eight_lab as lab
from sets.home import group

out, _, half, want = parse(sys.argv)
Path(out).mkdir(parents=True, exist_ok=True)
base = root.parent / "out/film8"
plan = json.loads((base / "cut2/plan.json").read_text())
starts = (2304, 2437, 2655, 3050, 3218, 3285, 3420, 5718, 6047, 6208, 6586)
beats = []
stop = 0
for _, start, length, voice in plan:
    if start in starts:
        beats.append((stop + 1, stop + length, voice))
        stop += length
assert stop == 748 and len(beats) == 11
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
pieces["e2"].location = lab.square("e4")
pieces["g8"].location = lab.square("f6")
h = roti.build()
box, ball, disc, turn = lab.box, lab.ball, lab.disc, lab.turn
gold, dark, wood, brass, teal = lab.GOLD, lab.DARK, lab.WOOD, lab.BRASS, lab.TEAL
glow = "*#65eaff"
red = "*#ff5434"


def table():
    box(0, 0, 1.025, 1.74, 0.94, 0.06, wood, 0.008)
    box(0, 0, 0.98, 1.72, 0.92, 0.032, gold, 0.004)
    box(0, 0, 0.93, 1.69, 0.89, 0.075, dark)
    for x in (-0.77, 0.77):
        for y in (-0.35, 0.35):
            disc(x, y, 0, 0.052, 0.92, wood)
            disc(x, y, 0.81, 0.072, 0.036, brass)
    box(0, 0.01, 1.058, 1.61, 0.84, 0.005, teal)
    for x in (-0.76, 0.76):
        for y in (-0.37, 0.37):
            disc(x, y, 1.061, 0.012, 0.004, gold)


def mike():
    disc(0, 0, 0, 0.091, 0.018, dark)
    disc(0, 0, 0.018, 0.074, 0.012, brass)
    disc(0, 0, 0.03, 0.015, 0.382, gold)
    disc(0, 0, 0.052, 0.023, 0.163, dark)
    turn(
        0,
        0,
        0.307,
        [
            (0, 0.02),
            (0.027, 0.047),
            (0.041, 0.062),
            (0.157, 0.062),
            (0.18, 0.053),
            (0.192, 0.024),
        ],
        brass,
    )
    for i in range(7):
        disc(0, 0, 0.359 + i * 0.016, 0.063, 0.01, dark)
    for x in (-0.062, 0.062):
        box(x, 0, 0.409, 0.009, 0.016, 0.126, gold)
    for y in (-0.062, 0.062):
        box(0, y, 0.409, 0.008, 0.01, 0.126, gold)
    ball((0, -0.065, 0.462), (0.009, 0.006, 0.009), red)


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
            "short reach", "call", f, round((origin + upper + lower - target).length, 3)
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


# Keep the red velvet cushions clear for the single wide view of the empty chair.
group("support", table, (-2.22, -0.78, 0))
group("support", mike, (-2.033, -0.414, 1.061))


def housing():
    box(0, 0, 0, 0.83, 0.097, 0.475, brass, 0.012)
    disc(0, 0, -0.441, 0.072, 0.219, dark)
    disc(0, 0, -0.441, 0.193, 0.026, brass)
    disc(0, 0, -0.418, 0.149, 0.014, gold)
    for i in range(-9, 10):
        box(i * 0.028, -0.050, 0.078, 0.011, 0.007, 0.172, dark)
    for x in (-0.35, 0.35):
        for z in (-0.2, 0.2):
            ball((x, -0.049, z), (0.009, 0.004, 0.009), gold)


group("support", housing, (-2.35, -0.989, 1.502), -0.28)
org = V((3.088, -0.745, 0))
group("controls", console, org)
dial = org + V((0.032, 0, 1.37))
wheel = group("dial", knob, dial)
spot = V((3.35, -0.303, 0))
yaw = -0.19


def pose(a, angle, dip, tilt, lean):
    a["spine"] = Zt(angle * 0.27) @ X(lean * 0.53)
    a["chest"] = Zt(angle * 0.48) @ X(lean)
    a["neck"] = Zt(angle * 0.69) @ X(dip * 0.48)
    a["head"] = Zt(angle) @ X(dip) @ Yt(tilt)


def first(f):
    def e(i, j):
        return ease(f, i, j)

    def action(i, j, k, l):
        return e(i, j) - e(k, l)

    # One finger on "once". For "birthday" the brave face slips.
    one = action(1, 11, 26, 44)
    birthday = action(47, 76, 96, 109)
    impatient = action(96, 112, 126, 143)
    debt = action(144, 163, 177, 194)
    wind = action(177, 197, 208, 222)
    # Roti stops the replay, then looks past the webcam to the other chair.
    stop_hand = action(223, 231, 245, 262)
    question = action(242, 256, 282, 296)
    chair = action(297, 327, 345, 369)
    offer = action(360, 382, 397, 417)
    confirm = action(399, 414, 430, 449)
    interest = action(450, 469, 482, 496)
    pause = action(292, 317, 348, 373)
    shift = math.sin(f * 0.135)
    angle = -0.49 + 1.655 * chair + 0.092 * impatient - 0.137 * debt + 0.031 * shift
    dip = (
        0.121
        + 0.178 * birthday
        + 0.102 * impatient
        + 0.136 * debt
        - 0.107 * wind
        + 0.093 * question
        + 0.253 * chair
        - 0.09 * offer
        + 0.185 * confirm
        - 0.093 * interest
        + 0.022 * math.cos(f * 0.22)
    )
    tilt = (
        0.074 * one
        - 0.102 * birthday
        + 0.116 * wind
        + 0.136 * question
        - 0.09 * interest
    )
    lean = (
        0.077
        + 0.13 * question
        + 0.09 * impatient
        + 0.095 * confirm
        - 0.05 * interest
        + 0.012 * shift
    )
    a = motion.idle(h, f, f / 24)
    pose(a, angle, dip, tilt, lean)
    hands.shape(h, "R", point=one + debt + confirm, open=0.97 * stop_hand)
    hands.shape(h, "L", open=0.82 * (impatient + wind + question + offer))
    gestures = (
        (
            "R",
            one + debt + confirm,
            (-0.442, -0.324, 1.896 - 0.173 * debt - 0.182 * confirm),
            (0.04, -0.12, 1),
            (0.98, 0, 0),
        ),
        (
            "L",
            impatient + wind + question + offer,
            (0.466 + 0.129 * wind, -0.364, 1.46 + 0.158 * wind + 0.074 * question),
            (0.54, -0.74, 0.26),
            (0, 0, 1),
        ),
        ("R", stop_hand, (-0.48, -0.423, 1.827), (-0.13, -0.034, 1), (0, -1, 0)),
    )
    for k, value, target, direction, palm in gestures:
        if value > 0:
            s = 1 if k == "L" else -1
            a = motion.touch(
                h, f, a, V(), k, target, value, direction, (s * 0.86, 0.47, -1), palm
            )
    put(h, f, a, V(), (-1.986, 0.245, 0), 0.45)
    startled = action(223, 229, 248, 273)
    sad = 0.79 * birthday + 0.87 * pause
    stern = (
        (0.73 + 0.16 * impatient + 0.11 * debt)
        * (1 - startled)
        * (1 - pause)
        * (1 - birthday)
        * (1 - e(448, 471))
    )
    h.face.set(
        f,
        cold=stern,
        sad=sad,
        scared=0.86 * startled,
        down=0.31 * birthday + 0.23 * chair,
        left=0.63 * chair,
        right=0.32 * (1 - chair),
    )
    if f < 96:
        t = e(16, 87)
        shot(
            cam,
            f,
            (-1.12 - 0.211 * t, -1.92 + 0.418 * t, 1.656 + 0.085 * t),
            (-2.042, 0.118, 1.638 + 0.108 * t),
            46 + 7 * t,
        )
    elif f < 144:
        shot(cam, f, (-1.687, -1.443, 1.83), (-1.941, 0.091, 1.692), 47)
    elif f < 223:
        t = e(169, 207)
        shot(
            cam,
            f,
            (-0.84 - 0.246 * t, -2.083, 1.574),
            (-2.039 + 0.131 * t, 0.105, 1.654),
            49 - 3 * t,
        )
    elif f < 295:
        t = e(236, 279)
        shot(
            cam,
            f,
            (-1.25, -1.888 + 0.485 * t, 1.699),
            (-2.082 + 0.113 * t, 0.073, 1.694 + 0.056 * t),
            49 + 2 * t,
        )
    elif f < 362:
        t = e(296, 339)
        shot(
            cam,
            f,
            (-0.973 + 0.418 * t, -2.595 - 1.42 * t, 1.708 - 0.28 * t),
            (-1.893 + 1.417 * t, 0.159, 1.631 - 0.46 * t),
            43 - 10 * t,
        )
    elif f < 449:
        t = e(381, 432)
        shot(
            cam,
            f,
            (-0.787 - 0.29 * t, -1.959 + 0.216 * t, 1.558),
            (-1.894 - 0.086 * t, 0.118, 1.617 + 0.065 * t),
            46 + 7 * t,
        )
    else:
        shot(cam, f, (-1.625, -1.415, 1.627), (-1.975, 0.13, 1.754), 57 + 3 * interest)


def second(f):
    def e(i, j):
        return ease(f, i, j)

    grin = e(501, 516) - e(669, 681)
    demonstrate = e(525, 546) - e(572, 585)
    tip = e(574, 595) - e(631, 642)
    demand = e(636, 651) - e(666, 678)
    replay = e(675, 688)
    lean = 0.092 + 0.092 * demand + 0.079 * replay + 0.009 * math.sin(f * 0.093)
    drive = 0.19 + 1.07 * e(545, 566) + 1.08 * e(609, 632) - 2.34 * e(674, 677)
    # The controller stays on the same stand as in the assembly sequence.
    key(wheel, f, rotation_euler=(0, 0, drive))
    a = motion.idle(h, f, f / 24)
    angle = -0.075 - 0.32 * demonstrate + 0.136 * tip + 0.028 * math.sin(0.123 * f)
    dip = (
        0.063
        + 0.254 * demonstrate
        - 0.142 * tip
        + 0.138 * demand
        + 0.07 * replay
        + 0.034 * math.cos(0.223 * f)
    )
    pose(a, angle, dip, 0.088 * grin - 0.159 * demand - 0.046 * replay, lean)
    release = e(677, 696)
    twist = 0.6 * drive * (1 - release)
    hands.shape(h, "R", hold=0.77 * (1 - release), open=0.71 * release)
    hands.shape(h, "L", point=tip)
    target = where(spot, yaw).inverted() @ (
        dial + V((0.031, -0.002, 0.08)) + Zt(twist) @ V((0, 0.091, 0))
    )
    target += V(
        (
            -0.094 * release,
            0.048 * release,
            0.102 * math.sin(math.pi * release) - 0.165 * release,
        )
    )
    a = arm(
        h, f, a, "R", target, Zt(twist) @ V((0, -1, -0.29)), (0, 0, -1), (-1, 0.3, -1)
    )
    if tip:
        a = motion.touch(
            h,
            f,
            a,
            V(),
            "L",
            (0.394, -0.336, 1.93),
            tip,
            (0.063, -0.08, 1),
            (0.89, 0.39, -1),
            (-1, 0, 0),
        )
    put(h, f, a, V(), spot, yaw)
    h.face.set(
        f,
        cold=0.51 * (1 - grin) * (1 - replay) + 0.56 * demand,
        shout=0.22 * demand,
        sad=0.557 * replay,
        up=0.35 * tip,
        down=0.45 * demonstrate + 0.196 * replay,
        right=0.275,
    )
    if f < 573:
        t = e(516, 558)
        shot(
            cam,
            f,
            (2.529, -2.063 - 0.327 * t, 1.71 + 0.133 * t),
            (3.295 - 0.089 * t, -0.432, 1.735 - 0.112 * t),
            58 - 13 * t,
        )
    elif f < 636:
        t = e(599, 631)
        shot(
            cam,
            f,
            (2.794, -2.548, 1.531 + 0.395 * t),
            (3.328 - 0.168 * t, -0.505, 1.663 - 0.079 * t),
            48 - 5 * t,
        )
    elif f < 677:
        shot(cam, f, (2.859, -1.738, 1.638), (3.289, -0.477, 1.745), 51 + 3 * demand)
    else:
        t = e(678, 735)
        shot(
            cam,
            f,
            (2.616, -2.491 + 0.783 * t, 1.786),
            (3.255, -0.479, 1.648 + 0.111 * t),
            46 + 9 * t,
        )


for f in frames:
    if f <= 496:
        first(f)
    else:
        second(f)
for blink in (36, 90, 128, 185, 217, 247, 299, 360, 427, 484, 524, 568, 613, 672, 706):
    motion.blink(h.face, blink)
for start, end, name in beats:
    if name != "line33":
        motion.speak(
            h.face,
            json.loads((base / "board" / f"{name}.json").read_text())["letters"],
            start + 3,
        )
jumps(cam, cam.data)
if not want:
    draft_review.review(out, "call", frames, {"roti": h}, cam)
render(out, stop, [], want)
