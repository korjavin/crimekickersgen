"""Searcher. Ground at z=0. Faces -Y. Rigid links, alternating tripod gait."""

from math import cos, pi, sin, tau
from types import SimpleNamespace

import bpy
from mathutils import Vector

import kit
from scene import key


def pivot(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def build():
    def paint(name, a, b):
        return kit.toon(name, kit.hexc(a), kit.hexc(b))

    armor = paint("graphite", "#393841", "#1b1924")
    trim = paint("bevel", "#64616d", "#34323c")
    dark = paint("seal", "#171620", "#090914")
    red = paint("safety", "#e63032", "#941525")
    light = kit.flat("scanner", kit.hexc("#ffffea"), True)
    base = pivot("Searcher")
    body = pivot("shell", base)

    def attach(o, p, at=(0, 0, 0)):
        o.parent = p
        o.location = at
        return o

    def shell(name, p, profile, mat, at=(0, 0, 0), n=32):
        loops = [
            [(x * cos(i * tau / n), y * sin(i * tau / n), z) for i in range(n)]
            for z, x, y in profile
        ]
        vertices, faces = kit.rings(loops)
        if name == "collar":
            faces = faces[:-2] + [
                (3 * n + i, 3 * n + (i + 1) % n, (i + 1) % n, i) for i in range(n)
            ]
        return attach(kit.mesh(name, (vertices, faces), mat, False), p, at)

    def disc(p, r, h, z, mat, x=0, y=0):
        return shell(
            "rim",
            p,
            [(0, r, r), (h * 0.7, r, r), (h, r * 0.95, r * 0.95)],
            mat,
            (x, y, z),
        )

    def ball(p, r, at, mat):
        return attach(kit.mesh("joint", kit.ball((0, 0, 0), (r,) * 3), mat), p, at)

    def block(p, dims, at, mat):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.dimensions = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(mat)
        o.modifiers.new("edge", "BEVEL").width = min(dims) * 0.17
        return attach(o, p, at)

    shell(
        "keel",
        body,
        [(-0.29, 0.34, 0.49), (-0.21, 0.50, 0.66), (-0.04, 0.56, 0.73)],
        dark,
    )
    shell(
        "carapace",
        body,
        [
            (-0.17, 0.50, 0.68),
            (-0.12, 0.57, 0.748),
            (0.04, 0.57, 0.748),
            (0.19, 0.465, 0.60),
            (0.22, 0.40, 0.48),
            (0.225, 0.335, 0.335),
            (0.08, 0.33, 0.33),
        ],
        armor,
    )
    shell("gasket", body, [(-0.13, 0.575, 0.754), (-0.11, 0.575, 0.754)], dark)
    block(body, (0.117, 0.06, 0.287), (0, -0.741, -0.026), dark)
    block(body, (0.046, 0.029, 0.215), (0, -0.777, -0.026), light)
    for i in range(5):
        block(body, (0.28, 0.035, 0.017), (0, 0.75, i * 0.034 - 0.098), dark)
    disc(body, 0.332, 0.014, 0.206, dark)
    shell(
        "collar",
        body,
        [
            (0.22, 0.397, 0.397),
            (0.26, 0.39, 0.39),
            (0.26, 0.334, 0.334),
            (0.224, 0.332, 0.332),
        ],
        red,
    )
    lid = pivot("hatch", body)
    lid.location = (0, 0.37, 0.271)
    disc(lid, 0.359, 0.039, 0, red, 0, -0.37)
    disc(lid, 0.301, 0.009, 0.038, dark, 0, -0.37)
    disc(lid, 0.29, 0.012, 0.045, red, 0, -0.37)
    for i in range(8):
        a = tau * i / 8
        disc(lid, 0.017, 0.009, 0.04, trim, 0.325 * cos(a), -0.37 + 0.325 * sin(a))
    block(body, (0.27, 0.09, 0.08), (0, 0.373, 0.26), dark)
    for s in (-1, 1):
        block(body, (0.07, 0.108, 0.088), (s * 0.10, 0.37, 0.265), red)
    legs = []
    for s in (-1, 1):
        for j in (-1, 0, 1):
            hip = Vector((s * (0.55 - 0.117 * abs(j)), 0.435 * j, 0))
            ball(body, 0.127, hip, dark)
            ball(body, 0.083, hip + Vector((s * 0.063, 0, 0.045)), trim)
            thigh = pivot("femur", base)
            shin = pivot("tibia", base)
            for link, length, r in [(thigh, 0.45, 0.094), (shin, 0.71, 0.075)]:
                link.rotation_mode = "QUATERNION"
                shell(
                    "housing",
                    link,
                    [
                        (0.04, r * 0.69, r * 0.69),
                        (0.12, r, r),
                        (length * 0.70, r * 0.94, r * 0.94),
                        (length - 0.04, r * 0.53, r * 0.53),
                    ],
                    armor,
                    n=8,
                )
                for t in (0.19, 0.25):
                    disc(link, r * 1.03, 0.018, length * t, dark)
            ball(shin, 0.091, (0, 0, 0), dark)
            ball(shin, 0.06, (0, 0, -0.04), trim)
            foot = pivot("toe", base)
            shell(
                "toe",
                foot,
                [(-0.055, 0.084, 0.114), (-0.016, 0.087, 0.108), (0.054, 0.061, 0.069)],
                dark,
            )
            legs.append((s, j, hip, thigh, shin, foot))
    return SimpleNamespace(root=base, body=body, lid=lid, legs=legs)


def pose(h, f, distance=0, opening=0, neutral=False):
    """Distance in metres, 60 cm per stride. Feet lock in world space during stance."""
    phase = distance / 0.60
    center = Vector((0, -distance, 0.59 + 0.013 * sin(4 * pi * phase)))
    key(h.body, f, location=center)
    key(h.lid, f, rotation_euler=(-1.86 * opening, 0, 0))
    feet = []
    for s, j, offset, upper, lower, foot in h.legs:
        t = (phase + 0.5 * ((s > 0) ^ (j == 0))) % 1
        u = max(0, (t - 0.55) / 0.45)
        swing = 0 if neutral else 0.6 * (t - kit.smoothstep(u) - 0.275)
        target = Vector(
            (
                s * (1.13 - 0.165 * abs(j)),
                j * 1.05 - distance + swing,
                0.055 + 0.145 * sin(pi * u) ** 2,
            )
        )
        hip = center + offset
        a, b = kit.reach(hip, target, 0.45, 0.71, (s, j, 1.45))
        assert (hip + a + b - target).length < 0.0001
        for obj, start, v in [(upper, hip, a), (lower, hip + a, b)]:
            key(obj, f, location=start, rotation_quaternion=v.to_track_quat("Z", "Y"))
        key(foot, f, location=target)
        feet.append(list(target))
    return feet
