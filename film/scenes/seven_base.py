"""Seven. Family portrait, airport and reclamation line.
blender -b --python scenes/seven_base.py -- OUT KEY N [frames]
"""

import random
import sys
from math import atan2, cos, pi, sin, tau
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import bpy
import draft_review
from four_kitchen import V, X, Zt, box, egg, group, key, kit, letters, mat, put
from s09_common import span
from seven_parts import chip, crawl, spider

from heroes import boss, rtv02, searcher
from scene import ease, jumps, render, shot

out, k, count, *want = sys.argv[sys.argv.index("--") + 1 :]
n = int(count)
frames = span(want, n)
Path(out).mkdir(parents=True, exist_ok=True)
stage = kit.stage(
    1920,
    1080,
    24,
    bg={
        "land": "#ffa880",
        "cross": "#494780",
        "home": "#161e43",
        "dust": "#ffa880",
        "return": "#47537c",
    }.get(k, "#151931"),
)
stage.render.resolution_percentage = 50 if want else 100
stage.eevee.taa_render_samples = 4
kit.sun((0.43, 0.57, -1), 2.65)
cam = kit.camera((0, -5, 2), (0, 0, 1))
cam.data.clip_start = 0.008
cam.data.clip_end = 350
actors = {}
rng = random.Random(712)
ink = "#121427"
steel = "#2c3a54"
silver = "#9baec8"
white = "#eef3ff"
red = "*#ff3826"
warm = "*#ffce74"
ice = "*#94eaff"
snow = "#d8e6ff"


def timeline():
    for f in frames:
        yield f, (f - 1) / max(1, n - 1)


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


def patriarch():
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


def portrait():
    lab()
    box(0, -0.25, 0.94, 5, 1.05, 0.21, ink)
    box(0, -0.78, 0.98, 4.9, 0.02, 0.025, red)
    # The inset figures and frame hold perfectly still across the cut.
    box(0, 0.17, 1.326, 0.96, 0.04, 0.55, "*#6ab6ec")
    for j in range(7):
        box((j - 3) * 0.131, 0.13, 1.267, 0.125, 0.02, 0.405, "#476887")
        box((j - 3) * 0.131, 0.108, 1.291, 0.103, 0.02, 0.294, "*#82bddb")
    box(0, 0.08, 1.516, 0.95, 0.03, 0.092, steel)
    letters("branch", "BUDAPEST", 0.32, white, 0.001, slant=0).location = (
        0,
        0.06,
        1.516,
    )
    for sign in (-1, 1):
        for y, w, c in [(-0.185, 0.052, "#ab5927"), (-0.22, 0.016, "#ffc252")]:
            box(0.46 * sign, y, 1.326, w, 0.035, 0.568, c, 0.001)
            box(0, y, 1.326 + 0.257 * sign, 0.92, 0.035, w, c, 0.001)
    son = boss.build()
    put(son, 1, boss.stand(son), (0, 0, 0), (-0.141, -0.066, 0.293), 0.09, 0.59)
    dad = patriarch()
    put(dad, 1, boss.stand(dad), (0, 0, 0), (0.141, -0.04, 0.262), -0.09, 0.61)
    if k == "father":
        live = patriarch()
        box(0.87, 0.88, 1.01, 0.86, 0.19, 1.92, ink)
        box(0.87, 0.77, 1.01, 0.79, 0.08, 1.84, "#481a2b")
        for sign in (-1, 1):
            box(0.87 + sign * 0.386, 0.72, 1.01, 0.013, 0.015, 1.8, "#bc7835")
    for f, t in timeline():
        u = ease(t, 0, 1)
        if k == "son":
            shot(
                cam,
                f,
                (-0.01 - 0.1 * u, -2.04 + 0.48 * u, 1.39),
                (-0.09 * u, -0.1, 1.34 + 0.021 * u),
                49,
            )
        else:
            turn = ease(t, 0.15, 0.61)
            a = boss.stand(live)
            a["head"] = Zt(-0.36 + 0.39 * turn) @ X(0.16 - 0.19 * turn)
            put(live, f, a, (0, 0, 0), (0.87, 0.40, -1.285), -0.08, 1.56)
            live.face.set(
                f, cold=1, blink=max(0, 1 - abs(f - 29) / 3), down=0.71 * (1 - turn)
            )
            shot(
                cam,
                f,
                (0.42 + 0.20 * u, -2.96 + 0.78 * u, 1.54),
                (0.41 + 0.18 * u, 0.02, 1.398 + 0.062 * u),
                49,
            )


