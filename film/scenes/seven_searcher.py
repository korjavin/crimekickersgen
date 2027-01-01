"""blender -b --python film/scenes/seven_searcher.py -- out/film7/walk [frames]"""

import json
import sys
from math import cos, pi, sin
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import draft_review

import kit
from heroes import searcher
from scene import ease, render, shot

out, *want = sys.argv[sys.argv.index("--") + 1 :]
Path(out).mkdir(parents=True, exist_ok=True)
stage = kit.stage(1280, 720, bg="#e6ebf4")
kit.sun((0.45, 0.42, -1))
snow = kit.toon("snow", kit.hexc("#e6ebf4"), kit.hexc("#adbcd0"))
kit.box("ground", (-40, 40), (-40, 40), (-0.1, 0), snow, 0)
stripe = kit.flat("mark", kit.hexc("#8598aa"))
for i in range(-10, 11):
    kit.box("stripe", (-5, 5), (i * 0.6, i * 0.6 + 0.017), (-0.003, 0.0001), stripe, 0)
cam = kit.camera((0, -5, 2), (0, 0, 0.5), 52)
h = searcher.build()
checks = []
for f in range(1, 148):
    d = 1.8 * ease(f, 1, 93)
    angle = 0.58 + 0.79 * ease(f, 1, 98)
    height = 1.72 + 1.00 * ease(f, 83, 130)
    opened = ease(f, 100, 124)
    if f > 144:
        angle = (f - 145) * pi / 2
        d = 0
        height = 1.30
        opened = 0
    feet = searcher.pose(h, f, d, opened, neutral=f > 144)
    checks.append(feet)
    shot(
        cam,
        f,
        (5.95 * sin(angle), -d - 5.95 * cos(angle), height),
        (0, -d, 0.47 + 0.195 * opened),
        54 - 5 * ease(f, 80, 120) if f <= 144 else 54,
    )
Path(out, "feet.json").write_text(json.dumps(checks))
if not want:
    draft_review.review(out, "searcher", list(range(1, 145)), {}, cam)
render(out, 144, [], want)
