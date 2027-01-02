"""Roti's workshop. Camera on the open -Y side. Shutters face south at y=2.8.
Centre pedestal table at (0,0), board z=.822. Clear floor on either side past
the chairs to x=+-2.8. The caller supplies the key sunlight.
"""

import math
from functools import lru_cache

from mathutils import Vector

import kit
from sets.home import group

TILE = 0.069
BOARD = 0.822
GOLD = "#eda941"
BRASS = "#b56629"
DARK = "#281c27"
WOOD = "#703626"
TEAL = "#103341"
GLOW = "*#ffdf89"
TAU = math.tau


@lru_cache(None)
def mat(c):
    if c.startswith("*"):
        return kit.flat("eightLab." + c, kit.hexc(c[1:]), True)
    return kit.toon("eightLab." + c, kit.hexc(c))


def box(x, y, z, w, d, h, c, ink=0):
    return kit.box(
        "eightLab.panel",
        (x - w / 2, x + w / 2),
        (y - d / 2, y + d / 2),
        (z - h / 2, z + h / 2),
        mat(c),
        ink,
    )


def mesh(geo, c, ink=0):
    obj = kit.mesh("eightLab.form", geo, mat(c))
    if ink:
        kit.ink_outline(obj, ink)
    return obj


def ball(p, r, c, ink=0):
    return mesh(kit.ball(p, r), c, ink)


def turn(x, y, z, profile, c, n=36, ink=0):
    return mesh(
        kit.rings(
            [
                [
                    (
                        x + r * math.cos(TAU * i / n),
                        y + r * math.sin(TAU * i / n),
                        z + h,
                    )
                    for i in range(n)
                ]
                for h, r in profile
            ]
        ),
        c,
        ink,
    )


def disc(x, y, z, r, h, c, n=36):
    return turn(x, y, z, [(0, r), (h, r)], c, n)


def square(s):
    # White sits to the left of the frame. h1 is the light near corner.
    return Vector(
        ((int(s[1]) - 4.5) * TILE, (3.5 - "abcdefgh".index(s[0])) * TILE, BOARD)
    )


def piece(kind, white):
    c = "#ffe7ac" if white else "#343047"
    shade = "#bd7932" if white else "#171626"
    turn(
        0,
        0,
        0,
        [
            (0, 0.023),
            (0.004, 0.024),
            (0.01, 0.023),
            (0.014, 0.019),
            (0.017, 0.018),
            (0.021, 0.017),
            (0.03, 0.012),
            (0.041, 0.009),
            (0.045, 0.013),
        ],
        c,
        24,
        0.0008,
    )
    disc(0, 0, 0.005, 0.0245, 0.003, shade, 24)
    disc(0, 0, 0.041, 0.0135, 0.004, GOLD, 24)
    if kind == "p":
        ball((0, 0, 0.057), (0.014,) * 3, c, 0.001)
    elif kind == "n":
        # The tips of the ears meet the magnetic palm 105mm above the board.
        def horse():
            outline = [
                (-22, 43),
                (-21, 62),
                (-16, 77),
                (-8, 91),
                (1, 105),
                (3, 93),
                (10, 100),
                (11, 88),
                (23, 76),
                (22, 68),
                (17, 66),
                (5, 71),
                (2, 66),
                (12, 44),
            ]
            kit.slab(
                "eightLab.knight",
                [(x * 0.001, z * 0.001) for x, z in outline],
                (-0.011, 0.011),
                mat(c),
                0.0014,
            )
            for s in (-1, 1):
                ball(
                    (0.006, s * 0.011, 0.083),
                    (0.003, 0.0015, 0.003),
                    shade if white else GLOW,
                )
            disc(0, 0, 0.045, 0.023, 0.004, shade if white else GOLD)

        group("eightLab.horse", horse, turn=0 if white else math.pi)
    elif kind == "r":
        turn(
            0, 0, 0.044, [(0, 0.014), (0.021, 0.017), (0.023, 0.021), (0.032, 0.021)], c
        )
        for i in range(4):
            box(
                0.015 * math.cos(i * TAU / 4),
                0.015 * math.sin(i * TAU / 4),
                0.079,
                0.012,
                0.012,
                0.012,
                c,
            )
    elif kind == "b":
        ball((0, 0, 0.061), (0.015, 0.015, 0.022), c, 0.001)
        ball((0, 0, 0.084), (0.005,) * 3, GOLD)
    else:
        turn(
            0,
            0,
            0.044,
            [(0, 0.013), (0.015, 0.01), (0.027, 0.018), (0.033, 0.016), (0.04, 0.021)],
            c,
            24,
            0.0007,
        )
        disc(0, 0, 0.083, 0.021, 0.004, GOLD, 24)
        if kind == "k":
            box(0, 0, 0.099, 0.007, 0.007, 0.026, c)
            box(0, 0, 0.102, 0.018, 0.007, 0.007, c)
        else:
            ball((0, 0, 0.089), (0.009,) * 3, c)