def jet(flying):
    # Cargo floor runs along +Y. Leave the entire aft bulkhead open for the ramp.
    hull = lathe(
        [
            (0, 2.03),
            (0.13, 2.07),
            (10.7, 2.07),
            (12.8, 1.89),
            (14.6, 1.29),
            (15.3, 0.77),
            (15.65, 0.1),
        ],
        white,
        "y",
    )
    hull.location.z = 2.28
    if not flying:
        # Recessed cargo tunnel in place of the rear cap.
        import bmesh

        bm = bmesh.new()
        bm.from_mesh(hull.data)
        bmesh.ops.delete(
            bm,
            geom=[p for p in bm.faces if all(abs(v.co.y) < 0.001 for v in p.verts)],
            context="FACES",
        )
        bm.to_mesh(hull.data)
        bm.free()
        for s in (-1, 1):
            box(s * 1.72, 2, 1.88, 0.16, 4, 3.22, steel)
            for i in range(6):
                box(s * 1.615, i * 0.72, 1.88, 0.065, 0.09, 2.71, warm)
        box(0, 2, 0.316, 3.3, 4, 0.09, steel)
        box(0, 4, 1.95, 3.36, 0.1, 3.4, ink)
        box(0, 1.92, 3.49, 3.38, 4, 0.21, steel)
        for i in range(12):
            box(0, i * 0.32, 0.365, 3.09, 0.025, 0.008, silver, 0)
    else:
        egg((0, -0.01, 2.28), (2.035, 0.49, 2.035), white)
    kit.slab(
        "vertical stabilizer",
        [(-1, 4), (1, 4), (1, 7.88), (-0.35, 7.88)],
        (-0.09, 0.09),
        mat(white),
        0,
    ).rotation_euler.z = pi / 2
    box(0, 0.25, 6.99, 6.15, 1.29, 0.17, white)
    box(0, 0.25, 7.1, 6.16, 0.192, 0.052, "#c92a32")
    for s in (-1, 1):
        kit.mesh(
            "wing",
            kit.rings(
                [
                    [
                        (s * x, y + j, z + l)
                        for j, l in [(-w, -0.11), (w, -0.11), (w, 0.11), (-w, 0.11)]
                    ]
                    for x, y, z, w in [
                        (1.4, 7.39, 3.44, 2.23),
                        (10.86, 3.77, 3.19, 0.67),
                    ]
                ]
            ),
            mat(white),
            False,
        )
        egg((s * 10.86, 3.77, 3.26), (0.106, 0.13, 0.11), red if s == 1 else ice)
        for x, y in [(4, 6.84), (7.7, 5.51)]:
            box(s * x, y, 2.83, 0.21, 1.1, 1.15, silver)
            o = lathe(
                [(-1.22, 0.38), (-0.49, 0.74), (1, 0.81), (1.2, 0.73)], white, "y"
            )
            o.location = (s * x, y, 2.03)
            for j in (-1, 1):
                o = lathe([(0, 0.58), (0.037, 0.58)], ink, "y")
                o.location = (s * x, y + (-0.96 if j < 0 else 1.21), 2.03)
            o = lathe([(0, 0.82), (0.16, 0.82)], "#b83839", "y")
            o.location = (s * x, y + 0.82, 2.03)
        for i in range(8):
            egg((s * 2.013, 3.1 + i * 0.94, 2.72), (0.09, 0.148, 0.176), steel, 0)
        egg((s * 0.78, 14.06, 2.994), (0.67, 0.924, 0.323), ink)
        if not flying:
            for y in (3.3, 4.4, 12.34):
                x = s * (2.03 if y < 10 else 0.73)
                box(x, y, 0.88, 0.17, 0.22, 1.16, silver)
                o = lathe(
                    [(-0.24, 0.43), (-0.17, 0.49), (0.17, 0.49), (0.24, 0.43)], ink, "y"
                )
                o.location = (x, y, 0.49)
                o.rotation_euler.z = pi / 2
                egg((x + s * 0.248, y, 0.49), (0.03, 0.24, 0.24), silver)


