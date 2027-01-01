"""Seven, snowy platform. blender -b --python scenes/seven_stop.py -- OUT KEY N [frames]"""

import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
from math import cos, pi, sin, tau

import bpy
import draft_review
import seven_ice
import seven_parts
from four_kitchen import (
    V,
    X,
    Zt,
    box,
    ease,
    egg,
    group,
    key,
    kit,
    motion,
    phoboman,
    put,
    reach,
    render,
    rtv02,
    shot,
    where,
)
from s09_common import span

import fx
from heroes import primm, searcher, tiebi, windman

out, k, count, *want = sys.argv[sys.argv.index("--") + 1 :]
Path(out).mkdir(parents=True, exist_ok=True)
stage = kit.stage(1920, 1080, bg="#536495")
stage.eevee.taa_render_samples = 4
stage.render.fps = 24
stage.render.resolution_percentage = 50 if want else 100
stage.render.threads_mode = "FIXED"
stage.render.threads = 2
N = int(count)
frames = list(span(want, N))
kit.sun((0.43, 0.67, -1), 2.6)
cam = kit.camera((0, -5, 1), (0, 0, 1))
snow = "#d8e6ff"
ink = "#302439"
yellow = "#eda62f"
box(0, 6, -0.059, 42, 16, 0.10, snow, 0)

for i in range(-6, 7):
    x = i * 2.7
    h = 3.8 + (i * 7 % 5) * 0.49
    box(x, 10, h / 2, 2.69, 2, h, ["#49547e", "#727091", "#5b6289"][i % 3])
    box(x, 10, h, 2.75, 2.18, 0.16, snow)
    for j in range(3):
        for row in range(3):
            box(
                x + 0.77 * (j - 1),
                8.97,
                0.83 + 1.18 * row,
                0.39,
                0.04,
                0.68,
                "*#ffd187" if (row + j + i) % 3 else ink,
            )
for z in (0.14, 0.78, 0.85):
    box(0, 3.8, z, 28, 0.06, 0.05, ink)
for j in range(-30, 31):
    box(j * 0.28, 3.8, 0.44, 0.03, 0.046, 0.83, ink)
box(0, 3.8, 0.9, 28, 0.088, 0.054, snow)
for x in (-2.4, 2.3, 6.1):
    box(x, 3, 1.42, 0.09, 0.09, 2.9, ink)
    box(x, 3, 2.69, 0.29, 0.26, 0.38, "*#ffdf95")
    box(x, 3, 2.9, 0.4, 0.4, 0.085, ink)
    box(x, 3, 2.98, 0.42, 0.42, 0.09, snow)

# Full-height sliding doors with an unobstructed glazed area.
tram_start = set(bpy.data.objects)
cx = -0.54
door_y = -0.27
for s in [-1, 1]:
    x = cx + s * 1.52
    box(x + s * 1.48, door_y, 1.35, 2.92, 0.17, 2.71, yellow)
    box(x, door_y, 1.34, 0.14, 0.21, 2.72, ink)
    box(x, door_y - 0.11, 1.36, 0.083, 0.061, 2.7, "#ffd57c")
    box(x + s * 0.23, door_y - 0.28, 1.38, 0.05, 0.05, 2.65, "#bf7430")
    egg((x + s * 0.37, door_y - 0.16, 2.21), (0.13, 0.1, 0.13), "*#fff1c1")
box(cx, door_y, 2.73, 9, 0.25, 0.23, ink)
box(cx, door_y - 0.15, 2.73, 9, 0.04, 0.13, "*#ffce75")
for j in range(21):
    box(
        cx + (j - 10) * 0.32,
        -3.25,
        -0.047,
        0.315,
        5.69,
        0.09,
        ["#ae593b", "#d77d45"][j % 2],
    )
box(cx, door_y - 0.08, 0.008, 3.04, 0.16, 0.017, "#ffc554")


def panel():
    for dx in (-0.715, 0.715):
        box(dx, 0, 1.32, 0.08, 0.066, 2.64, "#ac2725")
        box(dx, -0.04, 1.32, 0.023, 0.02, 2.64, "#f37136")
    for z, h in ((0.236, 0.47), (2.53, 0.22)):
        box(0, 0, z, 1.49, 0.066, h, "#b82e22")
    for z in (0.48, 2.41):
        box(0, 0, z, 1.4, 0.067, 0.04, ink)
    box(0, -0.04, 0.115, 1.39, 0.012, 0.06, "#ffb83b")


