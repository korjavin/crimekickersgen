"""Primm: measurements read off primm/views/*.png (body sheet 600 px = 1 m, head sheet 2450 px = 1 m).

After posing a scene call coat(hero, first, last): it hangs the long coat on the recorded poses.
swords: hero.swords["L" / "R"]; hold() puts one in a hand. orbs() and orbit() add the floating orbs, off by default.
"""
import math

import bpy
import kit
import numpy as np
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SKIN, SKIN_D, HAIR, HAIR_D = map(hexc, ("#f0a46c", "#b8683c", "#5a2b1b", "#2b130d"))
PURPLE, PURPLE_D, LINING, SILVER, SILVER_D = map(hexc, ("#5b2f5c", "#351b38", "#2a1230", "#cfc3c0", "#8f8488"))
SHIRT, SHIRT_D, BLUE, BLUE_D = map(hexc, ("#2b292b", "#171618", "#34305a", "#1f1c39"))
LEATHER, LEATHER_D, BLACK, BLACK_D, CYAN = map(hexc, ("#4a3230", "#291a1a", "#302d30", "#19171a", "#2fc8f2"))


def X(p): return p / 600                   # body sheet, sideways from the middle, his left is +
def Y(p): return (1000 - p) / 600          # side view, depth
def Z(p): return (1112 - p) / 600
def H(x, y, z): return Vector((x / 2450, (1660 - y) / 2450, 1.537 + (768 - z) / 2450))     # head sheet, side view px


def slices(rows): return [(Z(z), X(cx), X(rx), Y(f), Y(b)) for z, cx, rx, f, b in rows]
def path(rows, s=1): return [(s * X(x), Y(d), Z(z), X(a), X(b)) for x, d, z, a, b in rows]


def table(rows):
    """Height in px -> numbers, straight between the rows."""
    def at(p):
        for a, b in zip(rows, rows[1:]):
            if p <= b[0]:
                break
        t = min(1, max(0, (p - a[0]) / (b[0] - a[0])))
        return [u + (v - u) * t for u, v in zip(a[1:], b[1:])]
    return at


# ---------- the skirt of the coat, below the belt ----------
#               height  front edge x, widest x, half vent, front edge y, back y
CUT = table([(432, 62, 85, 0, 1069, 954), (470, 69, 89, 0, 1074, 953), (500, 75, 97, 0, 1074, 948), (560, 86, 116, 0, 1071, 932),
             (640, 99, 138, 4, 1068, 917), (700, 110, 152, 7, 1068, 903), (800, 124, 177, 11, 1068, 882), (900, 137, 202, 16, 1068, 858), (955, 143, 214, 18, 1068, 845)])
TOP, VENT = 432, 555
CHAIN = (462, 620, 780, 925)               # joints of a coat chain, px
LINES = {"F": .17, "B": .80}               # where the front and back chains run, 0 = front edge, 1 = vent


def along(rows, u):
    """The point at u = 0..1 of a smooth curve through the rows."""
    q = kit.smooth(rows, 121)
    i = min(int(u * 120), 119)
    return q[i] + (q[i + 1] - q[i]) * (u * 120 - i)


def hem(u): return along([(952,), (936,), (920,), (913,), (919,)], u)[0]


def cloth(u, p):
    """A point on the skirt, his left half: u from the front edge round to the vent, p = height in px."""
    xe, xs, xv, yf, yb = CUT(p)
    d = yb - yf
    ring = [(xe, yf), (xe + (xs - xe) * .72, yf + .15 * d), (xs, yf + .42 * d), (xs * .90, yf + .72 * d), (xs * .58, yf + .93 * d), (max(xv, xs * .25), yf + .995 * d), (xv, yb)]
    x, y = along(ring, u)
    return Vector((X(x), Y(y), Z(p)))


def soften(o, name, rounds):
    """Even out a per-vertex number along the skin, so that the edge it draws is clean."""
    me, a = o.data, o.data.attributes[name]
    v, e = np.empty(len(me.vertices), "f"), np.empty(len(me.edges) * 2, int)
    a.data.foreach_get("value", v)
    me.edges.foreach_get("vertices", e)
    i, j = e.reshape(-1, 2).T
    n = np.bincount(e, minlength=len(v)) + 1
    for _ in range(rounds):
        v = (v + np.bincount(i, v[j], len(v)) + np.bincount(j, v[i], len(v))) / n
    a.data.foreach_set("value", v.astype("f"))


def ribbon(tree, pts, width, thick, n=40, lift=0.0):
    """A strap laid on a surface along rough points."""
    c, nrm = [], []
    for p in kit.smooth(pts, n):
        at, d = tree.find_nearest(Vector(p))[:2]
        c.append(at + d * lift)
        nrm.append(d)
    loops = []
    for i in range(n):
        t = (c[min(i + 1, n - 1)] - c[max(i - 1, 0)]).normalized()
        up = sum(nrm[max(0, i - 2):i + 3], Vector()).normalized()
        side = t.cross(up).normalized()
        up = side.cross(t)
        loops.append([tuple(c[i] + side * width / 2 * math.copysign(abs(math.cos(a)) ** .35, math.cos(a)) + up * thick * math.copysign(abs(math.sin(a)) ** .35, math.sin(a)))
                      for a in [k * math.pi / 8 for k in range(16)]])
    return kit.rings(loops)


def frame_of(tree, p):
    at, up = tree.find_nearest(Vector(p))[:2]
    side = Vector((0, 0, 1)).cross(up).normalized()
    return at, side, up, up.cross(side)