def flight():
    east = k == "cross"
    sign = 1 if east else -1
    aircraft = group("freighter", lambda: jet(True))
    box(0, 0, -9, 220, 220, 0.1, "#243966", 0)
    for i in range(240):
        box(
            rng.uniform(-85, 30),
            rng.uniform(-65, 65),
            -8.91,
            0.23,
            rng.uniform(1, 8),
            0.02,
            rng.choice(["*#466e9f", "*#324d85", "*#b4d7ff"]),
            0,
        )
    for i in range(56):
        egg(
            (sign * rng.uniform(-65, -14), rng.uniform(-58, 58), rng.uniform(-7, -3)),
            (5.5, 9, 1.7),
            "#747fa2" if east else "#3f5277",
            0,
        )
    egg((-61 * sign, -26 * sign, 10), (4.1,) * 3, "*#fff4cd", 0)
    for i in range(95):
        egg(
            (-69 * sign, rng.uniform(-85, 85), rng.uniform(1, 20)),
            (0.071,) * 3,
            white,
            0,
        )
    for f, t in timeline():
        y = -8 + 16 * t
        key(
            aircraft,
            f,
            location=(0, y, 0.27 * sin(pi * t)),
            rotation_euler=(0.06 * t, 0.13 * sin(tau * t), 0),
        )
        shot(
            cam,
            f,
            (sign * (31 - 4 * t), y + 22 - 8 * t, 6.4 - 3 * t),
            (0, y + 6.6, 2.85),
            39,
        )


def runway():
    box(0, 0, -0.061, 145, 145, 0.12, snow, 0)
    for i in range(-10, 11):
        box(i * 4, 4, 0.001, 0.11, 39, 0.002, "#99a1bf", 0)
        box(i * 4, 16, 1.48, 3.985, 2, 2.96, steel)
        box(i * 4, 14.95, 1.67, 3.84, 0.045, 1.24, "*#fdb174")
        for s in (-1, 1):
            box(i * 4 + s, 14.87, 1.67, 0.077, 0.1, 1.31, ink)
        box(i * 4, 16, 3, 4, 2.34, 0.16, snow)
        box(i * 4, 8, 0.13, 0.19, 0.19, 0.28, warm)
    for i in range(18):
        x, y = -19, rng.uniform(-28, 23)
        h = rng.uniform(3, 8)
        box(x, y, h * 0.5, 4, 2, h, "#676893")
        box(x, y, h, 4.1, 2.12, 0.15, snow)
        for z in range(1, int(h)):
            box(x + 2.01, y, z, 0.04, 1.36, 0.42, warm if z % 3 else ink)
    egg((-23, -3, 9), (2.15,) * 3, "*#fff59b", 0)


def ramp():
    box(0, -1.809, -0.054, 3.34, 3.62, 0.108, steel)
    for j in range(17):
        box(0, -0.11 - j * 0.208, 0.002, 3.22, 0.058, 0.004, silver, 0)
    for s in (-1, 1):
        box(1.63 * s, -1.809, 0.033, 0.074, 3.62, 0.066, "#ffb537")
        for j in range(8):
            box(1.63 * s, -0.22 - j * 0.42, 0.067, 0.076, 0.175, 0.005, ink, 0)


def footholds(h, f, d, origin, direction):
    feet = searcher.pose(h, f, d)

    def height(y):
        return min(0.36, max(0, 0.36 + 0.1 * (origin + direction * y)))

    body = h.body.location.copy()
    body.z += height(body.y)
    key(h.body, f, location=body)
    for (s, j, offset, a, b, toe), point in zip(h.legs, feet):
        p = V(point)
        p.z += height(p.y)
        hip = body + offset
        v, w = kit.reach(hip, p, 0.45, 0.71, (s, j, 1.45))
        assert (hip + v + w - p).length < 0.001
        for link, start, delta in [(a, hip, v), (b, hip + v, w)]:
            key(
                link,
                f,
                location=start,
                rotation_quaternion=delta.to_track_quat("Z", "Y"),
            )
        key(toe, f, location=p)


