"""Windman: measurements read off windman/views/*.png (body sheet 600 px = 1 m, head sheet 1830 px = 1 m).

build() gives him with open hands; hold(hero) puts the spinning fan into his right fist."""
import math

import bpy
import kit
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SKIN, SKIN_D, BLUE, BLUE_D, RED, RED_D, HAIR, HAIR_D, SHORTS, SHORTS_D, BOOT, BOOT_D = map(hexc, (
    "#f79d62", "#b0683f", "#2b439b", "#1a2560", "#d41f29", "#7d0f1a", "#9a4c1c", "#4d230f", "#7b412b", "#4a261a", "#332e2d", "#1b1819"))


def S(p): return p / 600                    # body sheet: size
def Y(p): return (1000 - p) / 600           # side view, depth
def Z(p): return (1120 - p) / 600           # height
def slices(rows): return [(Z(y), S(cx), S(rx), Y(f), Y(b)) for y, cx, rx, f, b in rows]
def path(rows, side=1): return [(side * S(x), Y(d), Z(y), S(a), S(b)) for x, d, y, a, b in rows]


def T(p): return p / 1830                   # head sheet: size
def HY(p): return (1677 - p) / 1830 + .0267
def HZ(p): return 1.582 + (612 - p) / 1830
def H(x, s, z): return (T(x), HY(s), HZ(z))
def hslices(rows): return [(HZ(z), 0, T(rx), HY(f), HY(b)) for z, rx, f, b in rows]


def join(geos):
    v, f = [], []
    for pv, pf in geos:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += pv
    return v, f


def tree_of(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])


class Stout(kit.Hero):
    """Keeps hanging arms off his wide shirt, whatever the recorded person was built like."""

    def clear(self, aims):
        out = dict(aims)
        body = aims.get("chest")
        body = body if isinstance(body, Quaternion) else Quaternion()
        for s, k in ((1, "L"), (-1, "R")):
            for bone, least in (("arm.", .36), ("fore.", .02), ("hand.", -.08)):
                a = aims.get(bone + k)
                if a is None:
                    continue
                way = (Vector(self.joints[bone + k][1]) - Vector(self.joints[bone + k][0])).normalized()
                d = (a @ way) if isinstance(a, Quaternion) else Vector(a).normalized()
                loc = body.inverted() @ d
                hang = kit.smoothstep((-loc.z - .1) / .5)               # only arms that point down
                side = loc.x * s
                if hang and side < least + .15:                          # soft floor, so the arm never jerks
                    soft = least + .15 * math.exp((side - least - .15) / .15)
                    side += (soft - side) * hang
                    rest = Vector((0, loc.y, loc.z)).normalized() * math.sqrt(1 - side * side)
                    new = body @ Vector((s * side, rest.y, rest.z))
                    out[bone + k] = d.rotation_difference(new) @ a if isinstance(a, Quaternion) else new
        return out

    def pose(self, frame, aims, root=(0, 0, 0), turn=None):
        return super().pose(frame, self.clear(aims), root, turn)


def clean_shadow(o, inside=.009):
    """Let a slightly thinner, unseen copy cast the shadow: a skin that shades itself gets combed, ragged edges."""
    c = o.copy()
    c.name = o.name + ".caster"
    bpy.context.collection.objects.link(c)
    c.visible_camera = False
    d = c.modifiers.new("shrink", "DISPLACE")
    d.strength, d.mid_level = -inside, 0
    o.visible_shadow = False


