"""Both halves of the gravity gag. Blender -- DIR deal|revenge [half] [frames].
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

import kit
import motion
from heroes import rtv02
from scene import ease, jumps, key, render, shot
from sets import eight_crate, eight_receiver
from sets.eight_lab import ball, box, disc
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


label("GASTRODEFENSE", -1.92, 3.34, 2.29, 1.90, "*#fbd995")
office = -1.42


def desk():
    box(0, -0.685, 0.73, 1.78, 0.57, 0.084, "#502340", 0.009)
    box(0, -0.955, 0.709, 1.78, 0.041, 0.045, gold)
    box(0, -0.84, 0.352, 1.68, 0.125, 0.675, blue)
    for s in (-1, 1):
        box(s * 0.8, -0.645, 0.36, 0.13, 0.485, 0.72, ink)
    label("GD", 0, -0.915, 0.384, 0.403, gold)


group("support", desk, (office, 0, 0))


def chair():
    box(0, 0.224, 0.98, 0.69, 0.147, 1.18, ink, 0.012)
    box(0, 0.139, 0.98, 0.604, 0.042, 1.1, "#752733")
    box(0, 0.02, 0.473, 0.68, 0.48, 0.08, red)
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
# The dial is on a low pier between the chair and the freight lift.
cx, cy, cz = -0.38, -0.278, 1.39
box(cx, cy + 0.16, 0.977, 0.785, 0.21, 1.952, blue, 0.014)
box(cx, cy + 0.039, 1.36, 0.74, 0.075, 1.03, ink)


def circle(x, y, z, r, d, col):
    o = disc(0, 0, 0, r, d, col)
    o.rotation_euler.x = math.pi / 2
    o.location = (x, y, z)


circle(cx, cy, cz, 0.345, 0.033, gold)
circle(cx, cy - 0.035, cz, 0.318, 0.032, "#253451")
for dx, dz in ((0, -0.28), (0.28, 0), (0, 0.28)):
    ball((cx + dx, cy - 0.078, cz + dz), (0.023, 0.013, 0.023), led)


def needle():
    box(0, 0, -0.095, 0.043, 0.039, 0.19, "*#ffdf40")
    for s in (-1, 1):
        o = box(0, 0, 0, 0.041, 0.041, 0.136, "*#ffdf40")
        o.location = (s * 0.045, 0, -0.168)
        o.rotation_euler.y = s * 0.8
    circle(0, -0.04, 0, 0.074, 0.13, red)
    circle(0, -0.17, 0, 0.055, 0.009, "*#ff6441")


dial = group("needle", needle, (cx, cy - 0.093, cz))
label("ROTI", cx, cy - 0.011, 0.946, 0.347, "*#ffd055")


def logo():
    box(0, 0, 0, 0.704, 0.014, 0.149, red)
    label("GASTRODEFENSE", 0, -0.011, 0, 0.659, "*#fff4df")


sticker = group("logo", logo)


def beam():
    disc(0, 0, 0, 0.114, 0.31, ink)
    disc(0, 0, 0.286, 0.138, 0.04, gold)
    disc(0, 0, 0.323, 0.119, 0.022, led)


spot = group("lamp", beam, (cx, cy, 1.99))
disc(cx, cy + 0.12, 1.95, 0.067, 0.1, ink)


def ring():
    for i in range(36):
        t = i * math.tau / 36
        ball((math.cos(t), math.sin(t), 0), (0.053, 0.053, 0.008), led)


halo = group("field", ring)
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

    def parcel():
        box(0, 0, 0.52, 1.03, 0.82, 1.04, "#975634", 0.012)
        for z in (0.054, 0.976):
            box(0, 0, z, 1.075, 0.854, 0.096, gold)
        for x in (-0.405, 0.405):
            box(x, -0.417, 0.52, 0.084, 0.033, 0.895, "#633649")
        label("GD", 0, -0.433, 0.55, 0.44, "#ffd262")
        for y in (-0.18, 0.18):
            box(-0.571, y, 0.875, 0.126, 0.041, 0.043, ink)
        box(-0.628, 0, 0.875, 0.045, 0.396, 0.043, ink)

    parcel = group("cargo", parcel)
    box(2.64, 0.35, 0.126, 1.27, 1.04, 0.054, ink)
    for x in (2.19, 3.1):
        ball((x, -0.072, 0.053), (0.063, 0.042, 0.058), gold)
base = root.parent / "out/film8"


def speech(n):
    return json.loads((base / f"board/line{n}.json").read_text())["letters"]


for _, start, _, name in json.loads((base / "cut2/plan.json").read_text()):
    if start in timeline and name in {
        f"line{i}" for i in (22, 24, 29, 35, 38, 76, 82, 85, 87, 89)
    }:
        motion.speak(h.face, speech(int(name[4:])), timeline.index(start) + 4)
for i in range(42, stop, 103):
    motion.blink(h.face, i)
words = speech(37)
for f in frames:
    g = timeline[f - 1]

    def e(a, b, g=g):
        return ease(g, a, b)

    first = e(1978, 1998) - e(2046, 2086)
    middle = e(2117, 2129) - e(2172, 2183)
    level = e(5900, 5927) - e(6443, 6480)
    high = e(6110, 6151) - e(6443, 6464)
    lift = 0.31 * level + 1.79 * high
    steer = first + 0.5 * (middle + level + high)
    key(dial, f, rotation_euler=(0, -math.pi * steer, 0))
    key(spot, f, rotation_euler=(0.11, 2.09 + 1.96 * e(5852, 5896), 0))
    key(
        halo,
        f,
        location=(
            office if back else 1.32,
            -0.27 if back else 0.35,
            0.014 if steer > 0.02 else -1,
        ),
        scale=(1.34 if back else 0.864, 1.08 if back else 0.71, 1),
    )
    peel = e(6283, 6347) * 0.34 + 0.66 * e(6490, 6529)
    cover = e(2197, 2224)
    key(
        sticker,
        f,
        location=(
            cx + -0.82 * (1 - cover) + 0.72 * peel,
            cy - 0.025 - 0.10 * (1 - cover) - 0.12 * peel,
            0.946 + 0.29 * (1 - cover) - 0.34 * peel,
        ),
        rotation_euler=(0, -0.35 * (1 - cover) + 0.51 * peel, 0),
        scale=(1 if g >= 2184 else 0,) * 3,
    )
    slide = 0.478 * (e(5821, 5894) - e(6490, 6530))
    key(seat, f, location=(office, slide, lift))
    catch = e(6110, 6153) - e(6468, 6490)
    key(
        portrait,
        f,
        location=(
            office + 0.35 - 0.35 * catch,
            -0.68 + (0.417 + slide) * catch,
            0.774 + lift + 0.111 * catch,
        ),
        rotation_euler=(0.15 * catch, 0, -0.1),
    )
    for i, p in enumerate(pens):
        drop = e(6466 + i * 3, 6480 + i * 4)
        z = (
            0.814
            + 0.28 * level
            + (2.57 - i * 0.06) * (e(6110 + i * 3, 6142 + i * 4) - drop)
        )
        tx = -2.012 + 0.036 * (i - 1) + (0.58 if i == 0 else 0.19 * i) * e(6112, 6146)
        if i == 0:
            z += (
                0.81 * e(6471, 6479)
                + 0.116 * math.sin(math.pi * e(6480, 6489))
                - 0.93 * e(6490, 6506)
            )
        key(
            p,
            f,
            location=(tx, -0.668 + (0.6 + slide) * e(6110, 6154), z),
            rotation_euler=(
                0,
                0.13 * (i - 1)
                + (1.6 * e(5980, 6060) if not i else level * 1.6 + i * high),
                0,
            ),
        )
    a, r = seated(h, motion.idle(h, f, f / 24), 0.495, 0.19)
    turn = 0.63 * (
        e(1881, 1925) - e(2190, 2240) + e(3490, 3541) + e(5800, 5850) - e(5950, 6000)
    )
    if back:
        turn -= 0.63
    a["head"] = Zt(turn + 0.07 * math.sin(f * 0.055)) @ X(
        0.06 + 0.044 * math.sin(f * 0.156) + 0.11 * high - 0.36 * first
    )
    for sign, k in ((1, "L"), (-1, "R")):
        a["arm." + k] = (sign * 0.22, -0.18, -1)
        a["fore." + k] = (sign * 0.05, -1, 0.45)
        a["hand." + k] = (0, -1, 0.16)
        aim = V((sign * 0.207, -0.26, 1.02))
        a = motion.touch(
            h, f, a, r, k, aim, catch, (-sign, 0.03, 0.35), pole=(sign, 0.4, -1)
        )
    if not back:
        apply = e(2184, 2208) - e(2227, 2254)
        a = motion.touch(
            h,
            f,
            a,
            r,
            "L",
            (
                max(0.35, cx - office - 0.242 - 0.82 * (1 - cover)),
                cy - 0.082,
                0.95 + 0.29 * (1 - cover),
            ),
            apply,
            (1, 0, 0.08),
            pole=(0.2, -0.4, -1),
        )
    h.face.set(
        f,
        scared=0.95 * level,
        cold=0.87 * first,
        shout=0.8 * (e(6150, 6163) - e(6200, 6207)),
    )
    put(h, f, a, r, (office + (0.117 * apply if not back else 0), slide, lift), 0)
    if not back:
        up = e(1995, 2032) - e(2049, 2088)
        push = e(2134, 2182)
        x = 1.32 + 1.32 * push
        dz = 1.92 * up + 0.29 * middle + 0.154 * push
        key(parcel, f, location=(x, 0.35, dz))
        fall = e(1997, 2021) - e(2047, 2081)
        sway = 0.062 * math.sin(0.31 * f) * fall
        key(
            helper.root,
            f,
            location=(x - 1.092 - 0.1 * fall, 0.35, 1.81 * up),
            rotation_euler=(
                sway,
                -0.17 * fall,
                math.pi / 2 - 0.97 * e(3400, 3468) - 1.77 * e(3510, 3555),
            ),
        )
        key(
            helper.head,
            f,
            rotation_euler=(
                0.34 - 0.72 * fall - 0.39 * e(3372, 3468),
                0.12 * math.sin(0.07 * f),
                -0.23 * first,
            ),
        )
        lip = any(c.lower() in "aeiou" and a < (g - 3471) / 24 < b for c, a, b in words)
        key(helper.mouth, f, scale=(0.035, 0.008, 0.007 + 0.02 * lip + 0.022 * fall))
        for s in (-1, 1):
            w = e(1920, 1941) - e(2180, 2196)
            wrist = V((s * 0.19, -0.15, 0.85)).lerp(
                V((s * 0.13, -0.39, 0.89 + 0.125 * fall + 0.23 * middle)), w
            )
            if 1970 <= g < 1995 and s == 1:
                key(
                    helper.root,
                    f,
                    location=(0.31, -0.34, 0),
                    rotation_euler=(0, 0, -math.pi / 2),
                )
                helper.arm(
                    f,
                    s,
                    (s * 0.237, -0.289, 1.204),
                    (0.185, -0.502, 1.404),
                    (0.196, -0.645, 1.385),
                )
                continue
            helper.arm(
                f,
                s,
                (s * 0.25, -0.16, 0.986 + 0.27 * fall),
                wrist,
                wrist + V((0, -0.121, 0.012)),
            )
    else:
        key(crate, f, location=(2.97 - 1.22 * e(5658, 5703), -0.896, 0.16))
        key(shutter, f, location=(-0.715, 0, 2.42 * e(5794, 5813)))
        walk = e(5805, 5882)
        yaw = -math.pi / 2 - 0.78 * e(5866, 5902)
        loc = V(
            (
                2.97 - 1.22 * e(5658, 5703) - 1.355 * walk,
                -0.896 + 0.025 * walk,
                0.16 * (1 - e(5833, 5843)),
            )
        )
        b = dict(bot.hang)
        steps, r = motion.walk(bot, f, 1.65 * walk, 0.395)
        b, r = motion.mix(bot, (b, V()), (steps, r), e(5805, 5819) - e(5863, 5881))
        b["head"] = X(0.21 * e(5860, 5900))
        point = V((cx, cy - 0.26, cz)).lerp(
            V((cx + 0.178 + 0.72 * peel, cy - 0.10 - 0.12 * peel, 0.886 - 0.34 * peel)),
            e(6260, 6288),
        )
        crouch = e(6249, 6280)
        if crouch:
            bent, low = motion.walk(bot, f, 0, 0.001)
            for s, k in ((1, "L"), (-1, "R")):
                bent["thigh." + k] = (s * 0.095, -0.78, -0.625)
                bent["shin." + k] = (0, 0.70, -0.715)
                bent["foot." + k] = b.get("foot." + k, (0, -1, -0.5))
            b, r = motion.mix(
                bot,
                (b, r),
                (
                    {
                        **b,
                        **{
                            k: v
                            for k, v in bent.items()
                            if k.startswith(("thigh", "shin"))
                        },
                    },
                    V((0, 0, -0.254)),
                ),
                crouch,
            )
        where = Zt(-yaw) @ (point - loc)
        b = motion.touch(
            bot, f, b, r, "L", where, e(5872, 5905), (0, -1, 0.05), pole=(1, 0.1, -1)
        )
        put(bot, f, b, r, loc, yaw)
        rtv02.scan(bot, f, glow=0.85, spot=0.22 * math.sin(f * 0.075), point=1)

    def view(pos, target, lens=45, f=f):
        shot(cam, f, pos, target, lens)

    def face(lift=lift, slide=slide):
        view(
            (office + 0.17, -1.37 + slide, 1.47 + lift),
            (office, -0.08 + slide, 1.37 + lift),
            45,
        )

    def logo_view():
        view((cx - 0.357, -1.736, 1.08), (cx, cy, 1.003), 45)

    if g < 1918:
        view((-0.6, -4.43 + 0.64 * e(1841, 1917), 1.59), (-0.49, 0, 1.19), 40)
    elif g < 1970:
        view((1.02, -2.61, 1.07), (0.978, 0.32, 0.938), 40)
    elif g < 1995:
        view((cx, -1.75, 1.57), (cx, cy, cz), 41)
    elif g < 2124:
        view((0.01, -6.8, 1.62), (0.21, 0.02, 1.82), 34)
    elif g < 2184:
        view((1.82, -3.63, 1.19), (1.54, 0.28, 0.966), 37)
    elif g < 2256:
        logo_view()
    elif g < 3468:
        face()
    elif g < 3540:
        view((0.81, -0.986, 1.628), (1.51, 0.35, 1.49), 52)
    elif g < 5658:
        face()
    elif g < 5794:
        view((-3.75, -5.51, 1.97), (0.01, -0.33, 1.27), 38)
    elif g < 5849:
        view((-2.31, -4.18, 1.31), (1.32 - 0.43 * walk, -0.918, 1.212), 36)
    elif g < 5900:
        view((-2.06, -4.10, 1.95), (-0.15, -0.52, 1.27), 41)
    elif g < 5929:
        view((-1.14, -1.63, 1.48), (cx, cy, cz), 49)
    elif g < 5973:
        view((-2.66, -1.84, 1.17), (-1.92, -0.59, 1.218), 47)
    elif g < 6110:
        face()
    elif g < 6158:
        view((-3.89, -5.85, 1.945), (-1.19, -0.36, 1.845), 33)
    elif g < 6279:
        face()
    elif g < 6351:
        logo_view()
    elif g < 6442:
        face()
    elif g < 6472:
        view((-3.89, -5.85, 1.945), (-1.19, -0.36, 1.845), 33)
    elif g < 6490:
        face()
    else:
        logo_view()
jumps(cam, cam.data)
if not want:
    draft_review.review(out, part, frames, actors, cam)
render(out, stop, [], want)