def airport():
    land = k == "land"
    if land:
        runway()
    else:
        lab(19)
        for i in range(-7, 8):
            box(i * 2, 0, 0.002, 0.023, 29, 0.003, "#829cbc", 0)
            box(i * 2, 16, 4, 0.06, 0.15, 8, ice)
    plane = group("cargo", lambda: jet(False))
    door = group("ramp", ramp, (0, 0, 0.36), parent=plane)
    h = searcher.build()
    h.root.parent = plane
    origin = 0.99 if land else -5.69
    h.root.location.y = origin
    h.root.rotation_euler.z = 0 if land else pi
    for f, t in timeline():
        high = (1 - ease(t, 0, 0.114)) if land else 0
        key(
            plane,
            f,
            location=(0, -6 * (1 - ease(t, 0, 0.206)) if land else 0, 1.22 * high),
        )
        closed = 1 - ease(t, 0.172, 0.39) if land else 0
        key(
            door,
            f,
            rotation_euler=(atan2(0.36, 3.6) * (1 - closed) - closed * pi / 2, 0, 0),
        )
        d = 6.68 * max(0, (t - 0.39) / 0.61) if land else 6.68 * t
        footholds(h, f, d, origin, 1 if land else -1)
        y = origin + (-d if land else d)
        if land and t < 0.178:
            shot(cam, f, (13, 2, 0.77), (0, 3.4, 1.98), 32)
        elif land:
            push = ease(t, 0.23, 0.89)
            shot(
                cam,
                f,
                (5.2 - 2.25 * push, -10.9 + 0.5 * push, 2.13 - 0.79 * push),
                (0, min(-0.61, y), 1.69 - 1.12 * push),
                35 + 10 * push,
            )
        else:
            shot(
                cam,
                f,
                (5 - 2.35 * t, y - 6.2, 2.01 + 0.36 * t),
                (0, y + 1.55, 1.26),
                35 + 9 * t,
            )


def rolling():
    lathe(
        [(-0.136, 0.308), (-0.116, 0.351), (0.116, 0.351), (0.136, 0.308)], ink, "y", 64
    )
    for i in range(54):
        for s in (-1, 1):
            b = box(0, 0, 0, 0.034, 0.1, 0.016, "#282638", 0)
            a = tau * i / 54 + 0.016 * s
            b.location = (0.358 * sin(a), s * 0.055, 0.358 * cos(a))
            b.rotation_euler = (0, a, 0.13 * s)
    for y, r, c in [
        (-0.137, 0.246, silver),
        (-0.142, 0.177, steel),
        (-0.147, 0.074, silver),
    ]:
        lathe([(y - 0.004, r), (y, r)], c, "y")
    for j in range(6):
        a = j * tau / 6
        egg((0.124 * sin(a), -0.151, 0.124 * cos(a)), (0.02, 0.012, 0.02), white, 0)


def discharge():
    runway()
    h = searcher.build()
    group("van wheel", rolling, (2.21, -1.51, 0.366))
    box(2.53, -1.24, 0.947, 1.85, 0.88, 0.422, "#d64636")
    box(2.53, -1.692, 0.875, 1.84, 0.04, 0.063, white)
    # One deforming mesh for all grains. A wave spills over the lip and
    # accelerates towards the tread, where the following macro begins.
    seeds = [
        (rng.random() * 0.61, rng.uniform(-1, 1), rng.random()) for _ in range(800)
    ]
    geo = (
        [(0, 0, 0)] * (len(seeds) * 4),
        [
            (i + a, i + b, i + c)
            for i in range(0, len(seeds) * 4, 4)
            for a, b, c in [(0, 2, 1), (1, 2, 3), (0, 1, 3), (0, 3, 2)]
        ],
    )
    grains = kit.mesh("swarm", geo, mat("#100f1c"), False)
    grains.shape_key_add(name="base")
    for f, t in timeline():
        searcher.pose(h, f, opening=ease(t, 0, 0.26), neutral=True)
        shape = grains.shape_key_add(name=str(f), from_mix=False)
        for i, (lag, s, hgt) in enumerate(seeds):
            a = max(0, (t - 0.115 - lag) * 1.58)
            fly = min(1, a / 0.54)
            x = 1.19 * fly + min(0.98, 2.6 * max(0, a - 0.54))
            y = -0.69 * x + 0.22 * s
            z = (
                0.79 + 0.41 * fly + 0.38 * hgt * fly - (1.2 + 0.38 * hgt) * fly**2
                if fly < 1
                else 0.018 + 0.043 * hgt
            )
            r = 0.012 + 0.015 * hgt
            for j, (dx, dy, dz) in enumerate(
                [(-1, 0, -0.5), (1, 0, -0.5), (0, 1, 0.6), (0, -1, 0.6)]
            ):
                shape.data[i * 4 + j].co = (x + dx * r, y + dy * r, z + dz * r)
        for delta in [-1, 0, 1]:
            key(shape, f + delta, value=float(delta == 0))
        u = ease(t, 0.25, 1)
        shot(
            cam,
            f,
            (-1.54 + 2.76 * u, -4.65 + 0.54 * u, 2.45 - 1.66 * u),
            (0.08 + 1.39 * u, -0.56 * u, 0.66 - 0.35 * u),
            51,
        )


