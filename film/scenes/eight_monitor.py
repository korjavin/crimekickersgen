"""Part Eight · Roti's workbench. CLI: -- DIR who|eight|shrink|years [half] [frames].
Each cut starts at frame 1. Board audio slots at 24 fps start at 182/261/479/759.
One camera axis from the scope to the board. The pocket watch rests in a stand
and the microphone remains fixed to the desk, leaving both hands free.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s07_people import X, Yt, Zt
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import roti, rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_lab as lab
from sets.home import group

LENGTH = {"who": 79, "eight": 111, "shrink": 60, "years": 144}
OFFSET = {"who": 0, "eight": 79, "shrink": 297, "years": 577}
out, part, half, want = parse(sys.argv, tuple(LENGTH))
Path(out).mkdir(parents=True, exist_ok=True)
stop = LENGTH[part]
sc = kit.stage(bg="#172f45")
sc.render.dither_intensity = 0
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.68, -1), 2.65)
cam = kit.camera((0, -3, 1.4), (0, 0, 1.13), 43)
lab.build()
gold, brass, dark, wood, teal = lab.GOLD, lab.BRASS, lab.DARK, lab.WOOD, lab.TEAL
box, ball, disc, turn = lab.box, lab.ball, lab.disc, lab.turn
light = "*#54e6d9"
red = "*#ff5434"
cream = "*#ffedac"


def ring(at, r, w, axis, c):
    return lab.mesh(rtv02.torus(at, r, w, axis, 48, 10), c)


def bar(a, b, r, c):
    a, b = V(a), V(b)
    v = (b - a).normalized().orthogonal()
    return lab.mesh(kit.tube([(*a, r, r), (*b, r, r)], n=3, m=14, wide=v), c)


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


def timer_digit(value, x):
    codes = (
        "abcdef",
        "bc",
        "abdeg",
        "abcdg",
        "bcfg",
        "acdfg",
        "acdefg",
        "abc",
        "abcdefg",
        "abcdfg",
    )
    for s, dx, dz in [
        ("a", 0, 2),
        ("b", 1, 1),
        ("c", 1, -1),
        ("d", 0, -2),
        ("e", -1, -1),
        ("f", -1, 1),
        ("g", 0, 0),
    ]:
        if s in codes[value]:
            box(
                x - dx * 0.014,
                0.068,
                0.017 * dz,
                0.006 if dx else 0.024,
                0.003,
                0.026 if dx else 0.006,
                cream,
            )


digits = []


def screen():
    box(0, 0, 0, 0.83, 0.097, 0.475, brass, 0.012)
    box(0, 0.047, 0, 0.805, 0.014, 0.454, gold, 0.006)
    box(0, 0.057, 0, 0.774, 0.009, 0.428, dark, 0.004)
    box(0, 0.063, 0, 0.747, 0.003, 0.405, "*#0c2731")
    for i in range(-4, 5):
        box(-0.15 + i * 0.045, 0.066, 0, 0.001, 0.001, 0.38, "*#144951")
    for i in range(-4, 5):
        box(-0.15, 0.066, 0.045 * i, 0.408, 0.001, 0.001, "*#144951")
    for r in (0.058, 0.12, 0.18):
        ring((-0.15, 0.068, 0), r, 0.0015, (0, 1, 0), "*#24877d")
    for i in range(7):
        box(
            0.133 + i * 0.036,
            0.069,
            -0.143,
            0.024,
            0.002,
            0.013,
            light if i < 5 else "#32414a",
        )
    for x, c in ((0.33, gold), (0.287, light)):
        ball((x, 0.069, 0.147), (0.013, 0.005, 0.013), c)
    for i, value in enumerate((2, 0, 0, 8)):
        timer_digit(value, 0.316 - 0.05 * i - (0.019 if i > 1 else 0))
    for z in (0.004, 0.03):
        digits.append(box(0.231, 0.069, z, 0.006, 0.003, 0.006, cream))
    disc(0, 0, -0.441, 0.072, 0.219, dark)
    disc(0, 0, -0.441, 0.193, 0.026, brass)
    disc(0, 0, -0.418, 0.149, 0.014, gold)
    for i in range(-9, 10):
        box(i * 0.028, -0.050, 0.078, 0.011, 0.007, 0.172, dark)
    for x in (-0.35, 0.35):
        for z in (-0.2, 0.2):
            ball((x, -0.049, z), (0.009, 0.004, 0.009), gold)


def clock():
    # A pocket watch with a winding crown. Twelve brass indices, hour hand past eight.
    ball((0, 0, 0), (0.096, 0.026, 0.096), brass, 0.003)
    ring((0, 0.016, 0), 0.087, 0.009, (0, 1, 0), gold)
    ball((0, 0.023, 0), (0.081, 0.005, 0.081), cream)
    for i in range(12):
        t = i * math.tau / 12

        def radial(r, t=t):
            return (-math.sin(t) * r, 0.030, math.cos(t) * r)

        bar(
            radial(0.059 if i % 3 == 0 else 0.064),
            radial(0.073),
            0.003 if i % 3 == 0 else 0.0018,
            dark,
        )
    for angle, r, w in ((8.14, 0.046, 0.006), (1.6, 0.062, 0.0036)):
        a = angle * math.tau / 12
        bar((0, 0.033, 0), (-math.sin(a) * r, 0.033, math.cos(a) * r), w, dark)
    ball((0, 0.038, 0), (0.008, 0.003, 0.008), brass)
    ring((0, 0, 0.115), 0.018, 0.004, (0, 1, 0), gold)
    disc(0, 0, 0.091, 0.012, 0.017, brass)
    for x in (-0.043, 0.043):
        bar((x, 0.019, -0.098), (x, -0.019, -0.013), 0.006, gold)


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


def device():
    # Open bench prototype with copper field coils and a turquoise core.
    box(0, 0, 0.015, 0.46, 0.15, 0.029, dark, 0.003)
    bar((-0.217, 0, 0.1), (0.2, 0, 0.1), 0.041, teal)
    for i in range(11):
        x = -0.196 + i * 0.038
        ring((x, 0, 0.1), 0.055, 0.007, (1, 0, 0), gold if i % 3 == 0 else brass)
    bar((-0.17, 0, 0.169), (0.152, 0, 0.169), 0.008, light)
    for x in (-0.146, 0.146):
        box(x, 0, 0.079, 0.023, 0.085, 0.131, brass)
    ball((0.217, 0, 0.1), (0.022, 0.032, 0.032), light)


bench = group("support", table, (-2.22, -0.78, 0))
group("support", device, (-2.59, -0.517, 1.061), -0.3)
monitor = group("support", screen, (-2.35, -0.989, 1.502), -0.28)
watch = group("support", clock, (-1.586, -0.461, 1.164), 0.41)
watch.rotation_euler.x = 0.25
second = group(
    "watch.second",
    lambda: bar((0, 0, -0.013), (0, 0, 0.071), 0.0014, "#cb332d"),
    (0, 0.036, 0),
    parent=watch,
)
for n in range(16):
    ring(
        (-1.585 + 0.014 * n, -0.468 - 0.011 * n, 1.068),
        0.008,
        0.0018,
        (0, 0, 1) if n % 2 else (0.7, 0.7, 0),
        gold,
    )
box(-1, -3.93, 2.1, 10, 0.12, 4.2, teal)
for n in range(20):
    box(-4 + 0.35 * n, -3.84, 2, 0.017, 0.024, 4, dark)

group("support", mike, (-1.936, -0.414, 1.061))
sweep = group(
    "monitor.sweep",
    lambda: bar((0, 0, 0), (0, 0, 0.176), 0.002, light),
    (-0.15, 0.073, 0),
    parent=monitor,
)
blips = []
for i in range(2):
    b = ball((0, 0, 0), (0.014, 0.007, 0.014), [gold, red][i])
    b.parent = monitor
    blips.append(b)
h = roti.build()
start = (-1.986, 0.245, 0)
yaw = 0.45
frames = list(span(want, stop))
for f in frames:
    u = f + OFFSET[part]
    key(sweep, f, rotation_euler=(0, u * 0.052, 0))
    for i, b in enumerate(blips):
        key(
            b,
            f,
            location=(
                -0.15 + 0.09 * math.sin(u * 0.023 + i * 3),
                0.08,
                0.06 * math.cos(u * 0.023 + i * 1.6),
            ),
            scale=(0.93 + 0.26 * math.sin(u * 0.13 + i),) * 3,
        )
    for c in digits:
        key(c, f, hide_render=(u % 24) > 14)
    key(second, f, rotation_euler=(0, -(u // 24 + 13) * math.tau / 60, 0))
    # From the scope to the watch, then across to the board. The watch and mic never move.
    down = ease(u, 32, 55) - ease(u, 119, 135)
    board = ease(u, 128, 157) - ease(u, 174, 195) + ease(u, 661, 700)
    snap = ease(u, 289, 304) - ease(u, 311, 335)
    point = ease(u, 76, 93) - ease(u, 111, 135)
    gesture = ease(u, 122, 151) - ease(u, 170, 194)
    question = ease(u, 588, 609) - ease(u, 653, 682)
    shift = math.sin(u * 0.075)
    turn = -0.5 + 0.58 * down + 1.66 * board + 0.036 * shift
    tip = 0.17 + 0.37 * down + 0.18 * board + 0.09 * snap + 0.029 * math.cos(u * 0.18)
    lean = 0.07 + 0.047 * down + 0.118 * snap + 0.014 * shift
    a = motion.idle(h, f, u / 24)
    a["spine"] = Zt(turn * 0.26) @ X(lean * 0.53)
    a["chest"] = Zt(turn * 0.48) @ X(lean)
    a["neck"] = Zt(turn * 0.69) @ X(tip * 0.48)
    a["head"] = Zt(turn) @ X(tip) @ Yt(0.045 * shift - 0.074 * question)
    hands.shape(h, "L", open=0.87 * gesture + 0.8 * question)
    hands.shape(h, "R", point=point, open=0.75 * question)
    a = motion.touch(
        h,
        f,
        a,
        (0, 0, 0),
        "L",
        (0.573, -0.24, 1.451),
        gesture,
        (0.89, -0.27, 0.05),
        (0.86, 0.65, -1),
        (0.02, 0, 1),
    )
    a = motion.touch(
        h,
        f,
        a,
        (0, 0, 0),
        "R",
        (-0.408, -0.346, 1.816),
        point,
        (0.08, -0.13, 1),
        (-1, 0.29, -0.9),
        (0.96, 0, 0),
    )
    for side, s in (("L", 1), ("R", -1)):
        a = motion.touch(
            h,
            f,
            a,
            (0, 0, 0),
            side,
            (s * 0.4, -0.381, 1.41),
            question,
            (s * 0.61, -0.58, 0.42),
            (s * 0.9, 0.4, -1),
            (0, 0, 1),
        )
    put(h, f, a, (0, 0, 0), start, yaw)
    sad = ease(u, 675, 704)
    stern = 0.79 * (1 - sad) * (1 - snap)
    h.face.set(
        f,
        cold=stern,
        shout=0.48 * snap,
        sad=0.84 * sad,
        left=0.48 * board,
        right=0.35 * (1 - down) * (1 - board),
        down=0.15 * point,
    )
    if part == "who":
        t = ease(f, 1, 79)
        shot(
            cam,
            f,
            (-0.705 + 0.09 * t, 1.386 - 0.16 * t, 2.081),
            (-2.129 + 0.15 * t, -0.468, 1.488 - 0.08 * t),
            41,
        )
    elif part == "eight":
        if f <= 22:
            shot(cam, f, (-0.973, -1.62, 1.62), (-1.948, 0.10, 1.645), 49)
        elif f <= 48:
            shot(
                cam,
                f,
                (-1.86, 0.137, 1.616),
                (-1.587, -0.452, 1.164),
                53 + 4 * ease(f, 23, 48),
            )
        else:
            t = ease(f, 51, 106)
            shot(
                cam,
                f,
                (-0.67 - 0.216 * t, -2.61, 1.53),
                (-1.905 + 0.84 * t, 0.15, 1.554 - 0.25 * t),
                49 - 15 * t,
            )
    elif part == "shrink":
        shot(
            cam,
            f,
            (-1.405, -1.558, 1.726),
            (-1.945, 0.106, 1.754),
            56 + 3 * ease(f, 1, 60),
        )
    elif part == "years":
        t = ease(f, 44, 138)
        shot(
            cam,
            f,
            (-1.2 + 0.63 * t, -1.99 - 1.83 * t, 1.71 - 0.09 * t),
            (-1.895 + 1.43 * t, 0.105, 1.585 - 0.385 * t),
            47 - 12 * t,
        )
for center in {"who": [38], "eight": [51], "shrink": [37], "years": [36, 88]}[part]:
    motion.blink(h.face, center)
if part != "who":
    audio = root.parent / "out/film8/v4/en" / f"{part}.json"
    motion.speak(h.face, json.loads(audio.read_text())["letters"], 4)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, part, frames, {"roti": h}, cam)
render(out, stop, [], want)
