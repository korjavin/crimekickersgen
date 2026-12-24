"""The signal: a bright amber spark that draws a glowing line behind it."""
import math

import bpy
import kit
from kit import hexc
from mathutils import Matrix, Quaternion, Vector


def clear(name, color, alpha):
    """A shining colour one can see through."""
    m = kit.flat(name, hexc(color), glow=True)
    N, L = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    mix = N.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    L.new(next(n for n in N if n.type == "EMISSION").outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


class Spark:
    """Spark(points, size): flies along the points. at(frame, done 0..1, camera, tail 0..1): the line is lit from tail to done."""

    def __init__(self, points, size, name="spark"):
        self.pts, self.size = [Vector(p) for p in points], size
        self.far = [0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.far.append(self.far[-1] + (b - a).length)
        self.lines = []
        for part, thick, m in (("core", 1, kit.flat(name + ".core", hexc("#ffe9a8"), glow=True)), ("body", 2.1, clear(name + ".body", "#ffb52e", .75)), ("halo", 5, clear(name + ".halo", "#ff8a1e", .13))):
            c = bpy.data.curves.new(f"{name}.{part}", "CURVE")
            c.dimensions, c.bevel_depth, c.bevel_resolution, c.bevel_factor_mapping_end, c.bevel_factor_mapping_start = "3D", size * thick, 3, "SPLINE", "SPLINE"
            s = c.splines.new("POLY")
            s.points.add(len(self.pts) - 1)
            for p, q in zip(s.points, self.pts):
                p.co = (*q, 1)
            c.materials.append(m)
            o = bpy.data.objects.new(f"{name}.{part}", c)
            o.visible_shadow = False
            bpy.context.collection.objects.link(o)
            self.lines.append(o)

        def star(n, long, short, m, y):
            rim = [(r * math.cos(a), y, r * math.sin(a)) for i in range(2 * n) for r, a in [((long if i % 4 == 0 else long * .62) if i % 2 == 0 else short, math.pi * i / n)]]
            o = kit.mesh(name + ".star", ([(0, y, 0), *rim], [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]), m, False)
            o.visible_shadow = False
            return o
        z = size
        self.head = [star(8, 17 * z, 4.6 * z, clear(name + ".rays", "#ffb52e", .8), .02 * z), star(8, 10 * z, 3.4 * z, kit.flat(name + ".heart", hexc("#fff6d8"), glow=True), 0),
                     star(16, 13 * z, 13 * z, clear(name + ".glow", "#ff9a2a", .22), .04 * z)]

    def point(self, done):
        d = min(max(done, 0), 1) * self.far[-1]
        i = max(1, next((i for i, f in enumerate(self.far) if f >= d), len(self.far) - 1))
        return self.pts[i - 1].lerp(self.pts[i], (d - self.far[i - 1]) / (self.far[i] - self.far[i - 1]))

    def at(self, frame, done, camera, tail=0.0, head=1.0):
        for o in self.lines:
            o.data.bevel_factor_start, o.data.bevel_factor_end = tail, max(done, tail + 1e-4)
            for k in ("bevel_factor_start", "bevel_factor_end"):
                o.data.keyframe_insert(k, frame=frame)
        p = self.point(done)
        face = (camera.location - p).to_track_quat("-Y", "Z")
        for i, o in enumerate(self.head):
            o.location, o.rotation_mode = p, "QUATERNION"
            o.rotation_quaternion = face @ Quaternion((0, 1, 0), frame * (.09 if i else -.05))
            o.scale = (head * (1 + .16 * math.sin(frame * (1.7 + i)) + .08 * math.sin(frame * 2.9)),) * 3
            for k in ("location", "rotation_quaternion", "scale"):
                o.keyframe_insert(k, frame=frame)