def macro():
    box(0, 0, -0.021, 5, 5, 0.04, snow, 0)
    wheel = group("rolling tyre", rolling)
    insect = spider(0.051)
    insect.parent = wheel
    for i in range(85):
        a = rng.uniform(2.84, 4.14)
        o = egg(
            (0.368 * sin(a), rng.uniform(-0.11, 0.07), 0.368 * cos(a)),
            (0.003, 0.004, 0.004),
            ink,
            0,
        )
        o.parent = wheel
    for f, t in timeline():
        spin = 0.91 * ease(t, 0.41, 1)
        a = 3.55 + 0.55 * ease(t, 0, 0.66)
        key(wheel, f, location=(0.366 * spin, 0, 0.366), rotation_euler=(0, spin, 0))
        key(
            insect,
            f,
            location=(0.367 * sin(a), -0.07, 0.367 * cos(a)),
            rotation_euler=(0, a, pi / 2),
        )
        crawl(insect, f, t * 7)
        focus = V(
            (0.366 * spin + 0.376 * sin(a + spin), -0.07, 0.366 + 0.376 * cos(a + spin))
        )
        dist = 0.61 - 0.424 * ease(t, 0, 0.61) + 0.14 * ease(t, 0.79, 1)
        shot(cam, f, focus + V((-dist, -0.64 * dist, 0.05 * dist)), focus, 49)


def recover():
    box(0, 0, -0.055, 29, 25, 0.1, snow)
    for i in range(-5, 6):
        box(i * 0.38, 1.94, 0.39, 0.324, 0.56, 0.091, "#9b4936")
        box(i * 0.38, 1.94, 0.448, 0.33, 0.56, 0.033, snow)
        box(i * 0.38, 2.24, 0.71, 0.324, 0.082, 0.39, "#9b4936")
        box(i * 0.38, 2.24, 0.928, 0.335, 0.12, 0.044, snow)
        box(i * 0.67, 4, 1.63, 0.66, 0.29, 3.26, steel)
        for z in (0.61, 1.55, 2.49):
            box(i * 0.67, 3.84, z, 0.36, 0.025, 0.5, warm if i % 3 else ink)
    for s in (-1, 1):
        box(s * 1.35, 1.94, 0.22, 0.07, 0.45, 0.44, ink)
    h = searcher.build()
    item = chip()
    carriers = [spider(0.09) for _ in range(4)]
    for f, t in timeline():
        u = ease(t, 0, 0.53)
        searcher.pose(h, f, opening=1 - ease(t, 0.73, 0.975), neutral=True)
        y = -0.54 * (1 - u)
        floor = 0.81 + 0.052 * (1 - ease(t, 0.38, 0.53))
        z = floor + 0.033 * (1 - ease(t, 0.525, 0.59))
        key(item, f, location=(0, y, z))
        for i, bot in enumerate(carriers):
            s = (-1, 1)[i % 2]
            release = ease(t, 0.46, 0.59)
            depth = ease(t, 0.58, 0.735)
            key(
                bot,
                f,
                location=(
                    s * (0.064 + 0.101 * release),
                    y + (0.055 if i < 2 else -0.055),
                    floor - 0.075 * depth,
                ),
                rotation_euler=(0, 0, pi + s * 1.39 * release),
            )
            crawl(bot, f, t * 6)
        pull = ease(t, 0.54, 1)
        shot(
            cam,
            f,
            (0.38 + 0.44 * pull, y - 0.79 - 1.48 * pull, 1.71 + 0.28 * pull),
            (0, y, 0.865 - 0.111 * pull),
            65 - 13 * pull,
        )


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

        def pair():
            for j in range(-6, 7):
                box(0.74 + j * 0.82, 0, 0, 0.53, 0.022, 0.025, ice, 0)

        bulb = group("inspection lights", pair)
        for f, t in timeline():
            key(
                bulb,
                f,
                location=(
                    0,
                    0.812 + i * 0.864,
                    0.96
                    + 0.062
                    * ease(t if k == "more" else 0, 0.02 + i * 0.032, 0.06 + i * 0.032),
                ),
            )


