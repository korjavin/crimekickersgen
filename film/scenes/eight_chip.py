"""Eight inserts 163 (1–80, 81–170) and 291 (171–218).
blender -b --python scenes/eight_chip.py -- DIR [half] [frames]
"""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from eight_capsule import banks, build
from four_kitchen import box, egg, group, kit, mat
from s09_common import parse, put, span

from heroes import rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_receiver

audit = 'audit' in sys.argv
out, _, half, want = parse([a for a in sys.argv if a != 'audit'])
stop = 218
sc = kit.stage(bg="#151931")
sc.render.resolution_percentage = 50 if half else 100
sc.eevee.taa_render_samples = 4
kit.sun((0.43, 0.57, -1), 2.65)
cam = kit.camera((0, -4, 1), (0, 0, 1))
cam.data.clip_start = 0.004
jar, amber = build(False, opening=True)
box(0.74, 0.04, 0.346, 0.37, 0.38, 0.69, "#2c3a54")
box(0.74, 0.04, 0.672, 0.45, 0.46, 0.046, "#9baec8")
for i in range(-3, 4):
    box(0.74 + i * 0.044, -0.154, 0.58, 0.021, 0.007, 0.063, "#121427", 0.001)
inspection = group("assembly line", banks)
h = rtv02.build()
eight_receiver.build(h)
rtv02.crisp(h)


def gesture():
    skin = "#f4a964"

    def shape(c, pts, edge=0):
        o = kit.mesh(
            "hand", kit.tube([(*p, r, r) for *p, r in pts], wide=(0, 1, 0.1)), mat(c)
        )
        if edge:
            kit.ink_outline(o, edge)

    shape("#29223c", [(0.29, 0, 0.079, 0.077), (0.7, 0, 0.139, 0.088)])
    shape("#eaf7ff", [(0.233, 0, 0.069, 0.061), (0.262, 0, 0.074, 0.061)])
    egg((0.218, -0.059, 0.063), (0.011, 0.005, 0.011), "#edaa49", 0.001)
    egg((0.162, 0, 0.052), (0.071, 0.061, 0.045), skin, 0)
    shape(
        skin,
        [
            (0.149, -0.027, 0.058, 0.021),
            (0.087, -0.031, 0.055, 0.017),
            (0.016, -0.029, 0.025, 0.014),
        ],
        0.0007,
    )
    for j in range(3):
        y = 0.002 + 0.022 * j
        shape(
            skin,
            [
                (0.148, y, 0.049, 0.015),
                (0.105 + 0.006 * j, y, 0.029, 0.015),
                (0.111 + 0.008 * j, y, -0.002, 0.013),
                (0.138 + 0.005 * j, y, -0.005, 0.011),
            ],
            0.0007,
        )
    shape(
        skin,
        [
            (0.17, -0.043, 0.051, 0.022),
            (0.143, -0.06, 0.029, 0.021),
            (0.129, -0.042, 0.019, 0.016),
        ],
        0.0008,
    )


finger = group("that one", gesture)
for f in span(want, stop):
    last = f > 170
    key(inspection, f, location=(0, 0, -10 if last else 0))
    put(h, f, h.hang, (0, 0, 0), (-1.56, 3.02, 0 if last else -10), 0.28)
    rtv02.scan(h, f, glow=0, spot=0, point=0)
    point = ease(f, 174, 197)
    key(
        finger,
        f,
        location=(
            1.61 - 0.678 * point if last else 7,
            0,
            1.27 - 0.143 * point + 0.032 * ease(f, 201, 218),
        ),
    )
    if f <= 80:
        u = ease(f, 1, 80)
        shot(
            cam,
            f,
            (0.51 + 0.25 * u, -0.982 + 0.257 * u, 1.32 - 0.093 * u),
            (0.74, 0, 1.173 - 0.03 * u),
            48 + 11 * u,
        )
    elif f <= 170:
        u = ease(f, 81, 161)
        shot(
            cam,
            f,
            (0.79 + 0.41 * u, -0.86 - 1.42 * u, 1.34 + 0.87 * u),
            (0.74, 0.03 + 0.91 * u, 1.165 + 0.17 * u),
            45 - 11 * u,
        )
    else:
        u = ease(f, 174, 218)
        shot(
            cam,
            f,
            (1.02, -1.47 + 0.53 * u, 1.21),
            (0.529 + 0.224 * u, 0, 1.329 - 0.146 * u),
            44 + 4 * u,
        )
jumps(cam, cam.data)
if not want:
    draft_review.review(out, "chip", list(span(want, stop)), {"robot": h}, cam)
if not audit:
    render(out, stop, [], want)
