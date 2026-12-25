"""What sound looks like at the organ (scenes 11 and 12 of film two): rings of air, a gust from the fan, whistled notes, a blue spark. Each at(f, ...) sets keys for that frame only."""
import math

import bpy
import fx
import kit
from fx import _key, _still
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from spark import clear

PALE, HALO = "#c9efff", "#6cc8f5"


def _curve(name, count, cyclic, m):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_resolution = "3D", 2
    s = c.splines.new("POLY")
    s.points.add(count - 1)
    s.use_cyclic_u = cyclic
    c.materials.append(m)
    o = _still(bpy.data.objects.new(name, c))
    bpy.context.collection.objects.link(o)
    return o


def _looks(tag, core=PALE, halo=HALO):
    return ((1, kit.flat(f"fx.{tag}.core", hexc(core), glow=True)), (3.2, clear(f"fx.{tag}.halo", halo, .25)))


class Rings:
    """at(f, [(centre, axis, radius, thickness), ...]): at most `count` rings of air."""

    def __init__(self, count, name="ring"):
        self.sets = []
        for i in range(count):
            pair = []
            for k, m in (_looks(name) if not i else [(k, o.data.materials[0]) for o, k in self.sets[0]]):
                o = _curve(f"fx.{name}.{i}", 48, True, m)
                for j, p in enumerate(o.data.splines[0].points):
                    p.co = (math.cos(math.tau * j / 48), math.sin(math.tau * j / 48), 0, 1)
                o.rotation_mode = "QUATERNION"
                pair.append((o, k))
            self.sets.append(pair)

    def at(self, f, rings):
        assert len(rings) <= len(self.sets), f"{len(rings)} rings at {f}"
        for i, pair in enumerate(self.sets):
            on = i < len(rings) and rings[i][3] > .001
            for o, k in pair:
                _key(o, f, hide_render=not on)
                if on:
                    c, axis, r, thick = rings[i]
                    _key(o, f, location=c, rotation_quaternion=Vector((0, 0, 1)).rotation_difference(Vector(axis)), scale=(r,) * 3)
                    _key(o.data, f, bevel_depth=thick * k / r)


def waves(f, a, b, path, r0, r1, thick, life=40, gap=6):
    """Rings born at `path(0)` every `gap` frames from a to b; path(0..1) is their way, they widen from r0 to r1 and fade."""
    out = []
    for born in range(a, b, gap):
        u = (f - born) / life
        if 0 <= u < 1:
            w = 1 - (1 - u) ** 1.5
            p, q = path(w), path(min(w + .02, 1.02))
            out.append((p, q - p, r0 + (r1 - r0) * w, thick * min(1, u * 8) * (1 - u) ** .7))
    return out


class Gust:
    """Lines of air that fly from a to b now, both may move. at(f, amount, a, way, b, wide): they leave along `way` and wind round their course."""

    def __init__(self, count=5, width=.022, seed=0, name="gust"):
        self.lines, looks = [], _looks(name)
        for i in range(count):
            for k, m in looks:
                o = _curve(f"fx.{name}.{i}", 18, False, m)
                self.lines.append((o, i * 2.4 + seed, (i * .618 + seed * .37) % 1, width / 2 * k))

    def at(self, f, amount, a=(0, 0, 0), way=(0, 0, 1), b=(0, 0, 1), wide=.12, speed=1.6, bend=.5):
        a, b, way = Vector(a), Vector(b), Vector(way).normalized()
        c = a + way * (b - a).length * bend
        for o, phase, off, thick in self.lines:
            _key(o, f, hide_render=amount < .02)
            if amount < .02:
                continue
            head = ((f / 24 * speed + off) % 1) * 1.45
            for j, p in enumerate(o.data.splines[0].points):
                u = min(max(head - .45 * (1 - j / 17), 0), 1)
                q = a * (1 - u) ** 2 + c * 2 * u * (1 - u) + b * u * u
                t = (c - a) * 2 * (1 - u) + (b - c) * 2 * u
                side = t.cross(Vector((.3, .1, 1))).normalized()
                up = side.cross(t).normalized()
                r, w = wide * (.35 + .65 * u), phase + u * 5 + f * .05
                p.co = (*(q + side * r * math.cos(w) + up * r * math.sin(w)), 1)
                p.radius = max(.02, math.sin(math.pi * (j / 17) ** .8)) * min(1, u * 7, (1 - u) * 9)      # thin where it begins and ends
                p.keyframe_insert("co", frame=f), p.keyframe_insert("radius", frame=f)
            _key(o.data, f, bevel_depth=thick * min(1, amount))


