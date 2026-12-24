"""Lunch Lady: measurements read off lunchlady/a.png (682 px = 1 m, all three views at one scale).

The dress hangs by itself: h.pose() also moves a net of cloth points over the legs, no extra call is needed.
Moods: rest is calm, face.set(one=1) lifts her left eyebrow. Ladle: hold(h) puts a new one in her right fist.
"""
import math

import bpy
import kit
import numpy as np
from heroes.primm import ribbon, soften
from heroes.windman import Stout, _palm, clean_shadow, join, show_fist, tree_of
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

SKIN, SKIN_D, GREEN, GREEN_D, WHITE, WHITE_D = map(hexc, ("#f4ab6c", "#ab6d38", "#aec584", "#6c7d4b", "#f2eae5", "#aaa19c"))
HAIR, HAIR_D, NET, NET_D = map(hexc, ("#848284", "#5b595c", "#f4eeea", "#b9b2af"))
MIDDLE = 1010                              # side view: the px that lies at y = 0


def S(p): return p / 682
def Y(p): return (p - MIDDLE) / 682        # side view, depth
def Z(p): return (1125 - p) / 682          # height
def P(x, y, z): return Vector((S(x), Y(y), Z(z)))
def slices(rows): return [(Z(z), 0, S(rx), Y(f), Y(b)) for z, rx, f, b in rows]
def path(rows, s=1): return [(s * S(x), Y(d), Z(z), S(a), S(b)) for x, d, z, a, b in rows]


# ---------- the skirt: its shape, and the net of points that moves it ----------
_rows = kit.smooth([(452, 107, 909, 1082), (470, 112, 903, 1086), (500, 129, 895, 1103), (540, 148, 888, 1118), (600, 161, 882, 1127),
                    (700, 180, 877, 1133), (800, 193, 872, 1141), (912, 203, 869, 1149)], 400)
TORSO = np.array([(250, 90, 962, 1096), (270, 110, 946, 1107), (295, 118, 926, 1112), (320, 120, 905, 1114), (350, 122, 892, 1112), (385, 123, 888, 1103),
                  (410, 119, 893, 1094), (430, 116, 892, 1092), (466, 116, 892, 1092)], float)      # the dress above the belt: height, half width, front, back
AROUND, FIRST, STEP, LEVELS = 20, 462, 75, 7
ANGLES = np.arange(AROUND) * 2 * math.pi / AROUND
PHI = np.linspace(0, 2 * math.pi, 90, endpoint=False)
LEG = (("thigh.", ((0, 62), (.5, 64), (1, 60))), ("shin.", ((0, 60), (.4, 58), (.7, 42), (1, 38))), ("foot.", ((0, 40), (.6, 30))))
AIR = 15                                   # px between leg and cloth


def cut(p):
    """The skirt at a height: half width, front, back."""
    return [np.interp(p, _rows[:, 0], _rows[:, i]) for i in (1, 2, 3)]


def cloth(a, p, lift=0.0):
    """A point on the skirt: a = angle from her left side toward the back, p = height in px, lift = px outward."""
    rx, f, b = cut(p)
    c, s = math.cos(a), math.sin(a)
    x, y = (math.copysign(abs(v) ** (2 / 2.2), v) for v in (c, s))
    return P(x * (rx + lift), (f + b) / 2 + y * ((b - f) / 2 + lift), p - 8 * c * c * max(0, (p - 455) / 457) ** 3)


def _ring(p):
    """How far the skirt reaches at one height, for every direction PHI (px, from the middle of the ring)."""
    rx, f, b = cut(p)
    t = np.linspace(0, 2 * math.pi, 240)
    x, y = (np.sign(v) * np.abs(v) ** (2 / 2.2) * r for v, r in ((np.cos(t), rx), (np.sin(t), (b - f) / 2)))
    return (np.outer(np.cos(PHI), x) + np.outer(np.sin(PHI), y)).max(1)


def _reach(support):
    """Outline of a convex shape along ANGLES from its support function."""
    c = np.cos(ANGLES[:, None] - PHI[None])
    return np.where(c > .1, support[None] / np.maximum(c, .1), 1e9).min(1)


TRUNK = np.array([*TORSO[:-1], *_rows[_rows[:, 0] > 480]])      # dress and skirt in one table
RINGS = [_ring(FIRST + STEP * i) for i in range(LEVELS)]


