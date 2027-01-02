"""802 · Birthday in Roti's workshop. 24 fps, 110–143, 938 frames.
blender -b --python-exit-code 1 --python scenes/eight_birthday.py -- DIR [half] [frames]
Mix and cuts are aligned to cut2/times.json. Frame 1 corresponds to 110.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import itertools

import bpy
import draft_review
from mathutils import Vector as V
from s07_people import X, Yt, Zt, where
from s09_common import Stroll, parse, put, span

import hands
import kit
import motion
import things
from heroes import eight_thieves as thieves
from heroes import roti, rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_lab as lab
from sets import eight_radio
from sets.home import group
from sets.vehicles import letters

out, _, half, want = parse(sys.argv)
Path(out).mkdir(parents=True, exist_ok=True)
base = root.parent / "out/film8"
times = json.loads((base / "cut2/times.json").read_text())
cuts = {
    int(k): round(times[k] * 24) - round(times["110"] * 24) + 1
    for k in times
    if k.isdigit() and 110 <= int(k) <= 150
}
stop = cuts[150] - 1
sc = kit.stage(bg="#172f45")
sc.render.dither_intensity = 0
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.68, -1), 2.65)
cam = kit.camera((0, -3, 1.4), (0, 0, 1.13), 43)
cam.data.clip_start = 0.004
pieces = lab.build()
mesh = lab.mesh
chair = bpy.data.objects["eightLab.robotChair"]
gold, brass, dark, wood, teal = lab.GOLD, lab.BRASS, lab.DARK, lab.WOOD, lab.TEAL
box, ball, disc, turn = lab.box, lab.ball, lab.disc, lab.turn
light = "*#54e6d9"
red = "*#ff5434"
cream = "*#ffedac"


def ring(at, r, w, axis, c):
    return lab.mesh(rtv02.torus(at, r, w, axis, 48, 10), c)


def bar(a, b, r, c):
    a, b = V(a), V(b)
    v = (b - a).normalized().orthogonal()
    return lab.mesh(kit.tube([(*a, r, r), (*b, r, r)], n=3, m=14, wide=v), c)


def table():
    box(0, 0, 1.025, 1.74, 0.94, 0.06, wood, 0.008)
    box(0, 0, 0.98, 1.72, 0.92, 0.032, gold, 0.004)
    box(0, 0, 0.93, 1.69, 0.89, 0.075, dark)
    for x in (-0.77, 0.77):
        for y in (-0.35, 0.35):
            disc(x, y, 0, 0.052, 0.92, wood)
            disc(x, y, 0.81, 0.072, 0.036, brass)
    box(0, 0.01, 1.058, 1.61, 0.84, 0.005, teal)
    for x in (-0.76, 0.76):
        for y in (-0.37, 0.37):
            disc(x, y, 1.061, 0.012, 0.004, gold)


def timer_digit(value, x):
    codes = (
        "abcdef",
        "bc",
        "abdeg",
        "abcdg",
        "bcfg",
        "acdfg",
        "acdefg",
        "abc",
        "abcdefg",
        "abcdfg",
    )
    for s, dx, dz in [
        ("a", 0, 2),
        ("b", 1, 1),
        ("c", 1, -1),
        ("d", 0, -2),
        ("e", -1, -1),
        ("f", -1, 1),
        ("g", 0, 0),
    ]:
        if s in codes[value]:
            box(
                x - dx * 0.014,
                0.068,
                0.017 * dz,
                0.006 if dx else 0.024,
                0.003,
                0.026 if dx else 0.006,
                cream,
            )


digits = []


def screen():
    box(0, 0, 0, 0.83, 0.097, 0.475, brass, 0.012)
    box(0, 0.047, 0, 0.805, 0.014, 0.454, gold, 0.006)
    box(0, 0.057, 0, 0.774, 0.009, 0.428, dark, 0.004)
    box(0, 0.063, 0, 0.747, 0.003, 0.405, "*#0c2731")
    for i in range(-4, 5):
        box(-0.15 + i * 0.045, 0.066, 0, 0.001, 0.001, 0.38, "*#144951")
    for i in range(-4, 5):
        box(-0.15, 0.066, 0.045 * i, 0.408, 0.001, 0.001, "*#144951")
    for r in (0.058, 0.12, 0.18):
        ring((-0.15, 0.068, 0), r, 0.0015, (0, 1, 0), "*#24877d")
    for i in range(7):
        box(
            0.133 + i * 0.036,
            0.069,
            -0.143,
            0.024,
            0.002,
            0.013,
            light if i < 5 else "#32414a",
        )
    for x, c in ((0.33, gold), (0.287, light)):
        ball((x, 0.069, 0.147), (0.013, 0.005, 0.013), c)
    for i, value in enumerate((2, 0, 0, 8)):
        timer_digit(value, 0.316 - 0.05 * i - (0.019 if i > 1 else 0))
    for z in (0.004, 0.03):
        digits.append(box(0.231, 0.069, z, 0.006, 0.003, 0.006, cream))
    disc(0, 0, -0.441, 0.072, 0.219, dark)
    disc(0, 0, -0.441, 0.193, 0.026, brass)
    disc(0, 0, -0.418, 0.149, 0.014, gold)
    for i in range(-9, 10):
        box(i * 0.028, -0.050, 0.078, 0.011, 0.007, 0.172, dark)
    for x in (-0.35, 0.35):
        for z in (-0.2, 0.2):
            ball((x, -0.049, z), (0.009, 0.004, 0.009), gold)


def mike():
    disc(0, 0, 0, 0.091, 0.018, dark)
    disc(0, 0, 0.018, 0.074, 0.012, brass)
    disc(0, 0, 0.03, 0.015, 0.382, gold)
    disc(0, 0, 0.052, 0.023, 0.163, dark)
    turn(
        0,
        0,
        0.307,
        [
            (0, 0.02),
            (0.027, 0.047),
            (0.041, 0.062),
            (0.157, 0.062),
            (0.18, 0.053),
            (0.192, 0.024),
        ],
        brass,
    )
    for i in range(7):
        disc(0, 0, 0.359 + i * 0.016, 0.063, 0.01, dark)
    for x in (-0.062, 0.062):
        box(x, 0, 0.409, 0.009, 0.016, 0.126, gold)
    for y in (-0.062, 0.062):
        box(0, y, 0.409, 0.008, 0.01, 0.126, gold)
    ball((0, -0.065, 0.462), (0.009, 0.006, 0.009), red)


def device():
    # Open bench prototype with copper field coils and a turquoise core.
    box(0, 0, 0.015, 0.46, 0.15, 0.029, dark, 0.003)
    bar((-0.217, 0, 0.1), (0.2, 0, 0.1), 0.041, teal)
    for i in range(11):
        x = -0.196 + i * 0.038
        ring((x, 0, 0.1), 0.055, 0.007, (1, 0, 0), gold if i % 3 == 0 else brass)
    bar((-0.17, 0, 0.169), (0.152, 0, 0.169), 0.008, light)
    for x in (-0.146, 0.146):
        box(x, 0, 0.079, 0.023, 0.085, 0.131, brass)
    ball((0.217, 0, 0.1), (0.022, 0.032, 0.032), light)


bench = group("support", table, (-2.22, -0.78, 0))
group("support", device, (-2.59, -0.517, 1.061), -0.3)
monitor = group("support", screen, (-2.35, -0.989, 1.502), -0.28)
group("support", mike, (-2.033, -0.414, 1.061))
radio = eight_radio.build(-1.655, -0.539, 1.061)
dark_dial = box(-1.516, -0.621, 1.181, 0.085, 0.003, 0.026, "#452025")
lamp = ball((-2.668, -1.007, 1.76), (0.036, 0.036, 0.034), "*#fdb447")


# A pastry plate with a stripe of cream underneath.
def pastry():
    disc(0, 0, 0, 0.209, 0.017, "#faf0c8")
    disc(0, 0, 0.017, 0.18, 0.124, "#6a2723")
    disc(0, 0, 0.067, 0.182, 0.021, "#ffb0ac")
    disc(0, 0, 0.132, 0.185, 0.021, "#fff6d5")
    for i in range(14):
        a = i * math.tau / 14
        x, y = 0.152 * math.cos(a), 0.152 * math.sin(a)
        ball((x, y, 0.155), (0.029, 0.029, 0.024), "#ffedcd")
        if not i % 2:
            ball((x, y, 0.181), (0.021,) * 3, "#da1838")
    disc(0, 0, 0.153, 0.012, 0.114, "#52d3cf")
    ball((0, 0, 0.287), (0.013, 0.012, 0.028), "*#ffb527")
    ball((0, -0.006, 0.282), (0.009, 0.009, 0.018), "*#fff4c9")


cake = group("birthday.cake", pastry)
crumbs = []
for i in range(25):
    a = math.tau * i / 25
    x, y = 0.15 * math.cos(a), 0.15 * math.sin(a)
    crumbs.append(
        (
            ball((0, 0, 0), (0.022, 0.018, 0.009), "#fff1c5" if i % 4 else "#ff9d98"),
            x,
            y,
        )
    )

# The brass safe from the shop now has a hollow interior and a working hinge.
gold = "#f4ae3f"
dark = "#392334"
brass = "#a35728"
glow = "*#bfffff"
teal = "#118593"


def vault():
    box(0, 0.35, 0.7, 1, 0.08, 1.4, dark)
    for s in (-1, 1):
        box(0.465 * s, 0.004, 0.7, 0.07, 0.63, 1.38, brass, 0.005)
        box(0, 0.004, 0.7 + s * 0.66, 1, 0.63, 0.08, brass, 0.005)
    box(0, -0.02, 0.592, 0.88, 0.586, 0.038, gold)
    box(0, -0.114, 0.637, 0.202, 0.164, 0.051, "#761e2e")


def present():
    """Engraved watch in the safe, later moved into the inventor’s palm."""
    p = (0, -0.182, 0.718)
    ball(p, (0.088, 0.017, 0.088), gold, 0.003)
    ring((0, -0.201, 0.718), 0.079, 0.004, (0, 1, 0), "#fff2a1")
    ring((0, -0.182, 0.824), 0.017, 0.005, (0, 1, 0), gold)
    disc(0, -0.182, 0.802, 0.012, 0.011, gold)
    for i, (text, width) in enumerate(
        [("To my", 0.067), ("darling", 0.093), ("Grandpa", 0.108)]
    ):
        t = letters("engraving", text, width, dark, depth=0.001)
        t.location = (0, -0.201, 0.746 - i * 0.028)


def door():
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


case = group("birthday.vault", vault)
present_case = group("birthday.engraved", present, parent=case)
pivot = group("birthday.hinge", lambda: None, (0.43, -0.4, 0), parent=case)
panel = group("birthday.door", door, (-0.43, 0.4, 0), parent=pivot)
bench_gun = group("birthday.restorer", emitter, (-1.475, -1.085, 1.16))
podium = group("birthday.bench", table, (0, -1.81, 0))
safe = V((0.025, -1.81, 1.061))
muzzle = V((-1.475, -1.085, 1.278))
disc(-1.475, -1.085, 1.062, 0.037, 0.155, brass)

beam = group("ray", bolt)
rings = [mesh(rtv02.torus((0, 0, 0), 0.09, 0.009, (0, 0, 1)), glow) for _ in range(3)]
for ob in beam.children_recursive + list(rings):
    ob.visible_shadow = False
# The same wool pocket as in the jewel shop. Big is still 4.6% scale.
pocket = group(
    "patch",
    lambda: (
        box(0, 0, -0.052, 0.137, 0.009, 0.11, "#3f4157", 0.002),
        box(0, -0.004, 0, 0.145, 0.012, 0.016, "#21243a", 0.001),
        ball((0, -0.009, -0.026), (0.008, 0.003, 0.008), gold),
    ),
)
TINY = 0.046
h = roti.build()
slim = thieves.build("slim")
big = thieves.build("big")
right = math.pi / 2
away = V((7, 0, 0))
walk = Stroll(
    h, (-1.01, 1.045, 0.007), (1.05, 1.045, 0.007), 778, 0.84, go=False, stop=False
)
haul = Stroll(slim, (3.75, 0, 0.008), (1.714, 0, 0.008), 0, 0.83)


def arm(h, a, m, k, wrist, pole):
    def size(n):
        j = h.joints[n + "." + k]
        return (V(j[1]) - V(j[0])).length

    p = m["arm." + k].translation
    hi, lo = kit.reach(p, wrist, size("arm"), size("fore"), pole)
    a["arm." + k], a["fore." + k] = hi, lo
    return (p + hi + lo - wrist).length


def tip(h, a, r, f, point, amount):
    direction = V((0.12, -0.57, -0.81)).normalized()
    palm = V((0, 0.81, -0.57))
    hands.shape(h, "R", point=1)
    rot = hands.turned(h, "R", direction, palm)
    for i in range(3):
        bone = f"index{i}.R"
        o, t, _ = h.joints[bone]
        if not i:
            offset = rot @ (V(o) - V(h.joints["hand.R"][0]))
        rot = rot @ h.bend[bone]
        offset += rot @ (V(t) - V(o))
    reach = dict(a)
    error = arm(h, reach, h.pose(f, a, r), "R", point - offset, (-0.85, 0.32, -0.64))
    if amount >= 0.999 and error > 0.003:
        print("Fingertip error", f, round(error, 3))
    reach = motion.wrist(h, reach, "R", direction, palm)
    return motion.mix(h, (a, r), (reach, r), amount)[0]


def screwdriver():
    disc(0, 0, -0.076, 0.023, 0.163, "#ef4e25")
    disc(0, 0, 0.063, 0.029, 0.026, "#ffb239")
    disc(0, 0, 0.089, 0.009, 0.197, "#d7e5df")
    box(0, 0, 0.289, 0.027, 0.005, 0.033, "#f8f6cd")


tool = things.make("driver", screwdriver)
things.give(slim, tool, "R", "fist")
watch = group("birthday.watch", present)
# Move the centre to the origin and tilt the engraving up into the light.
for ob in watch.children:
    ob.location += V((0, 0.182, -0.718))


def receiver():
    box(0, 0, 0, 0.756, 0.003, 0.417, "*#0b433e")
    # Incoming call, facing +Y like the radar.
    arc = [
        (-0.153, 0.016, -0.023),
        (-0.132, 0.016, 0.047),
        (-0.064, 0.016, 0.072),
        (0.064, 0.016, 0.072),
        (0.132, 0.016, 0.047),
        (0.153, 0.016, -0.023),
    ]
    for p, q in itertools.pairwise(arc):
        bar(p, q, 0.021, "*#fff09c")
    for s in (-1, 1):
        for x, z in [(0.132, 0.047), (0.064, 0.072)]:
            ball((s * x, 0.016, z), (0.021,) * 3, "*#fff09c")
        ball((s * 0.153, 0.016, -0.021), (0.051, 0.031, 0.038), "*#fff09c")
        for d in (0, 0.047):
            for a, b in [(-1, 0), (0, 1)]:
                bar(
                    (s * (0.237 + d - 0.023 * abs(a)), 0.016, 0.065 * a),
                    (s * (0.237 + d - 0.023 * abs(b)), 0.016, 0.065 * b),
                    0.007,
                    "*#9dffe5",
                )


call_icon = group("birthday.call", receiver, (0, 0.081, 0), parent=monitor)


def gift(f):
    key(call_icon, f, scale=(1 if f >= 910 else 0.00001,) * 3)
    key(call_icon, f, rotation_euler=(0, 0.053 * math.sin(f * 1.1), 0))
    scale = 0.046 + 0.954 * ease(f, 242, 259)
    key(case, f, location=safe if 235 <= f < 315 else away, scale=(scale,) * 3)
    key(present_case, f, scale=(1 if f < 315 else 0.0001,) * 3)
    key(pivot, f, rotation_euler=(0, 0, 1.98 * ease(f, 259, 284)))
    key(podium, f, location=(0, -1.81, 0) if 235 <= f < 315 else away)
    end = safe + V((-0.47 * scale, -0.25 * scale, 0.69 * scale))
    axis = (end - muzzle).normalized()
    orient = V((0, -1, 0)).rotation_difference(axis)
    key(
        bench_gun,
        f,
        rotation_euler=orient.to_euler(),
        location=muzzle - orient @ V((0, 0, 0.118)),
    )
    start = muzzle + axis * 0.27
    d = end - start
    rot = d.to_track_quat("Z", "Y").to_euler()
    active = 236 <= f <= 259
    key(
        beam,
        f,
        location=start,
        rotation_euler=rot,
        scale=(1, 1, d.length * ease(f, 235, 240)) if active else (0.00001,) * 3,
    )
    for i, ob in enumerate(rings):
        t = ((f + i * 3) % 10) / 10
        key(
            ob,
            f,
            location=start + d * t,
            rotation_euler=rot,
            scale=(0.38 + t,) * 3,
            hide_render=not active,
        )
    key(dark_dial, f, hide_render=f < 151)
    key(lamp, f, hide_render=f < 909 or (f - 909) % 17 > 10)
    key(tool, f, scale=(1 if 363 <= f < 416 else 0.00001,) * 3)
    key(cake, f, location=away)
    key(watch, f, location=away)
    eight_radio.press(radio, f, ease(f, 148, 152) - ease(f, 170, 174))


def host(f):
    a = motion.idle(h, f, f / 24)
    hands.shape(h, "R", open=0.7)
    hands.shape(h, "L", open=0.7)
    r = V()
    cold = scared = sad = down = left = 0
    if f < 315:
        yaw = 0
        pos = V((-1.625, -0.003, 0))
        raised = ease(f, 63, 109) - ease(f, 174, 188)
        glance = ease(f, 174, 198)
        cold = 0.84 - 0.73 * ease(f, 108, 148)
        down = 0.72 * (1 - glance)
        press = ease(f, 148, 152) - ease(f, 170, 174)
        a["spine"] = X(0.135 * raised)
        a["chest"] = X(0.235 * raised)
        a["head"] = Zt(-0.15 + 0.095 * math.sin(f * 0.06) + 1.2 * glance) @ X(
            0.47 - 0.25 * glance + 0.037 * math.sin(f * 0.13)
        )
        a["neck"] = Zt(0.57 * glance) @ X(0.2)
        left = 0.56 * glance
        tip_at = radio.top + V(
            (
                0,
                0,
                0.007
                - 0.014 * press
                + 0.084 * (1 - ease(f, 136, 148) + ease(f, 175, 182)),
            )
        )
        if f < 187:
            # Lift clear of the worktop before reaching out. Keep the fingertip
            # high as the camera leaves the button at the cut to the cake.
            reach = 1.0
            high = V((-0.24, -0.27, 1.352))
            target = high.lerp(tip_at - pos, ease(f, 82, 110))
            a = tip(h, a, r, f, target, reach)
        else:
            a = motion.touch(
                h,
                f,
                a,
                r,
                "R",
                (-0.25, -0.36, 1.38),
                amount=0.74,
                point_way=(0.15, -1, 0.4),
            )
    elif f < 488:
        pos = V((-0.407, -0.903, 0.006))
        yaw = 0.196
        glance = ease(f, 346, 363)
        cold = 0.28 + 0.64 * glance
        scared = 0.51 * (1 - glance)
        left = 0.68 * glance
        down = 0.66 * (1 - glance)
        a["head"] = (
            Zt(-0.27 + 1.01 * glance)
            @ X(0.455 - 0.32 * glance)
            @ Yt(0.12 * math.sin(0.136 * f))
        )
        hands.shape(h, "R", open=0.97)
        wrist = V((-0.171, -0.354, 1.392 + 0.064 * ease(f, 315, 331)))
        arm(h, a, h.pose(f, a, r), "R", wrist, (-0.8, 0.45, -1))
        a = motion.wrist(h, a, "R", (0, -0.88, 0.475), (0, 0.475, 0.88))
    elif f < 662:
        pos = V((0.31, 0.921, 0.01))
        yaw = 0.56
        offer = ease(f, 518, 545) - ease(f, 581, 611)
        shock = ease(f, 606, 627)
        cold = 0.53 * (1 - ease(f, 499, 530))
        scared = 0.83 * shock
        left = 0.43
        a["head"] = (
            Zt(0.345 + 0.22 * shock)
            @ X(0.06 + 0.22 * offer + 0.045 * math.sin(f * 0.17))
            @ Yt(0.105 * offer)
        )
        a = motion.touch(
            h,
            f,
            a,
            r,
            "L",
            (0.25, -0.616, 1.036),
            amount=offer,
            point_way=(0.31, -0.85, 0.18),
            palm=(0, 0, 1),
        )
    elif f < 730:
        pos = V((0.323 + slide, -0.316, 0.008))
        yaw = 2.175
        wipe = ease(f, 673, 709)
        sink = ease(f, 663, 677) - ease(f, 709, 729)
        sad = 0.91
        down = 0.62
        a["head"] = X(0.54 - 0.10 * wipe)
        r.z = -0.337 * sink
        a.update(motion.planted(h, r))
        a["chest"] = X(0.18 + 0.64 * sink)
        a["spine"] = X(0.12 + 0.63 * sink)
        touch = V((0.84 + slide, 0.177 - 0.365 * wipe, 0.534))
        a = motion.touch(
            h,
            f,
            a,
            r,
            "R",
            where(pos, yaw).inverted() @ touch,
            amount=sink,
            point_way=(0.0, -0.72, -0.83),
            palm=(0, 0.7, -0.6),
        )
    elif 778 <= f < 843:
        a, r, pos, yaw = walk.at(f)
        a["head"] = Zt(-0.845) @ X(0.397)
        down = 0.63
        sad = 0.59
    else:
        white = f < 778
        pos = V((-0.673 if white else 0.702, 0, 0))
        yaw = right if white else -right
        a, r = lab.seat_pose(h, f)
        phase = f - (730 if white else 843)
        push = 1 - ease(phase, 25, 44)
        call = ease(f, 911, 928)
        a["spine"] = X(0.245 * push)
        a["chest"] = X(0.09 + 0.33 * push)
        a["head"] = Zt(-0.11 + 0.18 * math.sin(phase * 0.09) + 0.64 * call) @ X(
            0.476 - 0.58 * call + 0.025 * math.sin(f * 0.21)
        )
        sad = 0.44 + 0.45 * ease(f, 881, 904) - 0.67 * call
        down = 0.66 * (1 - call)
        scared = 0.51 * call
        piece = pawn if white else knight
        target = where(pos, yaw).inverted() @ piece + V(
            (0, 0.019, 0.061 if white else 0.082)
        )
        target.z += 0.105 * (1 - ease(phase, 0, 9) + ease(phase, 24, 34))
        if white:
            a = tip(h, a, r, f, target, push)
        else:
            # Close around the neck of the knight and lift it clear of its own pawns.
            grip = ease(phase, 1, 9) - ease(phase, 24, 33)
            hands.shape(
                h, "R", hold=0.53 * grip, fist=0.35 * grip, open=0.73 * (1 - grip)
            )
            b = dict(a)
            wrist = target + V((-0.034, 0.042, 0.114))
            arm(h, b, h.pose(f, a, r), "R", wrist, (-0.85, 0.32, -0.64))
            b = motion.wrist(h, b, "R", (0, -0.52, -0.855), (0.62, 0.67, -0.41))
            a = motion.mix(h, (a, r), (b, r), push)[0]
    h.face.set(f, cold=cold, scared=scared, sad=sad, down=down, left=left)
    # The eyebrows soften when he thinks Slim will take Black.
    for side in ("R", "L"):
        brow = h.face.parts["brow." + side].data.shape_keys.key_blocks["sad"]
        brow.value = sad + 0.475 * (ease(f, 508, 534) - ease(f, 589, 609))
        brow.keyframe_insert("value", frame=f)
    m, w = put(h, f, a, r, pos, yaw)
    if 315 <= f < 488:
        hand = w @ m["hand.R"] @ h.rest["hand.R"].inverted()
        o, v, _, normal, size, _ = h.grids["R"]
        cen = hand @ (o + size * (0.099 * v + 0.044 * normal))
        key(watch, f, location=cen, rotation_euler=(-2.068, 0, yaw))


def robber(f, seat):
    a = motion.idle(slim, f, f / 24)
    for k in ("R", "L"):
        hands.shape(slim, k, open=0.85)
    r = V()
    if f < 488:
        pos = V((1.544 if 235 <= f < 315 else 0.76, -0.739, 0.008))
        yaw = -0.393
        a["head"] = Zt(-0.461) @ X(-0.11 + 0.096 * math.sin(f * 0.2))
        if f < 315:
            level = 1.061 + 0.072 * ease(f, 188, 209)
            key(cake, f, location=where(pos, yaw) @ V((0, -0.417, level)))
            m = slim.pose(f, a, r)
            for s, k in thieves.SIDES:
                arm(slim, a, m, k, V((s * 0.19, -0.349, level - 0.022)), (s, 0.3, -1))
                a = motion.wrist(slim, a, k, (-s * 0.618, -0.8, 0), (0, 0, 1))
        elif f < 416:
            offer = ease(f, 362, 381)
            hands.shape(slim, "R", held=1)
            a = motion.touch(
                slim,
                f,
                a,
                r,
                "R",
                (-0.346, -0.553, 1.215 + 0.222 * offer + 0.031 * math.sin(f * 0.42)),
                point_way=(-0.364, -0.927, 0.072),
                palm=(0.904, -0.356, 0),
            )
    else:
        if f < 590:
            pos = V((1.714, 0, 0.008))
            yaw = -0.89
            a["head"] = Zt(-0.45) @ X(0.36 - 0.55 * ease(f, 495, 518))
            a = motion.touch(
                slim,
                f,
                a,
                r,
                "R",
                (-0.211, -0.612, 1.136),
                amount=ease(f, 488, 506),
                point_way=(0.43, -0.65, -0.48),
            )
            hands.shape(slim, "R", point=1)
        else:
            a, r, pos, _ = haul.at(haul.b + 609 - f)
            yaw = -right
            a["head"] = Zt(0.869) @ X(-0.096 + 0.082 * math.sin(0.26 * f))
            m = slim.pose(f, a, r)
            for s, k in thieves.SIDES:
                destination = where(pos, yaw).inverted() @ (
                    seat + V((0.397, -s * 0.228, 1.167))
                )
                arm(slim, a, m, k, destination, (s, 0.25, -1))
                a = motion.wrist(slim, a, k, (0, -0.77, 0.67), (-s, 0, 0))
                hands.shape(slim, k, hold=0.81)
    m, w = put(slim, f, a, r, pos, yaw)
    outer = w @ m["chest"] @ slim.rest["chest"].inverted()
    lip = outer @ (slim.pocket + V((0, -0.041, 0)))
    key(pocket, f, location=lip, rotation_euler=outer.to_euler())
    thieves.glasses(big, 1)
    b = motion.idle(big, f, f / 24)
    wave = ease(f, 428, 448) - ease(f, 469, 482)
    b["head"] = Zt(0.55 * math.sin(f * 0.162)) @ X(-0.141 + 0.151 * math.sin(f * 0.21))
    for s, k in thieves.SIDES:
        b["arm." + k] = (s * 0.85, 0, -0.77 + 1.46 * wave)
        b["fore." + k] = (
            s * 0.49,
            -0.16,
            -0.6 + 1.78 * wave + 0.146 * math.sin(0.47 * f),
        )
    big.face.set(f, scared=wave)
    at = outer @ (slim.pocket + V((0.025, -0.014, -0.045 + 0.006 * wave)))
    put(big, f, b, V(), at, outer.to_euler().z, TINY)
    return at + V((0, 0, 0.068))


frames = list(span(want, stop))
for f in frames:
    gift(f)
    lift = ease(f, 599, 615) if f < 662 else 0
    travel = haul.at(haul.b + 609 - f)[2].x - 1.714 if 609 <= f < 662 else 0
    slide = 0.58 if 662 <= f < 730 else 0
    seat = V((0.839 + slide + travel, 0, 0.008 + 0.179 * lift))
    key(chair, f, location=seat)
    for crumb, x, y in crumbs:
        key(
            crumb,
            f,
            location=seat + V((x, y, 0.511 - 0.244 * y * y)),
            hide_render=not (662 <= f < 675 + 32 * (0.158 - y) / 0.315),
        )
    pawn = lab.square("e2").lerp(lab.square("e4"), ease(f, 739, 754))
    knight = lab.square("g8").lerp(lab.square("f6"), ease(f, 852, 867))
    knight.z += 0.083 * math.sin(math.pi * ease(f, 852, 867))
    key(pieces["e2"], f, location=pawn)
    key(pieces["g8"], f, location=knight)
    host(f)
    if 187 <= f < 662:
        tiny = robber(f, seat)
    else:
        for actor in (slim, big):
            key(actor.rig, f, location=away)
        key(pocket, f, location=away)
    # Frames 1–186 · Roti tests his invention.
    if f < 134:
        t = ease(f, 1, 132)
        shot(
            cam,
            f,
            (-0.451 - 0.196 * t, -2.962 + 0.987 * t, 1.951 - 0.185 * t),
            (-1.731, 0.005 - 0.284 * t, 1.484 + 0.055 * t),
            42 - 2 * t,
        )
    elif f < 187:
        shot(
            cam,
            f,
            (-1.576, -1.298, 1.527),
            (-1.685, -0.529, 1.153),
            54 + 7 * ease(f, 134, 176),
        )
    # 187–487 · An engraved present and one overlooked accomplice.
    elif f < 235:
        shot(
            cam,
            f,
            (-0.486, -2.985, 1.456),
            (0.672, -0.904, 1.425),
            52 + 8 * ease(f, 187, 234),
        )
    elif f < 279:
        t = ease(f, 246, 272)
        shot(
            cam,
            f,
            (-1.021, -5.514, 1.912 + 0.26 * t),
            (-0.346 + 0.32 * t, -1.737, 1.387 + 0.344 * t),
            36,
        )
    elif f < 315:
        t = ease(f, 279, 314)
        shot(
            cam,
            f,
            (-0.212, -3.024 + 0.447 * t, 1.868),
            (0.025, -1.987, 1.79),
            57 + 7 * t,
        )
    elif f < 363:
        shot(
            cam,
            f,
            (0.083, -2.627, 1.827),
            (-0.415, -1.013, 1.664),
            54 + 4 * ease(f, 315, 362),
        )
    elif f < 416:
        shot(cam, f, (-0.191, -2.504, 1.596), (0.585, -0.986, 1.448), 49)
    elif f < 488:
        t = ease(f, 416, 445)
        shot(cam, f, tiny + V((-0.126 + 0.048 * t, -0.471 + 0.21 * t, 0.042)), tiny, 58)
    # 488–729 · Same empty chair, two wildly different intentions.
    elif f < 536:
        shot(
            cam,
            f,
            (-0.532, -3.409, 1.76),
            (1.023, 0.211, 1.115),
            37 + 3 * ease(f, 488, 535),
        )
    elif f < 590:
        shot(cam, f, (1.455, -0.877, 1.682), (0.348, 0.81, 1.682), 57)
    elif f < 662:
        shot(cam, f, (0.47, -4.36, 1.58), (1.042 + 0.738 * travel, 0.167, 1.022), 41)
    elif f < 730:
        shot(
            cam,
            f,
            (-0.347 + slide, 1.275, 1.776),
            (0.741 + slide, -0.105, 0.697),
            49 - 7 * ease(f, 687, 726),
        )
    # 730–938 · Echo the two move close-ups from scene 804.
    elif f < 778:
        shot(cam, f, (0.359, -1.118, 1.486), (-0.191, -0.017, 0.943), 53)
    elif f < 843:
        shot(
            cam,
            f,
            (-0.132, -4.467, 1.37),
            (-0.147 + 0.324 * ease(f, 778, 837), 0.46, 1.066),
            40,
        )
    elif f < 891:
        shot(cam, f, (-0.28, -1.167, 1.47), (0.179, -0.083, 0.957), 53)
    elif f >= 918:
        shot(
            cam,
            f,
            (-2.113, 0.364, 1.763),
            (-2.35, -0.989, 1.508),
            48 + 6 * ease(f, 918, 938),
        )
    else:
        t = ease(f, 891, 922)
        shot(
            cam,
            f,
            (-0.917, -2.69 - 1.738 * t, 1.514),
            (0.572 - 1.238 * t, 0.082 - 0.32 * t, 1.312 - 0.116 * t),
            57 - 24 * t,
        )
for actor, centres in (
    (h, (36, 91, 184, 353, 522, 606, 712, 817, 897)),
    (slim, (223, 378, 515, 614)),
    (big, (435, 476)),
):
    for center in centres:
        motion.blink(actor.face, center)
for row, actor, beat in [
    (2, slim, 112),
    (5, h, 121),
    (6, slim, 122),
    (8, slim, 130),
    (9, h, 131),
    (10, slim, 132),
]:
    motion.speak(
        actor.face,
        json.loads((base / "v4/en" / f"line{row}.json").read_text())["letters"],
        cuts[beat] + 3,
    )
jumps(cam, cam.data)
if not want or (want and "-" in want[0]):
    draft_review.review(
        out, "birthday", frames, {"roti": h, "slim": slim, "big": big}, cam
    )
render(out, stop, [], want)
