"""Pho-boman: measurements read off phoboman/views/1_body.png (730 px = 1 m) and 3_faces.png."""
import math
import random
from pathlib import Path

import bpy
import kit
import numpy as np
from kit import hexc
from mathutils import Matrix, Quaternion, Vector

ART = Path(__file__).resolve().parent.parent / "phoboman"
K = 730
BLUE, BLUE_DARK, SKIN, SKIN_DARK = map(hexc, ("#2f3f80", "#1f2852", "#f7a050", "#c56c30"))
BRASS, BRASS_DARK, TROUSERS, BOOT = map(hexc, ("#db8722", "#83480f", "#43373a", "#332c2e"))
NOODLE, NOODLE_DARK, LEAF = map(hexc, ("#ffc054", "#d9791c", "#6f9a22"))


def X(p): return p / K                    # sideways from the middle
def Y(p): return (1000 - p) / K           # side view, depth (he looks to the right there)
def Z(p): return (1096 - p) / K           # height
S = X


def slices(rows): return [(Z(y), 0, S(rx), Y(f), Y(b)) for y, rx, f, b in rows]
def path(rows, side=1): return [(side * X(x), Y(d), Z(y), S(a), S(b)) for x, d, y, a, b in rows]


# ---------- shapes that kit.py does not have ----------

def merge(parts):
    v, f = [], []
    for pv, pf in parts:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += [tuple(p) for p in pv]
    return v, f


def ring(loops):
    """Closed band: cross-section loops all the way round."""
    n, m = len(loops), len(loops[0])
    return [tuple(p) for r in loops for p in r], [(i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j) for i in range(n) for j in range(m)]


