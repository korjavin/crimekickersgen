"""Roti, the inventor. Scale and limb geometry match the adult executive rig.
Eyes at 1.81 m. Face accepts a/e/o, blink, left/right, up/down,
cold (stern), scared (surprised), shout (angry) and sad.
"""

import math

import numpy as np
from mathutils import Matrix, Vector

import hands
import kit
from heroes import boss
from heroes.boss import P, X, Z, path, ring, slices
from kit import hexc

MOODS = ("cold", "scared", "shout", "sad")
SIDES = ((1, "L"), (-1, "R"))


def _skeleton():
    joints = {}
    last = None
    for name, d, z, d2, z2 in (
        ("hips", 1000, 555, 1000, 470),
        ("spine", 1000, 470, 998, 362),
        ("chest", 998, 362, 1010, 232),
        ("neck", 1010, 232, 1004, 168),
        ("head", 1004, 168, 1004, 20),
    ):
        joints[name] = (P(0, d, z), P(0, d2, z2), last)
        last = name
    for s, k in SIDES:
        for names, parent, points in [
            (
                ("arm", "fore", "hand"),
                "chest",
                [(98, 1024, 284), (160, 1026, 410), (225, 1016, 528), (272, 1012, 655)],
            ),
            (
                ("thigh", "shin", "foot"),
                "hips",
                [(45, 996, 560), (55, 1003, 830), (66, 1020, 1078), (98, 905, 1118)],
            ),
        ]:
            coords = [P(s * x, d, z) for x, d, z in points]
            for i, b in enumerate(names):
                key = f"{b}.{k}"
                joints[key] = (coords[i], coords[i + 1], parent)
                parent = key
    grids = {k: hands.frame(joints, k, (-s, 0, 0), 1.18, 0.9) for s, k in SIDES}
    for k, g in grids.items():
        hands.bones(joints, k, g)
    return kit.Hero("roti", joints), grids


def _face(h, head):
    face = boss.Face(head)

    def draw(name, color, layer, **shapes):
        mix = {}
        if "blink" in shapes:
            mix.update({(m, "blink"): shapes["blink"] for m in MOODS if m in shapes})
        for v in ("a", "e", "o"):
            if v in shapes:
                for m in MOODS:
                    # Slightly bias enunciation to match the resting expression.
                    mix[(m, v)] = 0.8 * np.array(shapes[v]) + 0.2 * np.array(shapes[m])
        h.skin(face.part(name, hexc(color), layer, mix=mix, **shapes), ["head"])

    # The two ends of the smile move independently. Keep the corners
    # closed when changing from the smile to a syllable.
    mouth = {
        "rest": (24, 143, 147, 135, 6),
        "cold": (19, 148, 145, 145, 1),
        "scared": (13, 145, 143, 144, 8),
        "shout": (26, 146, 137, 147, 23),
        "sad": (20, 154, 144, 154, 1),
        "a": (21, 146, 138, 143, 19),
        "e": (24, 143, 139, 138, 12),
        "o": (11, 148, 141, 148, 16),
    }

    def lips(shape, teeth=False):
        w, l, m, r, height = shape
        u = np.linspace(-1, 1, 29)
        top = [m + abs(a) ** 2 * ((l if a < 0 else r) - m) for a in u]
        if teeth:
            w *= 0.88
        return ring(
            [(w * a, v + (1.45 if teeth else -1.25)) for a, v in zip(u, top)],
            [
                (
                    w * a,
                    v
                    + (
                        1.45 + max(0, min(5, height - 2)) * (1 - a * a) ** 0.65
                        if teeth
                        else 1.25 + height * (1 - a * a) ** 0.7
                    ),
                )
                for a, v in zip(u, top)
            ],
        )

    for i, (name, col) in enumerate([("mouth", "#240e17"), ("teeth", "#fff6da")]):
        draw(name, col, i + 2, **{k: lips(v, i) for k, v in mouth.items()})
    for s, k in SIDES:

        def almond(margin, tilt, upper, lower, shift, s=s):
            top = []
            bottom = []
            for a in np.linspace(-1, 1, 29):
                t = math.sqrt(max(0, 1 - a * a))
                x = s * (23 + a * (15 + margin))
                z = 94 - a * tilt + shift
                top.append((x, z - t * (upper + margin)))
                bottom.append((x, z + t * (lower + margin * 0.72)))
            return ring(top, bottom)

        eyes = {
            "rest": (6, 6, 12, 0),
            "blink": (4, 0, 0.12, 3),
            "scared": (1, 14, 14, -1),
            "shout": (9, 4, 10, 1),
            "cold": (5, 3, 7, 1),
            "sad": (-4, 7, 11, 0),
        }
        for margin, kind, color, layer in [
            (1.9, "lid", "#210f1b", 1),
            (0, "sclera", "#fff2d6", 2),
        ]:
            draw(
                f"{kind}.{k}",
                color,
                layer,
                **{n: almond(margin, *v) for n, v in eyes.items()},
            )

        def pupil(x, z, r, s=s):
            return kit.oval(X(s * x), Z(z), X(r), X(1.13 * r), 24)

        draw(
            "iris." + k,
            "#26121e",
            3,
            rest=pupil(21.3, 96, 4.6),
            blink=pupil(21.3, 98, 0),
            left=pupil(21.3 + s * 4.5, 96, 4.6),
            right=pupil(21.3 - s * 4.5, 96, 4.6),
            scared=pupil(21.3, 94, 3.8),
            cold=pupil(21.3, 96, 3),
            sad=pupil(21.3, 96, 4),
        )

        def brow(a, b, c, s=s):
            pts = kit.smooth([(4, a), (13, a - 1), (29, b), (38, b + 1), (45, c)], 17)
            return ring(
                [(s * x, z) for x, z in pts],
                [
                    (s * x, z + width)
                    for (x, z), width in zip(
                        pts,
                        np.interp(
                            np.linspace(0, 1, len(pts)),
                            [0, 0.25, 0.5, 0.75, 1],
                            [1, 9, 7, 3, 0.1],
                        ),
                    )
                ],
            )

        draw(
            "brow." + k,
            "#190f19",
            5,
            rest=brow(83, 68, 76),
            cold=brow(88, 76, 80),
            shout=brow(87, 66, 74),
            up=brow(73, 60, 66),
            down=brow(88, 72, 81),
            scared=brow(69, 63, 71),
            sad=brow(65, 76, 83),
        )

        def line(points, w, s=s):
            return kit.stroke([(X(s * x), Z(z)) for x, z in points], X(w))

        draw(
            "crease." + k,
            "#a64c38",
            1,
            rest=line([(17, 110), (30, 111), (39, 101)], 1.5),
        )
        draw(
            "cheek." + k,
            "#b8613d",
            1,
            rest=line([(18, 127), (25, 128), (34, 139)], 1.8),
        )
    return face


