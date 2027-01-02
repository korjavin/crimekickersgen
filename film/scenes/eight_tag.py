"""Eight, post-credit sequence 310–323. Local 1–396 = master 7132–7527.
blender -b --python scenes/eight_tag.py -- DIR [half] [frames]
"""

import sys
from math import pi, sin
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from eight_capsule import build, disc, ice, ink, lathe, silver, steel
from five_audience import NAVY, orb, segment
from four_kitchen import box, egg, group, kit, mat
from mathutils import Quaternion
from mathutils import Vector as V
from s09_common import parse, put, span
from seven_parts import chip

from heroes import rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_office, eight_receiver

audit = 'audit' in sys.argv
out, _, half, want = parse([a for a in sys.argv if a != 'audit'])
stop = 396
sc = kit.stage(bg="#151931")
sc.render.resolution_percentage = 50 if half else 100
sc.eevee.taa_render_samples = 4
kit.sun((0.43, 0.57, -1), 2.65)
cam = kit.camera((0, -4, 1), (0, 0, 1))
cam.data.clip_start = 0.004
jar, amber = build(False, opening=True)
owner, clerk = "#f4a964", "#ffbd7e"
cuff, suit, shirt = "#eaf7ff", "#29223c", "#9ec9da"
gold = "#edaa49"
# The two work stations are at right angles to the trolley track.
box(0.74, 0.04, 0.346, 0.37, 0.38, 0.69, steel)
box(0.74, 0.04, 0.672, 0.45, 0.46, 0.046, silver)
for i in range(-3, 4):
    box(0.74 + i * 0.044, -0.154, 0.58, 0.021, 0.007, 0.063, ink, 0.001)
for i in range(-3, 4):
    box(i * 1.6, 4.76, 2.24, 1.35, 0.17, 1.84, ink)
    for j in range(5):
        box(i * 1.6, 4.66, 1.56 + j * 0.335, 1.21, 0.05, 0.22, steel)
        for k in range(4):
            box(
                i * 1.6 - 0.49 + k * 0.11,
                4.63,
                1.56 + j * 0.335,
                0.067,
                0.018,
                0.036,
                ice if (i + j + k) % 3 else "#be3424",
                0,
            )
    box(i * 1.6, 4.72, 3.38, 1.25, 0.1, 0.047, ice, 0)


def pipe(coords, colour, stroke=0.001):
    o = kit.mesh(
        "profile",
        kit.tube([(*pt, d, d) for *pt, d in coords], wide=(0, 1, 0.1)),
        mat(colour),
    )
    if stroke:
        kit.ink_outline(o, stroke)
    return o


def sleeve(x, y, z, sign, who):
    # Local +X runs toward the elbow of the proprietor.
    def ring(a, b, r, c):
        pipe([(x + sign * a, y, z, r), (x + sign * b, y, z, r)], c, 0.0007)

    ring(0, 0.054, 0.042, who)
    ring(0.061, 0.098, 0.054, cuff)
    if sign > 0:
        ring(0.117, 0.77, 0.072, shirt if who == clerk else suit)
    else:
        pipe(
            [
                (-1.11, y, 1.07, 0.06),
                (-1.31, y, 1.061, 0.06),
                (-1.43, y, 1.089, 0.066),
                (-1.49, y, 1.313, 0.078),
            ],
            shirt,
        )
    egg((x + sign * 0.057, y - 0.05, z), (0.011, 0.005, 0.011), gold, 0.0006)


def grasp(who):
    # The chip lies face up. The pads meet its lower and upper faces at x=.044.
    sleeve(0.193, 0, 0.026, 1, who)
    egg((0.153, 0, 0.021), (0.063, 0.057, 0.044), who, 0)
    pipe(
        [
            (0.148, -0.032, 0.024, 0.024),
            (0.106, -0.041, 0.051, 0.022),
            (0.071, -0.046, 0.048, 0.019),
            (0.046, -0.042, 0.0375, 0.016),
        ],
        who,
    )
    pipe(
        [
            (0.150, -0.006, 0.002, 0.017),
            (0.11, -0.014, -0.029, 0.015),
            (0.074, -0.021, -0.024, 0.014),
            (0.044, -0.024, -0.013, 0.013),
        ],
        who,
    )
    for j in range(3):
        y = 0.012 + 0.021 * j
        pipe(
            [
                (0.155, y, 0.022, 0.014),
                (0.113 + 0.006 * j, y, -0.002, 0.013),
                (0.115 + 0.008 * j, y, -0.028, 0.012),
                (0.136 + 0.005 * j, y, -0.03, 0.01),
            ],
            who,
            0.0006,
        )


