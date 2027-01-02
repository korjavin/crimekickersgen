"""The watchmaker. Slippers follow their own planted tracks under the crouch."""

import math

import five_audience
from five_audience import empty, orb, parent, segment
from mathutils import Euler
from mathutils import Vector as V

from scene import ease, key

watchman = None


def make():
    before = five_audience.TOP[3]
    five_audience.TOP[3] = "#90c2c7"
    try:
        guy = parent(13, standing=True)
    finally:
        five_audience.TOP[3] = before
    # Round brass spectacles, drooping white whiskers and a jeweller's apron.
    guy.brows = []
    guy.whiskers = []
    guy.head.scale = (1.34, 1.20, 1.28)
    for s in (-1, 1):
        for j in range(24):
            a = math.tau * j / 24
            orb(
                guy.head,
                (s * 0.05 + 0.045 * math.cos(a), -0.143, 0.004 + 0.039 * math.sin(a)),
                (0.007, 0.005, 0.006),
                "#ba6c20",
            )
        orb(
            guy.head, (s * 0.026, -0.143, 0.012), (0.007, 0.004, 0.013), "*#ffffe4", 0.3
        )
        orb(guy.head, (s * 0.104, -0.066, 0.006), (0.006, 0.078, 0.007), "#bc6e22")
        orb(guy.head, (s * 0.077, -0.09, -0.049), (0.036, 0.023, 0.025), "#ee8959")
        guy.brows.append(
            orb(guy.head, (s * 0.054, -0.134, 0.05), (0.052, 0.012, 0.014), "#fff5ce")
        )
        for j in range(3):
            orb(
                guy.head,
                (s * (0.083 + 0.013 * j), -0.084 + 0.011 * j, 0.087 - 0.022 * j),
                (0.025, 0.032, 0.052),
                "#e6ddc9",
                s * 0.43,
            )
        for j in range(3):
            orb(
                guy.head,
                (s * (0.077 + 0.01 * j), -0.115 + 0.005 * j, -0.047 - 0.009 * (j % 2)),
                (0.0027, 0.002, 0.003),
                "#a15239",
            )
        orb(
            guy.root,
            (s * 0.103, -0.129, 1.248),
            (0.029, 0.016, 0.138),
            "#784235",
            s * 0.04,
        )
        orb(guy.root, (s * 0.103, -0.16, 1.252), (0.016, 0.008, 0.016), "#ffc25b")
    orb(guy.head, (0, -0.139, 0.005), (0.018, 0.012, 0.006), "#fbb44e")
    orb(guy.head, (0, -0.155, -0.028), (0.033, 0.035, 0.033), "#ef8652")
    orb(guy.head, (-0.009, -0.187, -0.019), (0.009, 0.005, 0.006), "#ffd495")
    for j in range(3):
        orb(
            guy.head,
            (-0.034 + 0.025 * j, -0.049, 0.135 + 0.012 * j),
            (0.029, 0.055, 0.064),
            "#fff3d4",
            -0.5,
        )
    orb(guy.root, (0, -0.115, 1.122), (0.155, 0.055, 0.161), "#774131")
    orb(guy.root, (0, -0.17, 1.157), (0.114, 0.012, 0.068), "#a95b37")
    for j in range(3):
        orb(
            guy.root,
            (0.027 * j - 0.07, -0.173, 1.221),
            (0.008, 0.009, 0.05),
            ("#e49221", "#9fcbde", "#e04719")[j],
            -0.1,
        )
    orb(guy.root, (0.066, -0.184, 1.165), (0.041, 0.009, 0.041), "#ffc65a")
    orb(guy.root, (0.066, -0.192, 1.165), (0.032, 0.009, 0.032), "#fff7dd")
    orb(guy.root, (0.066, -0.202, 1.175), (0.003, 0.003, 0.012), "#342335")
    orb(guy.root, (0.075, -0.202, 1.162), (0.011, 0.003, 0.003), "#342335")

    for o in guy.head.children:
        if o.type == "MESH" and abs(o.location.x) > 0.113 and o.location.z < -0.010:
            o.hide_render = True
    for o in guy.root.children:
        if (
            o.type == "MESH"
            and o.location.z < 0.9
            and (abs(o.location.x) > 0.05 and o.location.y > -0.11)
        ):
            o.hide_render = True
    for side in (-1, 1):
        guy.whiskers.append(
            orb(
                guy.head,
                (side * 0.044, -0.152, -0.061),
                (0.052, 0.019, 0.021),
                "#ede1c5",
                side * 0.32,
            )
        )
        orb(guy.head, (side * 0.109, -0.012, 0.025), (0.032, 0.065, 0.09), "#ded4b8")
    orb(guy.root, (0, 0, 0.98), (0.226, 0.168, 0.135), "#724032")
    orb(guy.root, (0, 0, 1.10), (0.222, 0.168, 0.04), "#44262b")
    guy.legs = {}
    for s in (-1, 1):
        thigh = orb(None, (0, 0, 0), (0.096, 0.099, 1), "#62698c")
        shin = orb(None, (0, 0, 0), (0.073, 0.077, 1), "#747fa1")
        foot = empty("slipper")
        orb(foot, (0, -0.055, 0.052), (0.103, 0.178, 0.05), "#351829")
        orb(foot, (0, -0.067, 0.084), (0.099, 0.166, 0.064), "#b3562c")
        orb(foot, (0, 0.02, 0.132), (0.10, 0.091, 0.04), "#e9d7ba")
        guy.legs[s] = thigh, shin, foot
    return guy


