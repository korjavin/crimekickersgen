"""Part Eight opening, 24 fps. Blender -- DIR hands|flash|... [half] [frames].
Each cut starts at frame 1. Audio follows the matching eight_open.beats key.
The safe stands at the origin. Slim aims down +X. The street is to the right.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s07_people import X, Zt, where
from s09_common import RUN, Stroll, parse, put, span

import hands
import kit
import motion
import things
from heroes import eight_thieves as thieves
from heroes import rtv02
from scene import ease, jumps, key, render, shot
from scenes.eight_master import master
from sets import eight_shop
from sets.eight_lab import ball, box, mesh
from sets.home import group

lengths = {
    "breakin": 72,
    "hands": 40,
    "flash": 16,
    "find": 65,
    "glasses": 60,
    "door": 56,
    "boss": 51,
    "duck": 39,
    "hit": 18,
    "tiny": 63,
    "scoop": 36,
    "pocket": 29,
    "run": 35,
}
out, k, half, want = parse(sys.argv, lengths)
stop = lengths[k]
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#182339")
sc.render.resolution_percentage = 50 if half else 100
sc.eevee.taa_render_samples = 4
kit.sun((0.45, 0.62, -0.76), 3)
cam = kit.camera((0, -4, 1), (0, 0, 1))
cam.data.clip_start = 0.005
sc.render.dither_intensity = 0
eight_shop.build()
door, latch = eight_shop.street_door()
door.rotation_euler.z = -1.63
latch.location = (2.65, -1.62, 0.066)
audio = root.parent / "out/film8/v4/en"


def speech(name):
    path = audio / (name + ".json")
    if not path.exists():
        path = root.parent / "out/film8/board" / (name + ".json")
    return json.loads(path.read_text())["letters"] if path.exists() else []


voice = speech(k)

gold = "#f4ae3f"
dark = "#392334"
brass = "#a35728"
glow = "*#bfffff"
teal = "#118593"


def vault():
    box(0, 0.026, 0.7, 1, 0.728, 1.4, brass, 0.012)
    box(0, -0.335, 0.7, 0.98, 0.061, 1.38, gold, 0.013)
    box(0, -0.363, 0.7, 0.87, 0.027, 1.26, dark)
    box(0, -0.377, 0.7, 0.82, 0.025, 1.21, "#be722d")
    for s in (-1, 1):
        for j in range(7):
            ball(
                (s * 0.449, -0.365, 0.143 + 0.185 * j), (0.018, 0.012, 0.018), "#ffdf84"
            )
        box(0.429, -0.4, 0.7 + s * 0.4, 0.116, 0.078, 0.152, brass, 0.008)
        for j in range(5):
            ball(
                ((j - 2) * 0.167, -0.366, 0.7 + s * 0.646),
                (0.018, 0.012, 0.018),
                "#ffdf84",
            )
    for i, c in enumerate([dark, gold, brass]):
        r = 0.246 - i * 0.026
        ball((-0.058, -0.388 - i * 0.009, 0.75), (r, 0.026, r), c)
    mesh(rtv02.torus((-0.058, -0.468, 0.75), 0.18, 0.023, (0, 1, 0)), gold, 0.005)
    for i in range(5):
        a = i * math.tau / 5
        end = V((math.sin(a) * 0.177, 0, math.cos(a) * 0.177))
        center = V((-0.058, -0.468, 0.75))
        mesh(
            kit.tube(
                [(*center, 0.014, 0.014), (*(center + end), 0.014, 0.014)],
                wide=(0, 1, 0),
            ),
            gold,
            0.003,
        )
    ball((-0.058, -0.45, 0.75), (0.07, 0.057, 0.07), "#ffda71", 0.004)
    box(0.293, -0.42, 0.755, 0.062, 0.047, 0.245, gold, 0.008)


def emitter():
    box(0, 0, 0, 0.033, 0.036, 0.16, dark, 0.004)
    ball((0, -0.059, 0.118), (0.076, 0.147, 0.072), teal, 0.004)
    for y, r, c in [
        (0.063, 0.038, gold),
        (-0.167, 0.073, brass),
        (-0.181, 0.065, gold),
        (-0.225, 0.05, teal),
        (-0.253, 0.06, gold),
        (-0.258, 0.042, glow),
    ]:
        ball((0, y, 0.118), (r, 0.016 if c != teal else 0.068, r), c, 0.002)
    for s in (-1, 1):
        for d in (-1, 1):
            for a in (-1, 1):
                mesh(
                    kit.tube(
                        [
                            (
                                s * 0.076,
                                -0.059 + d * 0.052,
                                0.118 + a * 0.022,
                                0.006,
                                0.006,
                            ),
                            (s * 0.08, -0.059 + d * 0.019, 0.118, 0.006, 0.006),
                        ]
                    ),
                    "*#ffdf71",
                )
    for i in range(3):
        mesh(rtv02.torus((0, -0.193 - 0.021 * i, 0.118), 0.051, 0.004, (0, 1, 0)), glow)


def bolt():
    for radius, c in [(0.021, "*#02e7ff"), (0.009, glow)]:
        mesh(
            kit.stack(
                [(0, 0, radius, -radius, radius), (1, 0, radius, -radius, radius)],
                n=4,
                power=2,
            ),
            c,
        )


vault_obj = group("vault", vault)
big = thieves.build("big")
slim = thieves.build("slim")
gun = things.make("ray", emitter)
things.give(slim, gun, "R", "fist")
print("Grip mm", hands.depth(slim, "R", gun))
beam = group("ray", bolt)
rings = [mesh(rtv02.torus((0, 0, 0), 0.09, 0.009, (0, 0, 1)), glow) for _ in range(3)]
for ob in beam.children_recursive + list(rings):
    ob.visible_shadow = False
# A physical pocket panel hides the lower half of the two passengers.
pocket = group(
    "patch",
    lambda: (
        box(0, 0, -0.052, 0.137, 0.009, 0.11, "#3f4157", 0.002),
        box(0, -0.004, 0, 0.145, 0.012, 0.016, "#21243a", 0.001),
        ball((0, -0.009, -0.026), (0.008, 0.003, 0.008), gold),
    ),
)
SMALL = 0.046
TINY = 0.046
halfturn = math.pi / 2
left = V((-1.54, -0.055, 0))
exit_move = Stroll(
    slim,
    (-0.59, -1, 0),
    (6, -1.05, 0),
    1,
    speed=1.18,
    move=RUN,
    t0=0.3,
    go=False,
    stop=False,
)


def placed(obj, f, xyz, scale=1, turn=0):
    key(obj, f, location=xyz, scale=(scale,) * 3, rotation_euler=(0, 0, turn))


def fire(f, start, target):
    active = k in ("flash", "hit") and f <= 7
    direction = V(target) - start
    rot = direction.to_track_quat("Z", "Y").to_euler()
    key(
        beam,
        f,
        location=start,
        rotation_euler=rot,
        scale=(1, 1, direction.length * ease(f, 0, 4)) if active else (0.00001,) * 3,
    )
    for j, obj in enumerate(rings):
        t = ((f + j * 3) % 10) / 10
        key(
            obj,
            f,
            location=start + direction * t,
            rotation_euler=rot,
            hide_render=not active or f < 3,
            scale=(0.55 + t,) * 3,
        )


def hand_world(h, m, w, side):
    return w @ m["hand." + side] @ h.rest["hand." + side].inverted()


def aim(h, a, f, r, angle, down):
    along = V(
        (
            math.sin(angle) * math.cos(down),
            -math.cos(angle) * math.cos(down),
            -math.sin(down),
        )
    )
    a["arm.R"] = (-0.13, -0.94, -0.39)
    a["fore.R"] = along + V((0.15, 0, 0.16))
    return motion.wrist(h, a, "R", along, (-1, 0, 0))


def shooter(f, t):
    h = slim
    spot = left
    turn = halfturn - 0.17
    a = motion.idle(h, f, f / 24, 0.096)
    r = V((0, 0, -0.044))
    a.update(motion.planted(h, r))
    drop = 0.3
    yaw = 0.17
    if k in ("hands", "flash", "find", "glasses"):
        if k == "hands":
            drop += 0.34 * (1 - ease(t, 0, 0.62))
        if k in ("find", "glasses"):
            drop += 0.68 * ease(t, 0, 0.37) if k == "find" else 0.68
            a["head"] = X(0.13 + math.sin(5 * t) * 0.1)
    if k in ("door", "boss", "duck", "hit", "tiny"):
        u = ease(t, 0.04, 0.5) if k == "door" else 1
        a["head"] = Zt(0.57 * u) @ X(-0.06 + 0.066 * math.sin(5 * t))
        lift = 0 if k in ("door", "boss") else ease(t, 0, 0.58) if k == "duck" else 1
        yaw = 0.17 + 0.28 * lift
        drop = 0.98 - 0.99 * lift
    if k == "scoop":
        # The palm enters left to right with fingertips almost on the floor.
        turn = halfturn
        lift = ease(t, 0.53, 1)
        spot = V((-0.51, -0.175, 0))
        r = V((0, -0.095, -0.61 + 0.12 * lift))
        a.update(motion.planted(h, r, apart=0.21, knees=(0.1, -0.8, 0)))
        a["spine"] = X(0.92)
        a["chest"] = X(1.31)
        a["head"] = X(0.74)
        tip = V((0.15 - 0.246 * (1 - ease(t, 0, 0.51)), 0, 0.016 + 0.206 * lift))
        # Solve the wrist directly so the flat palm doesn't pitch through the tile.
        shoulder = h.pose(f, a, r)["arm.L"].translation
        wrist = where(spot, turn).inverted() @ tip - V((0, -0.17, 0))

        def span_len(bone):
            base, tip, _ = h.joints[bone]
            return (V(tip) - V(base)).length

        a["arm.L"], a["fore.L"] = kit.reach(
            shoulder, wrist, span_len("arm.L"), span_len("fore.L"), (1, 1, -1)
        )
        a = motion.wrist(h, a, "L", (0, -1, 0), (0, 0, 1))
        hands.shape(h, "L", open=0.75)
        drop = 0.5
    if k == "pocket":
        turn = 0.12
        spot = V((-0.51, -0.175, 0))
        r = V((0, 0, -0.045 * (1 - ease(t, 0, 0.5))))
        a["head"] = X(0.62) @ Zt(0.32)
        away = ease(t, 0.04, 0.56)
        body = h.pose(f, a, r)["chest"] @ h.rest["chest"].inverted()
        wrist = body @ (
            h.pocket
            + V((0.064 + 0.34 * away, -0.086 - 0.28 * away, 0.04 + 0.18 * away))
        )
        a = motion.touch(
            h,
            f,
            a,
            r,
            "L",
            wrist + V((-0.156, 0.035, 0.01)),
            point_way=(-1, 0.18, 0),
            pole=(1, -1, -1),
            palm=(0, 0, 1),
        )
        hands.shape(h, "L", open=0.8)
        drop = 1
    if k == "run":
        a, r, spot, turn = exit_move.at(f)
        yaw = 0
        drop = 0.52
    a = aim(h, a, f, r, yaw, drop)
    m, w = put(h, f, a, r, spot, turn)
    right = hand_world(h, m, w, "R")
    o, way, up, normal, scale, _ = h.grids["R"]
    muzzle = right @ (o + (way * 0.352 + up * 0.118 + normal * 0.03) * scale)
    collapse = ease(f, 4, 14)
    target = (
        V((-0.46, -0.16, 0.9)) * (1 - 0.95 * collapse)
        if k == "flash"
        else V((0.83, 0.42, 1.32)) * (1 - 0.7 * ease(f, 4, 16))
    )
    fire(f, muzzle, target)
    outer = w @ m["chest"] @ h.rest["chest"].inverted()
    lip = outer @ (h.pocket + V((0, -0.041, 0)))
    key(pocket, f, location=lip, rotation_euler=outer.to_euler())
    return m, w, outer, lip


def passengers(f, t, m, w, outer, lip):
    h = big
    a = motion.idle(h, f, f / 24)
    r = V((0, 0, 0))
    turn = -halfturn
    spot = V((0.84, 0, 0))
    size = 1
    case = V((0, 0, 0))
    factor = SMALL
    if k in ("hands", "flash"):
        U = ease(t, 0.59, 0.97) if k == "hands" else 1
        factor = 1 if k == "hands" else 1 - (1 - SMALL) * ease(f, 4, 14)
        r.z = -0.048
        a.update(motion.planted(h, r))
        a["head"] = Zt(0.34) @ X(0.4 - 0.34 * U)
        for s, side in thieves.SIDES:
            a = motion.touch(
                h,
                f,
                a,
                r,
                side,
                (s * (0.426 + 0.18 * U), -0.61, 1.055 + 0.16 * U),
                point_way=(s * 0.15, -1, 0.1),
                palm=(-s, 0, 0),
                pole=(s, 0, -0.35),
            )
            hands.shape(h, side, open=0.72)
    elif k in ("find", "glasses"):
        u = ease(t, 0.01, 0.47) if k == "find" else 1
        r.z = -0.165 * u - 0.048
        a.update(motion.planted(h, r))
        a["spine"] = X(0.27 * u)
        a["head"] = Zt(0.42 * math.sin(t * 6) * u + 0.27) @ X(0.63 * u)
        a["arm.L"] = (0.74, -0.8, -0.4 - u * 0.54)
        a["arm.R"] = (-0.74, -0.8, -0.4 - u * 0.54)
        a["fore.L"] = a["fore.R"] = (0, -1, 0.10 + 0.16 * math.sin(6 * t))
        if k == "glasses":
            lift = ease(t, 0.46, 0.74)
            thieves.glasses(h, lift)
            a["head"] = Zt(0.28) @ X(0.26 + 0.22 * lift)
            m0 = h.pose(f, a, r)
            where_head = m0["head"] @ h.rest["head"].inverted()
            a = motion.touch(
                h,
                f,
                a,
                r,
                "L",
                where_head @ V((0.15, -0.217, 1.76 + 0.088 * lift)),
                amount=ease(t, 0.09, 0.43) - ease(t, 0.78, 1),
                point_way=(-0.42, 0.33, 0.79),
                pole=(0.9, -1, -0.65),
                palm=(-0.7, 0.58, 0),
            )
            hands.shape(h, "L", point=1)
            h.face.set(f, scared=lift)
    elif k in ("door", "boss", "duck", "hit"):
        thieves.glasses(h, 1)
        u = ease(t, 0, 0.73) if k == "door" else 1
        spot.y = 0.44 * u
        a["head"] = Zt(-0.81 * (1 - u)) @ X(0.4 * (1 - u))
        if k == "hit":
            v = ease(f, 4, 16)
            size = 1 - (1 - TINY) * v
            spot = spot.lerp(V((0.114, 0, 0)), ease(f, 9, 17))
            spot.z = 0.11 * math.sin(math.pi * v)
            a["head"] = X(-0.45 * v)
            for s, side in thieves.SIDES:
                a["arm." + side] = (s, 0.1, -1 + 1.6 * v)
                a["fore." + side] = (s * 0.3, 0, -1 + 1.8 * v)
    else:
        size = TINY
        thieves.glasses(h, 1)
        turn = -0.16
        spot = V((0.114, 0, 0))
        a["head"] = X(0.4 * math.cos(6 * t))
        a["arm.L"] = (0.7, 0, 0.97)
        a["arm.R"] = (-0.78, 0, 0.78)
        a["fore.L"] = (0.35, 0.04, 1)
        a["fore.R"] = (-0.35, 0.04, 1)
        if k == "tiny":
            spot.z = 0.007 * abs(math.sin(2 * math.pi * t))
            h.face.set(f, tender=0.44 * ease(t, 0.6, 0.96))
        if k == "scoop":
            palm = hand_world(slim, m, w, "L")
            o, v, _, normal, scale, _ = slim.grids["L"]
            catch = ease(t, 0.13, 0.46)
            case = case.lerp(palm @ (o + scale * (0.049 * v + 0.018 * normal)), catch)
            spot = spot.lerp(palm @ (o + scale * (0.122 * v + 0.012 * normal)), catch)
        if k in ("pocket", "run"):
            bob = ease(t, 0, 0.5) if k == "pocket" else 1
            case = outer @ (slim.pocket + V((-0.032, -0.014, 0.025 - 0.052 * bob)))
            spot = outer @ (slim.pocket + V((0.025, -0.014, 0.025 - 0.070 * bob)))
            turn = outer.to_euler().z
    put(h, f, a, r, spot, turn, size)
    placed(vault_obj, f, case, factor, turn if k in ("pocket", "run") else 0)
    return case, spot


def camera(f, t, case, spot, lip):
    if k in ("hands", "flash", "find"):
        low = 0.52 * ease(t, 0, 0.5) if k == "find" else 0
        if k == "find" and 7 <= f < 27:
            shot(cam, f, (-0.17, -0.55, 0.085), (0.055, 0, 0.060), 62)
        else:
            shot(cam, f, (-0.95, -4.55, 1.29 - low), (-0.29, 0, 1.00 - 0.12 * low), 42)
    elif k == "glasses":
        shot(cam, f, (-0.61, -0.87, 1.57), (0.72, 0, 1.53), 63)
    elif k == "door":
        if f < 11 or f > 42:
            shot(cam, f, (0, -3.63, 1.18), (-0.22, 0.7, 1), 36 - 3 * t)
        else:
            center = 0.34 + 1.66 * (1 - ease(t, 0, 1))
            shot(
                cam, f, (0.19, center - 1.855, 1.44), (0.04, center, 1.421), 46 + 6 * t
            )
    elif k == "boss":
        shot(cam, f, (-0.33, -0.66, 0.14), (0, 0, 0.094), 64)
    elif k in ("duck", "hit"):
        shot(cam, f, (-0.29, -4.1, 1.32), (-0.26, 0.24, 1), 38)
    elif k == "tiny":
        shot(cam, f, (0.038, -0.27, 0.077), (0.063, 0, 0.053), 38 + 4 * t)
    elif k == "scoop":
        shot(cam, f, case + V((0.055, -0.35, 0.125)), case + V((0.049, 0, 0.046)), 44)
    elif k == "pocket":
        shot(cam, f, lip + V((0.02, -0.44, 0.121)), lip + V((0, 0, 0.048)), 51 - 10 * t)
    else:
        shot(cam, f, (-2.3, -3.6, 1.33), (1.63 + 0.9 * t, -1, 1.01), 27 + 7 * t)


def bar():
    mesh(
        kit.tube(
            [
                (0, 0, -0.23, 0.019, 0.019),
                (0, 0, 0.24, 0.019, 0.019),
                (0, -0.025, 0.35, 0.021, 0.022),
                (0, -0.112, 0.353, 0.021, 0.021),
                (0, -0.162, 0.289, 0.019, 0.012),
            ]
        ),
        "#d62f24",
        0.002,
    )
    mesh(
        kit.tube([(0, -0.15, 0.307, 0.022, 0.015), (0, -0.202, 0.234, 0.029, 0.006)]),
        "#d0ddee",
        0.002,
    )
    for z in (-0.237, 0.21):
        ball((0, 0, z), (0.024, 0.024, 0.021), "#fbb03f", 0.002)


if k == "breakin":
    crowbar = things.make("crowbar", bar)
    things.give(big, crowbar, "L", "fist")
    charge = [
        Stroll(
            h, (x, y, 0), (-4, y, 0), start, speed=0.62, move=RUN, t0=0.32, stop=False
        )
        for h, x, y, start in [(big, 4.12, -1.35, 19), (slim, 4.51, -0.60, 23)]
    ]


else:
    discarded = things.make("abandoned bar", bar)
    discarded.location = (1.68, -0.54, 0.036)
    discarded.rotation_euler = (0, math.pi / 2, 0.29)


def breakin(f):
    kick = ease(f, 9, 25)
    key(
        door,
        f,
        rotation_euler=(
            0,
            0,
            -1.63 * kick
            - 0.13 * math.sin(math.pi * ease(f, 25, 34))
            + 0.008 * ease(f, 1, 7),
        ),
    )
    fall = ease(f, 9, 26)
    key(
        latch,
        f,
        location=(
            3.38 - 0.73 * fall,
            -1.82 + 0.2 * fall,
            1.285 + 0.22 * math.sin(math.pi * fall) - 1.219 * fall,
        ),
        rotation_euler=(0, fall * 6.28, fall * 4),
    )
    for h, move in zip((big, slim), charge):
        a, r, spot, turn = move.at(f)
        a["head"] = Zt((0.18 if h == big else -0.24) * math.sin(0.114 * f)) @ X(0.06)
        if h == big:
            front = spot.x
            pry = ease(f, 1, 10) - ease(f, 17, 31)
            a["arm.L"] = (0.22, -1, -0.88 * pry)
            a["fore.L"] = (0.34 * ease(f, 36, 54), -1, 0.06 - 0.54 * pry)
            a = motion.wrist(
                h,
                a,
                "L",
                (-0.79 * ease(f, 17, 37), -1, 0.16 - 1.10 * pry),
                (-1, 0.04, 0.05),
            )
        else:
            a = aim(h, a, f, r, 0.09, 0.38)
        m, w = put(h, f, a, r, spot, turn)
        if h == slim:
            outer = w @ m["chest"] @ h.rest["chest"].inverted()
            key(
                pocket,
                f,
                location=outer @ (h.pocket + V((0, -0.041, 0))),
                rotation_euler=outer.to_euler(),
            )
    placed(vault_obj, f, (0, 0, 0))
    fire(f, V((0, 0, 0)), (1, 0, 0))
    if f <= 12:
        shot(cam, f, (1.95, -0.79, 1.2), (3.4, -1.546, 1.26), 41)
    else:
        u = ease(f, 31, 72)
        shot(
            cam,
            f,
            (front - 3.49 + u, -1.37, 0.885 + 0.46 * u),
            (front, -1.002, 1.105 + 0.35 * u),
            34 + 9 * u,
        )


frames = list(span(want, stop))
for f in frames:
    t = (f - 1) / (stop - 1)
    if k == "breakin":
        breakin(f)
        continue
    master(k, f, t, voice)
    m, w, outer, lip = shooter(f, t)
    case, spot = passengers(f, t, m, w, outer, lip)
    camera(f, t, case, spot, lip)

if k in ("hands", "find", "tiny", "glasses", "boss") and voice:
    motion.speak((slim if k in ("hands", "glasses", "boss") else big).face, voice, 4)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, k, frames, {"big": big, "slim": slim}, cam)
render(out, stop, [], want)
