"""Seven, 704–707. blender -b --python scenes/seven_invite.py -- OUT KEY N [frames]"""

import json
import random
import sys
from math import cos, pi, sin
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from four_common import dialogue
from four_kitchen import (
    Stroll,
    V,
    X,
    Zt,
    box,
    children,
    ease,
    egg,
    fx,
    group,
    key,
    kit,
    mat,
    motion,
    phoboman,
    pose,
    primm,
    put,
    render,
    rtv02,
    shot,
    stand,
    tiebi,
    where,
    windman,
)
from s09_common import WALK, span

from heroes import searcher
from sets.home import join

out, k, n, *want = sys.argv[sys.argv.index("--") + 1 :]
Path(out).mkdir(parents=True, exist_ok=True)
n = int(n)
frames = list(span(want, n))
board = root.parent / "out/film7/board"
mind = k == "upwind"
sc = kit.stage(1920, 1080, 24, bg="#000000" if mind else "#536495")
sc.render.resolution_percentage = 50 if want else 100
sc.eevee.taa_render_samples = 4
kit.sun((0.43, 0.67, -1), 2.6)
cam = kit.camera((0, -5, 1), (0, 0, 1))
cam.data.clip_start = 0.018
ink = "#25203b"
warm = "*#ffda8b"
ice = "#dae9ff"
cyan = "*#58d8ff"
rng = random.Random(921)


def rod(a, b, r, c):
    v = V(b) - V(a)
    wide = (0, 1, 0) if abs(v.normalized().y) < 0.88 else (1, 0, 0)
    return kit.mesh(
        "rail", kit.tube([(*a, r, r), (*b, r, r)], n=5, m=8, wide=wide), mat(c)
    )


def lamp(x, y):
    for z, w, h in [
        (0.15, 0.16, 0.3),
        (0.33, 0.102, 0.11),
        (1.32, 0.048, 2.1),
        (2.29, 0.084, 0.085),
    ]:
        box(x, y, z, w, w, h, ink)
    rod((x, y, 2.34), (x + 0.54, y, 2.34), 0.043, ink)
    rod((x + 0.54, y, 2.34), (x + 0.54, y, 2.08), 0.038, ink)
    egg((x + 0.54, y, 1.98), (0.117, 0.117, 0.17), warm)
    egg((x + 0.54, y, 2.109), (0.161, 0.161, 0.06), ink)
    egg((x + 0.54, y, 2.14), (0.14, 0.14, 0.054), ice)


school = k in ("invite", "dinner", "no", "teach")
riverside = k in ("blend", "lamp", "go", "occupied", "flight")
if not mind:
    box(0, 0, -0.055, 40, 30, 0.108, ice, 0)
    for i in range(-7, 8):
        x = i * 2.7
        h = 3.8 + (i * 7 % 5) * 0.49
        box(x, 10, h / 2, 2.69, 2, h, ["#49547e", "#727091", "#5b6289"][i % 3])
        box(x, 10, h, 2.75, 2.18, 0.16, ice)
        for j in range(3):
            for row in range(3):
                box(
                    x + 0.77 * (j - 1),
                    8.97,
                    0.83 + 1.18 * row,
                    0.39,
                    0.04,
                    0.68,
                    warm if (row + j + i) % 3 else ink,
                    0,
                )
    for z in (0.14, 0.78, 0.85, 0.904):
        box(0, 4, z, 28, 0.078, 0.05, ice if z > 0.89 else ink)
    for j in range(-42, 43):
        box(j * 0.28, 4, 0.44, 0.03, 0.046, 0.83, ink, 0)
    if school:
        from six_common import house

        group("school", house, (0.86, 1.3, 0))
        for x in (-2.82, 3.55):
            lamp(x, 1)
    else:
        for x in (-7, -2.14, 4.6):
            lamp(x, 0.25 if riverside else 3.43)
    flakes = fx.Snow((-1, 0.5, 0), (17, 6, 4.4), 790, 0.015, wind=(0.79, 0))
