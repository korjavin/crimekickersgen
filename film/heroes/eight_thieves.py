"""Part Eight's Sun Blockers. build('slim') and build('big') return kit.Hero.

Before each pose, glasses(h, 0..1) pivots the shades up. h.pocket is the
centre of Slim's pocket opening in rest space. To place the shrunken partner
use (pose['chest'] @ h.rest['chest'].inverted()) @ h.pocket, then the world
transform. Speech, blinks and hand shapes use the normal film controls.
"""

import math

from mathutils import Matrix, Quaternion, Vector

import hands
import kit
from kit import hexc

SIDES = ((1, "L"), (-1, "R"))


def glasses(h, amount):
    # Pull the frame forward on the way up so it clears the folded hat.
    h.bend["slide"] = Quaternion((1, 0, 0), 0.235 * amount)
    h.bend["shades"] = Quaternion((1, 0, 0), -0.66 * amount)


def build(role="slim"):
    if role not in ("slim", "big"):
        raise ValueError(role)
    big = role == "big"
    z = 1.73 if big else 1.57
    size = 1.18 if big else 1
    hip, shoulder = (0.935, 1.435) if big else (0.865, 1.345)
    width = 0.309 if big else 0.176
    depth = 0.24 if big else 0.134
    shoulder_x = width - (0.028 if big else 0.008)
    span = 0.124 if big else 0.077
    js = {"hips": ((0, 0, hip), (0, 0, hip + 0.11), None)}
    for bone, tip, up in [
        ("spine", (0, 0, shoulder - 0.19), "hips"),
        ("chest", (0, 0, shoulder + 0.056), "spine"),
        ("neck", (0, 0, z - 0.103), "chest"),
        ("head", (0, 0, z + 0.11), "neck"),
    ]:
        js[bone] = (js[up][1], tip, up)
    js["slide"] = ((0, 0.018, z - 0.1 * size), (0, 0.018, z), "head")
    js["shades"] = ((0, 0.018, z), (0, 0.018, z + 0.035), "slide")
    grids = {}
    for s, k in SIDES:
        sh = (s * shoulder_x, 0, shoulder - (0.024 if big else 0.007))
        el = (s * (shoulder_x + 0.163), 0.01, shoulder - (0.267 if big else 0.222))
        wr = (el[0] + s * 0.134, -0.01, el[2] - (0.236 if big else 0.204))
        thigh = (s * span, 0, hip)
        knee = (s * (span + 0.018), -0.018, hip * 0.53)
        ankle = (s * (span + 0.033), 0.009, 0.095)
        js["arm." + k] = (sh, el, "chest")
        js["fore." + k] = (el, wr, "arm." + k)
        js["hand." + k] = (wr, (wr[0] + s * 0.089, -0.015, wr[2] - 0.16), "fore." + k)
        js["thigh." + k] = (thigh, knee, "hips")
        js["shin." + k] = (knee, ankle, "thigh." + k)
        js["foot." + k] = (ankle, (ankle[0] + s * 0.015, -0.17, 0.035), "shin." + k)
        grids[k] = hands.frame(
            js, k, (-s, 0, 0), 1.15 if big else 1.03, 1.21 if big else 1.07
        )
        hands.bones(js, k, grids[k])
    h = kit.Hero("blocker." + role, js)
    ink = []

    def bind(o, bones, sharp=0.022, weight=0.004):
        h.skin(o, bones, sharp)
        if weight:
            ink.append((o, weight))
        return o

    def cloth(name, col, shade):
        return kit.toon(role + "." + name, hexc(col), hexc(shade))

    shirt = cloth("knit", "#38384d", "#19192c")
    stripe = cloth("stripe", "#978b82" if big else "#aaa4a1", "#625864")

    def striped(obj, bands):
        obj.data.materials.append(stripe)
        for poly in obj.data.polygons:
            if any(lo < poly.center.z < hi for lo, hi in bands):
                poly.material_index = 1

    rib = cloth("rib", "#48485d", "#252538")
    pant = cloth("denim", "#3d485c", "#202638")
    boot = cloth("boot", "#423438", "#281f2a")
    gloves = cloth("leather", "#303040", "#151525")
    skin = cloth("skin", "#ffb175" if big else "#f2a163", "#c06543")
    cap = cloth(
        "wool", "#fe771c" if big else "#9048e2", "#c54b1f" if big else "#4b2986"
    )
    dark = kit.flat(role + ".black", hexc("#15131f"))
    lens = kit.flat(role + ".lens", hexc("#242238"))
    gold = cloth("copper", "#ffbf69", "#bd7137")

    def put(name, geo, mat, bone="head", weight=0.003):
        return bind(
            kit.mesh(role + "." + name, geo, mat),
            [bone] if isinstance(bone, str) else bone,
            weight=weight,
        )

    # Sleeves and trousers share their respective elbow and knee joints.
    def trunk(rows):
        return kit.stack(
            [(a, 0, width * b, -depth * c, depth * d) for a, b, c, d in rows], power=2.4
        )

    chest = put(
        "jumper",
        trunk(
            [
                (hip + 0.018, 0.80, 0.85, 0.77),
                (hip + 0.04, 0.93, 1, 0.86),
                (hip + 0.12, 1, 1.15, 0.94),
                (shoulder - 0.14, 0.99, 1.11, 1),
                (shoulder - 0.02, 0.93, 1, 0.97),
                (shoulder + 0.045, 0.82, 0.85, 0.84),
                (shoulder + 0.093, 0.33, 0.52, 0.56),
            ]
        ),
        shirt,
        ["hips", "spine", "chest"],
    )
    striped(chest, [(hip + 0.09 + i * 0.106, hip + 0.13 + i * 0.106) for i in range(4)])
    put(
        "hem",
        trunk(
            [
                (hip + 0.005, 0.83, 0.88, 0.77),
                (hip + 0.012, 0.87, 0.94, 0.81),
                (hip + 0.052, 0.94, 1.05, 0.90),
            ]
        ),
        rib,
        ["hips", "spine"],
    )
    put(
        "neck",
        kit.tube(
            [
                (0, 0, shoulder + 0.04, 0.084 * size, 0.084 * size),
                (0, 0, z - 0.07, 0.072 * size, 0.077 * size),
            ]
        ),
        skin,
        ["chest", "neck", "head"],
    )
    put(
        "collar",
        kit.stack(
            [
                (shoulder + dz, 0, w * size, -w * size, w * size)
                for dz, w in [
                    (0.047, 0.112),
                    (0.072, 0.119),
                    (0.108, 0.106),
                    (0.114, 0.09),
                ]
            ]
        ),
        rib,
        ["chest", "neck"],
    )
    if not big:
        # Raised pocket lip, open along its upper edge for the tiny passenger.
        cut = kit.Face(chest)
        lip = shoulder - 0.055
        front = [
            (0.013, lip),
            (0.14, lip),
            (0.137, lip - 0.10),
            (0.08, lip - 0.133),
            (0.016, lip - 0.1),
        ]
        for nm, color, outline, index in [
            ("seam", "#191924", front, 1),
            (
                "pocket",
                "#434459",
                [(x * 0.93 + 0.005, z0 + 0.005) for x, z0 in front],
                2,
            ),
            (
                "lip",
                "#202134",
                [
                    (0.012, lip + 0.009),
                    (0.14, lip + 0.009),
                    (0.14, lip - 0.012),
                    (0.012, lip - 0.012),
                ],
                3,
            ),
            ("snap", "#ffb958", kit.oval(0.077, lip - 0.028, 0.007, 0.007), 4),
        ]:
            bind(
                cut.part(nm, hexc(color), index, rest=outline),
                ["hips", "spine", "chest"],
                weight=0,
            )
        h.pocket = Vector((0.077, -depth - 0.014, lip))

    legs = [
        trunk(
            [
                (hip - 0.119, 0.29, 0.43, 0.45),
                (hip - 0.073, 0.7, 0.87, 0.85),
                (hip, 0.86, 0.92, 0.78),
                (hip + 0.053, 0.78, 0.85, 0.74),
            ]
        )
    ]
    for s, k in SIDES:
        thigh, knee, _ = js["thigh." + k]
        ankle = js["shin." + k][1]
        radius = 0.137 if big else 0.077
        legs.append(
            kit.tube(
                [
                    (*thigh, radius, radius * 1.35),
                    (*knee, radius * 0.76, radius * 0.88),
                    (ankle[0], 0.006, 0.255, radius * 0.6, radius * 0.61),
                    (*ankle, radius * 0.48, radius * 0.5),
                ]
            )
        )
        for nm, high, material in [("sole", 0.015, dark), ("boot", 0.043, boot)]:
            shoesize = 1.17 if big else 1
            shape = kit.stack(
                [
                    (high + dz, ankle[0], r * shoesize, a * shoesize, b * shoesize)
                    for dz, r, a, b in (
                        [
                            (-0.015, 0.076, -0.206, 0.09),
                            (0.005, 0.084, -0.217, 0.097),
                            (0.026, 0.082, -0.21, 0.096),
                        ]
                        if nm == "sole"
                        else [
                            (-0.006, 0.08, -0.211, 0.092),
                            (0.031, 0.082, -0.208, 0.09),
                            (0.065, 0.077, -0.181, 0.083),
                            (0.093, 0.068, -0.084, 0.08),
                            (0.153, 0.066, -0.071, 0.079),
                        ]
                    )
                ],
                power=2.7,
            )
            put(nm, shape, material, "foot." + k)
        for y, high in ((-0.143, 0.121), (-0.107, 0.133)):
            put(
                "lace",
                kit.tube(
                    [
                        (
                            ankle[0] + u * shoesize,
                            (y + abs(u) * 0.21) * shoesize,
                            high - 0.18 * abs(u),
                            0.005,
                            0.005,
                        )
                        for u in (-0.055, 0, 0.055)
                    ],
                    wide=(0, 0, 1),
                ),
                rib,
                "foot." + k,
                0,
            )
        sh, el, _ = js["arm." + k]
        wr = js["fore." + k][1]

        def point(t, el=el, wr=wr):
            return Vector(el).lerp(Vector(wr), t)

        r = 0.107 if big else 0.065
        sleeve = put(
            "sleeve",
            kit.tube(
                [
                    (*sh, r, r * 1.12),
                    (*el, r * 0.84, r * 0.9),
                    (*point(0.42), r * 0.81, r * 0.82),
                    (*point(0.86), r * 0.58, r * 0.57),
                ]
            ),
            shirt,
            ["arm." + k, "fore." + k],
        )
        striped(
            sleeve,
            [(el[2] - 0.125 + i * 0.113, el[2] - 0.082 + i * 0.113) for i in range(3)],
        )
        put(
            "cuff",
            kit.tube(
                [(*point(0.84), r * 0.6, r * 0.62), (*point(0.95), r * 0.48, r * 0.49)]
            ),
            rib,
            "fore." + k,
        )
        hand = kit.blob(
            role + ".glove", hands.palm(grids[k]), gloves, voxel=0.003, soften=2
        )
        bind(hand, ["hand." + k], weight=0.003)
        hands.build(h, bind, k, grids[k], gloves)
    bind(
        kit.blob(role + ".jeans", legs, pant, voxel=0.006, soften=4),
        ["hips", "thigh.L", "thigh.R", "shin.L", "shin.R"],
    )
    # Local head coordinates keep both hats and the spectacle pivots aligned.
    xscale = size * (1.12 if big else 1)

    def p(x, y, dz):
        return (x * xscale, y * size, z + dz * size)

    def ell(name, point, r, material, bone="head", weight=0.0025, rot=None):
        return put(
            name,
            kit.ball(p(*point), (r[0] * xscale, r[1] * size, r[2] * size), rot),
            material,
            bone,
            weight,
        )

    def rings(rows):
        return kit.stack(
            [
                (z + dz * size, 0, r * xscale, front * size, back * size)
                for dz, r, front, back in rows
            ],
            power=2.2,
        )

    head = put(
        "head",
        rings(
            [
                (-0.147, 0.042, -0.106, 0.013),
                (-0.137, 0.083, -0.128, 0.065),
                (-0.099, 0.123, -0.146, 0.115),
                (-0.061, 0.144, -0.149, 0.139),
                (-0.023, 0.139, -0.143, 0.151),
                (0.019, 0.14, -0.146, 0.152),
                (0.088, 0.143, -0.126, 0.138),
                (0.137, 0.082, -0.082, 0.081),
            ]
        ),
        skin,
    )
    face = kit.Face(head)

    def mark(name, color, layer, **shapes):
        obj = face.part(
            name,
            hexc(color),
            layer,
            **{
                k: [(x * xscale, z + dz * size) for x, dz in pts]
                for k, pts in shapes.items()
            },
        )
        h.skin(obj, ["head"])

    # The mask wraps around the skull. The bridge follows the nose under the eyes.
    put(
        "mask",
        rings(
            [
                (-0.028, 0.142, -0.142, 0.158),
                (-0.012, 0.145, -0.150, 0.161),
                (0.032, 0.145, -0.149, 0.159),
                (0.045, 0.144, -0.142, 0.158),
            ]
        ),
        dark,
        weight=0.001,
    )
    for s, k in SIDES:
        mark(
            "mask" + k,
            "#15131f",
            5,
            rest=[
                (0, 0.026),
                (0.018 * s, 0.041),
                (0.083 * s, 0.055),
                (0.134 * s, 0.045),
                (0.129 * s, -0.013),
                (0.085 * s, -0.044),
                (0.044 * s, -0.048),
                (0.016 * s, -0.031),
                (0, -0.018),
            ],
        )
        mark(
            "mask.trim" + k, "#4b465a", 6, rest=kit.oval(0.056 * s, 0.001, 0.044, 0.036)
        )
        mark(
            "mask.edge" + k, "#181626", 7, rest=kit.oval(0.056 * s, 0.001, 0.041, 0.034)
        )
        mark("cheek" + k, "#ea8252", 1, rest=kit.oval(0.091 * s, -0.056, 0.029, 0.012))
        mark(
            "dimple" + k,
            "#a64b34",
            2,
            rest=kit.stroke(
                [(0.083 * s, -0.073), (0.093 * s, -0.077), (0.096 * s, -0.089)], 0.003
            ),
        )
        mark(
            "crease" + k,
            "#c66a45",
            2,
            rest=kit.stroke(
                [(0.037 * s, -0.112), (0.025 * s, -0.121), (0.007 * s, -0.123)], 0.0025
            ),
        )
        ell("knot", (s * 0.142, 0.082, 0.004), (0.015, 0.021, 0.022), dark)
    for i in range(2):
        put(
            "ties",
            kit.tube(
                [
                    (*p(-0.135, 0.079, 0.003), 0.011, 0.016),
                    (*p(-0.156, 0.136 + i * 0.024, -0.027 + i * 0.021), 0.012, 0.017),
                    (*p(-0.175, 0.181 + i * 0.037, -0.102 + i * 0.071), 0.005, 0.014),
                ]
            ),
            dark,
        )
    ell("nape", (0, 0.108, 0.009), (0.123, 0.057, 0.089), dark, weight=0)
    for s, k in SIDES:
        ell("ear", (s * 0.146, 0, -0.024), (0.033, 0.021, 0.047), skin)
        ell(
            "ear.inner",
            (s * 0.152, -0.019, -0.023),
            (0.014, 0.006, 0.026),
            cloth("ear", "#cf6c49", "#ad593f"),
            weight=0,
        )
        for j in range(3):
            ell(
                "curl",
                (s * (0.119 - 0.02 * j), 0.045 + 0.038 * j, 0.009),
                (0.034, 0.043, 0.067 - 0.006 * j),
                dark,
                weight=0,
            )
        for nm, color, layer, r, d in [
            ("rim", "#e7a26f", 8, 0.036, 0.029),
            ("white", "#fff2d5", 9, 0.033, 0.026),
            ("iris", "#693827" if big else "#296467", 10, 0.018, 0.022),
            ("pupil", "#171224", 11, 0.011, 0.016),
            ("spark", "#ffffff", 12, 0.005, 0.006),
        ]:
            cx = s * 0.054 + (0.004 if nm == "spark" else 0)

            def eye(dx=0, dz=0, scale=1, cx=cx, r=r, d=d):
                return kit.oval(cx + dx, 0.004 + dz, r, d * scale)

            mark(
                nm + k,
                color,
                layer,
                rest=eye(),
                blink=eye(scale=0.03),
                scared=eye(scale=1.16),
                left=eye(0.009 if layer > 9 else 0),
                right=eye(-0.009 if layer > 9 else 0),
            )

        def brow(a, b, c, sg=s):
            return kit.stroke(
                [(sg * 0.022, a), (sg * 0.062, b), (sg * 0.103, c)], 0.016
            )

        mark(
            "brow" + k,
            "#2c1f23",
            13,
            rest=brow(0.027, 0.051, 0.056),
            up=brow(0.055, 0.067, 0.055),
            down=brow(0.033, 0.044, 0.048),
            scared=brow(0.058, 0.052, 0.04),
        )
        for j in range(3):
            mark(
                "freckle" + k + str(j),
                "#bb6542",
                1,
                rest=kit.oval(
                    s * (0.087 + j * 0.011), -0.049 - 0.008 * (j % 2), 0.003, 0.003
                ),
            )
    ell(
        "nose",
        (0, -0.16, -0.032),
        (0.047 if big else 0.039, 0.047, 0.030),
        cloth("nose", "#fc905b", "#c7663f"),
    )
    for s, k in SIDES:
        ell(
            "nostril",
            (s * 0.015, -0.188, -0.047),
            (0.006, 0.005, 0.003),
            dark,
            weight=0,
        )
    ell(
        "highlight",
        (-0.013, -0.203, -0.023),
        (0.012, 0.003, 0.005),
        cloth("shine", "#ffcf94", "#f79458"),
        weight=0,
    )
    # A grin and a pout distinguish the pair even behind opaque lenses.
    for nm, col, layer, mul in [
        ("mouth", "#3d1623", 2, 1),
        ("teeth", "#fff5d5", 3, 0.83),
    ]:

        def lips(w, h, curve, teeth=nm == "teeth", factor=mul):
            if teeth:
                h *= 0.50
            return [
                (
                    w * factor * math.cos(a),
                    -0.088
                    + curve * math.cos(a) ** 2
                    + h * math.sin(a)
                    + (0.005 if teeth else 0),
                )
                for a in [i * math.tau / 40 for i in range(40)]
            ]

        mark(
            nm,
            col,
            layer,
            rest=lips(0.054, 0.01, -0.01) if big else lips(0.085, 0.021, 0.026),
            tender=lips(0.073, 0.017, 0.024),
            scared=lips(0.045, 0.024, -0.004),
            a=lips(0.055, 0.031, 0.005),
            e=lips(0.077, 0.017, 0.007),
            o=lips(0.03, 0.024, 0),
        )
    h.face = face
    put(
        "hat",
        rings(
            [
                (0.081, 0.138, -0.145, 0.163),
                (0.122, 0.144, -0.14, 0.161),
                (0.153, 0.119, -0.107, 0.145),
                (0.181, 0.066, -0.036, 0.111),
                (0.189, 0.015, 0.017, 0.054),
            ]
        ),
        cap,
    )
    put(
        "fold",
        rings(
            [
                (0.065, 0.149, -0.148, 0.156),
                (0.069, 0.156, -0.155, 0.162),
                (0.113, 0.156, -0.149, 0.164),
                (0.121, 0.147, -0.14, 0.154),
            ]
        ),
        cap,
    )
    stitch = cloth(
        "knit.stitch", "#e15917" if big else "#7731c3", "#ad3b1a" if big else "#482479"
    )
    for i in range(42):
        a = i * math.tau / 42
        ell(
            "rib",
            (
                0.158 * math.copysign(abs(math.sin(a)) ** 0.91, math.sin(a)),
                0.006 - 0.157 * math.copysign(abs(math.cos(a)) ** 0.91, math.cos(a)),
                0.091,
            ),
            (0.002, 0.004, 0.019),
            stitch,
            weight=0,
        )
    for s, k in SIDES:
        for nm, mat, r, y in [
            ("frame", dark, 0.062, -0.166),
            ("glass", lens, 0.053, -0.172),
        ]:
            ell(nm, (s * 0.067, y, 0.008), (r, 0.008, r * 0.76), mat, "shades", 0.001)
        glint = kit.flat(role + ".shine", hexc("#748199"))
        ell(
            "glint",
            (s * 0.067 - 0.018, -0.181, 0.023),
            (0.004, 0.001, 0.017),
            glint,
            "shades",
            0,
            Matrix.Rotation(0.65, 3, "Y"),
        )
        put(
            "temple",
            kit.tube(
                [
                    (*p(s * 0.115, -0.163, 0.015), 0.008, 0.01),
                    (*p(s * 0.148, -0.10, 0.016), 0.007, 0.009),
                    (*p(s * 0.155, 0.017, 0.012), 0.007, 0.009),
                ]
            ),
            dark,
            "shades",
            0,
        )
        ell(
            "stud", (s * 0.112, -0.176, 0.024), (0.005, 0.003, 0.005), gold, "shades", 0
        )
    ell("bridge", (0, -0.171, 0.019), (0.03, 0.008, 0.009), dark, "shades", 0)
    if not big:
        for obj in h.rig.children:
            if obj.type == "MESH" and obj.vertex_groups.get("shades"):
                obj.hide_render = True
    for o, w in ink:
        kit.ink_outline(o, w)
    return h