class Cook(Stout):
    def pose(self, frame, aims, root=(0, 0, 0), turn=None):
        M = super().pose(frame, aims, root, turn)
        place = self._hang(frame, M)
        for k in "LR":
            arm = "arm." + k
            o = Matrix.Translation(M[arm].translation)
            swing = o @ self._free(M, k, place).to_matrix().to_4x4() @ o.inverted()
            for b in (arm, "fore." + k, "hand." + k):
                M[b] = swing @ M[b]
            b = self.rig.pose.bones[arm]                     # forearm and hand follow their parent
            b.matrix_basis = (M["chest"] @ self.rest["chest"].inverted() @ self.rest[arm]).inverted() @ M[arm]
            b.keyframe_insert("rotation_quaternion", frame=frame)
            b.keyframe_insert("location", frame=frame)
        return M

    def clear(self, aims):
        """Stout's rule bends every low arm outward, so motion.touch misses its point; _free only moves arms that really hit her."""
        return aims

    def _free(self, M, k, place):
        """The smallest swing of one arm from the shoulder that keeps forearm and hand out of the dress and apron."""
        top, hang, pivot, push = place
        chest = self.rest["spine"] @ M["spine"].inverted()
        o, points = M["arm." + k].translation, []
        size = (Vector(self.joints["fore." + k][1]) - Vector(self.joints["fore." + k][0])).length
        points += [(M["fore." + k] @ Vector((0, size * t, 0)) - o, r) for t, r in ((.2, 40), (.5, 38), (.8, 33), (1, 32))]
        wrist, along, up, palm = _palm(self, k)
        hand = M["hand." + k] @ self.rest["hand." + k].inverted()
        points += [(hand @ (wrist + (along * a + up * b + palm * c) * U) - o, r) for a, b, c, r in (             # palm, thumb and the bent fingers
            (25, 0, 0, 24), (50, 18, 0, 19), (50, -18, 0, 19), (62, 41, 14, 16), (85, 18, 12, 17), (85, -18, 14, 17), (106, 18, 26, 17), (112, 0, 28, 17), (90, -18, 34, 17))]
        radii = np.array([r for _, r in points], float)
        bend = np.array([[*row, row[0]] for row in push])
        inside, up_there = (np.array(m.to_3x3()) for m in (hang.inverted().to_matrix(), chest))

        def place_of(v):
            """Points in the resting body's space, in px from the middle of the trunk; and the trunk's half width, half depth there."""
            below = (v + np.array(o - top)) @ inside.T + np.array(pivot)
            above = (v + np.array(o)) @ up_there.T + np.array(chest.translation)
            h = 1125 - below[..., 2] * 682
            w = np.clip((h - 400) / 80, 0, 1)[..., None]     # above the belt the body turns with the spine
            a = below * w + above * (1 - w)
            h = 1125 - a[..., 2] * 682
            rx, f, b = (np.interp(h, TRUNK[:, 0], TRUNK[:, i]) for i in (1, 2, 3))
            thin = np.clip((h - 210) / 40, 0, 1)             # fades out at the neck
            return a[..., 0] * 682, a[..., 1] * 682 + MIDDLE - (f + b) / 2, h, rx * thin, (b - f) / 2 * thin

        v = np.array([q for q, _ in points])
        side = 80 if k == "L" else -80      # px: mostly sideways, else the push turns too fast when a hand passes the hip
        out = Quaternion()
        for _ in range(14):                                  # every touching point pushes, softly: no jumps from frame to frame
            now = v @ np.array(out.to_matrix()).T
            x, y, h, rx, ry = place_of(now)
            far = np.hypot(x, y) + 1e-6
            turn = np.arctan2(y, x) % (2 * math.pi) / (2 * math.pi) * AROUND
            c = turn.astype(int) % AROUND
            level = np.clip((h - FIRST) / STEP, 0, LEVELS - 1.001)
            l = level.astype(int)
            at = lambda l: bend[l, c] + (bend[l, c + 1] - bend[l, c]) * (turn - turn.astype(int))
            r = radii + 14 * np.clip(-y / far * 2, 0, 1) + np.maximum(0, at(l) + (at(l + 1) - at(l)) * (level - l))      # apron and pocket lie on the front
            edge = far / ((np.abs(x) / (rx + r)) ** 2.2 + (np.abs(y) / (ry + r)) ** 2.2) ** (1 / 2.2)
            deep = 4 * np.logaddexp(0, (edge - far) / 4)
            if deep.max() < .05:
                break
            n = np.stack([x + side, y, 0 * x], 1)
            n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6) @ np.array(hang.to_matrix()).T
            twist = np.cross(now, n)
            size2 = (twist ** 2).sum(1) + .01                # .01: an arm that points straight out gets no wild turn
            weight = deep ** 3 / (deep ** 3).sum()
            step = Vector((twist * (weight * S(deep) / size2 * np.sqrt(size2))[:, None]).sum(0))
            out = Quaternion(step, min(.3, step.length / .35)) @ out if step.length > 1e-7 else out
        return out

    def _hang(self, frame, M):
        """Cloth falls straight from the belt, goes round both legs and keeps its girth: what the knees push out, the sides give.
        shortcut: made for standing and walking, a seated pose needs cloth that lies on the thighs."""
        H = M["hips"] @ self.rest["hips"].inverted()
        lean = H.to_quaternion()
        hang = Quaternion((0, 0, 1), lean.to_swing_twist("Z")[1]).slerp(lean, .35)
        pivot = P(0, 1000, 470)
        top = H @ pivot
        push = np.zeros((LEVELS, AROUND))
        balls = []
        for k in "LR":
            for bone, radii in LEG:
                a, b = (Vector(p) for p in self.joints[bone + k][:2])
                for t in np.linspace(0, 1, 14):
                    q = hang.inverted() @ (M[bone + k] @ Vector((0, (b - a).length * t, 0)) - top) + pivot
                    balls.append((q.x * 682, q.y * 682 + MIDDLE, 1125 - q.z * 682, np.interp(t, *zip(*radii)) + AIR))
        balls = np.array(balls)
        for i in range(1, LEVELS):
            p = FIRST + STEP * i
            _, f, b = cut(p)
            r = np.sqrt(np.maximum(0, balls[:, 3] ** 2 - (balls[:, 2] - p) ** 2))
            on = r > 0
            if not on.any():
                continue
            legs = (np.outer(np.cos(PHI), balls[on, 0]) + np.outer(np.sin(PHI), balls[on, 1] - (f + b) / 2) + r[on]).max(1)
            soft = lambda k: 6 * np.logaddexp(RINGS[i] * k / 6, legs / 6)
            low, high = .78, 1.0
            for _ in range(12):
                k = (low + high) / 2
                low, high = (low, k) if soft(k).sum() > RINGS[i].sum() else (k, high)
            push[i] = _reach(soft(low)) - _reach(RINGS[i])
        drop = np.arange(LEVELS) * STEP + FIRST - 470.0
        for i in range(1, LEVELS):                          # cloth is straight from the belt to where it is pushed, and hangs down from there
            for j in range(1, LEVELS):
                if i != j:
                    push[i] = np.maximum(push[i], push[j] * (max(0, drop[i]) / drop[j] if i < j else .8 ** (i - j)))
        shape = push
        for ax in (0, 1):                                    # drape() averages neighbours: make up for the height that a peak loses
            q = np.pad(push, ((1, 1), (0, 0)), "edge") if ax == 0 else np.pad(push, ((0, 0), (1, 1)), "wrap")
            a, b = (q[:-2], q[2:]) if ax == 0 else (q[:, :-2], q[:, 2:])
            push = push + np.maximum(0, 2 * push - a - b) * .17
        for i in range(LEVELS):
            q = lean.slerp(hang, min(1, i / 2))
            for j, a in enumerate(ANGLES):
                n = f"skirt.{i}.{j}"
                rest = Vector(self.joints[n][0])
                out = Vector((math.cos(a), math.sin(a), 0)) * S(push[i, j])
                m = Matrix.Translation(top + q @ (rest + out - pivot)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-rest) @ self.rest[n]
                b = self.rig.pose.bones[n]
                b.matrix_basis = (H @ self.rest[n]).inverted() @ m
                b.keyframe_insert("rotation_quaternion", frame=frame)
                b.keyframe_insert("location", frame=frame)
        return top, hang, pivot, shape

    def drape(self, o):
        """Bind cloth to the net: every point follows the nine nearest net points, softly."""
        g, w = {}, lambda t: ((.5 - t) ** 2 / 2, .75 - t * t, (.5 + t) ** 2 / 2)
        for v in o.data.vertices:
            p = 1125 - v.co.z * 682
            _, f, b = cut(p)
            u = max(0, min(LEVELS - 1, (p - FIRST) / STEP))
            a = math.atan2(v.co.y - Y((f + b) / 2), v.co.x) / (2 * math.pi) * AROUND
            i, j = round(u), round(a)
            sums = {}
            for di, wi in zip((-1, 0, 1), w(u - i)):
                for dj, wj in zip((-1, 0, 1), w(a - j)):
                    n = f"skirt.{min(LEVELS - 1, max(0, i + di))}.{(j + dj) % AROUND}"
                    sums[n] = sums.get(n, 0) + wi * wj
            for n, x in sums.items():
                if n not in g:
                    g[n] = o.vertex_groups.new(name=n)
                g[n].add([v.index], x, "REPLACE")
        o.parent = self.rig
        o.modifiers.new("rig", "ARMATURE").object = self.rig


