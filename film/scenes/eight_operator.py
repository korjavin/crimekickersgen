"""The voice behind the robot. -- DIR [half] [frames].
1..178 sandwich. 179..266 signal lost. 267..358 live mic. 359..421 admission.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s09_common import parse, span

import kit
from scene import ease, jumps, key, render, shot
from sets.eight_lab import ball, box, disc
from sets.eight_office import blue, clerk, gold, ink, led, monitor, walls
from sets.home import group

out, _, half, want = parse(sys.argv)
Path(out).mkdir(parents=True, exist_ok=True)
stop = 421
sc = kit.stage(bg="#151931")
sc.eevee.taa_render_samples = 4
sc.render.dither_intensity = 0
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.43, 0.57, -1), 2.65)
cam = kit.camera((0, -2, 1.3), (0, 0, 1.1))
walls()
h = clerk(headset=True)


def desk():
    box(0, -0.565, 0.715, 2.1, 0.67, 0.092, blue)
    box(0, -0.905, 0.728, 2.08, 0.015, 0.022, led)
    for s in (-1, 1):
        box(s * 0.9, -0.6, 0.33, 0.13, 0.58, 0.67, ink)


group("support", desk)
box(0, 0.184, 0.77, 0.48, 0.13, 0.87, ink)
box(0, 0, 0.411, 0.48, 0.41, 0.09, ink)
disc(0, 0, 0, 0.074, 0.4, ink)
for i in range(-4, 5):
    box(
        0.02 + i * 0.036,
        -0.567,
        0.774,
        0.029,
        0.03,
        0.021,
        led if i == 0 else "#bbc3be",
    )
    box(0.02 + i * 0.036, -0.624, 0.774, 0.029, 0.03, 0.021, ink)
for z in (0.14, 0.34, 0.54, 0.74, 0.94, 1.14, 1.34, 1.54, 1.74, 1.94):
    box(1.59, 1.8, z, 0.85, 0.58, 0.189, ink)
    for i in range(7):
        box(1.31 + i * 0.047, 1.5, z, 0.026, 0.015, 0.031, led if i % 2 else "*#ffac34")
box(0.032, -0.846, 1.09, 0.053, 0.077, 0.63, ink)
box(0, -0.845, 1.338, 0.86, 0.072, 0.525, ink)
box(0, -0.803, 1.338, 0.82, 0.014, 0.47, "#473558")
display = monitor(root.parent / "out/film8/v4/render/rug/f_0152.png", 0.79, 0.445)
display.location = (0, -0.79, 1.338)
display.rotation_euler.z = math.pi
restored = monitor(root.parent / "out/film8/v4/render/silence/f_0595.png", 0.79, 0.445)
restored.rotation_euler.z = math.pi
# The picture moves again before the operator says he can see Roti.
feed = next(
    node
    for node in restored.active_material.node_tree.nodes
    if node.type == "TEX_IMAGE"
)
feed.image.source = "SEQUENCE"
feed.image_user.frame_start = 267
feed.image_user.frame_offset = 594
feed.image_user.frame_duration = 36
feed.image_user.use_auto_refresh = True
bars = []
for i in range(24):
    bars.append(
        box(
            0,
            -0.78,
            1.12 + 0.0188 * i,
            0.797,
            0.005,
            0.019,
            ("#637da1", "#1a2636", "#3c5670", "#5b6275")[i % 4],
        )
    )
# Two RF status lamps and a short aerial.
disc(-0.78, -0.43, 0.76, 0.072, 0.08, ink)
disc(-0.78, -0.43, 0.82, 0.005, 0.335, gold)
lamp = ball((-0.78, -0.43, 1.157), (0.025, 0.025, 0.025), led)
ball((-0.78, -0.43, 1.157), (0.022, 0.022, 0.022), "*#fb5b46")


def stick():
    disc(0, 0, 0, 0.017, 0.155, ink)
    ball((0, 0, 0.155), (0.041, 0.041, 0.045), "#e24236")


disc(-0.218, -0.393, 0.76, 0.091, 0.042, ink)
disc(-0.218, -0.393, 0.801, 0.073, 0.012, gold)
control = group("lever", stick, (-0.218, -0.393, 0.813))


def bread():
    for z in (-0.032, 0.039):
        ball((0, 0, z), (0.101, 0.079, 0.027), "#c5762e")
        ball((0, 0, z + 0.009), (0.094, 0.075, 0.026), "#ffe398")
    box(0, 0.002, 0, 0.176, 0.134, 0.015, "#5b9c3e")
    ball((0.02, 0, 0.016), (0.081, 0.075, 0.013), "#df4533")
    box(-0.004, 0.012, 0.018, 0.17, 0.13, 0.01, gold)


lunch = group("sandwich", bread)


def speech(name):
    return json.loads((root.parent / "out/film8" / f"{name}.json").read_text())[
        "letters"
    ]


talk = [
    (124, speech("v4/en/line54")),
    (270, speech("v4/en/mic")),
    (362, speech("v4/en/line69")),
]
frames = list(span(want, stop))
for f in frames:
    laugh = (1 - ease(f, 1, 25)) * (0.5 + 0.5 * math.sin(f * 0.81))
    outage = 179 <= f <= 266
    key(restored, f, location=(0, -0.784, 1.338 if f >= 267 else -4))
    shame = ease(f, 321, 353)
    confusion = ease(f, 179, 217) - ease(f, 309, 336)
    key(lamp, f, location=(0, 0, -3 if outage else 0))
    for i, o in enumerate(bars):
        key(
            o,
            f,
            location=(0.018 * math.sin(f * 0.7 + 2 * i), 0.01, 0 if outage else -5),
        )
    key(
        h.head,
        f,
        rotation_euler=(
            0.06 - 0.22 * laugh + 0.27 * shame,
            -0.18 * confusion,
            0.12 * math.sin(0.055 * f) + 0.28 * confusion,
        ),
    )
    for eye in h.eyes:
        key(
            eye,
            f,
            scale=(
                0.91,
                1,
                0.85 + 0.3 * confusion - 0.81 * max(0, 1 - abs(f - 327) / 3),
            ),
        )
    lip = 0
    for start, letters in talk:
        tm = (f - start) / 24
        for char, a, b in letters:
            if a < tm < b and char.lower() in "aeiou":
                lip = max(lip, math.sin(math.pi * (tm - a) / (b - a)))
    key(
        h.mouth,
        f,
        scale=(
            0.034 + 0.01 * laugh,
            0.009,
            0.006 + 0.018 * lip + 0.022 * laugh + 0.006 * confusion,
        ),
    )
    angle = 0.24 * math.sin(0.08 * f) * (1 - ease(f, 27, 51)) - 0.12 * confusion
    key(control, f, rotation_euler=(0, angle, 0))
    grip = V(
        (-0.218 + 0.155 * math.sin(angle), -0.393, 0.813 + 0.155 * math.cos(angle))
    )
    h.arm(
        f,
        -1,
        (-0.306, -0.129, 0.757),
        grip + V((-0.023, 0.063, -0.015)),
        grip + V((0.042, -0.059, 0.01)),
    )
    bite = ease(f, 37, 77) - 0.16 * ease(f, 78, 101) - 0.84 * ease(f, 123, 170)
    mouth = ease(f, 321, 341) - ease(f, 357, 387)
    p = V((0.277 - 0.222 * bite, -0.374 + 0.15 * bite, 0.83 + 0.235 * bite))
    key(lunch, f, location=p)
    hand = (p + V((0, 0, -0.065))).lerp(V((0.05, -0.178, 1.023)), mouth)
    h.arm(
        f,
        1,
        (0.315, -0.068 - 0.13 * mouth, 0.715 + 0.101 * bite + 0.123 * mouth),
        hand + V((0.038, 0.077, 0.002)),
        hand + V((-0.043, -0.063, 0.008)),
    )
    if f < 51 or 179 <= f <= 232 or 267 <= f <= 302:
        shot(cam, f, (0.79, 0.78, 1.466), (0.018, -0.649, 1.204), 33)
    elif f < 123:
        shot(cam, f, (-0.89, -0.79, 1.164), (0.023, -0.13, 1.02), 45)
    else:
        shot(cam, f, (-0.59, -0.76, 1.27), (-0.012, -0.066, 1.10), 48 + 8 * shame)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, "operator", frames, {}, cam)
render(out, stop, [], want)
