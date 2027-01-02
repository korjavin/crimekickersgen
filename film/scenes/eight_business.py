"""The stolen shrink ray and the confession. Blender -- DIR deal|revenge [half] [frames].
Each side of the phone call has a separate strip, intercut in eight_cut.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s09_common import X, Zt, parse, put, seated, span

import hands
import kit
import motion
from heroes import rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_crate, eight_receiver
from sets.eight_brand import logo
from sets.eight_lab import ball, box, disc, mesh
from sets.eight_office import blue, clerk, family, gold, ink, led, owner, red, walls
from sets.home import group
from sets.vehicles import letters

out, part, half, want = parse(sys.argv, ("deal", "revenge"))
back = part == "revenge"
ranges = (
    [(5658, 5717), (5794, 6046), (6110, 6207), (6249, 6537)]
    if back
    else [(1841, 2303), (2399, 2436), (2734, 2761), (3372, 3419), (3468, 3587)]
)
timeline = [i for a, b in ranges for i in range(a, b + 1)]
stop = len(timeline)
frames = list(span(want, stop))
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#151931")
sc.render.dither_intensity = 0
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.43, 0.57, -1), 2.65)
cam = kit.camera((0, -4, 1.3), (0, 0, 1.3), 45)
walls()
box(0, 0, 3.8, 14, 14, 0.12, ink)
for x in (-3, 0, 3):
    box(x, 0, 3.72, 1.38, 1, 0.022, led)


def label(t, x, y, z, w, c):
    o = letters("letters", t, w, c, depth=0.001, slant=0)
    o.location = (x, y, z)


paper = "*#ffefcc"
box(-1.92, 3.376, 2.29, 2.004, 0.095, 0.805, paper, 0.01)
logo((-1.92, 3.319, 2.29), 1.90)
office = -1.42


def desk():
    box(0, -0.685, 0.73, 1.78, 0.57, 0.084, "#502340", 0.009)
    box(0, -0.955, 0.709, 1.78, 0.041, 0.045, gold)
    box(0, -0.84, 0.352, 1.68, 0.125, 0.675, blue)
    for s in (-1, 1):
        box(s * 0.8, -0.645, 0.36, 0.13, 0.485, 0.72, ink)
    box(0, -0.911, 0.384, 0.674, 0.022, 0.268, paper, 0.004)
    logo((0, -0.927, 0.384), 0.63)


group("support", desk, (office, 0, 0))


def chair():
    box(0, 0.224, 0.98, 0.69, 0.147, 1.18, ink, 0.012)
    box(0, 0.139, 0.98, 0.604, 0.042, 1.1, "#752733")
    box(0, 0.02, 0.473, 0.68, 0.48, 0.08, red)
    for side in (-1, 1):
        box(side * 0.348, 0.16, 1.203, 0.048, 0.122, 0.468, gold, 0.004)
        box(side * 0.348, 0.093, 1.203, 0.052, 0.034, 0.392, "#863235")
    disc(0, 0, 0.044, 0.058, 0.4, gold)
    disc(0, 0, 0, 0.29, 0.05, ink)


seat = group("seat", chair)
portrait = group("family", family)
pens = []
for i in range(3):

    def pen(i=i):
        disc(0, 0, 0, 0.015, 0.221, [gold, red, led][i])
        disc(0, 0, 0.221, 0.016, 0.018, "#fe9089")
        ball((0, 0, -0.009), (0.014, 0.014, 0.025), "#fff4c0")

    pens.append(group("pen", pen))
disc(-2.01, -0.656, 0.77, 0.081, 0.127, ink)
disc(-2.01, -0.656, 0.895, 0.081, 0.012, gold)

# The casing, coils and turquoise glass match the street model. Nameplate faces -Y.
nozzle = V((-1.064, -0.495, 0.987))


def emitter():
    box(0, 0, -0.106, 0.054, 0.044, 0.183, ink, 0.004)
    box(0, 0, -0.193, 0.104, 0.074, 0.022, gold, 0.003)
    ball((0.018, 0, 0), (0.173, 0.084, 0.085), "#118593", 0.004)
    for x, r, c in [
        (-0.124, 0.049, gold),
        (0.132, 0.073, "#a35728"),
        (0.151, 0.065, gold),
        (0.196, 0.05, "#118593"),
        (0.226, 0.06, gold),
        (0.235, 0.042, led),
    ]:
        ball((x, 0, 0), (0.016 if x != 0.196 else 0.064, r, r), c, 0.002)
    for i in range(3):
        mesh(rtv02.torus((0.166 + 0.021 * i, 0, 0), 0.051, 0.004, (1, 0, 0)), led)
    for s in (-1, 1):
        for d in (-1, 1):
            mesh(
                kit.tube(
                    [
                        (-0.082, d * 0.058, s * 0.053, 0.006, 0.006),
                        (0.116, d * 0.058, s * 0.053, 0.006, 0.006),
                    ],
                    wide=(0, 1, 0),
                ),
                lab_light,
            )
    box(-0.007, -0.077, 0, 0.199, 0.019, 0.09, ink, 0.002)
    label("ROTI", -0.007, -0.089, 0, 0.132, "*#ffdf55")
    disc(-0.064, 0, 0.065, 0.037, 0.017, ink)
    disc(-0.064, 0, 0.082, 0.028, 0.019, "*#ff5349")


def decal():
    box(0, 0, 0, 0.187, 0.005, 0.081, paper, 0.001)
    logo((0, -0.004, 0), 0.177)


lab_light = "*#ffdf71"
gun = group("emitter", emitter)
sticker = group("sticker", decal)
box(nozzle.x, nozzle.y, 0.778, 0.218, 0.153, 0.012, ink)
disc(nozzle.x, nozzle.y, 0.783, 0.064, 0.006, gold)
portrait.location = (-1.736, -0.744, 0.775)
portrait.rotation_euler.z = 0.108
for i, p in enumerate(pens):
    p.location = (-2.012 + 0.036 * (i - 1), -0.668, 0.814)
    p.rotation_euler.y = 0.13 * (i - 1)


def vault():
    box(0, 0, 0.391, 0.727, 0.512, 0.782, "#313951", 0.012)
    box(0, -0.261, 0.391, 0.683, 0.048, 0.721, gold, 0.006)
    box(0, -0.294, 0.391, 0.633, 0.032, 0.673, ink, 0.004)
    box(0, -0.315, 0.391, 0.557, 0.026, 0.605, "#445574")
    for s in (-1, 1):
        for j in range(5):
            ball((s * 0.299, -0.311, 0.116 + j * 0.137), (0.012, 0.009, 0.012), gold)
        box(0.299, -0.327, 0.391 + s * 0.18, 0.069, 0.061, 0.116, gold, 0.004)
    for r, y, col in [
        (0.191, -0.337, ink),
        (0.178, -0.352, gold),
        (0.154, -0.364, blue),
    ]:
        ball((0, y, 0.442), (r, 0.026, r), col)
    mesh(rtv02.torus((0, -0.421, 0.442), 0.131, 0.018, (0, 1, 0)), gold, 0.004)
    for j in range(5):
        a = j * math.tau / 5
        mesh(
            kit.tube(
                [
                    (0, -0.421, 0.442, 0.014, 0.014),
                    (
                        0.129 * math.cos(a),
                        -0.421,
                        0.442 + 0.129 * math.sin(a),
                        0.014,
                        0.014,
                    ),
                ],
                wide=(0, 1, 0),
            ),
            gold,
        )
    ball((0, -0.411, 0.442), (0.057, 0.061, 0.057), "#ffeb8f", 0.003)
    label("1 t", 0, -0.331, 0.162, 0.126, paper)
    for s in (-1, 1):
        box(s * 0.138, 0, 0.819, 0.041, 0.046, 0.086, gold, 0.003)
    box(0, 0, 0.87, 0.321, 0.046, 0.044, gold, 0.003)


def bolt():
    for radius, c in [(0.023, "*#00b9fe"), (0.011, "*#f8ffed")]:
        mesh(
            kit.stack(
                [(0, 0, radius, -radius, radius), (1, 0, radius, -radius, radius)],
                n=4,
                power=2,
            ),
            c,
        )


h = owner()
actors = {"owner": h}
if back:
    bot = rtv02.build()
    eight_receiver.build(bot)
    rtv02.crisp(bot)
    actors["robot"] = bot
    crate, shutter = eight_crate.build()

    def trolley():
        box(0, 0, -0.025, 1.576, 1.834, 0.05, "#526078")
        for x in (-0.54, 0.54):
            for y in (-0.776, 0.776):
                ball((x, y, -0.097), (0.062, 0.04, 0.062), ink)

    group("trolley", trolley, parent=crate)
else:
    helper = clerk(standing=True)
    parcel = group("safe", vault)
    base_safe = V((0.52, -0.495, 0.736))
    box(0.52, -0.495, 0.7, 1.02, 0.736, 0.072, ink, 0.005)
    for x in (0.141, 0.899):
        for y in (-0.764, -0.226):
            disc(x, y, 0.111, 0.038, 0.574, blue)
            ball((x, y, 0.071), (0.066, 0.046, 0.071), gold)
        box(x, -0.495, 0.154, 0.082, 0.632, 0.064, gold)

    def pocket():
        box(0.109, -0.186, 1.065, 0.132, 0.013, 0.126, "#6393af", 0.002)
        box(0.109, -0.192, 1.123, 0.14, 0.012, 0.021, "#385478", 0.002)
        ball((0.109, -0.2, 1.094), (0.009, 0.004, 0.009), gold)

    group("pocket", pocket, parent=helper.root)
    ray = group("ray", bolt)
    rings = [
        mesh(rtv02.torus((0, 0, 0), 0.09, 0.008, (1, 0, 0)), led) for j in range(3)
    ]
    for obj in ray.children_recursive + list(rings):
        obj.visible_shadow = False

base = root.parent / "out/film8"


def speech(n):
    path = base / f"v4/en/line{n}.json"
    if not path.exists():
        path = base / f"board/line{n}.json"
    return json.loads(path.read_text())["letters"]


for _, start, _, name in json.loads((base / "cut2/plan.json").read_text()):
    if start in timeline and name in {
        f"line{i}" for i in (22, 24, 29, 35, 38, 76, 82, 85, 87, 89)
    }:
        motion.speak(h.face, speech(int(name[4:])), timeline.index(start) + 4)
for i in range(42, stop, 103):
    motion.blink(h.face, i)
words = speech(37)


def arm(hero, f, a, r, side, wrist, pole):
    def length(k):
        x, y, _ = hero.joints[k + "." + side]
        return (V(y) - V(x)).length

    p = hero.pose(f, a, r)["arm." + side].translation
    hi, lo = kit.reach(p, wrist, length("arm"), length("fore"), pole)
    a["arm." + side] = hi
    a["fore." + side] = lo
    if (p + hi + lo - wrist).length > 0.004:
        print("short reach", f, side, round((p + hi + lo - wrist).length, 3))


def clerk_at(f, g, e):
    # Set down the gun and turn to present the safe. He lifts it by its brass handle.
    arrive = e(1843, 1889)
    place = e(1888, 1916)
    return_to_safe = e(1927, 1983)
    lift = e(2125, 2159)
    tuck = e(2158, 2173)
    release = e(2170, 2183)
    late = e(2256, 2399)
    shrink = e(2078, 2115)
    scale = 1 - 0.92 * shrink
    root_pos = V(
        (
            0.02 - 0.702 * arrive + 1.031 * return_to_safe + 1.18 * late,
            0.034 + 0.312 * late,
            0.009
            * abs(math.sin(arrive * math.tau * 2 + return_to_safe * math.tau * 3)),
        )
    )
    yaw = -0.52 * (1 - return_to_safe) - 0.78 * late
    key(helper.root, f, location=root_pos, rotation_euler=(0, 0, yaw))
    key(
        helper.head,
        f,
        rotation_euler=(
            0.26 + 0.18 * shrink - 0.61 * late,
            0.054 * math.sin(0.076 * f),
            -0.32 + 0.53 * lift + 0.55 * e(3510, 3550),
        ),
    )
    lip = any(c.lower() in "aeiou" and a < (g - 3471) / 24 < b for c, a, b in words)
    key(
        helper.mouth,
        f,
        scale=(0.035, 0.008, 0.007 + 0.02 * lip + 0.012 * (shrink - lift)),
    )
    position = nozzle + V(
        (0.702 * (1 - arrive), 0.16 * (1 - place), 0.189 * (1 - place))
    )
    key(gun, f, location=position)
    destination = root_pos + V((0.109, -0.145, 1.171 - 0.117 * tuck))
    safe = base_safe.lerp(destination, lift)
    safe.z += 0.161 * math.sin(lift * math.pi)
    key(parcel, f, location=safe, scale=(scale,) * 3)
    for side in (-1, 1):
        wrist = V((side * 0.227, -0.128, 0.858))
        tip = wrist + V((0, -0.032, -0.137))
        if side == -1:
            hold = 1 - e(1915, 1934)
            end = Zt(-yaw) @ (position - root_pos) + V((0, 0.008, -0.104))
            wrist = wrist.lerp(end + V((-0.059, 0.104, 0.008)), hold)
            tip = tip.lerp(end, hold)
        else:
            amount = e(2103, 2124) - release
            end = Zt(-yaw) @ (safe - root_pos) + V((0.009, -0.005, 0.87 * scale))
            wrist = wrist.lerp(end + V((0.097, 0.058, 0.049)), amount)
            tip = tip.lerp(end, amount)
        helper.arm(f, side, (side * 0.28, -0.091, 1.035 + 0.072 * lift), wrist, tip)
    power = e(2055, 2061) - e(2110, 2119)
    start = nozzle + V((0.236, 0, 0))
    target = base_safe + V((-0.348 * scale, 0, 0.391 * scale))
    direct = target - start
    key(
        ray,
        f,
        location=start,
        rotation_euler=V((0, 0, 1)).rotation_difference(direct).to_euler(),
        scale=(power, power, direct.length * power),
    )
    for j, o in enumerate(rings):
        t = e(2057 + 4 * j, 2082 + 10 * j)
        size = power * (0.35 + 1.02 * t)
        key(o, f, location=start.lerp(target, t), scale=(size,) * 3)


def boss_at(f, g, e):
    turn = (
        e(1853, 1896)
        - e(2195, 2255)
        + e(3490, 3541)
        - e(3542, 3584)
        + e(5794, 5848)
        - e(5904, 5953)
    )
    alarm = e(5848, 5906) - e(6456, 6490)
    threat = e(6110, 6148) - e(6279, 6332)
    point = e(6490, 6529)
    reach = e(1946, 1995) - e(2086, 2124)
    apply = e(2160, 2185) - e(2228, 2254)
    deal = apply + reach
    cover = e(2196, 2228)
    sticker_pos = nozzle + V(
        (
            -0.007 - 0.145 * (1 - cover),
            -0.096 - 0.023 * (1 - cover),
            0.105 * (1 - cover),
        )
    )
    key(
        sticker,
        f,
        location=sticker_pos,
        rotation_euler=(0, -0.28 * (1 - cover), 0),
        scale=(float(g >= 2184),) * 3,
    )
    a, r = seated(h, motion.idle(h, f, f / 24), 0.495, 0.19)
    a["chest"] = Zt(0.12 * turn) @ X(0.274 * deal + 0.274 * apply + 0.098 * alarm)
    a["spine"] = X(0.236 * deal + 0.232 * apply + 0.043 * alarm)
    a["head"] = Zt(
        0.876 * turn - 0.71 * threat + 0.76 * point + 0.052 * math.sin(f * 0.085)
    ) @ X(
        0.068 + 0.045 * math.sin(f * 0.15) + 0.36 * deal - 0.179 * alarm - 0.09 * threat
    )
    for sign, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=0.58)
        a["arm." + k] = (sign * 0.245, -0.287, -1)
        a["fore." + k] = (sign * 0.048, -1, 0.458)
        a = motion.wrist(h, a, k, (0, -1, 0.145), (-sign * 0.46, 0, -1))
        surrender = e(5950, 6002) - e(6433, 6487)
        if surrender:
            a = motion.touch(
                h,
                f,
                a,
                r,
                k,
                (sign * 0.242, -0.352, 1.185 + 0.082 * math.sin(g * 0.154)),
                surrender,
                (sign * 0.15, -0.43, 1),
                (sign, 0.39, -1),
                (0, -1, -0.28),
            )
    if deal:
        hands.shape(h, "L", point=reach, hold=0.33 * apply)
        target = nozzle + V(
            (-0.033, 0.007, 0.121 + 0.049 * (1 - e(1978, 1994) + e(2070, 2086)))
        )
        offset = V((-0.013, 0.112, 0.147))
        if apply:
            target = sticker_pos + V((-0.085, -0.026, 0.023))
            offset = V((-0.064, 0.114, 0.096))
        b = dict(a)
        arm(h, f, b, r, "L", target + offset - V((office, 0, 0)), (0.63, -0.17, -1))
        b = motion.wrist(h, b, "L", -offset, (0, 0.85, -0.44))
        a = motion.mix(h, (a, r), (b, r), deal)[0]
    if point:
        hands.shape(h, "L", point=point)
        a = motion.touch(
            h,
            f,
            a,
            r,
            "L",
            (0.79, -0.193, 1.145),
            point,
            (1, -0.1, 0.06),
            (0, 0.2, -1),
            (0, 0, -1),
        )
    h.face.set(
        f,
        scared=0.94 * alarm,
        cold=0.43 * deal,
        shout=0.48 * (e(6158, 6171) - e(6186, 6207)),
    )
    put(h, f, a, r, (office, 0, 0), 0)


def robot_at(f, g, e):
    delivered = 2.675 - 1.29 * e(5658, 5703)
    key(crate, f, location=(delivered, 0.924, 0.16))
    key(shutter, f, location=(-0.715, 0, 2.42 * e(5794, 5813)))
    walk = e(5805, 5897)
    yaw = -math.pi / 2 * (1 - e(5865, 5903))
    loc = V(
        (
            delivered - (1.385 - office) * walk,
            0.924 - 0.119 * e(5858, 5899),
            0.16 * (1 - e(5833, 5843)),
        )
    )
    b = dict(bot.hang)
    steps, r = motion.walk(bot, f, 2.97 * walk, 0.471)
    b, r = motion.mix(bot, (b, V()), (steps, r), e(5805, 5819) - e(5870, 5898))
    # Forearms bracket the chair. His right glove rises beside the owner's face.
    clamp = e(5883, 5928) - e(6442, 6470)
    squeeze = e(5910, 5927) - e(6443, 6459)
    warn = e(6106, 6146) - e(6279, 6331)
    bend = e(5885, 5903) - e(6470, 6489)
    if bend:
        r.z -= 0.127 * bend
        b.update(motion.planted(bot, r, knees=(0, -1, 0)))
        b["chest"] = X(0.182 * bend)
        b["spine"] = X(0.151 * bend)
    b["head"] = X(0.112 + 0.27 * clamp + 0.074 * math.sin(f * 0.12))
    for sign, k in ((1, "L"), (-1, "R")):
        gesture = warn if k == "R" else 0
        rtv02.grip(bot, k, 0.13 * squeeze - 1.07 * gesture)
        if clamp:
            goal = V((sign * (0.658 - 0.189 * squeeze), -0.566, 1.278))
            goal = goal.lerp(V((-0.484, -0.716, 1.539)), gesture)
            # Clear the upholstered edge before the open palm comes forward.
            goal.x += sign * 0.047 * math.sin(math.pi * gesture)
            pose = dict(b)
            arm(bot, f, pose, r, k, goal, (sign, 0.48, -0.56))
            axis = V((-0.18 * sign, -1, -0.32)).lerp(V((0.809, -0.91, -0.542)), gesture)
            pose["hand." + k] = (
                V((0, 0, -1)).rotation_difference(axis) @ bot.hang["hand." + k]
            )
            b = motion.mix(bot, (b, r), (pose, r), clamp)[0]
    put(bot, f, b, r, loc, yaw)
    rtv02.scan(bot, f, glow=0.85, spot=0.22 * math.sin(f * 0.075), point=1)


key(seat, 1, location=(office, 0, 0))
for f in frames:
    g = timeline[f - 1]

    def e(a, b, g=g):
        return ease(g, a, b)

    boss_at(f, g, e)
    if back:
        key(gun, f, location=nozzle)
        robot_at(f, g, e)
    else:
        clerk_at(f, g, e)

    def view(pos, target, lens=45, f=f):
        shot(cam, f, pos, target, lens)

    def face():
        view((office + 0.17, -1.37, 1.47), (office, -0.08, 1.37), 45)

    if g < 1918:
        view((-0.5, -3.874 + 0.47 * e(1841, 1917), 1.59), (-0.86, -0.14, 1.13), 38)
    elif g < 1970:
        view((-1.128, -1.342, 1.086), (-1.038, -0.502, 0.992), 56)
    elif g < 1995:
        view((-1.396, -1.47, 1.332), (-1.094, -0.495, 1.026), 54)
    elif g < 2124:
        view((-0.06, -4.29, 1.486), (-0.361, -0.341, 1.125), 39 + 3 * e(2055, 2119))
    elif g < 2184:
        view(
            (0.528, -1.749, 1.392),
            (0.439, -0.254, 0.927 + 0.221 * e(2124, 2158)),
            43 + 17 * e(2140, 2179),
        )
    elif g < 2256:
        view(
            (-1.124, -1.346, 1.044), (-1.092, -0.54, 1.031 - 0.041 * e(2191, 2229)), 59
        )
    elif g < 3468:
        face()
    elif g < 3540:
        view((0.81, -0.986, 1.628), (1.51, 0.35, 1.49), 52)
    elif g < 5658:
        face()
    elif g < 5794:
        view((-3.75, -5.51, 1.97), (-0.07, 0.2, 1.238), 38)
    elif g < 5849:
        view((-2.31, -4.18, 1.31), (1.023 - 0.43 * e(5805, 5849), 0.824, 1.244), 38)
    elif g < 5900:
        view((-0.398, -3.548, 1.565), (-0.873, 0.369, 1.257), 40)
    elif g < 5929:
        view((-0.492, -1.294, 1.47), (-1.088, 0.141, 1.231), 58)
    elif g < 5973:
        view((-2.793, -1.474, 1.369), (-1.784, 0.086, 1.237), 53)
    elif g < 6110:
        face()
    elif g < 6158:
        view((-2.624, -2.682, 1.433), (-1.595, 0.295, 1.477), 44)
    elif g < 6279:
        view((-2.013, -1.547, 1.504), (-1.567, 0.014, 1.397), 52)
    elif g < 6351:
        view((-0.566, -2.773, 1.385), (-1.533, 0.31, 1.489), 49)
    elif g < 6442:
        face()
    elif g < 6472:
        view((-2.032, -2.797, 1.436), (-1.406, 0.268, 1.402), 45)
    elif g < 6490:
        face()
    else:
        view((-1.44, -1.756, 1.493), (-1.19, -0.138, 1.337), 45)
jumps(cam, cam.data)
if not want:
    draft_review.review(out, part, frames, actors, cam)
render(out, stop, [], want)