def shell(outer, inner):
    """A piece of cloth from two equal grids of points [row][column]."""
    n, m = len(outer), len(outer[0])
    q = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    k = n * m
    rim = list(range(m)) + [i * m + m - 1 for i in range(1, n)] + [k - 1 - j for j in range(1, m)] + [i * m for i in range(n - 2, 0, -1)]
    f = q + [tuple(i + k for i in c[::-1]) for c in q] + [(a, b, b + k, a + k) for a, b in zip(rim, rim[1:] + rim[:1])]
    return [tuple(p) for g in (outer, inner) for r in g for p in r], f


def hoops(o, axis, wide, rows):
    """Short band round an axis with flat ends: rows of (place along it, radius along `wide`, radius across)."""
    deep = axis.cross(wide)
    return kit.rings([[tuple(o + axis * q + wide * a * math.cos(t) + deep * b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)] for q, a, b in rows])


def build():
    J = {"hips": (P(0, 1008, 590), P(0, 1008, 480), None)}
    J["spine"] = (J["hips"][1], P(0, 1010, 370), "hips")
    J["chest"] = (J["spine"][1], P(0, 1026, 245), "spine")
    J["neck"] = (J["chest"][1], P(0, 1026, 195), "chest")
    J["head"] = (J["neck"][1], P(0, 1026, 40), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        J["arm." + k] = (P(s * 103, 1037, 280), P(s * 178, 1035, 411), "chest")
        J["fore." + k] = (J["arm." + k][1], P(s * 262, 1018, 520), "arm." + k)
        J["hand." + k] = (J["fore." + k][1], P(s * 313, 1010, 655), "fore." + k)
        J["thigh." + k] = (P(s * 62, 1008, 605), P(s * 85, 1008, 830), "hips")
        J["shin." + k] = (J["thigh." + k][1], P(s * 101, 1022, 1062), "thigh." + k)
        J["foot." + k] = (J["shin." + k][1], P(s * 118, 915, 1108), "shin." + k)
    for i in range(LEVELS):
        p = FIRST + STEP * i
        _, f, b = cut(p)
        for j, (a, r) in enumerate(zip(ANGLES, _reach(RINGS[i]))):
            at = P(r * math.cos(a), (f + b) / 2 + r * math.sin(a), p)
            J[f"skirt.{i}.{j}"] = (at, at + Vector((0, 0, .03)), "hips")
    h = Cook("lunchlady", J)
    h.ink = []
    m = {n: kit.toon(n, a, b) for n, a, b in (("skin", SKIN, SKIN_D), ("green", GREEN, GREEN_D), ("white", WHITE, WHITE_D), ("glove", WHITE, WHITE_D))}
    m["leg"] = kit.toon("leg", SKIN, SKIN_D, shadow=True)
    m["shoe"] = kit.toon("shoe", WHITE, WHITE_D, line=.0011)

    def add(o, bones, sharp=.022, width=.004, thick={}):
        h.drape(o) if bones == "skirt" else h.skin(o, bones, sharp, thick)
        h.ink.append((o, width))
        return o
    _head(h, add)
    _dress(h, add, m)
    _limbs(h, add, m)
    for o, w in h.ink:
        o.visible_shadow = o.name.startswith(("head", "dress", "net", "leg"))      # small pieces would only cast ragged specks
        kit.ink_outline(o, w)
    clean_shadow(bpy.data.objects["dress"], .012)
    clean_shadow(bpy.data.objects["head"], .025)
    show_fist(h, False)
    return h


# ---------- head ----------

def _head(h, add):
    # Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, before the ear, behind it, nape, back.
    skull = kit.contours([(Z(z), [(S(x), Y(y)) for x, y in pts]) for z, pts in (
        (214, [(0, 941), (10, 941), (18, 944), (24, 951), (27, 962), (26, 974), (20, 984), (10, 988), (0, 990)]),
        (208, [(0, 932), (14, 933), (25, 938), (32, 949), (36, 966), (37, 985), (32, 1000), (18, 1008), (0, 1010)]),
        (198, [(0, 929), (15, 930), (30, 936), (41, 948), (48, 971), (51, 997), (46, 1018), (26, 1030), (0, 1034)]),
        (186, [(0, 931), (15, 932.5), (32, 938), (48, 951), (55, 974), (58, 1003), (55, 1030), (32, 1050), (0, 1056)]),
        (172, [(0, 928.5), (15, 930.5), (33, 937), (51, 951), (61, 973), (63, 1003), (61, 1035), (38, 1063), (0, 1071)]),
        (155, [(0, 932), (15, 934), (33, 939), (51, 951), (61.5, 973), (64, 1003), (64, 1038), (42, 1070), (0, 1080)]),
        (140, [(0, 936), (15, 938), (33, 942), (50, 953), (60.5, 974), (64, 1003), (66, 1040), (46, 1076), (0, 1088)]),
        (122, [(0, 938.5), (15, 942), (32, 947), (47, 957), (57, 976), (61, 1003), (74, 1040), (50, 1080), (0, 1094)]),
        (100, [(0, 938), (15, 939), (31, 943), (44, 954), (51, 974), (63, 1003), (76, 1040), (52, 1082), (0, 1097)]),
        (78, [(0, 944), (15, 945.5), (30, 951), (39, 963), (47, 981), (61, 1008), (70, 1042), (50, 1080), (0, 1094)]),
        (60, [(0, 956), (14, 958), (28, 964), (42, 976), (54, 993), (60, 1015), (58, 1045), (42, 1072), (0, 1085)]),
        (44, [(0, 982), (10, 983), (20, 987), (28, 995), (34, 1007), (36, 1020), (32, 1038), (20, 1052), (0, 1060)]))])
    nose = kit.stack(slices([(152.5, 7, 931, 965), (149.5, 11, 925, 965), (145, 12.5, 922, 965), (140, 11.5, 923.5, 965), (134, 9, 928, 965), (128, 7, 933, 965), (120, 6, 938, 965), (112, 5, 941, 965)]), power=1.7)
    eyes = [kit.ball(P(s * 28, 957.5, 128), (S(15), S(13.5), S(12)), Matrix.Rotation(s * .3, 3, "Z")) for s in (1, -1)]
    neck = kit.stack(slices([(300, 40, 968, 1064), (260, 44, 972, 1066), (225, 45, 975, 1064), (190, 42, 985, 1060), (165, 36, 995, 1055)]))
    ears = [kit.ball(P(s * 71, 1040, 148), (S(8), S(16), S(24)), Matrix.Rotation(s * -.4, 3, "Z") @ Matrix.Rotation(s * .14, 3, "Y")) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, *eyes, neck, *ears], kit.toon("skin.head", SKIN, SKIN_D, zone=HAIR, line=.0011, zone_shade=HAIR_D, shadow=True), voxel=.0021, soften=3)
    kit.calm_light(head, 55, .5)

    edge = np.array([(62, 890), (66, 940), (68, 964), (77, 976), (94.5, 991), (114, 1005), (136, 1009), (145, 1014), (146, 1036), (161, 1044), (181, 1052), (191, 1064), (200, 1200)], float)

    def hair(x, y, z):
        a, d, p = abs(x) * 682, y * 682 + MIDDLE, 1125 - z * 682
        v = d - np.interp(p - 6 * max(0, 1 - a / 17), *edge.T)             # a small peak in the middle of the forehead
        if a > 65 and p > 118:
            v = min(v, 18 * (math.hypot((d - 1040) / 18, (p - 148) / 26) - 1))
        return S(v)
    kit.attribute(head, "zone", hair)
    soften(head, "zone", 3)
    jaw = [P(*p) for p in ((60, 1012, 178), (55, 1006, 192), (47, 994, 203), (36, 982, 209), (28, 965, 213.5), (15, 948, 214.5))]
    skin, N = tree_of(head), 300
    curve = kit.smooth(jaw, N)
    near = KDTree(N)
    for i, p in enumerate(curve):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()

    def under_chin(x, y, z):                                 # the neck, down to a soft curve
        _, i, d = near.find((abs(x), y, z))
        low = 232 - (x * 682 / 43) ** 2 * 18 - max(0, y * 682 + MIDDLE - 985) * .5
        return min(curve[i][2] - z, z - Z(low)) if i > 20 else -1
    kit.attribute(head, "shadow", under_chin)
    soften(head, "shadow", 12)
    kit.attribute(head, "line", lambda x, y, z: max(0, near.find((abs(x), y, z))[2] - .0007) + .0006 * near.find((abs(x), y, z))[1] / N)
    add(head, ["head", "neck", "chest"], .012)
    g = head.vertex_groups.new(name="ink")                   # no ink in the folds beside the nose and round the eyes
    for v in head.data.vertices:
        a, d, p = abs(v.co.x) * 682, v.co.y * 682 + MIDDLE, 1125 - v.co.z * 682
        away = math.hypot((a - 15) / 13, (p - 136) / 30) if d < 960 else 9
        away = min(away, .4 + max(0, math.hypot(a - 28, p - 128) - 18) / 9) if d < 966 else away
        g.add([v.index], kit.smoothstep((away - .4) / .9), "REPLACE")

    # Hairnet: a dome on a tilted rim (u along the rim from the forehead to the nape, n out of it), white strands over grey hair.
    dome = kit.smooth([(-1, 86, 80), (6, 92, 88), (20, 95, 90), (44, 88, 77), (64, 73, 61), (79, 56, 46), (89, 36, 29), (94.5, 17, 20), (96, 1, 1)], 150)
    m = 480
    turn = np.linspace(0, 2 * math.pi, m, endpoint=False)
    place = lambda x, u, n: tuple(P(x, 1027 + u * .655 + n * .755, 117 + u * .755 - n * .655))
    far = np.append(np.cumsum(np.hypot(np.diff(dome[:, 0]), np.diff(dome[:, 1:].mean(1)))[::-1])[::-1], 0)       # px from the pole
    bend = lambda t: 27 * math.sin(t) ** 2                    # the rim curves back over the ears
    loops, strand = [], []
    knots = lambda a, b, size: .11 - math.sin(math.pi * (a + b) / size) ** 2 * math.sin(math.pi * (a - b) / size) ** 2
    for (n, ru, rx), r in zip(dome, far):
        puff = 1 + .012 * math.sin(math.pi * min(1, r / far[0])) 
        loops.append([place(math.sin(t) * rx * puff * (1 + .012 * math.cos(11 * t)), -math.cos(t) * ru, n + bend(t) * (1 - max(0, n) / 96) ** 2) for t in turn])
        strand += [knots(r * math.sin(t), r * math.cos(t), 14.5) if r < far[0] - 9 else 1 for t in turn]
    look = kit.toon("net", HAIR_D, tuple(c * .6 for c in HAIR_D), zone=NET, zone_shade=NET_D, line=.0016)
    net = kit.mesh("net", kit.rings(loops), look)
    net.data.attributes.new("zone", "FLOAT", "POINT").data.foreach_set("value", [100 * q for q in strand])
    ball = lambda x, y, z: (math.hypot(x / S(46), (y - Y(1112)) / S(37), (z - Z(146)) / S(43)) - 1) * S(41)
    kit.attribute(net, "line", lambda *q: max(0, ball(*q) - .0016))              # ink where the bun sits on it
    add(net, ["head"], width=.0045)
    rim = [(*place(math.sin(t) * 80, -math.cos(t) * 87, bend(t)), S(4.2), S(4.2)) for t in np.linspace(0, 2 * math.pi, 73)]
    add(kit.mesh("rim", kit.tube(rim, n=240, m=12, wide=(.3, .755, .655)), kit.toon("rim", NET, NET_D)), ["head"], width=.0025)
    loops, strand = [], []
    tilt = Matrix.Rotation(math.radians(-78), 3, "X")         # the pole of the bun looks back
    for b in np.linspace(-1.55, 1.55, 90):
        for t in np.linspace(0, 2 * math.pi, 240, endpoint=False):
            v = Vector((math.cos(t) * math.cos(b), math.sin(t) * math.cos(b), math.sin(b)))
            r = (math.pi / 2 - b) * 44
            strand.append(knots(r * math.cos(t), r * math.sin(t), 14.5))
            v = tilt @ v
            loops.append(tuple(P(0, 1112, 146) + Vector((v.x * S(46), v.y * S(37), v.z * S(43)))))
    bun = kit.mesh("net.bun", kit.rings([loops[i:i + 240] for i in range(0, len(loops), 240)]), look)
    bun.data.attributes.new("zone", "FLOAT", "POINT").data.foreach_set("value", [100 * q for q in strand])
    kit.attribute(bun, "line", lambda *q: 1)
    add(bun, ["head"])

    # Wire glasses, no glass in them.
    wire = kit.flat("wire", hexc("#24262b"))
    depth = lambda x: 925 + max(0, abs(x) - 8) ** 1.6 * .036
    parts = [kit.tube([(*P(0 + x, depth(x), z), S(1.15), S(1.15)) for x, z in ((-10, 129), (-5, 126.8), (0, 126.2), (5, 126.8), (10, 129))], m=8)]
    for s in (1, -1):
        ring = [(s * 32 + 23 * math.cos(a), 133 + 17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)]
        parts.append(kit.tube([(*P(x, depth(x), z), S(1.15), S(1.15)) for x, z in ring], n=100, m=8, wide=(0, 1, 0)))
        parts.append(kit.tube([(*P(s * x, y, z), S(1.2), S(1.2)) for x, y, z in ((54.5, depth(54.5), 129), (61, 948, 127), (69, 965, 126), (72, 1000, 125.5), (77, 1030, 126))], n=40, m=8, wide=(0, 0, 1)))
    glasses = kit.mesh("glasses", join(parts), wire)
    glasses.visible_shadow = False
    h.skin(glasses, ["head"])

    # Face. Shapes: blink, a / e / o for speech, up / down for both brows, one for her left brow, left / right for the gaze.
    h.face = face = kit.Face(head)
    LID = 131
    for s, k in ((1, "L"), (-1, "R")):
        cx, cz = s * S(28), Z(128)
        squash = lambda o: [(x, Z(LID) + (z - Z(LID)) * .02) for x, z in o]
        eye = lambda rx, rz, dz=0: [(x, min(z, cz + S(2.8) - (x - cx) ** 2 / S(110) + dz)) for x, z in kit.oval(cx, cz, S(rx), S(rz))]
        lash = lambda rx: [(x, max(z, cz + S(.6) - (x - cx) ** 2 / S(60))) for x, z in eye(rx, 9, S(3))]
        face.part("lash." + k, kit.INK, 1, rest=lash(13.6), blink=[(x, Z(LID) + (z - cz) * .28) for x, z in lash(13.6)])
        face.part("white." + k, hexc("#f7f2ea"), 2, rest=eye(12, 6), blink=squash(eye(12, 6)))
        iris = [(x, min(z, cz + S(2.8))) for x, z in kit.oval(cx - s * S(.5), Z(127.5), S(5.4), S(5.6))]
        look = lambda d: [(x + S(d), z) for x, z in iris]
        face.part("iris." + k, hexc("#17110f"), 3, rest=iris, blink=squash(iris), left=look(4), right=look(-4))
        face.part("lid." + k, hexc("#b9733f"), 1, rest=kit.stroke([(cx - S(9), Z(117)), (cx, Z(113)), (cx + S(9), Z(117))], S(1.1)))
        face.part("bag." + k, hexc("#b9733f"), 1, rest=kit.stroke([(s * S(x), Z(z)) for x, z in ((15, 138), (19, 140), (24, 141))], S(1.1)))
        brow = lambda a, b, c: [(s * S(x), Z(z)) for x, z in [*kit.smooth([(14, a - 4), (22, (a + b) / 2 - 5), (31, b - 4), (40, (b + c) / 2 - 3), (47.5, c)], 14),
                                                              *kit.smooth([(47, c + 1), (39, (b + c) / 2 + 1.8), (30, b + 4), (22, (a + b) / 2 + 4), (14, a + 4)], 14)]]
        lifted = {"one": brow(99, 95, 104)} if k == "L" else {}
        face.part("brow." + k, hexc("#1f1b1c"), 2, rest=brow(103, 101, 108.5), up=brow(98.5, 95, 104), down=brow(106, 103, 108), **lifted)
        face.part("smile." + k, hexc("#a8663a"), 1, rest=kit.stroke([(s * S(x), Z(z)) for x, z in ((25.5, 170), (27.5, 177), (27, 184))], S(1.2)))
        shell = kit.smooth([(1032, 145), (1036, 139), (1043, 141), (1044, 150), (1038, 160), (1034, 159), (1036, 152), (1031, 148)], 28)
        side = lambda pts: [(Y(y), Z(z)) for y, z in pts]
        face.part("shell." + k, SKIN_D, 1, side=s, rest=side(shell))
        for i, pts in enumerate(([(1031, 145), (1036, 137), (1043, 138), (1046, 146)], [(1032, 146), (1036, 151), (1033, 158)])):
            face.part(f"fold{i}." + k, kit.INK, 2, side=s, rest=kit.stroke(side(pts), S(1.3), blunt=2))
        # Combed hair: strokes from the face back under the net.
        for i, (pts, w, c) in enumerate((([(980, 78), (1005, 82), (1034, 92)], 1.6, kit.INK), ([(992, 95), (1015, 101), (1048, 106)], 1.8, kit.INK), ([(1006, 113), (1028, 117), (1056, 121)], 1.6, kit.INK),
                                         ([(976, 68), (1000, 68), (1024, 76)], 1.4, HAIR_D), ([(1000, 104), (1026, 109), (1052, 113)], 3, HAIR_D), ([(985, 86), (1012, 92), (1038, 99)], 3, HAIR_D),
                                         ([(988, 74), (1008, 76), (1024, 82)], 1.6, hexc("#b4b2b3")), ([(1010, 96), (1026, 99), (1042, 101)], 1.6, hexc("#b4b2b3")),
                                         ([(1054, 160), (1064, 162), (1074, 160)], 1.5, kit.INK), ([(1058, 178), (1066, 178), (1075, 174)], 1.5, HAIR_D))):
            face.part(f"comb{i}." + k, c, 1, side=s, rest=kit.stroke(side(pts), S(w)))
        for i, (pts, w, c) in enumerate((([(7, 70), (13, 61), (22, 52)], 1.4, kit.INK), ([(22, 68), (33, 62), (42, 60)], 1.4, kit.INK), ([(12, 67), (17, 60), (24, 54)], 1.4, hexc("#b4b2b3")))):
            face.part(f"front{i}." + k, c, 1, rest=kit.stroke([(s * S(x), Z(z)) for x, z in pts], S(w)))
        face.part("nostril." + k, hexc("#3b1f12"), 2, rest=kit.stroke([(s * S(x), Z(z)) for x, z in ((3.5, 152.5), (7, 151), (11, 152.5))], S(2.4)))
    zm = Z(175)
    line = kit.stroke([(-S(21), Z(178)), (-S(9), Z(175.3)), (0, Z(175)), (S(9), Z(175.3)), (S(21), Z(178))], S(1.7))

    def opened(w, up, down):                                 # starts on the points of the closed line, so it opens instead of folding
        n = len(line) // 2
        xs = [-math.cos(math.pi * i / (n - 1)) for i in range(n)]
        arc = lambda x, r: S(r) * math.sqrt(max(0, 1 - x * x)) - S(1.8) * x * x
        return [(S(w) * x, zm + arc(x, up)) for x in xs] + [(S(w) * x, zm - S(1.8) * 2 * x * x - arc(x, down)) for x in xs[::-1]]
    face.part("mouth", hexc("#5a2016"), 3, rest=line, a=opened(16, 3, 11), e=opened(19, 2, 6), o=opened(10, 4, 8))
    face.part("chin", hexc("#b9733f"), 1, rest=kit.stroke([(-S(6), Z(184)), (0, Z(185)), (S(6), Z(184))], S(1.6)))
    face.part("under", hexc("#c07a45"), 1, rest=kit.stroke([(-S(9), Z(153)), (0, Z(156)), (S(9), Z(153))], S(4)))
    for o in face.parts.values():
        h.skin(o, ["head"])