def lathe(profile, centre, axis, m=48):
    """Turned solid: (radius, distance along the axis) in picture pixels."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(axis))
    return kit.rings([[Vector(centre) + q @ Vector((S(r) * math.cos(a), S(r) * math.sin(a), S(h))) for a in np.linspace(0, 2 * math.pi, m, endpoint=False)] for r, h in profile])


# ---------- the helmet and the soup in it ----------

R = (236, 238, 205)                       # the brass ball, pixels
MID = Vector((0, 0, Z(315)))
GLASS = (218, 159)                        # the visor: 1.37 wider than tall
SOUP = -16                                # the broth starts this far behind the glass


def lay(x, z, h):
    """Point of the front of the ball at (x, z) pixels from the middle of the visor, raised by h."""
    z -= 2
    y = -R[1] * math.sqrt(max(1 - (x / R[0]) ** 2 - (z / R[2]) ** 2, 1e-3))
    n = Vector((x / R[0] ** 2, y / R[1] ** 2, z / R[2] ** 2)).normalized()
    return MID + (Vector((x, y, z)) + n * h) / K


def lens(h, k=1.0, rounds=26, m=96):
    v = [lay(0, 0, h)] + [lay(GLASS[0] * k * i / rounds * math.cos(a), GLASS[1] * k * i / rounds * math.sin(a), h)
                          for i in range(1, rounds + 1) for a in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    f = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]
    f += [(1 + i * m + j, 1 + (i + 1) * m + j, 1 + (i + 1) * m + (j + 1) % m, 1 + i * m + (j + 1) % m) for i in range(rounds - 1) for j in range(m)]
    return v, f


def noodle(points, r, n, m=8):
    """Round noodle through (x, z, height) points on the broth."""
    p = kit.smooth(points, n)
    return kit.tube([(*lay(x, z, SOUP + h), S(r), S(r)) for x, z, h in p], n=n, m=m, wide=(0, 1, 0))


FX, FZ = 218 / 265, 159 / 205             # from the pixels of 3_faces.png to the visor
BROWS = {"rest": [(36, 62), (75, 84), (125, 88), (170, 74), (202, 50)], "surprised": [(27, 140), (60, 162), (100, 168), (150, 142), (190, 102)],
         "afraid": [(15, 122), (45, 108), (80, 92), (130, 72), (190, 57)], "angry": [(15, 20), (50, 36), (100, 54), (145, 70), (190, 83)],
         "happy": [(27, 105), (60, 138), (105, 146), (150, 126), (190, 88)], "sad": [(25, 132), (60, 104), (100, 74), (145, 48), (195, 26)]}
EYES = {"rest": (118, 0, 57, 48), "surprised": (120, 18, 78, 72), "afraid": (64, 0, 41, 38), "angry": (107, 0, 74, 28), "happy": (107, 25, 74, 0), "sad": (96, 0, 62, 40)}
# Leaf: foot of the stem, its bend, where the leaf starts, how it leans (degrees to the right), half width, height.
LEAVES = {"rest": ((0, -100), (0, -80), (0, -62), 0, 46, 75), "surprised": ((0, -100), (0, -80), (0, -62), 0, 29, 98), "afraid": ((-8, -100), (-13, -82), (0, -66), 48, 26, 40),
          "angry": ((0, -100), (0, -84), (0, -68), 0, 57, 62), "happy": ((-5, -100), (-4, -80), (2, -62), 14, 44, 74), "sad": ((-20, -100), (-24, -62), (2, -44), 128, 32, 58)}
MOODS = ("surprised", "afraid", "angry", "happy", "sad")
LOBES = [(.04, .02), (.34, .06), (.58, -.02), (.72, .10), (.98, .13), (.90, .28), (1, .42), (.78, .46), (.66, .60), (.48, .52), (.24, .47), (.44, .64), (.37, .75), (.46, .88), (.25, .90), (.14, 1.02)]


def brow(s, shape, dz=0):
    p = [(s * x * FX, z * FZ + dz) for x, z in BROWS[shape]]
    p = kit.smooth(p, 18)
    if shape == "afraid":
        p[:, 1] += 5 * np.sin(np.linspace(0, 5 * math.pi, 18))
    t = np.gradient(p, axis=0)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    return merge([noodle([(x, z, 5 if o else 8) for x, z in p + nrm * o], 5, 26) for o in (-8.6, 0, 8.6)])


def eye(s, shape, shut=False, dx=0):
    """One long noodle: a knot of three turns that can be squeezed, folded into an arch, or left hanging."""
    cx, cz, rx, rz = EYES[shape]
    out = []
    for u in np.linspace(0, 1, 90):
        turned = min(u / .88, 1) if shape == "sad" else u
        a, r = turned * 6 * math.pi, .30 + .62 * turned
        x, z, h = rx * r * math.cos(a), rz * r * math.sin(a), 5 + 9 * (1 - u)
        if shape == "happy":                                   # the lower half of every turn folds up: three strands in an arch
            half = u * 6
            row = min(half // 2, 2) + (kit.smoothstep((half % 2 - 1.8) / .4) if half < 4 else 0)
            r = 48 + 12 * min(row, 2)
            x, z, h = r * 1.12 * math.cos(a), r * .95 * abs(math.sin(a)) - 28, 5 + 1.5 * (int(half) % 2)
        elif shape == "sad" and u > .88:                       # the end of the noodle hangs down on the outer side
            w = (u - .88) / .12
            x, z = rx * (.92 + .10 * math.sin(w * 2.4)), -62 * w
        if shut:
            if shape not in ("happy", "sad"):
                x = rx * .9 * math.cos(a)
            z = abs(z) * .12 - 6
        out.append((s * (cx + x) * FX + dx, (cz + z) * FZ, h))
    return noodle(out, 5, 170)


def leaf(shape, lift=0, veins=False):
    foot, bend, root, lean, w, tall = LEAVES[shape]
    c, d = math.cos(math.radians(lean)), math.sin(math.radians(lean))

    def at(a, b, h):
        a, b = a * w, b * tall
        return lay(root[0] + a * c + b * d, root[1] + b * c - a * d + lift, SOUP + h)
    if veins:
        return merge([kit.tube([(*at(a * t, b0 + (b - b0) * t, 15.5 - 5 * t), S(1.3), S(1.3)) for t in (0, .5, 1)], n=8, m=6, wide=(0, 1, 0)) for a, b0, b in ((0, .02, .86), (.7, .12, .28), (-.7, .12, .28))])
    rim = LOBES + [(-a, b) for a, b in LOBES[::-1]]
    rim = kit.smooth(rim + rim[:1], 97)[:-1]
    blade = kit.rings([[at(a * k, .36 + (b - .36) * k, h) for a, b in rim] for k, h in ((.02, 14), (.35, 13.5), (.7, 12), (.93, 10), (1, 8), (.93, 6), (.02, 5))])
    stem = kit.tube([(*lay(x, z + lift * k, SOUP + 9), S(3), S(3)) for (x, z), k in ((foot, 0), (bend, .5), (root, 1), ((root[0] + d * tall * .15, root[1] + c * tall * .15), 1))], n=16, m=8, wide=(0, 1, 0))
    return merge([blade, stem])


class Broth:
    """Maps (u -1..1 across, v 0..1 down from the surface line) to the visor for a tilted or raised level."""

    def __init__(self, tilt=0.0, rise=0.0):
        self.line = lambda x: -80 + rise + tilt * x + 2.5 * math.sin(x * .045)
        self.deep = lambda x: -(GLASS[1] + 3) * math.sqrt(max(0, 1 - (x / (GLASS[0] + 3)) ** 2))
        inside = [x for x in np.linspace(-GLASS[0] - 3, GLASS[0] + 3, 1200) if self.line(x) > self.deep(x)]
        self.a, self.b = inside[0], inside[-1]

    def at(self, u, v):
        x = self.a + (self.b - self.a) * (u + 1) / 2
        return x, self.line(x) + (self.deep(x) - self.line(x)) * v


class Face:
    """His face is soup. `set(frame, happy=1)` keys numbers on the skeleton; every noodle follows them.

    surprised, afraid, angry, happy, sad: moods, add up to 1 at most; calm=1 clears them.
    blink; up / down: brows; left / right: gaze; slosh -1..1 tilts the broth; swell -1..1 raises it.
    a / e / o (speech) only bob the leaf: he has no mouth."""
    KNOBS = (*MOODS, "blink", "up", "down", "left", "right", "bob", "slosh", "swell")

    def __init__(self, hero):
        self.hero, self.rig = hero, hero.rig
        for k in self.KNOBS:
            self.rig[k] = 0.0

    def set(self, frame, **shapes):
        if shapes.pop("calm", 0):
            shapes = {**dict.fromkeys(MOODS, 0), **shapes}
        said = [shapes.pop(k) * w for k, w in (("a", 1), ("e", .5), ("o", .8)) if k in shapes]
        if said:
            shapes["bob"] = sum(said)
        for k, v in shapes.items():
            if k in self.KNOBS:
                self.rig[k] = float(v)
                self.rig.keyframe_insert(f'["{k}"]', frame=frame)

    def morph(self, name, mat, rest, ink=.0016, shut=None, **shapes):
        """Solid with named shapes, each driven by the knob of that name. shut: {mood: closed form}."""
        o = kit.mesh(name, rest, mat)
        o.shape_key_add(name="Basis")

        def key(n, geo, rule, knobs, base=None):
            k = o.shape_key_add(name=n)
            k.slider_min = -1
            k.data.foreach_set("co", [c for p in geo[0] for c in p])
            if base:
                k.relative_key = o.data.shape_keys.key_blocks[base]
            d = k.driver_add("value").driver
            d.type = "SCRIPTED"
            for i, knob in enumerate(knobs):
                var = d.variables.new()
                var.name = "abcdefgh"[i]
                var.targets[0].id, var.targets[0].data_path = self.rig, f'["{knob}"]'
            d.expression = rule
        for n, geo in shapes.items():
            key(n, geo, "a", [n])
        for mood, geo in (shut or {}).items():                 # a blink closes the eye from whatever mood it is in
            if mood == "rest":
                key("shut", geo, "a*max(0,1-b-c-d-e-f)", ["blink", *MOODS])
            else:
                key("shut." + mood, geo, "a*b", ["blink", mood], mood)
        self.hero.skin(o, ["head"])
        o.visible_shadow = False
        if ink:
            kit.ink_outline(o, ink)
        return o


def painted(name, color_of, o):
    """Unlit colours painted per point."""
    a = o.data.color_attributes.new("paint", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", [c for v in o.data.vertices for c in (*color_of(v), 1)])
    m = kit.flat(name, (1, 1, 1))
    N, L = m.node_tree.nodes, m.node_tree.links
    n = N.new("ShaderNodeAttribute")
    n.attribute_name = "paint"
    L.new(n.outputs["Color"], next(x for x in N if x.type == "EMISSION").inputs[0])
    o.data.materials[0] = m


def glass_look():
    """Clear in the middle, a violet sheen where the glass turns away, an ink line at its very edge."""
    m = kit.flat("glass", hexc("#a08ab8"))
    m.surface_render_method = "BLENDED"
    N, L = m.node_tree.nodes, m.node_tree.links
    sheen = next(n for n in N if n.type == "EMISSION")
    ink = N.new("ShaderNodeEmission")
    ink.inputs[0].default_value = (*kit.INK, 1)
    turn = N.new("ShaderNodeLayerWeight")
    turn.inputs[0].default_value = .5
    last = N.new("ShaderNodeBsdfTransparent").outputs[0]
    for edge, amount, over in ((.62, .16, sheen), (.76, .24, sheen), (.86, 1, ink)):
        step, mix = N.new("ShaderNodeMath"), N.new("ShaderNodeMixShader")
        step.operation = "GREATER_THAN"
        L.new(turn.outputs["Facing"], step.inputs[0])
        step.inputs[1].default_value = edge
        k = N.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        L.new(step.outputs[0], k.inputs[0])
        k.inputs[1].default_value = amount
        L.new(k.outputs[0], mix.inputs[0])
        L.new(last, mix.inputs[1])
        L.new(over.outputs[0], mix.inputs[2])
        last = mix.outputs[0]
    L.new(last, next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    return m


def print_on(o, mat, lit, dark, place):
    """Print a picture on a toon cloth: its own light and dark versions go through the cloth's light step."""
    uv = o.data.uv_layers.new(name="print")
    uv.data.foreach_set("uv", [c for l in o.data.loops for c in place(o.data.vertices[l.vertex_index].co)])
    N, L = mat.node_tree.nodes, mat.node_tree.links
    where = N.new("ShaderNodeUVMap")
    where.uv_map = "print"
    step = next(n for n in N if n.type == "MIX")
    for file, slot in ((dark, 6), (lit, 7)):
        t, m = N.new("ShaderNodeTexImage"), N.new("ShaderNodeMix")
        t.image, t.extension = bpy.data.images.load(str(file)), "CLIP"
        L.new(where.outputs[0], t.inputs[0])
        m.data_type = "RGBA"
        m.inputs[6].default_value = step.inputs[slot].default_value
        L.new(t.outputs["Alpha"], m.inputs[0])
        L.new(t.outputs["Color"], m.inputs[7])
        L.new(m.outputs[2], step.inputs[slot])


