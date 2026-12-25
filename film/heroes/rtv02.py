"""Retrieval Unit GD-RTV-02, look b "stock kettle": measurements read off rtv02/views/*.png (497 px = 1 m).

Hard metal: every part is rigid and sits on one bone. Extras: h.scan (amber strip, see scan()), h.hang (arms as drawn), crisp() light, Gait walk.
"""
import math

import bpy
import kit
from kit import hexc
from mathutils import Quaternion, Vector

PX = 497
S = lambda p: p / PX
Z = lambda p: (1115 - p) / PX                      # both views, height
P = lambda x, d, y: Vector((S(x), -S(d), Z(y)))    # sideways from the middle, forward from the middle, height
ROLL = {"arm.": .15, "fore.": .55, "hand.": .85}   # how far mocap.Move turns each part of the arm
UP, BACK = Vector((0, 0, 1)), Quaternion((0, 0, 1), math.pi)

ENAMEL = dict(color=hexc("#ded9d2"), shade=hexc("#bcb4aa"), zone=hexc("#f4f2ee"), zone_shade=hexc("#cbc4bb"))
STEEL = dict(color=hexc("#999493"), shade=hexc("#5e5a5b"), zone=hexc("#d8d5d3"), zone_shade=hexc("#85807f"))
IRON = dict(color=hexc("#585253"), shade=hexc("#353031"), zone=hexc("#6f696a"), zone_shade=hexc("#423d3e"))
SHINE = ((-48, 9), (-14, 5), (30, 11), (75, 6), (120, 9), (165, 7), (-105, 10), (-150, 5))    # streaks on steel: angle, half width
GLOSS = ((-42, 6),)                                # one soft streak on enamel


