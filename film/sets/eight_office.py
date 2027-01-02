"""GastroDefense HQ. New scenes use the owner's Part Seven portrait design."""

from math import cos, sin, tau
from pathlib import Path

import bpy
from five_audience import orb, parent
from four_kitchen import mat

import kit
from heroes import boss
from sets.eight_lab import box

root = Path(__file__).resolve().parents[2]
ink = "#11192f"
red = "#9d2a35"
blue = "#244664"
led = "*#7eeaff"
gold = "#ffbb48"


def owner():
    # The same jaw as his son. The white walrus moustache and round gold
    # spectacles are distinct even at the scale of the picture on the desk.
    palette = {
        "HAIR": "#faf5ea",
        "HAIR_D": "#a8adbc",
        "SHINE": "#ffffff",
        "SUIT": "#29223c",
        "SUIT_D": "#171328",
        "ORANGE": "#9c1724",
        "ORANGE_D": "#590c1b",
        "BROW": "#fff6e2",
    }
    old = {name: getattr(boss, name) for name in palette}
    try:
        for name, colour in palette.items():
            setattr(boss, name, kit.hexc(colour))
        h = boss.build()
    finally:
        for name, colour in old.items():
            setattr(boss, name, colour)

    def attach(name, data, colour, edge=0):
        o = kit.mesh(name, data, mat(colour))
        h.skin(o, ["head"])
        o.visible_shadow = False
        if edge:
            kit.ink_outline(o, edge)

    for sign in (-1, 1):
        tuft = [
            (sign * x, y, z, w, r)
            for x, y, z, w, r in (
                (0, 932, 126, 5, 6),
                (10, 933, 127, 10, 9),
                (21, 937, 130, 9, 10),
                (31, 943, 136, 7, 7),
                (36, 949, 144, 1, 1),
            )
        ]
        attach(
            "moustache",
            kit.tube(
                [(*boss.P(x, y, z), boss.X(w), boss.X(r)) for x, y, z, w, r in tuft],
                wide=(0, 1, 0),
            ),
            "#fff8ec",
            0.0014,
        )
        loops = []
        for j in range(49):
            a = tau * j / 48
            loops.append(
                [
                    boss.P(
                        sign * 21 + (17 + 1.65 * cos(b)) * cos(a),
                        938 + 1.65 * sin(b),
                        94 + (16 + 1.65 * cos(b)) * sin(a),
                    )
                    for b in (tau * i / 8 for i in range(8))
                ]
            )
        attach("gold rim", kit.rings(loops), "*#ffc853", 0.0011)
        attach(
            "temple",
            kit.ball(boss.P(sign * 38, 969, 94), (0.003, 0.056, 0.003)),
            "#e59830",
        )
    attach("bridge", kit.ball(boss.P(0, 936, 93), (0.012, 0.003, 0.003)), "#ffc853")
    return h


def clerk(standing=False, headset=False):
    import five_audience as cast

    old = cast.TOP[7]
    cast.TOP[7] = "#9ec9da"
    try:
        h = parent(67, standing=standing)
    finally:
        cast.TOP[7] = old
    orb(h.root, (0, -0.153, h.height - 0.042), (0.021, 0.012, 0.021), "#ff811c")
    orb(h.root, (0, -0.158, h.height - 0.149), (0.032, 0.009, 0.101), "#ee7109")
    if headset:
        for s in (-1, 1):
            orb(h.head, (s * 0.133, 0.001, 0), (0.026, 0.06, 0.085), ink)
            orb(h.head, (s * 0.154, 0.001, 0), (0.009, 0.051, 0.056), gold)
        for i in range(25):
            a = i * 3.141593 / 24
            orb(
                h.head,
                (0.143 * cos(a), 0.002, 0.195 * sin(a)),
                (0.012, 0.036, 0.014),
                ink,
            )
        for i in range(14):
            u = i / 13
            orb(
                h.head,
                (-0.136 + 0.083 * u, -0.03 - 0.127 * u, -0.018 - 0.067 * u),
                (0.008, 0.009, 0.007),
                ink,
            )
        orb(h.head, (-0.053, -0.16, -0.085), (0.022, 0.016, 0.013), ink)
    return h


def monitor(path, w, h):
    m = kit.flat("live", kit.hexc("#ffffff"), True)
    nodes = m.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path), check_existing=True)
    m.node_tree.links.new(
        tex.outputs["Color"], next(x for x in nodes if x.type == "EMISSION").inputs[0]
    )
    o = kit.mesh(
        "picture",
        (
            [
                (-w / 2, 0, -h / 2),
                (w / 2, 0, -h / 2),
                (w / 2, 0, h / 2),
                (-w / 2, 0, h / 2),
            ],
            [(0, 1, 2, 3)],
        ),
        m,
        False,
    )
    uv = o.data.uv_layers.new()
    for loop in o.data.loops:
        uv.data[loop.index].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[loop.vertex_index]
    return o


def walls():
    box(0, 0, -0.07, 24, 24, 0.13, ink)
    for i in range(-9, 10):
        box(i * 0.82, 3.6, 2.4, 0.8, 0.24, 4.8, blue)
        box(i * 0.82, 3.46, 3.3, 0.77, 0.04, 0.027, "*#ee5144")
        box(i * 0.82, 3.46, 1.8, 0.025, 0.04, 2.85, "#435f75")
    for s in (-1, 1):
        for j in range(13):
            box(5.5 * s, j * 0.8 - 6, 2.4, 0.22, 0.78, 4.8, blue)
            box(5.36 * s, j * 0.8 - 6, 1.8, 0.05, 0.058, 3.2, ink)
        box(3.92 * s, 0, 0.002, 0.04, 8, 0.006, "*#ee5144")


def family():
    box(0, 0, 0.151, 0.44, 0.037, 0.302, gold)
    box(0, -0.023, 0.151, 0.417, 0.019, 0.273, ink)
    monitor(root / "out/film7/render/son/f_0023.png", 0.394, 0.223).location = (
        0,
        -0.035,
        0.151,
    )
    box(0, 0, 0.012, 0.466, 0.145, 0.024, gold)
