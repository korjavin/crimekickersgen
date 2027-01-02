"""Roti turnaround and walking test. Pass views or walk to the usual scene CLI."""

import math
import sys
from pathlib import Path

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1]),
    str(Path(__file__).resolve().parent),
]
from mathutils import Quaternion
from s09_common import parse, span

import kit
import mocap
import motion
from heroes import roti
from scene import jumps, render, shot, steps

out, part, half, want = parse(sys.argv, ("views", "walk"))
s = kit.stage(bg="#739099")
if half:
    s.render.resolution_x, s.render.resolution_y = 1280, 720
kit.sun((0.45, 0.65, -0.65), 3.0)
kit.box(
    "floor",
    (-10, 10),
    (-12, 12),
    (-0.1, -0.002),
    kit.toon("tile", kit.hexc("#8eabb0")),
    0,
)
h = roti.build()
cam = kit.camera((0, -6, 1), (0, 0, 1))
sounds = []
stop = 12 if part == "views" else 72
walk = mocap.Move("104_19")
if part == "walk":
    steps(sounds, walk, 1, stop, 1.4)
for f in span(want, stop):
    t = (f - 1) / 24
    if part == "walk":
        aims, base = walk.at(h, 1.4 + t, 0.1)
        h.pose(
            f,
            aims,
            base,
            {"head": Quaternion((0, 0, 1), -0.2 * math.sin(math.pi * t / 3))},
        )
        h.face.set(
            f, blink=max(0, 1 - abs(f - 31) / 2), cold=0.5 + 0.4 * math.cos(2 * t)
        )
        shot(cam, f, (-4, base.y - 4, 1.22), (0, base.y, 1.02), 48)
    else:
        h.pose(f, motion.idle(h, f, t))
        h.face.set(
            f,
            **{
                name: float(f == i)
                for i, name in enumerate(("cold", "scared", "shout", "sad"), 6)
            },
        )
        if f <= 4:
            angle = [0, math.pi / 2, math.pi, -0.69][f - 1]
            shot(cam, f, (5 * math.sin(angle), -5 * math.cos(angle), 1), (0, 0, 1), 46)
        elif f <= 10:
            angle = 0 if f < 7 else (0.67 if f == 7 else -1.05 if f == 10 else -0.52)
            shot(
                cam,
                f,
                (1.2 * math.sin(angle), -1.2 * math.cos(angle), 1.82),
                (0, -0.015, 1.815),
                47,
            )
        else:
            side = 1 if f == 11 else -1
            shot(cam, f, (side * 1.1, -0.52, 0.88), (side * 0.24, -0.02, 0.85), 59)
jumps(cam, cam.data)
render(out, stop, sounds, want)
