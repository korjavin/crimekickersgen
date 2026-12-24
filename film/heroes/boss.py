"""The boss: measurements read off boss/a.png (572 px = 1 m). A vain executive with a fixed white smile.

Face shapes: a / e / o, blink, up / down, left / right as everybody; moods: scared (smile stays, eyes do not), shout, cold.
At rest he smiles. h.sticker is an empty on his chest for a sign about 14 cm wide.
"""
import math

import bpy
import kit
import numpy as np
from heroes.primm import soften, table
from heroes.windman import _palm, clean_shadow, join, tree_of
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

SKIN, SKIN_D, SUIT, SUIT_D, FOLD = map(hexc, ("#f4a964", "#c0723c", "#5b6075", "#353948", "#22252e"))
WHITE, WHITE_D, ORANGE, ORANGE_D, HAIR, HAIR_D, SHINE = map(hexc, ("#f8f3ea", "#c3b9ae", "#ff7f0e", "#c4560a", "#9d9a98", "#535255", "#d3d0cd"))
BROW, SHOE, SHOE_D = map(hexc, ("#353334", "#2f2e31", "#19191c"))
MOODS = ("scared", "shout", "cold")


def X(p): return p / 572                    # sideways from the middle, his left is +
def Y(p): return (p - 1003) / 572           # side view, depth
def Z(p): return (1131 - p) / 572
def P(x, d, z): return Vector((X(x), Y(d), Z(z)))
def slices(rows): return [(Z(z), 0, X(rx), Y(f), Y(b)) for z, rx, f, b in rows]
def path(rows, s=1): return [(s * X(x), Y(d), Z(z), X(a), X(b)) for x, d, z, a, b in rows]
def px(x, y, z): return abs(x) * 572, y * 572 + 1003, 1131 - z * 572


def nearest(*fields):
    """Several drawn lines in one `line` attribute: the closest one counts, and keeps its sign."""
    return min(fields, key=abs)


