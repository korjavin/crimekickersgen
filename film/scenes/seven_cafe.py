"""Dinner for two. One continuous 336 frame performance across the three cuts."""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from four_common import dialogue
from four_kitchen import (
    V,
    box,
    ease,
    egg,
    group,
    key,
    kit,
    mat,
    motion,
    phoboman,
    pose,
    render,
    seated,
    shot,
    span,
)

from heroes import lunchlady
from scene import jumps
from sets import home

out, *want = sys.argv[sys.argv.index("--") + 1 :]
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(1920, 1080, bg="#243151")
sc.eevee.taa_render_samples = 4
if want:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.58, -1), 2.7)
cam = kit.camera((0, -4, 1), (0, 0, 1))
wood = "#844127"
for j in range(19):
    box(0, (j - 9) * 0.34, -0.045, 11, 0.335, 0.09, ("#b66c43", "#a65838")[j % 2])
box(0, 2.52, 1, 11, 0.16, 6, "#ad5436")
box(0, 2.38, 1.96, 5.3, 0.10, 2.5, "*#263964")
for j in range(-10, 11):
    x = j * 0.25
    h = 1.3 + 0.28 * math.sin(26 * j)
    box(x, 2.30, h - 0.35, 0.247, 0.05, 0.79, "*#435881")
    box(x, 2.26, h + 0.05, 0.25, 0.04, 0.034, "*#d4e4ff")
    for i in range(3):
        box(
            x,
            2.26,
            h - 0.08 - 0.16 * i,
            0.067,
            0.04,
            0.079,
            "*#fdb872" if (i + j) % 3 else "*#223257",
        )
for x in (-2.62, -1.34, 0, 1.34, 2.62):
    box(x, 2.18, 1.92, 0.09, 0.16, 2.5, wood)
for z in (0.76, 2.17, 3.04):
    box(0, 2.14, z, 5.5, 0.18, 0.11, wood)
for x in (-1.35, 1.35):
    box(x, 0.9, 2.88, 0.018, 0.02, 1.56, "#401b21")
    egg((x, 0.9, 2.15), (0.282, 0.282, 0.152), "#e69229")
    egg((x, 0.9, 2.085), (0.235, 0.235, 0.12), "*#ffdf84")
box(0, -0.57, 0.711, 2.5, 0.90, 0.09, wood)
box(0, -0.57, 0.758, 2.51, 0.91, 0.016, "#e69a54")
for x in (-1, 1):
    for y in (-0.88, -0.22):
        box(x, y, 0.345, 0.09, 0.09, 0.69, wood)
seats = [home.chair("dinnerChair", mat("#9e4224")) for _ in range(2)]
for chair in seats:
    chair.scale = (1.34, 1.35, 1.18)
seats[0].location = (-0.61, 0.39, 0)


def soup():
    home.bowl(mat("#ffe3af"), mat("#356c88"), mat("#f0962b"), 0.153, 0.127)
    for i in range(7):
        egg(
            (0.084 * math.cos(i * 2.7), 0.078 * math.sin(i * 2.7), 0.108),
            (0.019, 0.011, 0.004),
            "#5f9142",
            0,
        )


bowls = [group("dinnerSoup", soup) for _ in range(2)]
p = phoboman.build()
l = lunchlady.build()
dialogue(
    p.face,
    json.loads((root.parent / "out/film7/board/chair.json").read_text())["letters"],
    105,
)
frames = list(span(want, 336))
for f in frames:
    pull = ease(f, 124, 165)
    seat = V((0.37 - 0.14 * pull, 0.26, 0))
    key(seats[1], f, location=seat)
    ask = ease(f, 78, 111) - ease(f, 153, 196)
    turn = ease(f, 107, 153)
    eyes = V((-0.54 + 1.09 * turn, -0.58 + 0.34 * ask, 0.93 + 0.62 * ask))
    base = seated(p, motion.idle(p, f, f / 24, 0.18), 0.555, 0.2)
    grip = ease(f, 103, 124) - ease(f, 165, 184)
    pose(
        p,
        f,
        (-0.56, 0.35, 0),
        0.17,
        eyes,
        {
            "L": (
                seat + V((-0.276, 0.26, 1.057)),
                (0.5, 0.46, -0.2),
                (0, 0, -1),
                0.6,
                grip,
            )
        },
        base=base,
        tilt=-0.095 * turn,
    )
    delivery = {}
    for i, (side, t0, sign) in enumerate([("R", 1, -1), ("L", 193, 1)]):
        t = f - t0
        down = ease(t, 0, 24)
        spot = V((sign * 0.40, -0.42 + 0.07 * (1 - down), 0.766 + 0.19 * (1 - down)))
        if t < 0:
            spot = V((sign * 0.43, 0.02, 1.12))
        key(bowls[i], f, location=spot, hide_render=t < 0)
        if t < 0:
            for child in bowls[i].children:
                key(child, f, hide_render=True)
        elif t == 0 or want:
            for child in bowls[i].children:
                key(child, f, hide_render=False)
        if i and t < 0:
            continue
        delivery["R"] = (
            spot + V((0.025 * sign, 0.122, 0.07)),
            (0, -1, -0.3),
            (0, 0, 1),
            0.44,
            (1 - ease(t, 25, 48)) * (ease(t, -20, 0) if i else 1),
        )
    pose(
        l,
        f,
        (0.03 + 2.35 * ease(f, 49, 100), 0.045, 0)
        if f < 193
        else (0.852 + 2.12 * ease(f, 243, 302), 0.045, 0),
        0,
        (-0.53 + 1.02 * ease(f, 144, 195), -0.42, 1.06 + 0.35 * ask),
        delivery,
        lean=0.19
        + 0.18 * (1 - ease(f, 24, 57) + ease(f, 169, 200) - ease(f, 220, 260)),
    )
    if f < 97:
        shot(cam, f, (-0.21, -3.15, 1.59), (-0.17, 0.08, 1.15), 37)
    elif f < 193:
        shot(cam, f, (-0.18, -2.82, 1.33), (-0.27, 0.20, 1.12), 45)
    else:
        shot(cam, f, (0, -3.4 - 0.92 * ease(f, 209, 336), 1.63), (0, 0.1, 1.12), 42)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, "cafe", frames, {"F": p, "L": l}, cam)
render(out, 336, [], want)