def cart():
    box(0, 0, 0.145, 1.49, 0.95, 0.09, steel)
    box(0, 0, 0.178, 1.48, 0.93, 0.025, silver)
    box(0, -0.478, 0.145, 1.39, 0.015, 0.022, gold, 0.001)
    for s in (-1, 1):
        for d in (-1, 1):
            o = lathe([(-0.041, 0.082), (0.041, 0.082)], ink, "y")
            o.location = (s * 0.55, 0.36 * d, 0.082)
            o = lathe([(-0.043, 0.046), (0.043, 0.046)], silver, "y")
            o.location = (s * 0.55, 0.36 * d, 0.082)
            box(s * 0.55, 0.36 * d, 0.094, 0.064, 0.098, 0.067, steel)
        pipe(
            [
                (-0.694, s * 0.355, 0.178, 0.024),
                (-0.694, s * 0.355, 0.958, 0.024),
                (-0.762, s * 0.355, 1.041, 0.024),
                (-0.903, s * 0.355, 1.041, 0.024),
            ],
            gold,
        )
    bar = lathe([(-0.355, 0.024), (0.355, 0.024)], gold, "y")
    bar.location = (-0.903, 0, 1.041)
    for y in (-0.21, 0.21):
        sleeve(-0.996, y, 1.07, -1, clerk)
        egg((-0.948, y, 1.071), (0.066, 0.055, 0.034), clerk, 0)
        for j in range(4):
            b = y + (j - 1.5) * 0.024
            pipe(
                [
                    (-0.936, b, 1.081, 0.015),
                    (-0.898, b, 1.08, 0.014),
                    (-0.866, b, 1.056, 0.013),
                    (-0.87, b, 1.026, 0.012),
                ],
                clerk,
            )
        pipe(
            [
                (-0.96, y + 0.042, 1.069, 0.018),
                (-0.931, y + 0.052, 1.032, 0.016),
                (-0.903, y + 0.058, 1.006, 0.013),
            ],
            clerk,
        )


trolley = group("retrieval trolley", cart)

porter = eight_office.clerk(standing=True)
for upper, fore, wrist, palm, digits in porter.parts.values():
    for part in (upper, fore, wrist, palm, *digits):
        part.hide_render = True
        for child in part.children_recursive:
            child.hide_render = True
for o in porter.root.children:
    if o.type == "MESH" and o.location.z < 0.88:
        o.hide_render = True
        for child in o.children_recursive:
            child.hide_render = True
legs = {}
for s in (-1, 1):
    legs[s] = [
        orb(None, (0, 0, 0), dims, c)
        for dims, c in [
            ((0.095, 0.095, 1), NAVY),
            ((0.075, 0.075, 1), NAVY),
            ((0.156, 0.087, 0.063), ink),
        ]
    ]
    orb(porter.root, (s * 0.10, 0, 0.91), (0.106, 0.127, 0.144), NAVY)


def push(f, x):
    key(porter.root, f, location=(x - 1.49, 0, 0), rotation_euler=(0, 0, pi / 2))
    key(porter.head, f, rotation_euler=(-0.12 - 0.13 * ease(f, 65, 112), 0, -0.18))
    key(porter.mouth, f, scale=(0.035, 0.007, 0.005))
    strides = [0, 0.22, 0.22, 0.50, 0.78, 1.06, 1.34, 1.34]
    if f < 65:
        p = min(1.9999, (f - 1) / 29 * 2)
    else:
        p = 2 + min(4.9999, (f - 65) / 47 * 5)
    step = int(p)
    for s in (-1, 1):
        active = step % 2 == int(s > 0)
        advance = strides[step]
        if active:
            a, b = strides[max(0, step - 1)], strides[step + 1]
            advance = a + (b - a) * ease(p - step, 0, 1)
        lift = 0.075 * sin(pi * (p - step)) if active else 0
        foot = V((-3.34 + advance, s * 0.125, 0.065 + lift))
        thigh, shin, boot = legs[s]
        hip = V((x - 1.49, s * 0.11, 0.91))
        ankle = foot + V((0, 0, 0.04))
        knee = hip.lerp(ankle, 0.5) + V((0.097 + 0.86 * lift, 0.023 * s, 0))
        segment(thigh, hip, knee, f)
        segment(shin, knee, ankle, f)
        key(boot, f, location=foot + V((0.056, 0, 0)))