# ---------- movement ----------

BELLY = [(505, 120, 1080, 910), (520, 175, 1120, 870), (545, 196, 1140, 850), (590, 200, 1182, 835), (640, 208, 1210, 822), (690, 224, 1229, 802), (735, 235, 1240, 792),
         (775, 236, 1235, 792), (815, 226, 1218, 800), (845, 208, 1185, 818), (866, 190, 1150, 842), (870, 120, 1080, 900)]
ROUND = np.array([(Z(y), S(rx), Y(f), Y(b)) for y, rx, f, b in BELLY[::-1]])


class Wide(kit.Hero):
    """Recorded people are slim. After the usual posing the feet are set apart and kept on the floor,
    and the arms are opened just enough to pass the belly."""
    APART = .085                          # metres added to each recorded foot, a constant so that feet do not slide

    def pose(self, frame, aims, root=(0, 0, 0), turn=None):
        M = super().pose(frame, aims, root, turn)
        J, V = self.joints, Vector
        now = lambda b: M[b].to_quaternion() @ self.rest[b].to_quaternion().inverted()
        way = lambda b: V(J[b][1]) - V(J[b][0])
        fix = dict(aims)
        trunk = M["spine"] @ self.rest["spine"].inverted()
        back, mid = trunk.inverted(), (M["thigh.L"].translation + M["thigh.R"].translation) / 2
        for s, k in ((1, "L"), (-1, "R")):
            hip, knee, foot = (M[b + k].translation for b in ("thigh.", "shin.", "foot."))
            q = now("foot." + k)                                             # big soles: no rolling sideways, less kick, flat when nearly flat
            ahead = q @ V((0, -1, 0))
            tip_up = math.asin(max(-1, min(1, ahead.z)))
            q = Quaternion((0, 0, 1), math.atan2(ahead.x, -ahead.y)) @ Quaternion((1, 0, 0), -.7 * tip_up * kit.smoothstep(abs(tip_up) / .3))
            low = foot.z + min((q @ (V(p) - V(J["foot." + k][0]))).z for p in self.soles[k])
            out = s * (foot.x - mid.x)
            up = low * kit.smoothstep((low - .008) / .03)
            up += .032 * kit.smoothstep((foot.z - J["foot." + k][0][2] - .010) / .03)      # long boots on short legs: lift them clear on the way forward
            want = V((foot.x + s * max(0, min(self.APART, .16 - out)), foot.y, foot.z - low + up))
            pole = knee - (hip + foot) / 2 + now("hips") @ V((0, -.3, 0))
            for b, d in zip(("thigh.", "shin."), kit.reach(hip, want, way("thigh.L").length, way("shin.L").length, pole)):
                q0 = now(b + k)
                fix[b + k] = (q0 @ way(b + k)).rotation_difference(d) @ q0
            fix["foot." + k] = q

            at = M["arm." + k].translation
            elbow, wrist = M["fore." + k].translation, M["hand." + k].translation
            tip = wrist + now("hand." + k) @ way("hand." + k)
            chain = [(elbow, 46), (elbow.lerp(wrist, .5), 44), (wrist, 38), (wrist.lerp(tip, .5), 40), (tip, 22)]

            def clear(phi):
                r = Quaternion((0, 1, 0), -s * phi)
                for p, thick in chain:
                    p = back @ (at + r @ (p - at))
                    if ROUND[0, 0] < p.z < ROUND[-1, 0]:
                        rx, f, b = (np.interp(p.z, ROUND[:, 0], ROUND[:, i]) for i in (1, 2, 3))
                        if (abs(p.x) / (rx + S(thick))) ** 2.3 + (abs(p.y - (f + b) / 2) / ((b - f) / 2 + S(thick))) ** 2.3 < 1:
                            return False
                return True
            lo, hi = 0.0, 1.3
            if clear(0):
                hi = 0.0
            for _ in range(12):
                m = (lo + hi) / 2
                lo, hi = (lo, m) if clear(m) else (m, hi)
            r = Quaternion((0, 1, 0), -s * hi)
            for b in ("arm.", "fore.", "hand."):
                fix[b + k] = r @ now(b + k)
        rest_turn = {b: q for b, q in (turn or {}).items() if b[:-1] not in ("arm.", "fore.", "hand.", "thigh.", "shin.", "foot.")}
        return super().pose(frame, fix, root, rest_turn)


