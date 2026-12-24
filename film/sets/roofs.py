"""The city from above at dusk, for the take-off of the signal. Blocks of 34 m, streets 12 m wide, city x and y -150..150.
The company roof is in the middle, at (0, 0, TOP). Look down from 60-160 m; light: kit.sun((.75, .45, -.55), 3)."""
import math
import random

import bpy
import kit
from kit import hexc

TOP, STEP = 22.0, 46.0


def build(seed=4):
    rnd = random.Random(seed)
    T = lambda n, c, s: kit.toon("roofs." + n, hexc(c), hexc(s))
    walls = [T("wall%d" % i, c, s) for i, (c, s) in enumerate((("#a5798a", "#4a3d60"), ("#96708c", "#443a5e"), ("#b28682", "#50405f")))]
    tops = [T("top%d" % i, c, s) for i, (c, s) in enumerate((("#c9959a", "#6b5478"), ("#b88798", "#62507a")))]
    road, walk, leaf = T("road", "#57506e", "#383352"), T("walk", "#857691", "#544a6b"), T("leaf", "#4d6d56", "#2a4148")
    light = kit.flat("roofs.window", hexc("#ffc14d"), glow=True)
    pool = kit.flat("roofs.pool", hexc("#75606c"), glow=True)
    lines = kit.flat("roofs.lines", hexc("#b9a9b4"), glow=True)
    glass, stripes, pools, dots = ([], []), ([], []), ([], []), ([], [])

    def quad(to, *p):
        k = len(to[0])
        to[0].extend(p)
        to[1].append(tuple(range(k, k + len(p))))

    def windows(x0, x1, y0, y1, h):
        for axis, at, a, b, out in ((0, y0, x0, x1, -1), (0, y1, x0, x1, 1), (1, x0, y0, y1, -1), (1, x1, y0, y1, 1)):
            n, floors = max(2, int((b - a) / 2.9)), int((h - 2) / 3.3)
            w = (b - a) / n
            for i in range(n):
                for j in range(floors):
                    if rnd.random() < .58:
                        u0, u1, z0 = a + w * (i + .24), a + w * (i + .76), 1.6 + j * 3.3
                        c = at + out * .12
                        quad(glass, *(((u, c, z) if axis == 0 else (c, u, z)) for u, z in ((u0, z0), (u1, z0), (u1, z0 + 1.9), (u0, z0 + 1.9))))

    def house(x0, x1, y0, y1, h):
        kit.box("roofs.house", (x0, x1), (y0, y1), (0, h), rnd.choice(walls), .28)
        kit.box("roofs.top", (x0 + .7, x1 - .7), (y0 + .7, y1 - .7), (h - .5, h + .35), rnd.choice(tops), .20)
        windows(x0, x1, y0, y1, h)
        for _ in range(rnd.randint(1, 3)):
            a, b, q = rnd.uniform(x0 + 2, x1 - 5), rnd.uniform(y0 + 2, y1 - 5), rnd.uniform(1.6, 3.4)
            kit.box("roofs.hut", (a, a + q), (b, b + q * .8), (h + .3, h + .3 + q * .7), rnd.choice(walls), .18)

    kit.box("roofs.road", (-190, 190), (-190, 190), (-1, 0), road, 0)
    trees = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            cx, cy, s = i * STEP, j * STEP, 17
            kit.box("roofs.walk", (cx - s, cx + s), (cy - s, cy + s), (0, .3), walk, .16)
            if (i, j) == (0, 0):
                house(-14, 14, -11, 11, TOP)
            elif rnd.random() < .5:
                m = rnd.uniform(-3, 3)
                for a, b in ((cx - 15, cx + m - .8), (cx + m + .8, cx + 15)):
                    k = rnd.uniform(-4, 4)
                    house(a, b, cy - 15, cy + k - .8, rnd.uniform(9, 24))
                    house(a, b, cy + k + .8, cy + 15, rnd.uniform(9, 30))
            else:
                house(cx - 14, cx + 14, cy - 14, cy + 14, rnd.choice((14, 20, 26, 38)))
            for t in range(-2, 3):
                for x, y in ((cx + t * 7, cy - s + 1), (cx + t * 7, cy + s - 1), (cx - s + 1, cy + t * 7), (cx + s - 1, cy + t * 7)):
                    if rnd.random() < .55:
                        trees.append(kit.ball((x, y, 2.6), (rnd.uniform(1.3, 2.0),) * 2 + (1.9,)))
            for a, b in ((-1, -1), (1, 1), (-1, 1), (1, -1)):                  # lamps at the corners
                x, y = cx + a * (s - .3), cy + b * (s - .3)
                quad(dots, (x - .5, y - .5, 5), (x + .5, y - .5, 5), (x + .5, y + .5, 5), (x - .5, y + .5, 5))
                quad(pools, *((x + a * 1.5 + 3.2 * math.cos(g), y + b * 1.5 + 3.2 * math.sin(g), .36) for g in (2 * math.pi * n / 28 for n in range(28))))
            for t in range(-3, 4):                                               # broken line in the middle of the street
                quad(stripes, (cx + t * 5 - 1.2, cy + 22.8, .04), (cx + t * 5 + 1.2, cy + 22.8, .04), (cx + t * 5 + 1.2, cy + 23.2, .04), (cx + t * 5 - 1.2, cy + 23.2, .04))
                quad(stripes, (cx + 22.8, cy + t * 5 - 1.2, .04), (cx + 23.2, cy + t * 5 - 1.2, .04), (cx + 23.2, cy + t * 5 + 1.2, .04), (cx + 22.8, cy + t * 5 + 1.2, .04))
    v, f = [], []
    for a, b in trees:
        f += [tuple(i + len(v) for i in q) for q in b]
        v += a
    kit.ink_outline(kit.mesh("roofs.trees", (v, f), leaf), .16)
    for n, g, m in (("windows", glass, light), ("stripes", stripes, lines), ("pools", pools, pool), ("lamps", dots, light)):
        kit.mesh("roofs." + n, g, m, False).visible_shadow = False
    # Cars: one empty each, so that a scene can drive them along the street.
    cars = []
    for k in range(26):
        along, lane, t = rnd.random() < .5, rnd.choice((-3, 3)), rnd.uniform(-120, 120)
        line = rnd.randint(-3, 2) * STEP + 23 + lane
        root = bpy.data.objects.new("roofs.car", None)
        bpy.context.collection.objects.link(root)
        c = rnd.choice(walls + tops)
        for o in (kit.box("roofs.body", (-2.1, 2.1), (-.9, .9), (.3, 1.2), c, .12), kit.box("roofs.cab", (-1.1, .9), (-.8, .8), (1.2, 1.9), road, .10)):
            o.parent = root
        root.location, root.rotation_euler.z = ((t, line, 0), 0 if lane < 0 else 3.14159) if along else ((line, t, 0), 1.5708 if lane > 0 else -1.5708)
        cars.append(root)
    return {"cars": cars, "roof": (0, 0, TOP + .4)}