def capsule():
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
        disc(0, 0, 0, 0.162, 0.013, silver)

    return group("bell jar", cover)


def furnace():
    # Keep the heat currents moving through all five cuts.
    offset = {"bin": 0, "defect": 72, "know": 144, "glass": 192, "more": 288}[k]
    box(0, 0, 0.416, 0.707, 0.65, 0.828, ink)
    for sign in (-1, 1):
        box(0.312 * sign, 0, 0.902, 0.078, 0.658, 0.17, steel)
        box(0, 0.29 * sign, 0.902, 0.57, 0.084, 0.17, steel)
        # Refractory brick, dark at the lip and incandescent below.
        for j in range(7):
            a = (j - 3) * 0.076
            box(0.265 * sign, a, 0.918, 0.022, 0.074, 0.101, "#973721", 0.001)
            box(a, 0.239 * sign, 0.918, 0.074, 0.021, 0.101, "#be4721", 0.001)
        box(0.254 * sign, 0, 0.894, 0.01, 0.46, 0.046, "*#ff5a14", 0)
        box(0, 0.228 * sign, 0.894, 0.51, 0.01, 0.046, "*#ffa31d", 0)
        for side in (-1, 1):
            disc(0.314 * sign, 0.286 * side, 0.986, 0.013, 0.006, silver)
        box(0.31 * sign, 0, 0.99, 0.055, 0.506, 0.009, "#ffb014", 0.001)
        for j in range(-3, 4):
            # Diagonal black stripes painted on the metal guard.
            points = [
                (sign * 0.31 + dx, j * 0.068 + dy + dx * 0.69, 0.995)
                for dx, dy in (
                    (-0.027, -0.017),
                    (0.027, -0.017),
                    (0.027, 0.017),
                    (-0.027, 0.017),
                )
            ]
            kit.mesh("hazard paint", (points, [(0, 1, 2, 3)]), mat(ink), False)

    metal = bpy.data.materials.new("molten metal")
    metal.use_nodes = True
    nodes = metal.node_tree.nodes
    link = metal.node_tree.links.new
    nodes.clear()
    texture = nodes.new("ShaderNodeTexNoise")
    texture.noise_dimensions = "4D"
    texture.inputs["Scale"].default_value = 4.7
    texture.inputs["Detail"].default_value = 3.8
    texture.inputs["Roughness"].default_value = 0.53
    texture.inputs["Distortion"].default_value = 0.68
    link(nodes.new("ShaderNodeTexCoord").outputs["Generated"], texture.inputs["Vector"])
    for f, t in timeline():
        phase = texture.inputs["W"]
        phase.default_value = (offset + f) * 0.0065
        phase.keyframe_insert("default_value", frame=f)
    ramp = nodes.new("ShaderNodeValToRGB")
    stops = ramp.color_ramp.elements
    stops.remove(stops[1])
    for i, (pos, colour) in enumerate(
        (
            (0.28, "#351427"),
            (0.39, "#772024"),
            (0.406, "#d6300b"),
            (0.46, "#ff5a08"),
            (0.52, "#ff9f10"),
            (0.546, "#fff892"),
            (0.56, "#ffd934"),
            (0.65, "#ff6d0f"),
            (0.72, "#85131a"),
        )
    ):
        stop = stops.new(pos) if i else stops[0]
        stop.position = pos
        stop.color = (*kit.hexc(colour), 1)
    link(texture.outputs["Fac"], ramp.inputs["Fac"])
    glow = nodes.new("ShaderNodeEmission")
    link(ramp.outputs["Color"], glow.inputs["Color"])
    link(glow.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
    kit.box("melt", (-0.254, 0.254), (-0.233, 0.233), (0.84, 0.88), metal, 0)

    for j in range(32):
        spark = egg((0, 0, 0), (0.002, 0.002, 0.006), warm if j % 2 else red, 0)
        x, y = rng.uniform(-0.219, 0.219), rng.uniform(-0.185, 0.185)
        phase, speed, height = (
            rng.random(),
            rng.uniform(0.8, 1.6),
            rng.uniform(0.06, 0.226),
        )
        for f, t in timeline():
            p = (phase + speed * (offset + f) / 24) % 1
            key(
                spark,
                f,
                location=(x + 0.019 * sin(tau * p), y, 0.877 + height * p * (2 - p)),
                scale=(1 - p**2,) * 3,
            )


def reclaim():
    lab(16)
    furnace()
    after = k in ("glass", "more")
    if after:
        banks()
    jar = capsule()
    item = chip()

    def gantry():
        disc(0, 0, 0.201, 0.078, 0.084, steel)
        disc(0, 0, 0.218, 0.08, 0.019, red)
        disc(0, 0, 0.28, 0.036, 0.68, silver)
        box(0, 0, 0.192, 0.278, 0.074, 0.042, silver)

    arm = group("servo", gantry)
    jaws = []
    for s in (-1, 1):

        def finger(s=s):
            box(s * 0.037, 0, 0.088, 0.034, 0.054, 0.178, silver, 0.002)
            box(s * 0.019, 0, 0.015, 0.038, 0.04, 0.055, ink, 0.001)
            box(s * 0.037, 0, 0.134, 0.037, 0.056, 0.021, steel, 0.001)
            egg((s * 0.037, -0.031, 0.164), (0.023, 0.011, 0.023), steel, 0.001)

        jaws.append(group("claw", finger, parent=arm))
    if k == "defect":
        h = actors["R"] = rtv02.build()
        rtv02.crisp(h)
    for f, t in timeline():
        glass = t if k == "glass" else float(k == "more")
        x = 0.74 * ease(glass, 0.099, 0.462)
        # Grip the chip by its side pins. Both tips clear the bell before it descends.
        z = (
            1.094
            + 0.398 * (1 - ease(t, 0, 0.41) if k == "bin" else 0)
            + 0.325 * ease(glass, 0, 0.15)
            - 0.279 * ease(glass, 0.46, 0.622)
        )
        release = ease(glass, 0.627, 0.689)
        lift = 0.775 * ease(glass, 0.69, 0.83)
        key(item, f, location=(x, 0.011, z), rotation_euler=(pi / 2, 0, 0))
        key(arm, f, location=(x - 0.68 * ease(glass, 0.742, 0.836), 0, z + lift))
        for s, jaw in zip((-1, 1), jaws):
            key(jaw, f, location=(s * (0.08 + 0.046 * release), 0, 0))
        key(jar, f, location=(0.74, 0, 1.04 + 1.85 * (1 - ease(glass, 0.83, 0.988))))
        if k == "bin":
            shot(
                cam,
                f,
                (0.32 - 0.12 * t, -1.23, 0.295 + z + 0.54 * t),
                (0, 0, z - 0.058),
                46 + 11 * t,
            )
        elif k == "defect":
            a = dict(h.hang)
            a["head"] = Zt(0.40 + 0.49 * ease(t, 0.04, 0.42)) @ X(
                0.46 - 0.42 * ease(t, 0, 0.47) + 0.087 * sin(tau * t)
            )
            put(h, f, a, (0, 0, 0), (-0.873, 0.59, 0), 0.43)
            rtv02.scan(h, f, glow=1, spot=sin(0.11 * f), point=0.94)
            shot(cam, f, (1.39, -2.59 + 0.24 * t, 1.51), (-0.426, 0.125, 1.54), 45)
        elif k == "know":
            shot(
                cam,
                f,
                (-0.088 + 0.133 * t, -0.595 + 0.142 * t, 1.382),
                (0, 0, 1.065),
                54,
            )
        elif k == "glass":
            shot(
                cam, f, (x + 0.266, -1.32 - 0.13 * t, z + 0.235), (x, 0, z + 0.079), 50
            )
        else:
            u = ease(t, 0, 0.92)
            shot(
                cam,
                f,
                (0.74 + 0.33 * u, -0.86 - 1.45 * u, 1.34 + 0.87 * u),
                (0.74, 0.03 + 0.91 * u, 1.204 + 0.136 * u),
                45 - 11 * u,
            )


if k in ("son", "father"):
    portrait()
elif k in ("cross", "home"):
    flight()
elif k in ("land", "plane"):
    airport()
elif k == "dust":
    discharge()
elif k == "tyre":
    macro()
elif k == "return":
    recover()
elif k in ("bin", "defect", "know", "glass", "more"):
    reclaim()
else:
    raise ValueError(k)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, k, frames, actors, cam)
render(out, n, [], want)
