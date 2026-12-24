"""Tiebi's daughter, look c: measurements read off daughter/c.png (820 px = 1 m).

The skirt swings by itself: pose() leaves the legs room in it and lets it trail, frame after frame.
Moods: face.set(frame, happy=1 / worried=1 / amazed=1 / laughing=1). sign() is the family sign.
"""
import math

import bpy
import kit
import motion
from heroes.windman import clean_shadow, join, tree_of
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

SKIN, SKIN_D, NAVY, NAVY_D, HAIR, HAIR_D, RED, RED_D = map(hexc, ("#f69f50", "#ac5d39", "#2f3563", "#141728", "#382d2a", "#231c1b", "#e8453f", "#a32a28"))
SKIRT, SKIRT_D, TIGHTS, TIGHTS_D, SHOE, SHOE_D, WHITE, WHITE_D = map(hexc, ("#e99422", "#874f14", "#3a2f30", "#1c1719", "#b92d2d", "#7c1a1e", "#f1e2d0", "#c0a797"))


def S(p): return p / 820
def Y(p): return (p - 1005) / 820           # side view, depth
def Z(p): return (1094 - p) / 820           # height
def P(x, d, z): return S(x), Y(d), Z(z)     # x: from the middle, her left is +
def slices(rows): return [(Z(z), 0, S(rx), Y(f), Y(b)) for z, rx, f, b in rows]
def path(rows, s=1): return [(s * S(x), Y(d), Z(z), S(a), S(b)) for x, d, z, a, b in rows]


FLAPS = 12                                  # bones round the skirt


class Girl(kit.Hero):
    def clear(self, aims):
        """Keep hanging arms off the wide sweater, whatever the recorded person was built like."""
        out = dict(aims)
        body = aims.get("chest")
        body = body if isinstance(body, Quaternion) else Quaternion()
        for s, k in ((1, "L"), (-1, "R")):
            for bone, least in (("arm.", .40), ("fore.", .22), ("hand.", .10)):
                a = aims.get(bone + k)
                if a is None:
                    continue
                way = (Vector(self.joints[bone + k][1]) - Vector(self.joints[bone + k][0])).normalized()
                d = (a @ way) if isinstance(a, Quaternion) else Vector(a).normalized()
                loc = body.inverted() @ d
                hang, side = kit.smoothstep((-loc.z - .1) / .5), loc.x * s        # only arms that point down
                if hang and side < least + .15:                                    # soft floor, so the arm never jerks
                    side += (least + .15 * math.exp((side - least - .15) / .15) - side) * hang
                    rest = Vector((0, loc.y, loc.z)).normalized() * math.sqrt(1 - side * side)
                    new = body @ Vector((s * side, rest.y, rest.z))
                    out[bone + k] = d.rotation_difference(new) @ a if isinstance(a, Quaternion) else new
        return out

    def pose(self, frame, aims, root=(0, 0, 0), turn=None):
        aims = self.clear(aims)
        M = super().pose(frame, aims, root, turn)
        lifted = self.stand(M, aims) if self.floor is not None else None
        if lifted:
            M = super().pose(frame, lifted, root, turn)
        self.swing(frame, M)
        return M

    def stand(self, M, aims):
        """Her feet are long for her legs, so recorded steps would push the toes into the floor: lift those ankles, bend the knees."""
        out = {}
        for s, k in ((1, "L"), (-1, "R")):
            foot = M["foot." + k] @ self.rest["foot." + k].inverted()
            low = min((foot @ Vector(P(s * x, d, 1094))).z for x, d in ((60, 1064), (31, 948), (54, 903), (80, 899), (102, 906), (114, 924))) - self.floor
            if low > -.0005:
                continue
            hip, knee, ankle = (M[b + k].translation for b in ("thigh.", "shin.", "foot."))
            goal = ankle - Vector((0, 0, low))
            ways = kit.reach(hip, goal, (knee - hip).length, (ankle - knee).length, knee - (hip + ankle) / 2 + Vector((0, -.02, 0)))
            for b, old, new in zip(("thigh.", "shin."), (knee - hip, ankle - knee), ways):
                out[b + k] = old.rotation_difference(new) @ (M[b + k] @ self.rest[b + k].inverted()).to_quaternion()
            out["foot." + k] = foot.to_quaternion()
        return {**aims, **out} if out else None

    def swing(self, frame, M):
        """Tilt the flaps of the skirt: out of the way of the legs, and trailing the hips a little.

        Starts at rest when the frame before was not posed; posing a frame again gives the same result."""
        T = M["hips"] @ self.rest["hips"].inverted()
        R, dt = T.to_3x3(), 1 / 24
        here, yaw = T.translation.xy, T.to_quaternion().to_swing_twist("Z")[1]
        was = self.flow.get(frame - 1)
        if was:
            lag, speed, spin, turning = was["lag"].copy(), was["speed"].copy(), was["spin"], was["turning"]
            v = (here - was["at"]) / dt
            w = ((yaw - was["yaw"] + math.pi) % (2 * math.pi) - math.pi) / dt
            for _ in range(4):
                speed += (-90 * lag - 7 * speed) * dt / 4
                turning += (-90 * spin - 7 * turning) * dt / 4
                lag, spin = lag + speed * dt / 4, spin + turning * dt / 4
            speed -= .35 * (v - was["v"])
            turning -= .5 * (w - was["w"])
        else:
            lag, speed, spin, turning, v, w = Vector((0, 0)), Vector((0, 0)), 0.0, 0.0, Vector((0, 0)), 0.0
        legs = [(M[a + k].translation, M[b + k].translation, r) for k in "LR" for a, b, r in (("thigh.", "shin.", S(61)), ("shin.", "foot.", S(46)))]

        def hits(at, d):
            for t in (.45, .72, 1):
                q = at + d * t
                for a, b, r in legs:
                    u = min(1, max(0, (q - a).dot(b - a) / (b - a).length_squared))
                    if (q - a - (b - a) * u).length < r:
                        return True
            return False
        frames, tilt = [], []
        for i in range(FLAPS):
            a, b = (Vector(p) for p in self.joints[f"skirt.{i}"][:2])
            out = Vector((a.x, a.y, 0)).normalized()
            along = R @ (b - a)
            axis = (R @ Vector((0, 0, -1)).cross(out)).normalized()             # turning round it lifts the hem outward
            at = T @ a
            swung = lambda x: Quaternion(axis, x) @ along
            x = 1.7
            while x > 0 and not hits(at, swung(x)):                              # from far out inward, until cloth meets a leg
                x -= .1
            if x > 0:
                lo, hi = x, x + .1
                for _ in range(6):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if hits(at, swung(mid)) else (lo, mid)
                x = hi
            frames.append((along, axis))
            tilt.append(max(x, 0) if x < 1.65 else 0)
        tilt = [max(t, .55 * (tilt[i - 1] + tilt[(i + 1) % FLAPS]) / 2 + .2 * max(tilt[i - 1], tilt[(i + 1) % FLAPS])) for i, t in enumerate(tilt)]
        if was:
            tilt = [max(t, o * .72) for t, o in zip(tilt, was["tilt"])]           # falls back softly
        self.flow[frame] = dict(at=here, yaw=yaw, v=v, w=w, lag=lag, speed=speed, spin=spin, turning=turning, tilt=tilt)
        for i, (along, axis) in enumerate(frames):
            out = Vector((axis.y, -axis.x, 0))
            if out.dot(R @ Vector((*Vector(self.joints[f"skirt.{i}"][0]).xy, 0))) < 0:
                out = -out
            L = along.length
            push = max(-.08, min(.5, out.xy.dot(lag) / L))
            round_ = Vector((-out.y, out.x))
            side = max(-.3, min(.3, round_.dot(lag) / L + spin * .5))
            d = Quaternion(axis, max(tilt[i], tilt[i] * .6 + push)) @ along + Vector((*round_, 0)) * side * L
            b = self.rig.pose.bones[f"skirt.{i}"]
            base = M["hips"] @ self.rest["hips"].inverted() @ self.rest[b.name]
            q = along.rotation_difference(d)
            M[b.name] = Matrix.Translation(base.translation) @ (q.to_matrix() @ base.to_3x3()).to_4x4()
            b.matrix_basis = base.inverted() @ M[b.name]
            b.keyframe_insert("rotation_quaternion", frame=frame)