panels = [group("exit.tramDoor", panel) for _ in range(2)]
# Reverse angle sees the warm side of the car.
for i in range(-4, 5):
    x = cx + i * 1.1
    box(x, -4.65, 1.3, 1.1, 0.08, 2.7, "#98422f")
    box(x, -4.58, 1.6, 0.97, 0.05, 1.18, "#362745")
    box(x, -4.51, 2.39, 0.86, 0.06, 0.085, "*#ffda80")
    box(x, -4.24, 0.49, 1.07, 0.59, 0.14, "#d03927")
    box(x, -4.47, 0.76, 1.06, 0.12, 0.43, "#b1282a")
    if i % 2:
        box(x, -3.9, 1.31, 0.043, 0.043, 2.67, "#ffd78a")
box(cx, -2.46, 2.76, 9, 4.4, 0.15, "#a05031")
for s, panel_obj in zip((-1, 1), panels):
    panel_obj.location = (cx + s * (0.75 if k in ("tap", "again") else 2.22), door_y, 0)
if k in ("legs", "chip", "new", "on", "away"):
    for obj in set(bpy.data.objects) - tram_start:
        obj.hide_render = True

ids = {
    "board": "MR",
    "cover": "PFW",
    "blind": "W",
    "frost": "F",
    "wave": "F",
    "safe": "R",
    "exit": "RF",
    "carry": "RF",
    "legs": "R",
    "tap": "F",
    "chip": "R",
    "new": "R",
    "on": "R",
    "again": "F",
    "away": "R",
}
modules = {"M": tiebi, "W": windman, "P": primm, "F": phoboman, "R": rtv02}
actors = {i: modules[i].build() for i in ids[k]}
r = actors.get("R")
pho = actors.get("F")
if r:
    rtv02.crisp(r)
zero = V((0, 0, 0))
outside = V((-0.975, 0.59, 0))
step = V((0, 0.14, 0))
aboard = V((0, -1.12, 0))


def walk(h, f, d, at, yaw, amount=1):
    a, move = motion.walk(h, f, d / 0.94, stride=0.47, lift=0.102)
    idle = motion.idle(h, f, f / 24)
    idle.update(motion.planted(h, zero))
    a, move = motion.mix(h, (idle, zero), (a, move), amount)
    put(h, f, a, move, at, yaw)


def scout(f, d=0, amount=0):
    # The scout's boots are 49 cm apart. Swing each along its own track.
    a = dict(r.hang)
    m = V((0.018 * sin(tau * d), 0, -amount * (0.044 + 0.016 * cos(tau * 2 * d))))
    for s, side in ((1, "L"), (-1, "R")):
        u = (d + (0.5 if s < 0 else 0)) % 1
        swing = max(0, 2 * u - 1)
        p, q = map(V, r.joints["thigh." + side][:2])
        end = V(r.joints["foot." + side][0])
        target = (
            end
            + V((0, u - 0.25 - kit.smoothstep(swing), 0.115 * sin(pi * swing) ** 2))
            * amount
        )
        a["thigh." + side], a["shin." + side] = kit.reach(
            p + m, target, (q - p).length, (end - q).length, (s * 0.12, -1, 0)
        )
        a["foot." + side] = X(0)
        if amount:
            a["arm." + side] = (s * 0.13, s * 0.23 * cos(tau * d) * amount, -1)
    return a, m


def little(f, pos, yaw=0, wave=0, surprise=0.65, lift=0):
    a = motion.idle(pho, f, f / 24)
    a.update(motion.planted(pho, zero))
    a["head"] = X(-0.07)
    for s, side in ((1, "L"), (-1, "R")):
        a["arm." + side] = (s * 0.54, 0, -1)
        a["fore." + side] = (s * 0.26, -0.59, -1)
        if lift:
            a["thigh." + side] = (s * 0.09, -0.30 * lift, -1)
            a["shin." + side] = (s * 0.09, 0.24 * lift, -1)
    if wave:
        a = motion.touch(
            pho,
            f,
            a,
            zero,
            "L",
            (0.53, -0.19, 0.86),
            wave,
            (0.27, -0.32, 1),
            (1, 0.1, -1),
            palm=(0, -1, 0),
        )
    pho.face.set(f, surprised=surprise, slosh=0.035 * sin(f * 0.14))
    return put(pho, f, a, zero, pos, yaw)


if k in ("cover", "blind", "frost"):
    fog = fx._puffs("steam", 24, 7)