def build():
    J = {"hips": ((0, Y(995), Z(610)), (0, Y(995), Z(520)), None)}
    J["spine"] = (J["hips"][1], (0, Y(995), Z(400)), "hips")
    J["chest"] = (J["spine"][1], (0, Y(984), Z(262)), "spine")
    J["neck"] = (J["chest"][1], (0, Y(984), Z(205)), "chest")
    J["head"] = (J["neck"][1], (0, Y(984), Z(40)), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        P = lambda x, d, y: (s * S(x), Y(d), Z(y))
        J["arm." + k] = (P(138, 966, 290), P(212, 968, 422), "chest")
        J["fore." + k] = (P(212, 968, 422), P(288, 982, 530), "arm." + k)
        J["hand." + k] = (P(288, 982, 530), P(338, 986, 640), "fore." + k)
        J["thigh." + k] = (P(74, 992, 640), P(98, 992, 850), "hips")
        J["shin." + k] = (P(98, 992, 850), P(112, 980, 1060), "thigh." + k)
        J["foot." + k] = (P(112, 980, 1060), P(134, 1095, 1105), "shin." + k)
    h = Stout("windman", J)
    ink = []
    TRUNK = {"hips": .19, "spine": .20, "chest": .19, "arm.L": .05, "arm.R": .05}

    def add(o, bones, sharp=.022, width=.0045, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o

    bone, face = _head(add)
    band = _band(bone, add)
    _hair(add, band)
    cloth = kit.Face(band)

    # Drawings on the cloth. The two folds over the eyes work as brows: up / down.
    for s, k in ((1, "L"), (-1, "R")):
        def brow(a, b, c, w=11): return kit.stroke([(s * T(x), HZ(z)) for x, z in ((26, a), (70, b), (112, (b + c) / 2 - 1), (150, c))], T(w), blunt=1.6)
        cloth.part("brow." + k, BLUE_D, 2, rest=brow(434, 427, 446), up=brow(414, 396, 424), down=brow(452, 430, 426))
        for i, (pts, w, c) in enumerate((([(1600, 512), (1700, 478), (1800, 452)], 9, BLUE_D), ([(1690, 443), (1780, 412), (1860, 398)], 8, BLUE_D),
                                         ([(1440, 538), (1520, 520), (1600, 512)], 7, BLUE_D), ([(1640, 562), (1740, 545), (1850, 508)], 9, RED_D), ([(1430, 566), (1530, 580), (1640, 572)], 8, RED_D))):
            cloth.part(f"fold{i}." + k, c, 1, side=s, rest=kit.stroke([(HY(y), HZ(z)) for y, z in pts], T(w), blunt=1))
        cloth.part("low." + k, RED_D, 1, rest=kit.stroke([(s * T(x), HZ(z)) for x, z in ((22, 478), (75, 490), (135, 512))], T(10), blunt=1))
    cloth.part("high", BLUE_D, 1, rest=kit.stroke([(T(x), HZ(z)) for x, z in ((-120, 402), (-50, 385), (30, 380), (120, 396))], T(5), blunt=1))
    face.parts.update(cloth.parts)
    for o in face.parts.values():
        h.skin(o, ["head"])

    _shirt(h, add, TRUNK)
    _legs(h, add)
    _arms(h, add)
    for o, w in ink:
        kit.ink_outline(o, w)
        if o.name.split(".")[0] in ("shirt", "shorts", "sleeve", "leg", "arm", "boot", "head", "collar"):
            clean_shadow(o)
    show_fist(h, False)
    h.face = face
    return h


# ---------- head ----------

def _head(add):
    # Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, jaw edge, behind the ear, nape, back.
    skull = kit.contours([(HZ(z), [(T(x), HY(s)) for x, s in pts]) for z, pts in (
        (764, [(0, 1935), (30, 1935), (55, 1928), (76, 1908), (88, 1875), (85, 1835), (60, 1810), (30, 1800), (0, 1797)]),
        (748, [(0, 1970), (45, 1968), (82, 1953), (112, 1920), (134, 1862), (138, 1800), (110, 1765), (50, 1750), (0, 1742)]),
        (722, [(0, 1988), (52, 1985), (95, 1965), (134, 1918), (163, 1838), (170, 1752), (150, 1710), (80, 1690), (0, 1675)]),
        (690, [(0, 1985), (52, 1981), (100, 1958), (145, 1902), (172, 1820), (179, 1722), (160, 1680), (90, 1640), (0, 1620)]),
        (650, [(0, 1971), (50, 1968), (100, 1946), (148, 1892), (174, 1805), (180, 1712), (168, 1660), (105, 1590), (0, 1560)]),
        (624, [(0, 1977), (50, 1971), (101, 1946), (151, 1890), (175, 1802), (180, 1710), (172, 1650), (110, 1570), (0, 1540)]),
        (613, [(0, 1970), (50, 1967), (102, 1945), (153, 1889), (176, 1801), (181, 1710), (175, 1645), (112, 1560), (0, 1530)]),
        (600, [(0, 1977), (50, 1970), (103, 1944), (155, 1888), (177, 1800), (182, 1710), (178, 1640), (115, 1550), (0, 1520)]),
        (560, [(0, 1967), (50, 1961), (107, 1936), (163, 1880), (184, 1795), (190, 1705), (188, 1620), (130, 1510), (0, 1470)]),
        (500, [(0, 1956), (50, 1951), (109, 1925), (166, 1866), (192, 1785), (200, 1690), (198, 1600), (140, 1480), (0, 1440)]),
        (430, [(0, 1944), (52, 1939), (108, 1912), (165, 1855), (194, 1775), (202, 1680), (200, 1590), (145, 1470), (0, 1430)]),
        (360, [(0, 1928), (50, 1922), (105, 1895), (158, 1840), (187, 1765), (195, 1675), (192, 1590), (140, 1475), (0, 1440)]),
        (300, [(0, 1900), (45, 1893), (95, 1868), (140, 1818), (166, 1750), (172, 1670), (168, 1590), (118, 1495), (0, 1460)]),
        (250, [(0, 1850), (38, 1845), (75, 1825), (108, 1785), (126, 1730), (130, 1670), (126, 1600), (88, 1535), (0, 1510)]),
        (228, [(0, 1800), (25, 1797), (50, 1785), (68, 1760), (78, 1720), (80, 1670), (78, 1620), (50, 1570), (0, 1555)]))])
    nose = kit.stack(hslices([(570, 14, 1966, 1900), (565, 32, 1988, 1900), (554, 45, 2006, 1900), (541, 47, 2011, 1900), (528, 42, 2007, 1900), (514, 36, 1996, 1900), (495, 30, 1970, 1900), (470, 25, 1955, 1900), (445, 20, 1940, 1900)]), power=1.8)
    neck = kit.stack(hslices([(935, 214, 1890, 1462), (870, 206, 1876, 1476), (820, 201, 1868, 1488), (780, 194, 1866, 1498), (740, 182, 1858, 1510), (690, 160, 1830, 1530), (640, 140, 1790, 1560)]), power=2.1)
    soft = kit.ball(H(0, 1888, 748), (T(92), T(66), T(38)))           # the soft place under the chin
    lobes = [kit.ball(H(s * 194, 1668, 588), (T(15), T(27), T(40)), Matrix.Rotation(s * -.25, 3, "Z")) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, neck, soft, *lobes], kit.toon("skin", SKIN, SKIN_D, line=.0014, shadow=True), voxel=.0024, soften=3)
    kit.calm_light(head, 55, .5)

    skin = tree_of(head)
    jaw = kit.smooth([H(*p) for p in ((178, 1706, 634), (179, 1712, 662), (176, 1726, 692), (162, 1790, 717), (136, 1862, 736), (98, 1925, 746), (50, 1958, 750), (0, 1968, 751))], 300)
    near = KDTree(300)
    for i, p in enumerate(jaw):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()

    def jawline(x, y, z):                                 # ink along the edge of the jaw, gone before the chin
        _, i, d = near.find((abs(x), y, z))
        return max(0, d - .0010) + .0016 * max(0, i - 95) / 12

    def under_chin(x, y, z):                              # shade on the neck, down to a soft curve
        _, i, _ = near.find((abs(x), y, z))
        px, sd = abs(x) * 1830, 1677 - (y - .0267) * 1830
        low = 826 - (px / 190) ** 2 * 95 - max(0, 1868 - sd) * .10
        return min(jaw[i][2] - z, z - HZ(low), (i - 80) * T(1.5))
    kit.attribute(head, "shadow", under_chin)
    kit.attribute(head, "line", jawline)
    add(head, ["head", "neck", "chest"], .012)
    g = head.vertex_groups.new(name="ink")                # no ink in the folds beside the nose
    for v in head.data.vertices:
        away = math.hypot((abs(v.co.x) - T(46)) / T(26), (v.co.z - HZ(545)) / T(45)) if v.co.y < HY(1900) else 9
        g.add([v.index], kit.smoothstep((away - .4) / .9), "REPLACE")

    face = kit.Face(head)
    line = kit.stroke([(T(x), HZ(z)) for x, z in ((-80, 605), (-68, 611), (-36, 611), (0, 609), (36, 611), (68, 611), (80, 605))], T(5))

    def opened(w, top, bottom):                           # starts on the same points as the closed line, so it opens
        m = len(line) // 2
        xs = [-math.cos(math.pi * i / (m - 1)) for i in range(m)]
        return ([(T(w) * x, HZ(612) + T(top) * math.sqrt(max(0, 1 - x * x))) for x in xs]
                + [(T(w) * x, HZ(612) - T(bottom) * math.sqrt(max(0, 1 - x * x))) for x in xs[::-1]])
    face.part("mouth", hexc("#3b1210"), 5, rest=line, a=opened(54, 14, 54), e=opened(68, 11, 28), o=opened(31, 18, 38))
    face.part("chin", hexc("#cf7c48"), 1, rest=kit.stroke([(-T(22), HZ(637)), (0, HZ(639)), (T(22), HZ(637))], T(7)))
    face.part("under", hexc("#c9743f"), 1, rest=[(T(x), HZ(z)) for x, z in kit.smooth([(-47, 552), (-20, 549), (0, 551), (20, 549), (47, 552), (32, 563), (0, 571), (-32, 563), (-47, 552)], 40)])
    for s, k in ((1, "L"), (-1, "R")):
        face.part("nostril." + k, hexc("#3b1a10"), 2, rest=kit.stroke([(s * T(12), HZ(556)), (s * T(22), HZ(550)), (s * T(33), HZ(555))], T(8)))
        face.part("wing." + k, kit.INK, 2, rest=kit.stroke([(s * T(46), HZ(531)), (s * T(51), HZ(546)), (s * T(40), HZ(560))], T(5)))
        face.part("hollow." + k, hexc("#d98450"), 1, side=s, rest=[(HY(y), HZ(z)) for y, z in kit.smooth([(1742, 592), (1785, 583), (1822, 600), (1852, 632), (1815, 616), (1775, 604), (1742, 592)], 28)])
    return BVHTree.FromPolygons(*join([skull, nose])), face


# (sideways, side-view depth, top edge, blue/red border, lower edge) from the middle of the front to the middle of the back
CLOTH = [(0, 1950, 355, 450, 517), (60, 1945, 357, 455, 523), (118, 1918, 363, 472, 544), (170, 1860, 374, 493, 564), (200, 1780, 388, 511, 578), (211, 1700, 412, 523, 590),
         (210, 1610, 452, 533, 598), (185, 1520, 488, 541, 598), (125, 1445, 512, 547, 588), (60, 1408, 524, 549, 576), (0, 1398, 528, 550, 571)]


def _band(skin, add):
    """The cloth: a thin shell pulled tight round the skull, lying over the hair at the back."""
    rows = 18
    half = kit.smooth(CLOTH, 90)
    way = [(x, s, a, b, c, i / 89) for i, (x, s, a, b, c) in enumerate(half)]
    loops, marks, edges = [], [], []
    for x, s, top, mid, low, t in way + [(-x, *r) for x, *r in way[-2:0:-1]]:
        out = Vector((T(x), HY(s) - HY(1690), 0)).normalized()
        over = 10 + 6 * kit.smoothstep((t - .3) / .2) + 32 * kit.smoothstep((t - .55) / .3)
        outer, inner = [], []
        for j in range(rows):
            u = j / (rows - 1)
            z = top + (low - top) * u
            axis = Vector(H(0, 1690, z))
            hit = skin.ray_cast(axis + out * .4, -out)[0]
            r = (hit - axis).dot(out) if hit else T(200)
            lump = 2.2 * math.sin(u * 11 + 5 * t) * math.sin(math.pi * u) - 3 * abs(2 * u - 1) ** 6      # soft folds, rolled edges
            outer.append((axis + out * (r + T(over + lump)), mid - z))
            inner.append((axis + out * (r - T(14)), mid - z))
        ring = outer + inner[::-1]
        loops.append([tuple(p) for p, _ in ring])
        marks += [T(m) for _, m in ring]
        edge = [T(min(j, rows - 1 - j) * (low - top) / (rows - 1)) for j in range(rows)]
        edges += edge + edge[::-1]
    n, m = len(loops), 2 * rows
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j) for i in range(n) for j in range(m)]
    band = kit.mesh("bandage", ([p for r in loops for p in r], f), kit.toon("cloth", RED, RED_D, zone=BLUE, zone_shade=BLUE_D, line=.0013))
    band.data.attributes.new("zone", "FLOAT", "POINT").data.foreach_set("value", marks)
    band.data.attributes.new("line", "FLOAT", "POINT").data.foreach_set("value", edges)
    kit.calm_light(band, 12, .25)
    add(band, ["head"], width=.004)
    g = band.vertex_groups.new(name="ink")                # its long edges are inked by `line`, the outline is for the sides only
    for i, e in enumerate(edges):
        g.add([i], kit.smoothstep(e / T(14)) if i % m < rows else 0, "REPLACE")
    red = kit.toon("knot", RED, RED_D)
    knot = [kit.ball(H(s * 13, 1392 - 3 * s, 541), (T(21), T(27), T(37)), Matrix.Rotation(s * .15, 3, "Y")) for s in (1, -1)]
    def ribbon(rows, look):                               # flat strip with a cut end
        c = [Vector(H(*p[:3])) for p in rows]
        out = []
        for i, p in enumerate(c):
            u = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).cross(Vector(look)).normalized() * T(rows[i][3])
            w = Vector(look).normalized() * T(4)
            out.append([tuple(q) for q in (p + u + w, p - u + w, p - u - w, p + u - w)])
        return kit.rings(out)
    tails = [ribbon(((-4, 1380, 556, 10), (-24, 1362, 600, 19), (-46, 1340, 650, 26), (-66, 1318, 702, 31)), (-.8, 1, .3)),
             ribbon(((4, 1380, 556, 10), (22, 1372, 602, 19), (38, 1362, 656, 26), (50, 1350, 716, 31)), (.8, 1, .1))]
    add(kit.mesh("tails", join(tails), red, False), ["head"], width=.0035)
    add(kit.mesh("knot", join(knot), red), ["head"], width=.0035)
    return band


