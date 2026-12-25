"""The warehouse of film two (scenes 5 to 13): a gigantic dark hall. Metres. Needs kit.stage(bg="#02040a", night=warehouse.NIGHT).

AXES. The main aisle runs along Y at x 0. +Y end (y 36): the big gate, the platform with aerial, microphone and switch above it, the eight organ pipes on the wall to its right.
  -Y end (y -35): the hatch with the end of the belt (x -4.2) and a small door. In the middle (y -3 to 3) a crossing: the second aisle runs along X, a small door at each end.
  Every aisle end has the same weak green lamp; no picture shows two of them.
FREE FLOOR. Main aisle x -2.5 to 2.5, y -34 to 35 (before the organ, y 23 to 35, up to x 4.1). Crossing y -2.9 to 2.9, x -21 to 21. Shelves 11.4 high, roof 15 to 17.
  Frosted pipes hang over the aisles at z 5.3: the robot and a hero on his shoulders pass under them.
LIGHT. key (red sun) = what people see each other by, throws the one shadow; rims (two blue suns without shadow) = the green edge on people. place["light"](f, eye, target) turns them for
  a camera. Shelves carry their light and shade painted on, throw no shadow and take none; a strong red spot, place["torch"], lights them within about 4 m.
  heroes: rtv02.crisp(h, place["key"]) and primm work as with any sun.
WIND SIGHT. fx.Sight(keep, dim=60): the hall is long, the usual 26 loses the gate. gusts() gives paths over the floor for fx.Wind.

build(gate_state="whole") returns
  key, rims, torch (energy 0: give it 700), light(f, eye, target)
  state(f, "whole" | "dented" | "fallen")   shows one gate; dent(f, 0..1) more or less dented; leaves (two roots, turn x from 0 upright to LYING) to let them fall by hand
  glow(f, 0..1)            amber light in the cracks and on the floor before the gate
  outside [objects]        snow, sea and sky behind the gate, seen when it is fallen; hide them to put another beach there
  platform z PLAT; mic (root, shake it), mic_tip, lever (root, turn y from LEVER[0] off to LEVER[1] on), grip (on the lever, for tiny Tiebi), aerial_tip
  pipes [8 dicts]          mouth (where the fan blows), top (where the rings come out), ice (object), long; 0 stands nearest to the gate and is the shortest
  melt(f, i, 0..1)         ice of pipe i: 0 frozen, 1 gone
  shelf (root), shelf_boxes [objects], tip(f, seconds)   the low shelf at x 2.6, y -11.4 to -8.6 falls into the aisle within FALL seconds. The scene is untouched before 0
  gap                      where the big box stands between the steel beams: place["gap"] is the point on the floor, its open side looks to +Y. Push the box in along -Y
  small                    the open box of the kettle and the ladle, a carton() on the shelf at x 2.6, y -14.2 to -11.4
  hatch (root, turn x 0 to 1.4), belt (its end), lamps [points]
transport(name) is the BIG BOX, carton(...) any other: root, flaps, sign (on its front), crack (upper corner), fold(f, amount or four amounts: front, back, left, right), 0 closed, .5 upright, 1 hanging out;
  transport also has burst(f, seconds): before 0 the front is whole, from 0 on it is torn open and the pieces fly. Every function with f sets keys for that frame only: call it on every frame, like all else in a scene, and give key and rims to scene.jumps."""
import math

import bpy
import kit
import numpy as np
from kit import ball, hexc, tube
from mathutils import Matrix, Quaternion, Vector
from sets.lab import UP, about, cuboid, gather, lathe, light as spot, merge, pipe, plate, root, solid, studs, turned

NIGHT = ((.86, .82, .84), (.16, .80, .40, .002, .085, .035), (.23, .23, .36, .001, .002, .006))      # what we see people by, green edge, darkness
W, BAY, DEEP, PITCH, LEVELS = 2.6, 2.8, 1.2, 1.4, 8                      # half aisle, one bay of shelves
Y0, Y1, X1, CROSS = -35.0, 36.0, 22.0, 3.0                               # ends of the hall, half width of the crossing
GATE, PLAT = (2.8, 5.4), 6.55                                            # half width and height of the gate, floor of the platform
BIG, SMALL = (1.24, 1.16, 1.10), (.74, .62, .50)                          # boxes: wide, deep, high
LEVER, LYING, FALL = (-.55, .95), 1.50, 2.0
LAMPS = [(0, Y1 - .16, 5.86), (0, Y0 + .1, 2.72), (X1 - .1, 0, 2.72), (-X1 + .1, 0, 2.72)]
SHOTS = {"205c": ((.3, -29.0, 1.2), (.05, 0, 3.6), 28), "205ca": ((-1.5, 19.2, 1.5), (1.15, 36, 6.0), 20), "205f": ((0, 25, 1.45), (0, 0, 1.75), 24), "206a": ((0, -18.4, 1.3), (.35, 0, 1.6), 27),
         "207b": ((-.3, -17.2, 1.2), (.35, 0, 1.75), 25), "208a": ((0, 12.4, 1.35), (0, 0, 1.20), 30), "208d": ((0, 19.2, 1.5), (0, 0, 1.45), 30), "208f": ((5.9, .75, 1.35), (13, -1.1, 1.35), 27),
         "209b": ((0, -9.6, 1.35), (0, 4, 1.55), 27), "209d": ((0, -9.6, 2.5), (0, 3, 2.35), 18), "210d": ((5.4, .9, 1.3), (12.5, -1.0, 1.2), 28), "211e": ((-.1, 15.6, 1.5), (.1, 36, 2.2), 28),
         "212a": ((-.6, 19.8, 1.35), (1.6, 32, 2.95), 25), "212c": ((-1.5, 18.6, 1.1), (1.7, 34, 4.0), 24), "212fa": ((.25, 31.7, 7.75), (-.05, 34.4, 7.42), 30), "212g": ((-2.0, 22.4, 1.25), (.9, 36, 3.1), 23)}


# ---------- colour ----------

DIALS = {}


def dial(tree, name, value=0.0):
    """The same keyed number in several materials."""
    n = tree.nodes.new("ShaderNodeValue")
    n.name, n.outputs[0].default_value = name, value
    DIALS.setdefault(name, []).append(n.outputs[0])
    return n.outputs[0]


def turn_dial(name, f, value):
    for s in DIALS[name]:
        s.default_value = value
        s.keyframe_insert("default_value", frame=f)


