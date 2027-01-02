"""The watchmaker. Slippers follow their own planted tracks under the crouch."""

import math

from five_audience import empty, orb, parent, segment
from mathutils import Euler
from mathutils import Vector as V

from scene import ease, key

watchman = None


def make():
    guy = parent(13, standing=True)
    for o in guy.root.children:
        if (
            o.type == "MESH"
            and o.location.z < 0.9
            and (abs(o.location.x) > 0.05 and o.location.y > -0.11)
        ):
            o.hide_render = True
    for side in (-1, 1):
        orb(
            guy.head,
            (side * 0.039, -0.126, -0.063),
            (0.047, 0.018, 0.022),
            "#ede1c5",
            side * 0.32,
        )
        orb(guy.head, (side * 0.109, -0.012, 0.025), (0.032, 0.065, 0.09), "#ded4b8")
    orb(guy.root, (0, 0, 0.98), (0.226, 0.168, 0.135), "#7a4c55")
    orb(guy.root, (0, 0, 1.10), (0.222, 0.168, 0.04), "#ffe3bd")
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


def master(part, f, t):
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
    key(
        g.head,
        f,
        rotation_euler=(0.39 - 0.56 * down, 0, 0.33 * (part in ("run", "pocket"))),
    )
    key(g.mouth, f, scale=(0.035, 0.008, 0.023 + 0.022 * down))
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
        g.arm(
            f,
            s,
            (s * (0.278 + 0.108 * down), -0.08 + swingarm, 1.085),
            (s * (0.25 + 0.29 * down), -0.22 + swingarm, 0.888 + 0.19 * down),
            (s * (0.22 + 0.42 * down), -0.30 + swingarm, 0.78 + 0.31 * down),
        )
