"""Watch shop. Workshop opening at (0,2); street door at (3.45,-1.05)."""

from math import cos, pi, sin

from sets.eight_lab import ball, box

ink = "#251c30"
gold = "#d89538"
lit = "*#ffdf89"
wood = "#713a2a"
green = "#11394a"


def clock(x, y, z, r, h):
    for i, (size, color) in enumerate(
        [(1.12, ink), (1.05, gold), (0.93, ink), (0.87, "#fff0c1")]
    ):
        ball((x, y - 0.012 * i, z), (size * r, 0.021, size * r), color)
    for i in range(12):
        t = i * pi / 6
        ball(
            (x + 0.72 * r * sin(t), y - 0.062, z + 0.72 * r * cos(t)),
            (0.044 * r, 0.008, 0.044 * r),
            ink,
        )
    for t, b in ((h * pi / 6, 0.39), (pi / 3, 0.61)):
        for i in range(11):
            a = i * r * b / 10
            ball(
                (x + a * sin(t), y - 0.073, z + a * cos(t)),
                (0.033 * r, 0.008, 0.033 * r),
                ink,
            )
    ball((x, y - 0.084, z), (0.068 * r, 0.014, 0.068 * r), gold)


def build():
    box(0, 0, -0.071, 8, 13, 0.1, ink)
    for i in range(16):
        for j in range(18):
            box(
                i * 0.5 - 3.75,
                j * 0.5 - 6.25,
                -0.011,
                0.496,
                0.495,
                0.022,
                ["#315365", "#365767"][(i + j) % 2],
            )
    for s in (-1, 1):
        x = s * 2.18
        box(x, 2.2, 1.9, 3.04, 0.19, 3.8, green)
        box(x, 2.06, 0.43, 3.03, 0.12, 0.86, wood)
        for z in (0.12, 0.82, 2.91, 3.1):
            box(x, 1.96, z, 3.03, 0.11, 0.041, gold)
        for dx in (-1.43, 1.43):
            box(x + dx, 1.96, 1.54, 0.12, 0.14, 3.08, wood)
            box(x + dx, 1.88, 1.54, 0.024, 0.015, 3.08, gold)
        for j in range(3):
            u = x + 0.87 * (j - 1)
            clock(u, 1.9, 2.34, 0.31 if j != 1 else 0.42, (j + 2) * s)
            box(u, 1.87, 1.46, 0.025, 0.025, 0.77, gold)
            ball((u, 1.87, 1.17), (0.11, 0.035, 0.11), gold)
        box(x, 1.74, 0.94, 2.77, 0.5, 0.1, ink)
        box(x, 1.47, 0.96, 2.76, 0.04, 0.034, lit)
    box(0, 2.08, 3.1, 1.45, 0.22, 1.26, wood)
    box(0, 2, 2.47, 1.54, 0.24, 0.055, gold)
    box(0, 4.2, 1.5, 2, 0.12, 3, "*#e7a249")
    for s in (-1, 1):
        box(s * 0.81, 3, 1.3, 0.16, 2, 2.6, wood)
    for y in (-1.89, -0.21):
        box(3.47, y, 1.36, 0.16, 0.12, 2.72, wood)
        box(3.36, y, 1.36, 0.025, 0.04, 2.72, lit)
    for y, d in [(-4.3, 4.8), (0.96, 2.32)]:
        box(3.55, y, 1.85, 0.15, d, 3.7, green)
    box(3.55, -1.05, 3.17, 0.15, 1.78, 1.04, wood)
    box(3.5, -1.05, 2.64, 0.18, 1.82, 0.05, gold)
    box(8, 0, -0.09, 9, 24, 0.15, "#afc5e1")
    for i in range(11):
        y = i * 1.6 - 6
        box(10, y, 1.7, 0.3, 1.56, 3.4, ["#3d4771", "#463359"][i % 2])
        for z in (1, 2.45):
            for d in (-0.35, 0.35):
                box(
                    9.81,
                    y + d,
                    z,
                    0.05,
                    0.38,
                    0.77,
                    lit if (i + int(z + d)) % 3 else ink,
                )


def street_door():
    """Inside face is -X. The brass latch comes off as the door swings in."""
    from sets.home import group

    def panel():
        box(0, -0.79, 0.402, 0.074, 1.58, 0.804, wood, 0.008)
        for y in (-1.51, -0.07):
            box(0, y, 1.32, 0.08, 0.14, 2.59, wood, 0.005)
            box(-0.043, y, 1.46, 0.01, 0.021, 2.15, gold)
        for z in (0.12, 0.68, 2.53):
            box(0, -0.79, z, 0.085, 1.58, 0.14, wood)
            box(-0.049, -0.79, z, 0.022, 1.56, 0.024, gold)
        for y in (-0.79, -0.425, -1.155):
            box(-0.004, y, 1.67, 0.04, 0.034, 1.74, wood)
        box(0, -0.79, 1.87, 0.05, 1.31, 0.045, wood)
        for y in (-0.39, -1.19):
            box(-0.042, y, 0.41, 0.026, 0.64, 0.41, gold)
            box(-0.06, y, 0.41, 0.024, 0.604, 0.374, "#4c241e")
        box(-0.045, -1.501, 1.1, 0.04, 0.122, 0.31, ink)
        for z in (0.982, 1.22):
            ball((-0.068, -1.50, z), (0.012, 0.012, 0.012), gold)
        ball((-0.095, -1.50, 1.12), (0.049, 0.052, 0.052), gold)
        box(-0.129, -1.376, 1.12, 0.04, 0.27, 0.039, lit, 0.006)

    def lock():
        box(0, 0, 0, 0.041, 0.242, 0.112, ink, 0.004)
        box(-0.029, 0, 0, 0.024, 0.205, 0.048, gold)
        box(-0.056, 0.058, 0, 0.043, 0.037, 0.106, gold)

    return group("street door", panel, at=(3.47, -0.26, 0)), group("latch", lock)