# ---------- dress and apron ----------

def _dress(h, add, m):
    BODY, TRUNK = ["hips", "spine", "chest"], {"hips": .15, "spine": .165, "chest": .155, "arm.L": .05, "arm.R": .05}
    ALL = BODY + ["arm.L", "arm.R"]
    torso = kit.stack(slices([(466, 106, 911, 1081), (445, 106, 909, 1082), (430, 110, 903, 1086), *TORSO[6::-1], (236, 60, 974, 1084), (224, 38, 988, 1066)]), power=2.3)
    sleeve = [(88, 1037, 262, 30, 42), (112, 1037, 298, 40, 52), (145, 1037, 356, 44, 56), (165, 1037, 393, 45, 56)]
    dress = kit.blob("dress", [torso] + [kit.tube(path(sleeve, s)) for s in (1, -1)], kit.toon("dress", GREEN, GREEN_D, zone=SKIN, line=.0012, zone_shade=SKIN_D), voxel=.0055, soften=5)
    for v in dress.data.vertices:                            # sleeves end in a flat cut, inside the cuffs
        c = Vector((abs(v.co.x), v.co.y, v.co.z)) - P(172, 1037, 405)
        over = c.dot(Vector((.51, 0, -.86))) + S(5)
        if over > 0 and abs(v.co.x) > S(124):
            v.co -= Vector((math.copysign(.51, v.co.x), 0, -.86)) * over
    kit.calm_light(dress, 25)
    vee = np.array([(200, 62), (225, 52), (245, 34), (262, 15), (279, 0), (300, -20)], float)
    kit.attribute(dress, "zone", lambda x, y, z: min(S(np.interp(1125 - z * 682, *vee.T)) - abs(x), Y(985) - y))
    kit.attribute(dress, "line", lambda x, y, z: 1)
    add(dress, ALL, .02, thick=TRUNK)
    on = tree_of(dress)
    draw = kit.Face(dress)
    front = lambda x, z, out=0.0: on.ray_cast(P(x, -900, z), Vector((0, 1, 0)))[0] - Vector((0, S(out), 0))

    def lay(name, color, layer, pts, w=None, bones=BODY, on_=draw, blunt=1.0):
        o = on_.part(name, color, layer, rest=kit.stroke([(S(x), Z(z)) for x, z in pts], S(w), blunt=blunt) if w else [(S(x), Z(z)) for x, z in pts])
        h.drape(o) if bones == "skirt" else h.skin(o, bones, .02, TRUNK)
    for s, k in ((1, "L"), (-1, "R")):
        axis = Vector((s * .51, 0, -.86))
        cuff = hoops(P(s * 172, 1037, 405), axis, Vector((.86, 0, s * .51)), [(S(q), S(a), S(b)) for q, a, b in ((-26, 40, 50), (-25, 50, 61), (0, 50, 61), (1, 48.5, 59.5), (-3, 41, 51))])
        add(kit.mesh("cuff." + k, cuff, m["green"]), ["arm." + k])
        # Lapels: a small pointed flap under the collar.
        for layer, c, pts in ((1, kit.INK, ((21, 250), (35, 273.5), (3, 288), (-2, 279))), (2, GREEN, ((23.5, 254), (32, 272), (4, 285), (1, 280)))):
            p = [Vector(q) for q in pts]
            lay(f"lapel{layer}{k}", c, layer, [(s * q.x, q.y) for i in range(4) for q in [p[i].lerp(p[(i + 1) % 4], t / 6) for t in range(6)]])
        for i, (pts, w) in enumerate((([(131, 262), (128, 292), (120, 322)], 1.6), )):
            lay(f"seam{i}{k}", kit.INK, 1, [(s * x, z) for x, z in pts], w, ALL)
    for r, c, l in ((5, kit.INK, 3), (3.6, GREEN, 4)):
        lay(f"button{l}", c, l, [(r * math.cos(a), 295 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)])

    # Collar: from the fold round the neck down to its free edge, with a point in front on each side.
    fold = [front(24, 250, 5), front(33, 235, 6), P(42, 984, 217), P(47, 1010, 208), P(45, 1040, 203), P(30, 1064, 200), P(0, 1073, 199)]
    free = [front(70, 274, 6), front(73, 258, 6), P(73, 985, 243), P(76, 1014, 235), P(72, 1050, 233), P(46, 1084, 233), P(0, 1096, 233)]
    inner = [q + Vector((-.012 * q.x / .06, 0, -.012)) for q in fold]
    mirror = lambda c: [*c, *[Vector((-q.x, q.y, q.z)) for q in c[-2::-1]]]
    inner, fold, free = (kit.smooth(mirror(c), 81) for c in (inner, fold, free))
    grid = []
    for a, b, c in zip(inner, fold, free):
        row = [a] + [b + (c - b) * t + np.array((0, 0, S(5) * math.sin(math.pi * t))) for t in np.linspace(0, 1, 8)]
        for i in range(2, 9):                                # the cloth lies on the dress, never in it
            at, n = on.find_nearest(Vector(row[i]))[:2]
            if (Vector(row[i]) - at).dot(n) < S(5):
                row[i] = np.array(at + n * S(5))
        grid.append(row)
    v = [tuple(p) for r in grid for p in r]
    collar = kit.mesh("collar", (v, [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(80) for j in range(8)]), kit.toon("collar", GREEN, GREEN_D))
    t = collar.modifiers.new("thick", "SOLIDIFY")
    t.thickness, t.offset = .005, 0
    kit.bake(collar)
    add(collar, ["chest", "neck"], .05, .0035)

    # Skirt: closed cloth, outside down to the hem and back up inside.
    ring = lambda p, lift: [tuple(cloth(a, p, lift)) for a in np.linspace(0, 2 * math.pi, 160, endpoint=False)]
    down = np.linspace(456, 912, 80)
    skirt = kit.mesh("skirt", kit.rings([ring(p, 0) for p in down] + [ring(913, -2)] + [ring(p, -4) for p in down[::-1]]), kit.toon("skirt", GREEN, GREEN_D))
    add(skirt, "skirt")
    # An unseen lining casts the shadow: cloth that shades itself gets combed, ragged edges. It ends above the hem, the shade on the legs is drawn.
    loops = [ring(p, -14) for p in down[:-13]]
    lining = kit.mesh("skirt.lining", (kit.rings(loops)[0], kit.rings(loops)[1][:-2]), m["green"])
    lining.visible_camera = False
    h.drape(lining)

    # Apron: skirt part, pocket, bib, straps, band, bow.
    side = np.array([(456, 96, 0), (520, 119, 0), (600, 143, 0), (700, 158, 0), (856, 174, 0)], float)

    def panel(name, wide, z0, z1, low, high, mat, n=50, round_=0):
        """Cloth that lies on the skirt: half width as a function of height; lift from the skirt low..high px."""
        outer, inner = [], []
        for p in np.linspace(z0, z1, n):
            w = wide(p)
            if round_:
                w -= round_ * (1 - math.sqrt(1 - max(0, 1 - (z1 - p) / round_) ** 2))
            a = math.acos(min(1, (w / cut(p)[0])) ** 1.1)
            for g, lift in ((outer, high), (inner, low)):
                g.append([cloth(t, p, lift) for t in np.linspace(-a, a - math.pi, 61)])
        return add(kit.mesh(name, shell(outer, inner), mat), "skirt", width=.0042)
    apron = panel("apron", lambda p: np.interp(p, side[:, 0], side[:, 1]), 458, 855, 5, 10, kit.toon("apron", WHITE, WHITE_D))
    panel("pocket", lambda p: 100, 546, 680, 14, 19, kit.toon("pocket", WHITE, WHITE_D), round_=16)
    on_apron, on_pocket = kit.Face(apron), kit.Face(bpy.data.objects["pocket"])
    lay("hemline", hexc("#4a4543"), 1, [(-98, 571), (0, 573), (98, 571)], 1.3, "skirt", on_pocket, 9)
    for s in (1, -1):
        for i, (pts, w) in enumerate((([(82, 466), (90, 492), (99, 528)], 9), ([(70, 466), (74, 482), (80, 500)], 3))):
            lay(f"pleat{i}{s}", WHITE_D, 1, [(s * x, z) for x, z in pts], w, "skirt", on_apron)
    top = np.array([(304, 90), (340, 95), (375, 98), (410, 95), (440, 90)], float)
    outer, inner = [], []
    for p in np.linspace(304, 446, 40):
        w = np.interp(p, *top.T)
        o_, i_ = [], []
        for x in np.linspace(-w, w, 50):
            z = p + 4 * (x / 90) ** 2 * max(0, 1 - (p - 304) / 40)
            at, n = on.ray_cast(P(x, -900, z), Vector((0, 1, 0)))[:2]
            o_.append(at + n * S(7))
            i_.append(at + n * S(1))
        outer.append(o_)
        inner.append(i_)
    bib = add(kit.mesh("bib", shell(outer, inner), kit.toon("bib", WHITE, WHITE_D)), BODY, .02, .0035, TRUNK)
    on_bib = kit.Face(bib)
    lay("crease0", WHITE_D, 1, [(-76, 402), (-26, 396), (-46, 412), (-56, 424), (-52, 431), (-66, 431)], None, BODY, on_bib)
    lay("crease1", WHITE_D, 1, [(-6, 431), (30, 420), (56, 406), (79, 394), (74, 416), (66, 431)], None, BODY, on_bib)
    for s in (1, -1):
        hit = lambda x, y, z, way: on.ray_cast(P(s * x, y, z), Vector(way))[0]
        strap = [hit(x, -900, z, (0, 1, 0)) for x, z in ((76, 314), (78, 296), (80, 278), (82, 262))] + [hit(x, y, -900, (0, 0, -1)) for x, y in ((83, 1000), (83, 1030), (82, 1060))]
        strap += [hit(x, 2900, z, (0, -1, 0)) for x, z in ((79, 275), (73, 310), (65, 355), (57, 400), (50, 445))]
        add(kit.mesh("strap", ribbon(on, strap, S(27), S(3), 70, S(5.5)), m["white"]), ["chest", "spine", "hips"], .02, .0035, TRUNK)
    band = kit.stack(slices([(467, 113, 895, 1088), (466, 118, 890, 1092), (433, 117, 890, 1092), (432, 112, 895, 1088)]), n=16, m=72, power=2.2)
    add(kit.mesh("band", band, m["white"]), ["hips", "spine"], .03, .0035)
    for s in (1, -1):
        loop = [(4, 1096, 450, 7, 2), (30, 1100, 457, 13, 2), (54, 1103, 469, 20, 2), (64, 1112, 477, 21, 2), (56, 1124, 474, 20, 2), (32, 1122, 460, 13, 2), (5, 1106, 450, 7, 2)]
        add(kit.mesh("bow", kit.tube(path(loop, s), n=60, wide=(0, 0, 1)), m["white"]), ["hips"], width=.003)
        tail = [(s * 6 + 3, 1098, 456, 7, 2), (s * 11 + 3, 1110, 490, 11, 2), (s * 18 + 2, 1126, 540, 14, 2), (s * 25 + 2, 1139, 590, 16, 2), (s * 30 + 2, 1143, 624, 17, 2)]
        add(kit.mesh("tail", kit.tube(path(tail), n=50), m["white"]), "skirt", width=.003)
    add(kit.mesh("knot", kit.ball(P(0, 1106, 451), (S(11), S(8), S(15))), m["white"]), ["hips"], width=.003)