class Notes:
    """Small notes of light. at(f, [(place, size), ...], camera eye)."""

    def __init__(self, count=8, colour="#eaf8ff"):
        m = kit.flat("fx.note", hexc(colour), glow=True)
        head = [(.36 * math.cos(a) * .94 - .22 * math.sin(a) * .34, .36 * math.cos(a) * .34 + .22 * math.sin(a) * .94) for a in [math.tau * i / 20 for i in range(20)]]
        stem, flag = [(.25, .05), (.35, .05), (.35, 1.25), (.25, 1.25)], [(.35, 1.25), (.42, 1.0), (.72, .74), (.70, .40), (.62, .70), (.35, .88)]
        v, faces = [], []
        for part in (head, stem, flag):
            faces.append(tuple(range(len(v), len(v) + len(part))))
            v += [(x, 0, z) for x, z in part]
        first = kit.mesh("fx.note.0", (v, faces), m, False)
        self.all = [first] + [first.copy() for _ in range(count - 1)]
        for o in self.all:
            _still(o).rotation_mode = "QUATERNION"
            if not o.users_collection:
                bpy.context.collection.objects.link(o)

    def at(self, f, notes, eye):
        for i, o in enumerate(self.all):
            on = i < len(notes) and notes[i][1] > .004
            _key(o, f, hide_render=not on)
            if on:
                p, size = Vector(notes[i][0]), notes[i][1]
                turn = (p - Vector(eye)).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), .22 * math.sin(f * .14 + i * 2))
                _key(o, f, location=p, rotation_quaternion=turn, scale=(size,) * 3)


def whistled(f, births, mouth, way, life=30, size=.10, far=.55):
    """Notes that leave a mouth at the frames `births`."""
    out, way = [], Vector(way).normalized()
    for i, b in enumerate(births):
        u = (f - b) / life
        if 0 <= u < 1:
            out.append((Vector(mouth) + way * (.05 + far * u) + Vector((0, 0, .06 * math.sin(u * 7 + i) + .26 * u * u)), size * min(1, u * 7) * min(1, (1 - u) * 4)))
    return out


class Star:
    """The blue spark. at(f, place, size, eye)."""

    def __init__(self):
        self.parts = []
        for name, n, long, short, m, y in (("rays", 8, 1, .20, clear("fx.star.rays", "#2f9bff", .85), .01), ("heart", 8, .58, .17, kit.flat("fx.star.heart", hexc("#eafaff"), glow=True), 0), ("glow", 20, .72, .72, clear("fx.star.glow", "#1f7dff", .28), .02)):
            rim = [(r * math.cos(a), y, r * math.sin(a)) for i in range(2 * n) for r, a in [((long if i % 4 == 0 else long * .6) if i % 2 == 0 else short, math.pi * i / n)]]
            o = _still(kit.mesh("fx.star." + name, ([(0, y, 0), *rim], [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]), m, False))
            o.rotation_mode = "QUATERNION"
            self.parts.append(o)

    def at(self, f, place, size, eye):
        for i, o in enumerate(self.parts):
            _key(o, f, hide_render=size < .004)
            if size >= .004:
                face = (Vector(eye) - Vector(place)).to_track_quat("-Y", "Z")
                _key(o, f, location=place, rotation_quaternion=face @ Quaternion((0, 1, 0), f * (.05 if i else -.03)), scale=(size * (1 + .14 * math.sin(f * (1.6 + i)))) * Vector((1, 1, 1)))


def brows(face, f, sad=0.0, cold=0.0):
    """The boss without his smile: cold=1 on the face shuts the mouth, but his brows shall say something else."""
    for part, o in face.parts.items():
        if not part.startswith(("brow", "wrinkle", "bag", "crease", "socket", "lash", "white", "iris", "glint")) or not o.data.shape_keys:
            continue
        for name, v in (("scared", sad if part.startswith(("brow", "wrinkle")) else sad * .45), ("cold", cold)):
            b = o.data.shape_keys.key_blocks.get(name)
            if b:
                b.value = v
                b.keyframe_insert("value", frame=f)


def hub(h, spin, M, W):
    """Middle of the blades of Windman's fan and the way it blows, in the room."""
    b, root = h.rig.data.bones["hand.R"], spin.parent
    T = W @ M["hand.R"] @ Matrix.Translation((0, b.length, 0)) @ root.matrix_basis
    return T.translation.copy(), (T.to_3x3() @ Vector((0, -1, 0))).normalized()


def lips(h, M, W, out=.05):
    """A point just before the mouth, and the way the face looks."""
    H = W @ M["head"] @ h.rest["head"].inverted()
    J = h.joints["head"]
    return H @ Vector((0, J[0][1] - .13 - out, J[0][2] + (J[1][2] - J[0][2]) * .22)), (H.to_3x3() @ Vector((0, -1, .1))).normalized()