def build():
    J = {"hips": (P(0, 1003, 645), P(0, 1003, 565), None)}
    J["spine"] = (J["hips"][1], P(0, 1005, 460), "hips")
    J["chest"] = (J["spine"][1], P(0, 1012, 322), "spine")
    J["neck"] = (J["chest"][1], P(0, 1014, 262), "chest")
    J["head"] = (J["neck"][1], P(0, 1014, 90), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        p = lambda x, d, z: P(s * x, d, z)
        J["arm." + k] = (p(82, 1020, 360), p(142, 1016, 463), "chest")
        J["fore." + k] = (p(142, 1016, 463), p(200, 1008, 566), "arm." + k)
        J["hand." + k] = (p(200, 1008, 566), p(250, 1003, 670), "fore." + k)
        J["thigh." + k] = (p(40, 1003, 655), p(47, 1004, 828), "hips")
        J["shin." + k] = (p(47, 1004, 828), p(57, 1020, 1028), "thigh." + k)
        J["foot." + k] = (p(57, 1020, 1028), p(74, 920, 1051), "shin." + k)
    for i in range(FLAPS):
        a = 2 * math.pi * i / FLAPS
        ring = lambda z: (*skirt_ring(a, z), Z(z))
        J[f"skirt.{i}"] = (ring(642), ring(768), "hips")
    h = Girl("daughter", J)
    h.flow, h.floor = {}, 0.0                               # floor: height of the ground under the rig; None = feet go where the pose says
    ink = []

    def add(o, bones, sharp=.018, width=.0036, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o

    head = _head(add)
    _hair(add)
    _sweater(h, add)
    _skirt(h, add)
    _legs(add)
    _hands(add)
    h.face = _face(head)
    for o in h.face.parts.values():
        h.skin(o, ["head"])
    for o, w in ink:
        kit.ink_outline(o, w)
        n = o.name.split(".")[0]
        if n in ("head", "sweater", "tights", "arm"):
            clean_shadow(o, .014 if n in ("sweater", "head") else .007)
        elif n != "hair":                                   # small pieces would only cast ragged specks
            o.visible_shadow = False
    return h


# ---------- head ----------

class Drawings(kit.Face):
    """Face drawings that grow from a line inside them instead of one middle point, so a strongly curved line stays a line."""

    def part(self, name, color, layer, side=0, **shapes):
        p, m = next(iter(shapes.values())), 28               # which point lies across: ovals start at one end, strokes beside it
        self.across = min(([-i % m for i in range(m)], [m - 1 - i for i in range(m)]), key=lambda q: sum(math.dist(p[i], p[q[i]]) for i in range(m)))
        o = super().part(name, color, layer, side, **shapes)
        clear = bpy.data.materials.get("clear") or bpy.data.materials.new("clear")
        clear.use_nodes = True
        N, L = clear.node_tree.nodes, clear.node_tree.links
        N.clear()
        L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
        o.data.materials.append(clear)
        for f in o.data.polygons:
            f.material_index = int(0 in f.vertices)
        return o

    def _lay(self, outline, layer, n=7, side=0):
        out = []
        for k in range(n):
            ring = [tuple(a / 2 * (1 + k / (n - 1)) + b / 2 * (1 - k / (n - 1)) for a, b in zip(p, outline[j])) for p, j in zip(outline, self.across)]
            for x, z in (ring[:1] if k == 0 else []) + ring:
                at, way = (Vector((side * 5, x, z)), Vector((-side, 0, 0))) if side else (Vector((x, -5, z)), Vector((0, 1, 0)))
                hit = self.tree.ray_cast(at, way)[0]
                lift = .0015 + .001 * layer
                out.append(((hit.x if hit else 0) + side * lift, x, z) if side else (x, (hit.y if hit else 0) - lift, z))
        return out


def _head(add):
    # Columns: middle, beside the nose, under the eye, cheekbone, hollow of the cheek, jaw edge, behind the ear, nape, back.
    skull = kit.contours([(Z(z), [(S(x), Y(d)) for x, d in pts]) for z, pts in (
        (273, [(0, 946), (10, 946), (16, 950), (20, 958), (20, 968), (16, 978), (11, 984), (5, 987), (0, 988)]),
        (270, [(0, 938), (12, 939), (22, 944), (29, 955), (31, 972), (28, 988), (20, 997), (10, 1002), (0, 1004)]),
        (262, [(0, 933), (14, 934.5), (26, 941), (36, 955), (41, 975), (41, 997), (33, 1012), (16, 1022), (0, 1026)]),
        (250, [(0, 930), (15, 932), (30, 940), (42, 956), (50, 980), (51, 1006), (44, 1030), (24, 1048), (0, 1054)]),
        (238, [(0, 927), (15, 930), (31, 939), (46, 957), (56, 982), (57, 1010), (51, 1040), (29, 1066), (0, 1074)]),
        (225, [(0, 927.5), (15, 931), (33, 940), (49, 958), (60, 983), (62, 1012), (57, 1046), (33, 1077), (0, 1086)]),
        (208, [(0, 932), (15, 934), (33, 942), (50, 960), (62, 985), (64, 1014), (61, 1050), (37, 1084), (0, 1093)]),
        (190, [(0, 937), (15, 939), (32, 947), (49, 963), (62, 987), (65, 1015), (64, 1052), (40, 1088), (0, 1096)]),
        (165, [(0, 935), (16, 936.5), (33, 943), (50, 959), (62, 985), (67, 1016), (67, 1054), (42, 1090), (0, 1098)]),
        (140, [(0, 939), (16, 941), (33, 948), (49, 964), (61, 988), (66, 1018), (66, 1054), (42, 1088), (0, 1096)]),
        (115, [(0, 956), (15, 958), (30, 965), (44, 979), (54, 998), (58, 1022), (57, 1050), (37, 1076), (0, 1083)]),
        (98, [(0, 985), (11, 987), (21, 992), (30, 1001), (36, 1013), (38, 1028), (37, 1042), (24, 1056), (0, 1060)]),
        (90, [(0, 1010), (6, 1010), (11, 1013), (15, 1017), (18, 1022), (19, 1028), (18, 1035), (11, 1041), (0, 1043)]))])
    nose = kit.stack(slices([(222, 5, 929, 950), (217, 8.5, 924.5, 950), (211, 10, 921, 950), (205, 9.5, 921.5, 950), (200, 7.5, 926, 950), (194, 5, 934.5, 950), (186, 3, 940, 950)]), power=2)
    neck = kit.stack(slices([(340, 48, 966, 1056), (318, 41, 974, 1050), (304, 32, 982, 1041), (290, 28.5, 984, 1038), (265, 27, 985, 1040), (245, 25, 994, 1045)]))
    ears = [kit.ball(P(s * 69, 1034, 216), (S(8), S(18), S(25.5)), Matrix.Rotation(s * -.42, 3, "Z") @ Matrix.Rotation(s * .20, 3, "Y")) for s in (1, -1)]
    head = kit.blob("head", [skull, nose, neck, *ears], kit.toon("skin", SKIN, SKIN_D, zone=HAIR, line=.0011, zone_shade=HAIR_D, shadow=True), voxel=.0021, soften=3)
    kit.calm_light(head, 60, .5)

    edge = [(60, 940), (100, 958), (112, 963), (145, 984), (158, 991), (190, 1000), (207, 1006), (213, 1040), (240, 1046), (262, 1044), (290, 1062), (400, 1200)]

    def hair(x, y, z):                                      # painted scalp under the locks
        d, p = y * 820 + 1005, 1094 - z * 820
        for (a, da), (b, db) in zip(edge, edge[1:]):
            if p <= b:
                break
        v = d - (da + (db - da) * (p - a) / (b - a))
        if abs(x) > S(63.5) and p > 188:                    # ears stay skin
            v = min(v, 20 * (math.hypot((d - 1033) / 20, (p - 216) / 27) - 1))
        return v / 820
    kit.attribute(head, "zone", hair)

    jaw = kit.smooth([P(*p) for p in ((59, 1014, 236), (53, 1008, 248), (45, 1000, 258), (35, 985, 266), (23, 966, 270.5), (11, 951, 273))], 300)
    skin = tree_of(head)
    near = KDTree(300)
    for i, p in enumerate(jaw):
        near.insert(skin.find_nearest(Vector(p))[0], i)
    near.balance()

    def jawline(x, y, z):
        _, i, d = near.find((abs(x), y, z))
        return max(0, d - .0008) + .004 * max(0, 1 - i / 190)

    def under_chin(x, y, z):
        _, i, _ = near.find((abs(x), y, z))
        low = 293 - (x * 820 / 28) ** 2 * 11 - max(0, y * 820 + 1005 - 985) * .75
        return min(jaw[i][2] - z, z - Z(low)) if i > 40 else -1
    kit.attribute(head, "shadow", under_chin)
    kit.attribute(head, "line", jawline)
    add(head, ["head"])
    turn, neck_, chest = head.vertex_groups["head"], head.vertex_groups.new(name="neck"), head.vertex_groups.new(name="chest")
    for v in head.data.vertices:                            # the whole face belongs to the head; the bend lies on a slope from throat to nape
        d, p = v.co.y * 820 + 1005, 1094 - v.co.z * 820
        up, low = kit.smoothstep(.5 - (p - 279 + (d - 985) * .55) / 18), kit.smoothstep((p - 296) / 24)
        for g, w in ((turn, up), (neck_, (1 - up) * (1 - low)), (chest, (1 - up) * low)):
            g.add([v.index], w, "REPLACE")
    g = head.vertex_groups.new(name="ink")                  # no ink in the folds beside the nose
    for v in head.data.vertices:
        away = math.hypot((abs(v.co.x) - S(10)) / S(8), (v.co.z - Z(202)) / S(24)) if v.co.y < Y(945) else 9
        g.add([v.index], kit.smoothstep((away - .6) / .6), "REPLACE")
    return head


def _face(head):
    """Shapes: blink, a / e / o for speech, up / down for brows, left / right for the gaze, and four moods."""
    face = Drawings(head)
    for s, k in ((1, "L"), (-1, "R")):
        cx, cz, turn = s * 33, 190, [2 * math.pi * i / 28 for i in range(28)]
        px = lambda pts: [(S(x), Z(z)) for x, z in pts]
        oval = lambda rx, rz, dx=0, dz=0: [(cx + dx + rx * math.cos(a), cz + dz - rz * math.sin(a)) for a in turn]

        def arch(rx, base, rise, fat):                       # a shut eye: rise > 0 laughs, rise < 0 sleeps
            return [(cx + rx * math.cos(a), base - rise * abs(math.sin(a)) + (fat / 2 if math.sin(a) < 0 else -fat / 2) * abs(math.sin(a)) ** .6) for a in turn]

        def shut(pts, rx, base, rise):                       # what is under the lids shrinks into the arch
            return [(x, base - rise * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))) for x, z in pts]
        sleep, laugh = (14.5, 193, -5), (14, 195, 11)
        moods = lambda pts, wide: dict(blink=px(shut(pts, *sleep)), laughing=px(shut(pts, *laugh)), amazed=px(wide))
        white = oval(14.5, 12.8)
        lash = lambda rx, rz, dz: [(x, min(z, cz + 1 + dz * .4)) for x, z in oval(rx, rz, s * .4, dz)]
        lower = [(x, min(z, cz + 8.5)) for x, z in white]                    # cheeks push the lower lid up in a smile
        face.part("lash." + k, kit.INK, 1, rest=px(lash(16, 14.4, -2.2)), blink=px(arch(15, *sleep[1:], 4.4)), laughing=px(arch(15, *laugh[1:], 4.8)), amazed=px(lash(17, 16, -1.7)))
        face.part("white." + k, hexc("#f8f1ea"), 2, rest=px(white), happy=px(lower), **moods(white, oval(16, 15.4)))
        iris = oval(9.1, 10.4, -s * 2.2, .3)
        look = lambda d: px([(x + d, z) for x, z in iris])
        face.part("iris." + k, hexc("#1c1210"), 3, rest=px(iris), left=look(5), right=look(-5), happy=px([(x, min(z, cz + 8.6)) for x, z in iris]), worried=px(oval(8.4, 9.6, -s * 2, -1)),
                  **moods(iris, oval(7.6, 8.6, -s * 1.5, .3)))
        glint = oval(2, 2.2, -s * 2.2 + 3, -4.4)
        look = lambda d: px([(x + d, z) for x, z in glint])
        face.part("glint." + k, (1, 1, 1), 4, rest=px(glint), left=look(5), right=look(-5), **moods(glint, oval(2.2, 2.4, -s * 1.5 + 2.6, -3.6)))

        def brow(a, b, c, lean=0):                           # heights of the inner end, the peak and the tip
            top = kit.smooth([(15.5 + lean, a - 3.4), (18, a - 4.6), (31, b - 4.4), (43, (b + c) / 2 - 3.4), (53, c + 1)], 14)
            low = kit.smooth([(53, c + 2), (44, (b + c) / 2 + 3), (33, b + 3.4), (20, a + 4.2), (15.5 + lean, a + 4)], 14)
            return [(s * S(x), Z(z)) for x, z in [*top, *low]]
        face.part("brow." + k, hexc("#1a1514"), 2, rest=brow(161, 160, 166), up=brow(155, 152, 160), down=brow(167, 163, 166), happy=brow(157, 154, 163),
                  worried=brow(151, 157, 169), amazed=brow(149, 146, 157), laughing=brow(156, 152, 163))
        for i, (rx, rz, c) in enumerate(((15, 9, "#f59a4c"), (10, 5.5, "#f49547"))):
            face.part(f"blush{i}." + k, hexc(c), 1 + i * .4, rest=px([(s * 41 + rx * math.cos(a), 213 - rz * math.sin(a)) for a in turn]))
        side = lambda pts: [(Y(y), Z(z)) for y, z in pts]
        face.part("shell." + k, hexc("#b5663c"), 1, side=s, rest=side(kit.smooth([(1025, 208), (1031, 199), (1038, 197), (1043, 203), (1034, 206), (1031, 210), (1036, 217), (1033, 224), (1022, 226), (1028, 218), (1025, 208)], 28)))
        face.part("fold." + k, kit.INK, 2, side=s, rest=kit.stroke(side([(1024, 210), (1028, 201), (1036, 197), (1043, 201), (1045, 209)]), S(1)))
        face.part("nostril." + k, hexc("#6b2f1c"), 2, rest=kit.stroke(px([(s * 4, 217), (s * 6.2, 215.3), (s * 8.4, 216.8)]), S(2.6)))
    face.part("tip", hexc("#fbb878"), 1, rest=[(S(x), Z(z)) for x, z in [(3.4 * math.cos(i * math.pi / 14), 207 - 2.4 * math.sin(i * math.pi / 14)) for i in range(28)]])

    bow = lambda pts, w=2.1: kit.stroke([(S(x), Z(z)) for x, z in pts], S(w))
    line = bow([(-15, 238.2), (0, 236.3), (15, 238.2)])
    xs = [-math.cos(math.pi * i / 13) for i in range(14)]    # open shapes start on the points of the closed line, so it opens instead of folding

    def opened(w, top, bottom, mid=237.5, sag=0.0):          # sag: the upper lip hangs in the middle, corners up
        arc = lambda x: math.sqrt(max(0, 1 - x * x))
        return [(S(w * x), Z(mid - top * arc(x) + sag * (1 - x * x))) for x in xs] + [(S(w * x), Z(mid + bottom * arc(x))) for x in xs[::-1]]
    face.part("mouth", hexc("#43140f"), 3, rest=line, a=opened(11, 3, 12), e=opened(14.5, 2.5, 6.5), o=opened(6.8, 4.5, 8), happy=bow([(-17, 233.5), (-9, 238.3), (0, 240), (9, 238.3), (17, 233.5)], 2.5),
              worried=bow([(-11, 241), (-5, 237.4), (3, 237.2), (11, 241.5)], 2.3), amazed=opened(7.5, 6, 10.5, 239), laughing=opened(20, 0, 21, 231.5, 2.5))
    nothing = [(x * .01, Z(237.5) + (z - Z(237.5)) * .01) for x, z in line]
    face.part("teeth", hexc("#f8f1ea"), 4, rest=nothing, laughing=[(S(16.5 * x), Z(233 + 2 * (1 - x * x))) for x in xs] + [(S(16.5 * x), Z(233.6 + 5.4 * math.sqrt(max(0, 1 - x * x)))) for x in xs[::-1]])
    face.part("tongue", hexc("#d8574a"), 4, rest=nothing, laughing=[(S(10.5 * x), Z(249.6 - 4.6 * math.sqrt(max(0, 1 - x * x)))) for x in xs] + [(S(10.5 * x), Z(249.4 + 1.4 * math.sqrt(max(0, 1 - x * x)))) for x in xs[::-1]])
    return face