# ---------- legs, arms, hands ----------
U = .00166                                                   # one px of the hand drawing, metres
GRIP = (47, 17)                                              # where a handle runs through the fist: along, into the palm


def _limbs(h, add, m):
    h.open, h.fist = [], []
    for s, k in ((1, "L"), (-1, "R")):
        leg = kit.tube(path([(76, 1008, 720, 62, 66), (88, 1012, 830, 56, 60), (96, 1022, 915, 53, 58), (100, 1026, 960, 46, 51), (101, 1024, 1005, 33, 40), (101, 1023, 1045, 30, 37), (101, 1023, 1070, 29, 34)], s))
        leg = kit.mesh("leg." + k, leg, m["leg"])
        kit.attribute(leg, "shadow", lambda x, y, z: z - Z(944) - S(6) * math.cos((abs(x) - S(98)) / S(30)))
        add(leg, ["thigh." + k, "shin." + k, "foot." + k], .018)
        shoe = kit.blob("shoe." + k, [kit.tube(path([(108, 1040, 1082, 38, 28), (110, 1000, 1080, 42, 32), (115, 955, 1090, 49, 24), (117, 920, 1096, 48, 17), (117, 906, 1099, 42, 12)], s)),
                                      kit.tube(path([(103, 1026, 1092, 38, 42), (103, 1024, 1084, 36, 42)], s))], m["shoe"], voxel=.005, soften=3)
        for v in shoe.data.vertices:
            v.co.z = max(v.co.z, Z(1108))
        kit.calm_light(shoe, 10)
        add(shoe, ["foot." + k], width=.004)
        edge = kit.smooth([(105, 1075), (76, 1064), (68, 1030), (66, 985), (62, 940), (72, 905), (112, 886), (152, 900), (169, 935), (163, 985), (148, 1035), (138, 1064), (105, 1075)], 73)[:-1]
        sole = [[(s * S(105 + (x - 105) * f), Y(980 + (y - 980) * f), Z(z)) for x, y in edge] for z, f in ((1125, .02), (1125, .35), (1125, .7), (1125, .98), (1124, 1), (1102, 1.0), (1101, .98))]
        for loop in sole[:5]:                                # a low heel and a thick front: the arch does not touch the floor
            for i, (x, y, z) in enumerate(loop):
                loop[i] = (x, y, z + S(9) * math.exp(-((y - Y(1005)) / S(14)) ** 4))
        add(kit.mesh("sole." + k, kit.rings(sole), kit.toon("sole", WHITE, WHITE_D)), ["foot." + k], width=.0035)
        kit.attribute(shoe, "line", lambda x, y, z: y - Y(968) + max(0, Z(1084) - z) * 2)          # the seam over the instep

        arm = kit.tube(path([(163, 1035, 387, 31, 35), (174, 1034, 405, 35, 39), (193, 1031, 434, 37.5, 39), (214, 1027, 461, 34, 36), (240, 1021, 494, 26, 29), (256, 1018, 513, 20, 22)], s), n=48)
        add(kit.mesh("arm." + k, arm, m["skin"]), ["arm." + k, "fore." + k], .02, .004)

        # Gloves. Hand space: along the hand, toward the thumb, into the palm.
        o, w, up, d = _palm(h, k)
        def at(a, b, c, r, q): return (*(o + w * a * U + up * b * U + d * c * U), r * U, q * U)
        palm = [kit.tube([at(2, 0, 0, 20, 18), at(8, 0, 0, 22, 17), at(24, 0, 0, 26, 14), at(42, 0, 0, 26, 12), at(52, 0, 0, 24, 11)], wide=up),
                kit.tube([at(6, 10, 2, 12, 12), at(20, 22, 3, 12, 11), at(32, 25, 4, 9, 9)])]
        glove = kit.blob("glove." + k, palm, m["glove"], voxel=.0032, soften=3)
        kit.calm_light(glove, 12)
        add(glove, ["hand." + k, "fore." + k], .012, .0035)
        for i, (a, r) in enumerate(((-14, 26), (-3, 23))):
            roll = [(q * U, (r - e) * U, (r - e) * U) for q, e in ((a - 7, 5), (a - 6, 1), (a - 4, 0), (a + 4, 1), (a + 6, 3), (a + 7, 8))]
            add(kit.mesh(f"wrist{i}." + k, hoops(o, w, up, roll), m["glove"]), ["fore." + k, "hand." + k], .012, .0028)
        fingers = []
        for i, (b, l, fan) in enumerate(((19.5, 56, .05), (6.5, 63, .01), (-6.5, 59, -.03), (-18.5, 47, -.08))):
            a, c, pts = 60 - abs(b) * .22, 1.0, [at(38, b, -1.5, 7.6, 7.8)]
            pts.append(at(a, b, c, 7.5, 7.6))
            for part, bend in ((.45, .15 + i * .06), (.32, .42 + i * .08), (.23, .65 + i * .10)):
                along = l * part * math.cos(bend)
                a, b, c = a + along * math.cos(fan), b + along * math.sin(fan), c + l * part * math.sin(bend)
                pts.append(at(a, b, c, 7.5 - part * 2, 7.5 - part * 2))
            fingers.append(kit.tube(pts, m=16, wide=up))
        fingers.append(kit.tube([at(16, 21, 3, 10.5, 10.5), at(32, 32, 5, 9.6, 9.6), at(48, 39, 9, 8.6, 8.6), at(63, 41, 14, 7.4, 7.4)], m=16))
        h.open.append((k, add(kit.mesh("fingers." + k, join(fingers), m["glove"]), ["hand." + k], width=.0028)))
        grip = []
        for b in (20, 6.5, -7, -20):                         # four fingers round the handle
            pts = [at(46, b, -2, 7.6, 7.6)]
            for deg in (-55, -10, 40, 90, 140, 185):
                t = math.radians(deg)
                pts.append(at(GRIP[0] + 14.5 * math.cos(t), b, GRIP[1] + 14.5 * math.sin(t), 7.6, 7.6))
            grip.append(kit.tube(pts, m=16, wide=up))
        grip.append(kit.tube([at(14, 21, 3, 11, 11), at(28, 32, 14, 10, 10), at(42, 29, 30, 9, 9), at(50, 15, 41, 8, 8), at(52, 3, 42, 7, 7)], m=16))
        h.fist.append((k, add(kit.mesh("fist." + k, join(grip), m["glove"]), ["hand." + k], width=.0028)))


