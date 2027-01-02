"""New recordings of the Part Seven action. Blender -- OUT exit|carry|threshold|tap [frames]."""

import math
import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent), str(here)]
import bpy
import four_kitchen as scene

folder, part, *frames = sys.argv[sys.argv.index("--") + 1 :]
original_shot = scene.shot
original_render = scene.render


def aim(cam, f, *args):
    if part == "tap":
        # Sensor climbing the scout's left shin, then following the raised hand.
        bob = math.sin(f * 0.54) * 0.012 * (1 - scene.ease(f, 12, 34))
        lift = scene.ease(f, 1, 32)
        pos = (-0.46 - 0.14 * lift, 0.32 + bob, 0.42 + 0.60 * lift + bob)
        target = (-0.98 - 0.065 * lift, -0.72, 0.74 + 0.22 * lift)
        original_shot(cam, f, pos, target, 17 + 7 * lift)
    else:
        original_shot(cam, f, (-1.83, -3.22, 2.52), (-0.42, -0.22, 1.05), 22)


def record(out, stop, sounds, want):
    if threshold:
        scene.box(-0.54, -2.46, 2.76, 9, 4.4, 0.15, "#a05031")
    if part == "tap":
        scene.box(-4.4, -2.5, 1.3, 0.16, 4.6, 2.7, "#98422f")
        for y in (-1.1, -2.4, -3.7):
            scene.box(-4.3, y, 1.6, 0.05, 1.15, 1.16, "#362745")
    stage = bpy.context.scene
    stage.render.resolution_percentage = 50
    stage.render.threads_mode = "FIXED"
    stage.render.threads = 2
    stage.eevee.taa_render_samples = 4
    if not want:
        stage.frame_step = 2
    original_render(out, stop, sounds, want)


scene.shot = aim
scene.render = record
threshold = part == "threshold"
sys.argv = (
    sys.argv[: sys.argv.index("--") + 1]
    + [folder]
    + ([] if threshold else [part, "72"])
    + frames
)
runpy.run_path(str(here / ("seven_tram.py" if threshold else "seven_stop.py")))