def _hair(add, band):
    """Dark inner volume under flat, tapered locks. They fall away from the parting like shingles and hook outward at the tip."""
    upper = kit.stack(hslices([(178, 40, 1790, 1690), (190, 95, 1835, 1620), (220, 145, 1866, 1550), (260, 180, 1872, 1490), (290, 196, 1862, 1462), (330, 207, 1828, 1440), (390, 212, 1775, 1428),
                               (440, 212, 1705, 1425), (480, 208, 1640, 1428), (520, 190, 1580, 1432)]), power=2.2)
    lower = kit.stack(hslices([(560, 175, 1600, 1432), (600, 200, 1622, 1418), (660, 208, 1618, 1412), (710, 200, 1596, 1420), (750, 180, 1570, 1440), (785, 140, 1540, 1470)]), power=2.2)
    core = kit.blob("hair.core", [upper, lower], kit.toon("hair.dark", HAIR_D, hexc("#2c1309")), voxel=.005, soften=4)
    add(core, ["head"], width=.004)
    hollow = kit.mesh("hair.hollow", kit.ball(H(0, 1880, 226), (T(62), T(56), T(46))), kit.toon("hair.hollow", hexc("#3a190b"), hexc("#2c1309")))      # the dark inside of the front roll
    hollow.visible_shadow = False
    add(hollow, ["head"], width=.002)
    tree, cloth = tree_of(core), tree_of(band)
    curls, marks, shade, thin = [], [], [], []

    def curl(points, faces, size, flat=.3, start=.35, belly=.42, dark=False):
        """One flat lock along `points`, widest at `belly`, ending in a sharp tip. faces: where its broad side looks, along the way."""
        n, m = 44, 16
        c = [Vector(p) for p in kit.smooth(points, n)]
        looks = [Vector(p) for p in kit.smooth(faces, n)]
        rows = []
        for i, p in enumerate(c):
            t = i / (n - 1)
            way = (c[min(i + 1, n - 1)] - c[max(i - 1, 0)]).normalized()
            u = way.cross(looks[i]).normalized()
            w = u.cross(way)
            full = start + (1 - start) * kit.smoothstep(t / belly) if t < belly else (1 - ((t - belly) / (1 - belly)) ** 1.15)
            r = T(size) * full + T(.3)
            rows.append([tuple(p + u * r * math.cos(a) + w * r * flat * math.sin(a)) for a in [2 * math.pi * k / m for k in range(m)]])
            fade = max(0, .25 - t, t - .72) * .05           # one drawn strand along the lock
            for k in range(m):
                a = 2 * math.pi * k / m
                d = (math.cos(a) + .25) * r
                marks.append(d + math.copysign(fade, d) if math.sin(a) > 0 else 1)
                shade.append(max(-math.cos(a) - .62 + .5 * max(0, t - .5), .16 - t) if math.sin(a) > -.01 and not dark else 1)     # dark along one edge and at the root
                thin.append(min(1, .25 + .75 * full))
        curls.append(kit.rings(rows))

    def lock(mid, pole, tip, size, turn, reach, lift=20, stand=.75, hook=165, bow=0.0, over=True):
        """A lock on the volume: from near `pole` over the surface to `tip`, then a hook out of it. turn: 1 / -1, the side it hooks to."""
        mid, a, b = Vector(mid), Vector(pole) - Vector(mid), Vector(tip) - Vector(mid)
        a.normalize(); b.normalize()
        axis, angle = a.cross(b).normalized(), a.angle(b)
        first = max(.05, angle - reach)

        def at(ang, rise, slip=0.0):
            d = Quaternion(axis, ang) @ a
            d = (d + axis * slip).normalized()
            hit = tree.ray_cast(mid + d, -d)
            wrap = over and cloth.ray_cast(mid + d, -d)[0]   # the big locks hang over the cloth, never through it
            r = max((hit[0] - mid).length, (wrap - mid).length if wrap else 0)
            return mid + d * (r + T(rise)), (d + hit[1]).normalized()
        pts, looks = [], []
        for i in range(6):
            t = i / 5
            p, normal = at(first + (angle - first) * t, -6 + (lift + 6) * t ** .8, turn * bow * math.sin(math.pi * t))
            pts.append(p); looks.append(normal)
        d = (pts[-1] - pts[-2]).normalized()
        n = (normal - normal.dot(d) * d).normalized()
        side = d.cross(n) * turn
        c = (n * stand + side).normalized()                  # partly out, partly sideways: a hook from the front and from the side alike
        look = (n - side * stand).normalized()
        p, r = pts[-1], T(size) * 1.45
        steps = 9
        for i in range(1, steps + 1):
            k = math.radians(hook) * (i - .5) / steps
            p = p + (d * math.cos(k) + c * math.sin(k)) * r * (1.25 - .65 * i / steps) * math.radians(hook) / steps
            pts.append(p); looks.append(looks[5].lerp(look, min(1, i / 4)))
        curl([tuple(p) for p in pts], [tuple(q) for q in looks], size, belly=.4)

    def spot(mid, x, s, z):                                 # the place on the volume next to a point of the sheets
        d = (Vector(H(x, s, z)) - Vector(mid)).normalized()
        return tree.ray_cast(Vector(mid) + d, -d)[0]

    # Tips of the locks: (sideways, depth, height, size, side it hooks to, how far it rolls).
    # Nape: a few clear locks below the cloth, flowing back and down.
    mid = Vector(H(0, 1520, 640))
    for x, s, z, size, stand in ((58, 1430, 772, 34, .5), (118, 1468, 782, 34, .4), (156, 1516, 772, 34, .3), (0, 1424, 735, 36, .5), (92, 1426, 700, 38, .4),
                                 (168, 1462, 712, 38, .3), (200, 1525, 712, 38, .5), (204, 1580, 716, 32, .6),
                                 (40, 1424, 655, 32, .5), (130, 1436, 648, 36, .3), (196, 1494, 652, 36, .3), (208, 1566, 652, 34, .6)):
        for k in (1, -1) if x else (1,):
            lock(mid, mid + Vector((k * x / 1830 * .3, -.05 * (x > 100), .1)), spot(mid, k * x, s + 5 * k, z + 6 * k), size, -k, .75, 16, stand, 165 + 8 * k, .12, False)
    # The big volume, from its lower edge up to the parting. Behind the temples the broad side looks half back, half sideways.
    mid, pole = Vector(H(0, 1660, 400)), Vector(H(34, 1840, 170))
    behind = [(k * x, s + 6 * k, z + 8 * k, size, -k, 170) for k in (1, -1) for x, s, z, size in
              ((165, 1466, 498, 34), (208, 1548, 462, 36), (188, 1492, 415, 40), (206, 1556, 362, 42), (152, 1482, 322, 46))]
    tips = [
            (-89, 1436, 469, 33, 1, 171), (97, 1437, 469, 39, -1, 185), (32, 1427, 426, 33, -1, 190), (-57, 1433, 387, 29, 1, 155), (95, 1443, 390, 22, -1, 161),
            (8, 1433, 359, 38, -1, 164), (189, 1583, 480, 33, -1, 178), (-211, 1587, 395, 28, 1, 177), (75, 1456, 318, 28, -1, 156), (-90, 1470, 304, 29, -1, 171),
            (-190, 1629, 443, 26, 1, 154), (-6, 1469, 282, 37, -1, 156), (195, 1632, 435, 33, -1, 161), (-201, 1661, 393, 41, 1, 159), (-158, 1678, 430, 39, 1, 188),
            (211, 1613, 381, 42, -1, 157), (-88, 1523, 251, 51, 1, 168), (93, 1512, 261, 45, -1, 154), (146, 1672, 440, 33, -1, 190), (-193, 1639, 285, 30, 1, 186),
            (-138, 1579, 245, 51, 1, 176), (205, 1666, 351, 32, -1, 172), (45, 1553, 222, 31, -1, 189), (-188, 1728, 320, 48, 1, 166), (-72, 1614, 201, 51, 1, 160),
            (-157, 1703, 232, 45, 1, 192), (123, 1622, 219, 45, -1, 158), (188, 1688, 274, 31, -1, 159), (8, 1613, 193, 38, -1, 161), (-163, 1771, 261, 31, 1, 183),
            (121, 1694, 204, 38, -1, 169), (-91, 1741, 189, 45, 1, 192), (154, 1773, 246, 51, -1, 194), (20, 1685, 180, 51, -1, 160), (90, 1762, 190, 45, -1, 183),
            (15, 1761, 178, 38, -1, 152)]
    for x, s, z, size, turn, hook in sorted(tips + behind, key=lambda q: -(spot(mid, *q[:3]) - pole).length):
        stand = .3 if abs(x) >= 100 and s < 1570 else .45 if z < 260 and s > 1700 else 1
        lock(mid, pole, spot(mid, x, s, z), size, turn, .62, 34 if s > 1560 and z > 380 else 24, stand, hook, .14)
    # Two loose hooks on the crown.
    curl([H(*p) for p in ((-40, 1770, 215), (-84, 1760, 206), (-126, 1740, 176), (-128, 1710, 136), (-104, 1686, 112), (-66, 1670, 106))], [(-1, -1, .2)] * 6, 32)
    curl([H(*p) for p in ((6, 1850, 205), (54, 1850, 190), (84, 1836, 152), (76, 1808, 112), (46, 1780, 90), (4, 1756, 88))], [(-.6, -1, .3), (-1, -1, .1), (-1, -1, 0)], 32)
    # The two arches over the forehead, parted a little to his left: they rise from the parting, roll forward and over and end in a point.
    # Two thin strands lie in shade in the hollow of the bigger one.
    AHEAD = (0, -1, .15)
    for pts, looks, size, belly in (
            (((50, 1866, 290), (78, 1926, 248), (62, 1952, 196), (4, 1930, 168), (-58, 1872, 184), (-108, 1822, 238), (-136, 1830, 304), (-168, 1812, 346), (-210, 1772, 346), (-232, 1736, 306)), (AHEAD, (-.2, -1, .6), (-1, -1, .5), (-1, -.7, 0)), 46, .66),
            (((52, 1866, 290), (84, 1914, 246), (126, 1886, 218), (170, 1836, 242), (196, 1800, 300), (226, 1772, 334), (262, 1750, 322), (264, 1736, 284)), (AHEAD, (.4, -1, .6), (1, -1, .3), (1, -.7, 0)), 47, .45),
            (((42, 1880, 294), (44, 1916, 262), (8, 1926, 230), (-40, 1916, 236), (-76, 1898, 268), (-92, 1884, 304)), (AHEAD, (0, -1, .4), (-.3, -1, 0)), 19, .45),
            (((36, 1886, 296), (26, 1914, 274), (-8, 1920, 256), (-42, 1912, 266), (-64, 1902, 296)), (AHEAD, (0, -1, .4), (-.3, -1, 0)), 14, .45)):
        curl([H(*p) for p in pts], looks, size, start=.3, belly=belly, flat=.4, dark=size < 20)

    locks = kit.mesh("hair", join(curls), kit.toon("hair", HAIR, hexc("#5d2b12"), line=.0007, shadow=True))
    for name, values in (("line", marks), ("shadow", shade)):
        locks.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values)
    locks.visible_shadow = False                          # curls shading each other would only make noise
    add(locks, ["head"], width=.0034)
    g = locks.vertex_groups.new(name="ink")
    for i, w in enumerate(thin):
        g.add([i], w, "REPLACE")