def steam(f, t, origin):
    for i, o in enumerate(fog):
        age = (f / 44 + i / len(fog)) % 1
        drift = 0.53 * sin(i * 8.2) + 1
        scale = 1.28 * (0.14 + age) * sin(pi * age) ** 0.55
        pos = origin + V(
            (
                age * drift,
                age * (0.49 * cos(i * 4.2) - 0.5),
                age * (0.67 + 0.55 * sin(i * 3.71)),
            )
        )
        if k == "blind":
            pos = origin + V(
                (
                    0.65 * sin(i * 2.7) + 0.4 * age,
                    0.54 * cos(i * 4.2) - age * 0.4,
                    0.65 * cos(i * 2.7) + age * 0.6,
                )
            )
            scale = 1.48 * sin(pi * age) ** 0.35
        if k == "frost":
            scale *= 0.23 * (1 - ease(t, 0, 0.72))
            pos = origin + V((age * 0.21, 0, age * 0.47))
        key(
            o,
            f,
            location=pos,
            scale=(max(0.0001, scale),) * 3,
            rotation_euler=(0, age * 1.2, i),
        )


# Ice grows over the surface of the visor along the noodle tips.
if k in ("frost", "wave", "exit", "carry"):

    def crystal():
        for i in range(3):
            ang = i * pi / 3
            a = box(0, 0, 0, 0.064, 0.003, 0.004, "*#d6faff", 0)
            a.rotation_euler.y = ang
            for s in (-1, 1):
                for b in (-1, 1):
                    x, z = s * 0.021, b * 0.005
                    branch = box(
                        x * cos(ang) + z * sin(ang),
                        0,
                        z * cos(ang) - x * sin(ang),
                        0.015,
                        0.003,
                        0.003,
                        "*#98e2ff",
                        0,
                    )
                    # box geometry is in world coordinates, so rotate about the origin via a pivot.
                    pivot = searcher.pivot("twig")
                    center = V(
                        (x * cos(ang) + z * sin(ang), 0, z * cos(ang) - x * sin(ang))
                    )
                    pivot.location = center
                    branch.parent = pivot
                    branch.location = -center
                    pivot.rotation_euler.y = ang - s * b * 0.71

    frost = [group("ice", crystal) for _ in range(14)]


def freeze(f, M, W, level):
    seven_ice.lock(pho, f, M, W, ease(level, 0.1, 0.9))
    head = W @ M["head"] @ pho.rest["head"].inverted()
    for i, o in enumerate(frost):
        x = -156 + i * 24
        z = 69 + 31 * sin(i * 0.88)
        pt = phoboman.lay(x, z, 12)
        scale = 0.01 + ease(level, i / 19, i / 19 + 0.28) * (0.55 + 0.35 * (i % 3))
        key(
            o,
            f,
            location=head @ pt,
            rotation_euler=(
                head.to_quaternion() @ Zt(x / 227) @ X(-z / 185)
            ).to_euler(),
            scale=(scale,) * 3,
        )