h = rtv02.build()
eight_receiver.build(h)
rtv02.crisp(h)


def socket():
    disc(0, 0, 1.921, 0.239, 0.01, ink)
    disc(0, 0, 1.93, 0.222, 0.006, silver)
    disc(0, 0, 1.936, 0.196, 0.006, steel)
    box(0, 0, 1.944, 0.193, 0.193, 0.004, ink, 0.0007)
    for s in (-1, 1):
        for t in (-1, 1):
            disc(0.115 * s, 0.115 * t, 1.942, 0.013, 0.004, silver)
            box(0.115 * s, 0.115 * t, 1.946, 0.017, 0.003, 0.001, ink, 0)
        for j in range(-4, 5):
            box(s * 0.071, j * 0.014, 1.948, 0.019, 0.006, 0.004, gold, 0)
            box(j * 0.014, s * 0.071, 1.948, 0.006, 0.019, 0.004, gold, 0)
    for j in range(7):
        box(0, -0.14 - j * 0.006, 1.943, 0.053, 0.003, 0.001, ice if j % 2 else ink, 0)
    axle = lathe([(-0.095, 0.028), (0.095, 0.028)], ink, "y")
    axle.rotation_euler.z = pi / 2
    axle.location = (0, 0.25, 1.926)


port = group("chip socket", socket)


def liner():
    for bottom, radius, colour in [
        (-0.004, 0.243, steel),
        (-0.009, 0.210, ink),
        (-0.014, 0.146, silver),
        (-0.018, 0.125, steel),
        (-0.020, 0.086, ink),
    ]:
        disc(0, 0, bottom, radius, 0.007, colour)
    for j in range(-2, 3):
        box(0, 0.026 * j, -0.021, 0.116 - 0.013 * abs(j), 0.009, 0.002, silver, 0)
    for s in (-1, 1):
        for d in (-1, 1):
            disc(0.159 * s, 0.159 * d, -0.009, 0.009, 0.006, silver)


lining = group("lid lining", liner)


def stock():
    box(0, 0, 0.673, 0.42, 0.29, 1.346, steel)
    box(0, 0, 1.353, 0.99, 0.58, 0.037, silver)
    box(0, 0, 1.374, 0.96, 0.55, 0.013, ink)
    for i in range(-2, 3):
        for j in range(-1, 2):
            box(0.183 * i, 0.174 * j, 1.382, 0.17, 0.17, 0.008, steel, 0)
            if (i, j) != (0, 0):
                chip(False).location = (0.183 * i, 0.174 * j, 1.386)


tray = group("blanks", stock, at=(0, -0.82, 0))
blank = chip(False)
offer = group("technician", lambda: grasp(clerk))
take = group("proprietor", lambda: grasp(owner))


# Lift the bell by its top handle, then leave the other hand free to take the chip.
def lift_hand():
    sleeve(0.153, 0.012, 0.09, 1, owner)
    egg((0.102, 0.011, 0.077), (0.079, 0.058, 0.044), owner, 0)
    for j in range(4):
        y = 0.046 - 0.024 * j
        pipe(
            [
                (0.085, y, 0.078, 0.016),
                (0.042, y, 0.076, 0.015),
                (-0.023, y, 0.053, 0.015),
                (-0.045, y, 0.018, 0.013),
            ],
            owner,
        )
    pipe(
        [
            (0.11, -0.024, 0.074, 0.022),
            (0.069, -0.052, 0.049, 0.02),
            (0.032, -0.039, 0.021, 0.018),
        ],
        owner,
    )


