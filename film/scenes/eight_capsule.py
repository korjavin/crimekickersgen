"""Salvaged chip and inspection line, adapted from seven_base for Eight."""

from math import cos, pi, sin, tau

import bpy
from four_kitchen import box, egg, group, kit, mat
from seven_parts import chip

ink = "#121427"
steel = "#2c3a54"
silver = "#9baec8"
red = "*#ff3826"
ice = "*#94eaff"


def lathe(profile, c, axis="z", segments=40):
    def point(a, h, r):
        x, y = r * cos(a), r * sin(a)
        return (x, y, h) if axis == "z" else (x, h, y)

    return kit.mesh(
        "turned",
        kit.rings(
            [
                [point(i * tau / segments, z, r) for i in range(segments)]
                for z, r in profile
            ]
        ),
        mat(c),
        False,
    )


def disc(x, y, z, r, h, c):
    o = lathe([(0, r), (h, r)], c)
    o.location = (x, y, z)
    return o


def lab(depth=5):
    box(0, 0, -0.07, 42, 50, 0.13, ink, 0)
    for i in range(-10, 11):
        box(i * 1.6, depth, 3, 1.56, 0.24, 6, steel, 0)
        box(i * 1.6, depth - 0.14, 3.8, 1.28, 0.05, 0.044, red, 0)
        box(i * 1.6, depth - 0.14, 1.9, 0.05, 0.05, 3.6, "#465b73", 0)
    for s in (-1, 1):
        for j in range(-4, depth):
            box(s * 8, j, 3, 0.24, 0.98, 6, ink, 0)
            box(s * 7.85, j, 2.65, 0.04, 0.04, 5, red, 0)
        box(s * 3, 0, 0.002, 0.055, 23, 0.004, red, 0)


def banks():
    # Build each lane as one mesh per material, including the connector combs.
    for j in range(-6, 7):
        x = 0.74 + j * 0.82
        box(x, 7.88, 0.912, 0.78, 14.4, 0.17, steel, 0)
        box(x, 7.88, 1, 0.668, 14.4, 0.017, ink, 0)
        for s in (-1, 1):
            box(x + 0.389 * s, 7.88, 1.012, 0.013, 14.4, 0.03, silver, 0)
        for c, shapes in [
            (silver, [(0, 0, 0.07, 0.175, 0.025, 0.139)]),
            ("#4a566a", [(0, -0.017, 0.072, 0.118, 0.023, 0.104)]),
            (
                "#9fabb8",
                [(i * 0.018, 0, 0.142, 0.009, 0.018, 0.02) for i in range(-4, 5)],
            ),
        ]:
            verts, faces = [], []
            for m in range(33):
                for dx, dy, dz, w, d, h in shapes:
                    offset = len(verts)
                    verts.extend(
                        (
                            x + dx + a * w * 0.5,
                            0.92 + m * 0.432 + dy + b * d * 0.5,
                            1.008 + dz + e * h * 0.5,
                        )
                        for a in (-1, 1)
                        for b in (-1, 1)
                        for e in (-1, 1)
                    )
                    faces.extend(
                        tuple(offset + i for i in face)
                        for face in [
                            (0, 1, 3, 2),
                            (4, 6, 7, 5),
                            (0, 4, 5, 1),
                            (2, 3, 7, 6),
                            (0, 2, 6, 4),
                            (1, 5, 7, 3),
                        ]
                    )
            kit.mesh("blank row", (verts, faces), mat(c), False)

    for i in range(16):
        for j in range(-6, 7):
            box(0.74 + j * 0.82, 0.812 + i * 0.864, 1.022, 0.53, 0.022, 0.025, ice, 0)


def capsule(opening=False):
    for z, r, h, c in [
        (0.69, 0.192, 0.299, ink),
        (0.94, 0.21, 0.057, silver),
        (0.996, 0.201, 0.013, ice),
        (1.009, 0.193, 0.018, steel),
        (1.027, 0.158, 0.013, ink),
    ]:
        disc(0.74, 0, z, r, h, c)
    box(0.74, 0, 1.05, 0.18, 0.055, 0.02, silver, 0.001)

    def cover():
        dome = lathe(
            [
                (0, 0.156),
                (0.218, 0.156),
                (0.255, 0.146),
                (0.289, 0.126),
                (0.318, 0.083),
                (0.329, 0.035),
            ],
            ice,
        )
        glass = bpy.data.materials.new("clear blue glass")
        glass.use_nodes = True
        nodes = glass.node_tree.nodes
        nodes.clear()
        front = nodes.new("ShaderNodeBsdfTransparent")
        front.inputs[0].default_value = (0.82, 0.95, 1, 1)
        glass.node_tree.links.new(
            front.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0]
        )
        dome.data.materials[0] = glass
        for s in (-1, 1):
            egg((s * 0.134, -0.081, 0.144), (0.004, 0.004, 0.094), "*#d5faff", 0)
            egg((s * 0.119, -0.093, 0.238), (0.008, 0.003, 0.021), ice, 0)
        disc(0, 0, 0.329, 0.041, 0.013, silver)
        disc(0, 0, 0.342, 0.032, 0.006, ice)
        if opening:
            # Through-hole when the bell clears the chip.
            from heroes.rtv02 import torus

            kit.mesh(
                "hollow rim",
                torus((0, 0, 0.0065), 0.156, 0.0065, (0, 0, 1), 64),
                mat(silver),
            )
        else:
            disc(0, 0, 0, 0.162, 0.013, silver)

    return group("bell jar", cover)


def build(rows=True, opening=False):
    lab(16 if rows else 5)
    if rows:
        banks()
    jar = capsule(opening)
    jar.location = (0.74, 0, 1.04)
    item = chip()
    item.location = (0.74, 0.011, 1.14)
    item.rotation_euler.x = pi / 2
    return jar, item