# ---------- the ladle ----------

def ladle():
    """A big steel ladle, 45 cm. Root empty: the handle runs along +Z with its hook at the bottom, the bowl opens toward -Y."""
    root = bpy.data.objects.new("ladle", None)
    bpy.context.collection.objects.link(root)
    root.empty_display_size = .03
    steel = kit.toon("steel", hexc("#c9ced2"), hexc("#7d858c"))
    R, low = .056, .055
    out, back = [], []
    for t in np.linspace(.02, math.pi / 2, 16):
        for loops, r in ((out, R), (back, R - .004)):
            loops.append([(math.cos(a) * r * math.sin(t), -low + low * math.cos(t) * r / R, .394 + math.sin(a) * r * math.sin(t)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    bowl = kit.mesh("ladle.bowl", kit.rings(out + back[::-1]), steel)
    lip = kit.mesh("ladle.lip", kit.tube([(math.cos(a) * R, -low, .394 + math.sin(a) * R, .0032, .0032) for a in np.linspace(0, 2 * math.pi, 41)], n=100, m=10, wide=(0, 1, 0)), steel)
    stem = [(0, -low + .004, .340, .010, .003), (0, -low + .010, .325, .0095, .0035), (0, -.022, .285, .008, .004), (0, 0, .235, .0075, .0045), (0, 0, .120, .0085, .0045), (0, 0, .040, .0095, .0045),
            (0, .004, .016, .009, .004), (0, .016, .005, .008, .004), (0, .027, .012, .007, .004), (0, .030, .026, .006, .004)]
    handle = kit.mesh("ladle.handle", kit.tube(stem, n=80, m=20), steel)
    for o, w in ((bowl, .003), (lip, .002), (handle, .0028)):
        o.parent = root
        o.visible_shadow = False                             # so near the apron it would be ragged
        kit.ink_outline(o, w)
    return root


def hold(h, along=.10):
    """Close her right fist round a new ladle, bowl on the thumb side. along: metres from the hook to the middle of the fist."""
    root = ladle()
    show_fist(h, True)
    o, w, up, d = _palm(h, "R")
    front = w                                                # the bowl opens away from the wrist
    turn = Matrix((up.cross(front), -front, up)).transposed()
    if turn.determinant() < 0:
        turn = Matrix((-up.cross(front), -front, up)).transposed()
    place = o + w * GRIP[0] * U + d * GRIP[1] * U - turn @ Vector((0, 0, along))
    bone = h.rig.data.bones["hand.R"]
    root.parent, root.parent_type, root.parent_bone = h.rig, "BONE", "hand.R"
    root.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted() @ (Matrix.Translation(place) @ turn.to_4x4())
    return root