# Locks: points (sideways, depth, height) from the root to the tip, half width, and how thick they are.
LOCKS = [
    # fringe, from the parting to her right
    ([(26, 990, 90), (-10, 945, 92), (-44, 928, 118), (-68, 940, 146), (-94, 962, 157)], 26),
    ([(24, 984, 96), (17, 938, 106), (5, 922, 130), (-10, 924, 147), (-24, 930, 157)], 15),
    ([(24, 1002, 82), (-26, 968, 84), (-68, 962, 112), (-90, 976, 143), (-107, 985, 149), (-121, 990, 136)], 23),
    # from the parting to her left, down behind the clip
    ([(25, 986, 92), (38, 958, 104), (50, 962, 128), (59, 982, 148), (66, 1000, 168)], 17),
    ([(28, 1000, 85), (56, 984, 98), (72, 1000, 128), (72, 1004, 172), (65, 1007, 214)], 17),
    ([(30, 1015, 84), (66, 1005, 100), (84, 1035, 130), (99, 1060, 165), (101, 1072, 193)], 20),
    # in front of her right ear
    ([(-58, 972, 140), (-70, 992, 162), (-70, 1002, 190), (-65, 1007, 215)], 13),
    # the crown, broad and smooth
    ([(26, 1010, 82), (-20, 1010, 74), (-66, 1005, 96), (-92, 1005, 140), (-104, 1010, 165)], 30),
    ([(22, 1025, 84), (-20, 1050, 77), (-58, 1070, 104), (-84, 1080, 150), (-92, 1085, 200)], 34),
    ([(20, 1030, 84), (4, 1070, 80), (-14, 1105, 112), (-22, 1122, 165), (-30, 1128, 215)], 34),
    ([(28, 1025, 84), (44, 1062, 88), (52, 1096, 122), (56, 1110, 170), (50, 1118, 220)], 32),
    ([(30, 1015, 84), (68, 1035, 100), (88, 1050, 138), (92, 1060, 180), (90, 1068, 225)], 28),
    ([(24, 1030, 86), (20, 1080, 92), (26, 1115, 140), (16, 1126, 195), (4, 1126, 245)], 30),
    # flicks on the outline, right side
    ([(-70, 1030, 120), (-100, 1052, 152), (-124, 1068, 182), (-122, 1074, 214)], 17),
    ([(-80, 1055, 165), (-104, 1066, 200), (-122, 1072, 235), (-112, 1072, 266)], 18),
    ([(-78, 1066, 190), (-98, 1072, 225), (-98, 1074, 262), (-76, 1068, 284)], 19),
    ([(-64, 1056, 215), (-82, 1062, 245), (-80, 1066, 272), (-72, 1062, 289)], 16),
    # left side
    ([(78, 1045, 145), (92, 1062, 186), (102, 1074, 210), (115, 1078, 218), (128, 1080, 208)], 16),
    ([(80, 1058, 180), (102, 1068, 210), (115, 1074, 240), (102, 1074, 266)], 17),
    ([(78, 1066, 195), (97, 1074, 230), (92, 1074, 265), (62, 1066, 284)], 19),
    ([(64, 1056, 220), (76, 1062, 250), (68, 1064, 274), (58, 1060, 289)], 15),
    # back, hooks that lift away
    ([(6, 1100, 110), (0, 1128, 150), (4, 1150, 176), (4, 1152, 207)], 20),
    ([(40, 1105, 150), (46, 1128, 190), (44, 1146, 222), (42, 1165, 224)], 19),
    ([(-44, 1105, 150), (-52, 1126, 190), (-50, 1142, 222), (-46, 1160, 222)], 19),
    ([(-14, 1112, 180), (-18, 1134, 214), (-16, 1142, 238), (-12, 1154, 241)], 18),
    ([(26, 1112, 190), (28, 1134, 226), (24, 1138, 256), (18, 1119, 276)], 20),
    ([(-56, 1100, 190), (-64, 1118, 228), (-58, 1122, 260), (-44, 1106, 283)], 20),
    ([(66, 1090, 190), (76, 1104, 228), (68, 1108, 262), (50, 1096, 285)], 20),
    ([(-24, 1110, 215), (-28, 1118, 245), (-20, 1108, 272), (-8, 1088, 290)], 19),
    ([(8, 1112, 218), (6, 1118, 250), (12, 1104, 276), (26, 1082, 291)], 19),
    ([(52, 1088, 220), (56, 1092, 252), (46, 1084, 276), (36, 1066, 290)], 18),
    ([(-56, 1086, 222), (-60, 1090, 252), (-52, 1082, 276), (-38, 1066, 289)], 18),
    # below the ears, curling forward
    *(([(s * 70, 1072, 205), (s * 74, 1068, 238), (s * 66, 1044, 259), (s * 52, 1012, 258)], 12) for s in (1, -1)),
    *(([(s * 66, 1070, 225), (s * 68, 1066, 255), (s * 56, 1052, 276), (s * 46, 1048, 289)], 16) for s in (1, -1)),
]