def build():
    h, grids = _skeleton()
    mats = {}

    def mat(colour):
        if colour not in mats:
            mats[colour] = kit.toon("Roti" + colour, hexc(colour))
        return mats[colour]

    def add(o, bones, sharp=0.022, width=0.0032, thick=None):
        h.skin(o, bones, sharp, thick or {})
        if width:
            kit.ink_outline(o, width)
        return o

    def piece(name, geo, c, bones=("head",), ink=0.002):
        return add(kit.mesh("Roti." + name, geo, mat(c)), bones, width=ink)

    def ball(name, p, r, c, turn=None, bones=("head",), ink=0.002):
        return piece(name, kit.ball(P(*p), tuple(X(v) for v in r), turn), c, bones, ink)

    def strand(name, pts, c, s=1, bones=("head",), ink=0.002, wide=(1, 0, 0)):
        return piece(name, kit.tube(path(pts, s), wide=wide), c, bones, ink)

    skull = kit.stack(
        slices(
            [
                (184, 9, 929, 956),
                (177, 24, 924, 972),
                (159, 35, 925, 1010),
                (137, 42, 926, 1047),
                (116, 53, 928, 1062),
                (90, 56, 928, 1067),
                (62, 55, 931, 1063),
                (40, 48, 945, 1051),
                (25, 20, 973, 1024),
            ]
        ),
        power=2.65,
    )
    parts = [
        skull,
        kit.stack(
            slices([(232, 32, 974, 1039), (196, 27, 968, 1034), (147, 29, 967, 1033)])
        ),
    ]
    for s, k in SIDES:
        parts.append(
            kit.ball(
                P(s * 56, 1006, 115),
                (X(13), X(17), X(25)),
                Matrix.Rotation(-s * 0.36, 3, "Z"),
            )
        )
    skin = kit.toon("Roti.skin", boss.SKIN, boss.SKIN_D)
    head = kit.blob("Roti.head", parts, skin, voxel=0.0023, soften=4)
    kit.calm_light(head, 27)
    add(head, ["head", "neck", "chest"], 0.013)
    h.face = _face(h, head)
    # A sharp beak in profile, deliberately clear of the projected lip shapes.
    nose = kit.stack(
        slices(
            [
                (135, 1, 883, 886),
                (131, 5, 883, 900),
                (125, 10, 885, 934),
                (118, 12, 890, 943),
                (102, 9, 905, 940),
                (88, 5, 923, 942),
                (84, 2, 930, 943),
            ]
        ),
        power=1.6,
    )
    add(kit.mesh("Roti.nose", nose, skin), ["head"], width=0.0022)
    hair = "#211827"
    strand(
        "goatee",
        [
            (0, 929, 168, 7, 4),
            (0, 925, 180, 13, 9),
            (0, 926, 199, 9, 8),
            (0, 918, 219, 0.6, 0.7),
        ],
        hair,
    )
    piece(
        "cap",
        kit.stack(
            slices(
                [
                    (164, 18, 1022, 1054),
                    (139, 46, 1016, 1086),
                    (96, 58, 979, 1093),
                    (67, 63, 966, 1095),
                    (45, 64, 925, 1093),
                    (12, 57, 935, 1075),
                    (-1, 36, 950, 1045),
                    (-6, 4, 986, 1006),
                ]
            )
        ),
        hair,
    )
    strand(
        "peak",
        [
            (0, 967, 8, 31, 13),
            (0, 943, 21, 30, 17),
            (0, 928, 45, 19, 9),
            (0, 924, 62, 1, 1),
        ],
        hair,
    )
    for s, k in SIDES:
        strand(
            "ear",
            [
                (56, 991, 126, 1, 1),
                (57, 989, 112, 3, 3),
                (61, 990, 103, 2, 2),
                (64, 994, 112, 0.5, 0.5),
            ],
            "#a65135",
            s,
            ink=0,
        )
        strand(
            "sideburn",
            [
                (39, 954, 32, 13, 15),
                (49, 962, 62, 10, 16),
                (55, 970, 99, 5, 10),
                (50, 962, 115, 1, 1),
            ],
            hair,
            s,
        )
        strand(
            "curl",
            [
                (39, 970, 37, 21, 31),
                (61, 989, 49, 26, 38),
                (91, 1022, 44, 24, 32),
                (112, 1042, 24, 16, 23),
                (113, 1051, 1, 8, 13),
                (100, 1049, -9, 4, 7),
                (88, 1042, -1, 0.3, 0.3),
            ],
            hair,
            s,
            wide=(0, 1, 0),
        )
        strand(
            "gloss",
            [
                (77, 980, 42, 0.4, 0.4),
                (99, 1008, 25, 2.2, 2.2),
                (108, 1030, 4, 0.4, 0.4),
            ],
            "#645579",
            s,
            ink=0,
        )
        strand(
            "band",
            [
                (45, 930, 26, 8, 7),
                (65, 957, 43, 9, 5),
                (70, 979, 60, 9, 5),
                (62, 1020, 85, 9, 5),
                (48, 1064, 97, 9, 5),
                (1, 1091, 96, 9, 5),
            ],
            "#59332b",
            s,
            wide=(0, 0, 1),
        )
        turn = Matrix.Rotation(s * 0.24, 3, "Z") @ Matrix.Rotation(-0.42, 3, "X")
        for d, r, col in [
            (0, 28, "#a5541a"),
            (9, 27, "#f9b943"),
            (15, 23, "#391e23"),
            (18, 20, "#265168"),
        ]:
            c = Vector((s * 31, 924, 27)) + turn @ Vector((0, -d, 0))
            ball("lens", c, (r, 8, r), col, turn)
        for dx, dz, r in [(-7, -8, 5), (4, -12, 2)]:
            c = Vector((s * 31, 924, 27)) + turn @ Vector((dx, -25, dz))
            ball("gleam", c, (r, 1.8, r), "#ffe9a8", turn, ink=0)
    ball("bridge", (0, 918, 29), (11, 6, 5), "#d99735")
    _coat(piece, ball, strand)

    def legs(o, bones, *args, **kwargs):
        if o.name.startswith("trousers"):
            o.data.materials[0] = kit.toon(
                "Roti.trousers",
                hexc("#433048"),
                hexc("#251c31"),
                line=0.0009,
                shadow=True,
            )
        return add(o, bones, *args, **kwargs)

    boss._legs(h, legs)
    boss._hands(h, add, grids)
    meshes = [o for o in h.rig.children if o.type == "MESH"]
    kit.clean_light(h.rig.name, meshes, meshes)
    return h