if not (school or riverside or k == "swarm"):
    color = cyan if mind else "#af3433"
    for x in (-1.64, 0, 1.64):
        box(x, 1.36, 1.2, 0.056, 0.09, 2.4, color)
    for z in (0.49, 1.31, 2.34):
        box(0, 1.36, z, 3.31, 0.04, 0.045, color)
    for s in (-1, 1):
        rod((s * 1.65, 1.36, 2.4), (s * 1.65, -0.18, 2.4), 0.036, color)
    box(0, -0.18, 2.4, 3.35, 0.07, 0.07, color)
    if not mind:
        box(0, 0.61, 2.47, 3.49, 1.72, 0.1, ice)
        for s in (-1, 1):
            box(s * 0.81, 1.42, 1.42, 1.55, 0.04, 1.82, "#95bad5")
            for j in range(3):
                box(0.81 * s + 0.15 * j, 1.39, 1.87, 0.034, 0.02, 0.66, "#cfeaff", 0)
    else:
        for x in (-5, 5):
            rod((x, -1, 0.01), (x, 6, 0.01), 0.013, cyan)
        for y in (-1, 2.4):
            box(0, y, 0, 16, 0.014, 0.014, cyan, 0)

ids = {
    "invite": "FR",
    "dinner": "FR",
    "no": "R",
    "teach": "F",
    "blend": "WR",
    "lamp": "WRF",
    "go": "WRF",
    "occupied": "R",
    "flight": "WRF",
    "snow": "W",
    "upwind": "",
    "boot": "M",
    "lid": "R",
    "gust": "WR",
    "swarm": "",
    "defend": "W",
    "gaps": "PR",
}[k]
actors = {
    i: {"W": windman, "F": phoboman, "R": rtv02, "M": tiebi, "P": primm}[i].build()
    for i in ids
}
if "R" in ids:
    r = actors["R"]
    rtv02.crisp(r)
if "F" in ids:
    pho = actors["F"]
if "W" in ids:
    w = actors["W"]
    if not riverside:
        rotor = windman.hold(w)
if k in ("dinner", "teach", "blend", "go", "snow", "gust", "defend"):
    dialogue(
        (pho if school else w).face,
        json.loads((board / (k + ".json")).read_text())["letters"],
        9,
    )
if k == "invite":
    back = Stroll(pho, (-3.78, -0.71, 0), (-0.84, -0.21, 0), 7, 0.75)
if k in ("blend", "flight"):
    gait = rtv02.Gait(r, WALK)
if k == "blend":
    pair = Stroll(w, (-0.87, 2.61, 0), (-0.87, -3, 0), 1, 0.71, go=False)
if k == "lamp":
    approach = Stroll(pho, (3.77, -0.18, 0), (1.97, -0.18, 0), 1, 0.82, go=False)
if k == "flight":
    leave = Stroll(pho, (1.97, -0.18, 0), (1.97, -4, 0), 40, 0.68)
    wind_leave = Stroll(w, (-1, -0.38, 0), (-1, -4, 0), 40, 0.71)
if k == "swarm":
    hunter = searcher.build()
walkers = []
for j, (x, y, end, speed) in enumerate(
    {
        "blend": [(2.64, 1.35, -4, 0.56)],
        "lamp": [(3.21, 1.34, -5, 1.25)],
        "swarm": [
            (-3.5, -3, -1.89, 0.83),
            (3.3, -2.4, 1.98, 0.65),
            (-2.01, -1.73, -3.96, 0.68),
        ],
    }.get(k, [])
):
    child = children.build(j)
    actors["passer" + str(j)] = child
    walkers.append((child, Stroll(child, (x, y, 0), (end, y, 0), 1, speed, go=False)))