# ---------- clothes ----------

def _shirt(h, add, TRUNK):
    torso = kit.stack(slices([(604, 0, 153, 1133, 876), (585, 0, 153, 1136, 877), (560, 0, 148, 1143, 882), (510, 0, 146, 1151, 886), (460, 0, 139, 1146, 892), (400, 0, 134, 1125, 888), (350, 0, 132, 1106, 884),
                              (305, 0, 132, 1086, 889), (278, 0, 134, 1062, 903), (264, 0, 126, 1052, 904), (250, 0, 104, 1022, 916), (239, 0, 72, 990, 940)]), power=2.3)
    parts, bones = [torso], ["hips", "spine", "chest", "arm.L", "arm.R"]
    blue = kit.toon("shirt", BLUE, BLUE_D, line=.0012)
    for s, k in ((1, "L"), (-1, "R")):
        parts.append(kit.tube(path([(98, 966, 288, 26, 46), (130, 966, 303, 38, 55), (156, 967, 332, 45, 60), (182, 968, 372, 48, 61), (190, 968, 386, 48, 61)], s)))
        hem = kit.tube(path([(181, 968, 370, 47, 60), (184, 968, 376, 50, 63), (195, 968, 396, 51, 64), (198, 968, 401, 48, 61)], s))
        add(kit.mesh("sleeve." + k, hem, kit.toon("sleeve", BLUE, BLUE_D)), ["arm." + k])
    shirt = kit.blob("shirt", parts, blue, voxel=.006, soften=5)
    kit.calm_light(shirt, 110, .1)
    kit.attribute(shirt, "line", lambda x, y, z: z - Z(586) if abs(x) < S(165) else 1)
    add(shirt, bones, .02, thick=TRUNK)

    # Collar: a round knitted band that hides where the neck goes in.
    loops = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        f = (1 + math.cos(a)) / 2                          # 1 at the throat, 0 at the nape
        high = 798 + 46 * f ** 1.3
        loop = []
        for out, down in ((3, 4), (7, 0), (13, 2), (22, 24), (30, 44), (27, 50), (4, 42)):
            loop.append((T(203 + out) * math.sin(a), HY(1676) - T(192 + out + 6 * f) * math.cos(a), HZ(high + down)))
        loops.append(loop)
    m = len(loops[0])
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) % 72 * m + (j + 1) % m, (i + 1) % 72 * m + j) for i in range(72) for j in range(m)]
    collar = kit.mesh("collar", ([p for r in loops for p in r], f), kit.toon("collar", BLUE, BLUE_D))
    kit.calm_light(collar, 6, .2)
    add(collar, ["chest"], width=.0035)

    # The white W: four slanted bars laid on the chest.
    on = kit.Face(shirt)
    v, f = [], []
    for s in (1, -1):
        for (a, b), (c, d) in (((-88, -48), (-53, -17)), ((-17, 17), (-50, -17))):
            base = len(v)
            for i in range(25):
                for j in range(9):
                    t, u = i / 24, j / 8
                    x = (a + (b - a) * u) * (1 - t) + (c + (d - c) * u) * t
                    v.append(on._lay([(s * S(x), Z(305 + 123 * t))] * 2, 1, n=1)[0])
            f += [(base + i * 9 + j, base + i * 9 + j + 1, base + i * 9 + j + 10, base + i * 9 + j + 9) for i in range(24) for j in range(8)]
    w = kit.mesh("W", (v, f), kit.flat("W", hexc("#ece8e4")))
    w.visible_shadow = False
    h.skin(w, bones, .02, TRUNK)
    for s, k in ((1, "L"), (-1, "R")):
        for i, pts in enumerate(([(118, 345), (108, 372), (100, 408)], [(128, 468), (105, 500), (92, 530)], [(120, 552), (70, 566), (10, 548)] if s > 0 else [(135, 575), (95, 560), (40, 566)])):
            p = on.part(f"fold{i}" + k, BLUE_D, 1, rest=kit.stroke([(s * S(x), Z(y)) for x, y in pts], S(9), blunt=1))
            h.skin(p, bones, .02, TRUNK)