def chess():
    parts = {}
    side = 8 * TILE
    for z, s, h, c in [
        (0.797, side + 0.065, 0.024, DARK),
        (0.811, side + 0.062, 0.005, GOLD),
        (0.815, side + 0.055, 0.008, WOOD),
    ]:
        box(0, 0, z, s, s, h, c)
    for i, file in enumerate("abcdefgh"):
        for rank in range(1, 9):
            name = file + str(rank)
            x, y, z = square(name)
            box(
                x,
                y,
                z - 0.0015,
                TILE,
                TILE,
                0.003,
                "#ffe0a2" if (i + rank) % 2 == 0 else "#885037",
            )
            if rank in (1, 2, 7, 8):
                kind = "rnbqkbnr"[i] if rank in (1, 8) else "p"
                parts[name] = group(
                    "eightLab." + name,
                    lambda k=kind, w=rank <= 2: piece(k, w),
                    (x, y, z),
                )
    return parts


def seat(w):
    red = "#962039"
    for i in (-1, 1):
        for j in (-1, 1):
            turn(
                w * 0.35 * i,
                0.205 * j,
                0,
                [
                    (0.01, 0.024),
                    (0.05, 0.037),
                    (0.12, 0.022),
                    (0.32, 0.048),
                    (0.38, 0.042),
                ],
                WOOD,
            )
            disc(w * 0.35 * i, 0.205 * j, 0.07, 0.032, 0.028, GOLD)
    for z, h, c in [(0.32, 0.09, WOOD), (0.374, 0.023, GOLD), (0.43, 0.11, red)]:
        box(0, 0, z, 0.82 * w, 0.54, h, c, 0.005)
    ball((0, 0, 0.464), (0.427 * w, 0.31, 0.05), "#d14348", 0.004)
    for y, rx, rz, c in [
        (0.314, 0.502, 0.522, WOOD),
        (0.283, 0.484, 0.512, GOLD),
        (0.248, 0.463, 0.494, red),
    ]:
        ball((0, y, 0.89), (rx * w, 0.093, rz), c, 0.005)
    for s in (-1, 1):
        for j in range(4):
            ball((s * 0.31 * w, 0.194, 0.69 + j * 0.147), (0.018,) * 3, GOLD)
        box(s * 0.4 * w, 0, 0.523, 0.081, 0.49, 0.3, red, 0.005)
        box(s * 0.4 * w, -0.012, 0.681, 0.09, 0.534, 0.029, GOLD)
        ball((s * 0.4 * w, -0.28, 0.678), (0.049,) * 3, BRASS, 0.003)