def paint(name, lit, dark, by="shade", fade=(3, 40), edge=True, high=True):
    """Surface of the hall in two tones that sinks into the dark far away. by="shade": tones painted on the faces, for shelves; "lamp": the key light decides, for round things;
    "ice": painted patches, because ice under one lamp would be one flat white. high: darker toward the roof."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    node, op, mix, attr = kit._tools(m)
    lit, dark = hexc(lit), hexc(dark)
    red, _, blue = node("ShaderNodeSeparateColor", node("ShaderNodeShaderToRGB", node("ShaderNodeBsdfDiffuse", (1, 1, 1, 1))), all_outputs=True)
    at = node("ShaderNodeNewGeometry", all_outputs=True)["Position"]
    soft = lambda x, a, b: node("ShaderNodeMapRange", x, a, b, 0, 1, interpolation_type="SMOOTHSTEP")
    add = lambda c, k, by_: node("ShaderNodeVectorMath", tuple(c), node("ShaderNodeCombineXYZ", by_, by_, by_), k, operation="MULTIPLY_ADD")
    if by == "shade":
        out = mix(op("LESS_THAN", attr("shade"), .5), dark, lit)
        out = mix(op("GREATER_THAN", red, 1.5), out, tuple(min(1, c * 2.1) for c in lit))
    elif by == "ice":
        spots = N.new("ShaderNodeTexNoise")
        spots.inputs["Scale"].default_value, spots.inputs["Detail"].default_value = 1, 1
        L.new(node("ShaderNodeVectorMath", at, (4.5, 4.5, 1.1), operation="MULTIPLY"), spots.inputs["Vector"])
        out = mix(op("GREATER_THAN", spots.outputs[0], .53), lit, dark)
    else:
        out = mix(op("GREATER_THAN", red, .30), dark, lit)
        if edge:
            out = mix(op("MULTIPLY", op("GREATER_THAN", blue, .30), op("LESS_THAN", red, .30)), out, tuple(a * b + c for a, b, c in zip(lit, (.3, 1, .5), (.0, .07, .03))))
    if fade:
        out = mix(soft(node("ShaderNodeCameraData", all_outputs=True)["View Distance"], *fade), out, hexc("#03060f"))
    if fade and high:
        out = mix(op("MULTIPLY", soft(node("ShaderNodeSeparateXYZ", at, all_outputs=True)[2], 2.6, 9.5), .55), out, hexc("#03060f"))      # and high up
    for p in LAMPS if fade else ():                                                      # the green lamps colour what is round them
        near = op("POWER", op("SUBTRACT", 1, soft(node("ShaderNodeVectorMath", at, p, operation="DISTANCE", all_outputs=True)["Value"], 0, 6)), 2)
        if p[1] > 0:                                                     # the platform keeps the light of the gate lamp below it
            near = op("MULTIPLY", near, op("LESS_THAN", node("ShaderNodeSeparateXYZ", at, all_outputs=True)[2], PLAT - .12))
        out = add((.002, .055, .022), out, near)
    if by == "floor":
        x, y, _ = node("ShaderNodeSeparateXYZ", at, all_outputs=True)
        ix, iy, iz = node("ShaderNodeSeparateXYZ", node("ShaderNodeNewGeometry", all_outputs=True)["Incoming"], all_outputs=True)
        waves = N.new("ShaderNodeTexNoise")
        waves.inputs["Scale"].default_value, waves.inputs["Detail"].default_value = 1, 1
        L.new(node("ShaderNodeVectorMath", at, (.6, 2.4, 1), operation="MULTIPLY"), waves.inputs["Vector"])
        ripple = op("SUBTRACT", waves.outputs[0], .5)
        saw = lambda a: op("FRACT", op("DIVIDE", op("ADD", a, 100 * BAY), BAY))
        beside = lambda a, b, half: op("GREATER_THAN", op("ABSOLUTE", a), op("SUBTRACT", half - .22, op("MULTIPLY", saw(b), .85)))
        cross = op("LESS_THAN", op("ABSOLUTE", y), CROSS)
        shaded = op("ADD", op("MULTIPLY", op("SUBTRACT", 1, cross), beside(x, y, W)), op("MULTIPLY", op("MULTIPLY", cross, op("GREATER_THAN", op("ABSOLUTE", x), W + .9)), beside(y, x, CROSS)))
        out = mix(op("MULTIPLY", shaded, op("LESS_THAN", op("ABSOLUTE", op("ADD", y, 2.8)), 25.4)), out, dark)

        def streak(p, wide, across, along, i_across, i_along, half):
            """Where a wet floor would mirror a light: follow the glance down and up again to the wall with the lamp."""
            a, b = (0, 1) if along is y else (1, 0)
            t = op("DIVIDE", op("SUBTRACT", p[b], along), op("MULTIPLY", i_along, -1))
            off = op("ABSOLUTE", op("ADD", op("SUBTRACT", op("ADD", across, op("MULTIPLY", op("MULTIPLY", i_across, -1), t)), p[a]), op("MULTIPLY", ripple, wide * 3)))
            high = op("MULTIPLY", iz, t)
            k = op("MULTIPLY", op("SUBTRACT", 1, soft(off, wide * .75, wide)), op("SUBTRACT", 1, soft(high, p[2] * 1.2, p[2] * 1.2 + 16)))
            return op("MULTIPLY", op("MULTIPLY", k, op("GREATER_THAN", t, 0)), op("LESS_THAN", op("ABSOLUTE", across), half))
        for i, p in enumerate(LAMPS):
            q = (x, y, ix, iy, W + .1) if i < 2 else (y, x, iy, ix, CROSS)
            out = mix(op("MULTIPLY", streak(p, .8, *q), .45), out, hexc("#0f7a48"))
        out = mix(op("MULTIPLY", op("MULTIPLY", streak((.2, Y1, 2.2), 1.0, x, y, ix, iy, 5), dial(m.node_tree, "glow")), .8), out, hexc("#c4701c"))
    L.new(node("ShaderNodeEmission", out), N.new("ShaderNodeOutputMaterial").inputs[0])
    return m


def ink():
    return bpy.data.materials.get("edge") or kit.flat("edge", kit.INK, glow=True)


# ---------- hard things in one piece ----------

class Bag:
    """Collects faces with painted light and shade, and ink lines, into two meshes that can stand in many places."""

    def __init__(self, line=.014):
        self.v, self.f, self.shade, self.which, self.mats, self.lv, self.lf, self.line = [], [], [], [], [], [], [], line

    def face(self, pts, mat, shade=0):
        if mat not in self.mats:
            self.mats.append(mat)
        self.f.append(tuple(range(len(self.v), len(self.v) + len(pts))))
        self.v += [tuple(p) for p in pts]
        self.shade.append(shade)
        self.which.append(self.mats.index(mat))

    def rule(self, p, q, wide=None):
        """An ink line from p to q."""
        p, q, r = Vector(p), Vector(q), (wide or self.line) / 2
        _, o = about(q - p, 4, math.pi / 4)
        i = len(self.lv)
        self.lv += [tuple(e + d * r * 1.41) for e in (p, q) for d in o]
        self.lf += [(i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j) for j in range(4)]

    def cuboid(self, x, y, z, mat, cut=None, top=0, lines=True):
        """Front (-Y) is lit, or lit with a slanted shade: cut = (part of the width, part of the height). The other sides are dark."""
        (a, b), (c, d), (e, g) = x, y, z
        if cut:
            m, h = a + (b - a) * cut[0], e + (g - e) * cut[1]
            self.face([(a, c, e), (m, c, e), (b, c, h), (b, c, g), (a, c, g)], mat, 0)
            self.face([(m, c, e), (b, c, e), (b, c, h)], mat, 1)
        else:
            self.face([(a, c, e), (b, c, e), (b, c, g), (a, c, g)], mat, 0)
        self.face([(b, d, e), (a, d, e), (a, d, g), (b, d, g)], mat, 1)
        self.face([(a, d, e), (a, c, e), (a, c, g), (a, d, g)], mat, 1)
        self.face([(b, c, e), (b, d, e), (b, d, g), (b, c, g)], mat, 1)
        self.face([(a, c, g), (b, c, g), (b, d, g), (a, d, g)], mat, top)
        self.face([(a, d, e), (b, d, e), (b, c, e), (a, c, e)], mat, 1)
        if lines:
            P = [(a, c, e), (b, c, e), (b, c, g), (a, c, g), (a, d, e), (b, d, e), (b, d, g), (a, d, g)]
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (3, 7), (2, 6), (0, 4), (1, 5), (6, 7), (4, 7), (5, 6)):
                self.rule(P[i], P[j])

    def beam(self, p, q, thick, mat, lines=(0, 1, 2, 3)):
        """A square bar between two points."""
        p, q = Vector(p), Vector(q)
        _, o = about(q - p, 4, math.pi / 4)
        A, B = ([e + d * thick * .707 for d in o] for e in (p, q))
        for j in range(4):
            k = (j + 1) % 4
            out = (o[j] + o[k]).normalized()
            self.face([A[j], A[k], B[k], B[j]], mat, 0 if out.z > .4 or out.y < -.6 else 1)
        for j in lines:
            self.rule(A[j], B[j])

    def make(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.which)
        me.attributes.new("shade", "FLOAT", "FACE").data.foreach_set("value", [float(s) for s in self.shade])
        ln = bpy.data.meshes.new(name + ".edges")
        ln.from_pydata(self.lv, [], self.lf)
        ln.materials.append(ink())
        return me, ln


def put(name, meshes, at=(0, 0, 0), turn=0.0, parent=None):
    """One more copy of a finished bag."""
    out = []
    for me in meshes:
        o = bpy.data.objects.new(name + (".edges" if me is meshes[1] else ""), me)
        bpy.context.collection.objects.link(o)
        if out:
            o.parent = out[0]
        else:
            o.location, o.rotation_euler.z, o.parent = at, turn, parent
        o.visible_shadow = False
        out.append(o)
    return out[0]


# ---------- shelves ----------

def goods(rnd, x0, x1, room):
    """Boxes for one board: (x span, front, depth, z span over the board, shade)."""
    x, out = x0 + rnd.uniform(.02, .10), []
    while x < x1 - .42:
        w = min(rnd.choice((.48, .62, .78, .95)) * rnd.uniform(.93, 1.07), x1 - x)
        h = rnd.choice((.46, .62, .80, .96)) * rnd.uniform(.95, 1.05)
        front, deep = rnd.uniform(.07, .20), rnd.uniform(.72, .88)
        shade = lambda: (rnd.uniform(.30, .75), rnd.uniform(.45, .95))
        if rnd.random() > .06:
            out.append(((x, x + w), front, deep, (0, h), shade()))
            if h < .52 and w > .6 and rnd.random() < .7:
                out.append(((x + .04, x + w * rnd.uniform(.72, .95)), front + rnd.uniform(.02, .08), deep - .1, (h + .002, h + rnd.uniform(.36, .46)), shade()))
        x += w + rnd.choice((.02, .03, .05, .16))
    return out


def one_box(b, look, x, front, deep, z, cut):
    b.cuboid(x, (front, front + deep), z, look["card"], cut)
    m, t = (x[0] + x[1]) / 2, min(.055, (x[1] - x[0]) * .09)
    b.face([(m - t, front - .004, z[1] - .17), (m + t, front - .004, z[1] - .17), (m + t, front - .004, z[1] - .008), (m - t, front - .004, z[1] - .008)], look["tape"], 0)


def frame(b, look, x, levels, back=True):
    """The side of a shelf at x: two posts with holes, and braces between them."""
    top = .18 + PITCH * levels + .12
    for y in (0, DEEP - .09):
        b.cuboid((x - .055, x + .055), (y, y + .09), (0, top), look["steel"])
    b.cuboid((x - .10, x + .10), (-.05, .14), (0, .025), look["steel"])
    for z in np.arange(.16, min(top, 7.5) - .1, .20):
        b.face([(x - .016, -.004, z), (x + .016, -.004, z), (x + .016, -.004, z + .085), (x - .016, -.004, z + .085)], look["hole"], 1)
    for s in (-1, 1):                                                    # the far lamp draws a thin green line down the post
        a, c = sorted((x + s * .036, x + s * .046))
        b.face([(a, -.004, .03), (c, -.004, .03), (c, -.004, top), (a, -.004, top)], look["green"], 0)
    z, s = .3, 1
    while z + 1.0 < top:
        p, q = ((x, .09, z), (x, DEEP - .09, z + 1.0))[::s]
        b.beam((p[0], p[1], z), (q[0], q[1], z + 1.0), .045, look["steel"], (0, 2))
        z, s = z + 1.0, -s


def boards(b, look, levels, first=0, x0=.055, x1=BAY - .055):
    for k in range(first, levels + 1):
        z = .18 + PITCH * k
        b.cuboid((x0, x1), (.012, .06), (z - .13, z), look["steel"])
        b.face([(x0, .008, z - .024), (x1, .008, z - .024), (x1, .008, z - .015), (x0, .008, z - .015)], look["green"], 0)
        b.cuboid((x0, x1), (.0605, DEEP - .03), (z - .045, z - .006), look["steel"], lines=levels < LEVELS)


def bay(look, seed, levels=LEVELS, first=0, skip=None):
    """One bay with everything on it, front at y 0 looking to -Y, x 0 to BAY, with the post at x 0. skip = (board, from x, to x) stays free."""
    rnd, b = np.random.default_rng(seed), Bag()
    frame(b, look, 0, levels)
    boards(b, look, levels, first)
    b.face([(0, DEEP, 0), (BAY, DEEP, 0), (BAY, DEEP, .18 + PITCH * levels), (0, DEEP, .18 + PITCH * levels)], look["black"], 1)
    for k in range(first, levels):
        for x, front, deep, z, cut in goods(rnd, .09, BAY - .09, PITCH - .2):
            if skip and k == skip[0] and x[1] > skip[1] and x[0] < skip[2]:
                continue
            one_box(b, look, x, front, deep, tuple(.18 + PITCH * k + q for q in z), cut)
    return b


# ---------- things that fly and land ----------

class Thrown:
    """Path of a hard thing that is let go at `p` with `v`, lies down at last with rotation `end`, its middle `rest` above the floor."""

    def __init__(self, p, turn, v, end, rest, spins=1):
        self.p, self.turn, self.v, self.end, self.rest = Vector(p), turn, Vector(v), end, rest
        self.air = (self.v.z + math.sqrt(self.v.z ** 2 + 19.6 * max(p[2] - rest, .001))) / 9.8
        self.axis, self.spins = Vector((-self.v.y, self.v.x, .3)).normalized(), spins

    def at(self, t):
        k = min(t, self.air)
        p = self.p + self.v * k - Vector((0, 0, 4.9 * k * k))
        if t > self.air:
            p.z = self.rest
            p += Vector((self.v.x, self.v.y, 0)) * .10 * (1 - math.exp(-(t - self.air) * 7))
        u = k / self.air
        return p, Quaternion(self.axis, 2 * math.pi * self.spins * (u - 1) * (u < 1)) @ self.turn.slerp(self.end, u)


def key(o, f, **fields):
    for k, v in fields.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


# ---------- boxes with flaps ----------

def carton(name="box", size=SMALL, at=(0, 0, 0), turn=0.0, torn=False):
    """Plain orange cardboard, stands on its origin, front to -Y. The walls are WALL thick, inside it is empty."""
    w, d, h = size[0] / 2, size[1] / 2, size[2]
    t, line = .018, .007 if size[0] < 1 else .010
    card = bpy.data.materials.get("cardboard") or paint("cardboard", "#c4631f", "#6b3315", "lamp", fade=None, edge=False)
    tape = bpy.data.materials.get("parcel tape") or paint("parcel tape", "#cf9659", "#74502f", "lamp", fade=None, edge=False)
    b = root(f"warehouse.{name}", at, turn)
    old = set(bpy.data.objects)
    B = lambda n, x, y, z, m=card, k=line: kit.box(f"warehouse.{name} {n}", x, y, z, m, k)
    B("bottom", (-w + t, w - t), (-d + t, d - t), (.002, t))
    for s, n in ((-1, "left"), (1, "right")):
        B(n, tuple(sorted((s * (w - t), s * w))), (-d, d), (0, h))
    B("back", (-w + t, w - t), (d - t, d), (0, h))
    front = [B("front", (-w + t, w - t), (-d, -d + t), (0, h)), B("tape", (-.05, .05), (-d - .004, -d - .0005), (h - .20, h - .012), tape, 0)]
    flaps, long = [], d - .003
    for n, hinge, x, y, z in (("front", (0, -d, h), (-w + .002, w - .002), (0, long), (t + .001, 2 * t)), ("back", (0, d, h), (-w + .002, w - .002), (-long, 0), (t + .001, 2 * t)),
                              ("left", (-w, 0, h), (0, long), (-d + .004, d - .004), (.001, t - .001)), ("right", (w, 0, h), (-long, 0), (-d + .004, d - .004), (.001, t - .001))):
        r = root(f"warehouse.{name} flap {n}", hinge)
        o = B("flap " + n, x, y, z)
        o.parent = r
        flaps.append(r)

    def fold(f, amount):
        a = [k * 3.95 for k in (amount if isinstance(amount, (tuple, list)) else [amount] * 4)]
        for r, e in zip(flaps, ((a[0], 0, 0), (-a[1], 0, 0), (0, -a[2], 0), (0, a[3], 0))):
            key(r, f, rotation_euler=e)
    out = dict(root=b, flaps=flaps, fold=fold, sign=root(f"warehouse.{name} sign", (0, -d - .003, h * .56)), crack=root(f"warehouse.{name} crack", (w * .97, -d, h * .97)), size=size)
    if torn:
        rnd = np.random.default_rng(5)
        n = 34
        turnaround = np.linspace(-math.pi, math.pi, n, endpoint=False)
        rim = lambda a, k=1.0: (lambda c, s: (lambda q: (c * q * w * k, h / 2 + s * q * h / 2 * k))(1 / max(abs(c), abs(s))))(math.cos(a), math.sin(a))
        inner = [rim(a, .97 - .13 * (i % 2) - rnd.uniform(0, .08)) for i, a in enumerate(turnaround)]
        ruin = [plate(f"warehouse.{name} torn front", [rim(a, .998) for a in turnaround], inner, (-d, -d + t), card, line)]
        for i in range(0, n, 3):                                         # tongues of cardboard, bent out
            (ax, az), (bx, bz) = inner[i], inner[(i + 2) % n]
            mx, mz = (ax + bx) / 2, (az + bz) / 2
            to = Vector((mx, 0, mz - h / 2)).normalized() * rnd.uniform(.02, .12) + Vector((0, -rnd.uniform(.14, .30), 0))
            tip_ = Vector((mx, -d, mz)) + to
            pts = [Vector((ax, -d - .004, az)), Vector((bx, -d - .004, bz)), tip_]
            v = [tuple(p) for p in pts] + [tuple(p + Vector((0, .012, 0))) for p in pts]
            ruin.append(kit.edges(kit.mesh(f"warehouse.{name} tongue", (v, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), card, False), .006))
        bits, paths = [], []
        for i in range(30):
            r = rnd.uniform(.05, .16)
            m = int(rnd.integers(3, 6))
            ring = [(math.cos(a) * r * rnd.uniform(.6, 1.2), math.sin(a) * r * rnd.uniform(.6, 1.1)) for a in np.sort(rnd.uniform(0, .8, m) + np.arange(m) * 2 * math.pi / m)]
            v = [(x, y, z) for z in (-.007, .007) for x, y in ring]
            o = kit.mesh(f"warehouse.{name} scrap", (v, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]), card, False)
            kit.edges(o, .006).rotation_mode = "QUATERNION"
            bits.append(o)
            paths.append(Thrown((rnd.uniform(-w, w) * .8, -d - .05, rnd.uniform(.15, h)), Quaternion((1, 0, 0), math.pi / 2), (rnd.uniform(-1.6, 1.6), rnd.uniform(-4.2, -1.0), rnd.uniform(.5, 3.4)),
                                Quaternion((0, 0, 1), rnd.uniform(0, 6)), .010 + .001 * i, rnd.integers(1, 4)))
        whole = [x for o in front for x in (o, *o.children)]
        ruin = [x for o in ruin for x in (o, *o.children)]
        chips = [x for o in bits for x in (o, *o.children)]

        def burst(f, seconds):
            for o in whole:
                key(o, f, hide_render=seconds >= 0)
            for o in ruin + chips:
                key(o, f, hide_render=seconds < 0)
            for o, p in zip(bits, paths):
                at_, q = p.at(max(seconds, 0))
                key(o, f, location=at_, rotation_quaternion=q)
        out.update(burst=burst, scraps=bits)
        burst(1, -1)
        for o in ruin + chips + whole + bits:
            o.animation_data_clear()
    for o in set(bpy.data.objects) - old:
        if not o.parent:
            o.parent = b
    return out


def transport(name="transport", at=(0, 0, 0), turn=0.0):
    """The big transport box, the same in every shot."""
    return carton(name, BIG, at, turn, torn=True)


# ---------- frost ----------

def rough(points, r, rnd, step=.16, m=14, k=(1.02, 1.22)):
    """A lumpy sleeve of frost round a straight pipe."""
    a, b = map(Vector, points)
    n = max(3, int((b - a).length / step))
    _, o = about(b - a, m)
    return kit.rings([[tuple(a.lerp(b, i / n) + d * r * rnd.uniform(*k) * (.8 if i in (0, n) else 1) * (1.05 if d.z > 0 else 1)) for d in o] for i in range(n + 1)])


def icicle(p, long, r):
    return kit.rings([[(p[0] + math.cos(g) * r * k, p[1] + math.sin(g) * r * k, p[2] - long * u) for g in np.linspace(0, 2 * math.pi, 7, endpoint=False)] for u, k in ((-.06, 1), (0, 1.05), (.4, .62), (1, .05))])


def frosted(name, look, points, r, seed=1, sleeves=.55, dense=.17, ink_=.012):
    """Pipe through corner points; frost covers `sleeves` of its straight parts, icicles hang under the level ones."""
    rnd, white, ice = np.random.default_rng(seed), [], []
    pipe(name, points, r, look["pipe"], ink_)
    rings = []
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        l, way = (b - a).length, (b - a).normalized()
        u = r * 2.5
        while u < l - r * 2.5:
            part = min(rnd.uniform(1.2, 3.2), l - r * 2.5 - u)
            if rnd.random() < sleeves and part > .5:
                white.append(rough((a + way * u, a + way * (u + part)), r, rnd))
                if abs(way.z) < .5:
                    t = u + .05
                    while t < u + part:
                        p = a + way * t + Vector((-way.y, way.x, 0)) * rnd.uniform(-.45, .45) * r
                        ice.append(icicle((p.x, p.y, p.z - r * .85), rnd.choice((.12, .2, .32, .5)) * rnd.uniform(.7, 1.2) * (.55 + r), rnd.uniform(.018, .034)))
                        t += rnd.uniform(.5, 1.5) * dense
            else:
                rings.append(lathe(a + way * (u + part * .5), way, [(0, r), (0, r * 1.25), (.09, r * 1.25), (.09, r)], 18))
            u += part + .1
    solid(name + " collars", merge(rings or [ball(points[0], (.01,) * 3)]), look["pipe"], ink_)
    if white:
        solid(name + " frost", merge(white), look["frost"], ink_ * .8, 180)
        solid(name + " icicles", merge(ice or [ball(points[0], (.01,) * 3)]), look["ice"], .007, 180)


# ---------- the end with the gate ----------

BLOWS = ((-.9, 2.7, 2.1, .85), (1.35, 1.9, 1.7, .75), (.9, 4.0, 1.3, .45), (-2.0, 1.2, 1.0, .30))          # x, z, reach, depth


def dented(x, z):
    """How far the blows have pushed the gate in at (x, z)."""
    bump = lambda cx, cz, r, k: k * max(0, 1 - ((x - cx) ** 2 + (z - cz) ** 2) / r ** 2) ** 1.4
    return -sum(bump(*b) for b in BLOWS)


def dragged(x, z):
    """How far they have pulled the steel sideways: (x, z)."""
    out = Vector((0, 0))
    for cx, cz, r, k in BLOWS:
        u = min(1, math.hypot(x - cx, z - cz) / r)
        out += Vector((cx - x, cz - z)) * k * .55 * (1 - u) ** 1.5
    return out


def leaf(look, s, parent):
    """One dented half of the gate, hung on `parent` at the foot of its middle; shape key `dent`."""
    cx, w, h = s * GATE[0] / 2, GATE[0] / 2 - .012, GATE[1] - .03
    rnd = np.random.default_rng(8 + s)
    nx, nz = 5, 9
    P = [[(-w + 2 * w * i / nx + (rnd.uniform(-.13, .13) if 0 < i < nx else 0), .02 + h * j / nz + (rnd.uniform(-.13, .13) if 0 < j < nz else 0)) for i in range(nx + 1)] for j in range(nz + 1)]
    v, f = [], []
    for j in range(nz + 1):
        v += [(x, 0, z) for x, z in P[j]]
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i
            f += [(a, b, c), (a, c, d)] if rnd.random() < .5 else [(a, b, d), (b, c, d)]
    crumple = {(round(x, 4), round(z, 4)): rnd.uniform(-.07, .07) for x, _, z in v}
    parts = []

    def pressed(o, depth):
        """Shape key: every point goes back with the plate."""
        o.shape_key_add(name="whole")
        k = o.shape_key_add(name="dent")
        for p, q in zip(o.data.vertices, k.data):
            d = dragged(p.co.x + cx, p.co.z) * min(1, (w - abs(p.co.x)) * 3 + .15)
            q.co = (p.co.x + d.x, p.co.y + depth(p.co.x, p.co.z), p.co.z + d.y)
        k.value = 1
        parts.append(k)
        return o
    sheet = lambda x, z: dented(x + cx, z) + crumple.get((round(x, 4), round(z, 4)), 0) * min(1, abs(dented(x + cx, z)) * 5)
    main = pressed(kit.mesh("gate sheet", (v, f), look["sheet"], False), sheet)
    corner = [Vector((x, sheet(x, z), z)) for x, _, z in v]
    way = [(corner[b] - corner[a]).cross(corner[c] - corner[a]).normalized() for a, b, c in f]
    main.data.attributes.new("shade", "FLOAT", "FACE").data.foreach_set("value", [float(n.dot(Vector((-.55, -.35, .75))) * (1 if n.y < 0 else -1) < .30) for n in way])      # the dents carry painted light, like the shelves
    lines = Bag(.022)                                                    # only some of the creases are inked
    for j in range(nz):
        for i in range(nx):
            if rnd.random() < .55 and abs(dented(P[j][i][0] + cx, P[j][i][1])) > .06:
                (x, z), (x2, z2) = P[j][i], P[j + 1][i + (1 if rnd.random() < .4 else 0)]
                lines.rule((x, -.006, z), (x2, -.006, z2))
    if lines.lv:
        me = bpy.data.meshes.new("gate creases")
        me.from_pydata(lines.lv, [], lines.lf)
        me.materials.append(ink())
        o = bpy.data.objects.new("gate creases", me)
        bpy.context.collection.objects.link(o)
        near = {}
        for q in v:
            near[(q[0], q[2])] = sheet(q[0], q[2])
        pressed(o, lambda x, z: near[min(near, key=lambda q: (q[0] - x) ** 2 + (q[1] - z) ** 2)])
    n = 14
    for (xa, za), (xb, zb) in (((-w + .1, .14), (w - .1, .14)), ((-w + .1, h - .12), (w - .1, h - .12)), ((-w + .1, .24), (-w + .1, h - .22)), ((w - .1, .24), (w - .1, h - .22)), ((-w + .2, h * .5), (w - .2, h * .5)),
                               ((-w + .2, .3), (w - .2, h * .5 - .12)), ((w - .2, h * .5 + .12), (-w + .2, h - .3))):
        way = Vector((xb - xa, 0, zb - za)).normalized()
        side = Vector((-way.z, 0, way.x)) * .095
        loops = []
        for i in range(n + 1):
            c = Vector((xa, 0, za)).lerp(Vector((xb, 0, zb)), i / n)
            loops.append([tuple(c + side + Vector((0, y, 0))) for y in (-.012, -.075)] + [tuple(c - side + Vector((0, y, 0))) for y in (-.075, -.012)])
        o = kit.mesh("gate bar", kit.rings(loops), look["bar"], False)
        wire = Bag(.028)
        for k in range(4):
            for p, q in zip(loops, loops[1:]):
                wire.rule(p[k], q[k])
        e = kit.mesh("gate bar.edges", (wire.lv, wire.lf), ink(), False)
        for x in (o, e):
            pressed(x, lambda x, z: dented(x + cx, z) * .92 - .035 * (dented(x + cx, z) < -.02))
    amber = look["amber"]
    tears = {-1: [[(-1.25, 1.35), (-.55, 1.9), (-.1, 2.45), (.5, 2.6), (.9, 3.3), (1.3, 3.55)], [(-.1, 2.45), (-.45, 3.2), (-.3, 3.8)], [(.5, 2.6), (.75, 1.9), (.6, 1.2)], [(-.55, 1.9), (-.95, 2.6)]],
             1: [[(-1.3, 3.5), (-.7, 2.9), (-.1, 2.55), (.35, 1.75), (1.1, 1.3)], [(-.1, 2.55), (.45, 3.1), (.7, 4.0), (.55, 4.5)], [(.35, 1.75), (-.2, 1.25), (-.35, .6)]]}[s]
    tears += [[(-s * (w - .01), .1), (-s * (w - .01), 1.4), (-s * (w - .01), 2.6), (-s * (w - .01), 4.0), (-s * (w - .01), h - .1)], [(-w + .2, .05), (0, .05), (w - .2, .05)]]      # between the halves, under the gate
    for pts in tears:                                                    # light in the cracks
        fine, straight = [], pts in tears[-2:]
        for (x, z), (x2, z2) in zip(pts, pts[1:]):
            side = Vector((z - z2, x2 - x)).normalized()
            fine += [tuple(Vector((x, z)).lerp((x2, z2), u) + side * rnd.uniform(-.09, .09) * (u > 0) * (not straight)) for u in (0, .2, .4, .6, .8)]
        fine.append(pts[-1])
        m = len(fine) - 1
        wide = [.004 + .05 * math.sin(math.pi * (i + .3) / (m + .6)) * rnd.uniform(.15, 1.4) for i in range(m + 1)]
        v2 = [(x, -.085, z + g * q) for (x, z), q in zip(fine, wide) for g in (-1, 1)]
        o = kit.mesh("gate light", (v2, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m)]), amber, False)
        pressed(o, lambda x, z: dented(x + cx, z) - .05)
    for o in [o for o in bpy.data.objects if o.name.startswith("gate") and not o.parent and o.type == "MESH" and o.name.split(".")[0] in ("gate sheet", "gate creases", "gate bar", "gate light")]:
        o.parent = parent
    return parts


def gate(look):
    gx, gz = GATE
    whole = root("gate whole", (0, Y1 + .02, 0))

    def shut():
        for s in (-1, 1):
            b, c = Bag(.045), s * gx / 2
            w = gx / 2 - .012
            X = lambda a, q: (c + a, c + q)
            b.cuboid(X(-w, w), (0, .12), (.02, gz - .01), look["gate"])
            for i in range(1, 8):
                x = c - w + 2 * w * i / 8
                b.rule((x, -.002, .1), (x, -.002, gz - .1), .02)
            for z in (.04, gz * .5 - .1, gz - .22):
                b.cuboid(X(-w, w), (-.075, -.001), (z, z + .2), look["bar"])
            for a in (-w, w - .2):
                for z, q in ((.241, gz * .5 - .101), (gz * .5 + .101, gz - .221)):
                    b.cuboid(X(a, a + .2), (-.075, -.001), (z, q), look["bar"])
            for z, q, k in ((.25, gz * .5 - .11, s), (gz * .5 + .11, gz - .23, -s)):
                p, e = Vector((c - k * (w - .24), -.04, z + .04)), Vector((c + k * (w - .24), -.04, q - .04))
                b.beam(p, e, .10, look["bar"])
            put("gate leaf", b.make("gate leaf"))
            studs("gate rivets", [(c + a, -.08, z) for a in (-w + .1, w - .1) for z in np.arange(.14, gz, .43)], .032, look["bar"], .006)
    gather(whole, shut)
    leaves, dents = [], []
    for s in (-1, 1):
        r = root("gate half", (s * gx / 2, Y1 - .02, 0))
        dents += leaf(look, s, r)
        leaves.append(r)
    b = Bag(.04)                                                         # frame and wall round the opening
    for s in (-1, 1):
        b.cuboid(tuple(sorted((s * (gx + .01), s * (gx + .42)))), (Y1 - .16, Y1 + .5), (0, gz + .01), look["bar"])
    b.cuboid((-gx - .42, gx + .42), (Y1 - .16, Y1 + .5), (gz + .011, gz + .30), look["bar"])
    put("gate frame", b.make("gate frame"))
    studs("gate frame rivets", [(s * (gx + .22), Y1 - .165, z) for s in (-1, 1) for z in np.arange(.3, gz, .55)], .035, look["steel lamp"], .006)
    return whole, leaves, dents


def tower(look):
    """Platform, aerial, microphone, switch."""
    out, z0, c = {}, PLAT, Y1 - .02
    rim = [(-2.7, c), (-2.7, c - 1.5)] + [(2.7 * math.cos(a), c - 1.5 + 1.15 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 25)[1:-1]] + [(2.7, c - 1.5), (2.7, c)]
    n = len(rim)
    disc = lambda k, z, q: ([(x * k, c + (y - c) * k, h) for h in (z, q) for x, y in rim], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    solid("platform", disc(1, z0 - .24, z0), look["gate"], .022, 30)
    solid("platform band", disc(1.012, z0 - .07, z0 - .012), look["bar"], .012, 30)
    studs("platform rivets", [(x * 1.004, c + (y - c) * 1.004, z0 - .15) for x, y in rim[1:-1:2]], .032, look["bar"], .006)
    for s in (-1, 1):
        solid("platform strut", tube([(s * 2.3, c - 2.0, z0 - .24, .06, .06), (s * 2.3, c - .05, z0 - .92, .06, .06)], 4, 10), look["bar"], .012)
    solid("platform rail", merge([tube([(x * .97, c + (y - c) * .97, z0 + h, .022, .022) for x, y in rim], 90, 8, (.1, .2, 1)) for h in (.26, .50)]
                                 + [tube([(x * .97, c + (y - c) * .97, z0 - .01, .02, .02), (x * .97, c + (y - c) * .97, z0 + .50, .02, .02)], 2, 8) for x, y in rim[1:-1:3]]), look["bar"], .010)
    b, foot, top, y = Bag(.028), .52, .10, Y1 - .85
    H = 13.4 - z0
    leg = lambda s, t, u: Vector((s * (foot + (top - foot) * u), y + t * (foot + (top - foot) * u), z0 + H * u))
    steps = [0, .15, .29, .42, .54, .65, .75, .84, .92, 1]
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        b.beam(leg(s, t, 0), leg(s, t, 1), .07, look["mast"])
        s2, t2 = (1, -1) if (s, t) == (-1, -1) else (1, 1) if (s, t) == (1, -1) else (-1, 1) if (s, t) == (1, 1) else (-1, -1)
        for u, w in zip(steps, steps[1:]):
            b.beam(leg(s, t, u), leg(s2, t2, w), .035, look["mast"], (0, 2))
            b.beam(leg(s2, t2, u), leg(s, t, w), .035, look["mast"], (0, 2))
            b.beam(leg(s, t, w), leg(s2, t2, w), .035, look["mast"], (0, 2))
    for z, wide in ((10.6, 1.15), (11.7, .95), (12.7, .75)):
        b.beam((-wide, y - .2, z), (wide, y - .2, z), .05, look["mast"], (0, 2))
        for x in (-wide, -wide * .72, wide * .72, wide):
            b.beam((x, y - .26, z - .28), (x, y - .26, z + .28), .05, look["mast"], (0, 2))
    b.beam((0, y, 13.4), (0, y, 14.2), .05, look["mast"])
    put("aerial", b.make("aerial"))
    turned("aerial tip", (0, y, 14.2), UP, [(0, .03), (.03, .09), (.10, .10), (.17, .05), (.19, .005)], look["steel lamp"], .012, 20)
    out["aerial_tip"] = root("aerial tip point", (0, y, 14.36))

    # The microphone: round, ribbed, in a fork. 1.75 high.
    mx, my = -.95, c - 1.65
    turned("mic foot", (mx, my, z0), UP, [(0, .36), (.06, .36), (.10, .30), (.16, .10), (.62, .07), (.62, .11), (.70, .11), (.72, .05)], look["bar"], .012, 36, (1, 2))
    mic = out["mic"] = root("mic", (mx, my, z0 + 1.36))

    def head():
        prof = [(-.56, .02), (-.55, .16), (-.45, .29), (-.25, .37), (0, .385), (.25, .37), (.45, .29), (.55, .16), (.56, .02)]
        fine = kit.smooth(prof, 40)
        turned("mic body", (0, 0, 0), UP, [tuple(p) for p in fine], look["black lamp"], .014, 40)
        at_z = lambda z: float(np.interp(z, fine[:, 0], fine[:, 1]))
        solid("mic ribs", merge([lathe((0, 0, z - .024), UP, [(0, at_z(z) + .002), (0, at_z(z) + .030), (.048, at_z(z) + .030), (.048, at_z(z) + .002), (0, at_z(z) + .002)], 40) for z in (-.44, -.34, -.24, -.14, .14, .24, .34, .44)]), look["metal"], .006)
        turned("mic belt", (0, 0, -.045), UP, [(0, .39), (0, .44), (.09, .44), (.09, .39), (0, .39)], look["metal"], .009, 40)
        for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            pts = [(math.cos(a) * (at_z(z) + .026), math.sin(a) * (at_z(z) + .026), z, .020, .020) for z in np.linspace(-.53, .53, 11)]
            solid("mic bar", tube(pts, 20, 8, (-math.sin(a), math.cos(a), 0)), look["metal"], .005)
        turned("mic crown", (0, 0, .52), UP, [(0, .20), (.05, .17), (.075, .06), (.08, .005)], look["metal"], .008, 30)
        solid("mic fork", tube([(math.cos(a) * .52, 0, math.sin(a) * .66, .032, .032) for a in np.linspace(math.pi, 2 * math.pi, 15)], 40, 10, (0, 1, 0)), look["bar"], .010)
        for s in (-1, 1):
            turned("mic screw", (s * .44, 0, 0), (s, 0, 0), [(0, .035), (.05, .035), (.05, .075), (.13, .075), (.14, .05), (.141, .005)], look["bar"], .008, 20, (3,))
    gather(mic, head)
    out["mic_tip"] = root("mic tip point", (0, 0, .62), parent=mic)

    # The switch: a housing with a slot and a long lever with a red ball.
    sx, sy = .75, c - 1.65
    b = [(-.44, 0), (.44, 0), (.30, .36), (-.30, .36)]
    v = [(sx + x, sy + e * (.30 if z == 0 else .22), z0 + z) for e in (-1, 1) for x, z in b]
    kit.edges(kit.mesh("switch", (v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), look["bar"], False), .016)
    kit.box("switch slot", (sx - .22, sx + .22), (sy - .035, sy + .035), (z0 + .361, z0 + .366), look["black lamp"], .006)
    studs("switch screws", [(sx + s * .36 * k, sy - .30 + .08 * (z - .06) / .36 - .012, z0 + z) for s in (-1, 1) for z, k in ((.06, 1), (.29, .78))], .026, look["metal"], .005)
    lever = out["lever"] = root("lever", (sx, sy, z0 + .26))
    lever.rotation_euler.y = LEVER[0]

    def rod():
        turned("lever rod", (0, 0, 0), UP, [(0, .038), (.74, .030)], look["metal"], .007, 16)
        solid("lever ball", ball((0, 0, .82), (.10, .10, .10)), look["red"], .008, 180)
    gather(lever, rod)
    out["grip"] = root("lever grip", (0, 0, .64), parent=lever)
    return out


def organ(look):
    """Eight pipes on the wall right of the gate."""
    x, out = 4.62, []
    b = Bag(.018)
    b.cuboid((-3.9, 3.9), (-.48, .30), (1.42, 1.56), look["steel"])      # shelf under them, built looking to -Y
    for a in np.arange(-3.6, 3.7, 1.2):
        b.beam((a, -.38, 1.42), (a, .28, .82), .09, look["steel"])
    for z in (3.0,):
        b.cuboid((-3.9, 1.0), (.14, .24), (z, z + .12), look["steel"])
    put("organ shelf", b.make("organ shelf"), (x, 29.85, 0), -math.pi / 2)
    for i in range(8):
        rnd = np.random.default_rng(40 + i)
        y, r, long, z = 33.2 - i * .96, .225 + .016 * i, 1.55 * 2 ** (i / 5.2), 1.575
        turned(f"organ pipe {i}", (x, y, z), UP, [(0, r * .55), (.30, r * .98), (.34, r), (.34, r * 1.10), (.42, r * 1.10), (.42, r), (long, r), (long, r * 1.12), (long + .09, r * 1.12), (long + .09, r * .9), (long - .3, r * .9)], look["organ"], .014, 32, (3, 4, 7, 8))
        solid(f"organ dark {i}", lathe((x, y, z + long + .02), UP, [(0, r * .88), (.03, r * .88)], 24), look["black lamp"], 0)
        # The mouth: a dark slot with a lip over it.
        arc = lambda a0, a1, z0, z1, rr: ([(x - math.cos(a) * rr, y + math.sin(a) * rr, q) for q in (z0, z1) for a in np.linspace(a0, a1, 13)], [(j, j + 1, 14 + j, 13 + j) for j in range(12)])
        solid(f"organ mouth {i}", arc(-.62, .62, z + .56, z + .72, r + .006), look["black lamp"], 0)
        kit.edges(kit.mesh(f"organ lip {i}", merge([cuboid((x - r - .035, x - r * .80), (y - r * .62, y + r * .62), (z + .72, z + .755))]), look["organ"], False), .010)
        # Its ice: sleeve, cap, icicles. The shape key pulls it all into the pipe.
        a, c = Vector((x, y, z + .06)), Vector((x, y, z + long + .02))
        sleeve = rough((a, c), r, rnd, .19, 18, (1.09, 1.30))
        cap = ball((x, y, z + long + .06), (r * 1.42, r * 1.42, r * .95))
        cap = ([(p[0], p[1], p[2] + rnd.uniform(-.02, .02)) for p in cap[0]], cap[1])
        drops = [icicle((x + math.cos(g) * r * q, y + math.sin(g) * r * q, z + zz), rnd.uniform(.14, .55), rnd.uniform(.028, .045)) for q, zz, m in ((1.32, long + .0, 13), (1.0, .10, 9)) for g in np.linspace(0, 2 * math.pi, m, endpoint=False) + rnd.uniform(0, 1)]
        ice = solid(f"organ ice {i}", merge([sleeve, cap, *drops]), look["ice big"], 0, 180)
        kit.ink_outline(ice, .013)
        ice.shape_key_add(name="frozen")
        k = ice.shape_key_add(name="melted")
        for p, q in zip(ice.data.vertices, k.data):
            d = Vector((p.co.x - x, p.co.y - y, 0))
            q.co = (x + d.x * .45, y + d.y * .45, min(max(p.co.z, z + .36), z + long - .1))
        k.value = 0
        out.append(dict(mouth=Vector((x - r - .05, y, z + .64)), top=Vector((x, y, z + long + .12)), ice=ice, key=k, long=long))
    frosted("organ feed", look, [(x + .22, 22.8, .62), (x + .22, 35.6, .62)], .13, 6, .8)
    frosted("organ high", look, [(x - .1, 22.4, 9.4), (x - .1, 34.6, 9.4), (x - .1, 34.6, 12.8)], .26, 9, .7)
    return out


# ---------- everything ----------

def small_door(look, at, turn):
    """Little steel door under a green lamp, front to -Y."""
    b = Bag(.02)
    b.cuboid((-.72, .72), (-.07, 0), (0, 2.42), look["bar"])
    b.cuboid((-.60, .60), (-.10, -.071), (.03, 2.30), look["door"])
    b.rule((0, -.102, .03), (0, -.102, 2.30))
    r = put("door", b.make("door"), at, turn)
    lamp(look, (0, -.08, 2.72), r)
    return r


def lamp(look, at, parent=None):
    b = Bag(.014)
    b.cuboid((at[0] - .32, at[0] + .32), (at[1] - .05, at[1] + .07), (at[2] - .13, at[2] + .13), look["bar"])
    b.face([(at[0] + x, at[1] - .056, at[2] + z) for x, z in ((-.26, -.075), (.26, -.075), (.26, .075), (-.26, .075))], look["lamp"], 0)
    put("lamp", b.make("lamp"), parent=parent)


def gusts(count=26, seed=3, y0=-33, y1=34):
    """Wind over the floor for fx.Wind: long lines that swing round each other and run together before the gate."""
    rnd = np.random.default_rng(seed)
    out = []
    for i in range(count):
        a, ph = (i / (count - 1) * 2 - 1) * 2.7, rnd.uniform(-.5, .5)
        out.append([(a * (1 - .55 * u ** 2) + .75 * math.sin(u * 9 + 1.2 + ph * .5) * (1 - u), y0 + (y1 - y0) * u, .05 + .04 * math.sin(u * 11 + i)) for u in np.linspace(0, 1, 60)])
    return out


def build(gate_state="whole"):
    """gate_state: which gate stands there until a scene says something else."""
    old = set(bpy.data.objects)
    DIALS.clear()
    P = paint
    look = {"steel": P("rack", "#233566", "#0e162d"), "hole": P("rack hole", "#060a16", "#060a16"), "green": P("green line", "#1f7a48", "#1f7a48", fade=(16, 60)), "card": P("shelf box", "#96481a", "#4a2312"),
            "tape": P("shelf tape", "#a3754a", "#5a3a22"), "black": P("behind", "#04070f", "#04070f"), "wall": P("wall", "#111a33", "#0b1124", "lamp", edge=False), "roof": P("roof", "#0a1022", "#070b18"),
            "mast": P("mast", "#3a4f80", "#1f2c50", fade=(20, 80), high=False), "gate": P("gate", "#2b3754", "#161e33", "lamp", high=False), "sheet": P("gate sheet", "#2e364a", "#131824"), "bar": P("gate bars", "#36476d", "#1a2440", "lamp", high=False), "steel lamp": P("frame", "#3a4f8a", "#1c294d", "lamp"), "metal": P("bright metal", "#7d90bd", "#33426b", "lamp", high=False),
            "black lamp": P("dark hole", "#0a0f1e", "#060912", "lamp", edge=False), "pipe": P("pipe", "#2b4076", "#172241", "lamp", edge=False), "frost": P("frost", "#435c97", "#2c407a", "ice"), "ice": P("icicles", "#6482c0", "#354d87", "lamp", edge=False),
            "organ": P("organ", "#5b78ad", "#28385f", "lamp", high=False), "ice big": P("ice", "#7b9ad2", "#5472b0", "ice", high=False), "red": P("lever red", "#c2322b", "#5e1a20", "lamp"), "door": P("door", "#1c3a3a", "#12262a", "lamp"),
            "floor": P("floor", "#162041", "#090e20", "floor", fade=(5, 48), edge=False), "belt": P("belt", "#2a2f42", "#181b29", "lamp"), "amber": kit.flat("gate light", hexc("#ffab35"), glow=True), "lamp": kit.flat("green lamp", hexc("#63ffa6"), glow=True)}
    N, L = look["amber"].node_tree.nodes, look["amber"].node_tree.links
    node, op, mix, _ = kit._tools(look["amber"])
    L.new(mix(dial(look["amber"].node_tree, "glow"), hexc("#0a0f1e"), hexc("#ffab35")), next(n for n in N if n.type == "EMISSION").inputs[0])

    # Shell.
    b = Bag(.03)
    b.face([(-X1, Y0, 0), (X1, Y0, 0), (X1, Y1 + .5, 0), (-X1, Y1 + .5, 0)], look["floor"])
    for y in np.arange(-33, 36, 3):
        b.rule((-5.2 if abs(y) > 3 else -X1, y, -.004), (5.2 if abs(y) > 3 else X1, y, -.004), .016)
    for x in (-1.3, 1.3):
        b.rule((x, Y0, -.004), (x, Y1, -.004), .016)
    ground = put("floor", b.make("floor"))
    b = Bag(.03)
    X = Y1 + .001
    gx, gz = GATE
    for x, z in (((-X1, -gx - .4), (0, 17)), ((gx + .4, X1), (0, 17)), ((-gx - .4, gx + .4), (gz + .29, 17))):
        b.face([(x[0], X, z[0]), (x[1], X, z[0]), (x[1], X, z[1]), (x[0], X, z[1])], look["wall"])
    b.face([(5.2, 22.6, 0), (5.2, Y1, 0), (5.2, Y1, 12.4), (5.2, 22.6, 12.4)][::-1], look["wall"])
    b.face([(3.8, 22.61, 0), (5.2, 22.61, 0), (5.2, 22.61, 12.4), (3.8, 22.61, 12.4)], look["wall"])
    hx, hw, hz0, hz1 = -4.2, .62, .52, 1.72                              # the hatch
    for x, z in (((-X1, hx - hw), (0, 17)), ((hx + hw, X1), (0, 17)), ((hx - hw, hx + hw), (0, hz0)), ((hx - hw, hx + hw), (hz1, 17))):
        b.face([(x[1], Y0, z[0]), (x[0], Y0, z[0]), (x[0], Y0, z[1]), (x[1], Y0, z[1])], look["wall"])
    for s in (-1, 1):
        b.face([(s * X1, -s * 40, 0), (s * X1, s * 40, 0), (s * X1, s * 40, 17), (s * X1, -s * 40, 17)][::-1], look["wall"])
    for y in np.arange(23.4, Y1, 1.55):                                   # joints of the wall behind the organ
        b.rule((5.196, y, 0), (5.196, y, 12.4), .012)
    for z in np.arange(1.2, 12, 1.2):
        b.rule((5.196, 22.6, z), (5.196, Y1, z), .012)
        for s in (-1, 1):
            b.rule((s * (gx + .43), X - .004, z), (s * (5.2 if s > 0 else 2.6 + .43), X - .004, z), .012)
    put("wall", b.make("wall"))
    b = Bag(.03)
    b.face([(-X1, -38, 15.2), (0, -38, 17), (0, 40, 17), (-X1, 40, 15.2)], look["roof"])
    b.face([(0, -38, 17), (X1, -38, 15.2), (X1, 40, 15.2), (0, 40, 17)], look["roof"])
    put("roof", b.make("roof"))
    b = Bag(.034)                                                         # one roof truss, then many
    xs = np.linspace(-X1, X1, 23)
    lo, hi = (lambda x: 14.75 - 2.9 * (x / X1) ** 2), (lambda x: 16.6 - 1.9 * abs(x) / X1)
    for i, (p, q) in enumerate(zip(xs, xs[1:])):
        b.beam((p, 0, lo(p)), (q, 0, lo(q)), .13, look["steel"], (0, 2))
        b.beam((p, 0, hi(p)), (q, 0, hi(q)), .13, look["steel"], (0, 2))
        b.beam((p, 0, lo(p) if i % 2 else hi(p)), (q, 0, hi(q) if i % 2 else lo(q)), .07, look["steel"], (0, 2))
    truss = b.make("truss")
    for y in np.arange(-30, 33, 5.2):
        put("truss", truss, (0, y, 0))
    b = Bag(.03)
    for x in (-15, -9, -4.4, 4.4, 9, 15):
        b.beam((x, Y0, hi(x) + .12), (x, Y1, hi(x) + .12), .12, look["steel"], (0, 2))
    put("purlins", b.make("purlins"))

    # Shelves. Six different bays stand in 57 places.
    kinds = [bay(look, 20 + i).make(f"bay {i}") for i in range(6)]
    e = Bag()
    frame(e, look, 0, LEVELS)
    end = e.make("bay end")
    rnd = np.random.default_rng(1)
    last = -1

    def row(origin, turn, n, skip=()):
        nonlocal last
        way = Vector((math.cos(turn), math.sin(turn), 0))
        for i in range(n):
            if i not in skip:
                pick = int(rnd.choice([k for k in range(6) if k != last]))
                last = pick
                put("shelf", kinds[pick], Vector(origin) + way * BAY * i, turn)
        put("shelf end", end, Vector(origin) + way * BAY * n, turn)
    q = math.pi / 2
    row((-W, -28.2, 0), q, 9)
    row((-W, CROSS, 0), q, 11)
    row((W, -CROSS, 0), -q, 9, (2, 3))                                    # from the crossing to the hatch; 2 is the shelf that falls, 3 holds the open box
    row((W, CROSS + 7 * BAY, 0), -q, 7)
    A = W + DEEP + .06                                                    # shelves along the crossing
    row((A, CROSS, 0), 0, 6)
    row((-A - 6 * BAY, CROSS, 0), 0, 6)
    row((A + 6 * BAY, -CROSS, 0), math.pi, 6, (3,))                       # 3: the gap
    row((-A, -CROSS, 0), math.pi, 6)

    # The bay with the free place for the kettle box.
    sx0 = 1.35
    at3 = Vector((W, -CROSS - 3 * BAY, 0))
    put("shelf", bay(look, 77, skip=(1, sx0 - .55, sx0 + .55)).make("bay free"), at3, -q)
    small = carton("shelf box", SMALL, (W + .16 + SMALL[1] / 2, at3.y - sx0, .18 + PITCH + .002), -q)
    small["fold"](1, .72)

    # The shelf that falls: low, with its boxes loose; behind it a dark hole.
    at2, levels = Vector((W, -CROSS - 2 * BAY - .001, 0)), 3
    b = Bag()
    b.face([(0, DEEP, 0), (BAY, DEEP, 0), (BAY, DEEP, 11.5), (0, DEEP, 11.5)], look["black"], 1)
    put("shelf hole", b.make("shelf hole"), at2, -q)
    b = Bag()
    frame(b, look, .12, levels)
    frame(b, look, BAY - .12, levels)
    boards(b, look, levels, x0=.175, x1=BAY - .175)
    shelf = put("falling shelf", b.make("falling shelf"), at2, -q)
    shelf.rotation_mode = "QUATERNION"
    upright = Quaternion((0, 0, 1), -q)
    shelf.rotation_quaternion = upright
    boxes, rnd2 = [], np.random.default_rng(31)
    for k in range(levels + 1):
        for x, front, deep, z, cut in goods(rnd2, .22, BAY - .22, 1.2):
            z = tuple(.18 + PITCH * k + p for p in z)
            size = Vector((x[1] - x[0], deep, z[1] - z[0]))
            c = Vector((sum(x) / 2, front + deep / 2, sum(z) / 2))
            b = Bag()
            one_box(b, look, (-size.x / 2, size.x / 2), -size.y / 2, size.y, (-size.z / 2, size.z / 2), cut)
            o = put("loose box", b.make("loose box"))
            o.rotation_mode, o.location, o.rotation_quaternion = "QUATERNION", at2 + upright @ c, upright
            boxes.append((o, c, size, k))
    for o in (shelf, *[o for o, *_ in boxes]):
        o.visible_shadow = True

    stop, grow = 1.24, 3.1                                                # it comes to rest on its own boxes
    slow = math.acosh(1 + stop / .035) / grow                             # seconds a plain fall would take
    rate = slow / (FALL * .9)

    def lean(t):
        if t <= 0:
            return 0.0
        a = .035 * (math.cosh(grow * t * rate) - 1)
        late = t - FALL * .9
        return a if late < 0 else stop - .07 * abs(math.sin(late * 11)) * math.exp(-late * 6)
    pose = lambda t: upright @ Quaternion((1, 0, 0), lean(t))
    paths = []
    for i, (o, c, size, k) in enumerate(boxes):
        go = .42 + .035 * (i % 5) + (.10 if k < 2 else 0)
        t0 = next(t for t in np.arange(0, FALL, .01) if lean(t) >= go or t > FALL * .88)
        p, p2 = (at2 + pose(t) @ c for t in (t0, t0 + .02))
        side = i % 3 == 1                                                 # some end up on their side
        end_ = Quaternion((0, 0, 1), rnd2.uniform(-.8, .8) - q) @ (Quaternion((1, 0, 0), q) if side else Quaternion())
        v = (p2 - p) / .02 * (.80 if k < 3 else .62) + Vector((-.5, rnd2.uniform(-.5, .5), .2))
        paths.append((t0, Thrown(p, pose(t0), v, end_, (size.y if side else size.z) / 2 + .003, 0 if k == 0 else .5 * (i % 2))))

    def tip(f, seconds):
        key(shelf, f, rotation_quaternion=pose(seconds))
        for (o, c, *_), (t0, path) in zip(boxes, paths):
            p, r = (at2 + pose(seconds) @ c, pose(seconds)) if seconds < t0 else path.at(seconds - t0)
            p.x = max(p.x, -W + .45)
            key(o, f, location=p, rotation_quaternion=r)

    # The gap between steel beams, in the shelf row on the south side of the crossing, right arm.
    gapx = A + 2.5 * BAY
    b = Bag(.018)
    half = BIG[0] / 2 + .05
    for s in (-1, 1):
        b.cuboid(tuple(sorted((s * half, s * (half + .16)))), (0, DEEP + .1), (0, 2.6), look["steel"], cut=None)
        b.cuboid(tuple(sorted((s * (half - .0), s * (half + .30)))), (-.05, -.001), (0, 2.6), look["steel"])
        for z in np.arange(.14, 2.5, .24):
            b.face([(s * (half + .15) + x, -.054, z + h) for x, h in ((-.028, 0), (.028, 0), (.028, .12), (-.028, .12))], look["hole"], 1)
        a, c = sorted((s * (half + .02), s * (half + .035)))
        b.face([(a, -.054, 0), (c, -.054, 0), (c, -.054, 2.6), (a, -.054, 2.6)], look["green"])
    b.cuboid((-half, half), (DEEP + .02, DEEP + .1), (0, 2.45), look["steel"])
    for z in (.7, 1.5):
        b.cuboid((-half, half), (DEEP - .02, DEEP + .019), (z, z + .16), look["steel"])
    b.cuboid((-BAY / 2, BAY / 2), (-.06, DEEP + .1), (2.601, 2.85), look["steel"])
    put("gap", b.make("gap"), (gapx, -CROSS, 0), math.pi)
    b = bay(look, 91, first=2)
    put("shelf", b.make("bay gap"), (gapx + BAY / 2, -CROSS, 0), math.pi)
    b = Bag()
    b.face([(0, DEEP + .11, 0), (BAY, DEEP + .11, 0), (BAY, DEEP + .11, 3), (0, DEEP + .11, 3)], look["black"], 1)
    put("shelf hole", b.make("gap hole"), (gapx + BAY / 2, -CROSS, 0), math.pi)

    # Pipes under the roof of the aisles.
    frosted("pipe big", look, [(-1.55, -27.0, 13.5), (-1.55, -27.0, 5.35), (-1.55, 20.4, 5.35), (-1.55, 20.4, 13.5)], .33, 2)
    frosted("pipe thin", look, [(1.05, -34.9, 5.55), (1.05, 21.6, 5.55), (1.05, 21.6, 13.5)], .15, 3, .45)
    frosted("pipe third", look, [(1.65, -34.9, 5.75), (1.65, 21.0, 5.75), (1.65, 21.0, 13.5)], .17, 4, .4)
    for i, y in enumerate((-19.5, -8.0)):
        frosted("pipe across", look, [(-1.25, y, 5.3), (.55, y, 5.3), (2.9, y, 5.3)], .19, 14 + i, .9)
    for s in (-1, 1):
        frosted("pipe side", look, [(s * 3.1, s * .9, 5.5), (s * 21.8, s * .9, 5.5)], .26, 24 + s, 1)
    b = Bag(.012)
    for y in np.arange(-24.4, 20, 5.2):
        for x, z in ((-1.55, 5.65), (1.05, 5.7), (1.65, 5.9)):
            b.beam((x, y, z), (x, y, 14.6), .035, look["steel"], (0,))
    put("hangers", b.make("hangers"))

    # Gate end.
    whole, leaves, dents = gate(look)
    lamp(look, LAMPS[0])
    up = tower(look)
    pipes = organ(look)
    outside = beach()

    # Small doors, hatch, end of the belt.
    small_door(look, (0, Y0, 0), math.pi)
    small_door(look, (X1, 0, 0), -q)
    small_door(look, (-X1, 0, 0), q)
    b = Bag(.02)
    for x in ((hx - hw - .12, hx - hw), (hx + hw, hx + hw + .12)):
        b.cuboid(x, (Y0, Y0 + .10), (hz0 - .12, hz1 + .12), look["steel"])
    b.cuboid((hx - hw, hx + hw), (Y0, Y0 + .10), (hz1, hz1 + .12), look["steel"])
    b.cuboid((hx - hw, hx + hw), (Y0 - 1.6, Y0 - 1.5), (hz0, hz1), look["black"])
    for x in ((hx - hw - .1, hx - hw), (hx + hw, hx + hw + .1)):
        b.cuboid(x, (Y0 - 1.5, Y0 - .01), (hz0, hz1), look["black"], lines=False)
    for s in (-1, 1):                                                     # belt: frame and legs
        b.cuboid(tuple(sorted((hx + s * .56, hx + s * .64))), (Y0 + .1, Y0 + 2.6), (.40, .60), look["steel"])
        for y in (Y0 + .5, Y0 + 2.2):
            b.cuboid(tuple(sorted((hx + s * .56, hx + s * .64))), (y, y + .1), (0, .399), look["steel"])
    put("hatch frame", b.make("hatch frame"))
    solid("belt", kit.rings([[(x, y, z) for y, z in [(Y0 - 1.4, .58), (Y0 + 2.5, .58)] + [(Y0 + 2.5 + .09 * math.sin(a), .49 + .09 * math.cos(a)) for a in np.linspace(.3, 2.84, 7)] + [(Y0 + 2.5, .40), (Y0 - 1.4, .40)]] for x in (hx - .55, hx + .55)]), look["belt"], .012, 30)
    r = Bag(.016)
    for y in np.arange(Y0 + .1, Y0 + 2.5, .16):
        r.rule((hx - .54, y, .582), (hx + .54, y, .582))
    put("belt ribs", r.make("belt ribs"))
    hatch = root("hatch", (hx, Y0 + .02, hz1 - .01))
    b = Bag(.02)
    b.cuboid((-hw + .01, hw - .01), (-.03, .03), (-1.10, 0), look["steel"])
    b.cuboid((-hw + .08, hw - .08), (-.05, -.031), (-1.02, -.94), look["steel"])
    b.cuboid((-hw + .08, hw - .08), (-.05, -.031), (-.16, -.08), look["steel"])
    put("hatch flap", b.make("hatch flap"), turn=math.pi, parent=hatch)

    # Light.
    suns = []
    for n, colour, power in (("key", (1, 0, 0), 3.0), ("rim left", (0, 0, 1), 3.2), ("rim right", (0, 0, 1), 3.2)):
        s = kit.sun((0, 1, -1), power)
        s.name, s.data.color, s.data.use_shadow = n, colour, n == "key"
        suns.append(s)
    torch = spot("torch", (0, 0, -5), (0, 1, -5), 0, 26)

    def light(f, eye, target, side=-1):
        """The key stands behind the camera, high on the left (side -1) or right (1); the green edge comes from the far end on both sides."""
        d = Vector(target) - Vector(eye)
        a = math.atan2(d.y, d.x) - q
        for s, way in zip(suns, ((-.42 * side, .66, -.62), (.48, -.84, -.24), (-.48, -.84, -.24))):
            key(s, f, rotation_euler=(Matrix.Rotation(a, 3, "Z") @ Vector(way)).to_track_quat("-Z", "Y").to_euler())

    # What a scene may do to the gate and the pipes.
    group = lambda o: [o, *o.children_recursive]
    beach_ = [x for o in outside for x in group(o)]

    def state(f, name):
        for o in group(whole):
            if o.type == "MESH":
                key(o, f, hide_render=name != "whole")
        for o in [x for l in leaves for x in group(l) if x.type == "MESH"]:
            key(o, f, hide_render=name == "whole")
        for o in beach_:
            key(o, f, hide_render=name != "fallen")
        for l, at, turn in zip(leaves, ((-1.2, Y1 - .5, .10), (4.02, Y1 - .55, .10)), ((1.36, .05, .10), (.17, 0, -1.02))):
            fell = name == "fallen"
            key(l, f, location=at if fell else (math.copysign(gx / 2, at[0]), Y1 - .02, 0), rotation_euler=turn if fell else (0, 0, 0))
        if name == "fallen":
            dent(f, .45)

    def dent(f, amount):
        for k in dents:
            k.value = amount
            k.keyframe_insert("value", frame=f)

    def melt(f, i, amount):
        pipes[i]["key"].value = amount
        pipes[i]["key"].keyframe_insert("value", frame=f)
        for o in (pipes[i]["ice"], bpy.data.objects[pipes[i]["ice"].name + ".ink"]):
            key(o, f, hide_render=amount >= 1)

    for o in set(bpy.data.objects) - old:                                 # painted shade, so nothing fixed throws a shadow
        if o.type == "MESH" and not o.name.startswith(("falling shelf", "loose box", "gate sheet", "warehouse.")):
            o.visible_shadow = False
    ground.visible_shadow = False
    tell = dict(state=state, dent=dent, melt=melt, tip=tip, light=light, glow=lambda f, v: turn_dial("glow", f, v))
    for o in set(bpy.data.objects) - old:
        if not o.name.startswith("warehouse."):
            o.name = "warehouse." + o.name
    for p in pipes:                                                       # .ink copies are found by name: keep the pair together
        next(o for o in bpy.data.objects if o.data == p["ice"].data and o != p["ice"]).name = p["ice"].name + ".ink"
    state(1, gate_state)
    if gate_state == "dented":
        tell["glow"](1, 1)
    light(1, (0, -30, 1.5), (0, 0, 1.5))
    return dict(tell, key=suns[0], rims=suns[1:], torch=torch, leaves=leaves, outside=outside, pipes=pipes, shelf=shelf, shelf_boxes=[o for o, *_ in boxes], gap=Vector((gapx, -CROSS - BIG[1] / 2 - .02, 0)),
                small=small, hatch=hatch, belt=Vector((hx, Y0 + 2.5, .58)), lamps=[Vector(p) for p in LAMPS], **up)


def beach():
    """What is seen through the fallen gate: snow, surf, the sea at night and a dark hill."""
    far = lambda n, a, b, by="lamp": paint(n, a, b, by, fade=None, edge=False)
    snow, sea, foam, hill = far("beach snow", "#8ba3d6", "#4c639c"), far("beach sea", "#17264d", "#121d3d"), far("beach foam", "#a9bfe6", "#5d76ad"), far("beach hill", "#2a3a66", "#1a2648")
    rnd, y = np.random.default_rng(2), Y1 + .5
    shore = [(x, 24 + 2.2 * math.sin(x * .21) + rnd.uniform(-.4, .4)) for x in np.arange(-60, 61, 2.5)]
    strip = lambda n, a, b, z, m: kit.mesh(n, ([(x, y + d + e, z) for x, d in shore for e in (a, b)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(shore) - 1)]), m, False)
    out = [kit.mesh("beach snow", ([(-60, y, -.03), (60, y, -.03), (60, y + 34, -.03), (-60, y + 34, -.03)], [(0, 1, 2, 3)]), snow, False),
           strip("beach foam", -.5, .5, .02, foam), strip("beach sea", 0, 130, .0, sea), strip("beach foam", 5, 5.35, .03, foam), strip("beach foam", 11, 11.3, .04, foam)]
    blown = [(-3.0, 1.0), (-2.9, -2.6), (-2.0, -4.4), (-1.0, -3.6), (-.2, -5.4), (.7, -3.3), (1.7, -4.6), (2.6, -2.2), (3.6, -2.7), (4.3, -.9), (3.0, 1.0)]
    out.append(kit.mesh("beach snow", ([(x, Y1 + d, .012) for x, d in blown], [tuple(range(len(blown)))]), snow, False))
    lumps = []
    for _ in range(26):
        side, r_ = rnd.choice((-1, 1)), rnd.uniform(.07, .20)
        c = (side * rnd.uniform(2.2, 2.75) + (.9 if side > 0 else 0) * rnd.uniform(0, 1), Y1 - rnd.uniform(.2, 2.6), r_ * .4)
        v, f = cuboid(*[(-r_ * rnd.uniform(.5, 1), r_ * rnd.uniform(.5, 1)) for _ in range(3)])
        turn = Quaternion(Vector(rnd.uniform(-1, 1, 3)).normalized(), rnd.uniform(0, 3))
        lumps.append(([tuple(Vector(c) + turn @ Vector(p)) for p in v], f))
    out.append(kit.edges(kit.mesh("beach rubble", merge(lumps), far("beach rubble", "#4a5878", "#232d47"), False), .012))
    drifts = [ball((rnd.uniform(-9, 9), y + rnd.uniform(4, 22), -.12), (rnd.uniform(.8, 2.4), rnd.uniform(.5, 1.2), rnd.uniform(.2, .4))) for _ in range(16)]
    out.append(solid("beach drifts", merge([d for d in drifts if abs(d[0][0][0]) > 3.0]), snow, .012, 180))
    ridge = [(x, 1.2 + 5.5 * math.exp(-((x - 30) / 22) ** 2) + 3.0 * math.exp(-((x + 44) / 18) ** 2) + rnd.uniform(-.25, .25)) for x in np.arange(-90, 91, 4)]
    n = len(ridge)
    out.append(kit.mesh("beach hill", ([(x, y + 120, z) for x, h in ridge for z in (-1, h)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]), hill, False))
    out.append(kit.mesh("beach sky", ([(-140, y + 131, -5), (140, y + 131, -5), (140, y + 131, 90), (-140, y + 131, 90)], [(0, 1, 2, 3)]), kit.flat("beach sky", hexc("#0c1734"), glow=True), False))
    out.append(kit.mesh("beach stars", merge([ball((rnd.uniform(-90, 90), y + 130, rnd.uniform(9, 70)), (.11,) * 3) for _ in range(120)]), kit.flat("beach stars", hexc("#c9d8f5"), glow=True), False))
    return out