def _legs(h, add):
    pants = [kit.stack(slices([(742, 0, 40, 1050, 940), (715, 0, 110, 1095, 902), (680, 0, 148, 1108, 894), (640, 0, 150, 1118, 880), (610, 0, 147, 1124, 879), (585, 0, 140, 1124, 882)]), power=2.4)]
    for s in (1, -1):
        pants.append([(s * x, y, z) for x, y, z in (kit.stack(slices([(872, 101, 84, 1085, 908), (860, 101, 85, 1086, 907), (800, 95, 84, 1092, 903), (740, 87, 84, 1101, 901), (690, 80, 78, 1104, 900), (650, 76, 68, 1100, 900)]), power=2.5)[0])])
        pants[-1] = (pants[-1], kit.rings([[(0, 0, 0)] * 48] * 48)[1])
    shorts = kit.blob("shorts", pants, kit.toon("shorts", SHORTS, SHORTS_D, line=.0011), voxel=.0065, soften=4)
    kit.calm_light(shorts, 90)
    kit.attribute(shorts, "line", lambda x, y, z: z - Z(853))
    bones = ["hips", "thigh.L", "thigh.R"]
    thick = {"hips": .10}
    add(shorts, bones, .03, thick=thick)
    tree = tree_of(shorts)
    cloth = kit.toon("pocket", SHORTS, SHORTS_D)

    def pad(s, y0, y1, z0, z1, deep):                      # a flat piece of cloth on the outside of the thigh
        outer, inner, n = [], [], 9
        for i in range(n):
            for j in range(n):
                y, z = y0 + (y1 - y0) * i / (n - 1), z0 + (z1 - z0) * j / (n - 1)
                hit = tree.ray_cast(Vector((s * 5, Y(y), Z(z))), Vector((-s, 0, 0)))[0]
                x = hit.x if hit else s * S(150)
                outer.append((x + s * S(deep), Y(y), Z(z)))
                inner.append((x + s * S(3), Y(y), Z(z)))
        q = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
        m = n * n
        rim = [i for i in range(n)] + [i * n + n - 1 for i in range(1, n)] + [m - 1 - i for i in range(1, n)] + [i * n for i in range(n - 2, 0, -1)]
        f = q + [tuple(i + m for i in c[::-1]) for c in q] + [(a, b, b + m, a + m) for a, b in zip(rim, rim[1:] + rim[:1])]
        return kit.mesh("pocket", (outer + inner, f), cloth, False)
    for s, k in ((1, "L"), (-1, "R")):
        add(pad(s, 949, 1064, 730, 821, 9), bones, .03, .003, thick)
        add(pad(s, 945, 1068, 690, 738, 13), bones, .03, .003, thick)
        leg = kit.tube(path([(98, 990, 800, 50, 54), (102, 986, 860, 53, 57), (106, 981, 900, 53, 56), (109, 980, 940, 45, 49), (111, 980, 975, 36, 40), (112, 980, 1000, 29, 32)], s))
        add(kit.mesh("leg." + k, leg, kit.toon("leg", SKIN, SKIN_D)), ["thigh." + k, "shin." + k], .02)
        boot = kit.toon("boot", BOOT, BOOT_D)
        shaft = kit.stack([(z, s * x, rx, a, b) for z, x, rx, a, b in slices([(1075, 114, 40, 1022, 934), (1045, 113, 38, 1026, 938), (1010, 113, 40, 1025, 938), (985, 113, 45, 1030, 934), (969, 113, 47, 1033, 931)])], n=30)
        foot = kit.blob("boot." + k, [shaft, kit.tube(path([(114, 962, 1078, 36, 34), (118, 1000, 1076, 40, 36), (126, 1050, 1087, 50, 27), (131, 1078, 1092, 50, 24), (134, 1096, 1096, 44, 19)], s))], boot, voxel=.005, soften=3)
        for v in foot.data.vertices:
            v.co.z = max(v.co.z, S(8))
        kit.calm_light(foot, 10)
        add(foot, ["foot." + k, "shin." + k], .02)
        edge = [(s * S(x), Y(d)) for x, d in kit.smooth([(114, 926), (140, 932), (152, 965), (158, 1010), (177, 1055), (182, 1090), (164, 1116), (132, 1124), (100, 1114), (84, 1085), (82, 1045), (80, 1000), (78, 960), (90, 932), (114, 926)], 60)[:-1]]
        sole = [[(x, y, z) for x, y in edge] for z in (0, S(9), S(19))]
        add(kit.mesh("sole." + k, kit.rings(sole), kit.toon("sole", hexc("#262221"), hexc("#141213"))), ["foot." + k], width=.0035)