def _hair(add):
    mat = kit.toon("hair", HAIR, HAIR_D, shadow=True)
    core = kit.blob("hair.core", [kit.stack(slices([(77, 18, 1000, 1062), (81, 38, 978, 1084), (92, 60, 962, 1100), (108, 74, 960, 1112), (128, 81, 976, 1118), (150, 85, 992, 1121), (170, 86, 1000, 1123), (184, 86, 1012, 1124),
                                                    (194, 85, 1046, 1124), (220, 85, 1052, 1122), (245, 82, 1052, 1116), (262, 68, 1048, 1100), (272, 46, 1048, 1080)]), power=2.15)], kit.toon("hair.core", hexc("#191414"), hexc("#191414"), zone=HAIR, zone_shade=HAIR_D), voxel=.004, soften=4)
    add(core, ["head"], width=.003)
    kit.calm_light(core, 30)
    kit.attribute(core, "zone", lambda x, y, z: z - Z(120))       # gaps between the roots do not show
    middle, geo, dark, thin = Vector(P(0, 1030, 170)), [], [], []
    for pts, w in LOCKS:
        n, m = 30, 20
        p = [Vector(q) for q in kit.smooth([P(*q) for q in pts], n)]
        rows = []
        for i, c in enumerate(p):
            u = i / (n - 1)
            way = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
            out = c - middle
            out = (out - out.dot(way) * way).normalized()    # the broad side looks away from the head all along
            side = way.cross(out)
            c = c - out * S(7) * max(0, 1 - u / .3)          # the root sinks into the mass
            r = S(w) * (.15 + .85 * math.sin(min(1, u / .4) * math.pi / 2)) * (1 - max(0, (u - .35) / .65) ** 1.8) + .0002
            rows.append([tuple(c + side * r * math.cos(a) + out * r * .36 * math.sin(a)) for a in [2 * math.pi * k / m for k in range(m)]])
            for k in range(m):
                dark.append(max(0, u - .55) * .9 - .38 - .62 * math.cos(2 * math.pi * k / m) if k < m / 2 else .1)     # one edge and the tip lie in shade
                thin.append(1 - .7 * u ** 2)
        geo.append(kit.rings(rows))
    locks = kit.mesh("hair", join(geo), mat)
    locks.data.attributes.new("shadow", "FLOAT", "POINT").data.foreach_set("value", dark)
    locks.visible_shadow = False
    add(locks, ["head"], width=.0026)
    g = locks.vertex_groups.new(name="ink")
    for i, t in enumerate(thin):
        g.add([i], t, "REPLACE")

    # The clip: a flat red loop above her left temple.
    tree, eye = tree_of(locks), Vector((1, -.35, .3)).normalized()
    a, b = Vector(P(66, 988, 149)), Vector(P(66, 1036, 125))
    way = (b - a).normalized()
    side = eye.cross(way).normalized()
    outline = lambda t: (a + b) / 2 + way * ((b - a).length / 2 * math.copysign(abs(math.cos(t)) ** .8, math.cos(t))) + side * (S(7.4) - S(2.2) * math.cos(t)) * math.sin(t)
    hits = [tree.ray_cast(outline(2 * math.pi * i / 48) + eye * .3, -eye)[:2] for i in range(48)]
    out = sum((q[1] for q in hits), Vector()).normalized()       # lies flat on the hair, on its highest places
    high = max(q[0].dot(out) for q in hits)
    loop = [q + eye * ((high + S(.5) - q.dot(out)) / eye.dot(out)) for q in (outline(2 * math.pi * i / 48) for i in range(49))]
    clip = kit.tube([(*q, S(4.4), S(2.4)) for q in loop], n=97, m=12, wide=side)
    add(kit.mesh("clip", clip, kit.toon("clip", RED, RED_D)), ["head"], width=.0024)