def lathe(a, b, prof, rx=1.0, ry=1.0, m=96, streaks=(), span=(0, 1)):
    """Turned part from a to b. prof: (share of the way, radius in pixels). Returns shape and streak values."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = Vector((1, 0, 0) if abs(d.x) < .9 else (0, 0, 1))
    u = (side - side.dot(d) * d).normalized()
    f = d.cross(u) if d.cross(u).y < 0 else u.cross(d)
    loops, zone = [], []
    for t, r in prof:
        row = []
        for i in range(m):
            g = 2 * math.pi * i / m
            row.append(a + (b - a) * t + u * math.sin(g) * S(max(r, .05)) * rx + f * math.cos(g) * S(max(r, .05)) * ry)
            deg = math.degrees(g)
            z = max((w - abs((deg - c + 180) % 360 - 180) for c, w in streaks), default=-1)
            zone.append(min(z, 200 * min(t - span[0], span[1] - t)) if streaks else -1)
        loops.append(row)
    return kit.rings(loops), zone


def drum(r, edge, length, low=None):
    """Profile of a disc with rounded edges; edge and length in pixels."""
    low, e = low or r, edge / length
    return [(0, r - edge), (e * .3, r - edge * .3), (e, r), (1 - e, low), (1 - e * .3, low - edge * .3), (1, low - edge)]


def curve(rows, n=40):
    """Smooth profile through (picture height, radius), as shares of the way."""
    top, bottom = rows[0][0], rows[-1][0]
    return [((y - top) / (bottom - top), r) for y, r in kit.smooth(rows, n)]


def torus(c, big, small, n, m=28, k=10):
    n = Vector(n).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    v = []
    for i in range(m):
        out = u * math.cos(2 * math.pi * i / m) + w * math.sin(2 * math.pi * i / m)
        v += [tuple(Vector(c) + out * (big + small * math.cos(2 * math.pi * j / k)) + n * small * math.sin(2 * math.pi * j / k)) for j in range(k)]
    return v, [(i * k + j, i * k + (j + 1) % k, (i + 1) % m * k + (j + 1) % k, (i + 1) % m * k + j) for i in range(m) for j in range(k)]


def box(x0, x1, y0, y1, r=0, n=12):
    """Rectangle outline in picture pixels from the middle, with many points so that it can bend round the barrel."""
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(S(a[0] + (b[0] - a[0]) * i / n), Z(a[1] + (b[1] - a[1]) * i / n)) for a, b in zip(c, c[1:] + c[:1]) for i in range(n)]


def bar(x0, y0, x1, y1, w, w1=None, n=8):
    """Straight bar with round ends, in picture pixels."""
    a = math.atan2(y1 - y0, x1 - x0)
    out = []
    for x, y, r, start in ((x1, y1, (w1 or w) / 2, -90), (x0, y0, w / 2, 90)):
        out += [(x + r * math.cos(a + math.radians(start + 180 * i / n)), y + r * math.sin(a + math.radians(start + 180 * i / n))) for i in range(n + 1)]
    dense = []
    for (xa, ya), (xb, yb) in zip(out, out[1:] + out[:1]):
        k = max(1, int(math.hypot(xb - xa, yb - ya) / 3))
        dense += [(S(xa + (xb - xa) * i / k), Z(ya + (yb - ya) * i / k)) for i in range(k)]
    return dense


def thumb(a, n, wrist):
    """Root of the thumb, its way, and the way it bends to. a: along the hand, n: out of its back."""
    f = a.cross(n) * (1 if a.cross(n).y < 0 else -1)
    return wrist + a * S(8) + f * S(36) - n * S(8), (a * .28 - n * .95 + f * .12).normalized(), (a * .95 + n * .25).normalized()


def build():
    J = {"hips": (P(0, 0, 560), P(0, 0, 505), None), "spine": (P(0, 0, 505), P(0, 0, 450), "hips"),
         "chest": (P(0, 0, 450), P(0, 0, 190), "spine"), "neck": (P(0, 0, 190), P(0, 0, 165), "chest"),
         "head": (P(0, 0, 165), P(0, 0, 40), "neck"), "cuffs": (P(104, 162, 520), P(104, 162, 620), "hips")}
    for s, k in ((1, "L"), (-1, "R")):
        J["arm." + k] = (P(s * 250, -27, 250), P(s * 264, -27, 412), "chest")
        J["fore." + k] = (P(s * 264, -27, 412), P(s * 298, -27, 612), "arm." + k)
        J["hand." + k] = (P(s * 298, -27, 612), P(s * 312, -27, 762), "fore." + k)
        J["thigh." + k] = (P(s * 106, 0, 592), P(s * 108, 0, 785), "hips")
        J["shin." + k] = (P(s * 108, 0, 785), P(s * 123, -8, 1015), "thigh." + k)
        J["foot." + k] = (P(s * 123, -8, 1015), P(s * 134, 105, 1088), "shin." + k)
    # Three shared rows of finger joints per hand, in the unrolled rest position.
    grip = {}
    for s, k in ((1, "L"), (-1, "R")):
        H = [Vector(p) for p in J["hand." + k][:2]]
        a = (H[1] - H[0]).normalized()
        n = Quaternion(a, -s * .38) @ (Vector((s, 0, 0)) - a * a.x * s).normalized()
        back = Quaternion(a * s, -math.pi / 2 * ROLL["hand."]).inverted()
        c, bend, up = a * S(74) + n * S(12), 0, "hand." + k
        for i, (l, b) in enumerate(((36, .10), (29, .62), (24, .70))):
            bend += b
            e = c + (a * math.cos(bend) - n * math.sin(bend)) * S(l)
            J[f"grip{i}.{k}"] = (H[0] + back @ c, H[0] + back @ e, up)
            up, c = f"grip{i}.{k}", e
        grip[k] = back @ a.cross(-n)
        c, d, to, bend, up = thumb(a, n, H[0]) + (0, "hand." + k)
        for i, (l, b) in enumerate(((44, 0), (66, 1.0))):
            bend += b
            e = c + (d * math.cos(bend) + to * math.sin(bend)) * S(l)
            J[f"gript{i}.{k}"] = (H[0] + back @ (c - H[0]), H[0] + back @ (e - H[0]), up)
            up, c = f"gript{i}.{k}", e
        grip["t" + k] = back @ d.cross(to).normalized()
    h = kit.Hero("rtv02", J)
    h.grip = grip
    # The arms are drawn palm inward; at rest they are unrolled by what mocap.Move adds, as on the other heroes.
    h.hang = {}
    for s, k in ((1, "L"), (-1, "R")):
        for b, roll in ROLL.items():
            axis = (Vector(J[b + k][1]) - Vector(J[b + k][0])).normalized() * s
            h.hang[b + k] = Quaternion(axis, -math.pi / 2 * roll)

    enamel, steel, iron = (kit.toon(n, **c) for n, c in (("enamel", ENAMEL), ("steel", STEEL), ("iron", IRON)))
    ink = kit.flat("gap", kit.INK)
    dark = kit.toon("dark", hexc("#3a3536"), hexc("#231f20"))
    h.parts = []                                       # (object, bone), for overlap checks

    def put(name, geo, mat, bone, width=.006, zone=None, sharp=38):
        o = kit.mesh(name, geo, mat)
        o.data.set_sharp_from_angle(angle=math.radians(sharp))
        a = o.data.attributes.new("zone", "FLOAT", "POINT")
        a.data.foreach_set("value", zone or [-1.0] * len(o.data.vertices))
        held = "hand." + bone[-1] if bone.startswith("grip") else bone
        if held in h.hang:
            q, c = h.hang[held].inverted(), Vector(J[held][0])
            for v in o.data.vertices:
                v.co = c + q @ (v.co - c)
        h.skin(o, [bone])
        if width:
            kit.ink_outline(o, width)
        h.parts.append((o, bone))
        return o

    def turned(name, a, b, prof, mat, bone, width=.006, **kw):
        geo, zone = lathe(a, b, prof, **kw)
        o = put(name, geo, mat, bone, width, zone)
        long = (Vector(b) - Vector(a)).length * PX
        for (t, rad), away in ((prof[0], -1), (prof[-1], 1)):          # a thin black gap where one part meets the next
            if rad > 25 and name.split(".")[0] not in ("bolt", "wrist", "bone", "axle", "sleeve"):
                gap(a, b, t * long + away * .6, rad + 1.6, bone, **{k: v for k, v in kw.items() if k in ("rx", "ry")})
        return o

    def gap(a, b, at, rad, bone, **kw):
        a, d = Vector(a), (Vector(b) - Vector(a)).normalized()
        v, f = lathe(a + d * S(at - 1.1), a + d * S(at + 1.1), [(0, rad), (1, rad)], m=72, **kw)[0]
        put("gap", (v, f[:-2]), ink, bone, 0).visible_shadow = False

    def line(name, points, bone, r=1.5):
        put(name, kit.tube([(*p, S(r), S(r)) for p in points], n=3 * len(points), m=8), ink, bone, 0).visible_shadow = False

    def bolt(c, out, r, mat, bone, high=7, m=6):
        out = Vector(out).normalized()
        turned("bolt", Vector(c) - out * S(4), Vector(c) + out * S(high), [(0, r), (.75, r), (1, r * .8)], mat, bone, .0022, m=m)

    # ---- head: pot lid with a knob
    turned("knob", P(0, 0, 22), P(0, 0, 54), curve([(22, 0), (23, 14), (26, 25), (31, 30), (37, 27), (41, 16), (45, 13), (48, 20), (54, 22)]), steel, "head", .004, streaks=SHINE)
    lid = [(50, 0), (52, 26), (60, 58), (74, 85), (92, 103), (112, 113), (135, 120), (162, 125), (178, 125)]
    dome = turned("dome", P(0, 0, 50), P(0, 0, 178), curve(lid, 60), enamel, "head", streaks=((-40, 9),), span=(.12, .40))
    gap(P(0, 0, 50), P(0, 0, 178), 109.5, 126, "head")
    radius = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (y0, r0), (y1, r1) in zip(*(lambda c: (c, c[1:]))([(50 + t * 128, r) for t, r in curve(lid, 60)])) if y0 <= y <= y1)

    def band(name, y0, y1, half, up, mat, rnd=0):
        """Strip on the front of the lid, `half` degrees each way, `up` pixels off it; vertex attribute `along` runs -1..1."""
        v, along, n, w = [], [], 128, 4
        for i in range(n + 1):
            u = 2 * i / n - 1
            end = max(0, abs(u) * half - half + rnd) / rnd if rnd else 0
            keep = math.sqrt(max(0, 1 - end * end)) * .999 + .001
            for j in range(w + 1):
                y = (y0 + y1) / 2 + (y1 - y0) * (j / w - .5) * keep
                r, g = S(radius(y) + up), math.radians(u * half)
                v.append((r * math.sin(g), -r * math.cos(g), Z(y)))
                along.append(u)
        o = kit.mesh(name, (v, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n) for j in range(w)]), mat)
        o.visible_shadow = False
        o.data.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", along)
        h.skin(o, ["head"])
        return o
    band("recess", 101.5, 124.5, 80, .5, kit.flat("recess", hexc("#8d877f")), 5)
    band("rim.scan", 104, 124, 79, .9, kit.flat("rim.scan", hexc("#7d2b06")), 5)
    h.scan = band("scan", 106, 122, 78, 1.4, scanner(), 4)
    h.scan["glow"], h.scan["spot"], h.scan["point"] = 1.0, 0.0, 1.0

    h.face = kit.Face(dome)                            # no face: only the vent, so face tools find nothing to move
    vent = [h.face.part("vent", hexc("#8d8886"), 1, rest=box(-29, 29, 129, 157)), h.face.part("vent.in", hexc("#aaa5a2"), 2, rest=box(-27, 27, 131, 155))]
    vent += [h.face.part(f"slot{i}", kit.INK, 3, rest=bar(-21, y, 21, y, 4)) for i, y in enumerate((135.5, 143, 150.5))]
    for o in vent:
        h.skin(o, ["head"])

    # ---- barrel
    turned("rim", P(0, 0, 160), P(0, 0, 196), [(0, 118), (.02, 144), (.08, 149), (.2, 152), (.85, 162), (.95, 160), (1, 150)], steel, "chest", streaks=SHINE)
    belly = [(186, 146), (205, 165), (240, 179), (290, 186), (340, 187), (395, 181), (435, 168), (462, 154), (484, 138), (500, 128)]
    barrel = turned("barrel", P(0, 0, 186), P(0, 0, 500), curve(belly, 70), enamel, "chest", streaks=((-47, 5), (133, 5)), span=(.12, .78))
    front = kit.Face(barrel)
    gap(P(0, 0, 186), P(0, 0, 500), 11.5, 161, "chest")
    gap(P(0, 0, 186), P(0, 0, 500), 297, 141, "chest")

    def paint(name, color, layer, outline, bone="chest", behind=False, on=front):
        o = on.part(name, hexc(color) if isinstance(color, str) else color, layer, rest=outline)
        if behind:                                     # the barrel is round: a drawing on its back is one on its front turned round
            for kb in o.data.shape_keys.key_blocks:
                for p in kb.data:
                    p.co = BACK @ p.co
            for v in o.data.vertices:
                v.co = BACK @ v.co
        h.skin(o, [bone])
        return o
    # Logo: fork across a side-handled baton.
    BLUE, GREY, RIB = "#5f7183", "#7d7977", "#5d5958"
    for (x0, y0, x1, y1, w), c, l in (((-50, 345, 48, 242, 19), GREY, 1), ((8, 284, 54, 314, 13), GREY, 1), ((36, 302, 57, 316, 17), GREY, 2), ((56, 315, 60, 318, 20), GREY, 2)):
        paint("baton", c, l, bar(x0, y0, x1, y1, w))
    for i in range(4):                                 # ribbed grip
        x, y = -46 + i * 8, 341 - i * 8.4
        paint("rib", RIB, 2, bar(x - 6, y - 6, x + 6, y + 6, 2.6))
    paint("ring", RIB, 2, bar(-15, 294, 1, 310, 5))
    paint("fork.handle", BLUE, 3, bar(-38, 272, 46, 354, 6, 15))
    paint("fork.neck", BLUE, 3, bar(-50, 260, -32, 278, 27, 10))
    for i in range(4):
        x, y = -40 - i * 7.6, 250.5 + i * 7.6
        paint("tine", BLUE, 3, bar(x - 26, y - 26, x - 2, y - 2, 4.4))
    paint("plate.edge", "#55504f", 1, box(-96, 96, 369, 412))
    paint("plate", "#d3cfc8", 4, box(-94, 94, 371, 410))
    c = bpy.data.curves.new("code", "FONT")
    c.body, c.size, c.align_x, c.align_y = "GD-RTV-02", S(39), "CENTER", "CENTER"
    c.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
    t = bpy.data.objects.new("code", c)
    bpy.context.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    wide = max(v.co.x for v in me.vertices)
    for v in me.vertices:
        x, z = v.co.x * S(82) / wide, Z(390.5) + v.co.y
        v.co = (x, front.tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0].y - .0085, z)
    code = bpy.data.objects.new("code", me)
    bpy.context.collection.objects.link(code)
    me.materials.clear()
    me.materials.append(kit.flat("code", hexc("#2d2a2b")))
    code.visible_shadow = False
    h.skin(code, ["chest"])
    # Back: welded seam and a service vent.
    for i in range(6):
        paint("seam", "#8f8981", 1, box(-1.6, 1.6, 205 + i * 45, 251 + i * 45), behind=True)
    paint("back.edge", kit.INK, 2, box(-46, 46, 424, 466), behind=True)
    paint("back.vent", "#b9b4af", 3, box(-44, 44, 426, 464), behind=True)
    for y in (435, 445, 455):
        paint("back.slot", kit.INK, 4, bar(-26, y, 26, y, 5), behind=True)

    # ---- hips
    turned("belt", P(0, 0, 484), P(0, 0, 526), drum(154, 4, 42), steel, "hips", ry=.93, streaks=SHINE)
    turned("pelvis", P(0, 0, 515), P(0, 0, 668), curve([(515, 136), (550, 132), (585, 112), (615, 82), (645, 48), (662, 26), (668, 6)], 40), enamel, "hips", ry=1.0, streaks=())
    apron = [(522, 140), (560, 150), (600, 152), (635, 146), (660, 126), (668, 100)]
    put("apron", kit.stack([(Z(y), 0, S(w), -S(d), S(d)) for (y, d), w in zip(apron, (112, 104, 84, 58, 34, 20))], n=40, m=96, power=4.5), enamel, "hips", .004)
    for s, k in ((1, "L"), (-1, "R")):
        geo = kit.stack([(Z(y), s * S(x), S(w), -S(d), S(d)) for y, x, w, d in ((516, 74, 34, 62), (524, 86, 56, 98), (545, 99, 74, 124), (570, 103, 83, 133), (598, 104, 86, 137), (612, 104, 86, 137))], n=40, m=72, power=2.15)
        arch = [Vector(v) for v in geo[0]]
        for v in arch:                                 # higher toward the middle, like a cut-out for the leg
            v.z += S(34) * kit.smoothstep((Z(540) - v.z) * PX / 72) * kit.smoothstep((186 - abs(v.x) * PX) / 110)
        put("skirt." + k, ([tuple(v) for v in arch], geo[1]), enamel, "hips", .004)
        edge = arch[-72:]
        first = next(i for i in range(72) if abs(edge[i - 1].x) < S(92) <= abs(edge[i].x))
        edge = [v for v in edge[first:] + edge[:first] if abs(v.x) >= S(92)]          # outer side only: the middle plate covers the rest
        line("skirt.edge", edge, "hips", 1.7)

        # ---- leg: thigh with a ball top inside the skirt, steel knee, collar, three discs
        T, K, A = J["thigh." + k][0], J["thigh." + k][1], J["shin." + k][1]
        rows = [(520, 0), (523, 24), (535, 52), (560, 72), (592, 79), (650, 80), (710, 76), (755, 70), (768, 66)]
        geo, zone = lathe(P(s * 106, 0, 520), P(s * 108, 0, 768), curve(rows, 50), ry=1.44, streaks=((-38, 7),), span=(.42, .92))
        geo = ([tuple(notch(Vector(v), 768, 24, 1)) for v in geo[0]], geo[1])
        thigh = put("thigh." + k, geo, enamel, "thigh." + k, zone=zone)
        turned("knee." + k, P(s * 107, 0, 735), P(s * 109, 0, 812), drum(68, 6, 77), steel, "thigh." + k, .004, ry=1.12, streaks=SHINE)
        geo, zone = lathe(P(s * 109, 0, 799), P(s * 112, -2, 850), [(0, 70), (.05, 76), (.15, 79), (1, 84)], ry=1.12, streaks=((-38, 7),), span=(.2, 2))
        geo = ([tuple(notch(Vector(v), 799, 24, -1)) for v in geo[0]], geo[1])
        put("collar." + k, geo, enamel, "shin." + k, zone=zone)
        turned("core." + k, P(s * 112, -2, 845), P(s * 122, -7, 1032), [(0, 70), (1, 70)], steel, "shin." + k, .004, ry=1.12, streaks=SHINE)
        way = (Vector(A) - Vector(K)).normalized()
        at = lambda y: P(s * 108, 0, 785) + way * (S(y - 785) / -way.z)
        for y0, y1, r in ((843, 896, 94), (900, 949, 92), (953, 1003, 90)):
            turned(f"disc{y0}." + k, at(y0), at(y1), drum(r, 6, y1 - y0), iron, "shin." + k, ry=1.1, streaks=((-30, 12), (40, 8), (150, 10)))
            for g in (42, 138):
                o = Vector((s * math.sin(math.radians(g)), -math.cos(math.radians(g)), 0))
                bolt(at((y0 + y1) / 2) + Vector((o.x * S(r), o.y * S(r * 1.1), 0)), o, 12, steel, "shin." + k)

        # ---- boot
        slab = lambda rows, m=72, power=2.8, n=24: kit.stack([(Z(y), s * S(x), S(w), -S(f), S(b)) for y, x, w, f, b in rows], n=n, m=m, power=power)
        put("sole." + k, slab([(1115, 134, 98, 134, 112), (1112, 134, 101, 138, 114), (1086, 134, 101, 138, 114), (1083, 134, 97, 134, 111)], power=3.4, n=16), dark, "foot." + k)
        put("boot." + k, slab([(1086, 131, 92, 60, 108), (1062, 129, 90, 60, 104), (1040, 126, 84, 66, 96), (1028, 124, 78, 70, 88), (1024, 123, 70, 62, 80)], power=2.2), enamel, "foot." + k)
        put("toe." + k, slab([(1086, 135, 93, 131, -10), (1068, 135, 91, 129, -10), (1055, 134, 83, 118, -6), (1044, 133, 68, 100, -4), (1037, 132, 46, 82, -10), (1035, 132, 20, 62, -30)], power=2.3), enamel, "foot." + k)

        # ---- arm
        C, E, W = J["arm." + k][0], J["arm." + k][1], J["fore." + k][1]
        up, lo = lambda y: C.lerp(E, (y - 250) / 162), lambda y: E.lerp(W, (y - 412) / 200)
        cap = [(177, 218, 14, 34), (180, 224, 34, 58), (190, 233, 47, 74), (210, 242, 57, 86), (242, 249, 62, 92), (296, 252, 63, 93), (306, 252, 61, 91), (311, 252, 55, 85)]
        put("cap." + k, kit.stack([(Z(y), s * S(x + 9), S(w), S(27 - d), S(27 + d)) for y, x, w, d in cap], n=50, m=80, power=3.0), enamel, "arm." + k)
        turned("axle." + k, P(s * 150, -27, 250), P(s * 205, -27, 250), [(0, 34), (1, 34)], steel, "chest", .003)
        for f in (1, -1):
            for x in (224, 280):
                bolt(P(s * (x + 9), -27 + f * 90, 276), (0, -f, 0), 7, steel, "arm." + k, 5, 16)
            bolt(P(s * 321, -27 + f * 45, 276), (s, 0, 0), 7, steel, "arm." + k, 5, 16)
        turned("ring." + k, up(300), up(336), drum(42, 3, 36), steel, "arm." + k, .004, streaks=SHINE)
        turned("upper." + k, up(332), up(400), drum(48, 5, 68, 51), enamel, "arm." + k, streaks=((-40, 9),), span=(.12, .88))
        put("elbow." + k, kit.ball(E, (S(38),) * 3), steel, "arm." + k, .004)
        turned("sleeve." + k, up(396), lo(414), drum(42, 3, 18), steel, "arm." + k, .004, streaks=SHINE)
        turned("cuff." + k, lo(424), lo(450), drum(56, 5, 26, 60), enamel, "fore." + k)
        turned("bone." + k, lo(446), lo(618), [(0, 48), (1, 48)], steel, "fore." + k, .003)
        for y0, y1, r in ((443, 494, 75), (498, 550, 77), (554, 608, 77)):
            turned(f"weight{y0}." + k, lo(y0), lo(y1), drum(r, 6, y1 - y0), iron, "fore." + k, streaks=((-30, 12), (40, 8), (150, 10)))
            for g in (45, 135):
                o = Vector((s * math.sin(math.radians(g)), -math.cos(math.radians(g)), 0))
                bolt(lo((y0 + y1) / 2) + o * S(r - 1), o + Vector((0, 0, .15)), 11, steel, "fore." + k)

        # ---- hand, palm toward the body. Every finger joint is its own piece.
        H = J["hand." + k]
        a = (Vector(H[1]) - Vector(H[0])).normalized()
        n = (Vector((s, 0, 0)) - a * a.x * s).normalized()
        n = Quaternion(a, -s * .38) @ n
        f = a.cross(n) * (1 if a.cross(n).y < 0 else -1)
        q = lambda along, fwd, out: Vector(H[0]) + a * S(along) + f * S(fwd) + n * S(out)

        def slabs(rows, power=4, m=40):
            loops = []
            for along, wf, o0, o1 in rows:
                loops.append([q(along, math.copysign(abs(math.cos(g)) ** (2 / power), math.cos(g)) * wf, (o0 + o1) / 2 + (o1 - o0) / 2 * math.copysign(abs(math.sin(g)) ** (2 / power), math.sin(g))) for g in (2 * math.pi * i / m for i in range(m))])
            return kit.rings(loops)
        hand = "hand." + k
        turned("wrist." + k, q(-14, 0, 0), q(14, 0, 0), [(0, 36), (1, 36)], steel, hand, .003)
        put("palm." + k, slabs([(4, 36, -14, 14), (8, 42, -17, 18), (70, 46, -14, 18), (76, 44, -10, 14)]), dark, hand, .003)
        put("back1." + k, slabs([(2, 44, 0, 24), (5, 48, 0, 30), (36, 51, 0, 33), (39, 48, 0, 30)]), enamel, hand, .0035)
        put("back2." + k, slabs([(41, 47, 0, 28), (44, 50, 0, 32), (72, 50, 0, 28), (76, 47, 0, 23)]), enamel, hand, .0035)
        turned("magnet." + k, q(44, 2, -12), q(44, 2, -30), drum(34, 3, 18), iron, hand, .0035)

        def digit(name, c, d, bend_to, joints, r):
            bend = 0
            for i, (l, b) in enumerate(joints):
                bend += b
                e = c + (d * math.cos(bend) + bend_to * math.sin(bend)) * S(l)
                on = f"grip{i}.{k}" if name != "thumb" else f"gript{min(i, 1)}.{k}"
                turned(f"{name}.{i}.{k}", c.lerp(e, .04), c.lerp(e, 1.02), [(0, r * .72), (.08, r * .92), (.2, r), (.78, r * .95), (.92, r * .82), (1, r * (.55 if i == len(joints) - 1 else .72))], steel, on, .0026, m=20)
                put("joint", kit.ball(c, (S(r * .74),) * 3), dark, on, 0)
                c, r = e, r * .93
        for i, (fwd, l) in enumerate(((37, 1.0), (12.5, 1.08), (-12.5, 1.04), (-37, .92))):
            digit(f"finger{i}", q(74, fwd, 12), a, -n, ((36 * l, .10), (29 * l, .55 + .05 * i), (24 * l, .62 + .05 * i)), 12.2)
        digit("thumb", *thumb(a, n, Vector(H[0])), ((44, .0), (38, 1.0), (28, .35)), 12.4)

    # ---- inspection sticker on his left hip, probe on the right thigh
        if s > 0:
            on = kit.Face(thigh)
            for nme, c, l, o in (("st.edge", kit.INK, 1, box(120, 154, 659, 693)), ("st", "#f1efeb", 2, box(122, 152, 661, 691)), ("tick1", "#3b3738", 3, bar(129, 676, 135, 683, 4)), ("tick2", "#3b3738", 3, bar(135, 683, 146, 668, 4))):
                paint(nme, c, l, o, "thigh." + k, on=on)
        else:
            x, d = -167, 112
            turned("probe", P(x, d, 594), P(x, d, 834), [(0, 5), (.01, 8), (.03, 10), (.20, 10), (.205, 7), (.62, 7), (.625, 5.5), (.93, 5.5), (1, 1)], steel, "thigh." + k, .003, m=24, streaks=((-20, 25),))
            for y in (658, 734):
                turned("clip", P(x, d, y - 10), P(x, d, y + 10), drum(16, 2, 20), steel, "thigh." + k, .003, m=32)
                turned("clip.foot", P(x + 4, d - 4, y), P(x + 30, d - 50, y), [(0, 7), (1, 7)], steel, "thigh." + k, .003, m=16)

    hull = [o for o, b in h.parts if b == "hips" and o.name.split(".")[0] in ("apron", "skirt", "pelvis")]
    trees = [kit.BVHTree.FromPolygons([v.co for v in o.data.vertices], [f.vertices for f in o.data.polygons]) for o in hull]
    outline = kit.smooth(list(zip((528, 560, 600, 635, 660), (111, 104, 84, 58, 34))), 30)
    for back in (1, -1):                               # line where the middle plate meets the skirts
        for s in (1, -1):
            way = []
            for y, w in outline:
                hits = [t.ray_cast(Vector((s * S(w), -back, Z(y))), Vector((0, back, 0)))[0] for t in trees]
                way.append((s * S(w), min((c.y * back for c in hits if c), default=0) * back - back * S(.6), Z(y)))
            line("apron.edge", way, "hips", 1.6)
    gap(P(0, 0, 484), P(0, 0, 526), 42.5, 154, "hips", ry=.95)

    # ---- handcuffs, hanging on their own bone
    turned("hook", P(104, 152, 490), P(104, 152, 522), drum(8, 3, 32), steel, "hips", .003, m=20)
    link = 0
    for s in (1, -1):
        for i in range(4):
            c = P(104 + s * (3 + i * 5.5), 162, 526 + i * 10)
            put("link", torus(c, S(6.2), S(2), (0, 1, 0) if (i + (s > 0)) % 2 else (1, .2, 0), 16, 8), steel, "cuffs", .002)
        c = P(104 + s * 38, 162, 612)
        put("cuff.ring", torus(c, S(28), S(6.5), (0, 1, 0), 40, 10), steel, "cuffs", .003)
        put("cuff.lock", kit.stack([(Z(y), c.x - s * S(9), S(w), -S(171), -S(153)) for y, w in ((564, 12), (566, 15), (588, 17), (591, 14))], n=10, m=32, power=5), steel, "cuffs", .003)
    return h


def notch(v, edge, deep, side):
    """Cut the rear rim of a thigh (side 1) or shin collar (side -1) away, so that the knee can bend."""
    near = kit.smoothstep(1 - abs(1115 - v.z * PX - edge) / 40)
    v.z += side * S(deep) * near * kit.smoothstep(v.y * PX / 80)
    return v


def scanner():
    """Unlit amber driven by three numbers on the object: glow 0..1, spot -1 (his right) .. 1 (his left), point 0..1 (strength of the spot)."""
    m = kit.flat("scan", (1, 1, 1))
    N, L = m.node_tree.nodes, m.node_tree.links
    e = next(n for n in N if n.type == "EMISSION")

    def attr(name, kind):
        n = N.new("ShaderNodeAttribute")
        n.attribute_name, n.attribute_type = name, kind
        return n.outputs["Fac"]

    def op(kind, a, b):
        n = N.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def mix(f, a, b):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        L.new(f, n.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = (*hexc(v), 1)
        return n.outputs[2]
    off = op("ABSOLUTE", op("SUBTRACT", attr("along", "GEOMETRY"), attr("spot", "OBJECT")), 0)
    c = mix(op("LESS_THAN", off, .20), "#ffbe00", "#ffdc3c")          # clean steps, like the rest of the drawing
    c = mix(op("LESS_THAN", off, .09), c, "#fff6c2")
    c = mix(op("MULTIPLY", op("LESS_THAN", off, .20), attr("point", "OBJECT")), "#ffbe00", c)
    L.new(mix(attr("glow", "OBJECT"), "#4a2408", c), e.inputs[0])
    return m


def grip(h, k, amount):
    """Fingers for the following poses: -1 spread flat, 0 half curled as built, 1 closed."""
    for i, (close, spread) in enumerate(((.75, .10), (.70, .50), (.45, .55))):
        h.bend[f"grip{i}.{k}"] = Quaternion(h.grip[k], close * amount if amount > 0 else spread * amount)
    for i, (close, spread) in enumerate(((-.42, .45), (.62, .70))):
        h.bend[f"gript{i}.{k}"] = Quaternion(h.grip["t" + k], close * amount if amount > 0 else spread * amount)


def crisp(h, sun=None):
    """Clean light: the robot is lit without the shadows its own parts throw on each other, whose edges come out as staircases;
    on the floor and walls it still throws its shadow. Call once, after build() and the suns. See kit.clean_light."""
    own = [o for o in h.rig.children if o.type == "MESH"]
    kit.clean_light(h.rig.name, own, own)


def scan(h, frame, **values):
    """Key the strip: scan(h, 12, glow=1, spot=-.8, point=1)."""
    for k, v in values.items():
        h.scan[k] = float(v)
        h.scan.keyframe_insert(f'["{k}"]', frame=frame)


class Gait:
    """A recorded walk made heavy: level barrel, nearly straight legs, wide flat steps, arms clear of the barrel.

    Used in place of motion.calm(), whose hanging arms would pass through the barrel.
    `at(seconds)` gives (aims, root) for Hero.pose(), heading along -Y like mocap.Move."""
    STEP = 1 / 30

    def __init__(self, hero, move, swing=.5, half=.245, lift=.6, straight=.985):
        self.h, self.move, self.swing, self.half = hero, move, swing, half
        J = hero.joints
        self.way = {b: Vector(J[b][1]) - Vector(J[b][0]) for b in J}
        n = int(move.length / self.STEP) + 1
        raw = [self._raw(i * self.STEP) for i in range(n)]
        self.floor = {k: sorted(r[1][k].z for r in raw)[n // 10] for k in "LR"}
        rest = J["foot.L"][0][2]
        full = (self.way["thigh.L"].length + self.way["shin.L"].length) * straight
        def tip(aims, k):
            pitch, flat = aims["foot." + k] @ self.way["foot." + k], self.way["foot." + k]
            return math.atan2(pitch.z, -pitch.y) - math.atan2(flat.z, -flat.y)
        level = {}                                     # how the recorded foot is tilted when it stands flat
        for k in "LR":
            down = sorted(tip(r[0], k) for r in raw if r[1][k].z < self.floor[k] + .012)
            level[k] = down[len(down) // 2]
        self.feet, tops = [], []
        for aims, ankle, root in raw:
            row, top = {}, []
            for s, k in ((1, "L"), (-1, "R")):
                q, A = Quaternion((1, 0, 0), (level[k] - tip(aims, k)) * .45), Vector(J["foot." + k][0])
                low = min((q @ (Vector((A.x, y, 0)) - A)).z for y in (-S(138), S(114)))        # the sole never enters the floor
                foot = Vector((s * half, ankle[k].y, max(rest + lift * max(0, ankle[k].z - self.floor[k] - .01), -low)))
                row[k] = (foot, q)
                hip = self._hip(aims, root, k)
                top.append(foot.z + math.sqrt(max(.01, full ** 2 - (hip.y - foot.y) ** 2 - (hip.x - foot.x) ** 2)) - (hip.z - root.z))
            self.feet.append(row)
            tops.append(min(top))
        w = [math.exp(-(i / 4) ** 2) for i in range(-9, 10)]                # hips ride smoothly over the steps
        self.high = [sum(a * tops[min(max(i + j - 9, 0), n - 1)] for j, a in enumerate(w)) / sum(w) for i in range(n)]

    def _turn(self, aims, b):
        return aims[b] if isinstance(aims[b], Quaternion) else self.way[b].rotation_difference(aims[b])

    def _hip(self, aims, root, k):
        c = Vector(self.h.joints["hips"][0])
        return c + root + aims["hips"] @ (Vector(self.h.joints["thigh." + k][0]) - c)

    def _raw(self, t):
        aims, root = self.move.at(self.h, t)
        aims = {b: self._turn(aims, b) for b in aims}
        ankle = {k: self._hip(aims, root, k) + aims["thigh." + k] @ self.way["thigh." + k] + aims["shin." + k] @ self.way["shin." + k] for k in "LR"}
        for b, k in (("hips", .45), ("spine", .45), ("chest", .45), ("neck", .3), ("head", .2)):
            aims[b] = Quaternion().slerp(aims[b], k)
        return aims, ankle, Vector((root.x * 1.2, root.y, root.z))          # the weight goes over the standing foot

    def at(self, t):
        aims, _, root = self._raw(t)
        i = min(max(t / self.STEP, 0), len(self.high) - 1.001)
        i, f = int(i), i % 1
        root.z = self.high[i] * (1 - f) + self.high[i + 1] * f
        for s, k in ((1, "L"), (-1, "R")):
            for b in ("arm." + k, "fore." + k, "hand." + k):
                q = (aims["chest"] @ self.h.hang[b]).slerp(aims[b], self.swing)
                d, out = (q @ self.way[b]).normalized(), self.way[b].normalized().x * s
                if d.x * s < out:                      # never closer to the barrel than drawn
                    q = d.rotation_difference(Vector((s * out, d.y, d.z))) @ q
                aims[b] = q
            (a, qa), (c, qc) = self.feet[i][k], self.feet[i + 1][k]
            aims["foot." + k] = qa.slerp(qc, f)
            aims["thigh." + k], aims["shin." + k] = kit.reach(self._hip(aims, root, k), a.lerp(c, f), self.way["thigh." + k].length, self.way["shin." + k].length, (s * .12, -1, 0))
        ahead = max(0, -aims["thigh.L"].normalized().y)                     # the thigh nudges the handcuffs
        aims["cuffs"] = Quaternion((1, 0, 0), -.03 - .45 * ahead + .03 * math.sin(t * 11))
        return aims, root