# ---------- arms, hands, fan ----------

def _palm(h, k):
    """Hand space in body px: (along the hand, toward the thumb, into the palm) from the wrist, to the world."""
    s = 1 if k == "L" else -1
    a, b = (Vector(p) for p in h.joints["hand." + k][:2])
    w = (b - a).normalized()
    d = Vector((0, 1, 0))
    d = (d - d.dot(w) * w).normalized()
    m = d.cross(w) * s
    if m.x * s > 0:
        m = -m
    return a, w, m, d


GRIP = (47, 17)                                            # where the handle runs through the fist: along, into the palm


def _arms(h, add):
    h.open, h.fist = [], []
    for s, k in ((1, "L"), (-1, "R")):
        o, w, m, d = _palm(h, k)
        def at(a, b, c, r, q): return (*(o + w * S(a) + m * S(b) + d * S(c)), S(r), S(q))
        skin = kit.toon("skin.arm", SKIN, SKIN_D)
        arm = [kit.tube(path([(160, 966, 330, 38, 42), (188, 967, 380, 41, 46), (212, 968, 422, 40, 44), (232, 970, 450, 39, 42), (258, 975, 488, 32, 35), (280, 980, 519, 25, 26)], s) + [at(6, 0, 0, 24, 21), at(22, 0, 0, 28, 15), at(42, 0, 0, 30, 11), at(56, 0, 0, 27, 8.6)], n=50, wide=m)]
        arm.append(kit.tube([at(6, 12, 2, 12, 12), at(20, 24, 3, 12, 11), at(32, 27, 4, 9, 9)]))
        o_ = kit.blob("arm." + k, arm, skin, voxel=.0035, soften=3)
        kit.calm_light(o_, 12)
        add(o_, ["arm." + k, "fore." + k, "hand." + k], .02, .004)
        fingers = []
        for i, (b, l, fan) in enumerate(((21, 56, .05), (7, 63, .01), (-7, 59, -.03), (-20, 47, -.08))):
            a, c, pts = 60 - abs(b) * .22, 1.0, [at(38, b, -1.5, 7.8, 8)]
            pts.append(at(a, b, c, 7.6, 7.8))
            for part, bend in ((.45, .15 + i * .06), (.32, .42 + i * .08), (.23, .65 + i * .10)):
                along = l * part * math.cos(bend)
                a, b, c = a + along * math.cos(fan), b + along * math.sin(fan), c + l * part * math.sin(bend)
                pts.append(at(a, b, c, 7.6 - part * 2, 7.6 - part * 2))
            fingers.append(kit.tube(pts, m=16, wide=m))
        fingers.append(kit.tube([at(16, 23, 3, 10.5, 10.5), at(32, 35, 5, 9.6, 9.6), at(48, 43, 9, 8.6, 8.6), at(63, 45, 14, 7, 7)], m=16))
        h.open.append((k, add(kit.mesh("fingers." + k, join(fingers), skin), ["hand." + k], width=.0028)))
        grip = []
        for b in (22, 7.5, -7, -21):                       # four fingers round the handle
            pts = [at(46, b, -2, 7.8, 7.8)]
            for deg in (-55, -10, 40, 90, 140, 185):
                t = math.radians(deg)
                pts.append(at(GRIP[0] + 14.5 * math.cos(t), b, GRIP[1] + 14.5 * math.sin(t), 7.8, 7.8))
            grip.append(kit.tube(pts, m=16, wide=m))
        grip.append(kit.tube([at(14, 23, 3, 11, 11), at(28, 34, 14, 10, 10), at(42, 31, 30, 9, 9), at(50, 16, 41, 8, 8), at(52, 4, 42, 7, 7)], m=16))
        h.fist.append((k, add(kit.mesh("fist." + k, join(grip), skin), ["hand." + k], width=.0028)))