def cabinets():
    for s in (-1, 1):
        for i in range(4):
            x = s * (1.45 + 0.53 * i)
            box(x, 2.4, 0.51, 0.51, 0.68, 1.02, WOOD, 0.014)
            for j in range(5):
                box(x, 2.045, 0.105 + 0.195 * j, 0.47, 0.02, 0.165, "#543036", 0.007)
                box(x, 2.024, 0.105 + 0.195 * j, 0.093, 0.025, 0.024, GOLD)
        box(s * 2.35, 2.38, 1.033, 2.45, 0.82, 0.055, BRASS, 0.009)
        for i in range(3):
            x = s * (2.07 + 0.23 * i)
            disc(x, 2.26, 1.065, 0.104, 0.116, BRASS)
            disc(x, 2.26, 1.18, 0.081, 0.48, "#713c22")
            for j in (-1, 0, 1):
                box(x + j * 0.052, 2.18, 1.42, 0.012, 0.012, 0.39, GLOW)
            disc(x, 2.26, 1.66, 0.102, 0.05, GOLD)
            disc(x, 2.26, 1.71, 0.034, 0.06, DARK)
        for x in (1.48, 2.93):
            disc(s * x, 2.32, 1.05, 0.072, 2.56, BRASS)
            for j in range(17):
                disc(s * x, 2.32, 1.19 + j * 0.135, 0.157, 0.055, WOOD)
                disc(s * x, 2.32, 1.236 + j * 0.135, 0.16, 0.012, GOLD)
        disc(s * 1.77, 2.26, 1.08, 0.126, 0.118, BRASS)
        ball((s * 1.77, 2.26, 1.29), (0.098, 0.098, 0.139), GLOW)
    for j in range(3):
        y = 2.67 - j * 0.04
        c = [BRASS, DARK, "#174954"][j]
        box(0, y, 1.5, 2.59 - j * 0.08, 0.05, 3, c)
    for j in range(17):
        box(0, 2.54, 0.8 + j * 0.115, 2.07, 0.052, 0.086, TEAL, 0.004)
    for x in (-1.1, 0, 1.1):
        box(x, 2.47, 1.75, 0.081, 0.132, 2.4, "#102637", 0.006)
    for s in (-1, 1):
        box(s * 0.101, 2.387, 1.5, 0.034, 0.061, 0.23, GOLD)


def build():
    for i in range(23):
        box(0, i * 0.34 - 4, -0.052, 11, 0.336, 0.1, ["#32444b", "#243649"][i % 2])
    box(0, 2.84, 2, 13, 0.1, 6, "#112438")
    for s in (-1, 1):
        box(4.21 * s, 0, 2, 0.1, 7, 6, TEAL)
    cabinets()
    for z, r, c in [
        (0, 1.88, "#893942"),
        (0.002, 1.78, "#efa856"),
        (0.004, 1.74, "#673041"),
        (0.006, 1.54, "#281f39"),
    ]:
        disc(0, 0, z, r, 0.002, c, 96)
    for i in range(52):
        a = i * TAU / 52
        knot = kit.box(
            "eightLab.diamond",
            (-0.045, 0.045),
            (-0.045, 0.045),
            (0, 0.003),
            mat(BRASS),
            0,
        )
        knot.location = (1.64 * math.cos(a), 1.64 * math.sin(a), 0.007)
        knot.rotation_euler.z = a + 0.785
    turn(
        0,
        0,
        0.008,
        [
            (0, 0.264),
            (0.03, 0.264),
            (0.06, 0.232),
            (0.085, 0.17),
            (0.19, 0.109),
            (0.54, 0.054),
            (0.66, 0.13),
            (0.724, 0.28),
        ],
        BRASS,
        64,
        0.005,
    )
    for z, r in [(0.046, 0.248), (0.215, 0.12), (0.547, 0.087), (0.577, 0.097)]:
        disc(0, 0, z, r, 0.019, GOLD)
    for z, r, h, c in [
        (0.703, 0.459, 0.048, WOOD),
        (0.75, 0.469, 0.015, GOLD),
        (0.765, 0.465, 0.025, "#a3582c"),
    ]:
        disc(0, 0, z, r, h, c, 96)
    group("eightLab.rotiChair", lambda: seat(0.87), (-0.69, 0, 0), math.pi / 2)
    group("eightLab.robotChair", lambda: seat(1.42), (0.839, 0, 0), -math.pi / 2)
    disc(0, 0.19, 2.52, 0.012, 1.72, BRASS)
    turn(
        0,
        0.19,
        2.24,
        [(0, 0.327), (0.028, 0.335), (0.18, 0.25), (0.25, 0.087), (0.32, 0.065)],
        BRASS,
        64,
        0.005,
    )
    disc(0, 0.19, 2.245, 0.34, 0.026, GOLD, 64)
    ball((0, 0.19, 2.24), (0.305, 0.305, 0.078), GLOW)
    return chess()