def bird_body():
    egg((0, 0, 0.105), (0.171, 0.109, 0.106), "#8592a7")
    egg((-0.117, 0, 0.18), (0.079, 0.075, 0.103), "#394d61")
    egg((-0.15, 0, 0.25), (0.076, 0.073, 0.075), "#586386")
    egg((-0.224, 0, 0.24), (0.052, 0.026, 0.018), "#efa84e")
    egg((0.16, 0, 0.107), (0.13, 0.061, 0.033), "#343754")
    for s in (-1, 1):
        egg((-0.172, s * 0.066, 0.258), (0.014, 0.007, 0.014), "*#ffbe61", 0)
        egg((-0.175, s * 0.072, 0.258), (0.008, 0.004, 0.008), ink, 0)
        rod((-0.04, s * 0.03, 0.005), (0.023, s * 0.03, 0.005), 0.007, "#e98745")


if k in ("lamp", "go", "occupied", "flight"):
    bird = group("pigeon", bird_body)
    wings = []
    for s in (-1, 1):

        def wing(s=s):
            egg((0.065, 0.017 * s, -0.02), (0.139, 0.052, 0.066), "#657697")
            for j in range(4):
                egg(
                    (0.105 + j * 0.022, 0.045 * s, -0.032 + j * 0.013),
                    (0.072, 0.022, 0.021),
                    "#3a4462",
                    0,
                )

        wings.append(group("wing", wing, (-0.046, 0.075 * s, 0.154), parent=bird))
if k in ("teach", "flight"):
    wisps = [
        group("steam", lambda: egg((0, 0, 0), (0.085, 0.061, 0.124), "*#fff6dc", 0))
        for _ in range(8)
    ]


def spider():
    egg((0.009, 0, 0.017), (0.024, 0.014, 0.014), "#161526", 0.00045)
    egg((-0.014, 0, 0.014), (0.011, 0.013, 0.012), "#333042", 0.00045)
    for s in (-1, 1):
        egg((-0.024, 0.005 * s, 0.017), (0.002, 0.002, 0.002), "*#ff7733", 0)


if k in ("boot", "lid", "gust"):
    bug = group("mite", spider)
    legs = []
    for s in (-1, 1):
        for j in (-3, -1, 1, 3):

            def leg(s=s, j=j):
                knee = (j * 0.006, s * 0.022, 0.015)
                rod((0, 0, 0), knee, 0.0022, ink)
                rod(knee, (j * 0.011, s * 0.032, -0.014), 0.0014, ink)

            legs.append(group("leg", leg, (j * 0.003, 0, 0.014), parent=bug))
if k == "gaps":
    import seven_parts
    from mathutils import Matrix

    gusts = fx.Wind(
        [
            [
                (
                    0.28 + 2.25 * t,
                    -0.58 - 0.055 * j,
                    1.53 - 0.08 * j - 0.18 * sin(pi * t) + 1.2 * t * t,
                )
                for t in (q / 32 for q in range(33))
            ]
            for j in range(3)
        ],
        width=0.018,
        speed=1.65,
        long=0.39,
    )

    mites = [seven_parts.spider(0.103 + 0.008 * (i % 2)) for i in range(5)]

# Flecks travel in independently moving sheets, with lanes around the pedestrians.
cloud = []
if k in ("boot", "upwind", "swarm", "defend", "gust"):
    for layer in range(8):
        geo = []
        for _ in range(105):
            x = rng.uniform(-2.2, 9)
            y = rng.uniform(-1.5, 1.22)
            z = rng.uniform(0.016, 0.064)
            if k == "swarm":
                x, y = rng.uniform(-1.59, 1.59), rng.uniform(-1.1, 3.4)
            if k == "boot":
                y = rng.uniform(0.25, 1.2)
            if k == "gust":
                x, y, z = (
                    rng.uniform(-5, -1),
                    rng.uniform(-0.57, 0.29),
                    rng.uniform(0.74, 2.34),
                )
            streak = mind and layer < 4
            if streak:
                z = rng.uniform(0.34, 3.6)
            a = rng.uniform(0.008, 0.024)
            b = 0.14 if streak else a * 1.3
            geo.append(
                (
                    [
                        (x - b, y, z),
                        (x + b, y, z),
                        (x, y - a, z),
                        (x, y + a, z),
                        (x, y, z - a),
                        (x, y, z + a),
                    ],
                    [(i, j, l) for i in (0, 1) for j in (2, 3) for l in (4, 5)],
                )
            )
        cloud.append(
            kit.mesh(
                "current",
                join(geo),
                mat(
                    cyan
                    if streak
                    else "*#ff8627"
                    if mind
                    else "*#ffffff"
                    if k == "gust"
                    else "#100e1a"
                ),
                False,
            )
        )