def show_fist(h, closed, hand="R"):
    """Swap the open fingers of one hand for the closed ones; both hands start open."""
    for group, on in ((h.open, not closed), (h.fist, closed)):
        for k, o in group:
            if k == hand or not closed and group is h.fist:
                for x in (o, bpy.data.objects[o.name + ".ink"]):
                    x.hide_render = x.hide_viewport = not on


BLADE = .15                                                # hub centre to blade tip; the handle is 2.5 times that


def fan():
    """The fan alone, hub at the origin, facing -Y, handle down: (root, spinner). Keyframe spinner.rotation_euler.y."""
    u = BLADE / 472                                        # fan sheet: px from the hub centre to the tip
    P = lambda x, z: (x - 644, 512 - z)
    root, spin = bpy.data.objects.new("fan", None), bpy.data.objects.new("fan.spin", None)
    for o in (root, spin):
        bpy.context.collection.objects.link(o)
        o.empty_display_size = .03
    spin.parent = root
    left = kit.smooth([P(*p) for p in ((600, 470), (572, 440), (500, 350), (458, 260), (447, 200), (465, 130), (510, 80), (570, 50), (630, 40), (680, 43))], 40)
    right = kit.smooth([P(*p) for p in ((676, 460), (690, 415), (715, 340), (750, 270), (795, 205), (816, 160), (812, 128), (780, 90), (735, 58), (690, 44))], 40)
    n, cols = len(left), 13
    made = []
    for name, lit, dark, turn in (("green", "#86cc22", "#578c0e", 0), ("red", "#f72a2a", "#b41a1c", 120), ("blue", "#0a86f7", "#0561bd", 240)):
        q = Matrix.Rotation(math.radians(turn), 3, "Y")
        v = []
        for face in (-1, 1):
            for a, b in zip(left, right):
                for j in range(cols):
                    t = j / (cols - 1)
                    x, z = a + (b - a) * t
                    pitch = (t - .5) * 62 * min(1, z / 200) + 10 * math.sin(z / 90)
                    v.append(tuple(q @ (Vector((x, pitch + face * 5, z)) * u)))
        m = n * cols
        f = [(i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j) for i in range(n - 1) for j in range(cols - 1)]
        rim = list(range(cols)) + [i * cols + cols - 1 for i in range(1, n)] + [m - 1 - j for j in range(1, cols)] + [i * cols for i in range(n - 2, 0, -1)]
        f = f + [tuple(i + m for i in c[::-1]) for c in f] + [(a, b, b + m, a + m) for a, b in zip(rim, rim[1:] + rim[:1])]
        o = kit.mesh("blade." + name, (v, f), kit.toon("blade." + name, hexc(lit), hexc(dark)))
        made.append((o, spin, .003))

    def turned(profile, axis):                             # a body of rotation: (place along the axis, radius)
        loops = []
        for p, r in profile:
            ring = [(math.cos(a) * max(r, .4) * u, math.sin(a) * max(r, .4) * u) for a in [i * 2 * math.pi / 32 for i in range(32)]]
            loops.append([(a, p * u, b) if axis == "Y" else (a, 80 * u + b, p * u) for a, b in ring])
        return kit.rings(loops)
    brass = kit.toon("brass", hexc("#dc9430"), hexc("#8c5414"))
    made.append((kit.mesh("hub", turned([(28, 94), (24, 100), (-32, 100), (-36, 94)], "Y"), brass), spin, .0025))
    made.append((kit.mesh("cap", turned([(-30, 74), (-40, 73), (-62, 66), (-82, 50), (-95, 28), (-100, 2)], "Y"), brass), spin, .0025))
    made.append((kit.mesh("axle", turned([(85, 26), (20, 26)], "Y"), brass), root, .002))
    wood = kit.toon("wood", hexc("#8f4314"), hexc("#54240a"))
    long = 2.5 * BLADE / u
    made.append((kit.mesh("handle", turned([(38, 20), (34, 31), (-long + 4, 31), (-long, 27)], "Z"), wood), root, .0028))
    for z in (-250, -368):
        made.append((kit.mesh("ring", turned([(z + 17, 34), (z + 13, 43), (z - 13, 43), (z - 17, 34)], "Z"), kit.toon("ring", hexc("#5e2c12"), hexc("#35170a"))), root, .0025))
    for o, parent, width in made:
        o.parent = parent
        o.visible_shadow = False                          # whirling blades would throw a noisy shadow on the shirt
        kit.ink_outline(o, width)
    return root, spin


