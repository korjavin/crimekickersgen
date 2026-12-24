"""Tiebi, look c: measurements read off tiebi/views/*.png (600 px = 1 m)."""
import math

import kit
from kit import hexc
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

SKIN, SHIRT, TROUSERS, NAVY, HAIR, LEATHER = map(hexc, ("#eb9a45", "#dd980f", "#48393a", "#262f63", "#231f22", "#4d3024"))


def X(p): return (p - 458) / 600          # front view, sideways
def Y(p): return (p - 200) / 600          # side view, depth
def Z(p): return (1130 - p) / 600         # both views, height
def S(p): return p / 600


def slices(rows): return [(Z(y), X(458 + cx), S(rx), Y(f), Y(b)) for y, cx, rx, f, b in rows]
def path(rows, side=1): return [(side * S(x), Y(d), Z(y), S(a), S(b)) for x, d, y, a, b in rows]


def build():
    J = {"hips": ((0, Y(195), Z(560)), (0, Y(195), Z(480)), None)}
    J["spine"] = (J["hips"][1], (0, Y(197), Z(370)), "hips")
    J["chest"] = (J["spine"][1], (0, Y(210), Z(235)), "spine")
    J["neck"] = (J["chest"][1], (0, Y(210), Z(170)), "chest")
    J["head"] = (J["neck"][1], (0, Y(210), Z(40)), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        P = lambda x, d, y: (s * S(x), Y(d), Z(y))
        J["arm." + k] = (P(92, 208, 272), P(182, 208, 398), "chest")
        J["fore." + k] = (P(182, 208, 398), P(252, 204, 505), "arm." + k)
        J["hand." + k] = (P(252, 204, 505), P(300, 200, 605), "fore." + k)
        J["thigh." + k] = (P(54, 195, 580), P(76, 197, 815), "hips")
        J["shin." + k] = (P(76, 197, 815), P(98, 216, 1072), "thigh." + k)
        J["foot." + k] = (P(98, 216, 1072), P(108, 100, 1115), "shin." + k)
    h = kit.Hero("tiebi", J)
    ink = []
    TRUNK = {"hips": .13, "spine": .13, "chest": .12}

    def add(o, bones, sharp=.022, width=.0045, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o

    # Head: skull, nose, ears and neck melted together; hair is a coloured zone with an inked edge.
    tip = Matrix.Rotation(math.radians(-10), 3, "Y") @ Matrix.Rotation(math.radians(-18), 3, "X")
    base = Vector((0, Y(214), Z(95)))
    # Skull by contours. Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, jaw edge, behind the ear, nape, back.
    skull = kit.contours([(Z(z), [(S(x), Y(y)) for x, y in pts]) for z, pts in (
        (187.5, [(0, 143), (9, 143), (14, 145), (17, 152), (18, 162), (17, 170), (12, 174), (6, 176), (0, 177)]),
        (184, [(0, 139), (11, 139), (18, 142), (22.5, 152), (25, 168), (25, 181), (20, 187), (10, 190), (0, 192)]),
        (175, [(0, 138.5), (11, 139), (19.5, 144), (27, 157), (32.5, 179), (36.5, 198), (30, 207), (16, 213), (0, 217)]),
        (165, [(0, 141), (11, 142), (21, 148), (30, 161), (37.5, 184), (42.5, 209), (37, 222), (20, 232), (0, 238)]),
        (155, [(0, 138.5), (12, 140.5), (22, 148), (32.5, 162), (40, 184), (44.5, 210), (40, 228), (24, 244), (0, 250)]),
        (143, [(0, 141), (13, 143), (25, 149), (36.5, 161), (43, 184), (46, 209), (43, 232), (28, 254), (0, 262)]),
        (127, [(0, 146), (14, 147), (29, 150), (42.5, 160), (46.5, 182), (47, 206), (45, 235), (32, 264), (0, 273)]),
        (108, [(0, 150), (14, 153.5), (29, 158.5), (41, 165), (45, 181), (46.5, 206), (46, 235), (33, 268), (0, 280)]),
        (88, [(0, 146), (14, 146.5), (29, 149.5), (41, 159), (46, 180), (47.5, 206), (47, 235), (34, 270), (0, 281)]),
        (60, [(0, 150), (14, 151), (27, 157), (37, 169), (44, 186), (48, 206), (47, 232), (34, 268), (0, 281)]),
        (44, [(0, 175), (8, 176), (16, 179), (22, 186), (26, 195), (27, 208), (24, 225), (16, 240), (0, 248)]))])
    # Straight ridge from between the eyes to a firm tip, then a short flat underside.
    nose = kit.stack(slices([(142, 0, 7, 142, 165), (139, 0, 10, 137.5, 165), (135, 0, 11.5, 131.5, 165), (131, 0, 11, 129.5, 165), (126, 0, 9.5, 132.8, 165), (117, 0, 7.5, 139.5, 165), (108, 0, 6.5, 146.2, 165), (101, 0, 6, 151, 165)]), power=1.7)
    eyes = [kit.ball((s * S(22.5), Y(167.5), Z(108)), (S(14), S(19.5), S(11)), Matrix.Rotation(s * .3, 3, "Z")) for s in (1, -1)]   # real eyeballs under the lids
    neck = kit.stack(slices([(232, 0, 40, 176, 262), (205, 0, 36, 174, 250), (170, 0, 36, 184, 248), (140, 0, 30, 198, 240)]))
    ears = [kit.ball((s * S(53), Y(221), Z(136)), (S(6.5), S(14), S(20)), Matrix.Rotation(s * -.35, 3, "Z") @ Matrix.Rotation(s * .12, 3, "Y")) for s in (1, -1)]
    locks = [kit.ball((s * S(45), Y(216), Z(92)), (S(8), S(36), S(34))) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, *eyes, neck, *ears, *locks], kit.toon("skin", SKIN, hexc("#a85a2a"), zone=HAIR, line=.0016, shadow=True), voxel=.0022, soften=3)

    for v in head.data.vertices:                         # nothing of the skull may poke through the beret
        p = tip.transposed() @ (v.co - base)
        if p.z > S(1):
            k = 1 - .10 * kit.smoothstep((p.z - S(1)) / S(5))
            v.co = base + tip @ Vector((p.x * k, p.y * k, min(p.z, S(9))))
    kit.calm_light(head, 55, .5)

    def hair(x, y, z):
        py, pz = y * 600 + 200, 1130 - z * 600           # back to picture pixels, seen from the side
        edge = [(20, 176), (80, 178), (94, 186), (106, 192), (128, 195), (131, 197), (133, 208), (134, 236), (152, 236), (170, 241), (178, 252), (240, 330)]
        for (a, fa), (b, fb) in zip(edge, edge[1:]):
            if a <= pz <= b:
                d = py - (fa + (fb - fa) * (pz - a) / (b - a))
                break
        else:
            d = -50
        if abs(x) > S(49):                               # ears stay skin
            d = min(d, 15 * (math.hypot((py - 220) / 15, (pz - 136) / 21) - 1))
        return d / 600
    kit.attribute(head, "zone", hair)
    jaw = [Vector((S(x), Y(y), Z(z))) for x, y, z in ((45, 211, 153), (43, 210, 164), (37, 201, 174.5), (30, 191, 180.5), (24, 179, 185), (17, 163, 188))]
    skin = kit.BVHTree.FromPolygons([v.co for v in head.data.vertices], [p.vertices for p in head.data.polygons])
    near_n = 300
    near = KDTree(near_n)
    for i, p in enumerate(kit.smooth(jaw, near_n)):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()
    def jawline(x, y, z):                                # ink along the edge of the jaw, thinning toward the chin
        _, i, d = near.find((abs(x), y, z))
        return max(0, d - .0009) + .0007 * i / near_n
    def under_chin(x, y, z):                             # the neck, down to a soft curve
        _, i, d = near.find((abs(x), y, z))
        edge = jaw_z[i]
        low = 214 - (x * 600 / 36) ** 2 * 16 - max(0, y * 600 + 200 - 185) * .55
        return min(edge - z, z - Z(low)) if i > 25 else -1
    jaw_z = [p[2] for p in kit.smooth(jaw, near_n)]
    kit.attribute(head, "shadow", under_chin)
    kit.attribute(head, "line", jawline)
    add(head, ["head", "neck", "chest"], .012)
    g = head.vertex_groups.new(name="ink")               # no ink in the folds beside the nose and round the eyes
    for v in head.data.vertices:
        away = math.hypot((abs(v.co.x) - S(14)) / S(12), (v.co.z - Z(114)) / S(34)) if v.co.y < Y(175) else 9
        away = min(away, .4 + max(0, math.hypot(abs(v.co.x) - S(26), v.co.z - Z(108)) - S(17)) / S(8)) if v.co.y < Y(180) else away
        g.add([v.index], kit.smoothstep((away - .4) / .9), "REPLACE")

    # Beret: a band round the head, and a soft crown that hangs over it to his right and back.
    def hoop(z, rx, ry, dx=0, dy=0, droop=0):
        ring = []
        for a in [i * math.pi / 36 for i in range(72)]:
            x, y = (r * math.copysign(abs(c) ** .78, c) for r, c in ((rx, math.cos(a)), (ry, math.sin(a))))
            ring.append(base + tip @ Vector((S(x + dx), S(y + dy), S(z - droop * max(0, y * .55 - x * .83)))))
        return ring
    beret = kit.toon("navy", NAVY, hexc("#12173a"))
    band = [hoop(*r) for r in kit.smooth([(-1, 46, 67), (1, 51, 71), (8, 52.5, 73), (19, 51, 72), (21, 46, 67)], 20)]
    crown = [hoop(*r) for r in kit.smooth([(18, 44, 64, 0, 0, 0), (17, 53, 72, -1, 1, .05), (20, 63, 77, -9, 5, .20), (27, 70, 81, -15, 8, .24), (37, 69, 78, -16, 8, .20),
                                           (46, 60, 68, -14, 6, .14), (55, 40, 46, -12, 4, .08), (59, 18, 20, -11, 3, .03), (60, 2, 2, -11, 3, 0)], 50)]
    add(kit.mesh("band", kit.rings(band), kit.toon("band", hexc("#1b2350"), hexc("#0e122e"))), ["head"], width=.0035)
    add(kit.mesh("beret", kit.rings(crown), beret), ["head"])
    add(kit.mesh("nub", kit.ball(base + tip @ Vector((S(-26), S(12), S(62))), (S(9), S(9), S(8))), beret), ["head"])

    # Shirt: torso, sleeves and rolled cuffs melted together. Zone is the open neck; line is the button strip.
    torso = kit.stack(slices([(478, 0, 90, 119, 254), (460, 0, 93, 113, 260), (430, 0, 92, 115, 264), (374, 0, 98, 114, 270), (330, 0, 101, 117, 276), (290, 0, 99, 131, 281),
                              (262, 0, 88, 146, 281), (242, 0, 62, 160, 274), (226, 0, 42, 172, 262)]), power=2.4)
    parts = [torso]
    for s in (1, -1):
        parts.append(kit.tube(path([(66, 210, 262, 34, 44), (97, 209, 283, 38, 45), (128, 208, 324, 34, 39), (152, 208, 357, 33, 36), (160, 208, 368, 33, 35)], s)))
        cuff = kit.mesh("cuff", kit.tube(path([(147, 208, 350, 34, 37), (150, 208, 354, 37, 40), (161, 208, 370, 37, 40), (164, 208, 374, 34, 37)], s)), kit.toon("cuff", SHIRT, hexc("#93580c")))
        add(cuff, ["arm." + ("L" if s > 0 else "R")])
    shirt = kit.blob("shirt", parts, kit.toon("shirt", SHIRT, hexc("#93580c"), zone=SKIN, line=.0014, zone_shade=hexc("#a85a2a")), voxel=.006, soften=5)

    kit.calm_light(shirt, 25)

    def neckline(x, y, z):
        pz = 1130 - z * 600
        return min((262 - pz) * .62 - abs(x) * 600, (185 - (y * 600 + 200))) / 600
    def strip(x, y, z):
        pz, d = 1130 - z * 600, abs(x * 600) - 9
        off = max(0, 262 - pz, y * 600 + 10)
        return (d + math.copysign(off, d or 1)) / 600
    kit.attribute(shirt, "zone", neckline)
    kit.attribute(shirt, "line", strip)
    add(shirt, ["hips", "spine", "chest", "arm.L", "arm.R", "fore.L", "fore.R"], .02, thick=TRUNK)
    tree = kit.Face(shirt)
    for i, y in enumerate((274, 320, 370, 420, 457)):
        for r, c, l in ((4.2, kit.INK, 1), (3.0, hexc("#b97c0c"), 2)):
            b = tree.part(f"button{i}{l}", c, l, rest=kit.oval(0, Z(y), S(r), S(r), 14))
            h.skin(b, ["hips", "spine", "chest"], .02)

    # Collar: a folded band, open at the front, with longer points there.
    loops = []
    for i in range(49):
        a = math.radians(24 + 312 * i / 48)
        front = max(0, math.cos(a)) ** 1.5
        row = []
        for out, down in ((1, 24), (2, 0), (7, -3), (12, 2), (18 + 9 * front, 22 + 24 * front)):
            r = 1 + out / 38
            b = a + math.copysign(.011 * max(0, down) * front, math.pi - a)       # points swing outward
            row.append((S(37 * r) * math.sin(b), Y(214) - S(41 * r) * math.cos(b), Z(203 + 8 * front + down)))
        loops.append(row)
    n = len(loops[0])
    v = [p for r in loops for p in r]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(48) for j in range(n - 1)]
    collar = kit.mesh("collar", (v, f), kit.toon("collar", SHIRT, hexc("#93580c")))
    t = collar.modifiers.new("thick", "SOLIDIFY")
    t.thickness, t.offset = .006, 0
    kit.bake(collar)
    add(collar, ["chest", "neck"], .05)

    # Trousers, belt, shoes.
    legs = [kit.stack(slices([(655, 0, 30, 150, 238), (630, 0, 80, 130, 258), (585, 0, 111, 119, 268), (550, 0, 106, 118, 268), (515, 0, 93, 120, 262), (488, 0, 88, 120, 252)]), power=2.4)]
    for s in (1, -1):
        legs.append(kit.tube(path([(55, 193, 590, 52, 70), (60, 191, 640, 53, 66), (73, 194, 750, 46, 56), (82, 205, 830, 43, 52), (92, 213, 920, 41, 50), (97, 214, 1000, 38, 46), (99, 212, 1050, 40, 48)], s)))
    pants = kit.blob("trousers", legs, kit.toon("trousers", TROUSERS, hexc("#261c21")), voxel=.007, soften=4)
    kit.calm_light(pants, 25)
    add(pants, ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"], .025)
    belt = kit.stack(slices([(497, 0, 93, 115, 257), (495, 0, 94, 114, 258), (481, 0, 94, 114, 258), (479, 0, 93, 115, 257)]), n=8, power=2.4)
    add(kit.mesh("belt", belt, kit.toon("leather", LEATHER)), ["hips"], width=.003)
    for size, c, d in ((13, "#8d8b88", 110), (9, "#4d3024", 109)):
        box = kit.stack([(Z(488 + size * .72), 0, S(size), Y(d), Y(d + 6)), (Z(488 - size * .72), 0, S(size), Y(d), Y(d + 6))], n=2, power=9)
        add(kit.mesh("buckle", box, kit.toon("buckle", hexc(c))), ["hips"], width=.002)
    for s, k in ((1, "L"), (-1, "R")):
        shoe = kit.blob("shoe." + k, [
            kit.tube(path([(99, 235, 1104, 30, 24), (102, 190, 1100, 30, 28), (106, 135, 1108, 35, 20), (109, 105, 1112, 33, 16)], s)),
            kit.tube(path([(98, 214, 1092, 30, 36), (98, 214, 1062, 28, 34)], s))], kit.toon("shoe", LEATHER), voxel=.005, soften=3)
        for vert in shoe.data.vertices:
            vert.co.z = max(vert.co.z, 0)
        add(shoe, ["foot." + k])

    # Bare forearms and hands. Every finger is its own piece, so that ink runs between them.
    for s, k in ((1, "L"), (-1, "R")):
        skin = kit.toon("skin.arm", SKIN, hexc("#a85a2a"))
        arm = [kit.tube(path([(146, 208, 348, 25, 27), (170, 208, 382, 26, 27), (184, 209, 402, 25, 27), (204, 207, 430, 24, 24), (232, 205, 474, 17, 17), (250, 204, 502, 14, 12.5), (259, 204, 520, 17, 11.5), (270, 204, 541, 20.5, 10.5), (276, 205, 553, 20.5, 9.5)], s), n=44),
               kit.tube(path([(252, 206, 512, 9, 9), (249, 207, 527, 9, 9), (253, 207, 541, 7, 7)], s))]
        add(kit.blob("arm." + k, arm, skin, voxel=.003, soften=3), ["arm." + k, "fore." + k, "hand." + k], .016, .0035)
        for i, (dx, l, fan) in enumerate(((-15.5, 41, -.10), (-5.2, 47, -.02), (5.2, 44, .05), (14.8, 35, .14))):
            x, y, d = 275 + dx * .92 - 4, 551 - dx * .39 - 9, 204.5
            pts, way = [(x, d, y, 5.6, 5.8), (x + 4, d, y + 9, 5.6, 5.8)], .40 + fan
            x, y = x + 4, y + 9
            for part, bend in ((.45, .20 + i * .07), (.32, .55 + i * .10), (.23, .85 + i * .12)):
                along = l * part * math.cos(bend)
                x, y, d = x + along * math.sin(way), y + along * math.cos(way), d + l * part * math.sin(bend)
                pts.append((x, d, y, 5.6 - part * 1.2, 5.6 - part * 1.2))
            add(kit.mesh(f"finger{i}." + k, kit.tube(path(pts, s), m=16), skin), ["hand." + k], width=.0028)
        add(kit.mesh("thumb." + k, kit.tube(path([(250, 206, 514, 8, 8), (244, 207, 530, 7.4, 7.4), (242, 210, 546, 6.4, 6.4), (245, 214, 561, 5.4, 5.4)], s), m=16), skin), ["hand." + k], width=.0028)

    # Face. Shapes: blink, a / e / o for speech, up / down for brows, left / right for the gaze.
    face = kit.Face(head)
    LID = 107
    for s, k in ((1, "L"), (-1, "R")):
        cx, cz = s * S(24.5), Z(108)
        shut = kit.stroke([(cx - S(11), Z(111)), (cx, Z(113)), (cx + S(11), Z(111))], S(2.6))
        def squash(o): return [(x, Z(112) + (z - Z(112)) * .02) for x, z in o]
        def eye(rx, rz, dz=0): return [(x, min(z, cz + S(5.6) + dz)) for x, z in kit.oval(cx, cz, S(rx), S(rz))]
        face.part("lash." + k, kit.INK, 1, rest=eye(11.7, 8.6, S(1.8)), blink=[(cx + (x - cx), Z(112) + (z - cz) * .28) for x, z in eye(11.7, 8.6, S(1.8))])
        face.part("white." + k, hexc("#f7f2ea"), 2, rest=eye(11, 7.4), blink=squash(eye(11, 7.4)))
        lid = [(x, z) for x, z in eye(11, 7.4)]                  # the upper lid shades the eyeball
        lid = [(x, max(z, cz + S(2.6) - (x - cx) ** 2 / S(40))) for x, z in lid]
        face.part("shade." + k, hexc("#c9b9ae"), 2.5, rest=lid, blink=squash(lid))
        iris = kit.oval(cx + s * S(1), Z(108), S(6.6), S(6.8))
        look = lambda d: [(x + S(d), z) for x, z in iris]
        face.part("iris." + k, hexc("#1c1210"), 3, rest=iris, blink=squash(iris), left=look(4), right=look(-4))
        glint = kit.oval(cx + s * S(1) + S(2), Z(105.5), S(1.8), S(1.8))
        face.part("glint." + k, (1, 1, 1), 4, rest=glint, blink=squash(glint), left=[(x + S(4), z) for x, z in glint], right=[(x - S(4), z) for x, z in glint])
        def brow(a, b, c):                               # heights of the inner end, the peak and the tip
            top = kit.smooth([(8, a - 4), (20, (a + b) / 2 - 4.4), (31, b - 4), (39, (b + c) / 2 - 1.5), (44.5, c + 2)], 14)
            low = kit.smooth([(44, c + 3), (36, (b + c) / 2 + 3), (28, b + 3.6), (18, (a + b) / 2 + 4.2), (8, a + 4.5)], 14)
            return [(s * S(x), Z(z)) for x, z in [*top, *low]]
        face.part("brow." + k, HAIR, 2, rest=brow(92, 90, 94), up=brow(86, 83, 90), down=brow(97, 93, 94))
    def lips(w, top, bottom): return [(S(w) * math.cos(a), Z(155) + (S(top) if math.sin(a) > 0 else S(bottom)) * math.sin(a)) for a in [i * 2 * math.pi / 28 for i in range(28)]]
    line = kit.stroke([(-S(18.5), Z(156)), (0, Z(154.3)), (S(18.5), Z(156))], S(1.9))
    # Speech shapes start on the same points as the closed line, so they open instead of folding.
    def opened(w, top, bottom):
        m = len(line) // 2
        xs = [-math.cos(math.pi * i / (m - 1)) for i in range(m)]
        up = [(S(w) * x, Z(155) + S(top) * math.sqrt(max(0, 1 - x * x))) for x in xs]
        lo = [(S(w) * x, Z(155) - S(bottom) * math.sqrt(max(0, 1 - x * x))) for x in xs[::-1]]
        return up + lo
    face.part("mouth", hexc("#3b1210"), 3, rest=line, a=opened(14, 4, 15), e=opened(18, 3, 7.5), o=opened(8, 5, 10))
    face.part("chin", hexc("#c97b33"), 1, rest=kit.stroke([(-S(6), Z(163.5)), (0, Z(164.5)), (S(6), Z(163.5))], S(2)))
    face.part("nostril", hexc("#a85a2a"), 1, rest=kit.stroke([(-S(10), Z(134)), (-S(5.5), Z(138)), (0, Z(139)), (S(5.5), Z(138)), (S(10), Z(134))], S(3)))
    for s, k in ((1, "L"), (-1, "R")):
        face.part("bag." + k, hexc("#b5652c"), 1, rest=kit.stroke([(s * S(15), Z(118)), (s * S(23), Z(121)), (s * S(31), Z(118))], S(1.3)))
    for s, k in ((1, "L"), (-1, "R")):                   # the shell of the ear
        shell = kit.smooth([(214, 129), (219, 125), (224, 129), (224, 138), (220, 146), (217, 144), (219, 138), (217, 134), (214, 135), (213, 132)], 28)
        face.part("shell." + k, hexc("#bd6d30"), 1, side=s, rest=[(Y(y), Z(z)) for y, z in shell])
        face.part("fold." + k, kit.INK, 2, side=s, rest=kit.stroke([(Y(213), Z(129)), (Y(219), Z(124)), (Y(224.5), Z(129)), (Y(224.5), Z(138)), (Y(220), Z(146))], S(1.1)))
    for s, k in ((1, "L"), (-1, "R")):                   # shade in the hollow of the cheek
        face.part("hollow." + k, hexc("#d2843a"), 1, side=s, rest=[(Y(y), Z(z)) for y, z in kit.smooth([(196, 129), (186, 134), (174, 143), (168, 151), (176, 149), (188, 142), (196, 137), (197, 133)], 28)])
    face.part("bridge", hexc("#b5652c"), 1, rest=kit.stroke([(S(5), Z(104)), (S(6), Z(116)), (S(8), Z(128))], S(1.5)))
    for o in face.parts.values():
        h.skin(o, ["head"])

    # Folds in the cloth, as brush strokes on the front.
    legs_on = kit.Face(pants)
    for s, k in ((1, "L"), (-1, "R")):
        for i, pts in enumerate(([(92, 372), (78, 392), (68, 424)], [(97, 340), (84, 352), (74, 372)], [(88, 452), (62, 442), (40, 446)])):
            h.skin(tree.part(f"fold{i}{k}", hexc("#93580c"), 1, rest=kit.stroke([(s * S(x), Z(y)) for x, y in pts], S(7), blunt=1)), ["hips", "spine", "chest", "arm." + k], .02, TRUNK)
        for i, pts in enumerate(([(100, 806), (80, 818), (62, 838)], [(116, 1034), (98, 1042), (78, 1036)])):
            h.skin(legs_on.part(f"crease{i}{k}", hexc("#261c21"), 1, rest=kit.stroke([(s * S(x), Z(y)) for x, y in pts], S(8), blunt=1)), ["hips", "thigh." + k, "shin." + k], .025)
    for o, w in ink:
        kit.ink_outline(o, w)
    h.face = face
    return h