lift = group("lift", lift_hand)
for f in span(want, stop):
    slide = ease(f, 1, 30) * 0.22 + ease(f, 65, 112) * 1.12
    x = -1.85 + slide
    push(f, x)
    base = V((x, 0, 0.19))
    key(trolley, f, location=(x, 0, 0))
    key(port, f, location=base)
    hinge = V((0, 0.25, 1.926))
    angle = -1.21 * ease(f, 291, 313) - 0.048 * sin(pi * ease(f, 313, 321))
    rot = Quaternion((1, 0, 0), angle)
    put(h, f, {**h.hang, "head": rot}, (0, 0, 0), base, 0)
    key(
        lining,
        f,
        location=base + hinge + rot @ V((0, -0.25, -0.041)),
        rotation_euler=(angle, 0, 0),
    )
    local = h.rest["head"]
    shift = local.translation - hinge
    key(
        h.rig.pose.bones["head"],
        f,
        location=local.to_3x3().inverted() @ (rot @ shift - shift),
    )
    rtv02.scan(h, f, glow=0, point=0, spot=0)

    up = ease(f, 189, 218)
    bell = V((0.74 + 0.34 * up**2 + 1.1 * ease(f, 219, 251), 0, 1.04 + up * 0.59))
    key(jar, f, location=bell)
    key(
        lift,
        f,
        location=bell + V((3 * (f < 169) + 0.6 * (1 - ease(f, 166, 187)), 0, 0.339)),
    )
    key(tray, f, location=(0, -0.82, -8 if f < 121 else 0))
    show = ease(f, 122, 149) - ease(f, 209, 231)
    offered = V((0, -0.82, 1.449 + 0.093 * show - 8 * (f < 121)))
    tilt = (-0.89 * show, 0, pi)
    key(blank, f, location=offered, rotation_euler=tilt)
    key(
        offer,
        f,
        location=offered + V((-0.93 * ease(f, 231, 256), 0, 0)),
        rotation_euler=tilt,
    )
    grab = 1 - ease(f, 218, 244)
    raise_chip = ease(f, 248, 283)
    approach = ease(f, 321, 369)
    lower = ease(f, 373, 396)
    item = V(
        (
            0.74 - 0.38 * raise_chip - 0.87 * approach,
            0.011 - 0.26 * raise_chip + 0.249 * approach,
            1.14 + 1.317 * raise_chip - 0.184 * approach - 0.088 * lower,
        )
    )
    turn = (pi / 2 - 0.23 * raise_chip - 1.24 * approach - 0.101 * lower, 0, 0)
    key(amber, f, location=item, rotation_euler=turn)
    key(
        take,
        f,
        location=item + V((3 * (f < 217) + 0.87 * grab, 0, 0)),
        rotation_euler=turn,
    )
    if f <= 60:
        pan = ease(f, 4, 50)
        shot(
            cam,
            f,
            (x + 0.52, -2.61, 1.52 + 0.58 * pan),
            (x + 0.15 - 0.08 * pan, 0, 1.35 + 0.60 * pan),
            39 + f * 0.08,
        )
    elif f <= 120:
        shot(cam, f, (-0.58, -4.75, 1.36), (-1.50 + slide * 0.73, 0, 1.22), 35)
    elif f <= 168:
        shot(
            cam, f, (0.19, -1.62, 1.92), (0, -0.82, 1.416 + 0.084 * show), 50 + 6 * show
        )
    elif f <= 216:
        shot(cam, f, (0.81, -1.22, 1.48), (0.74, 0, 1.235 + 0.064 * sin(up * pi)), 47)
    elif f <= 288:
        shot(
            cam,
            f,
            item + V((-0.15, -0.71, 0.19)),
            item + V((0.065, 0, 0.015)),
            52 - 10 * raise_chip,
        )
    elif f <= 324:
        shot(
            cam, f, (-1.04, -1.62, 2.71), (-0.47, 0, 2.061), 42 + 5 * ease(f, 288, 324)
        )
    elif f <= 372:
        shot(
            cam,
            f,
            (-0.66, -1.02, 2.697),
            (-0.46 + 0.085 * (1 - approach), 0, 2.22),
            45 + 9 * approach,
        )
    else:
        shot(
            cam,
            f,
            (-0.563, -0.396, 2.581),
            (-0.495, 0, 2.20 - 0.06 * lower),
            52 + 9 * lower,
        )
jumps(cam, cam.data)
if not want:
    draft_review.review(out, "tag", list(span(want, stop)), {"robot": h}, cam)
if not audit:
    render(out, stop, [], want)