def square(tree, p, w, h, t, lift=0.0):
    """A flat box lying on a surface: buckles, pouches."""
    at, a, up, b = frame_of(tree, p)
    at = at + up * lift
    v = [tuple(at + a * w * i + b * h * j + up * t * k) for k in (-.5, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def build():
    J = {"hips": ((0, Y(1012), Z(560)), (0, Y(1012), Z(455)), None)}
    J["spine"] = (J["hips"][1], (0, Y(1012), Z(350)), "hips")
    J["chest"] = (J["spine"][1], (0, Y(1000), Z(236)), "spine")
    J["neck"] = (J["chest"][1], (0, Y(1003), Z(183)), "chest")
    J["head"] = (J["neck"][1], (0, Y(1003), Z(45)), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        P = lambda x, d, z: (s * X(x), Y(d), Z(z))
        J["arm." + k] = (P(88, 990, 264), P(160, 990, 398), "chest")
        J["fore." + k] = (P(160, 990, 398), P(224, 988, 522), "arm." + k)
        J["hand." + k] = (P(224, 988, 522), P(270, 992, 622), "fore." + k)
        J["thigh." + k] = (P(48, 1010, 560), P(63, 1004, 800), "hips")
        J["shin." + k] = (P(63, 1004, 800), P(84, 984, 1050), "thigh." + k)
        J["foot." + k] = (P(84, 984, 1050), P(100, 1090, 1095), "shin." + k)
        for c, u in LINES.items():
            pts = [cloth(u, p) for p in CHAIN]
            for i in range(3):
                J[f"coat.{c}{i}.{k}"] = tuple(tuple((s * q.x, q.y, q.z)) for q in pts[i:i + 2]) + (f"coat.{c}{i - 1}.{k}" if i else "hips",)
        # Swords cross on the back; each has its own bone, so that it can leave the scabbard.
        J["sword." + k] = (P(66, 930, 233), P(-110, 938, 550), "chest")
    h = kit.Hero("primm", J)
    ink = []
    TRUNK = {"hips": .13, "spine": .13, "chest": .12}
    BODY = ["hips", "spine", "chest"]

    def add(o, bones, sharp=.022, width=.004, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o
    m = {n: kit.toon(n, a, b) for n, a, b in (("purple", PURPLE, PURPLE_D), ("silver", SILVER, SILVER_D), ("leather", LEATHER, LEATHER_D), ("black", BLACK, BLACK_D),
                                              ("skin", SKIN, SKIN_D), ("shirt", SHIRT, SHIRT_D), ("lining", LINING, tuple(c * .55 for c in LINING)), ("hair", HAIR, HAIR_D))}
    m["lock"] = kit.toon("lock", HAIR, HAIR_D, zone=hexc("#a5522a"), zone_shade=hexc("#5a2b1b"))
    tree_of = lambda o: BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons if p.material_index == 0])

    # ---------- head ----------
    # Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, jaw edge, behind the ear, nape, back.
    skull = kit.contours([(H(0, 0, z).z, [tuple(H(x, y, z).xy) for x, y in pts]) for z, pts in (
        (768, [(0, 1914), (8, 1914), (14, 1909), (18, 1900), (18, 1886), (15, 1874), (10, 1866), (4, 1863), (0, 1862)]),
        (759, [(0, 1931), (15, 1930), (26, 1921), (34, 1900), (37, 1870), (34, 1845), (28, 1832), (12, 1826), (0, 1824)]),
        (740, [(0, 1939), (23, 1937), (40, 1927), (54, 1900), (62, 1858), (64, 1812), (55, 1788), (30, 1770), (0, 1764)]),
        (718, [(0, 1940), (26, 1938), (48, 1926), (67, 1896), (80, 1848), (87, 1788), (80, 1748), (46, 1715), (0, 1700)]),
        (698, [(0, 1937), (28, 1935), (53, 1922), (75, 1889), (94, 1838), (106, 1768), (102, 1718), (62, 1670), (0, 1650)]),
        (678, [(0, 1945), (28, 1941), (56, 1922), (85, 1884), (111, 1826), (127, 1752), (122, 1690), (76, 1620), (0, 1590)]),
        (650, [(0, 1954), (30, 1947), (62, 1920), (97, 1878), (124, 1816), (140, 1742), (138, 1670), (92, 1570), (0, 1530)]),
        (610, [(0, 1945), (30, 1941), (70, 1917), (113, 1874), (138, 1808), (147, 1735), (148, 1650), (110, 1530), (0, 1480)]),
        (560, [(0, 1943), (32, 1936), (76, 1912), (122, 1874), (146, 1808), (152, 1735), (154, 1640), (120, 1500), (0, 1455)]),
        (490, [(0, 1934), (34, 1923), (76, 1902), (121, 1864), (147, 1800), (155, 1730), (158, 1640), (128, 1490), (0, 1445)]),
        (440, [(0, 1936), (36, 1934), (78, 1920), (121, 1874), (147, 1800), (158, 1720), (162, 1640), (130, 1490), (0, 1445)]),
        (370, [(0, 1921), (36, 1918), (76, 1901), (116, 1857), (143, 1790), (158, 1720), (162, 1640), (130, 1490), (0, 1450)]),
        (300, [(0, 1880), (34, 1877), (70, 1860), (104, 1824), (130, 1770), (144, 1705), (146, 1640), (116, 1520), (0, 1480)]),
        (245, [(0, 1800), (24, 1798), (48, 1786), (70, 1762), (86, 1725), (92, 1680), (90, 1630), (66, 1560), (0, 1540)]))])
    nose = kit.stack([(H(0, 0, z).z, 0, w / 2450, H(0, f, 0).y, H(0, 1880, 0).y) for z, w, f in (
        (619, 14, 1952), (611, 25, 1967), (601, 30, 1986), (590, 29, 1998), (578, 25, 1994), (558, 20, 1977), (537, 17, 1959), (508, 15, 1938))], power=1.7)
    eyes = [kit.ball(H(s * 80, 1862, 495), (44 / 2450, 62 / 2450, 38 / 2450), Matrix.Rotation(s * .3, 3, "Z")) for s in (1, -1)]
    neck = kit.stack([(H(0, 0, z).z, 0, w / 2450, H(0, f, 0).y, H(0, b, 0).y) for z, w, f, b in ((960, 118, 1806, 1545), (830, 112, 1808, 1550), (770, 107, 1812, 1555), (700, 98, 1800, 1545), (620, 86, 1770, 1530))])
    ears = [kit.ball(H(s * 178, 1664, 582), (17 / 2450, 47 / 2450, 66 / 2450), Matrix.Rotation(s * -.5, 3, "Z") @ Matrix.Rotation(s * .14, 3, "Y")) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, *eyes, neck, *ears], kit.toon("skin.head", SKIN, SKIN_D, zone=HAIR, line=.0011, zone_shade=HAIR_D, shadow=True), voxel=.0021, soften=3)
    kit.calm_light(head, 55, .5)
    px = lambda x, y, z: (abs(x) * 2450, 1660 - y * 2450, 768 - (z - 1.537) * 2450)          # back to head sheet px
    hairline = table([(200, 2100), (352, 2000), (366, 1892), (420, 1812), (480, 1784), (560, 1760), (596, 1745), (606, 1640), (640, 1625), (700, 1604), (750, 1570), (775, 1480), (900, 1300)])

    def hair_zone(x, y, z):
        a, d, p = px(x, y, z)
        v = hairline(p)[0] - d
        if a > 142:
            v = min(v, 60 * (math.hypot((d - 1664) / 56, (p - 582) / 76) - 1))
        return v / 2450
    kit.attribute(head, "zone", hair_zone)
    jaw = [H(*p) for p in ((143, 1735, 650), (127, 1755, 690), (106, 1772, 718), (83, 1802, 742), (58, 1850, 757), (36, 1885, 765), (15, 1906, 769))]
    skin = tree_of(head)
    N = 300
    near, jaw_z = KDTree(N), [p[2] for p in kit.smooth(jaw, N)]
    for i, p in enumerate(kit.smooth(jaw, N)):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()

    def jawline(x, y, z):
        _, i, d = near.find((abs(x), y, z))
        return max(0, d - .0008) + .0005 * i / N

    def under_chin(x, y, z):
        _, i, d = near.find((abs(x), y, z))
        a, dep, _p = px(x, y, z)
        low = 818 - (a / 112) ** 2 * 50 - max(0, 1840 - dep) * .45
        return min(jaw_z[i] - z, z - H(0, 0, low).z) if i > 25 else -1
    kit.attribute(head, "shadow", under_chin)
    soften(head, "shadow", 12)
    kit.attribute(head, "line", jawline)
    add(head, ["head", "neck", "chest"], .012)
    g = head.vertex_groups.new(name="ink")                # no ink in the folds beside the nose and round the eyes
    for v in head.data.vertices:
        a, d, p = px(*v.co)
        away = math.hypot((a - 34) / 30, (p - 580) / 84) if d > 1800 else 9
        away = min(away, .4 + max(0, math.hypot(a - 80, p - 495) - 60) / 30) if d > 1780 else away
        g.add([v.index], kit.smoothstep((away - .4) / .9), "REPLACE")

    # Hair: a round mass on the skull, then locks, each its own piece so that ink runs between them.
    mass = kit.blob("hair", [kit.ball(H(0, 1645, 345), (170 / 2450, 212 / 2450, 152 / 2450)), kit.ball(H(0, 1570, 480), (163 / 2450, 134 / 2450, 200 / 2450))], m["hair"], voxel=.004, soften=4)
    kit.calm_light(mass, 30)
    add(mass, ["head"], width=.003)

    def lock(pts, w, shine=False, t=.42):
        p = kit.smooth([H(*q) for q in pts], 22)
        out = Vector(p[11]) - H(0, 1640, 420)
        wide = (Vector(p[-1]) - Vector(p[0])).cross(out).normalized()
        rows = []
        for i, c in enumerate(p):
            u = i / 21
            r = w / 2450 * (.55 + .45 * math.sin(min(1, u / .38) * math.pi / 2)) * (1 - max(0, (u - .30) / .70) ** 1.7) + .0002
            rows.append((*c, r, r * t + .0001))
        o = add(kit.mesh("lock", kit.tube(rows, n=60, m=28, wide=wide), m["lock"]), ["head"], width=.0028)
        g, z = o.vertex_groups.new(name="ink"), []
        for i, v in enumerate(o.data.vertices):              # finer ink at the tip; a pointed patch of shine on top
            u, a = min(1, max(0, (i // 28 - 3) / 59)), 2 * math.pi * (i % 28) / 28
            g.add([i], 1 - .75 * u ** 2, "REPLACE")
            up_ = (Vector(p[min(21, round(u * 21))]) - v.co).dot(out) < 0
            z.append(.12 - abs(u - .40 - .10 * math.cos(3 * a)) - .26 * abs(math.cos(a)) if shine and up_ else -1)
        o.data.attributes.new("zone", "FLOAT", "POINT").data.foreach_set("value", z)
    for spec in (
            # fringe, falling from the parting above his left eye; it hangs over the visor
            ([(10, 1800, 236), (-95, 1880, 300), (-146, 1955, 400), (-156, 1962, 500)], 36, True),
            ([(38, 1835, 246), (-52, 1925, 318), (-96, 1988, 400), (-112, 1992, 478)], 35, True),
            ([(60, 1850, 256), (-2, 1938, 325), (-28, 1996, 410), (-40, 2004, 492)], 34, True),
            ([(74, 1850, 262), (44, 1938, 325), (18, 1988, 390), (0, 2000, 456)], 22),
            ([(76, 1845, 256), (118, 1900, 312), (144, 1958, 395), (142, 1968, 490)], 33),
            ([(80, 1800, 244), (150, 1850, 320), (184, 1886, 400), (184, 1896, 482)], 36, True),
            # temples and sideburns
            ([(-60, 1790, 236), (-160, 1820, 330), (-196, 1850, 420), (-196, 1866, 500)], 38, True),
            *(([(s * 146, 1772, 430), (s * 160, 1770, 500), (s * 161, 1774, 560), (s * 152, 1784, 606)], 20) for s in (1, -1)),
            *(([(s * 146, 1740, 430), (s * 163, 1735, 500), (s * 164, 1738, 560), (s * 156, 1750, 608)], 20) for s in (1, -1)),
            # over the ears, swept back from the parting; his right side is the fuller one
            ([(-70, 1800, 222), (-190, 1755, 300), (-232, 1690, 400), (-262, 1620, 512)], 50, True),
            ([(-50, 1790, 208), (-190, 1700, 260), (-246, 1620, 340), (-302, 1540, 436)], 54, True),
            ([(-40, 1740, 200), (-170, 1640, 215), (-236, 1560, 270), (-310, 1480, 356)], 54, True),
            ([(-30, 1700, 198), (-140, 1640, 190), (-215, 1580, 212), (-292, 1520, 262)], 46),
            ([(100, 1790, 236), (186, 1745, 310), (212, 1680, 410), (222, 1610, 512)], 48, True),
            ([(90, 1770, 222), (192, 1690, 280), (226, 1610, 350), (256, 1530, 434)], 52, True),
            ([(80, 1730, 212), (176, 1630, 236), (222, 1550, 290), (258, 1470, 346)], 50, True),
            ([(60, 1760, 225), (130, 1760, 214), (182, 1745, 226), (222, 1730, 254)], 32),
            # crown
            ([(20, 1720, 215), (-60, 1650, 186), (-120, 1590, 172), (-168, 1540, 130)], 48, True),
            ([(-20, 1660, 215), (-60, 1560, 196), (-110, 1490, 200), (-150, 1432, 178)], 52, True),
            ([(60, 1830, 262), (50, 1800, 190), (10, 1765, 142), (-40, 1722, 122)], 34),
            ([(76, 1845, 268), (92, 1862, 210), (90, 1852, 160), (76, 1830, 122)], 22),
            ([(72, 1840, 262), (96, 1900, 254), (118, 1935, 268), (134, 1955, 300)], 24),
            ([(30, 1650, 212), (60, 1560, 190), (70, 1490, 196), (60, 1425, 214)], 54, True),
            # back
            ([(0, 1530, 250), (-20, 1450, 280), (-60, 1405, 330), (-84, 1372, 392)], 58),
            ([(80, 1540, 260), (110, 1450, 300), (120, 1405, 350), (126, 1368, 420)], 58),
            ([(-80, 1540, 300), (-130, 1450, 350), (-150, 1410, 410), (-170, 1385, 478)], 56),
            ([(20, 1480, 330), (26, 1410, 390), (24, 1380, 440), (16, 1345, 486)], 60),
            ([(90, 1480, 400), (128, 1435, 460), (138, 1410, 510), (140, 1382, 560)], 54),
            ([(-60, 1470, 400), (-80, 1415, 460), (-84, 1395, 510), (-80, 1365, 566)], 56),
            # nape
            *(([(x * .8, 1490, 470), (x, 1450, 540), (x * 1.02, 1450, 600), (x * 1.02, y, z)], 42) for x, y, z in ((-30, 1448, 660), (45, 1455, 650), (-105, 1470, 668), (112, 1475, 676))),
            *(([(x * .95, 1560, 540), (x, 1530, 620), (x * .98, 1530, 680), (x * .92, y, z)], 34) for x, y, z in ((-120, 1548, 742), (-70, 1528, 758), (-12, 1520, 764), (52, 1524, 756), (112, 1540, 746), (140, 1590, 722), (-142, 1592, 726)))):
        lock(*spec)

    # Visor: a clear cyan band with a darker frame, and dark arms over the ears. It casts no shadow and takes no light.
    plan = kit.smooth([(-186, 1764), (-183, 1840), (-158, 1912), (-92, 1952), (0, 1964), (92, 1952), (158, 1912), (183, 1840), (186, 1764)], 121)
    end = lambda y: 1 - math.sqrt(1 - min(1, max(0, (1822 - y) / 58)) ** 2)                      # the rounded ends, down to the arms
    corner = lambda x: 14 * kit.smoothstep((abs(x) - 156) / 28) ** 2
    up = lambda x, y: 440 + max(corner(x), 34 * end(y))
    low = lambda x, y: 555 - 20 * (1 - kit.smoothstep((abs(x) - 14) / 26)) - max(corner(x), 34 * end(y))
    n = 10
    grid = [H(x, y, up(x, y) + (low(x, y) - up(x, y)) * j / n) for x, y in plan for j in range(n + 1)]
    glass = bpy.data.materials.new("visor")
    glass.use_nodes = True
    glass.surface_render_method = "BLENDED"
    nt = glass.node_tree
    nt.nodes.clear()
    tint, em, both = (nt.nodes.new("ShaderNode" + n_) for n_ in ("BsdfTransparent", "Emission", "AddShader"))
    tint.inputs[0].default_value, em.inputs[0].default_value = (.03, .50, .85, 1), (.015, .36, .70, 1)      # dark lines stay readable as deep blue
    nt.links.new(tint.outputs[0], both.inputs[0])
    nt.links.new(em.outputs[0], both.inputs[1])
    nt.links.new(both.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    visor = kit.mesh("visor", ([tuple(p) for p in grid], [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(120) for j in range(n)]), glass)
    visor.visible_shadow = False
    h.skin(visor, ["head"])
    kit.ink_outline(visor, .0022)
    rim = [H(x, y, up(x, y)) for x, y in plan] + [H(x, y, low(x, y)) for x, y in plan[::-1]]
    rim += rim[:1]
    frame = kit.mesh("visor.frame", kit.tube([(*p, .0021, .0021) for p in rim], n=700, m=10, wide=(.3, .3, 1)), kit.flat("visor.frame", hexc("#0f7fc0")))
    frame.visible_shadow = False
    add(frame, ["head"], width=.0016)
    for s in (1, -1):
        arm = kit.mesh("visor.arm", kit.tube([(*H(s * x, y, z), a / 2450, b / 2450) for x, y, z, a, b in ((184, 1768, 496, 28, 7), (184, 1740, 500, 25, 7), (176, 1690, 504, 18, 7), (168, 1650, 512, 10, 6))], wide=(0, 0, 1)), m["black"])
        add(arm, ["head"], width=.002)

    # ---------- coat body, sleeves, shirt ----------
    torso = kit.stack(slices([(456, 0, 83, 1080, 957), (440, 0, 83, 1081, 956), (410, 0, 80, 1082, 955), (370, 0, 83, 1084, 950), (330, 0, 88, 1085, 946), (300, 0, 91, 1083, 944), (275, 0, 90, 1075, 945),
                              (255, 0, 82, 1063, 949), (240, 0, 64, 1050, 956), (228, 0, 44, 1040, 964)]), power=2.4)
    parts = [torso] + [kit.tube(path([(60, 992, 262, 27, 36), (87, 991, 281, 32, 39), (118, 990, 330, 29, 36), (148, 990, 376, 31, 34), (162, 990, 402, 32, 34), (172, 990, 420, 30, 31)], s)) for s in (1, -1)]
    coat_top = kit.blob("coat.top", parts, kit.toon("coat.top", PURPLE, PURPLE_D, zone=SHIRT, line=.0012, zone_shade=SHIRT_D), voxel=.006, soften=5)
    kit.calm_light(coat_top, 25)
    edge = table([(225, 40), (240, 41), (300, 45), (340, 50), (400, 57), (440, 64), (470, 69)])           # where the silver trim begins
    kit.attribute(coat_top, "zone", lambda x, y, z: min(X(edge(1112 - z * 600)[0] + 6) - abs(x), -y - .02))
    kit.attribute(coat_top, "line", lambda x, y, z: abs(x) + max(0, .02 - y))                             # the seam down the back
    ALL = BODY + ["arm.L", "arm.R", "fore.L", "fore.R"]
    add(coat_top, ALL, .02, thick=TRUNK)
    top = tree_of(coat_top)
    draw = kit.Face(coat_top)

    def lay(name, color, layer, pts, w=None, bones=BODY, blunt=9):
        o = draw.part(name, color, layer, rest=kit.stroke([(X(x), Z(z)) for x, z in pts], X(w), blunt=blunt) if w else [(X(x), Z(z)) for x, z in pts])
        h.skin(o, bones, .02, TRUNK)
    # Glowing lines on the shirt.
    for i, (pts, w) in enumerate((([(0, 291), (0, 330)], 3.2), ([(-13, 394), (0, 396.5), (13, 394)], 2.4),
                                  *(q for s in (1, -1) for q in (([(s * 38, 270), (s * 20, 280), (0, 291)], 3.2), ([(0, 330), (s * 14, 338), (s * 28, 347)], 2.4), ([(s * 48, 338), (s * 38, 342), (s * 28, 347)], 3),
                                                                  ([(s * 28, 347), (s * 20, 355), (s * 12, 363)], 3), ([(s * 12, 362), (s * 12, 400), (s * 12, 446)], 3.2), ([(s * 30, 243), (s * 12, 247), (0, 252)], 2),
                                                                  ([(s * 12, 247), (s * 21, 259), (s * 30, 272)], 1.4))))):
        lay(f"glow{i}", CYAN, 1, pts, w)
    for s, k in ((1, "L"), (-1, "R")):
        # Silver trim, one strip from the collar to the belt; the skirt carries it on.
        strip = [top.ray_cast(Vector((s * X(edge(p)[0] + 7), -1, Z(p))), Vector((0, 1, 0)))[0] for p in range(238, 455, 12)]
        add(kit.mesh("trim", ribbon(top, strip, X(13), .0028, 50), m["silver"]), BODY, .02, .003, TRUNK)
        for layer, c, pts in ((1, kit.INK, [(50, 238), (75, 257), (51, 289)]), (2, SILVER, [(50, 241), (71.5, 257), (51, 284.5)]), (3, PURPLE, [(57, 251), (65, 256.5), (58, 268)])):
            tri = [Vector(p) for p in pts]
            lay(f"notch{layer}{k}", c, layer, [tuple((s if j == 0 else 1) * v for j, v in enumerate(tri[i].lerp(tri[(i + 1) % 3], t / 6))) for i in range(3) for t in range(6)])
        # Harness: a loop round the shoulder, with a buckle in front.
        loop = [(92, 1015, 366), (84, 1078, 330), (80, 1080, 290), (79, 1055, 252), (78, 1000, 222), (80, 955, 245), (88, 938, 285), (92, 945, 330), (94, 985, 366)]
        add(kit.mesh("harness", ribbon(top, [(s * X(x), Y(y), Z(z)) for x, y, z in loop], X(15), .0045, 70), m["leather"]), ["chest", "spine"], .02, .003, TRUNK)
        add(kit.mesh("buckle", square(top, (s * X(80), Y(1090), Z(288)), X(10), X(10.5), .008), m["silver"], False), ["chest"], width=.002)
        add(kit.mesh("buckle", square(top, (s * X(80), Y(1090), Z(288)), X(7), X(7.5), .0095), m["leather"], False), ["chest"], width=.001)
        for i, pts in enumerate(([(124, 312), (112, 318), (100, 330)], [(166, 384), (150, 386), (140, 398)], [(158, 356), (146, 344), (138, 336)])):
            lay(f"fold{i}{k}", PURPLE_D, 1, [(s * x, z) for x, z in pts], 6, ["chest", "arm." + k, "fore." + k], 1)
        cuff = kit.tube(path([(171.8, 990, 420.7, 20, 20), (172.5, 990, 422, 36, 38), (187, 990, 449, 36, 38), (187.4, 990, 449.8, 16, 17)], s))
        add(kit.mesh("cuff", cuff, m["silver"]), ["fore." + k])

    # Standing neck of the shirt.
    loops = []
    for r, z0, z1, dy in ((.90, 835, 796, 0), (1.0, 828, 788, 0), (1.03, 838, 798, 0), (1.05, 880, 850, 0), (1.12, 950, 930, 8), (1.15, 1000, 985, 10)):
        loops.append([tuple(H(118 * r * math.sin(a), 1680 + dy + 140 * r * math.cos(a), z1 + (z0 - z1) * (.5 + .5 * math.cos(a)))) for a in [i * math.pi / 32 for i in range(64)]])
    n = 64
    neckpiece = kit.mesh("neck", ([p for r in loops for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)]), m["shirt"])
    add(neckpiece, ["neck", "chest"], .03)
    slit = kit.Face(neckpiece)
    HX = lambda pts: [(H(x, 0, z).x, H(x, 0, z).z) for x, z in pts]
    long = lambda pts: [tuple(Vector(pts[i]).lerp(Vector(pts[(i + 1) % 4]), t / 6)) for i in range(4) for t in range(6)]
    for name, c, layer, pts in (("slit.ink", kit.INK, 1, [(-22, 826), (22, 826), (11, 928), (-11, 928)]), ("slit", SKIN, 2, [(-16, 826), (16, 826), (8, 890), (-8, 890)]), ("zip", CYAN, 2, [(-8, 892), (8, 892), (5, 923), (-5, 923)])):
        h.skin(slit.part(name, c, layer, rest=HX(long(pts))), ["neck", "chest"], .03)

    def sheet(name, grid, inks, cut=-1):
        """Cloth with an inside. grid[i][j] = (point, zone, line, shadow); zone > 0 is silver. No faces after column `cut`."""
        a, b = len(grid), len(grid[0])
        o = kit.mesh(name, ([tuple(q[0]) for r in grid for q in r], [(i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1) for i in range(a - 1) if i != cut for j in range(b - 1)]),
                     kit.toon(name, PURPLE, PURPLE_D, zone=SILVER, line=.0011, zone_shade=SILVER_D, shadow=True))
        flat = [q for r in grid for q in r]
        for i, n_ in enumerate(("zone", "line", "shadow")):
            o.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", [q[1 + i] for q in flat])
        o.data.materials.append(m["lining"])
        import bmesh
        w = bmesh.new()
        w.from_mesh(o.data)
        bmesh.ops.remove_doubles(w, verts=w.verts, dist=1e-5)
        w.faces.ensure_lookup_table()
        f = max(w.faces, key=lambda q: abs(q.calc_center_median().x))       # the outside must look outside
        if f.normal.x * f.calc_center_median().x < 0:
            bmesh.ops.reverse_faces(w, faces=w.faces)
        w.to_mesh(o.data)
        w.free()
        s_ = o.modifiers.new("thick", "SOLIDIFY")
        s_.thickness, s_.offset, s_.material_offset, s_.use_even_offset = .006, -1, 1, False
        kit.bake(o)
        o.data.shade_smooth()
        inks.append(name)
        return o
    lined = []

    # Collar: a standing sheet, open in front.
    upper = kit.smooth([H(*p) for p in ((262, 1868, 800), (285, 1760, 778), (225, 1560, 752), (110, 1478, 742), (0, 1462, 740), (-110, 1478, 742), (-225, 1560, 752), (-285, 1760, 778), (-262, 1868, 800))], 97)
    lower = kit.smooth([H(*p) for p in ((150, 1872, 1000), (190, 1760, 985), (172, 1590, 960), (92, 1530, 950), (0, 1522, 948), (-92, 1530, 950), (-172, 1590, 960), (-190, 1760, 985), (-150, 1872, 1000))], 97)
    grid = []
    for i, (a, b) in enumerate(zip(upper, lower)):
        a, b = Vector(a), Vector(b)
        side = min(i, 96 - i) / 96 * .62
        row = []
        for j in range(25):
            t = j / 24
            p = a.lerp(b, t) + Vector((a.x - b.x, a.y - b.y, 0)) * -.18 * math.sin(math.pi * t)
            row.append((p, max(X(11) - (a - b).length * t, X(12) - side), 1, -1))
        grid.append(row)
    collar = sheet("collar", grid, lined)
    add(collar, ["chest", "neck"], .05, .0035)

    # Skirt: one grid from his left front edge round the back to the right one; split at the vent.
    grid = []
    for s in (1, -1):
        for i in range(61):
            u = i / 60 if s > 0 else 1 - i / 60
            low, row = hem(u), []
            for j in range(71):
                p = TOP + (low - TOP) * j / 70
                q = cloth(u, p)
                e = (cloth(0, p) - q).length if u < .3 else 1
                zone = max(X(13) - e, X(20 - low + p), min(X(12) - (cloth(1, p) - q).length, X(p - VENT - 12)) if u > .7 else -1)
                line = q.x if u > .7 and p < VENT + 14 else 1
                # Two still, dark folds that widen toward the hem.
                dark = max(X((p - 640) * .05) - abs(u - c - (p - 640) * lean) * .5 for c, lean in ((.47, .0001), (.70, -.00005))) if p > 640 else -1
                dark = min(dark, X(p - 640))
                x = 0 if u == 1 and p <= VENT else q.x
                row.append((Vector((s * x, q.y, q.z)), zone, line, dark))
            grid.append(row)
    skirt = sheet("coat.skirt", grid, lined, cut=60)          # the halves touch only along the seam above the vent
    h.skin(skirt, ["hips", "spine"], .02, TRUNK)
    weigh_skirt(h, skirt)
    ink.append((skirt, .0045))
    around = [cloth(u, 449) for u in (.40, .52, .66, .82, 1)]
    around = [tuple(q) for q in around] + [(-q.x, q.y, q.z) for q in around[-2::-1]]
    add(kit.mesh("halfbelt", ribbon(tree_of(skirt), around, X(21), .006, 60), m["purple"]), ["hips"], width=.003)

    # ---------- swords ----------
    h.swords = {}
    for s, k in ((1, "L"), (-1, "R")):
        a, b = (Vector(p) for p in J["sword." + k][:2])
        d = (b - a).normalized()
        flat = d.cross(Vector((0, 1, 0))).normalized()                     # the broad side of the blade lies on the back
        off = Vector((0, .004 if s > 0 else .026, 0))
        at = lambda t, r, r2: (*(a + off + d * t), r, r2)
        rod = lambda name, rows, mat, bone, w=.003, m_=16: add(kit.mesh(name, kit.tube([at(*r) for r in rows], n=24, m=m_, wide=flat), m[mat]), [bone], width=w)
        bone = "sword." + k
        hilt = [rod("grip", ((-.015, .0145, .012), (-.135, .0145, .012)), "black", bone),
                rod("pommel", ((-.134, .017, .0145), (-.136, .0185, .016), (-.160, .021, .018), (-.164, .020, .017), (-.1645, .002, .002)), "silver", bone),
                rod("guard", ((-.0005, .012, .012), (0, .032, .022), (-.009, .032, .022), (-.0095, .012, .012)), "silver", bone)]
        for i in range(7):                                                   # the wrap of the grip
            hilt.append(rod("wrap", ((-.028 - i * .0155, .0152, .0128), (-.030 - i * .0155, .0152, .0128)), "black", bone, .0012))
        e = flat * .0115
        c = [a + off + d * t for t in (0, .565, .592)]
        th = Vector((0, .0025, 0))
        v = [c[0] - e, c[0] + e, c[1] + e, c[2] - e]                       # single edge, straight back, slanted tip
        v = [tuple(q + th * z) for z in (1, -1) for q in v]
        blade = add(kit.mesh("blade", (v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), kit.toon("steel", hexc("#e6dfe0"), hexc("#9d9b9d")), False), [bone], width=.002)
        sheath = [rod("sheath", ((.001, .0175, .0115), (.004, .0185, .0125), (.590, .0165, .011), (.598, .0145, .0095)), "black", "chest"),
                  rod("sheath.cap", ((.583, .0172, .0118), (.603, .0165, .011)), "silver", "chest", .002)]
        h.swords[k] = {"sword": hilt + [blade], "sheath": sheath}
    at = Vector((0, Y(922), Z(350)))
    gem = lambda r, y: ([tuple(at + Vector(p)) for p in ((-r * .8, y, 0), (0, y, -r), (r * .8, y, 0), (0, y, r), (-r * .8, 0, 0), (0, 0, -r), (r * .8, 0, 0), (0, 0, r))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    add(kit.mesh("clasp", gem(.031, .020), m["silver"], False), ["chest"], width=.002)
    add(kit.mesh("clasp", gem(.020, .023), kit.toon("iron", hexc("#6b676b"), hexc("#454246")), False), ["chest"], width=.0015)

    # ---------- trousers, belt, boots ----------
    legs = [kit.stack(slices([(612, 0, 26, 1050, 985), (592, 0, 68, 1072, 966), (560, 0, 90, 1080, 959), (520, 0, 88, 1083, 959), (480, 0, 81, 1083, 961), (450, 0, 78, 1080, 962)]), power=2.4)]
    for s in (1, -1):
        legs.append(kit.tube(path([(44, 1016, 580, 45, 60), (49, 1014, 640, 44, 57), (55, 1011, 710, 40, 50), (61, 1007, 790, 36, 45), (66, 998, 860, 34, 41), (73, 985, 915, 36, 40), (76, 982, 936, 41, 42), (78, 984, 950, 35, 37)], s)))
    pants = kit.blob("trousers", legs, kit.toon("trousers", BLUE, BLUE_D), voxel=.0065, soften=4)
    kit.calm_light(pants, 25)
    LEGS = ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"]
    add(pants, LEGS, .025)
    low = tree_of(pants)
    onleg = kit.Face(pants)
    for s, k in ((1, "L"), (-1, "R")):
        for i, pts in enumerate(([(80, 800), (62, 806), (44, 822)], [(96, 780), (84, 790), (74, 806)], [(92, 906), (76, 912), (60, 908)], [(8, 580), (26, 572), (44, 564)], [(10, 584), (24, 596), (34, 616)])):
            h.skin(onleg.part(f"crease{i}{k}", BLUE_D, 1, rest=kit.stroke([(s * X(x), Z(z)) for x, z in pts], X(5), blunt=1)), LEGS, .025)
    for i, pts in enumerate(([(-88, 597), (-70, 598), (-52, 601)], [(-52, 601), (-53, 610), (-60, 621)], [(-60, 621), (-74, 622), (-92, 620)], [(-55, 622), (-60, 660), (-65, 699)], [(-65, 699), (-80, 700), (-98, 697)], [(0, 490), (0, 530), (0, 556)])):
        h.skin(onleg.part(f"pocket{i}", kit.INK, 1, rest=kit.stroke([(X(x), Z(z)) for x, z in pts], X(2), blunt=9)), LEGS, .025)
    belt = kit.stack(slices([(481, 0, 80, 1086, 960), (479, 0, 81.5, 1088, 959), (450, 0, 80, 1086, 959), (448, 0, 78, 1084, 960)]), n=10, power=2.4)
    add(kit.mesh("belt", belt, m["leather"]), ["hips"], width=.003)
    for size, c, d in ((20, "silver", 1093), (15.5, "leather", 1094)):
        box = kit.stack([(Z(464 + size * .86), 0, X(size), Y(d), Y(d - 8)), (Z(464 - size * .86), 0, X(size), Y(d), Y(d - 8))], n=2, power=9)
        add(kit.mesh("buckle", box, m[c]), ["hips"], width=.002)
    onbelt = tree_of(bpy.data.objects["belt"])
    for x in (-36, 44):
        add(kit.mesh("keeper", square(onbelt, (X(x), Y(1100), Z(464)), X(7), X(17), .004), m["leather"], False), ["hips"], width=.002)
    add(kit.mesh("tail", ribbon(low, [(X(x), Y(1090), Z(z)) for x, z in ((-34, 478), (-48, 505), (-64, 535), (-84, 566))], X(15), .005, 24), m["leather"]), ["hips"], width=.0025)
    onskirt = tree_of(skirt)
    for s in (1, -1):
        add(kit.mesh("pouch", square(onskirt, (s * X(100), Y(1018), Z(468)), X(16), X(19), .022), m["leather"], False), ["hips"], width=.003)
    for s, k in ((1, "L"), (-1, "R")):
        boot = kit.blob("boot." + k, [
            kit.tube(path([(79, 984, 944, 33, 35), (80, 984, 962, 32, 34), (82, 984, 1000, 29, 31), (84, 984, 1035, 30, 32), (87, 983, 1066, 32, 38), (88, 982, 1086, 32, 39)], s)),
            kit.tube(path([(88, 968, 1082, 32, 22), (92, 1008, 1070, 35, 30), (98, 1046, 1079, 40, 23), (102, 1080, 1086, 36, 15)], s))], m["black"], voxel=.005, soften=3)
        for v in boot.data.vertices:
            v.co.z = max(v.co.z, Z(1100))
        kit.calm_light(boot, 12)
        add(boot, ["foot." + k, "shin." + k], .03)
        sole = kit.stack([(Z(p), s * X(95), X(r), Y(1102), Y(942)) for p, r in ((1112, 40), (1111, 42), (1097, 42), (1096, 40))], n=8, power=3)
        add(kit.mesh("sole." + k, sole, kit.toon("sole", hexc("#201e20"), hexc("#121113"))), ["foot." + k])
        on = tree_of(boot)
        for z, x, r in ((972, 81, 34), (1024, 83, 34)):
            ring = []
            for a in [i * math.pi / 12 for i in range(25)]:
                d = Vector((math.sin(a), -math.cos(a), 0))
                ring.append(on.ray_cast(Vector((s * X(x), Y(984), Z(z))) + d * .2, -d)[0])
            buckle = on.ray_cast(Vector((s * X(x + 100), Y(990), Z(z))), Vector((-s, 0, 0)))[0]
            add(kit.mesh("strap", ribbon(on, ring, X(21), .0045, 50), m["black"]), ["foot." + k, "shin." + k], .03, .0025)
            for w, c, t in ((10, "silver", .009), (6.5, "black", .0105)):
                add(kit.mesh("buckle", square(on, buckle, X(w), X(w * 1.05), t), m[c], False), ["foot." + k, "shin." + k], .03, .0015)

    # ---------- gloves; every finger is its own piece ----------
    for s, k in ((1, "L"), (-1, "R")):
        glove = m["black"]
        arm = [kit.tube(path([(178, 990, 434, 25, 26), (190, 990, 458, 24, 25.5), (208, 988, 492, 18, 20), (222, 988, 519, 14, 15), (231, 988, 537, 17, 12), (242, 988, 558, 20.5, 11), (248, 987, 570, 20.5, 10)], s), n=40),
               kit.tube(path([(224, 988, 529, 9, 9), (221, 989, 544, 9, 9), (225, 989, 558, 7, 7)], s))]
        add(kit.blob("glove." + k, arm, glove, voxel=.003, soften=3), ["fore." + k, "hand." + k], .016, .0035)
        add(kit.mesh("wristband", kit.tube(path([(212, 988, 500, 15, 17), (213, 988, 501, 18.5, 20), (225, 988, 524, 17, 18), (226, 988, 525, 14, 15)], s)), glove), ["fore." + k], width=.003)
        for i, (dx, l, fan) in enumerate(((-15.5, 41, -.10), (-5.2, 47, -.02), (5.2, 44, .05), (14.8, 35, .14))):
            x, z, d = 243 + dx * .92, 559 - dx * .39, 988.0
            pts, way = [(x, d, z, 6, 6.2), (x + 4, d, z + 9, 6, 6.2)], .40 + fan
            x, z = x + 4, z + 9
            for part, bend in ((.45, .20 + i * .07), (.32, .55 + i * .10), (.23, .85 + i * .12)):
                along = l * part * math.cos(bend)
                x, z, d = x + along * math.sin(way), z + along * math.cos(way), d - l * part * math.sin(bend)
                pts.append((x, d, z, 6 - part * 1.2, 6 - part * 1.2))
            add(kit.mesh(f"finger{i}." + k, kit.tube(path(pts, s), m=16), glove), ["hand." + k], width=.0028)
        add(kit.mesh("thumb." + k, kit.tube(path([(222, 988, 531, 8.4, 8.4), (216, 987, 547, 7.8, 7.8), (214, 984, 563, 6.8, 6.8), (217, 980, 578, 5.8, 5.8)], s), m=16), glove), ["hand." + k], width=.0028)

    # ---------- face. Shapes: blink, a / e / o for speech, up / down for brows, left / right for the gaze ----------
    face = kit.Face(head)
    q = 1 / 2450
    HZ = lambda p: H(0, 0, p).z
    for s, k in ((1, "L"), (-1, "R")):
        cx, cz = s * 82 * q, HZ(494)
        shut = HZ(504)
        squash = lambda o: [(x, shut + (z - shut) * .02) for x, z in o]
        eye = lambda rx, rz, dz=0: [(x, min(z, cz + 13 * q + dz)) for x, z in kit.oval(cx, cz, rx * q, rz * q)]
        face.part("lash." + k, kit.INK, 1, rest=[(x, z + 4 * q) for x, z in eye(42, 18, 3 * q)], blink=[(x, shut + (z - cz) * .28) for x, z in eye(42, 21, 7 * q)])
        face.part("white." + k, hexc("#efe4da"), 2, rest=eye(37, 16), blink=squash(eye(37, 16)))
        lid = [(x, max(z, cz + 6 * q - (x - cx) ** 2 / (110 * q))) for x, z in eye(37, 16)]
        face.part("shade." + k, hexc("#c9b9ae"), 2.5, rest=lid, blink=squash(lid))
        iris = kit.oval(cx - s * 2 * q, cz, 18 * q, 18.5 * q)
        look = lambda d: [(x + d * q, z) for x, z in iris]
        face.part("iris." + k, hexc("#1c1210"), 3, rest=iris, blink=squash(iris), left=look(12), right=look(-12))
        brow = lambda a, b, c: [(s * x * q, HZ(z)) for x, z in [*kit.smooth([(26, a - 9), (70, b - 9), (108, b - 8), (138, c)], 14), *kit.smooth([(138, c + 3), (106, b + 7), (68, b + 9), (28, a + 9)], 14)]]
        face.part("brow." + k, HAIR_D, 2, rest=brow(462, 450, 462), up=brow(446, 430, 448), down=brow(472, 456, 460))
        shell = kit.smooth([(1690, 566), (1676, 552), (1656, 562), (1656, 590), (1670, 612), (1688, 608), (1680, 592), (1690, 580), (1694, 572), (1690, 566)], 28)
        side = lambda pts: [tuple(H(0, y, z).yz) for y, z in pts]
        face.part("shell." + k, hexc("#c67a4e"), 1, side=s, rest=side(shell))
        for i, pts in enumerate(([(1692, 556), (1680, 541), (1664, 538)], [(1666, 538), (1648, 546), (1640, 564)], [(1640, 561), (1640, 586), (1650, 610)])):
            face.part(f"fold{i}." + k, kit.INK, 2, side=s, rest=kit.stroke(side(pts), 4 * q, blunt=3))
    zm = HZ(661)
    line = kit.stroke([(-50 * q, zm - 2 * q), (0, zm + 3 * q), (50 * q, zm - 2 * q)], 5.4 * q)

    def opened(w, up_, down):                              # starts on the points of the closed line, so it opens instead of folding
        n_ = len(line) // 2
        xs = [-math.cos(math.pi * i / (n_ - 1)) for i in range(n_)]
        arc = lambda x, r: r * q * math.sqrt(max(0, 1 - x * x))
        return [(w * q * x, zm + arc(x, up_)) for x in xs] + [(w * q * x, zm - arc(x, down)) for x in xs[::-1]]
    face.part("mouth", hexc("#3b1210"), 3, rest=line, a=opened(40, 10, 40), e=opened(50, 8, 20), o=opened(23, 13, 27))
    face.part("chin", hexc("#cf8353"), 1, rest=kit.stroke([(-18 * q, HZ(683)), (0, HZ(685)), (18 * q, HZ(683))], 6 * q))
    face.part("under", hexc("#c47a4c"), 1, rest=kit.stroke([(-25 * q, HZ(600)), (-13 * q, HZ(612)), (0, HZ(615)), (13 * q, HZ(612)), (25 * q, HZ(600))], 9 * q))
    for s in (1, -1):
        face.part(f"nostril{s}", kit.INK, 2, rest=kit.stroke([(s * 9 * q, HZ(609)), (s * 15 * q, HZ(604)), (s * 21 * q, HZ(607))], 4.5 * q))
    for o in face.parts.values():
        h.skin(o, ["head"])

    for o, w in ink:
        o.visible_shadow = o.name.startswith(("head", "hair", "coat", "trousers"))      # small pieces would only cast ragged specks
        kit.ink_outline(o, w)
    for n_ in lined:                                         # both sides of the cloth need the ink
        c = bpy.data.objects[n_ + ".ink"]
        c.material_slots[1].link, c.material_slots[1].material = "OBJECT", bpy.data.materials["ink"]
    h.face = face
    clean_shadows()
    return h


def weigh_skirt(h, o):
    """Belt: hips and spine. Below it the front and back chains of each side take over, height by height."""
    ss = kit.smoothstep
    names = [f"coat.{c}{i}.{k}" for c in "FB" for i in range(3) for k in "LR"]
    g = {n: o.vertex_groups.new(name=n) for n in names}
    base = [o.vertex_groups["hips"], o.vertex_groups["spine"]]
    lines = {c: [cloth(u, p) for p in range(TOP, 960, 8)] for c, u in LINES.items()}
    for v in o.data.vertices:
        p = 1112 - v.co.z * 600
        free = ss((p - 462) / 110)
        for b in base:
            for e in v.groups:
                if e.group == b.index:
                    b.add([v.index], e.weight * (1 - free), "REPLACE")
        if free < .001:
            continue
        i = min(max(int((p - TOP) / 8), 0), len(lines["F"]) - 1)
        q = Vector((abs(v.co.x), v.co.y))
        f, b = lines["F"][i].xy, lines["B"][i].xy
        back = ss(((q - f).dot(b - f) / (b - f).length_squared - .1) / .8)
        left = ss(.5 + v.co.x / X(60)) if p < VENT + 40 else float(v.co.x > 0)
        if p >= VENT:                                       # the seam opens gradually into the vent
            left += (float(v.co.x > 0) - left) * ss((p - VENT) / 40)
        up = [1 - ss((p - CHAIN[1] + 45) / 90), 0, ss((p - CHAIN[2] + 45) / 90)]
        up[1] = 1 - up[0] - up[2]
        for c, wc in (("F", 1 - back), ("B", back)):
            for k, wk in (("L", left), ("R", 1 - left)):
                for j in range(3):
                    w = free * wc * wk * up[j]
                    if w > .002:
                        g[f"coat.{c}{j}.{k}"].add([v.index], w, "REPLACE")


# ---------- movement ----------

LEG = (("thigh.", .108), ("shin.", .098), ("foot.", .066))          # how far cloth keeps from the bones


def clean_shadows():
    """EEVEE draws shadows between things that nearly touch ragged at any resolution: the skirt on the trousers, the coat
    on the straps and swords. So every sun gets a twin that lights only those and is not blocked by coat, hair and head.
    Safe to call again; build() and coat() call it for the suns there are."""
    named = lambda *n: [o for o in bpy.data.objects if o.type == "MESH" and o.name.removeprefix("primm:").startswith(n) and not o.name.endswith(".ink")]
    lit, off = named("trousers", "harness", "grip", "wrap", "guard", "pommel", "sheath", "keeper", "clasp"), named("coat", "collar", "hair", "head")
    def group(name, objects, state):
        c = bpy.data.collections.new("light." + name)
        for o in objects:
            c.objects.link(o)
        for o in c.collection_objects:
            o.light_linking.link_state = state
        return c
    for sun in [o for o in bpy.context.scene.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        if sun.name.endswith(".clean") or sun.name + ".clean" in bpy.data.objects:
            continue
        # shortcut: replaces a receiver list the scene set itself, merge the two when a scene uses light linking
        sun.light_linking.receiver_collection = group("others", lit, "EXCLUDE")
        twin = bpy.data.objects.new(sun.name + ".clean", sun.data)            # same data: brightness follows the sun
        bpy.context.scene.collection.objects.link(twin)
        twin.parent = sun
        twin.light_linking.receiver_collection = group("clean", lit, "INCLUDE")
        twin.light_linking.blocker_collection = group("unblocked", off, "EXCLUDE")


def coat(hero, first, last, air=.045, steps=6):
    """Hang the coat on poses that are already keyed, frames first..last. Same poses, same result.

    Four chains trail the hips like damped pendulums and are pushed out by the legs. air: seconds of lag when he moves.
    Call it once per shot: a cut (a jump of the rig) starts the coat at rest again."""
    clean_shadows()
    rig, sc = hero.rig, bpy.context.scene
    chains = [(c, k) for c in "FB" for k in "LR"]
    names = {ck: [f"coat.{ck[0]}{i}.{ck[1]}" for i in range(3)] for ck in chains}
    rest = {ck: [Vector(hero.joints[n][0]) for n in names[ck]] + [Vector(hero.joints[names[ck][-1]][1])] for ck in chains}
    size = {ck: [(b - a).length for a, b in zip(r, r[1:])] for ck, r in rest.items()}
    shown = {o: o.hide_viewport for o in rig.children}
    now = sc.frame_current
    for o in shown:
        o.hide_viewport = True                              # only the skeleton is needed, and it is quick
    record = []
    for f in range(first, last + 1):
        sc.frame_set(f)
        W = rig.matrix_world.copy()
        record.append((W, {b.name: W @ b.matrix for b in rig.pose.bones if not b.name.startswith("coat")}))
    still = hero.rest["hips"].inverted()

    def world(i, u):
        """Between two frames: hips as a turn and a place, legs as capsules."""
        (_, a), (_, b) = record[max(i - 1, 0)], record[i]
        ma, mb = a["hips"] @ still, b["hips"] @ still
        turn = ma.to_quaternion().slerp(mb.to_quaternion(), u)
        # Gravity: the skirt follows where the hips face, but only a third of how they lean.
        yaw = turn.to_swing_twist("Z")[1]
        yaw = Quaternion((0, 0, 1), yaw)
        place = lambda p: (ma @ p).lerp(mb @ p, u)
        caps = []
        for k in "LR":
            for bone, r in LEG:
                ends = []
                for m, w in ((a, 1 - u), (b, u)):
                    m = m[bone + k]
                    L = (Vector(hero.joints[bone + k][1]) - Vector(hero.joints[bone + k][0])).length
                    ends.append((m.translation * w, (m @ Vector((0, L, 0))) * w))
                caps.append((k, ends[0][0] + ends[1][0], ends[0][1] + ends[1][1], r))
        return place, yaw.slerp(turn, .33), caps, yaw @ Vector((0, 1, 0))

    def push(p, ck, caps, behind):
        """How far cloth at p must move to clear the legs. Back panels stay behind their own leg over its whole width,
        so that it never comes out through the vent; front panels only keep off its surface."""
        out = Vector()
        for k, a, b, r in caps:
            if ck == ("F", k):
                d = b - a
                v = p - a - d * min(1, max(0, (p - a).dot(d) / d.length_squared))
                gap, n = v.length, v.normalized()
            elif ck == ("B", k):
                flat = lambda q: Vector((q.dot(behind), q.z))
                d, v = flat(b - a), flat(p - a)
                u = v.dot(d) / d.length_squared
                v = v - d * min(1, max(0, u))
                gap, n = v.length, v.normalized()
                if 0 < u < 1:
                    n = Vector((-d.y, d.x)).normalized()
                    n = -n if n.x < 0 else n
                    gap = v.dot(n)
                n = behind * n.x + Vector((0, 0, n.y))
            else:
                continue
            if gap < r:
                out += n * (r - gap)
        return out
    P, V, last_goal, keys = {}, {}, {}, []
    K = (170, 95, 60)
    for i in range(len(record)):
        jump = i == 0 or (record[i][1]["hips"].translation - record[i - 1][1]["hips"].translation).length > .4
        for n in range(1, (40 if jump else 1) * steps + 1):
            place, turn, caps, behind = world(i, 1 if jump else n / steps)
            dt = 1 / sc.render.fps / steps
            for ck in chains:
                r = rest[ck]
                root = place(r[0])
                goal = [root + turn @ (q - r[0]) for q in r]
                if jump and n == 1:
                    P[ck], V[ck] = [g.copy() for g in goal], [Vector() for _ in goal]
                    old = goal
                else:
                    old = last_goal[ck]
                p, was = P[ck], [q.copy() for q in P[ck]]
                p[0] = root
                for j in range(1, 4):
                    k = K[j - 1]
                    vg = (goal[j] - old[j]) / dt
                    acc = k * (goal[j] - p[j]) - 2 * .42 * math.sqrt(k) * (V[ck][j] - vg) - k * air * V[ck][j]
                    V[ck][j] = V[ck][j] + acc * dt
                    p[j] = p[j] + V[ck][j] * dt
                for _ in range(8):
                    for j in range(1, 4):
                        for t in (.25, .5, .75, 1):
                            off = push(p[j - 1].lerp(p[j], t), ck, caps, behind)
                            p[j] = p[j] + off * t
                            if j > 1:
                                p[j - 1] = p[j - 1] + off * (1 - t)
                    for j in range(1, 4):
                        p[j] = p[j - 1] + (p[j] - p[j - 1]).normalized() * size[ck][j - 1]
                for j in range(1, 4):
                    V[ck][j] = (p[j] - was[j]) / dt
                last_goal[ck] = goal
        keys.append({ck: [q.copy() for q in P[ck]] for ck in chains})
    for o, v in shown.items():
        o.hide_viewport = v
    for f, (W, bones), pts in zip(range(first, last + 1), record, keys):
        back = W.inverted()
        for ck in chains:
            up, parent = back @ bones["hips"], "hips"
            for j, n in enumerate(names[ck]):
                base = up @ hero.rest[parent].inverted() @ hero.rest[n]
                want = back.to_3x3() @ (pts[ck][j + 1] - pts[ck][j])
                q = base.col[1].to_3d().rotation_difference(want)
                up, parent = Matrix.Translation(base.translation) @ (q.to_matrix() @ base.to_3x3()).to_4x4(), n
                b = rig.pose.bones[n]
                b.matrix_basis = base.inverted() @ up
                b.keyframe_insert("rotation_quaternion", frame=f)
    sc.frame_set(now)


def clear(hero, aims, out=.26):
    """Swing hanging arms a little outward, so that the hands pass beside the wide coat. Raised arms stay as they are."""
    aims = dict(aims)
    for s, k in ((1, "L"), (-1, "R")):
        for b, part in (("arm.", 1), ("fore.", .8), ("hand.", .8)):
            a = aims.get(b + k)
            if a is None:
                continue
            way = (Vector(hero.joints[b + k][1]) - Vector(hero.joints[b + k][0])).normalized()
            d = a @ way if isinstance(a, Quaternion) else Vector(a).normalized()
            turn = Quaternion((0, 1, 0), -s * out * part * kit.smoothstep(-d.z * 1.6 - .3))
            aims[b + k] = turn @ a if isinstance(a, Quaternion) else turn @ d
    return aims


def hold(hero, frame, sword, pose, hand=None):
    """Put a drawn sword ("L" / "R") in a hand on this frame. pose: what hero.pose() returned for it. Call every frame it is held."""
    hand = "hand." + (hand or sword)
    b, rest = hero.rig.pose.bones["sword." + sword], hero.rest
    m = pose[hand]
    grip = m @ Vector((0, .055, 0))                          # the middle of the palm
    down = m.col[1].to_3d()
    ahead = (Vector((0, -1, 0)) - down * down.dot(Vector((0, -1, 0)))).normalized()
    q = rest["sword." + sword].to_3x3().col[1].rotation_difference(ahead)
    turn = q.to_matrix() @ rest["sword." + sword].to_3x3()
    want = Matrix.Translation(grip + ahead * .07) @ turn.to_4x4()
    base = pose["chest"] @ rest["chest"].inverted() @ rest["sword." + sword]
    b.matrix_basis = base.inverted() @ want
    b.keyframe_insert("location", frame=frame)
    b.keyframe_insert("rotation_quaternion", frame=frame)


def orbs(hero, count=4, r=.030):
    """Small steel balls with a glowing eye, riding on the rig. Place them with orbit()."""
    out = []
    steel = kit.toon("orb", hexc("#a89f9e"), hexc("#5e595c"), line=.0011)
    for i in range(count):
        o = kit.mesh(f"orb{i}", kit.ball((0, 0, 0), (r, r, r)), steel)
        kit.attribute(o, "line", lambda x, y, z: min(abs(z) if abs(x) > r * .35 else 1, abs(abs(x) - r * (.35 + .1 * (y / r + 1)))) if math.hypot(x, z) > r * .45 or y > 0 else 1)
        lens = kit.mesh(f"orb{i}.eye", kit.ball((0, -r * .80, 0), (r * .42, r * .26, r * .42)), kit.flat("orb.eye", CYAN))
        ring = kit.mesh(f"orb{i}.ring", kit.tube([(r * .47 * math.sin(a), -r * .86, r * .47 * math.cos(a), r * .09, r * .09) for a in [k * math.pi / 12 for k in range(25)]], n=48, m=8, wide=(0, 1, 0)), kit.toon("orb.ring", SILVER, SILVER_D))
        for p in (lens, ring):
            p.parent = o
        kit.ink_outline(o, .0025)
        bpy.data.objects[o.name + ".ink"].parent = o
        bpy.data.objects[o.name + ".ink"].location = (0, 0, 0)
        o.parent = hero.rig
        out.append(o)
    return out


def orbit(balls, frame, t, centre, radius=.42, speed=1.1):
    """Key the orbs on a tilted ring round `centre` (for the waist: hero.pose(...)["hips"].translation), eyes outward."""
    for i, o in enumerate(balls):
        a = t * speed + i * 2 * math.pi / len(balls)
        o.location = Vector(centre) + Vector((radius * math.sin(a), -radius * math.cos(a), .05 + .05 * math.sin(a + .8) + .012 * math.sin(t * 2.1 + i)))
        o.rotation_euler = (0, 0, a)
        o.keyframe_insert("location", frame=frame)
        o.keyframe_insert("rotation_euler", frame=frame)