def walk(actor, path, f, aim=None):
    a, d, x, yaw = path.at(f)
    if aim is None:
        if any(actor is child for child, _ in walkers):
            for side, sign in (("L", 1), ("R", -1)):
                swing = sign * 0.28 * sin(0.20 * f)
                a["arm." + side] = (sign * 0.36, swing, -1)
                a["fore." + side] = (sign * 0.18, swing - 0.24, -1)
        put(actor, f, a, d, x, yaw)
    else:
        pose(actor, f, x, yaw, aim, base=(a, d))
    return x


def scout(f, u):
    at = V((0.68, 0, 0))
    a = dict(r.hang)
    d = V((0, 0, 0))
    yaw = 0
    if school:
        yaw = -0.56
        bend = 0.27 * (ease(u, 0.15, 0.78) if k == "invite" else 1)
        if k == "no":
            bend += 0.12 * sin(pi * u)
        d = V((0, -0.045, -bend * 0.47))
        a.update(motion.planted(r, d))
        a["chest"] = X(bend)
        a["head"] = Zt(-0.45) @ X(bend + 0.12)
    elif k == "blend" or (k == "flight" and f > 40):
        elapsed = f - 1 if k == "blend" else f - 40
        a, d = gait.at(1 + elapsed * 0.7 / 24)
        at.y = (2.61 if k == "blend" else 0) + d.y - gait.at(1)[1].y
        d = V((d.x, 0, d.z))
        a["head"] = Zt(-0.52 * (1 - ease(u, 0.49, 0.95)))
    elif riverside:
        lift = (
            ease(u, 0.03, 0.24)
            if k == "lamp"
            else 1 - ease(f, 21, 40)
            if k == "flight"
            else 1
        )
        a["arm.R"] = (-0.13 - 0.9 * lift, 0.02, -1 + 1.49 * lift)
        a["fore.R"] = (-0.12 - 0.88 * lift, -0.1, -1 + 0.96 * lift)
        a["hand.R"] = (-0.16, -0.16, -1)
    else:
        at.x = 1.04
    put(r, f, a, d, at, yaw)
    speaking = k in ("no", "occupied") and 9 <= f <= 32
    rtv02.scan(
        r,
        f,
        glow=1 + 0.44 * sin(f * 1.1) if speaking else 1,
        spot=sin(0.062 * f),
        point=0.94,
    )
    return at