# ---------- clothes ----------

def ribbed(name, loops, ribs, width=.0011):
    """Knitted band over closed point loops (from one edge to the other), with an inked rib every few points."""
    n, m = len(loops), len(loops[0])
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    o = kit.mesh(name, ([tuple(p) for r in loops for p in r], f), kit.toon(name, NAVY, NAVY_D, line=width))
    step = m // ribs
    o.data.attributes.new("line", "FLOAT", "POINT").data.foreach_set("value", [min(j % step, step - j % step) * .004 for _ in loops for j in range(m)])
    return o


BODY = ["hips", "spine", "chest"]


def _sweater(h, add):
    trunk = {"hips": S(95), "spine": S(85), "chest": S(75)}
    parts = [kit.stack(slices([(596, 97, 908, 1092), (589, 104, 900, 1100), (576, 113, 891, 1106), (556, 111, 889, 1109), (530, 103, 894, 1103), (500, 94, 903, 1094), (460, 87, 912, 1084), (420, 83, 922, 1081),
                               (380, 80, 937, 1076), (352, 74, 950, 1069), (335, 62, 960, 1062), (322, 52, 968, 1058), (308, 44, 980, 1056)]), power=2.3)]
    for s in (1, -1):
        parts.append(kit.tube(path([(58, 1018, 342, 24, 38), (82, 1020, 368, 31, 46), (106, 1022, 410, 36, 49), (124, 1021, 455, 41, 50), (146, 1019, 500, 45, 55), (163, 1018, 522, 46, 55), (171, 1016, 535, 39, 48), (173, 1015, 538, 28, 34)], s)))
    o = kit.blob("sweater", parts, kit.toon("sweater", NAVY, NAVY_D, line=.0011), voxel=.005, soften=20)       # smooth in itself: borrowed shading would turn ragged where an arm is raised
    a = Vector(P(118, 1022, 376)), Vector(P(84, 1022, 420))     # where the sleeve is sewn on: a slanted plane through the shoulder
    n = Vector((a[1].z - a[0].z, 0, a[0].x - a[1].x)).normalized()

    def seam(x, y, z):
        d = (Vector((abs(x), y, z)) - a[0]).dot(n)
        d += .021 * ((y - Y(1022)) / S(50)) ** 2
        return d + math.copysign(max(0, S(84) - abs(x), Z(428) - z), d)
    kit.attribute(o, "line", seam)
    bones = BODY + ["arm.L", "arm.R", "fore.L", "fore.R"]
    thick = {**trunk, "arm.L": S(38), "arm.R": S(38), "fore.L": S(42), "fore.R": S(42)}
    add(o, bones, .02, thick=thick)
    on = kit.Face(o)
    even = o.modifiers.new("even", "CORRECTIVE_SMOOTH")       # soft armpits when an arm goes up
    even.iterations, even.factor, even.use_only_smooth = 20, .5, True
    folds = {"side.R": [(-43, 398), (-52, 440), (-84, 478)], "side.L": [(50, 418), (66, 456), (88, 480)], "belly": [(14, 500), (-30, 534), (-82, 562)], "low": [(-60, 580), (20, 566), (92, 584)],
             "sleeve.R": [(-128, 462), (-152, 482), (-184, 488)], "sleeve.L": [(110, 422), (128, 442), (160, 456)]}
    for n_, pts in folds.items():
        w = {"belly": 17, "low": 13}.get(n_, 11)
        h.skin(on.part("fold." + n_, NAVY_D, 1, rest=kit.stroke([(S(x), Z(z)) for x, z in pts], S(w), blunt=1)), bones, .02, thick)

    def ring(z, rx, f, b, m=240):
        return [(S(rx) * math.copysign(abs(math.sin(t)) ** .87, math.sin(t)), Y((f + b) / 2) - S((b - f) / 2) * math.copysign(abs(math.cos(t)) ** .87, math.cos(t)), Z(z)) for t in [2 * math.pi * i / m for i in range(m)]]
    hem = [ring(*r) for r in ((584, 92, 914, 1088), (587, 100, 906, 1096), (592, 101, 904, 1097), (610, 102, 903, 1098), (627, 102.5, 903, 1098), (631, 100, 906, 1095), (630, 94, 912, 1089), (600, 92, 914, 1087))]
    add(ribbed("hem", hem, 30), ["hips", "spine"], .02, thick=trunk)

    loops = []
    for out, down in ((-13, 14), (-12, 4), (-9, 0), (-4, 1), (6, 13), (9, 20), (7, 25), (0, 27)):       # collar: from the inside over the top edge down to the sweater
        row = []
        for t in [2 * math.pi * i / 192 for i in range(192)]:
            f = (1 + math.cos(t)) / 2
            row.append(P((52 + out) * math.sin(t), 1013 - (42 + out * .8) * math.cos(t) - 3 * f, 294 + 21 * f ** 1.2 + down * (.72 + .28 * f)))
        loops.append(row)
    add(ribbed("collar", loops, 24), ["chest"], width=.003)

    for s, k in ((1, "L"), (-1, "R")):
        a, b = Vector(P(s * 172, 1015, 539)), Vector(P(s * 199, 1011, 573))
        way = (b - a).normalized()
        u = way.cross(Vector((0, 1, 0))).normalized()
        w = u.cross(way)
        rows = [[a + way * (b - a).length * t + u * S(28 * r) * math.cos(q) + w * S(34 * r) * math.sin(q) for q in [2 * math.pi * i / 112 for i in range(112)]]
                for t, r in ((-.05, .8), (0, .97), (.08, 1.02), (.5, 1), (.92, .97), (1, .9), (.97, .74), (.6, .55), (.5, .1))]
        add(ribbed("cuff." + k, rows, 14), ["fore." + k])