def master(part, f, t, voice=()):
    global watchman
    if part not in ("door", "boss", "duck", "hit", "tiny", "scoop", "pocket", "run"):
        return
    if watchman is None:
        watchman = make()
    g = watchman
    down = (
        ease(t, 0.27, 0.93)
        if part == "duck"
        else 1
        if part in ("hit", "tiny")
        else 1 - ease(t, 0, 0.85)
        if part == "scoop"
        else 0
    )
    cover = (
        ease(t, 0.06, 0.55)
        if part == "boss"
        else 1 - ease(t, 0, 0.29)
        if part == "tiny"
        else float(part in ("duck", "hit"))
    )
    travel = ease(t, 0, 1) if part == "door" else 1
    progress = travel * 5
    center = V(
        (
            0.04,
            0.34 + 1.66 * (1 - travel),
            0.925 - 0.376 * down + 0.019 * math.sin(math.pi * progress) ** 2,
        )
    )
    rot = Euler((0.99 * down, 0, 0.05 + 0.34 * ease(t, 0.1, 0.76) * (part == "run")))
    key(
        g.root,
        f,
        location=center - rot.to_matrix() @ V((0, 0, 0.925)),
        rotation_euler=rot,
    )
    shout = 0
    protect = 0
    if part == "door":
        protect = ease(f, 1, 13) * (1 - ease(f, 42, 56))
        if voice:
            tsec = (f - 4) / 24
            for letter, first, last in voice:
                if letter.isalpha():
                    gain = 1 if letter.lower() in "aeiouy" else 0.45
                    shout = max(
                        shout,
                        gain
                        * ease(tsec, first - 0.06, first + 0.015)
                        * (1 - ease(tsec, last, last + 0.065)),
                    )
        else:
            shout = protect * (0.4 + 0.6 * math.sin(f * 0.36) ** 2)
    for s, brow, whisker in zip((-1, 1), g.brows, g.whiskers):
        key(brow, f, rotation_euler=(0, -s * (0.26 + 0.21 * protect), 0))
        key(
            whisker,
            f,
            location=(s * 0.046, -0.155, -0.061 + 0.009 * shout),
            rotation_euler=(0, s * (0.42 + 0.18 * shout), 0),
        )
    key(
        g.head,
        f,
        rotation_euler=(
            0.39 - 0.56 * down - 0.42 * protect,
            0,
            0.33 * (part in ("run", "pocket")) - 0.41 * protect * math.cos(f * 0.102),
        ),
    )
    key(
        g.mouth,
        f,
        location=(0, -0.123, -0.092),
        scale=(0.035 + 0.014 * shout, 0.009, 0.013 + 0.032 * shout + 0.014 * down),
    )
    for s in (-1, 1):
        leg, shin, slipper = g.legs[s]
        # Hold one foot in place during each of four alternating strides.
        p = min(4, int(progress))
        swing = s == (-1 if p % 2 == 0 else 1)
        phase = progress - p
        advance = (
            (max(0, p - 1) + (min(4, p + 1) - max(0, p - 1)) * ease(phase, 0, 1))
            if swing
            else p
        )
        stride = math.sin(math.pi * phase) if swing else 0
        weight = cover if s == -1 else 0
        foot = V(
            (
                0.04 + s * 0.136 + 0.096 * weight,
                2 - 1.66 * advance / 4 - 0.247 * weight,
                0.086 * stride + 0.060 * weight + 0.08 * math.sin(weight * math.pi),
            )
        )
        key(slipper, f, location=foot)
        hip = center + V((s * 0.099, 0, 0))
        ankle = foot + V((0, 0, 0.115))
        axis = ankle - hip
        direction = V((s * (0.24 + 0.88 * down), -1, 0))
        direction -= axis.normalized() * axis.normalized().dot(direction)
        knee = (
            hip
            + axis * 0.5
            + direction.normalized()
            * math.sqrt(max(0.001, 0.423**2 - axis.length_squared * 0.25))
        )
        segment(leg, hip, knee, f)
        segment(shin, knee, ankle, f)
        swingarm = 0.18 * math.sin(progress * math.pi) * s
        if protect:
            arm = protect
            g.arm(
                f,
                s,
                (
                    s * (0.278 + 0.18 * arm),
                    -0.08 + swingarm * (1 - arm),
                    1.085 + 0.21 * arm,
                ),
                (s * (0.25 + 0.27 * arm), -0.22 - 0.035 * arm, 0.888 + 0.64 * arm),
                (s * (0.22 + 0.35 * arm), -0.30 - 0.05 * arm, 0.78 + 0.91 * arm),
            )
            continue
        g.arm(
            f,
            s,
            (s * (0.278 + 0.108 * down), -0.08 + swingarm, 1.085),
            (s * (0.25 + 0.29 * down), -0.22 + swingarm, 0.888 + 0.19 * down),
            (s * (0.22 + 0.42 * down), -0.30 + swingarm, 0.78 + 0.31 * down),
        )
