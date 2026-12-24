"""The world from the stratosphere at night, for the flight of the signal. The Earth is a ball of radius R whose top is at the origin;
ground(x, y, up) gives the place above the map point x, y (main city at 0, 5; map x -16..16, y -4..28).
Look along +Y from about (0, -6, 4.7) to (0, 5, .2), lens 30. Everything shines by itself, no lamp needed."""
import math, random
from pathlib import Path

import bpy
import kit
from kit import hexc
from mathutils import Matrix, Vector
from spark import clear

R = 48


def ground(x, y, up=0.0):
    a, b = x / R, y / R
    v = Vector((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
    return v * (R + up) - Vector((0, 0, R))


def arc(a, b, height, n=70):
    """Path of the signal over the map from point a to point b."""
    return [ground(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, height * 4 * t * (1 - t)) for t in (i / n for i in range(n + 1))]


def build(light=1.0):
    """light: strength of the city lights; below 1 lets a small arc over the city stand out."""
    n, xs, ys = 96, [-16 + 32 * i / 96 for i in range(97)], [-4 + 32 * i / 96 for i in range(97)]
    m = kit.picture("sky.map", (0, 1), (0, 1), 0, Path(__file__).parent / "sky" / "map.png")
    mat = m.data.materials[0]
    bpy.data.objects.remove(m)
    next(n_ for n_ in mat.node_tree.nodes if n_.type == "EMISSION").inputs["Strength"].default_value = light
    earth = kit.mesh("sky.earth", ([ground(x, y) for y in ys for x in xs], [(j * 97 + i, j * 97 + i + 1, j * 97 + i + 98, j * 97 + i + 97) for j in range(n) for i in range(n)]), mat)
    uv = earth.data.uv_layers.new()
    for l in earth.data.loops:
        uv.data[l.index].uv = (l.vertex_index % 97 / 96, l.vertex_index // 97 / 96)
    kit.mesh("sky.ball", kit.ball((0, 0, -R), (R - .15,) * 3), kit.flat("sky.dark", hexc("#050e26"), glow=True))

    # Air: slightly larger balls of which only the far side is drawn, so they show as a rim round the Earth.
    for up, c, alpha in ((.10, "#bfe9ff", 1), (.28, "#2f9dff", .85), (.75, "#1a57d8", .35), (1.6, "#1238a0", .22)):
        air = clear("sky.air", c, alpha)
        N, L = air.node_tree.nodes, air.node_tree.links
        mix = next(n_ for n_ in N if n_.type == "MIX_SHADER")
        side = N.new("ShaderNodeMath")
        side.operation = "MULTIPLY"
        side.inputs[1].default_value = alpha
        L.new(N.new("ShaderNodeNewGeometry").outputs["Backfacing"], side.inputs[0])
        L.new(side.outputs[0], mix.inputs[0])
        rings = [[((R + up) * math.sin(b) * math.cos(a), (R + up) * math.sin(b) * math.sin(a), (R + up) * math.cos(b) - R) for a in (2 * math.pi * i / 256 for i in range(256))] for b in (.02 + 1.2 * j / 60 for j in range(61))]
        kit.mesh("sky.air", kit.rings(rings), air)

    random.seed(3)
    v, f = [], []
    for _ in range(520):
        a, e, r = random.uniform(.6, 2.54), random.uniform(-.25, .75), random.choice((.10, .13, .13, .2, .3))
        c = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 160
        x = c.cross(Vector((0, 0, 1))).normalized() * r
        z = x.cross(c).normalized() * r
        k = len(v)
        v += [c + x, c + z, c - x, c - z]
        f.append((k, k + 1, k + 2, k + 3))
    kit.mesh("sky.stars", (v, f), kit.flat("sky.star", (.85, .9, 1), glow=True), False)


def ring(name, x, y, r=.20):
    """A marker lying on the map. Scale it to let it pulse."""
    q = ground(x, y, 1) - ground(x, y)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location, root.rotation_euler = ground(x, y, .03), q.to_track_quat("Z", "Y").to_euler()
    for i, (a, b, m) in enumerate(((.80, 1, kit.flat(name, hexc("#ffd36a"), glow=True)), (0, 1.5, clear(name + ".glow", "#ff9a2a", .25)))):
        o = kit.mesh(f"{name}.{i}", ([(k * r * math.cos(t), k * r * math.sin(t), .01 * (1 - i)) for t in (2 * math.pi * j / 48 for j in range(48)) for k in (max(a, .01), b)],
                                     [(2 * j, 2 * j + 1, (2 * j + 3) % 96, (2 * j + 2) % 96) for j in range(48)]), m, False)
        o.parent, o.visible_shadow = root, False
    return root