def retreat(f, t):
    if k == "board":
        d = 2.49 * ease(t, 0, 0.95)
        a, m = scout(f, d, ease(t, 0, 0.1) * (1 - ease(t, 0.83, 0.97)))
        a["head"] = Zt(-0.62 * (1 - ease(t, 0.35, 0.87))) @ X(0.14)
        put(r, f, a, m, (0, 1.37 - d, 0), 0)
        rtv02.scan(r, f, glow=1, spot=-0.74 + 0.75 * t, point=1)
        h = actors["M"]
        spot = (-1.36, -0.87 - 0.61 * ease(t, 0.35, 0.92), 0)
        turn = 2.24 - 0.93 * ease(t, 0.31, 0.89)
        a = motion.idle(h, f, f / 24)
        a.update(motion.planted(h, zero))
        a["head"] = Zt(0.12 - 0.75 * t) @ X(-0.19)
        a = reach(
            h,
            f,
            a,
            zero,
            where(spot, turn),
            "R",
            (-0.77, -0.5 - 0.86 * ease(t, 0.2, 0.77), 1.25),
            1,
            (0.4, -1, 0.16),
        )
        put(h, f, a, zero, spot, turn)
        shot(cam, f, (-0.85, -3.81 + 0.12 * t, 1.38), (-0.56, -0.39, 1.09), 26)
    elif k == "cover":
        little(f, outside, 0.29, surprise=0.24)
        for label, delay, x in [("P", 0, -0.25), ("W", 0.24, 0.20)]:
            d = 3.9 * ease(t, delay - 0.09, delay + 0.78)
            walk(
                actors[label],
                f,
                d,
                (
                    x - (1 if label == "P" else -1) * max(0, d - 2.1) * 0.6,
                    1.13 + delay * 3 - d,
                    0,
                ),
                0,
            )
        steam(f, t, outside + V((0, 0, 1.43)))
        shot(cam, f, (-0.24, 5.51 - 0.25 * t, 1.45), (-0.41, 0.03, 1.12), 42)
    elif k == "blind":
        h = actors["W"]
        spot = (0.14, -1.14, 0)
        a = motion.idle(h, f, f / 24)
        a.update(motion.planted(h, zero))
        a["head"] = Zt(-0.33 * sin(t * tau)) @ X(0.15)
        a = reach(
            h,
            f,
            a,
            zero,
            where(spot, -2.28),
            "L",
            (-0.57 - 0.29 * sin(t * tau), -0.54, 1.4 - 0.26 * t),
            ease(t, 0, 0.32),
            (0, 1, 0),
        )
        put(h, f, a, zero, spot, -2.28)
        steam(f, t, V((-0.84, -0.23, 1.18)))
        shot(cam, f, (-1.95, -2.34 + 0.42 * t, 1.61), (-0.18, -0.97, 1.45), 45)
    else:
        wave = 0 if k == "frost" else ease(t, 0.18, 0.58) * 0.84
        M, W = little(f, outside, wave=wave, surprise=0.39 + 0.46 * t)
        freeze(f, M, W, t if k == "frost" else 1)
        if k == "frost":
            steam(f, t, W @ M["head"] @ pho.rest["head"].inverted() @ V((0, 0, 1.44)))
            shot(
                cam,
                f,
                (-1.17, -1.19 + 0.44 * t, 1.44),
                (-0.975, 0.43, 1.21 - 0.11 * t),
                60,
            )
        else:
            shot(cam, f, (-0.45, -2.55 + 0.28 * t, 1.91), (-0.93, 0.48, 0.74), 38)


def rescue(f, t):
    if k == "safe":
        a, m = scout(f)
        a["head"] = Zt(0.12 - 0.64 * ease(t, 0.1, 0.56)) @ X(
            0.06 + 0.31 * ease(t, 0.26, 0.69)
        )
        put(r, f, a, m, aboard, -pi)
        rtv02.scan(r, f, glow=1, spot=0.46 - 0.97 * ease(t, 0.11, 0.47), point=1)
        shot(cam, f, (-0.61, 1.49 - 0.55 * t, 1.61), (-0.04, -1.13, 1.75), 48)
        return
    if k == "exit":
        progress = ease(t, 0.06, 0.75)
        yaw = -pi + 1.35 * ease(t, 0.52, 0.94)
        q = aboard.lerp(step, progress)
        grip = ease(t, 0.69, 1)
        a, m = scout(f, progress * 1.26, ease(t, 0.04, 0.16) * (1 - ease(t, 0.64, 0.8)))
        lift = turn = 0
        shot(cam, f, (-1.18 + 1.31 * t, 5.46 - 0.49 * t, 1.21), (-0.47, 0.1, 1.08), 37)
    else:
        grip = 1
        lift = ease(t, 0.03, 0.69)
        turn = ease(t, 0.33, 1)
        yaw = -pi + 1.35 + (pi - 1.35) * turn
        q = step
        a, m = scout(f)
        shot(
            cam,
            f,
            (-0.91 + 0.45 * t, -4.32, 0.82 + 0.42 * t),
            (-0.49, 0.24, 1.03 + 0.22 * t),
            34,
        )
    pos = outside.lerp(V((-0.975, -0.26, 0)), turn) + V(
        (-0.08 * sin(pi * turn), 0, 0.53 * lift)
    )
    M, W = little(f, pos, wave=0.84 * (1 - grip), surprise=0.52, lift=lift)
    freeze(f, M, W, 1)
    bend = grip * (1 - lift)
    if bend:
        m = m + V((0, -0.095, -0.398)) * bend
        a.update(motion.planted(r, m))
    a["chest"] = X(0.37 * bend)
    a["head"] = Zt(-0.56 + 0.31 * bend) @ X(0.14 + 0.24 * (1 - lift))
    if grip:
        for side, weight, offset in [
            ("L", grip * (1 - ease(turn, 0.03, 0.52)), (0.26, -0.09, 0.45)),
            ("R", grip, (0.273, 0.033, 0.628)),
        ]:
            if weight:
                a = reach(
                    r,
                    f,
                    a,
                    m,
                    where(q, yaw),
                    side,
                    pos + V(offset),
                    weight,
                    (-0.34, -0.6, -1),
                    pole=(-0.12 if side == "R" else 0.12, 0.8, -0.4),
                )
    put(r, f, a, m, q, yaw)
    rtv02.scan(r, f, glow=1, spot=-0.43 * (1 - turn), point=0.94)