for f in frames:
    u = (f - 1) / max(1, n - 1)

    def view(eye, target, lens=42, f=f):
        shot(cam, f, eye, target, lens)

    if not mind:
        flakes.at(f, 0.22 if k in ("boot", "lid", "occupied") else 0.68)
    for h, path in walkers:
        walk(h, path, f)
    if "R" in ids:
        loc = scout(f, u)
    if "F" in ids:
        happy = (
            0.78 * ease(u, 0, 0.32) if k == "teach" else 0.58 if k == "flight" else 0.1
        )
        pho.face.set(
            f, happy=happy, surprised=0.43 * (1 - happy), slosh=0.085 * sin(f * 0.23)
        )
    if k == "invite":
        pt = walk(pho, back, f, (0.68, 0, 2.1))
        pan = ease(u, 0, 0.79)
        view((-1.4 + pan, -8.33 + 2.41 * pan, 1.31), (-1.22 + 1.19 * pan, 0, 1.12))
    if k == "dinner":
        point = ease(f, 2, 17) * (1 - ease(f, 36, 65))
        pose(
            pho,
            f,
            (-0.84, -0.21, 0),
            0.88,
            (0.68, 0, 1.91),
            {"R": ((-0.41, -0.67, 1.0), (1, 0.0, 0.41), (0, 0, 1), 0.29, point)},
        )
        view((-0.16, -4.07 + 0.24 * u, 1.43), (-0.07, 0, 1.28), 41)
    if k == "no":
        view((-0.51, -2.16, 1.36), (0.58, -0.16, 1.76), 53)
    if k == "teach":
        pose(
            pho,
            f,
            (-0.84, -0.21, 0),
            0.88,
            (0.68, 0, 1.91),
            tilt=-0.14 * ease(u, 0.12, 0.68),
        )
        view((0.49, -1.92 + 0.19 * u, 1.68), (-0.84, -0.21, 1.13), 48)
    if k == "blend":
        walk(w, pair, f, loc + V((0, 0, 2)))
        view((0, loc.y - 5.74, 1.11), (0, loc.y, 1.13), 39)
    if k in ("lamp", "go", "occupied", "flight"):
        land = ease(u, 0.33, 0.74) if k == "lamp" else 1
        fly = ease(f, 15, 37) if k == "flight" else 0
        rest = (
            ease(u, 0.02, 0.66)
            if k == "occupied"
            else 1 - ease(f, 7, 17)
            if k == "flight"
            else 0
        )
        key(
            bird,
            f,
            location=(
                0.68 + 2.74 * (1 - land) - 3.36 * fly,
                0.06 * (1 - land),
                rtv02.Z(22) + 1.4 * (1 - land) + 1.95 * fly,
            ),
            scale=(1, 1, 1 - 0.23 * rest),
            rotation_euler=(0, 0.06 * rest, 0),
        )
        for s, wing in zip((-1, 1), wings):
            flap = min(1, (1 - land + fly) * 12)
            key(
                wing,
                f,
                rotation_euler=(
                    s * flap * 0.48,
                    flap * (-0.62 + 0.97 * sin(f * 0.89)),
                    s * flap * 0.96,
                ),
            )
        if k == "lamp":
            walk(pho, approach, f, (0.68, 0, 2.28))
            pose(w, f, (-1, -0.38, 0), 0.84, (0.68, 0, 2.28))
            view((0.3, -6.95, 1.17), (0.3, 0, 1.36), 40)
        if k == "go":
            pose(pho, f, (1.97, -0.18, 0), -pi / 2, (0.68, 0, 2.28))
            pose(
                w,
                f,
                (-1, -0.38, 0),
                0.84,
                (0.68, 0, 2.28),
                {
                    "L": (
                        (-0.37, -0.43, 1.36),
                        (1, 0.15, 0.3),
                        (0, 0, 1),
                        0.14,
                        ease(f, 1, 16) * (1 - ease(f, 34, 62)),
                    )
                },
            )
            view((0.34, -6.45, 1.49), (0.34, 0, 1.34), 40)
        if k == "occupied":
            view((0.45, -2.58 + 0.29 * u, 2.25), (0.68, 0, 2.11), 52)
        if k == "flight":
            if f <= 40:
                pose(
                    w, f, (-1, -0.38, 0), 0.84 * (1 - ease(f, 20, 40)), (0.68, 0, 2.28)
                )
                pose(
                    pho,
                    f,
                    (1.97, -0.18, 0),
                    -pi / 2 * (1 - ease(f, 20, 40)),
                    (0.68, -0.1, 2.22),
                )
            else:
                walk(pho, leave, f)
                walk(w, wind_leave, f)
            view((0.34, loc.y - 6.63, 1.26), (0.34, loc.y, 1.38), 40)
    if k in ("teach", "flight"):
        for j, o in enumerate(wisps):
            if k == "teach":
                t = (f / 32 + j / 8) % 1
                p = (-0.8 + 0.14 * sin(t * 5), -0.22, 1.4 + 0.62 * t)
                radius = 0.34 * sin(pi * t)
            else:
                t = max(0, min(1, (f - j * 1.3) / 24))
                p = (
                    1.97 - 1.29 * t,
                    -0.18 * (1 - t),
                    1.41 + 1.03 * t + 0.066 * sin(t * 7 + j),
                )
                radius = (0.51 + 0.7 * t) * sin(pi * t)
            key(o, f, location=p, scale=(max(0.001, radius),) * 3)
    if k in ("snow", "defend", "gust"):
        attack = ease(f, 5, 21)
        yaw = 0.26 + 0.85 * attack if k != "snow" else 0.16
        at = (
            (-1.12, 0, 0)
            if k == "gust"
            else (-0.48, 0, 0)
            if k == "defend"
            else (0, 0, 0)
        )
        aim = (
            (1.04, 0, 2)
            if k == "gust"
            else (2, -1, 0.19)
            if k == "defend"
            else (0.52 + 1.51 * ease(f, 17, 26), -0.64, 1.32 - 0.97 * ease(f, 17, 26))
        )
        a, d = stand(
            w, f, where(at, yaw), aim, 0.06 + 0.16 * attack if k != "snow" else 0.04
        )
        if k == "defend":
            d.z -= 0.12
            a.update(motion.planted(w, d, apart=0.15))
        a = windman.carry(w, a, swing=0)
        if k != "snow":
            a["arm.R"] = (
                -0.51,
                -0.14 - attack,
                -1 + (0.96 if k == "gust" else 0.45) * attack,
            )
            a["fore.R"] = (
                -0.18,
                -1,
                0.37 + 0.22 * attack if k == "gust" else 0.32 - 0.62 * attack,
            )
        key(rotor, f, rotation_euler=(0, f * (0.12 if k == "snow" else 1.65), 0))
        hands = (
            {
                "L": (
                    (0.54, -0.58, 1.3),
                    (0.48, -1, 0.1),
                    (0, 0, 1),
                    0.12,
                    ease(f, 1, 15),
                )
            }
            if k == "snow"
            else {}
        )
        pose(w, f, at, yaw, aim, hands, base=(a, d))
        if k == "snow":
            view((0.85, -3.66 + 0.21 * u, 1.67), (0.03, -0.17, 1.37), 47)
        if k == "gust":
            view((0, -5.95, 1.21), (0, 0, 1.29), 42)
        if k == "defend":
            view((1.24, -5.43, 1.19), (0.03, 0, 0.99), 43)
    if k == "upwind":
        view((1.34 - 2.42 * u, -6.49, 1.24), (0, 0, 1.05), 39)
    if k in ("boot", "lid", "gust"):
        if k == "boot":
            put(actors["M"], f, {}, (0, 0, 0), (0, 0, 0), 0)
            x = 0.316 - 0.267 * u
            z = 0.004 + 0.061 * max(0, 1 - ((x - 0.178) / 0.069) ** 2) ** 0.5
            p = (x, -0.128, z)
            angle = 0
            view((0.245, -0.71, 0.198), (0.23 - 0.102 * u, -0.121, 0.072), 58)
        elif k == "lid":
            x = 0.158 * (1 - ease(u, 0.02, 0.47))
            # Feet land on the metal shoulder lip under the vent.
            p = (1.04 + x, -((0.285**2 - x * x) ** 0.5), 1.925 + 0.001 * sin(0.47 * f))
            angle = 0
            view((1.33, -1.28 + 0.18 * u, 2.19), (1.08, -0.24, 1.979), 61)
        else:
            t = ease(f, 19, 38)
            p = (1.04 + 2.87 * t, -0.28 - 0.14 * t, 1.93 + 0.78 * sin(t * pi))
            angle = 8 * t
        key(
            bug,
            f,
            location=p,
            rotation_euler=(0, angle, 0),
            scale=(1 + 0.63 * t if k == "gust" else 1,) * 3,
        )
        for i, o in enumerate(legs):
            key(
                o,
                f,
                rotation_euler=(
                    0.19 * sin(f * 0.78 + i * pi),
                    0,
                    0.18 * cos(f * 0.78 + i * pi),
                ),
            )
    if k == "swarm":
        searcher.pose(hunter, f, 1.21 * u, 0.47 * ease(u, 0.28, 0.96))
        view((0.61, -9.6 + 0.68 * u, 1.23), (0, -1, 0.95), 41)
    if k == "gaps":
        # The vulnerable opening is the joint under the scout's collar.
        p = actors["P"]
        windup = ease(f, 2, 22)
        sweep = ease(f, 25, 38)
        release = ease(f, 45, 70)
        theta = 0.9 - 0.46 * windup - 0.95 * sweep + 0.97 * release
        grip = (
            0.70 + 0.07 * windup + 0.06 * sweep,
            -0.455 - 0.14 * release,
            1.4 + 0.42 * windup - 0.22 * sweep - 0.10 * release,
        )
        down = V((sin(theta), 0, -cos(theta)))
        M, W = pose(
            p,
            f,
            (0.38, -0.74, 0),
            1.07,
            (1.04, -0.32, 1.77),
            {"L": (V(grip) + down * 0.09, down, (0, 1, 0), 1)},
            size=1.09,
            lean=0.13,
        )
        # Drive the existing blade in the plane just outside the armour.
        hand = M["hand.L"] @ V((0, 0.055, 0))
        forward = W.to_3x3().inverted() @ V((cos(theta), 0, sin(theta)))
        forward.normalize()
        cross = W.to_3x3().inverted() @ V((0, -1, 0))
        cross.normalize()
        rest = p.rest["sword.L"]
        d = rest.to_3x3().col[1]
        normal = V((0, 1, 0))
        flat = d.cross(normal).normalized()
        basis = Matrix((flat, d, flat.cross(d))).transposed()
        orient = Matrix((forward.cross(cross), forward, cross)).transposed()
        turn = orient @ basis.inverted() @ rest.to_3x3()
        want_blade = Matrix.Translation(hand + forward * 0.07) @ turn.to_4x4()
        bone = p.rig.pose.bones["sword.L"]
        bone.matrix_basis = (
            M["chest"] @ p.rest["chest"].inverted() @ rest
        ).inverted() @ want_blade
        for prop in ("location", "rotation_quaternion"):
            bone.keyframe_insert(prop, frame=f)
        gusts.at(f, ease(f, 28, 34) * (1 - ease(f, 49, 60)))
        for i, bug in enumerate(mites):
            dx = (i - 2) * 0.048
            hit = [29, 29, 28, 30, 29][i]
            up = min(f, hit) / hit
            fly = max(0, (f - hit) / 24)
            y = -((0.39**2 - dx**2) ** 0.5) - 0.015
            pos = (
                1.04 + dx + (1.62 + 0.23 * i) * fly**1.45,
                y - (0.32 + 0.17 * (i % 3)) * fly,
                1.52 + 0.22 * up + 0.046 * sin(4 * i) - 1.8 * fly + 2.35 * fly**2,
            )
            key(
                bug,
                f,
                location=pos,
                rotation_euler=(-pi / 2 + fly * (9 + i), fly * 12, dx * 2),
            )
            seven_parts.crawl(bug, f, 0.23 * f + i)
        view(
            (0.68, -2.61 + 0.28 * u, 1.8),
            (0.76 + 0.17 * sweep, -0.24, 1.70 - 0.095 * sweep),
            46,
        )
    for i, o in enumerate(cloud):
        shift = 1 + 0.09 * i
        x, y = 0, 0
        if k == "swarm":
            y = -3.87 * u * shift
        elif k == "gust":
            x = 5.56 * ease(f, 9, 38) * shift
        elif k == "defend":
            x = -2.41 * u + 5.9 * ease(f, 20, n) * shift
        elif mind and i < 4:
            x = (u - 0.94) * 6 * shift
        else:
            x = -3.41 * u * shift
        key(o, f, location=(x, y, 0.008 * sin(f * 0.6 + i)))
if k == "gaps":
    if want:
        for f in frames:
            primm.coat(actors["P"], f, f)
    else:
        primm.coat(actors["P"], 1, n)
if not want:
    draft_review.review(out, k, frames, actors, cam)
render(out, n, [], want)