def _coat(piece, ball, strand):
    coat = "#572445"
    brass = "#edaf45"
    vest = "#8f3454"
    torso = ["hips", "spine", "chest"]
    piece(
        "jacket",
        kit.stack(
            slices(
                [
                    (558, 84, 925, 1057),
                    (488, 69, 917, 1051),
                    (419, 62, 915, 1054),
                    (346, 83, 918, 1066),
                    (290, 103, 931, 1073),
                    (258, 109, 950, 1066),
                    (238, 74, 969, 1055),
                    (219, 33, 973, 1045),
                ]
            ),
            power=2.55,
        ),
        coat,
        torso,
        0.004,
    )
    piece(
        "shirt",
        kit.stack(
            slices([(260, 46, 953, 1040), (224, 35, 961, 1039), (196, 27, 961, 1039)])
        ),
        "#fce4c8",
        ["chest", "neck"],
    )
    # Collar and coat tails are open towards the front for seated poses.
    for name, color, rows, bone in [
        (
            "collar",
            "#693155",
            [
                (270, 43, 59, 1003, 0.98),
                (224, 59, 67, 1003, 0.85),
                (177, 79, 79, 1005, 1.04),
                (157, 100, 93, 1007, 1.27),
            ],
            "chest",
        ),
        (
            "tails",
            coat,
            [
                (720, 118, 94, 1031, 1.86),
                (670, 103, 86, 1024, 1.62),
                (582, 88, 76, 1005, 1.33),
                (523, 77, 69, 990, 0.97),
                (468, 62, 60, 985, 0.98),
            ],
            "hips",
        ),
    ]:
        loops = []
        for z, rx, ry, d, opening in kit.smooth(rows, 31):
            pts = []
            for w in (0, -5):
                for a in np.linspace(opening, 2 * math.pi - opening, 51)[
                    :: 1 if not w else -1
                ]:
                    height = z
                    if bone == "hips":
                        height -= (
                            max(0, z - 630)
                            * abs((a - math.pi) / (math.pi - opening))
                            * 0.7
                        )
                    pts.append(
                        P((rx + w) * math.sin(a), d - (ry + w) * math.cos(a), height)
                    )
            loops.append(pts)
        piece(name, kit.rings(loops), color, [bone], 0.0035)
    for s, k in SIDES:
        strand(
            "sleeve",
            [
                (87, 1021, 279, 30, 44),
                (101, 1024, 289, 32, 42),
                (134, 1025, 356, 26, 34),
                (161, 1025, 410, 27, 34),
                (182, 1025, 449, 26, 32),
                (215, 1019, 509, 24, 29),
            ],
            coat,
            s,
            ["arm." + k, "fore." + k],
            0.0035,
        )
        strand(
            "cuff",
            [
                (214, 1019, 508, 24, 27),
                (220, 1018, 519, 24, 27),
                (227, 1017, 530, 23, 26),
            ],
            "#f8e6cc",
            s,
            ["fore." + k],
            0.002,
        )
        strand(
            "lapel",
            [
                (62, 968, 237, 19, 10),
                (68, 949, 273, 22, 10),
                (43, 922, 322, 16, 8),
                (9, 912, 385, 3, 4),
            ],
            "#713159",
            s,
            torso,
        )
        strand(
            "cravat",
            [
                (0, 939, 258, 8, 6),
                (17, 922, 283, 15, 8),
                (11, 917, 321, 11, 6),
                (0, 912, 355, 2, 2),
            ],
            vest,
            s,
            torso,
        )
        strand(
            "tie",
            [(0, 940, 255, 9, 7), (28, 955, 240, 9, 8), (34, 984, 225, 9, 6)],
            vest,
            s,
            ["chest"],
            wide=(0, 0, 1),
        )
        strand(
            "pocket",
            [(41, 926, 457, 5, 4), (58, 941, 451, 6, 6), (68, 961, 440, 4, 4)],
            "#743155",
            s,
            ["spine"],
        )
    ball("brooch", (0, 928, 258), (17, 10, 18), brass, bones=["chest"])
    ball("stone", (0, 919, 258), (10, 6, 11), "#8f2938", bones=["chest"])
    for z in [383, 431, 479]:
        ball("button", (0, 914, z), (7.5, 5, 7.5), brass, bones=torso)
    strand(
        "chain",
        [
            (0, 908, 431, 2, 2),
            (-12, 913, 459, 2, 2),
            (-35, 917, 471, 2, 2),
            (-51, 929, 463, 2, 2),
            (-59, 939, 452, 2, 2),
        ],
        brass,
        bones=torso,
        ink=0.001,
        wide=(0, 1, 0),
    )
