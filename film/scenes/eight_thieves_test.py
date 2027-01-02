"""Still tests. From film, batch/still.sh WORK thieves eight_thieves_test 1 2 3 4 5 6 7 8 9 10 11 12."""

import math
import sys
from pathlib import Path

sys.path[:0] = [str(p) for p in Path(__file__).resolve().parents[:2]]

from s09_common import parse

import hands
import kit
import mocap
import motion
from heroes import eight_thieves
from scene import jumps, key, render, shot

out, _, half, want = parse(sys.argv)
if not want or "-" in want[0]:
    raise SystemExit("Pass explicit frame numbers for stills")
kit.stage(1280 if half else 1920, 720 if half else 1080, bg="#becbd2")
kit.sun((0.45, 0.62, -0.76), 3)
cam = kit.camera((0, -6, 1), (0, 0, 1))
pair = [eight_thieves.build(role) for role in ("slim", "big")]
walk = mocap.Move("104_19")
for f in map(int, want):
    turn = {2: 0.78, 3: math.pi / 2, 4: math.pi, 7: -0.59, 8: -0.59}.get(f, 0)
    for i, h in enumerate(pair):
        if f == 9:
            a, r = walk.at(h, 1.6 + i * 0.25, 0.12)
            r.x = r.y = 0
        else:
            a, r = motion.idle(h, f, 0), (0, 0, 0)
            a.update(motion.planted(h, r))
        for k in ("L", "R"):
            hands.shape(
                h, k, open=float(f == 10), fist=float(f == 11), point=float(f == 12)
            )
        eight_thieves.glasses(h, float(f in (6, 8)))
        h.pose(f, a, r)
        h.face.set(f, scared=float(f == 6), o=float(f == 7), a=float(f == 8))
        key(
            h.rig,
            f,
            location=((i - 0.5) * (0.945 if f >= 10 else 1.13), 0, 0),
            rotation_euler=(0, 0, turn),
        )
    if f >= 10:
        shot(cam, f, (-0.076, -2.3, 0.826), (-0.076, 0, 0.787), 94)
    elif f < 5 or f == 9:
        shot(cam, f, (0, -6, 1.01), (0, 0, 1.01), 54)
    else:
        for i, h in enumerate(pair):
            key(
                h.rig,
                f,
                location=((i - 0.5) * 0.8, 0, (0.08 if i == 0 else -0.08)),
                rotation_euler=(0, 0, turn),
            )
        shot(cam, f, (0, -2.8, 1.65), (0, 0, 1.65), 70)
jumps(cam, cam.data)
render(out, 12, [], want)