class Face(kit.Face):
    """Parts are woven between their upper and lower edge, so that bent shapes (brows, a grin) stay whole.
    `mix`: {(mood, key): outline} says how a part looks when both are on; a driver brings it in by itself."""
    N = 18
    lift = staticmethod(lambda layer: .0014 + .0008 * layer)

    def _lay(self, outline, layer, side=0):
        p = np.asarray(outline, float)
        m = len(p) // 2
        grid = [p[j] + (p[2 * m - 1 - j] - p[j]) * k / self.N for j in range(m) for k in range(self.N + 1)]
        out, last = [], 0
        for x, z in grid:
            way = (Vector((side * 5, x, z)), Vector((-side, 0, 0))) if side else (Vector((x, -5, z)), Vector((0, 1, 0)))
            hit = self.tree.ray_cast(*way)[0]
            new = (hit.x if side else hit.y) if hit else last
            last = last if side and last and abs(new) < abs(last) - X(5) else new        # past the rim of the ear
            up = self.lift(layer)
            out.append((last + side * up, x, z) if side else (x, last - up, z))
        return out

    def part(self, name, color, layer, side=0, mix={}, **shapes):
        rest = self._lay(shapes.pop("rest"), layer, side)
        n = self.N + 1
        f = [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(len(rest) // n - 1) for k in range(n - 1)]
        o = kit.mesh(name, (rest, f), kit.flat(name, color))
        o.visible_shadow = False
        self.parts[name] = o
        o.shape_key_add(name="rest")
        if not shapes:
            return o
        base = np.array(rest)
        shift = {k: np.array(self._lay(v, layer)) - base for k, v in shapes.items()}
        keys = {}
        for k, d in shift.items():
            keys[k] = o.shape_key_add(name=k)
            keys[k].data.foreach_set("co", (base + d).ravel())
            keys[k].value, keys[k].slider_min = 0, -1
        for (a, b), v in mix.items():
            zero = np.zeros_like(base)
            both = o.shape_key_add(name=f"{a}+{b}")
            both.data.foreach_set("co", (np.array(self._lay(v, layer)) - shift.get(a, zero) - shift.get(b, zero)).ravel())
            drive = both.driver_add("value").driver
            drive.type, drive.expression = "SCRIPTED", "a*b"
            for v_, k in (("a", a), ("b", b)):
                var = drive.variables.new()
                var.name = v_
                var.targets[0].id_type, var.targets[0].id = "KEY", o.data.shape_keys
                var.targets[0].data_path = f'key_blocks["{k}"].value'
        w = o.modifiers.new("cling", "SHRINKWRAP")
        w.target, w.wrap_method = self.skin, "PROJECT"
        w.use_project_y = w.use_negative_direction = w.use_positive_direction = True
        w = o.modifiers.new("lift", "DISPLACE")           # straight forward: along the normals a tall layer would slide up under the nose
        w.direction, w.strength, w.mid_level = "Y", -self.lift(layer), 0
        return o


def build():
    J = {"hips": ((0, Y(1000), Z(555)), (0, Y(1000), Z(470)), None)}
    J["spine"] = (J["hips"][1], (0, Y(998), Z(362)), "hips")
    J["chest"] = (J["spine"][1], (0, Y(1010), Z(232)), "spine")
    J["neck"] = (J["chest"][1], (0, Y(1004), Z(168)), "chest")
    J["head"] = (J["neck"][1], (0, Y(1004), Z(20)), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        Q = lambda x, d, z: (s * X(x), Y(d), Z(z))
        J["arm." + k] = (Q(98, 1024, 284), Q(160, 1026, 410), "chest")
        J["fore." + k] = (Q(160, 1026, 410), Q(225, 1016, 528), "arm." + k)
        J["hand." + k] = (Q(225, 1016, 528), Q(272, 1012, 655), "fore." + k)
        J["thigh." + k] = (Q(45, 996, 560), Q(55, 1003, 830), "hips")
        J["shin." + k] = (Q(55, 1003, 830), Q(66, 1020, 1078), "thigh." + k)
        J["foot." + k] = (Q(66, 1020, 1078), Q(98, 905, 1118), "shin." + k)
    h = kit.Hero("boss", J)
    ink = []

    def add(o, bones, sharp=.022, width=.0045, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o

    head, skull = _head(add)
    _hair(add, skull)
    h.face = _face(h, head)
    _jacket(h, add)
    _legs(h, add)
    _hands(h, add)
    draw = Face(bpy.data.objects["trousers"])              # folds behind the knee, seen from the side
    for s, k in ((1, "L"), (-1, "R")):
        for i, (pts, w) in enumerate((([(1003, 694), (1012, 735), (1027, 785)], 9), ([(1008, 797), (1022, 812), (1036, 838)], 9), ([(990, 1014), (997, 1023), (1005, 1030)], 6))):
            h.skin(draw.part(f"knee{i}.{k}", FOLD, 1, side=s, rest=kit.stroke([(Y(d), Z(z)) for d, z in pts], X(w), blunt=1)), ["hips", "thigh." + k, "shin." + k], .025)
    for o, w in ink:
        kit.ink_outline(o, w)
        if o.name.split(".")[0] in ("head", "jacket", "trousers", "hand", "shoe"):
            clean_shadow(o, .006)
        else:
            if o.name == "hair":
                clean_shadow(o, .010)
            o.visible_shadow = False                      # small pieces would only cast ragged specks
    return h


# ---------- head ----------

def _head(add):
    # Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, jaw edge, behind the ear, nape, back.
    skull = kit.contours([(Z(z), [(X(x), Y(d)) for x, d in pts]) for z, pts in (
        (182.5, [(0, 932), (4, 932), (7, 933.5), (9, 936), (10, 939), (9, 942), (6, 944), (3, 945), (0, 945)]),
        (179, [(0, 928.5), (6, 929), (11, 932), (14, 938), (15.5, 946), (14, 953), (9, 957), (4, 958), (0, 958)]),
        (174, [(0, 927), (8, 928), (14, 932), (18, 941), (20.5, 954), (19, 964), (12, 969), (5, 970), (0, 970)]),
        (168, [(0, 930), (8, 931), (16, 936), (21, 947), (25.5, 966), (25, 979), (17, 985), (8, 987), (0, 987)]),
        (162, [(0, 934), (9, 935), (17, 941), (25, 954), (30.5, 974), (32.5, 992), (27, 1000), (14, 1006), (0, 1008)]),
        (156, [(0, 932.5), (9, 934), (18, 941), (26, 954), (32, 974), (34, 994), (31, 1008), (18, 1020), (0, 1024)]),
        (148, [(0, 936), (10, 937.5), (19, 944), (27.5, 957), (33.5, 976), (35.5, 997), (33, 1012), (20, 1028), (0, 1034)]),
        (138, [(0, 937.5), (10, 939), (20, 946), (28.5, 960), (34.5, 978), (36.5, 1000), (35, 1017), (22, 1036), (0, 1043)]),
        (128, [(0, 936), (10, 938), (21, 946.5), (30, 963), (36, 981), (38, 1002), (37, 1020), (24, 1043), (0, 1051)]),
        (118, [(0, 941), (10, 943), (21.5, 950), (31, 965), (37, 983), (39, 1004), (38, 1022), (25, 1048), (0, 1058)]),
        (106, [(0, 945), (11, 947), (22, 952), (32, 964), (38, 984), (40, 1004), (39, 1024), (26, 1053), (0, 1064)]),
        (96, [(0, 948.5), (11, 952), (22, 957.5), (32, 967), (38, 984), (40, 1004), (39, 1024), (26, 1055), (0, 1067)]),
        (88, [(0, 951), (11, 953), (22, 957.5), (32, 967.5), (38, 984), (40, 1004), (39, 1024), (26, 1055), (0, 1067)]),
        (79, [(0, 948), (12, 949.5), (23, 954.5), (32.5, 965), (38, 983), (39.5, 1003), (38.5, 1024), (26, 1053), (0, 1065)]),
        (68, [(0, 956), (12, 957.5), (23, 962.5), (32.5, 972), (37.5, 988), (39, 1006), (38, 1024), (25, 1050), (0, 1061)]),
        (58, [(0, 965), (12, 966.5), (22, 971), (30.5, 980), (35, 994), (36, 1010), (35, 1026), (23, 1047), (0, 1056)]),
        (49, [(0, 973), (10, 974), (19, 978), (26.5, 986), (30, 998), (31, 1012), (29, 1026), (19, 1042), (0, 1049)]),
        (42, [(0, 983), (8, 984), (14, 987), (19, 993), (21.5, 1002), (22, 1012), (20, 1024), (13, 1034), (0, 1039)]),
        (38, [(0, 997), (4, 998), (7, 1000), (9, 1003), (10, 1007), (10, 1012), (9, 1018), (5, 1023), (0, 1025)]))])
    nose = kit.stack(slices([(124, 5, 938, 960), (121.5, 8.5, 929.5, 960), (118, 9.5, 926, 960), (114, 8.5, 929, 960), (108, 6.5, 933.5, 960), (100, 5, 940, 960), (92, 4, 947.5, 962), (87, 4, 951, 964)]), power=1.8)
    eyes = [kit.ball(P(s * 19.5, 967.5, 93), (X(11), X(11.5), X(8)), Matrix.Rotation(s * .3, 3, "Z")) for s in (1, -1)]
    neck = kit.stack(slices([(262, 30, 976, 1046), (232, 26, 978, 1036), (205, 25, 976, 1033), (185, 25, 973, 1031), (165, 25.5, 977, 1030), (145, 24, 985, 1028)]))
    ears = [kit.ball(P(s * 47.5, 1018, 118.5), (X(6), X(13.5), X(23)), Matrix.Rotation(s * -.45, 3, "Z") @ Matrix.Rotation(-.30, 3, "X") @ Matrix.Rotation(s * .16, 3, "Y")) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, *eyes, neck, *ears], kit.toon("skin", SKIN, SKIN_D, zone=kit.INK, line=.0014, zone_shade=kit.INK, shadow=True), voxel=.0021, soften=5)
    kit.calm_light(head, 55, .5)

    skin, N = tree_of(head), 300
    near, jaw = KDTree(N), kit.smooth([P(*p) for p in ((37, 1003, 137), (36, 1000, 148), (33.5, 995, 158), (31, 988, 164), (26, 976, 167.5), (20, 961, 172), (14, 947, 177), (7, 937, 181))], 300)
    for i, p in enumerate(jaw):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()

    def jawline(x, y, z):                                # ink along the edge of the jaw, thinning toward the chin
        _, i, d = near.find((abs(x), y, z))
        return max(0, d - .0011) + .0007 * i / N

    def below(low, slope, bend):                         # the neck under the jaw, down to a slanted curve
        def at(x, y, z):
            _, i, _ = near.find((abs(x), y, z))
            a, d, _ = px(x, y, z)
            return min(jaw[i][2] - z, z - Z(low - max(0, d - 971) * slope - (a / 20) ** 2 * bend)) if i > 60 else -.01
        return at
    kit.attribute(head, "zone", below(196, 1.2, 5))
    kit.attribute(head, "shadow", below(208, 1.35, 5))
    soften(head, "zone", 10)
    soften(head, "shadow", 12)
    kit.attribute(head, "line", jawline)
    add(head, ["head", "neck", "chest"], .012)
    g = head.vertex_groups.new(name="ink")                # no ink in the folds beside the nose and round the eyes
    for v in head.data.vertices:
        a, d, p = px(*v.co)
        away = math.hypot((a - 10) / 9, (p - 108) / 24) if d < 965 else 9
        away = min(away, .4 + max(0, math.hypot(a - 19.5, p - 93) - 14) / 7) if d < 975 else away
        ink = kit.smoothstep((away - .4) / .9)
        if d < 985:                                        # behind the mouth: the folds of the lips would show through the teeth
            ink *= 1 - .8 * kit.smoothstep((p - 112) / 7) * kit.smoothstep((172 - p) / 10) * kit.smoothstep((38 - a) / 9)
        g.add([v.index], ink, "REPLACE")
    return head, tree_of(kit.mesh("skull.tmp", skull, head.data.materials[0]))


EDGE = table([(40, 975), (45, 985), (46, 1004), (48, 1009), (52, 1013), (55, 1014), (60, 1010), (65, 1005), (70, 997), (72, 996), (77, 998), (83, 1000), (92, 1000), (103, 997), (111, 995), (112.5, 1000),
              (114, 1008), (120, 1016), (133, 1021), (145, 1021.5), (155, 1026), (163, 1031), (168, 1045)])          # side view: hair begins behind this depth
PEAK = table([(0, 47.5), (4, 46), (10, 44.5), (17, 44), (24, 45.5), (30, 49), (36, 55), (60, 55)])                   # front view: hair begins above this height
GROOVES = (-180, -104, -88, -74, -58, -42, -27, -13, 6, 19, 34, 49, 65, 80, 95, 180)                                  # degrees round the head, 0 = over the crown


def _hair(add, skull):
    """One combed volume. Strands are arcs from the peak on the forehead back to the point on the nape; grooves run between them."""
    bpy.data.objects.remove(bpy.data.objects["skull.tmp"])
    hull = kit.stack(slices([(16.5, 6, 994, 1006), (19, 20, 984, 1021), (25, 31, 977, 1036), (32, 40, 974, 1047), (40, 46, 973, 1056), (50, 51, 973, 1065), (60, 54.5, 973, 1073), (70, 56, 973, 1079), (80, 55.5, 975, 1082.5),
                             (90, 52.5, 978, 1083), (100, 49, 982, 1081), (110, 45.5, 986, 1075), (120, 42, 990, 1065), (130, 37, 995, 1055), (140, 31, 1000, 1046), (150, 24, 1005, 1039), (158, 16, 1010, 1035), (167, 5, 1018, 1031.5)]), n=90, m=96, power=2.1)
    hull = kit.BVHTree.FromPolygons(*hull)
    mid = P(0, 1016, 92)
    A, B = ((P(*p) - mid).normalized() for p in ((0, 950, 70), (0, 1031, 164)))
    half, at0 = (B - A) / 2, (A + B) / 2
    along, m = half.normalized(), -at0.normalized()       # the sphere centre lies on the crown side of the chord
    k, side = at0.length, Vector((1, 0, 0))
    rows, cols = 160, 720
    loops, line, shade, shine, thin = [], [], [], [], []
    for i in range(cols):
        deg = -180 + 360 * i / cols
        j = max(q for q in range(len(GROOVES) - 1) if GROOVES[q] <= deg)
        lo, hi = GROOVES[j], GROOVES[j + 1]
        f = math.radians(deg)
        w = m * math.cos(f) + side * math.sin(f)
        c = k * math.cos(f)
        r = math.sqrt(half.length ** 2 + c * c)
        a0 = math.atan2(-c, -half.length)                 # the arc over the crown side, from A to B
        a1 = math.atan2(-c, half.length)
        a0 += 2 * math.pi if a0 < a1 else 0
        for q in range(rows):
            t = .012 + .976 * q / (rows - 1)
            a = a0 + (a1 - a0) * t
            d = (at0 + along * r * math.cos(a) + w * (c + r * math.sin(a))).normalized()
            inner, outer = skull.ray_cast(mid, d)[0], hull.ray_cast(mid, d)[0]
            inner = (inner - mid).length if inner else X(30)
            outer = max((outer - mid).length if outer else inner, inner + X(1.5))
            x, dep, p = px(*(mid + d * inner))
            edge = max(PEAK(x)[0] - p, dep - EDGE(p)[0])
            ear = math.hypot((dep - 1018 + (p - 118) * .30) / 15.5, (p - 118) / 24) - 1
            edge = min(edge, ear * 16) if x > 25 else edge
            lip = kit.smoothstep((edge + 1.5) / 6)
            strand = kit.smoothstep(edge / 12) * kit.smoothstep((1 - t) / .22)      # relief fades at both ends
            wide = r * math.sin(math.pi * min(1, max(0, t))) * outer
            near = min(deg - lo, hi - deg)
            u = 2 * (deg - lo) / (hi - lo) - 1
            bump = -3.2 * strand * math.exp(-(near / 2.6) ** 2) + 1.3 * strand * (1 - u * u)
            loops.append(tuple(mid + d * ((inner - X(4)) * (1 - lip) + (outer + X(bump)) * lip)))
            gap = math.radians(near) * wide * 572          # px to the groove
            pen = 1.1 * kit.smoothstep(edge / 5) * math.sin(math.pi * min(1, t * 1.08)) ** .6
            sign = 1 if j % 2 else -1                      # changes only where the pen is
            line.append(X(sign * max(0, gap + 1.6 - 1.7 * pen)))
            low = (u + 1) / 2 if lo + hi > 0 else (1 - u) / 2  # 0 on the side of the lock toward the crown, 1 toward the ear
            dark = low - 1.0 + .22 * math.sin(math.pi * t) ** 2 + max(0, (abs(deg) - 72) / 60) * kit.smoothstep((t - .45) / .3) + .9 * kit.smoothstep((t - .87) / .13)
            shade.append(dark if edge > -2 else -1)
            shine.append(60 * (.10 - abs(low - .22) - 1.2 * max(0, abs(t - .46 - .05 * math.sin(j * 2.4)) - .10)) if abs(deg) < 80 else -9)
            thin.append(kit.smoothstep((edge + 2) / 5))
    f = [(i * rows + q, i * rows + q + 1, (i + 1) % cols * rows + q + 1, (i + 1) % cols * rows + q) for i in range(cols) for q in range(rows - 1)]
    f += [tuple(i * rows for i in range(cols)), tuple(i * rows + rows - 1 for i in range(cols))[::-1]]
    hair = kit.mesh("hair", (loops, f), kit.toon("hair", HAIR, HAIR_D, zone=SHINE, zone_shade=HAIR, line=.0014, shadow=True))
    for name, v in (("line", line), ("shadow", shade), ("zone", shine)):
        hair.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", v)
    soften(hair, "shadow", 6)
    soften(hair, "zone", 4)
    even = hair.modifiers.new("even", "SMOOTH")            # the hairline runs across the grid at a slant
    even.factor, even.iterations = .5, 5
    kit.bake(hair)
    kit.calm_light(hair, 40, .35)
    add(hair, ["head"], width=.0045)
    g = hair.vertex_groups.new(name="ink")
    for i, v in enumerate(thin):
        g.add([i], v, "REPLACE")


# ---------- face ----------

M = 41                                                     # points along each edge of the mouth and the eyes
RUN = [-math.cos(math.pi * i / (M - 1)) for i in range(M)]


def ring(top, low): return [(X(x), Z(z)) for x, z in [*top, *low[::-1]]]


def _face(h, head):
    face = Face(head)

    # The mouth: half width, height of the corners, middle of the upper lip, lower lip, edges of the two rows of teeth, squareness.
    MOUTH = dict(rest=(29, 122.5, 127.2, 149.6, 138, 138, 2.6), a=(29.5, 121.5, 126.5, 163, 139, 154, 2.8), e=(30, 121.5, 127, 155, 138.5, 144.5, 2.8), o=(24, 123.5, 126.5, 161, 137, 152.5, 2.4),
                 scared=(30, 124, 126.5, 149, 137.5, 137.5, 5), shout=(27, 128, 125.2, 170, 134.5, 163, 3.2), cold=(21, 137, 135.8, 136, 135.9, 135.9, 2))
    TALK = {("scared", "a"): (30, 124, 126.5, 160, 138, 150.5, 5), ("scared", "e"): (30.5, 123.5, 126.5, 154, 138, 143.5, 5), ("scared", "o"): (24, 125, 126.5, 159, 137, 151, 4),
            ("shout", "a"): (28, 128, 125, 173, 134.5, 166, 3.2), ("shout", "e"): (30, 126, 125.4, 162, 135, 152, 3.6), ("shout", "o"): (20, 134, 125.4, 170, 133, 164, 2.4),
            ("cold", "a"): (20, 137, 132, 148, 135, 147.5, 2.2), ("cold", "e"): (21, 137, 133.5, 142, 137, 141, 2.2), ("cold", "o"): (13, 137, 132, 146, 132.5, 145.8, 2)}

    def edges(m, grow=0.0):
        w, corner, top, low, up_, dn, p = m
        xs = [(w + 1.6 * grow) * u for u in RUN]
        t = [top - grow + (corner - top) * abs(u) ** 5 for u in RUN]
        b = [corner + (low + grow - corner) * max(0, 1 - abs(u) ** p) ** (1.8 / p) for u in RUN]
        return xs, t, [max(p_, q) for p_, q in zip(b, t)]

    def lips(m):
        xs, t, b = edges(m, 1.3)
        return ring(list(zip(xs, t)), [(x, z - .5) for x, z in zip(xs, b)])

    def inside(m):
        xs, t, b = edges(m, .2)
        return ring(list(zip(xs, t)), list(zip(xs, b)))

    def row_of(m):                                         # the teeth end before the corners, which stay dark
        xs, t, b = edges(m)
        near = lambda v: [float(np.interp(.94 * u, RUN, v)) for u in RUN]
        t = near(t)
        return [.94 * x for x in xs], t, [p + (q - p) * (1 - abs(u) ** 9 * .8) for p, q, u in zip(t, near(b), RUN)]

    def upper(m):
        xs, t, b = row_of(m)
        return ring(list(zip(xs, t)), [(x, max(t_, min(b_, m[4]))) for x, t_, b_ in zip(xs, t, b)])

    def lower(m):
        xs, t, b = row_of(m)
        return ring([(x, min(b_, max(t_, m[5]))) for x, t_, b_ in zip(xs, t, b)], list(zip(xs, b)))

    def tooth(u, row):                                     # a thin line between two teeth
        def at(m):
            xs, t, b = row_of(m)
            x, t_, b_ = (float(np.interp(u, RUN, v)) for v in (xs, t, b))
            a, c = (t_, max(t_, min(b_, m[4]))) if row == "up" else (min(b_, max(t_, m[5])), b_)
            w = .45 if c - a > 2 else 0
            return ring([(x - w, a + (c - a) * i / 6) for i in range(7)], [(x + w, a + (c - a) * i / 6) for i in range(7)])
        return at

    def bite(m):
        xs, t, b = row_of(m)
        w = .55 if m[4] - m[2] > 2 else 0
        z = [max(t_, min(b_, m[4])) for t_, b_ in zip(t, b)]
        return ring([(x, z_ - w) for x, z_ in zip(xs, z)], [(x, z_) for x, z_ in zip(xs, z)])

    def mouth(name, color, layer, shape):
        face.part(name, color, layer, mix={k: shape(v) for k, v in TALK.items()}, **{k: shape(v) for k, v in MOUTH.items()})
    mouth("mouth", kit.INK, 1, lips)
    mouth("throat", hexc("#200a0b"), 2, inside)
    mouth("teeth.up", hexc("#fbf8f1"), 4.5, upper)
    mouth("teeth.low", hexc("#f3eee4"), 4.5, lower)
    for i, u in enumerate((-.82, -.58, -.30, 0, .30, .58, .82)):
        for row in ("up", "low"):
            mouth(f"tooth{i}.{row}", hexc("#e0d9cd"), 5.6, tooth(u, row))
    mouth("bite", hexc("#a49c92"), 5.6, bite)

    def dent(z, w=8): return kit.stroke([(-X(w), Z(z)), (0, Z(z + .4)), (X(w), Z(z))], X(1.8))
    face.part("chin", hexc("#c9803f"), 1, rest=dent(155.5), a=dent(168.5, 7), e=dent(160.5), o=dent(166.5, 6), shout=dent(174.5, 6), scared=dent(154.8, 9), cold=dent(152, 7),
              mix={(m, k): dent(TALK[m, k][3] + 5.5 if m != "cold" else 153 + (TALK[m, k][3] - 142) * .5, 7) for m, k in TALK})

    # Eyes: half width, middle x, height of the corners, upper and lower lid.
    EYE = dict(rest=(9.6, 19.2, 93, 91, 96.5), scared=(10.8, 19.2, 91, 79.5, 100.5), shout=(10.6, 19.2, 92.5, 86.5, 98), cold=(9.4, 19.2, 93.6, 92.6, 96), blink=(9.4, 19.2, 94, 95.3, 95.4))
    SHUT = {(m, "blink"): EYE["blink"] for m in MOODS}

    def lids(e, x):
        w, cx, corner, top, low = e
        u = min(1, abs(x - cx) / w)
        if low - top > 20:                                 # wide open: a plain oval
            return corner + (top - corner) * (1 - u * u) ** .5, corner + (low - corner) * (1 - u * u) ** .5
        return corner + (top - corner) * (1 - u ** 2.2) ** .7, corner + (low - corner) * (1 - u ** 2.4) ** .8

    for s, k in ((1, "L"), (-1, "R")):
        def eye(name, color, layer, shape, **more):
            face.part(f"{name}.{k}", color, layer, mix={q: shape(v) for q, v in SHUT.items()}, **{q: shape(v) for q, v in EYE.items()}, **more)

        def almond(e, over=0.0, under=0.0, out=0.0):
            xs = [e[1] + e[0] * u for u in RUN]
            z = [lids(e, x) for x in xs]
            xs = [e[1] + (e[0] + out) * u for u in RUN]
            thick = [max(0, 1 - abs(u) ** 3) ** .6 for u in RUN]
            return ring([(s * x, a - over * (.35 + .65 * q)) for x, (a, _), q in zip(xs, z, thick)], [(s * x, b + under * (.4 + .6 * q)) for x, (_, b), q in zip(xs, z, thick)])
        round_ = lambda e: e[3] < 82
        eye("lash", kit.INK, 1, lambda e: almond(e, 2.2 if not round_(e) else 1.6, 1.3 if round_(e) else .35, 1.6))
        eye("white", hexc("#fbf8f2"), 2, almond)

        def iris(e, dx=0.0, r=None):
            r = r or (2.7 if round_(e) else 4.3)
            cz = 90.3 if round_(e) else 93.4
            pts = []
            for a in np.linspace(math.pi, 0, 12):
                x = 18.6 * s + dx + r * math.cos(a)
                hi, lo = lids(e, abs(x))
                pts.append((x, *(min(max(cz + q * r * math.sin(a), hi), lo) for q in (-1, 1))))
            return ring([(x, a) for x, a, _ in pts], [(x, b) for x, _, b in pts])
        eye("iris", hexc("#1b2530"), 3, iris, left=iris(EYE["rest"], 4.5), right=iris(EYE["rest"], -4.5))

        def glint(e, dx=0.0):
            w, z = (0, 95.3) if e[4] - e[3] < 1 else (.8, 89.2) if round_(e) else (1.1, 92.6)
            return kit.oval(X(18.6 * s + dx + 1.6 * (.6 if round_(e) else 1)), Z(z), X(w), X(w), 16)
        eye("glint", (1, 1, 1), 4, glint, left=glint(EYE["rest"], 4.5), right=glint(EYE["rest"], -4.5))

        def brow(inner, mid, peak, tip, dx=0.0):           # heights of its upper edge
            top = kit.smooth([(6, inner), (16, mid), (26 + dx, peak), (31.5 + dx, peak + 4.2), (35.5, tip)], 14)
            low = kit.smooth([(6.6, inner + 6.4), (17, mid + 6), (25.5 + dx, peak + 7), (30.5 + dx, peak + 8.6), (35.3, tip + .4)], 14)
            return ring([(s * x, z) for x, z in top], [(s * x, z) for x, z in low])
        face.part("brow." + k, BROW, 2, rest=brow(73.2, 70.2, 63.6, 78.5), up=brow(68, 64, 58, 73), down=brow(77.5, 73, 66, 79), scared=brow(58.5, 58, 62, 73, 1), shout=brow(80, 75, 66, 76), cold=brow(80, 77, 75, 84.5))

        def fold(z, bow, a=9.5, b=28.5): return kit.stroke([(s * X(a), Z(z + bow)), (s * X((a + b) / 2), Z(z)), (s * X(b), Z(z + bow))], X(1.1))
        face.part("crease." + k, hexc("#c47a3e"), 1, rest=fold(82.5, 5), scared=fold(74.5, 6), cold=fold(86, 3.5), shout=fold(80, 6))
        face.part("bag." + k, hexc("#c47a3e"), 1, rest=fold(100.5, -2.4, 11, 27), scared=fold(104.5, -2.8, 11, 27))
        face.part("socket." + k, hexc("#cd8245"), 1, rest=ring([(s * x, z) for x, z in kit.smooth([(5.5, 80), (8, 79), (12, 77), (18, 74)], 14)], [(s * x, z) for x, z in kit.smooth([(4.6, 84), (5.4, 89.5), (8.4, 87), (12, 80), (18, 74.8)], 14)]))
        # The smile digs a crease into the cheek.
        cheek = lambda pts, w=1.9: kit.stroke([(s * X(x), Z(z)) for x, z in pts], X(w))
        face.part("cheek." + k, hexc("#a85c2c"), 1, rest=cheek([(23, 118), (30, 118.2), (33.4, 121), (33.6, 127)]), scared=cheek([(24, 117.5), (31, 118), (34, 122), (34, 131)]),
                  shout=cheek([(17, 114), (24, 116.5), (29, 122), (31, 133)]), cold=cheek([(20, 121), (24, 125), (26, 130), (26.4, 135)], 1.1))
        face.part("nostril." + k, kit.INK, 2, rest=kit.stroke([(s * X(2.8), Z(116.4)), (s * X(5), Z(114.2)), (s * X(8), Z(115.8))], X(1.9)))
        face.part("wing." + k, hexc("#a85c2c"), 1, rest=kit.stroke([(s * X(9.2), Z(109.5)), (s * X(10.4), Z(113)), (s * X(8.6), Z(116.6))], X(1.2)))
        side = lambda pts: [(Y(d), Z(z)) for d, z in pts]
        face.part("shell." + k, hexc("#c0723c"), 1, side=s, rest=side([*kit.smooth([(1012, 110), (1017, 103.5), (1024, 101), (1028, 105), (1029, 111)], 14), *kit.smooth([(1027.5, 111), (1024, 107), (1019, 108), (1015, 111), (1013, 113)], 14)]))
        face.part("shell2." + k, hexc("#c0723c"), 1, side=s, rest=side([*kit.smooth([(1013, 112), (1018, 111), (1021, 116), (1018, 123), (1009, 127.5)], 14), *kit.smooth([(1008.5, 126), (1011, 122.5), (1014, 119), (1013, 116), (1012, 113)], 14)]))
        for i, pts in enumerate(([(1012, 114), (1012.5, 107), (1018, 101.5), (1025, 100.5), (1029, 106), (1029.5, 112)], [(1013, 111.5), (1019, 111.5), (1021, 117), (1018, 122.5)], [(1012, 114), (1014, 118.5), (1010, 123.5), (1008.6, 127)])):
            face.part(f"ear{i}.{k}", kit.INK, 2, side=s, rest=kit.stroke(side(pts), X(1.5)))
    face.part("under", hexc("#cd8245"), 1, rest=ring([(x, 114 - .02 * x * x) for x in np.linspace(-9, 9, 9)], [(x, 119.4 - .055 * x * x) for x in np.linspace(-9, 9, 9)]))
    wrinkle = lambda d, w=1.0: kit.stroke([(X(x), Z(z + d)) for x, z in ((-22, 59), (-10, 59.5), (0, 62.6), (10, 60.5), (20, 57), (27, 59))], X(w))
    face.part("wrinkle", hexc("#d98f50"), 1, rest=wrinkle(0), scared=wrinkle(-7, 1.6), cold=wrinkle(0, .1))
    for o in face.parts.values():
        h.skin(o, ["head"])
    return face


# ---------- suit ----------

BODY = ["hips", "spine", "chest"]
COAT = BODY + ["arm.L", "arm.R", "fore.L", "fore.R", "thigh.L", "thigh.R"]
TRUNK = {"hips": .12, "spine": .12, "chest": .12}
TORSO = [(588, 87, 918, 1062), (560, 82, 917, 1058), (530, 77, 916, 1054), (500, 72, 916, 1050), (470, 67, 916, 1049), (440, 61.5, 917, 1049), (420, 60, 917, 1050), (400, 62, 917.5, 1052), (375, 68, 918.5, 1056),
         (350, 77, 921, 1061), (320, 86, 928, 1068), (295, 94, 936, 1072), (275, 101, 946, 1072), (262, 104, 955, 1069), (253, 96, 961, 1064), (246, 80, 966, 1058), (237, 56, 973, 1053), (229, 38, 980, 1047), (222, 26, 987, 1038)]
INNER = table([(212, 26), (225, 30), (240, 31.5), (250, 31), (280, 28.5), (310, 23), (340, 15), (365, 6), (380, 0), (600, -60)])      # where shirt ends and lapel begins
SEAM = table([(250, 111), (262, 107), (290, 98.5), (330, 87), (345, 83)])
FRONT = table([(378, 0), (390, -4), (400, -4.5), (470, -4.3), (490, -3), (508, 0)])
WEDGE = table([(318, 92), (330, 87), (400, 43), (432, 66), (440, 80)])


def cut(o, geo):
    """Take a closed shape out of a closed mesh."""
    tool = kit.mesh("cut.tmp", geo, o.data.materials[0], False)
    b = o.modifiers.new("cut", "BOOLEAN")
    b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", tool
    bpy.context.view_layer.update()
    kit.bake(o)
    bpy.data.objects.remove(tool)


def pipe(a, b, r0, r1, m=40):
    """A tube with straight ends."""
    way = (b - a).normalized()
    u = way.cross(Vector((0, 1, 0))).normalized()
    w = way.cross(u)
    return kit.rings([[tuple(p + u * X(r) * math.cos(t) + w * X(r) * 1.15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)] for p, r in ((a, r0), (b, r1))])


def light_of(o):
    """The calm shading of a surface, to be lent to what lies on it."""
    tree = KDTree(len(o.data.vertices))
    n = [Vector() for _ in o.data.vertices]
    for l in o.data.loops:
        n[l.vertex_index] = Vector(o.data.corner_normals[l.index].vector)
    for v in o.data.vertices:
        tree.insert(v.co, v.index)
    tree.balance()

    def lend(to, reach=9):
        own = [v.normal.copy() for v in to.data.vertices]
        for v in to.data.vertices:
            _, i, d = tree.find(v.co)
            if d < reach:
                own[v.index] = n[i]
        to.data.shade_smooth()
        to.data.normals_split_custom_set_from_vertices(own)
    return lend


def plate(tree, pairs, lift, thick, across=8, step=3.0):
    """A piece of cloth lying on a surface, between two edges given as pairs of points."""
    rows = []
    for (a, b), (c, d) in zip(pairs, pairs[1:]):
        n = max(1, round(max((c - a).length, (d - b).length) / X(step)))
        rows += [(a.lerp(c, i / n), b.lerp(d, i / n)) for i in range(n)]
    rows.append(pairs[-1])
    up, down = [], []
    for a, b in rows:
        for j in range(across + 1):
            q = a.lerp(b, j / across)
            p, n = tree.find_nearest(q)[:2]
            if (q - p).dot(n) > X(lift):                   # a collar stands free of the surface
                p, n = q, Vector((q.x, (q.y - Y(1005)) * 1.2, X(12))).normalized()
            up.append(tuple(p + n * X(lift + thick)))
            down.append(tuple(p + n * X(lift)))
    k, r, m = across + 1, len(rows), len(up)
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(r - 1) for j in range(across)]
    rim = list(range(k)) + [i * k + across for i in range(1, r)] + [m - 1 - j for j in range(1, k)] + [i * k for i in range(r - 2, 0, -1)]
    return [Vector(up[i]) for i in rim + rim[:1]], (up + down, f + [tuple(i + m for i in q[::-1]) for q in f] + [(a, b, b + m, a + m) for a, b in zip(rim, rim[1:] + rim[:1])])


def _jacket(h, add):
    suit = kit.toon("jacket", SUIT, SUIT_D, zone=WHITE, line=.0013, zone_shade=WHITE_D, shadow=True)
    parts = [kit.stack(slices(TORSO), n=70, m=64, power=2.35)]
    for s in (1, -1):
        parts.append(kit.tube(path([(82, 1024, 278, 21, 37), (94, 1025, 291, 25, 39), (105, 1026, 325, 26, 37), (121, 1027, 360, 27, 34.5), (143, 1028, 392, 27, 33), (163, 1027, 418, 26.5, 32.5), (183, 1025, 450, 25, 31.5), (205, 1020, 489, 23.5, 29), (227, 1016, 530, 22, 26.5)], s), n=44, m=32))
        parts.append(kit.stack([(Z(z), s * X(cx), X(rx), Y(f), Y(b)) for z, cx, rx, f, b in ((312, 100, 20, 992, 1062), (290, 98, 18.5, 988, 1064), (268, 97, 15.5, 990, 1063), (258, 95, 14, 994, 1060), (254, 92, 11, 1000, 1055))], n=20, power=3.2))      # shoulder pad
    jacket = kit.blob("jacket", parts, suit, voxel=.0052, soften=4)
    # A flat place 14 cm wide on his right breast, for a sign.
    round_ = tree_of(jacket)
    spot = [round_.ray_cast(Vector((X(x), -1, Z(z))), Vector((0, 1, 0)))[0] for x in np.linspace(-68, -14, 9) for z in np.linspace(288, 342, 9)]
    centre = sum(spot, Vector()) / len(spot)
    e = Vector(np.linalg.svd(np.array(spot) - np.array(centre))[2][2])
    facing = e if e.y < 0 else -e
    upward = (Vector((0, 0, 1)) - facing * facing.z).normalized()
    across = upward.cross(facing)
    for v in jacket.data.vertices:
        q = v.co - centre
        if v.normal.y < .5 and abs(q.dot(facing)) < .08:
            far = max(abs(q.dot(across)), abs(q.dot(upward))) - .072
            a, _, p = px(*v.co)
            v.co -= facing * q.dot(facing) * kit.smoothstep(1 - far / .035) * kit.smoothstep((SEAM(p)[0] - a) / 6) * kit.smoothstep((-4 - v.co.x * 572) / 16)      # neither the sleeve nor the tie
    kit.calm_light(jacket, 45, .05)
    lend, solid = light_of(jacket), tree_of(jacket)
    # Below the lower button it is an open shell: hollow inside, rounded away in front, with a vent at the back.
    cut(jacket, kit.stack(slices([(z, rx - 5, f + 5, b - 5) for z, rx, f, b in [(620, 93, 918, 1066)] + TORSO[:3]] + [(505, 60, 930, 1038), (498, 30, 960, 1010)]), n=30, power=2.35))
    def prism(outline, d0, d1):
        n = len(outline)
        return [tuple(P(x, d, z)) for d in (d0, d1) for x, z in outline], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    away = [(0, 507), (2.4, 520), (5.2, 535), (9.5, 550), (16, 563), (25, 573), (35, 578.5), (45, 580.5), (100, 581), (100, 620)]
    away = [tuple(q) for q in kit.smooth(away[:-2], 40)] + away[-2:]
    cut(jacket, prism(away + [(-x, z) for x, z in away[:0:-1]], 880, 985))
    cut(jacket, prism([(100, 581), (100, 620), (-100, 620), (-100, 581)], 980, 1100))
    cut(jacket, prism([(.6, 500), (6.5, 620), (-6.5, 620), (-.6, 500)], 1025, 1100))
    for s in (1, -1):                                      # straight ends of the sleeves
        cut(jacket, pipe(P(s * 218, 1017, 515), P(s * 245, 1012, 565), 60, 60))
    lend(jacket, X(2.5))

    def between(v, z, a, b): return v + math.copysign(max(0, a - z, z - b), v)
    def lines(x, y, z):
        a, d, p = px(x, y, z)
        v = [between(a - SEAM(p)[0], p, 257, 306)]
        if d > 1015:
            v.append(between(x * 572, p, 224, 500))
        elif d < 975:
            v.append(between(x * 572 - FRONT(p)[0], p, 384, 507))
        if p > 507 and d < 985:                            # hem, rounded front edges, vent
            v.append((a - hem(p)[0]) * .5)
        if p > 507 and d > 1025:
            v.append((a - .6 - (p - 500) * .0492) * .5)
        if a > 30 or d > 985:
            v.append((581 - p) * .5)
        return X(nearest(*v))
    hem = table([(z, x) for x, z in away[:-2]])
    def opening(x, y, z):
        a, d, p = px(x, y, z)
        return min(X(INNER(p)[0] + max(0, min(4, (340 - p) / 15)) - a), Y(1000) - y)   # a little under the lapel
    def under_arm(x, y, z):
        a, d, p = px(x, y, z)
        return min(X(a - WEDGE(p)[0]), X(89 - a), Z(318) - z) if p < 440 else -.02
    for name, fn in (("line", lines), ("zone", opening), ("shadow", under_arm)):
        kit.attribute(jacket, name, fn)
    add(jacket, COAT, .02, thick=TRUNK)

    pen = kit.flat("pen", kit.INK, glow=True)
    def on(o, width=.0035, bones=COAT):                   # things that lie on the jacket move and shine like it
        lend(o)
        return add(o, bones, .02, width, TRUNK)
    def piece(name, pairs, mat, lift, thick, line=1.0):    # cloth on cloth, with an inked rim
        rim, geo = plate(solid, pairs, lift, thick)
        o = kit.mesh(name, geo, mat, False)
        lend(o)
        o.visible_shadow = False
        h.skin(o, COAT, .02, TRUNK)
        edge = kit.mesh(name + ".rim", kit.tube([(*p, X(line), X(line)) for p in rim], n=len(rim) * 2, m=8, wide=(.35, .5, .8)), pen)
        edge.visible_shadow = False
        h.skin(edge, COAT, .02, TRUNK)
        return o
    def fx(x, z):                                          # the point of the front under (x, z)
        return solid.ray_cast(Vector((X(x), -1, Z(z))), Vector((0, 1, 0)))[0]
    # Collar and lapels: one strip from the nape over the shoulders down to the button, with a notch.
    half = [(P(0, 1042, 207), P(0, 1053, 227)), (P(16, 1039, 209), P(26, 1050, 228)), (P(27, 1031, 213), P(43, 1041, 232)), (P(32, 1014, 220), P(51, 1021, 237)), (P(33, 1000, 228), P(54, 1003, 245)), (P(32.5, 984, 238), P(57, 985, 253))]
    half += [(fx(a, z), fx(b, q)) for a, z, b, q in ((31.2, 250, 60, 258), (30.6, 258, 49, 262.5), (29.8, 266, 63, 271.5), (28.5, 280, 60, 284), (23, 310, 48, 316), (15, 340, 30, 350), (6.5, 364, 11.5, 377), (.2, 379, 1, 390))]
    flip = lambda p: Vector((-p.x, p.y, p.z))
    cloth = kit.toon("lapel", SUIT, SUIT_D)
    lapel = tree_of(piece("lapel", [(flip(a), flip(b)) for a, b in half[:0:-1]] + half, cloth, .7, 1.8))
    kit.ink_outline(bpy.data.objects["lapel"], .0035)
    # Pocket flaps, from the front round to the side.
    for s, k in ((1, "L"), (-1, "R")):
        ring_ = [math.radians(a) for a in np.linspace(27, 88, 12)]
        def edge(z): return [solid.ray_cast(P(0, 985, z), Vector((s * math.sin(a), -math.cos(a), 0)))[0] for a in ring_]
        piece("flap." + k, list(zip(edge(460), edge(487))), cloth, .8, 2.4)
    def circle(p, n, radius):                              # ink round a thing that sits on the cloth
        u = n.cross(Vector((0, 0, 1))).normalized()
        w = n.cross(u)
        c = kit.mesh("circle", kit.tube([(*(p + u * X(radius) * math.cos(t) + w * X(radius) * math.sin(t)), X(1), X(1)) for t in np.linspace(0, 2 * math.pi, 25)], n=60, m=8, wide=(.35, .5, .8)), pen)
        c.visible_shadow = False
        h.skin(c, COAT, .02, TRUNK)
    black = kit.toon("button", SHOE, SHOE_D)
    for z in (399, 455.5):
        p = fx(5, z)
        on(kit.mesh("button", kit.ball((p.x, p.y - X(1), p.z), (X(6.3), X(4.2), X(6.3))), black), .003, BODY)
        circle(p, Vector((0, -1, 0)), 6.4)
    p, n = lapel.ray_cast(Vector((X(49), -1, Z(277))), Vector((0, 1, 0)))[:2]
    n = n if n.y < 0 else -n
    turn = Vector((0, 0, 1)).rotation_difference(n).to_matrix()
    pin = kit.rings([[tuple(p + turn @ Vector((X(r) * math.cos(a), X(r) * math.sin(a), X(t)))) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)] for t, r in ((-1, 6.6), (0, 7.4), (2, 7.4), (3, 6.4), (3.3, .5))])
    add(kit.mesh("pin", pin, kit.toon("pin", ORANGE, ORANGE_D)), COAT, .02, .0032, TRUNK)
    circle(p + n * X(1), n, 7.9)

    # Shirt collar: a fold round the neck, higher at the back, with two points in front.
    loops, down = [], ((0, 4), (0, 0), (.10, 0), (.4, 0), (.7, 0), (1, 0))
    for i in range(61):
        row = []
        for j, (v, dz) in enumerate(down):
            a0 = .5 + 45 * v
            a = math.radians(a0 + (360 - 2 * a0) * i / 60)
            top = 213 + (8 * math.cos(a) + 8.5 * (1 - abs(math.sin(a))) if math.cos(a) > 0 else 16 * math.cos(a))
            low = top + 13 + 30 * max(0, math.cos(a)) + 6 * math.sin(a) ** 2
            z = top + dz if j < 2 else top + (low - top) * v
            out = (0, .4, 1.4, 2, 2.6, 3)[j]
            q = P((26.3 + out) * math.sin(a), 1005 - (29.5 + out) * math.cos(a), z)
            if j > 1 and math.cos(a) > 0:
                hit = fx(q.x * 572, z)
                if hit and hit.z < 9:
                    q.y = min(q.y, hit.y - X(4.2))
            row.append(q)
        loops.append(row)
    m = len(down)
    f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(60) for j in range(m - 1)]
    white = kit.toon("shirt", WHITE, WHITE_D)
    collar = kit.mesh("collar", ([tuple(q) for r in loops for q in r], f), white)
    t = collar.modifiers.new("thick", "SOLIDIFY")
    t.thickness, t.offset = X(1.6), 0
    kit.bake(collar)
    kit.calm_light(collar, 8, .2)
    add(collar, ["chest", "neck"], .05, .0032)
    # Tie.
    silk = kit.toon("tie", ORANGE, ORANGE_D)
    blade = [(fx(-w, z), fx(w, z)) for z, w in ((250, 6), (257, 7), (270, 10), (300, 14.5), (318, 16.3), (330, 14.2), (352, 8), (368, 2.2), (374, .4))]
    piece("tie", blade, silk, 2.5, 3)
    piece("knot", [(fx(-w, z), fx(w, z)) for z, w in ((229.5, 7.5), (235, 12.4), (241, 13.2), (250, 10), (258, 7.4))], silk, 4.5, 4.5)

    draw = Face(jacket)
    def fold(name, pts, w, bones=COAT, c=FOLD, blunt=1.0):
        h.skin(draw.part(name, c, 1, rest=kit.stroke([(X(x), Z(z)) for x, z in pts], X(w), blunt=blunt)), bones, .02, TRUNK)
    for i, z in enumerate((399, 455.5)):
        fold(f"hole{i}", [(11, z), (14, z), (17, z)], 1.6, BODY, kit.INK, 3)
    for s, k in ((1, "L"), (-1, "R")):
        for i, (pts, w) in enumerate((([(97, 301), (110, 305), (123, 311)], 5), ([(112, 358), (134, 369), (150, 383)], 5), ([(103, 352), (113, 366), (128, 386)], 5), ([(138, 420), (152, 409), (172, 402)], 6), ([(172, 470), (180, 462), (190, 457)], 4))):
            fold(f"fold{i}.{k}", [(s * x, z) for x, z in pts], w, ["chest", "arm." + k, "fore." + k])
    for s, k in ((1, "L"), (-1, "R")):
        cuff = pipe(P(s * 208, 1019, 497), P(s * 225, 1015.5, 528), 19, 19.5)
        add(kit.mesh("cuff." + k, cuff, white, False), ["fore." + k], width=.0035)

    # The place for a sign: flat on his right breast, facing out.
    h.sticker = bpy.data.objects.new("sticker", None)
    bpy.context.collection.objects.link(h.sticker)
    h.sticker.empty_display_size = .07
    world = Matrix.Translation(centre + facing * X(6.8)) @ Matrix((across, upward, facing)).transposed().to_4x4()
    bone = h.rig.data.bones["chest"]
    h.sticker.parent, h.sticker.parent_type, h.sticker.parent_bone = h.rig, "BONE", "chest"
    h.sticker.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted() @ world