if k in ("tap", "again"):
    # Three thin reflections place the glass even when both stiles are out of frame.
    for x in (-1.84, -1.78, -0.67):
        box(x, door_y, 1.53, 0.009, 0.005, 1.68, "*#adcbec", 0)


def tapping(f, t):
    second = k == "again"
    knocks = sum(max(0, 1 - abs(t - u) / 0.093) ** 2 for u in (0.29, 0.51, 0.73))
    extension = ease(t, 0, 0.2)
    if second:
        knocks = max(knocks, ease(t, 0.66, 0.73))
    pos = V((-0.975, -0.686, 0))
    yaw = pi
    a = motion.idle(pho, f, f / 24)
    a.update(motion.planted(pho, zero))
    a["head"] = Zt(0.11 * sin(t * 4.4)) @ X(-0.11 + 0.17 * ease(t, 0.73, 1) * second)
    a = reach(
        pho,
        f,
        a,
        zero,
        where(pos, yaw),
        "L",
        (-1.32, door_y - 0.108 * (1 - knocks), 0.803 + 0.025 * knocks),
        extension,
        (0, 1, 0.29),
        palm=(0, 1, 0),
    )
    pho.face.set(f, surprised=0.58 + 0.35 * extension, slosh=0.035 * sin(t * 9))
    put(pho, f, a, zero, pos, yaw)
    shot(cam, f, (-2.01 + 0.33 * t, 1.01 - 0.23 * t, 1.02), (-1.12, -0.45, 0.95), 49)


if k == "legs":
    bugs = [seven_parts.spider(0.081 + 0.011 * (i % 3)) for i in range(12)]


def swarm(f, t):
    a, m = scout(f)
    put(r, f, a, m, step, 0)
    for i, o in enumerate(bugs):
        u = (0.618034 * i + 0.73 * t) % 1
        s = 1 if i % 2 else -1
        angle = 1.27 * sin(11.9 * i)
        radial = V((sin(angle), -cos(angle), 0))
        # Snow, toe, instep, shin.
        dist = max(0, 0.47 - u) * 1.84 + 0.272 - 0.134 * ease(u, 0.47, 0.70)
        z = 0.005 + 0.225 * ease(u, 0.36, 0.61) + 0.55 * max(0, (u - 0.61) / 0.39)
        pos = step + V((s * 0.247, 0, z)) + radial * dist
        key(
            o,
            f,
            location=pos,
            rotation_euler=(-pi * 0.5 * ease(u, 0.35, 0.49), 0, angle + pi),
        )
        if i < len(bugs):
            seven_parts.crawl(o, f, f * 0.165 + i * 0.73)
    shot(
        cam,
        f,
        (0.59 - 0.42 * t, -1.91 + 0.26 * t, 0.19 + 0.27 * t),
        (0, 0, 0.22 + 0.17 * t),
        48,
    )


if k in ("chip", "new"):
    old = seven_parts.chip()
    plain = seven_parts.chip(False)
    socket = 1.956
    for radius, z, color in [
        (0.246, 1.922, "#252137"),
        (0.212, 1.931, "#737287"),
        (0.192, 1.937, "#283344"),
    ]:
        egg((0, 0, z), (radius, radius, 0.012), color, 0.001)
    box(0, 0, socket - 0.01, 0.175, 0.175, 0.02, "#21253c", 0.001)
    for i in range(16):
        ang = tau * i / 16
        egg(
            (0.221 * cos(ang), 0.221 * sin(ang), 1.937),
            (0.009, 0.009, 0.004),
            "#cbc8c5",
            0.0007,
        )
    for j in range(7):
        for s in (-1, 1):
            box(s * 0.138, (j - 3) * 0.024, 1.948, 0.092, 0.004, 0.002, "#b4975b", 0)
    carriers = []
    for part in (old, plain):
        for s in (-1, 1):
            for side in (-1, 1):
                bug = seven_parts.spider(0.073)
                bug.parent = part
                bug.location = (s * 0.087, side * 0.046, 0.009)
                bug.rotation_euler.z = -s * pi * 0.5
                carriers.append(bug)


