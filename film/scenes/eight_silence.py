"""Radio test 805. Blender -- DIR [half] [frames].
Camera-side controls sit on a little sliding tray clear of the board.
The off-site clerk replaces frames 318-405, 503-594 and 667-729.
"""

import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review
from mathutils import Vector as V
from s07_people import X, Yt, Zt, seated, where
from s09_common import parse, put, span

import hands
import kit
import motion
from heroes import roti, rtv02
from scene import ease, jumps, render, shot
from sets import eight_lab as lab
from sets import eight_radio as radio
from sets.home import group

stop = 835
out, _, half, want = parse(sys.argv)
Path(out).mkdir(parents=True, exist_ok=True)
sc = kit.stage(bg="#172f45")
sc.render.dither_intensity = 0
sc.eevee.taa_render_samples = 4
if half:
    sc.render.resolution_percentage = 50
kit.sun((0.45, 0.68, -1), 2.65)
cam = kit.camera((0, -3, 1.4), (0, 0, 1.1), 43)
lab.finale(lab.build())


def tray():
    lab.box(0, 0, -0.015, 0.48, 0.21, 0.03, lab.WOOD)
    lab.box(0, -0.107, -0.011, 0.477, 0.004, 0.008, lab.GOLD)
    for x in (-0.146, 0.146):
        lab.box(x, 0.081, -0.052, 0.035, 0.23, 0.043, lab.BRASS)


group("support", tray, (-0.097, -0.456, 0.792))
device = radio.build(-0.097, -0.433, 0.792)
h = roti.build()
unit = rtv02.build()
rtv02.crisp(unit)
W = where(lab.WHITE, math.pi / 2)
frames = list(span(want, stop))


def arm(hero, a, m, side, target, pole):
    def size(k):
        j = hero.joints[k + "." + side]
        return (V(j[1]) - V(j[0])).length

    p = m["arm." + side].translation
    hi, lo = kit.reach(p, target, size("arm"), size("fore"), pole)
    a["arm." + side] = hi
    a["fore." + side] = lo
    return (p + hi + lo - target).length


def finger():
    direction = V((-0.13, -0.54, -0.84)).normalized()
    palm = V((0, 0.84, -0.54))
    rotation = hands.turned(h, "R", direction, palm)
    offset = V()
    for i in range(3):
        bone = f"index{i}.R"
        o, t, _ = h.joints[bone]
        if i == 0:
            offset = rotation @ (V(o) - V(h.joints["hand.R"][0]))
        rotation = rotation @ h.bend[bone]
        offset += rotation @ (V(t) - V(o))
    return direction, palm, offset


def inventor(f):
    blocked = ease(f, 260, 264) - ease(f, 447, 451)
    radio.press(device, f, blocked)
    reach = ease(f, 222, 252) - ease(f, 454, 485)
    point = ease(f, 40, 65) - ease(f, 122, 149)
    turn = ease(f, 693, 728) - ease(f, 747, 777)
    activity = reach + point + turn
    hurt = ease(f, 516, 565)
    drop = ease(f, 682, 720)
    look = (
        ease(f, 37, 57)
        - ease(f, 129, 160)
        + ease(f, 234, 258)
        - ease(f, 278, 302)
        + ease(f, 411, 437)
        - ease(f, 457, 482)
        + drop
    )
    lean = (
        0.07 + 0.17 * activity + 0.13 * turn + 0.13 * drop + 0.013 * math.sin(f * 0.094)
    )
    a, r = seated(h, motion.idle(h, f, f / 24), 0.495, 0.19)
    r.y -= 0.107 * turn
    for sign, sd in ((1, "L"), (-1, "R")):
        foot = V((sign * 0.207, -0.331, 0.097))
        hip = V(h.joints["thigh." + sd][0]) + r
        a["thigh." + sd], a["shin." + sd] = kit.reach(
            hip, foot, 0.472, 0.438, (sign * 0.37, -1, 0)
        )
    a["spine"] = Zt(-0.15 * activity) @ X(lean * 0.68)
    a["chest"] = Zt(-0.26 * activity) @ X(lean)
    a["neck"] = X(0.04 + 0.09 * look)
    a["head"] = (
        Zt(-0.10 - 0.51 * look)
        @ X(-0.07 + 0.57 * look + 0.08 * hurt + 0.026 * math.sin(f * 0.13))
        @ Yt(0.15 * (ease(f, 300, 317) - ease(f, 480, 509)))
    )
    hands.shape(h, "R", point=activity, open=0.70 * (1 - activity))
    hands.shape(h, "L", open=0.70)
    m = h.pose(f, a, r)
    for sign, sd in ((1, "L"), (-1, "R")):
        wrist = V((sign * 0.348, -0.087, 0.755))
        arm(h, a, m, sd, wrist, (sign * 0.6, 0.9, -0.6))
        a = motion.wrist(h, a, sd, (0, -1, -0.045), (-sign * 0.31, 0, -1))
    if activity:
        direction, palm, delta = finger()
        button = device.top + V(
            (
                0,
                0,
                0.005
                - 0.014 * blocked
                + 0.061 * point
                + 0.069 * (1 - ease(f, 252, 260) + ease(f, 451, 458)),
            )
        )
        if turn:
            angle = math.pi * 0.45 * ease(f, 728, 743)
            button = device.origin + V(
                (
                    -0.019 - 0.034 * math.sin(angle),
                    -0.10,
                    0.064
                    + 0.034 * math.cos(angle)
                    + 0.068 * (1 - ease(f, 715, 729) + ease(f, 745, 756)),
                )
            )
        p = V((-0.348, -0.087, 0.755)).lerp(W.inverted() @ button - delta, activity)
        p.z += 0.19 * math.sin(math.pi * activity)
        err = arm(h, a, m, "R", p, (-0.82, 0.33, -0.56))
        if err > 0.004 and activity > 0.999:
            print("index error", f, round(err, 4))
        a = motion.wrist(
            h,
            a,
            "R",
            V((0, -1, -0.045)).lerp(direction, activity),
            V((0.31, 0, -1)).lerp(palm, activity),
        )
    radio.mute(device, f, ease(f, 728, 743))
    put(h, f, a, r, lab.WHITE, math.pi / 2)
    h.face.set(
        f,
        down=0.61 * look,
        cold=0.14 + 0.36 * hurt,
        scared=0.45 * (hurt - drop),
        sad=0.8 * drop,
        right=0.35 * look,
    )