def _legs(h, add):
    legs = [kit.stack(slices([(604, 10, 965, 1020), (596, 44, 942, 1040), (586, 74, 933, 1047), (560, 76, 932, 1047), (520, 68, 930, 1042), (480, 58, 930, 1040), (462, 50, 935, 1034)]), power=2.4)]
    LEG = [(560, 39, 34, 933, 1046), (590, 39.5, 36, 932, 1048), (630, 42, 35.5, 938, 1044), (700, 47.5, 31.5, 948, 1039), (750, 50.5, 28.5, 957, 1036), (800, 53, 26.5, 967, 1036), (840, 56, 26.5, 973, 1043), (880, 58.5, 27, 978, 1052),
           (950, 61.5, 24.7, 984, 1052), (1000, 63, 24, 986.5, 1051), (1035, 65, 24.5, 987, 1052), (1073, 68, 25.5, 980, 1055)]
    for s in (1, -1):
        legs.append(kit.stack([(Z(z), s * X(cx), X(rx), Y(f), Y(b)) for z, cx, rx, f, b in LEG[::-1]], n=70, power=2.15))
    pants = kit.blob("trousers", legs, kit.toon("trousers", SUIT, SUIT_D, line=.0009, shadow=True), voxel=.0055, soften=4)
    kit.calm_light(pants, 40)
    crease = table([(585, 39.5), (700, 49), (800, 60), (900, 67), (1070, 74)])
    hollow = table([(560, 0), (600, 14), (690, 28), (798, 48), (812, 34), (842, 49), (895, 32), (930, 34), (1005, 60), (1050, 45), (1080, 44)])

    def lines(x, y, z):
        a, d, p = px(x, y, z)
        return X(a - crease(p)[0]) if d < 1000 and p > 560 else .02
    def inner(x, y, z):                                    # the shade on the inside of the legs
        a, d, p = px(x, y, z)
        return X(hollow(p)[0] - a) if p > 575 else -.02
    kit.attribute(pants, "line", lines)
    kit.attribute(pants, "shadow", inner)
    add(pants, ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"], .025)
    leather = kit.toon("shoe", SHOE, SHOE_D)
    for s, k in ((1, "L"), (-1, "R")):
        way = Vector((.31, -.95, 0)).normalized()
        out = Vector((.95, .31, 0)).normalized()
        def at(a, w, z):
            p = Vector((56, 1054, 0)) + way * a + out * w
            return s * X(p.x), Y(p.y), Z(z)
        upper = [kit.tube([(*at(a, w, z), X(r), X(q)) for a, w, z, r, q in ((20, 0, 1098, 17, 21), (55, 0, 1094, 17, 26), (88, 1, 1101, 21, 19), (115, 1.5, 1108, 24, 12.5), (138, 1.5, 1110, 22, 11), (150, 1, 1112, 17, 9))], wide=(.95, s * .31, 0)),
                 kit.stack([(Z(z), at(a, 0, 0)[0], X(r), at(a, 0, 0)[1] - X(q), at(a, 0, 0)[1] + X(q)) for z, a, r, q in ((1112, 28, 18, 25), (1090, 30, 17, 25), (1062, 30, 15, 22))], n=16)]
        shoe = kit.blob("shoe." + k, upper, leather, voxel=.0045, soften=3)
        for v in shoe.data.vertices:
            v.co.z = max(v.co.z, Z(1123))
        kit.calm_light(shoe, 10)
        add(shoe, ["foot." + k])
        rim = [(0, 0), (3, 11), (18, 17), (55, 17), (95, 25), (125, 28), (148, 22), (162, 10), (166, 0), (161, -12), (146, -21), (122, -24.5), (95, -22), (55, -16), (18, -17), (3, -11), (0, 0)]
        edge = kit.smooth(rim, 70)[:-1]
        heel = [(a, w) for a, w in edge if a < 54]
        rubber = kit.toon("sole", hexc("#232226"), hexc("#141316"))
        add(kit.mesh("sole." + k, kit.rings([[at(a, w, z) for a, w in edge] for z in (1130, 1125.5, 1119.5)]), rubber, False), ["foot." + k], width=.0035)
        add(kit.mesh("heel." + k, kit.rings([[at(a, w * 1.03, z) for a, w in heel] for z in (1131, 1122, 1111)]), rubber, False), ["foot." + k], width=.0035)
        # Cap seam and laces.
        draw = Face(shoe)
        front = lambda pts: [(p[0], p[2]) for p in (at(*q) for q in pts)]
        for i, pts in enumerate(([(118, -20, 1108), (118, 0, 1096), (118, 20, 1108)], [(88, -9, 1091), (88, 0, 1089), (88, 9, 1091)], [(80, -9, 1085), (80, 0, 1083), (80, 9, 1085)])):
            if not i:
                h.skin(draw.part(f"shine.{k}", hexc("#7d7b80"), 1, rest=kit.stroke(front([(136, -14, 1104), (139, -4, 1101), (138, 8, 1102)]), X(3.4))), ["foot." + k])
            h.skin(draw.part(f"lace{i}.{k}", hexc("#0f0f11"), 1, rest=kit.stroke(front(pts), X(1.6), blunt=2)), ["foot." + k])


def _hands(h, add):
    for s, k in ((1, "L"), (-1, "R")):
        o, w, m, d = _palm(h, k)
        def at(a, b, c, r, q): return (*(o + w * X(a) + m * X(b) + d * X(c)), X(r), X(q))
        skin = kit.toon("skin.hand", SKIN, SKIN_D)
        palm = [kit.tube([at(-16, 0, 0, 17, 13), at(4, 0, 0, 18, 13), at(24, 0, 0, 23.5, 13), at(46, -1, 0, 26, 11), at(62, -1, 0, 24.5, 8)], n=40, wide=m),
                kit.tube([at(4, 11, 2, 11, 11), at(20, 21, 3, 12, 11), at(36, 27, 5, 9.6, 9.6)])]
        hand = kit.blob("hand." + k, palm, skin, voxel=.003, soften=3)
        kit.calm_light(hand, 12)
        add(hand, ["hand." + k], width=.004)
        fingers = []
        for i, (b, l, fan) in enumerate(((19.5, 62, .05), (6.6, 72, .01), (-6.4, 66, -.03), (-18.6, 50, -.09))):
            a, c, pts = 60 - abs(b) * .25, 1.0, [at(38, b, -1, 6.6, 7)]
            pts.append(at(a, b, c, 7, 7))
            for part, bend in ((.45, .12 + i * .05), (.32, .36 + i * .07), (.23, .55 + i * .08)):
                step = l * part * math.cos(bend)
                a, b, c = a + step * math.cos(fan), b + step * math.sin(fan), c + l * part * math.sin(bend)
                pts.append(at(a, b, c, 7 - part * 1.4, 7 - part * 1.4))
            fingers.append(kit.tube(pts, m=16, wide=m))
        fingers.append(kit.tube([at(20, 21, 3, 10, 10), at(38, 31, 6, 9.4, 9.4), at(56, 37, 10, 8.4, 8.4), at(77, 37, 15, 7.2, 7.2)], m=16))
        add(kit.mesh("fingers." + k, join(fingers), skin), ["hand." + k], width=.0028)


# ---------- movement ----------

def stand(h):
    """Aims of the reference drawing: arms spread, palms toward the body."""
    aims = {}
    for s, k in ((1, "L"), (-1, "R")):
        for b, part in (("fore.", .5), ("hand.", 1)):
            way = Vector(h.joints[b + k][1]) - Vector(h.joints[b + k][0])
            aims[b + k] = Quaternion((0, 1, 0), -s * .14 * (b == "hand.")) @ Quaternion(way.normalized(), -s * part * math.pi / 2)
    return aims