def skirt_ring(a, z, out=0.0):
    """The skirt at height z in the direction a (0 = front, a quarter turn = her left)."""
    t = (z - 622) / 146
    rx, f, b = 92 + 35 * t ** 1.1, 914 - 21 * t, 1087 + 26 * t
    return S((rx + out) * math.sin(a)), Y((f + b) / 2) - S((b - f) / 2 + out) * math.cos(a)


# Pleats: (from, to) in degrees round the skirt; these panels lie on top, the cloth between them lies deeper.
PANELS = ((-40, 20.6), (53, 113), (151, 212), (253, 304))


def _skirt(h, add):
    cols = []                                                 # (angle, how far out, distance to the fold line, is it deep)
    for i, (a, b) in enumerate(PANELS):
        n = PANELS[(i + 1) % 4][0] + (360 if i == 3 else 0)
        for x, y, deep in ((a, b, 0), (b, n, 1)):
            for j in range(13 if not deep else 17):
                g = x + (y - x) * j / (12 if not deep else 16)
                cols.append((math.radians(g + (.35 if deep and j == 0 else -.35 if deep and j == 16 else 0)), deep, min(g - x, y - g)))
    rows = [(622 + 146 * i / 14, 0) for i in range(15)] + [(768 - 146 * i / 7, -5) for i in range(8)]
    v, line, shade = [], [], []
    for z, inner in rows:
        t = (z - 622) / 146
        for a, deep, off in cols:
            drop = (2 if not deep else -4) * t
            v.append((*skirt_ring(a, z, inner + (3 if not deep else -2.5) * t), Z(z + drop)))
            arc = math.radians(off) * S(110)
            line.append(arc if not inner else 1)
            shade.append(1 if inner else max(S(2 + 17 * t) - arc if deep else -1, Z(638) - Z(z) and S(638 - z)))
    m = len(cols)
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) % len(rows) * m + (j + 1) % m, (i + 1) % len(rows) * m + j) for i in range(len(rows)) for j in range(m)]
    o = kit.mesh("skirt", (v, f), kit.toon("skirt", SKIRT, SKIRT_D, line=.0014, shadow=True), False)
    for n, x in (("line", line), ("shadow", shade)):
        o.data.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", x)
    kit.calm_light(o, 2)
    add(o, ["hips"], width=.0036)
    hang(o, [(z, a) for z, _ in rows for a, _, _ in cols])
    # The pleats lie too close together to shade each other cleanly: a plain, unseen skirt a little inside throws the shadow on the legs.
    around, heights = [2 * math.pi * i / 72 for i in range(72)], range(622, 772, 12)
    under = kit.mesh("skirt.caster", ([(*skirt_ring(a, z, -12), Z(z)) for z in heights for a in around],
                                      [(i * 72 + j, i * 72 + (j + 1) % 72, (i + 1) * 72 + (j + 1) % 72, (i + 1) * 72 + j) for i in range(len(heights) - 1) for j in range(72)]), o.data.materials[0])
    under.visible_camera = False
    h.skin(under, ["hips"])
    hang(under, [(z, a) for z in heights for a in around])