def friend(f):
    # The servo goes dead at the first click and stays at the same angle.
    time = min(f, 264) if f < 452 else 264 + min(f - 452, 120)
    raised = ease(time, 169, 223) - ease(time, 269, 308)
    a, r = seated(unit, motion.idle(unit, time, time / 24), 0.509, 0.24)
    r.z += 0.05
    a["chest"] = X(0.04 + 0.065 * raised)
    a["head"] = Zt(0.17 * raised) @ X(
        0.12 + 0.26 * raised + 0.03 * math.sin(time * 0.1)
    )
    a["neck"] = X(0.10)
    rtv02.grip(unit, "R", 0.12)
    rtv02.grip(unit, "L", 0.15 - 0.79 * raised)
    m = unit.pose(f, a, r)
    for sign, k in ((1, "L"), (-1, "R")):
        p = V((sign * 0.558, -0.265, 0.847))
        if sign > 0:
            p = p.lerp(V((0.535, -0.59, 1.12)), raised)
        arm(unit, a, m, k, p, (sign, 0.0, -1))
        a["hand." + k] = (
            V((0, 0, -1)).rotation_difference(
                V((-sign * 0.45, -1, -0.18 + 0.65 * (sign > 0) * raised))
            )
            @ unit.hang["hand." + k]
        )
    put(unit, f, a, r, lab.BLACK, -math.pi / 2)
    rtv02.scan(
        unit,
        f,
        glow=1 - 0.97 * (ease(f, 260, 265) - ease(f, 450, 457)),
        spot=math.sin(time * 0.07) * 0.4,
        point=1,
    )


for f in frames:
    inventor(f)
    friend(f)
    if f < 48 or 125 <= f < 163 or 223 <= f < 242 or 595 <= f < 730:
        shot(
            cam,
            f,
            (0.67, -1.30, 1.44),
            (-0.57, 0, 1.40 - 0.072 * ease(f, 693, 725)),
            56 + 3 * ease(f, 595, 667),
        )
    elif f < 125 or 242 <= f < 279 or 425 <= f < 466 or 730 <= f < 764:
        shot(cam, f, (0.01, -1.22, 1.21), (-0.11, -0.432, 0.897), 49)
    elif 163 <= f < 223 or 406 <= f < 425 or 466 <= f < 503:
        shot(cam, f, (-0.47, -1.84, 1.39), (0.537, -0.115, 1.405), 47)
    else:
        shot(
            cam, f, (-0.05, -3.22 - 0.4 * ease(f, 764, 835), 1.59), (0, -0.09, 1.18), 42
        )
for f in (33, 152, 282, 518, 677, 747):
    motion.blink(h.face, f)
for f, stem in ((1, "v4/en/line58"), (234, "v4/en/watch"), (595, "v4/en/line68")):
    motion.speak(
        h.face,
        json.loads((root.parent / "out/film8" / f"{stem}.json").read_text())["letters"],
        f + 3,
    )
jumps(cam, cam.data)
if not want:
    from eight_clearance import measure

    measure(h, unit, sc, frames, out)
    draft_review.review(out, "silence", frames, {"roti": h, "unit": unit}, cam)
if want:
    render(out, stop, [], want)
else:
    for a, b in [(1, 317), (406, 502), (595, 666), (730, 835)]:
        render(out, stop, [], [f"{a}-{b}"])