def hold(h, tilt=0.0):
    """Close his right fist round a new fan. Returns the part to spin: keyframe its rotation_euler.y."""
    root, spin = fan()
    show_fist(h, True)
    o, w, m, d = _palm(h, "R")
    up = (m * math.cos(tilt) + w * math.sin(tilt)).normalized()        # hub on the thumb side, blades facing away from the wrist
    front = (w - w.dot(up) * up).normalized()
    turn = Matrix((up.cross(front), -front, up)).transposed()
    if turn.determinant() < 0:
        turn = Matrix((-up.cross(front), -front, up)).transposed()
    middle = o + w * S(GRIP[0]) + d * S(GRIP[1])
    u = BLADE / 472
    place = middle - turn @ Vector((0, 80 * u, -BLADE * 1.75))         # he holds it a little below the middle
    bone = h.rig.data.bones["hand.R"]
    root.parent, root.parent_type, root.parent_bone = h.rig, "BONE", "hand.R"
    root.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted() @ (Matrix.Translation(place) @ turn.to_4x4())
    return spin


def carry(h, aims, amount=1.0, swing=.35):
    """Right arm bent, fan upright beside the shoulder as in the approved picture; keeps `swing` of the recorded arm move."""
    body = aims["chest"] if isinstance(aims.get("chest"), Quaternion) else Quaternion()
    o, w, m, d = _palm(h, "R")
    out = dict(aims)
    def q_of(bone):
        way = Vector(h.joints[bone][1]) - Vector(h.joints[bone][0])
        a = aims[bone]
        return a if isinstance(a, Quaternion) else way.rotation_difference(Vector(a))
    upper = Vector(h.joints["arm.R"][1]) - Vector(h.joints["arm.R"][0])
    fore = Vector(h.joints["fore.R"][1]) - Vector(h.joints["fore.R"][0])
    want = {"arm.R": (Vector((-.46, .10, -1)), upper), "fore.R": (Vector((-.42, -.86, .30)), fore)}
    for bone, (to, way) in want.items():
        rest = body @ way.rotation_difference(to)
        out[bone] = q_of(bone).slerp(rest, amount * (1 - (swing * .4 if bone == "arm.R" else 0)))
    ahead, up = Vector((-.18, -.95, .12)).normalized(), Vector((-.12, -.10, 1))
    up = (up - up.dot(ahead) * ahead).normalized()
    A = Matrix((w, m, w.cross(m))).transposed()
    B = Matrix((ahead, up, ahead.cross(up))).transposed()
    out["hand.R"] = q_of("hand.R").slerp(body @ (B @ A.transposed()).to_quaternion(), amount)
    along = (out["fore.R"] @ fore).normalized()            # the forearm rolls with the hand, or the wrist would wring thin
    a, b = ((q @ m) - (q @ m).dot(along) * along for q in (out["fore.R"], out["hand.R"]))
    roll = math.atan2(a.cross(b).dot(along), a.dot(b))
    out["fore.R"] = Quaternion(along, roll * .75) @ out["fore.R"]
    return out