# ---------- the hero ----------

def build():
    J = {"hips": ((0, Y(985), Z(850)), (0, Y(985), Z(790)), None)}
    J["spine"] = (J["hips"][1], (0, Y(990), Z(690)), "hips")
    J["chest"] = (J["spine"][1], (0, Y(990), Z(560)), "spine")
    J["neck"] = (J["chest"][1], (0, Y(990), Z(505)), "chest")
    J["head"] = (J["neck"][1], (0, Y(990), Z(110)), "neck")
    for s, k in ((1, "L"), (-1, "R")):
        P = lambda x, d, y: (s * X(x), Y(d), Z(y))
        J["arm." + k] = (P(200, 968, 585), P(262, 958, 690), "chest")
        J["fore." + k] = (P(262, 958, 690), P(296, 963, 762), "arm." + k)
        J["hand." + k] = (P(296, 963, 762), P(322, 966, 852), "fore." + k)
        J["thigh." + k] = (P(103, 980, 845), P(108, 988, 942), "hips")
        J["shin." + k] = (P(108, 988, 942), P(108, 972, 1040), "thigh." + k)
        J["foot." + k] = (P(108, 972, 1040), P(122, 1090, 1069), "shin." + k)
    h = Wide("phoboman", J)
    h.soles = {k: [(s * X(110), Y(904), 0), (s * X(122), Y(1085), 0), (s * X(124), Y(1118), S(6))] for s, k in ((1, "L"), (-1, "R"))}
    face = h.face = Face(h)
    ink = []

    def add(o, bones, sharp=.022, width=.0045, thick={}):
        h.skin(o, bones, sharp, thick)
        ink.append((o, width))
        return o

    brass = kit.toon("brass", BRASS, BRASS_DARK)
    pale = kit.toon("brass.light", hexc("#f4a836"), hexc("#a05c16"))
    black = kit.flat("inside", hexc("#120b08"))
    head = lambda name, geo, mat=brass, width=.0035: add(kit.mesh(name, geo, mat), ["head"], width=width)

    # The ball, open where the visor is; a raised rim follows its curve round the opening.
    m, n = 96, 64
    v, f = kit.rings([[MID + Vector((R[0] * math.cos(a) * math.cos(b), R[1] * math.sin(a) * math.cos(b), R[2] * math.sin(b))) / K for a in np.linspace(0, 2 * math.pi, m, endpoint=False)]
                      for b in np.linspace(-1.55, 1.55, n)])
    seen = lambda q: (c := sum((Vector(v[i]) for i in q), Vector()) / len(q) - MID).y > 0 or math.hypot(c.x * K / GLASS[0], (c.z * K + 2) / GLASS[1]) > 1.02
    head("ball", (v, [q for q in f if seen(q)]), width=.0045)

    def rim(a, out, up):
        p = (lay(GLASS[0] * math.cos(a), GLASS[1] * math.sin(a), 0) - MID) * K
        n_ = Vector([c / r ** 2 for c, r in zip(p, R)]).normalized()
        t = Vector((p.x, 0, p.z))
        p = p + (t - t.dot(n_) * n_).normalized() * out
        p /= math.sqrt(sum((c / r) ** 2 for c, r in zip(p, R)))
        return MID + (p + Vector([c / r ** 2 for c, r in zip(p, R)]).normalized() * up) / K
    turns = np.linspace(0, 2 * math.pi, 128, endpoint=False)
    head("rim", ring([[rim(a, o, u) for o, u in ((-1, -14), (-1, 5), (2, 9), (24, 9), (28, 5), (28, -8))] for a in turns]), pale)
    head("rivets", merge([kit.ball(rim(a, 10, 11), (S(8),) * 3) for a in turns[4::8]]), pale, .003)

    # Vent on top, bosses, the two side ports with their bars.
    top = MID + Vector((0, 0, S(R[2] - 14)))
    head("vent.low", lathe([(60, -8), (92, -8), (92, 24), (88, 28), (40, 28)], top, (0, 0, 1)))
    head("vent.dark", lathe([(40, 20), (78, 20), (78, 52), (40, 52)], top, (0, 0, 1)), black, 0.001)
    head("vent.posts", merge([kit.tube([(*(top + Vector((S(86) * math.cos(a), S(86) * math.sin(a), S(z)))), S(5), S(5)) for z in (24, 38, 54)], n=4, m=8) for a in np.linspace(.2, 2 * math.pi + .2, 12, endpoint=False)]), pale, .002)
    head("vent.top", lathe([(60, 46), (97, 46), (100, 52), (92, 66), (70, 70), (64, 78), (30, 83), (2, 84)], top, (0, 0, 1)), pale)
    for s in (1, -1):
        for x, y, z in ((172, 40, 155),):
            d = Vector((s * x, y, z))
            d /= math.sqrt(sum((c / r) ** 2 for c, r in zip(d, R)))
            nrm = Vector([c / r ** 2 for c, r in zip(d, R)]).normalized()
            head("boss", lathe([(20, -8), (30, -8), (30, 6), (25, 12), (8, 14), (2, 14)], MID + d / K, nrm, 32), pale)
        lean = Matrix.Rotation(-s * .30, 3, "Z")                 # the ports look a little forward
        c = Vector((s * X(212), Y(948), Z(340)))
        on = lambda a, b, hh: c + lean @ Vector((s * S(hh), S(a), S(b)))
        head("port", ring([[on(r * math.cos(a), r * math.sin(a), hh) for r, hh in ((60, -20), (93, -20), (93, 24), (90, 29), (82, 30), (82, 56), (78, 62), (65, 62), (62, 56))] for a in turns]))
        head("port.rivets", merge([kit.ball(on(87 * math.cos(a), 87 * math.sin(a), 29), (S(5),) * 3) for a in turns[8::16]]), pale, .002)
        head("port.dark", lathe([(20, 32), (64, 32), (64, 36), (20, 36)], c, lean @ Vector((s, 0, 0))), black, .001)
        bars = [((-1, o), (1, o)) for o in (-.34, .34)] + [((o, -1), (o, 1)) for o in (-.45, 0, .45)]
        head("bars", merge([kit.tube([(*on(63 * (p[0] + (q[0] - p[0]) * t), 63 * (p[1] + (q[1] - p[1]) * t), 52), S(4.5), S(4.5)) for t in (.04, .5, .96)], n=4, m=8) for p, q in bars]), pale, .002)

    def shine(x, y, z, a, b, roll):                      # a painted light patch on the ball
        d = Vector((x, y, z)).normalized()
        u = Vector((0, 0, 1)).cross(d).normalized()
        w = d.cross(u)
        u, w = u * math.cos(roll) + w * math.sin(roll), w * math.cos(roll) - u * math.sin(roll)
        def on_ball(p):
            p = p * (1.003 / math.sqrt(sum((c / r) ** 2 for c, r in zip(p, R))))
            return MID + p / K
        o = kit.mesh("shine", kit.rings([[on_ball(d * 200 + float(k) * (u * a * math.cos(t) + w * b * math.sin(t))) for t in turns[::4]] for k in np.linspace(.02, 1, 6)]), kit.flat("shine", hexc("#ffc861")))
        o.visible_shadow = False
        h.skin(o, ["head"])
    for s in (1, -1):
        shine(s * 150, 60, 175, 34, 9, s * .5)
        shine(s * 188, 30, 128, 13, 7, s * .6)
        shine(s * 95, 170, 150, 40, 10, s * .25)

    # Broth, a painted glow behind the noodles.
    pot = kit.mesh("broth", lens(SOUP, 1.02), kit.flat("broth", (1, 1, 1)))

    def glow(p):
        x, z = p.co.x * K, (p.co.z - MID.z) * K + 2
        edge = kit.smoothstep((math.hypot(x / GLASS[0], z / GLASS[1]) - .55) / .5) * kit.smoothstep((z + 60) / 120)
        warm = kit.smoothstep((-z - 5) / 80)
        base = Vector(hexc("#9a3a08")).lerp(Vector(hexc("#5f2c26")), edge)
        return base.lerp(Vector(hexc("#dc5a0c")), warm)
    painted("broth", glow, pot)
    h.skin(pot, ["head"])
    rnd = random.Random(4)
    specks = []
    for _ in range(46):
        a, r = rnd.uniform(-.35, math.pi + .35), rnd.uniform(.80, .96)
        specks.append(kit.ball(lay(GLASS[0] * r * math.cos(a), GLASS[1] * r * math.sin(a), SOUP + 1), (S(rnd.choice((1.2, 1.6, 2.3))),) * 3))
    h.skin(kit.mesh("specks", merge(specks), kit.flat("specks", hexc("#e8c9b4"))), ["head"])

    # What floats in it. The same recipe at three levels gives the shapes for sloshing.
    noodles = [(rnd.uniform(-.92, .8), rnd.uniform(.04, .93), rnd.uniform(.16, .42), rnd.uniform(.05, .13), rnd.uniform(0, 6), rnd.uniform(5, 11)) for _ in range(46)]
    herbs = [(rnd.uniform(-.9, .9), rnd.uniform(.05, .8), rnd.uniform(9, 15), rnd.uniform(6, 9)) for _ in range(20)]
    levels = {"rest": Broth(), "slosh": Broth(tilt=.24), "swell": Broth(rise=20)}

    def surface(b, nu=60, nv=10): return [lay(*b.at(u, v), SOUP + 1.5) for v in np.linspace(0, 1, nv) for u in np.linspace(-1, 1, nu)], [(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(nv - 1) for i in range(59)]
    def strands(b, pick): return merge([noodle([(*b.at(max(-.97, min(.97, u + l * t)), max(.03, min(.95, v + w * math.sin(ph + 5 * t)))), hh) for t in np.linspace(0, 1, 6)], 4.2, 20, 7) for i, (u, v, l, w, ph, hh) in enumerate(noodles) if i % 2 == pick])
    def greens(b): return merge([kit.ball(lay(*b.at(u, v), SOUP + 7), (S(w), S(5), S(t))) for u, v, w, t in herbs])
    def radish(b, w, t, up): return kit.ball(lay(*b.at(-.38, .30), SOUP + up), (S(w), S(6), S(t)))

    def floats(name, mat, make, width):
        return face.morph(name, mat, make(levels["rest"]), width, slosh=make(levels["slosh"]), swell=make(levels["swell"]))
    soup = floats("soup", kit.flat("soup", (1, 1, 1)), surface, 0)
    painted("soup", lambda p: Vector(hexc("#ffa030")).lerp(Vector(hexc("#c9540d")), min(1, .35 + (p.index // 60) / 6) if p.index >= 60 else 0), soup)
    floats("noodles.a", kit.toon("noodle.a", hexc("#ffb63f"), hexc("#e58a22")), lambda b: strands(b, 0), .0012)
    floats("noodles.b", kit.toon("noodle.b", hexc("#f59425"), hexc("#d0701a")), lambda b: strands(b, 1), .0012)
    floats("herbs", kit.toon("herbs", hexc("#6f8a1f"), hexc("#4c6416")), greens, .0014)
    floats("radish", kit.toon("radish", hexc("#ffd9cf"), hexc("#efb0a4")), lambda b: radish(b, 33, 12, 13), .0016)
    floats("radish.in", kit.toon("radish.in", hexc("#f7a596"), hexc("#dc8577")), lambda b: radish(b, 26, 7.5, 15), 0)

    # The face itself.
    dough = kit.toon("noodle", NOODLE, NOODLE_DARK)
    for s, k in ((1, "L"), (-1, "R")):
        face.morph("eye." + k, dough, eye(s, "rest"), shut={x: eye(s, x, True) for x in EYES}, **{x: eye(s, x) for x in MOODS}, left=eye(s, "rest", dx=16), right=eye(s, "rest", dx=-16))
        face.morph("brow." + k, dough, brow(s, "rest"), **{x: brow(s, x) for x in MOODS}, up=brow(s, "rest", 16), down=brow(s, "rest", -9))
    face.morph("leaf", kit.toon("leaf", LEAF, hexc("#4a6f16")), leaf("rest"), .002, **{x: leaf(x) for x in MOODS}, bob=leaf("rest", 9))
    face.morph("veins", kit.flat("veins", hexc("#466a14")), leaf("rest", veins=True), 0, **{x: leaf(x, veins=True) for x in MOODS}, bob=leaf("rest", 9, True))

    # A painted highlight, and glass over everything.
    pane = kit.mesh("glass", lens(0), glass_look())
    pane.visible_shadow = False
    h.skin(pane, ["head"])
    for cx, cz, rx, rz, tilt in ((-116, 108, 37, 14, .56),):
        c, d = math.cos(tilt), math.sin(tilt)
        spot = [[lay(cx + k * (rx * math.cos(a) * c - rz * math.sin(a) * d), cz + k * (rx * math.cos(a) * d + rz * math.sin(a) * c), SOUP + 1.2) for a in turns[::4]] for k in np.linspace(.02, 1, 7)]       # under the noodles, so that it never hides a brow
        o = kit.mesh("highlight", kit.rings(spot), kit.flat("highlight", hexc("#fff1e2")))
        o.visible_shadow = False
        h.skin(o, ["head"])

    # Collar: rests on the shoulders, lower in front and behind.
    loops = []
    for a in turns:
        dip = kit.smoothstep(math.cos(a) ** 2 * 1.35)
        at = lambda k, y: (X(k * 206) * math.sin(a), Y(994) - S(k * 150) * math.cos(a), Z(y))
        loops.append([at(.42, 478), at(.80, 492 + 14 * dip), at(.99, 486 + 22 * dip), at(1.03, 489 + 22 * dip), at(1.05, 526 + 32 * dip), at(1.02, 531 + 32 * dip), at(.95, 530 + 30 * dip), at(.42, 512)])
    add(kit.mesh("collar", ring(loops), brass), ["chest"])
    studs = [kit.ball((X(216) * math.sin(a), Y(994) - S(158) * math.cos(a), Z(508 + 27 * kit.smoothstep(math.cos(a) ** 2 * 1.35))), (S(9),) * 3) for a in np.linspace(.22, 2 * math.pi + .22, 14, endpoint=False)]
    add(kit.mesh("studs", merge(studs), pale), ["chest"], width=.0025)

    # Shirt over the belly, with the dragon printed on it.
    TRUNK = {"hips": .24, "spine": .27, "chest": .20}
    parts = [kit.stack(slices(BELLY), n=60, m=64)]
    for s in (1, -1):
        parts.append(kit.tube(path([(120, 975, 545, 40, 60), (165, 972, 562, 44, 72), (200, 969, 590, 52, 80), (212, 967, 606, 50, 74)], s)))
    cloth = kit.toon("shirt", BLUE, BLUE_DARK)
    shirt = kit.blob("shirt", parts, cloth, voxel=.0065, soften=5)
    kit.calm_light(shirt, 40)

    def place(p):
        if p.y > Y(1000):
            return -5, -5
        r = 246
        return .5 + (r * math.asin(max(-1, min(1, p.x * K / r))) - 2) / 374, .5 + (p.z * K - (1096 - 712)) / 374
    print_on(shirt, cloth, ART / "dragon_lit.png", ART / "dragon_shade.png", place)
    add(shirt, ["hips", "spine", "chest", "arm.L", "arm.R"], .03, thick=TRUNK)

    for s, k in ((1, "L"), (-1, "R")):                   # a hem gives the sleeve a clean edge
        hem = kit.tube(path([(196, 969, 584, 44, 70), (206, 968, 598, 53, 80), (218, 966, 616, 55.5, 82), (228, 965, 632, 56, 81), (230, 965, 636, 52, 76), (230.5, 965, 637, 12, 16)], s), n=50)
        add(kit.mesh("hem." + k, hem, kit.toon("hem", BLUE, BLUE_DARK)), ["arm." + k])

    # Trousers and boots.
    legs = [kit.stack(slices([(925, 60, 1050, 920), (905, 150, 1090, 880), (880, 190, 1120, 850), (850, 196, 1130, 842), (825, 190, 1125, 845), (815, 100, 1060, 900)]))]
    for s in (1, -1):
        legs.append(kit.tube(path([(100, 985, 880, 92, 125), (104, 982, 915, 90, 115), (107, 978, 938, 85, 106), (108, 975, 955, 82, 100), (108, 973, 968, 70, 84), (108, 973, 973, 60, 74)], s)))
    pants = kit.blob("trousers", legs, kit.toon("trousers", TROUSERS, hexc("#241b1e")), voxel=.0065, soften=4)
    kit.calm_light(pants, 90)
    add(pants, ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"], .03, thick={"hips": .17, "thigh.L": .09, "thigh.R": .09, "shin.L": .09, "shin.R": .09})
    leather, sole = kit.toon("boot", BOOT, hexc("#1b1618")), kit.toon("sole", hexc("#3a3132"), hexc("#1b1618"))
    for s, k in ((1, "L"), (-1, "R")):
        boot = kit.blob("boot." + k, [kit.tube(path([(108, 973, 950, 54, 68), (108, 973, 1000, 55, 70), (109, 973, 1050, 56, 70)], s)),
                                      kit.tube(path([(112, 955, 1054, 60, 40), (117, 1000, 1052, 63, 42), (122, 1050, 1060, 69, 36), (124, 1086, 1067, 68, 29)], s))], leather, voxel=.005, soften=8)
        for vert in boot.data.vertices:
            vert.co.z = max(vert.co.z, S(12))
        kit.calm_light(boot, 30)
        add(boot, ["foot." + k])
        line = kit.smooth([(1122, 26), (1108, 56), (1060, 73), (1000, 68), (950, 66), (912, 54), (902, 26)], 20)
        edge = [(X(s * 122) * (1 if d > 1000 else .97) + X(w), Y(d)) for d, w in line] + [(X(s * 122) * (1 if d > 1000 else .97) - X(w), Y(d)) for d, w in line[::-1]]
        add(kit.mesh("sole." + k, kit.rings([[(x, y, z) for x, y in edge] for z in (0, S(17))]), sole, False), ["foot." + k], width=.004)

    # Arms and hands; separate fingers, so that ink runs between them.
    for s, k in ((1, "L"), (-1, "R")):
        skin = kit.toon("skin.arm", SKIN, SKIN_DARK)
        arm = [kit.tube(path([(212, 967, 606, 36, 50), (224, 966, 626, 46, 65), (244, 962, 660, 48, 64), (258, 959, 684, 44, 54), (270, 959, 708, 47, 58), (283, 961, 736, 42, 52), (294, 963, 760, 35, 41), (299, 964, 776, 38, 34), (306, 964, 797, 42, 27), (309, 964, 808, 41, 22)], s), n=48),
               kit.tube(path([(282, 962, 768, 16, 16), (272, 961, 786, 16, 15), (276, 961, 802, 13, 12)], s))]
        o = add(kit.blob("arm." + k, arm, skin, voxel=.004, soften=4), ["arm." + k, "fore." + k, "hand." + k], .018, .004)
        for i, (dx, l, fan) in enumerate(((-30, 46, -.06), (-10, 53, .0), (10, 50, .06), (29, 41, .13))):
            x, y, d = 308 + dx * .96, 803 - dx * .24, 964
            pts, turn = [(x, d, y, 11, 11), (x + 3, d, y + 10, 11.4, 11.4)], .24 + fan
            x, y = x + 3, y + 10
            for part, bend in ((.45, .20 + i * .06), (.32, .50 + i * .08), (.23, .80 + i * .10)):
                along = l * part * math.cos(bend)
                x, y, d = x + along * math.sin(turn), y + along * math.cos(turn), d - l * part * math.sin(bend)
                pts.append((x, d, y, 11 - part * 2, 11 - part * 2))
            add(kit.mesh(f"finger{i}." + k, kit.tube(path(pts, s), m=16), skin), ["hand." + k], width=.003)
        add(kit.mesh("thumb." + k, kit.tube(path([(276, 961, 776, 15, 15), (266, 960, 796, 14, 14), (264, 957, 815, 12.5, 12.5), (268, 952, 832, 11, 11)], s), m=16), skin), ["hand." + k], width=.003)

    def folds(o, bones, rows, color, thick={}):
        on = kit.Face(o)
        for s, k in ((1, "L"), (-1, "R")):
            for i, (pts, w) in enumerate(rows):
                h.skin(on.part(f"{o.name}.fold{i}{k}", color, 1, rest=kit.stroke([(s * X(x), Z(y)) for x, y in pts], S(w), blunt=1)), bones(k), .03, thick)
    folds(shirt, lambda k: ["hips", "spine", "chest", "arm." + k], [([(176, 570), (166, 600), (150, 625)], 7), ([(190, 640), (176, 652), (158, 658)], 6)], BLUE_DARK, TRUNK)
    folds(pants, lambda k: ["hips", "thigh." + k, "shin." + k], [([(58, 905), (84, 912), (120, 930)], 9), ([(165, 905), (150, 925), (128, 940)], 8), ([(62, 950), (90, 944), (112, 948)], 7)], hexc("#241b1e"))
    for o, w in ink:
        if o.name.startswith(("rivets", "studs", "port.rivets", "bars", "vent.posts")):
            o.visible_shadow = False                     # tiny shadows only fray the big ones
        kit.ink_outline(o, w * 1.45)
    return h
