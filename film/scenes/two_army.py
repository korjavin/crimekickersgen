"""The robots of film two in rows, for s202_news, s211_beach, s212_beach, s214_morning: a real robot in step with a harbour.Army, heads that turn, the blue signal."""
import math

import bmesh
import bpy
import kit
from heroes import rtv02
from kit import hexc
from mathutils import Matrix, Vector
from scene import key
from s09_common import WALK
from spark import Spark, clear

A0, LOOP = 2.6333, 29 / 24                                                 # the piece of the walk that harbour.Army repeats


def without(army, gone, copy=False):
    """Takes robots out of the army: gone(x, y) of their places at second 0. copy: leaves the army whole and returns a second one, an object to hide or show."""
    o = army.body
    if copy:
        o = o.copy()
        o.data = army.body.data.copy()
        bpy.context.collection.objects.link(o)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[v for v in b.verts if gone(v.co.x, v.co.y)], context="VERTS")
    b.to_mesh(o.data)
    b.free()
    return o


class March:
    """A real robot that walks like those of the army: at(seconds) = (aims, root, how far it has gone)."""

    def __init__(self, robot, speed):
        self.gait, self.speed = rtv02.Gait(robot, WALK), speed
        self.y0 = self.gait.at(A0)[1].y

    def at(self, seconds):
        t = seconds % LOOP
        a, r = self.gait.at(A0 + t)
        return a, Vector((r.x, r.y - self.y0 + self.speed * t, r.z)), self.speed * seconds


class Heads:
    """The heads of all robots of the army that are nearer than 75 m turn together: at(f, 0) = turned by `home`, at(f, 1) = by `aside` (radians from the way they walk, > 0: to their left)."""

    def __init__(self, army, home, aside):
        self.keys = []
        for o in army.kit["bodies"].objects:
            part = o.data.attributes.get("piece")
            if not part:
                continue
            ids = [i for i, p in enumerate(part.data) if p.value == 1]
            co = [o.data.vertices[i].co.copy() for i in ids]
            mid = Vector(((max(p.x for p in co) + min(p.x for p in co)) / 2, (max(p.y for p in co) + min(p.y for p in co)) / 2, 0))
            for name, angle in (("home", home), ("aside", aside)):
                k, turn = o.shape_key_add(name=name), Matrix.Rotation(angle, 4, "Z")
                for i, p in zip(ids, co):
                    k.data[i].co = mid + turn @ (p - mid)
            k.value = 0
            self.keys.append(k)

    def at(self, f, amount):
        for k in self.keys:
            k.value = amount
            k.keyframe_insert("value", frame=f)


def blue_spark(points, size, name="signal"):
    """spark.Spark in blue, for the signal that switches the robots off."""
    s = Spark(points, size, name)
    for part, c in ((".core", "#e8f8ff"), (".body", "#3fa9ff"), (".halo", "#2f7dff"), (".rays", "#46b4ff"), (".heart", "#ffffff"), (".glow", "#2f86ff")):
        next(n for n in bpy.data.materials[name + part].node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = (*hexc(c), 1)
    return s


class Ring:
    """A flat glowing ring: at(f, middle, radius, thickness). Thickness 0 hides it."""
    FAR = 40.0

    def __init__(self, name="ring"):
        self.parts = []
        for part, wide, m in (("core", 1.0, kit.flat(name + ".core", hexc("#c9f0ff"), glow=True)), ("halo", 3.6, clear(name + ".halo", "#2f9bff", .30))):
            n, k = 160, 6
            way = [Vector((math.cos(math.tau * i / n), math.sin(math.tau * i / n), 0)) for i in range(n)]
            f = [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)]
            o = kit.mesh(f"{name}.{part}", ([tuple(d * (1 + .01 * math.cos(math.tau * j / k)) + Vector((0, 0, .01 * math.sin(math.tau * j / k)))) for d in way for j in range(k)], f), m, False)
            o.visible_shadow = False
            o.shape_key_add(name="rest").data.foreach_set("co", [0.0] * (3 * n * k))
            far, thick = o.shape_key_add(name="far"), o.shape_key_add(name="thick")
            far.data.foreach_set("co", [c for d in way for j in range(k) for c in d * self.FAR])
            thick.data.foreach_set("co", [c for d in way for j in range(k) for c in (d * math.cos(math.tau * j / k) + Vector((0, 0, math.sin(math.tau * j / k)))) * wide])
            far.slider_max = thick.slider_max = 10
            self.parts.append((o, far, thick))

    def at(self, f, middle, radius, thick):
        for o, a, b in self.parts:
            key(o, f, location=middle, hide_render=thick < .004)
            a.value, b.value = radius / self.FAR, max(thick, .001)
            a.keyframe_insert("value", frame=f), b.keyframe_insert("value", frame=f)
