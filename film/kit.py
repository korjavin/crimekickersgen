"""Film kit: builds comic-style 3D heroes in Blender from plain numbers, poses and animates them.

Shared by every hero, scene and film. A hero file (heroes/<name>.py) holds only measurements and colours.
Convention: metres, hero faces -Y, his left is +X, feet at z=0.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

INK = (0.012, 0.010, 0.014)
CLEAN = {}                                              # groups of clean_light()


def hexc(h):
    """'#rrggbb' to linear RGB."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def smoothstep(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


# ---------- shapes ----------

def smooth(keys, n):
    """Resample rows of numbers to n rows along a Catmull-Rom curve."""
    k = np.asarray(keys, float)
    t = np.linspace(0, len(k) - 1, n)
    i = np.clip(t.astype(int), 0, len(k) - 2)
    f = (t - i)[:, None]
    p = np.vstack([2 * k[0] - k[1], k, 2 * k[-1] - k[-2]])
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def rings(loops):
    """Closed skin over a list of equal-length point loops."""
    n, m = len(loops), len(loops[0])
    v = [tuple(p) for r in loops for p in r]
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    return v, f + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]


def stack(sections, n=48, m=48, power=2.3):
    """Upright shape from slices (z, centre x, half width, front y, back y)."""
    out = []
    for z, cx, rx, yf, yb in smooth(sections, n):
        cy = (yf + yb) / 2
        loop = []
        for a in np.linspace(0, 2 * math.pi, m, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            loop.append((cx + max(rx, 1e-4) * math.copysign(abs(c) ** (2 / power), c),
                         cy + (yb - yf) / 2 * math.copysign(abs(s) ** (2 / power), s), z))
        out.append(loop)
    return rings(out)


def contours(rows, n=110, m=8):
    """Sculpted upright shape, same on both sides, for heads: rows of (z, [(x, y), ...]) running from the
    middle of the front round his left side to the middle of the back. Point k means the same place
    (cheekbone, jaw edge...) in every row, so bones and hollows can be set one by one."""
    k = len(rows[0][1])
    keys = smooth([[z] + [c for p in pts for c in p] for z, pts in rows], n)
    out = []
    for r in keys:
        half = [(r[1 + 2 * i], r[2 + 2 * i]) for i in range(k)]
        loop = half + [(-x, y) for x, y in half[-2:0:-1]]
        ring = smooth(loop[-2:] + loop + loop[:3], (len(loop) + 4) * m + 1)[2 * m:(len(loop) + 2) * m]
        out.append([(x, y, r[0]) for x, y in ring])
    return rings(out)


def tube(points, n=32, m=24, wide=(1, 0, 0)):
    """Limb along a path of (x, y, z, radius along `wide`, radius across it), rounded at both ends."""
    p = smooth(points, n)
    c, r = p[:, :3], p[:, 3:]
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    out = []
    ends = [(c[0] - t[0] * r[0].min() * k, r[0] * math.sqrt(1 - k * k), t[0]) for k in (.98, .8, .5)]
    tail = [(c[-1] + t[-1] * r[-1].min() * k, r[-1] * math.sqrt(1 - k * k), t[-1]) for k in (.5, .8, .98)]
    for o, rr, d in ends + list(zip(c, r, t)) + tail:
        u = np.asarray(wide, float) - np.dot(wide, d) * d
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        out.append([o + rr[0] * math.cos(a) * u + rr[1] * math.sin(a) * w for a in np.linspace(0, 2 * math.pi, m, endpoint=False)])
    return rings(out)


def ball(c, r, turn=None):
    v, f = rings([[(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
                  for b in np.linspace(-1.55, 1.55, 16)])
    R = turn or Matrix()
    return [tuple(Vector(c) + R @ Vector((x * r[0], y * r[1], z * r[2]))) for x, y, z in v], f


def mesh(name, geo, mat, smooth_shade=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(geo[0], [], geo[1])
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    fix_normals(me)
    if smooth_shade:
        me.shade_smooth()
    return o


def fix_normals(me):
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()


def blob(name, parts, mat, voxel=.006, soften=6):
    """Melt overlapping parts into one skin, so that joints bend without seams."""
    v, f = [], []
    for pv, pf in parts:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += pv
    o = mesh(name, (v, f), mat)
    r = o.modifiers.new("melt", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = o.modifiers.new("soften", "SMOOTH")
    s.factor, s.iterations = .5, soften
    bake(o)
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.data.shade_smooth()
    return o


def bake(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me


def calm_light(o, rounds=120, lift=0.0):
    """Shade as if the skin were smoother than it is: small bumps stay in the outline but cast no ragged shadows.
    lift: lean the shading toward the sky, so that a jaw does not carry a dark band under frontal light."""
    me = o.data
    n = np.empty(len(me.vertices) * 3)
    me.vertex_normals.foreach_get("vector", n)
    n = n.reshape(-1, 3)
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    a, b = e.reshape(-1, 2).T
    for _ in range(rounds):
        t = n.copy()
        np.add.at(t, a, n[b])
        np.add.at(t, b, n[a])
        n = t / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    n = n + (0, 0, lift)
    n /= np.linalg.norm(n, axis=1)[:, None]
    me.normals_split_custom_set_from_vertices(n.tolist())


def attribute(o, name, fn):
    """Per-vertex number used by toon(): `zone` > 0 takes the second colour, `line` = 0 is inked."""
    a = o.data.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", [fn(*v.co) for v in o.data.vertices])


# ---------- sets: hard-edged things with inked edges ----------

def edges(o, width=.012):
    """Ink every edge of a hard-edged object."""
    m = bpy.data.materials.get("edge") or flat("edge", INK, glow=True)
    c = o.copy()
    c.name = o.name + ".edges"
    bpy.context.collection.objects.link(c)
    c.material_slots[0].link, c.material_slots[0].material = "OBJECT", m
    c.visible_shadow = False
    w = c.modifiers.new("edges", "WIREFRAME")
    w.thickness, w.offset, w.use_replace, w.use_even_offset = width, 0, True, False
    c.parent, c.matrix_parent_inverse = o, Matrix()
    c.matrix_basis = Matrix()
    return o


def box(name, x, y, z, mat, ink=.012):
    """Box from three (low, high) spans."""
    v = [(a, b, c) for a in x for b in y for c in z]
    o = mesh(name, (v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), mat, False)
    return edges(o, ink) if ink else o


def slab(name, outline, y, mat, ink=.012):
    """Flat shape cut out of a board: outline points (x, z), y = (front, back)."""
    n = len(outline)
    v = [(a, d, b) for d in y for a, b in outline]
    o = mesh(name, (v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), mat, False)
    return edges(o, ink) if ink else o


def picture(name, x, z, y, path):
    """A drawn picture standing upright and shining by itself: a view behind a window, a computer screen."""
    m = flat(name, (1, 1, 1), glow=True)
    N, L = m.node_tree.nodes, m.node_tree.links
    tex = N.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    L.new(tex.outputs[0], next(n for n in N if n.type == "EMISSION").inputs[0])
    o = mesh(name, ([(a, y, b) for b in z for a in x], [(0, 1, 3, 2)]), m, False)
    uv = o.data.uv_layers.new()
    for loop in o.data.loops:
        i = loop.vertex_index
        uv.data[loop.index].uv = (i % 2, i // 2)
    o.visible_shadow = False
    return o


# ---------- comic look ----------

NIGHT = None        # set by stage(night=...): (lamp tint, moon tint, darkness tint). Red light then means lamp, blue light means moon.


def _night(node, op, mix, color, lit=None):
    """Night colours of one surface: warm where a red light falls, pale blue under a blue one, deep blue elsewhere."""
    glow = node("ShaderNodeShaderToRGB", node("ShaderNodeBsdfDiffuse", (1, 1, 1, 1)))
    red, _, blue = node("ShaderNodeSeparateColor", glow, all_outputs=True)

    def tint(c, t):                                     # three factors, then three to add: night air is never quite black
        return node("ShaderNodeVectorMath", c if isinstance(c, bpy.types.NodeSocket) else tuple(c), t[:3], t[3:] or (0, 0, 0), operation="MULTIPLY_ADD")
    lamp = op("GREATER_THAN", red, .30)
    if lit is not None:
        lamp = op("MULTIPLY", lamp, lit)
    dim = mix(op("GREATER_THAN", blue, .30), tint(color, NIGHT[2]), tint(color, NIGHT[1]))
    return mix(lamp, dim, tint(color, NIGHT[0]))


def _tools(m):
    """Short names for wiring the nodes of one material."""
    N, L = m.node_tree.nodes, m.node_tree.links

    def node(kind, *inputs, all_outputs=False, **props):
        n = N.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for i, v in enumerate(inputs):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs if all_outputs else n.outputs[0]

    def op(kind, a, b=None):
        return node("ShaderNodeMath", a, b, operation=kind)

    def mix(f, a, b):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                L.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v if i == 0 else (*v, 1)
        return n.outputs[2]

    def attr(n_):
        n = N.new("ShaderNodeAttribute")
        n.attribute_name = n_
        return n.outputs["Fac"]
    return node, op, mix, attr


def toon(name, color, shade=None, zone=None, line=0.0, zone_shade=None, shadow=False):
    """Light in two hard steps with a clean edge, plus optional second colour and inked lines.

    shadow: where the vertex attribute `shadow` > 0 it is always dark (under a chin, for example)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    node, op, mix, attr = _tools(m)

    shade = shade or tuple(c * k for c, k in zip(color, (.42, .36, .46)))
    lit, dark = color, shade
    if zone:
        z = op("GREATER_THAN", attr("zone"), 0.0)
        lit, dark = mix(z, color, zone), mix(z, shade, zone_shade or tuple(c * k for c, k in zip(zone, (.42, .36, .46))))
    glow = N.new("ShaderNodeShaderToRGB")
    L.new(node("ShaderNodeBsdfDiffuse", (1, 1, 1, 1)), glow.inputs[0])
    level = node("ShaderNodeRGBToBW", glow.outputs[0])
    bright = op("GREATER_THAN", level, .30)
    if shadow:
        bright = op("MULTIPLY", bright, op("LESS_THAN", attr("shadow"), 0.0))
    out = mix(bright, dark, lit)
    if NIGHT:
        out = _night(node, op, mix, lit, op("LESS_THAN", attr("shadow"), 0.0) if shadow else None)
    if line:
        for n_ in ("line",) + (("zone",) if zone else ()):
            out = mix(op("LESS_THAN", op("ABSOLUTE", attr(n_)), line), out, INK)
    surf = node("ShaderNodeEmission", out)
    L.new(surf, N.new("ShaderNodeOutputMaterial").inputs[0])
    return m


def flat(name, color, glow=False):
    """One even colour. At night it is lit like everything else, unless it glows by itself."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    e = N.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    if NIGHT and not glow:
        node, op, mix, _ = _tools(m)
        L.new(_night(node, op, mix, color), e.inputs[0])
    L.new(e.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
    return m


def ink_outline(o, width=.0045):
    """Outline: a slightly swollen ink copy of which only the far side is drawn. Add after the skeleton."""
    m = bpy.data.materials.get("ink")
    if not m:
        m = flat("ink", INK, glow=True)
        N, L = m.node_tree.nodes, m.node_tree.links
        e = next(n for n in N if n.type == "EMISSION")
        mix = N.new("ShaderNodeMixShader")
        L.new(N.new("ShaderNodeNewGeometry").outputs["Backfacing"], mix.inputs[0])
        L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        L.new(e.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    c = o.copy()                                    # shares the mesh, keeps the skeleton link
    c.name = o.name + ".ink"
    bpy.context.collection.objects.link(c)
    c.material_slots[0].link, c.material_slots[0].material = "OBJECT", m
    c.visible_shadow = False
    d = c.modifiers.new("swell", "DISPLACE")
    d.strength, d.mid_level = width, 0
    if "ink" in o.vertex_groups:                    # optional weights: 0 = no outline here
        d.vertex_group = "ink"


# ---------- face ----------

class Face:
    """Flat drawings laid on the head. Each part has named shapes that can be blended and animated."""

    def __init__(self, head):
        self.tree = BVHTree.FromPolygons([v.co for v in head.data.vertices], [p.vertices for p in head.data.polygons])
        self.parts = {}
        self.skin = bpy.data.objects.new(head.name + ".still", head.data)       # unposed copy that moving shapes cling to
        bpy.context.collection.objects.link(self.skin)
        self.skin.hide_render = True

    def _lay(self, outline, layer, n=7, side=0):
        pts = np.asarray(outline, float)
        c = pts.mean(0)
        flat_pts = [c] + [c + (p - c) * k / n for k in range(1, n + 1) for p in pts]
        out = []
        for x, z in flat_pts:
            if side:                                    # drawn on the cheek: x is really depth
                hit = self.tree.ray_cast(Vector((side * 5, x, z)), Vector((-side, 0, 0)))[0]
                out.append(((hit.x if hit else 0) + side * (.0015 + .001 * layer), x, z))
                continue
            hit = self.tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]
            out.append((x, (hit.y if hit else 0) - .0015 - .001 * layer, z))
        return out

    def part(self, name, color, layer, side=0, **shapes):
        """shapes: outline point lists [(x, z), ...] of equal length; the first is the rest shape.
        side: 1 / -1 draws on his left / right cheek, with points given as (y, z)."""
        names = list(shapes)
        m, n = len(shapes[names[0]]), 7
        f = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]
        f += [(1 + k * m + j, 1 + (k + 1) * m + j, 1 + (k + 1) * m + (j + 1) % m, 1 + k * m + (j + 1) % m) for k in range(n - 1) for j in range(m)]
        o = mesh(name, (self._lay(shapes[names[0]], layer, side=side), f), flat(name, color))
        o.visible_shadow = False                        # a drawing casts no shadow on the skin under it
        o.shape_key_add(name="rest")
        for s in names[1:]:
            k = o.shape_key_add(name=s)
            k.value = 0
            k.data.foreach_set("co", [c for p in self._lay(shapes[s], layer) for c in p])
        if names[1:]:                                   # half-way shapes would cut through the skin
            w = o.modifiers.new("cling", "SHRINKWRAP")
            w.target, w.wrap_method, w.wrap_mode, w.offset = self.skin, "PROJECT", "ABOVE_SURFACE", .0015 + .001 * layer
            w.use_project_y = w.use_negative_direction = w.use_positive_direction = True
        self.parts[name] = o
        return o

    def set(self, frame, **shapes):
        """Key shapes on every part that knows them: set(12, blink=1, a=0)."""
        for o in self.parts.values():
            for k, v in shapes.items():
                kb = o.data.shape_keys.key_blocks.get(k)
                if kb:
                    kb.value = v
                    kb.keyframe_insert("value", frame=frame)


def oval(cx, cz, rx, rz, m=28):
    return [(cx + rx * math.cos(a), cz + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, m, endpoint=False)]


def stroke(points, width, m=28, blunt=1.3):
    """Brush stroke through (x, z) points as an outline; tapers at the ends, less so with a larger `blunt`."""
    p = smooth(points, m // 2)
    t = np.gradient(p, axis=0)
    nrm = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    w = (width / 2 * np.clip(np.sin(np.linspace(.12, math.pi - .12, len(p))) * blunt, 0, 1))[:, None]
    return [tuple(q) for q in np.vstack([p + nrm * w, (p - nrm * w)[::-1]])]


# ---------- skeleton ----------

class Hero:
    def __init__(self, name, joints):
        """joints: {bone: (head, tail, parent)}."""
        for o in bpy.data.objects:                      # heroes look up their own parts by plain name while they are built
            top = o
            while top.parent:
                top = top.parent
            if top != o and top.type == "ARMATURE" and ":" not in o.name:
                o.name = f"{top.name}:{o.name}"
        self.bend = {}                                  # {bone: Quaternion}: joints bent from rest, see hands.py
        arm = bpy.data.armatures.new(name)
        self.rig = bpy.data.objects.new(name, arm)
        bpy.context.collection.objects.link(self.rig)
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode="EDIT")
        for b, (h, t, p) in joints.items():
            e = arm.edit_bones.new(b)
            e.head, e.tail = h, t
            e.parent = arm.edit_bones[p] if p else None
        bpy.ops.object.mode_set(mode="OBJECT")
        self.joints = joints
        self.rest = {b.name: b.matrix_local.copy() for b in arm.bones}
        for b in self.rig.pose.bones:
            b.rotation_mode = "QUATERNION"

    def skin(self, o, bones, sharp=.022, thick={}):
        """Bind a mesh. One bone: rigid. Several: each point follows the nearest ones, blended softly.

        `thick`: {bone: body radius around it}, so that a raised arm does not drag the ribs along.
        """
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        d = []
        for b in bones:
            h, t = (np.asarray(p, float) for p in self.joints[b][:2])
            u = np.clip(((co - h) @ (t - h)) / ((t - h) @ (t - h)), 0, 1)[:, None]
            d.append(np.linalg.norm(co - (h + u * (t - h)), axis=1) - thick.get(b, 0))
        d = np.array(d)
        w = np.exp(-(d - d.min(0)) / sharp)
        w /= w.sum(0)
        for b, row in zip(bones, w):
            g = o.vertex_groups.new(name=b)
            for i in np.where(row > .01)[0]:
                g.add([int(i)], float(row[i]), "REPLACE")
        o.parent = self.rig
        for m in o.modifiers:
            if m.type == "SHRINKWRAP":
                m.target.parent = self.rig
        o.modifiers.new("rig", "ARMATURE").object = self.rig

    def pose(self, frame, aims, root=(0, 0, 0), turn=None):
        """Point bones. aims: {bone: direction or 3x3/quaternion turn from rest}, in the hero's own space.

        A bone without an aim keeps its rest angle to its parent. `turn`: {bone: extra Quaternion after aiming}.
        """
        M = {}
        for b in self.rig.pose.bones:
            n, p = b.name, b.parent
            rel = self.rest[p.name].inverted() @ self.rest[n] if p else self.rest[n]
            m = (M[p.name] @ rel) if p else Matrix.Translation(root) @ rel
            if n in aims:
                d = Vector(self.joints[n][1]) - Vector(self.joints[n][0])
                q = d.rotation_difference(Vector(aims[n])) if not isinstance(aims[n], Quaternion) else aims[n]
                m = Matrix.Translation(m.to_translation()) @ (q.to_matrix() @ self.rest[n].to_3x3()).to_4x4()
            elif n in self.bend:
                R = self.rest[n].to_3x3()
                m = m @ (R.inverted() @ self.bend[n].to_matrix() @ R).to_4x4()
            if turn and n in turn:
                m = Matrix.Translation(m.to_translation()) @ (turn[n].to_matrix() @ m.to_3x3()).to_4x4()
            M[n] = m
            base = (M[p.name] @ rel) if p else rel
            b.matrix_basis = base.inverted() @ m
            b.keyframe_insert("rotation_quaternion", frame=frame)
            b.keyframe_insert("location", frame=frame)
        return M


def reach(hip, foot, a, b, pole=(0, -1, 0)):
    """Two-bone reach: directions of the upper and lower bone; the joint bends toward `pole`."""
    d = Vector(foot) - Vector(hip)
    L = min(d.length, (a + b) * .9995)
    d.normalize()
    side = Vector(pole) - Vector(pole).dot(d) * d
    side.normalize()
    k = (a * a + L * L - b * b) / (2 * a * L)
    knee = d * a * k + side * a * math.sqrt(max(0, 1 - k * k))
    return knee, d * L - knee


# ---------- stage ----------

def stage(width=1920, height=1080, fps=24, bg="#b9b9b6", night=None):
    global NIGHT
    NIGHT = night
    CLEAN.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y, s.render.fps = width, height, fps
    s.view_settings.view_transform = "Standard"
    s.eevee.taa_render_samples = 16
    s.eevee.shadow_pool_size = "1024"                                             # the street needs more than the usual 512 MB, or shadows go missing
    w = bpy.data.worlds.new("world")
    s.world = w
    w.use_nodes = True
    # The sky is visible to the camera but lights nothing: all light comes from lamps, so shadows stay hard.
    N, L = w.node_tree.nodes, w.node_tree.links
    N["Background"].inputs[0].default_value = (*hexc(bg), 1)
    L.new(N.new("ShaderNodeLightPath").outputs["Is Camera Ray"], N["Background"].inputs[1])
    return s


def sun(direction, power=2.2):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.angle, l.shadow_filter_radius = power, 0, 0                    # a point-like sun: crisp shadow edges
    o = bpy.data.objects.new("sun", l)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    return o


def clean_light(name=None, lit=(), blind=()):
    """Shadows between things that nearly touch come out ragged at any resolution. So the meshes `lit` get their light from twins of the suns
    that the meshes `blind` do not block; on everything else those still throw their shadows. name: the same name again replaces the group.
    Without arguments: only takes in suns that are new. A mesh belongs to the first group that names it. What a scene keeps its suns off stays so."""
    s = bpy.context.scene
    if name:
        CLEAN[name] = (list(lit), list(blind))
    def group(label, objects, state):
        c = bpy.data.collections.get(label) or bpy.data.collections.new(label)
        for o in list(c.objects):
            c.objects.unlink(o)
        for o in objects:
            c.objects.link(o)
        for o in c.collection_objects:
            o.light_linking.link_state = state
        return c
    taken, groups = set(), {}
    for n, (l, b) in CLEAN.items():
        l = [o for o in l if o not in taken]
        taken.update(l)
        groups[n] = (group(f"light.{n}.lit", l, "INCLUDE"), group(f"light.{n}.blind", b, "EXCLUDE"))
    for sun in [o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN" and ".clean." not in o.name]:
        own = sun.light_linking.receiver_collection
        if own and any(x.light_linking.link_state == "INCLUDE" for x in (*own.collection_objects, *own.collection_children)):
            continue                                                               # a lamp for chosen things only
        c = own or bpy.data.collections.new(f"{sun.name}.receiver")
        for o in taken - set(c.objects):
            c.objects.link(o)
        for o in c.collection_objects:
            o.light_linking.link_state = "EXCLUDE"
        sun.light_linking.receiver_collection = c
        for n, (l, b) in groups.items():
            label = f"{sun.name}.clean.{n}"
            twin = s.objects.get(label)
            if not twin:
                twin = bpy.data.objects.new(label, sun.data)                   # same data: brightness follows the sun
                s.collection.objects.link(twin)
                twin.parent = sun
            twin.light_linking.receiver_collection, twin.light_linking.blocker_collection = l, b


def camera(eye, target, lens=50, ortho=None):
    c = bpy.data.cameras.new("camera")
    c.lens = lens
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    o = bpy.data.objects.new("camera", c)
    bpy.context.collection.objects.link(o)
    aim_camera(o, eye, target)
    bpy.context.scene.camera = o
    return o


def aim_camera(o, eye, target):
    o.location = eye
    o.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()


def shoot(path, frame=None):
    s = bpy.context.scene
    if frame is not None:
        s.frame_set(frame)
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