# These coordinates allow a low shot of the tipped king and keep the black knight.
WHITE = (-0.673, 0, 0)
BLACK = (0.746, 0, 0)
LAST = {
    "e1": "e1",
    "a1": "a1",
    "a2": "a3",
    "b2": "b2",
    "h2": "h2",
    "e8": "g8",
    "d8": "d5",
    "g8": "f6",
    "a7": "a7",
    "b7": "b6",
    "h7": "h7",
}


def finale(pieces, tipped=True):
    """Late game. Use tipped=False before Roti resigns."""
    from sets.home import show

    for name, p in pieces.items():
        if name in LAST:
            p.location = square(LAST[name])
        else:
            show(p, False)
    if tipped:
        pieces["e1"].rotation_euler.y = math.pi / 2
        pieces["e1"].location = square("e1") + Vector((0.024, 0, 0.0245))


def seat_pose(h, f, robot=False):
    """Return local aims and root in the two chairs. Call put(h,f,a,r,WHITE,pi/2)
    or put(h,f,a,r,BLACK,-pi/2). Initial pose for the radio conversation."""
    from s07_people import X, seated

    import hands
    import motion
    from heroes import rtv02

    aims, r = seated(
        h, motion.idle(h, f, f / 24), 0.509 if robot else 0.495, 0.24 if robot else 0.19
    )
    r.z += 0.05 if robot else 0
    breath = 0.012 * math.sin(f * 0.115)
    aims.update(
        spine=X(0.05),
        chest=X(0.024 if robot else 0.07 + breath),
        neck=X(0.1 if robot else 0.01),
        head=X(0.08 if robot else -0.07),
    )
    for sign, k in ((1, "L"), (-1, "R")):
        if robot:
            rtv02.grip(h, k, 0.12)
        else:
            hands.shape(h, k, open=0.68)
            hip = Vector(h.joints["thigh." + k][0]) + r
            aims["thigh." + k], aims["shin." + k] = kit.reach(
                hip, (sign * 0.207, -0.331, 0.097), 0.472, 0.438, (sign * 0.37, -1, 0)
            )
    M = h.pose(f, aims, r)
    for sign, k in ((1, "L"), (-1, "R")):

        def length(n, side=k):
            start, end, _ = h.joints[n + "." + side]
            return (Vector(start) - Vector(end)).length

        wrist = (
            (sign * 0.558, -0.265, 0.847) if robot else (sign * 0.348, -0.087, 0.744)
        )
        aims["arm." + k], aims["fore." + k] = kit.reach(
            M["arm." + k].translation,
            wrist,
            length("arm"),
            length("fore"),
            (sign, 0, -1) if robot else (sign * 0.6, 0.9, -0.6),
        )
        if robot:
            aims["hand." + k] = (
                Vector((0, 0, -1)).rotation_difference(
                    Vector((-sign * 0.45, -1, -0.18))
                )
                @ h.hang["hand." + k]
            )
        else:
            aims = motion.wrist(h, aims, k, (0, -1, -0.045), (-sign * 0.31, 0, -1))
    return aims, r