def hang(o, places):
    """Give every point (height, angle) of a skirt to the two nearest flaps; the waist stays with the hips."""
    rigid = o.vertex_groups["hips"]
    groups = [o.vertex_groups.new(name=f"skirt.{i}") for i in range(FLAPS)]
    for v, (z, a) in enumerate(places):
        free = kit.smoothstep((z - 634) / 20)
        x = (a / (2 * math.pi) * FLAPS) % FLAPS
        lo = int(x)
        w = kit.smoothstep(x - lo)
        rigid.add([v], 1 - free, "REPLACE")
        groups[lo].add([v], free * (1 - w), "REPLACE")
        groups[(lo + 1) % FLAPS].add([v], free * w, "REPLACE")


def _legs(add):
    parts = [kit.stack(slices([(700, 20, 985, 1025), (680, 62, 950, 1056), (650, 82, 930, 1072), (615, 82, 925, 1075)]), power=2.3)]
    for s in (1, -1):
        parts.append(kit.tube(path([(40, 1003, 665, 38, 50), (41, 1002, 720, 37, 46), (42, 1002, 780, 33, 38.5), (45, 1004, 822, 30, 35), (50, 1013, 855, 31, 35), (52, 1019, 890, 32.5, 35.5), (54, 1019, 940, 26.5, 30.5),
                                     (57, 1018, 990, 20.5, 27), (57, 1019, 1030, 19.5, 26), (58, 1022, 1052, 19, 25)], s)))
    o = kit.blob("tights", parts, kit.toon("tights", TIGHTS, TIGHTS_D), voxel=.0045, soften=4)
    kit.calm_light(o, 30)
    add(o, ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"], .02)
    red, white = kit.toon("shoe", SHOE, SHOE_D, line=.0011), kit.toon("sole", WHITE, WHITE_D)
    for s, k in ((1, "L"), (-1, "R")):
        shoe = kit.blob("shoe." + k, [
            kit.stack([(Z(z), s * S(x), S(rx), Y(f), Y(b)) for z, x, rx, f, b in ((1080, 62, 30, 975, 1060), (1060, 61, 30, 978, 1060), (1040, 60, 29, 985, 1057), (1031, 60, 27.5, 988, 1054), (1028, 60, 25, 992, 1051))]),
            kit.tube(path([(62, 1035, 1058, 29, 20), (64, 1005, 1050, 30, 25), (68, 975, 1055, 34, 22), (73, 945, 1066, 38, 18), (76, 924, 1072, 37, 13)], s)),
            kit.tube(path([(64, 975, 1046, 20, 14), (61, 989, 1026, 18, 10), (60, 994, 1014, 15, 8)], s))], red, voxel=.004, soften=4)
        for v in shoe.data.vertices:
            v.co.z = max(v.co.z, Z(1085))
        kit.calm_light(shoe, 12)

        def seams(x, y, z):                                   # toe cap, side panel, heel patch
            x, d, p = abs(x) * 820, y * 820 + 1005, 1094 - z * 820
            toe = d - 950 + ((x - 73) / 30) ** 2 * 6
            panel = math.hypot(d - 1000, p - 1085) - 50 if d < 1001 and d > 962 else 9
            heel = d - 1046 + (p - 1045) * .55 if d > 1015 else 9
            return min((toe, panel, heel), key=abs) / 820
        kit.attribute(shoe, "line", seams)
        add(shoe, ["foot." + k], width=.0032)
        edge = kit.smooth([(60, 1064), (82, 1056), (92, 1030), (99, 990), (112, 950), (114, 924), (102, 906), (80, 899), (54, 903), (36, 920), (31, 948), (32, 985), (31, 1030), (40, 1056), (60, 1064)], 70)[:-1]
        c = Vector((70, 980))
        ring = lambda z, g: [(s * S(x + (x - c.x) * g), Y(d + (d - c.y) * g), Z(z)) for x, d in edge]
        add(kit.mesh("sole." + k, kit.rings([ring(1094, -.03), ring(1092, 0), ring(1071, 0), ring(1068.5, -.03)]), white), ["foot." + k], width=.0032)
        tree = tree_of(shoe)
        laces = []
        for d, x, w in ((988, 62, 21), (976, 64, 21), (965, 66, 21), (953, 69, 22)):
            pts = []
            for i in range(9):
                t = i / 4 - 1
                at = tree.ray_cast(Vector((s * S(x + w * t), Y(d + 9 * t * t - 3), 1)), Vector((0, 0, -1)))[0]
                pts.append((*(at + Vector((0, -.002, .003))), S(4.2 - 1.2 * abs(t)), S(3.4)))
            laces.append(kit.tube(pts, n=20, m=12, wide=(0, 1, 0)))
        add(kit.mesh("laces." + k, join(laces), white), ["foot." + k], width=.0022)


def _hands(add):
    """Tiebi's hands at a child's size; every finger is its own piece, so that ink runs between them."""
    for s, k in ((1, "L"), (-1, "R")):
        skin = kit.toon("skin.arm", SKIN, SKIN_D)
        arm = [kit.tube(path([(168, 1012, 515, 18, 20), (184, 1010, 541, 17, 18), (200, 1008, 566, 15.5, 14.5), (207, 1008, 581, 17.5, 12.5), (218, 1008, 602, 20.5, 11.5), (224, 1009, 614, 20.5, 10.5)], s), n=40),
               kit.tube(path([(200, 1010, 573, 9, 9), (197, 1011, 588, 9.4, 9.4), (201, 1011, 602, 7, 7)], s))]
        add(kit.blob("arm." + k, arm, skin, voxel=.0024, soften=3), ["fore." + k, "hand." + k], .012, .003)
        for i, (dx, l, fan) in enumerate(((-15.5, 38, -.10), (-5.2, 43, -.02), (5.2, 40, .05), (14.8, 31, .14))):
            x, z, d = 219 + dx * .92, 603 - dx * .39, 1008.5
            pts, way = [(x, d, z, 6, 6.2), (x + 4, d, z + 9, 6, 6.2)], .40 + fan
            x, z = x + 4, z + 9
            for part, bend in ((.45, .14 + i * .05), (.32, .38 + i * .08), (.23, .6 + i * .1)):
                along = l * part * math.cos(bend)
                x, z, d = x + along * math.sin(way), z + along * math.cos(way), d + l * part * math.sin(bend)
                pts.append((x, d, z, 6 - part * 1.1, 6 - part * 1.1))
            add(kit.mesh(f"finger{i}." + k, kit.tube(path(pts, s), m=16), skin), ["hand." + k], width=.0024)
        add(kit.mesh("thumb." + k, kit.tube(path([(198, 1010, 575, 8.6, 8.6), (192, 1009, 592, 8, 8), (190, 1008, 608, 7.2, 7.2), (193, 1008, 622, 6.2, 6.2)], s), m=16), skin), ["hand." + k], width=.0024)


def sign(hero, frame, aims, root, amount=1.0, slide=0.0, side="R"):
    """The family sign: a hand goes to the head and straightens a beret that is not there. slide -1..1 tugs the brim. Returns aims."""
    s = 1 if side == "L" else -1
    head = hero.pose(frame, aims, root)["head"] @ hero.rest["head"].inverted()       # wherever the head is just now
    brim = head @ Vector(P(s * 80 + 7 * slide, 962, 128 - 4 * slide))
    return motion.touch(hero, frame, aims, root, side, brim, amount, head.to_3x3() @ Vector((-s * .55, .25, .8)), (s * 1, -.35, -.5))