def exchange(f, t):
    # Rotate the actual head rig about the rear hinge at the edge of the rim.
    opening = ease(t, 0.12, 0.43) if k == "chip" else 1 - ease(t, 0.76, 1)
    a, m = scout(f)
    a["head"] = X(-1.78 * opening)
    put(r, f, a, m, zero, 0)
    pivot = V((0, 0.249, 0))
    delta = pivot - a["head"] @ pivot
    bone = r.rig.pose.bones["head"]
    key(bone, f, location=r.rest["head"].to_3x3().inverted() @ delta)
    rtv02.scan(
        r, f, glow=(1 - ease(t, 0.01, 0.115)) if k == "chip" else 0, spot=0, point=0
    )
    if k == "chip":
        up = ease(t, 0.48, 0.8)
        across = ease(t, 0.71, 1)
        insert = 0
        close = ease(t, 0.06, 0.65)
        shot(
            cam,
            f,
            (0.26 * (1 - close), -1.29 + 0.52 * close, 2.38 + 0.71 * close),
            (-0.09 * across, 0, 2.035),
            56 + 11 * close,
        )
    else:
        up = across = 1
        insert = ease(t, 0.02, 0.66)
        shot(cam, f, (-0.04, -0.78, 3.1 + 0.26 * t), (-0.045, 0, 2.02), 49)
    key(
        old,
        f,
        location=(-0.357 * across, 0, socket + 0.151 * up),
        rotation_euler=(0.19 * up, 0, -0.18 * across),
    )
    key(
        plain,
        f,
        location=(
            0.386 * (1 - insert),
            0,
            socket + 0.143 * (1 - ease(insert, 0.57, 1)),
        ),
        rotation_euler=(0.16 * (1 - insert), 0, 0.12 * (1 - insert)),
    )
    for i, o in enumerate(carriers):
        seven_parts.crawl(o, f, f * 0.119 + 0.25 * i)


if k in ("on", "away"):
    import seven_target

    seven_target.install(r, out)
    leaving = [seven_parts.spider(0.082) for _ in range(8)]


def depart(f, t):
    close = k == "on"
    u = 0.28 * t if close else 0.28 + 0.72 * t
    for i, bug in enumerate(leaving):
        side = 1 if i % 2 else -1
        angle = (i // 2 - 1.5) * 0.39
        progress = max(0, u * 1.55 - i * 0.035)
        distance = 0.15 + max(0, progress - 0.34) * 4.3
        height = 0.012 + max(0, 0.34 - progress) * 1.92
        key(
            bug,
            f,
            location=(
                side * (0.24 + distance * cos(angle)),
                distance * sin(angle),
                height,
            ),
            rotation_euler=(
                pi / 2 * (1 - ease(progress, 0.28, 0.35)),
                0,
                side * pi / 2 + side * angle,
            ),
        )
        seven_parts.crawl(bug, f, 0.19 * f + i)
    a, m = scout(f)
    put(r, f, a, m, zero, 0)
    if close:
        shot(cam, f, (0.06, -1.3 - 0.94 * t, 2.09), (0, 0, 1.98 - 0.19 * t), 54)
    else:
        zoom = 1 - (1 - ease(t, 0.105, 0.65)) ** 2
        sweep = ease(t, 0.71, 0.99)
        a["head"] = Zt(0.19 * sweep)
        put(r, f, a, m, zero, 0)
        shot(
            cam,
            f,
            (0.06 * (1 - zoom), -7.8 + 7.13 * zoom, 1.3 + 0.715 * zoom),
            (0, 0, 1.08 + 0.934 * zoom),
            54,
        )


for f in frames:
    t = (f - 1) / max(1, N - 1)
    if k in ("board", "cover", "blind", "frost", "wave"):
        retreat(f, t)
    elif k in ("safe", "exit", "carry"):
        rescue(f, t)
    elif k in ("tap", "again"):
        tapping(f, t)
    elif k == "legs":
        swarm(f, t)
    elif k in ("chip", "new"):
        exchange(f, t)
    else:
        depart(f, t)
if "P" in actors:
    if want:
        for f in frames:
            primm.coat(actors["P"], f, f)
    else:
        primm.coat(actors["P"], 1, N)
if not want:
    draft_review.review(out, k, frames, actors, cam)
render(out, N, [], want)
