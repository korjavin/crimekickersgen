"""Seven. The threshold. Frames 1..96 placement, 97..192 doors and departure."""

import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "scenes")]
import bpy
import draft_review
import seven_ice
from four_kitchen import (
    V,
    X,
    Zt,
    box,
    ease,
    egg,
    group,
    key,
    kit,
    motion,
    phoboman,
    put,
    reach,
    render,
    rtv02,
    shot,
    where,
)
from s09_common import span

out, *want = sys.argv[sys.argv.index("--") + 1 :]
Path(out).mkdir(parents=True, exist_ok=True)
stage = kit.stage(1920, 1080, bg="#536495")
stage.eevee.taa_render_samples = 4
kit.sun((0.43, 0.67, -1), 2.6)
cam = kit.camera((0, -5, 1), (0, 0, 1))
snow = "#d8e6ff"
ink = "#302439"
yellow = "#eda62f"
box(0, 6, -0.059, 42, 16, 0.10, snow, 0)
outside = set(bpy.data.objects)
for i in range(-6, 7):
    x = i * 2.7
    h = 3.8 + (i * 7 % 5) * 0.49
    box(x, 10, h / 2, 2.69, 2, h, ["#49547e", "#727091", "#5b6289"][i % 3])
    box(x, 10, h, 2.75, 2.18, 0.16, snow)
    for j in range(3):
        for row in range(3):
            box(
                x + 0.77 * (j - 1),
                8.97,
                0.83 + 1.18 * row,
                0.39,
                0.04,
                0.68,
                "*#ffd187" if (row + j + i) % 3 else ink,
            )
for z in (0.14, 0.78, 0.85):
    box(0, 3.8, z, 28, 0.06, 0.05, ink)
for j in range(-30, 31):
    box(j * 0.28, 3.8, 0.44, 0.03, 0.046, 0.83, ink)
box(0, 3.8, 0.9, 28, 0.088, 0.054, snow)
for x in (-2.4, 2.3, 6.1):
    box(x, 3, 1.42, 0.09, 0.09, 2.9, ink)
    box(x, 3, 2.69, 0.29, 0.26, 0.38, "*#ffdf95")
    box(x, 3, 2.9, 0.4, 0.4, 0.085, ink)
    box(x, 3, 2.98, 0.42, 0.42, 0.09, snow)

# Full-height sliding doors with an unobstructed glazed area.
street = list(set(bpy.data.objects) - outside)
cx = -0.54
door_y = -0.27
for s in [-1, 1]:
    x = cx + s * 1.52
    box(x + s * 1.48, door_y, 1.35, 2.92, 0.17, 2.71, yellow)
    box(x, door_y, 1.34, 0.14, 0.21, 2.72, ink)
    box(x, door_y - 0.11, 1.36, 0.083, 0.061, 2.7, "#ffd57c")
    box(x + s * 0.23, door_y - 0.28, 1.38, 0.05, 0.05, 2.65, "#bf7430")
    egg((x + s * 0.37, door_y - 0.16, 2.21), (0.13, 0.1, 0.13), "*#fff1c1")
box(cx, door_y, 2.73, 9, 0.25, 0.23, ink)
box(cx, door_y - 0.15, 2.73, 9, 0.04, 0.13, "*#ffce75")
for j in range(21):
    box(
        cx + (j - 10) * 0.32,
        -3.25,
        -0.047,
        0.315,
        5.69,
        0.09,
        ["#ae593b", "#d77d45"][j % 2],
    )
box(cx, door_y - 0.08, 0.008, 3.04, 0.16, 0.017, "#ffc554")


def panel():
    for dx in (-0.715, 0.715):
        box(dx, 0, 1.32, 0.08, 0.066, 2.64, "#ac2725")
        box(dx, -0.04, 1.32, 0.023, 0.02, 2.64, "#f37136")
    for z, h in ((0.236, 0.47), (2.53, 0.22)):
        box(0, 0, z, 1.49, 0.066, h, "#b82e22")
    for z in (0.48, 2.41):
        box(0, 0, z, 1.4, 0.067, 0.04, ink)
    box(0, -0.04, 0.115, 1.39, 0.012, 0.06, "#ffb83b")


panels = [group("exit.tramDoor", panel) for _ in range(2)]
r = rtv02.build()
rtv02.crisp(r)
pho = phoboman.build()


# Carry the rim frost from the exterior close-up into the wider interior shot.
def flake():
    for i in range(3):
        spoke = box(0, 0, 0, 0.067, 0.004, 0.007, "*#d6faff", 0)
        spoke.rotation_euler.y = math.pi * i / 3


frost = [group("ice.rim", flake) for _ in range(14)]
frames = list(span(want, 192))
for f in frames:
    lower = ease(f, 21, 54)
    grip = 1 - ease(f, 55, 78)
    push = ease(f, 16, 51)
    departure = ease(f, 132, 240)
    q = V((1.55 * departure, 0.14, 0))
    pos = V((-0.975, -0.26 - 0.54 * push, 0.53 * (1 - lower)))
    root_move = V((0, -0.095 * lower * grip, -0.398 * lower * grip))
    arms = {**r.hang, **motion.planted(r, root_move)}
    arms["chest"] = X(0.37 * lower * grip)
    arms["head"] = Zt(-0.56 + 0.09 * push - 0.48 * departure) @ X(
        0.14 + 0.24 * lower - 0.18 * ease(f, 79, 106)
    )
    target = pos + V((0.273, 0.033, 0.628))
    if grip:
        arms = reach(
            r,
            f,
            arms,
            root_move,
            where(q, 0),
            "R",
            target,
            grip,
            (-0.34, -0.6, -1),
            pole=(-0.12, 0.8, -0.4),
        )
    put(r, f, arms, root_move, q, 0)
    rtv02.scan(r, f, glow=1, spot=math.sin(0.055 * f), point=0.94)
    pho.face.set(
        f,
        surprised=0.52 + 0.43 * ease(f, 85, 130),
        slosh=0.1 * math.sin(f * 0.23) * (1 - lower),
    )
    a = motion.idle(pho, f, f / 24)
    for sd, side in ((1, "L"), (-1, "R")):
        a["arm." + side] = (sd * 0.54, 0, -1)
        a["fore." + side] = (sd * 0.26, -0.59, -1)
        a["thigh." + side] = (sd * 0.09, -0.30 * (1 - lower), -1)
        a["shin." + side] = (sd * 0.09, 0.24 * (1 - lower), -1)
    if f >= 54:
        a.update(motion.planted(pho, (0, 0, 0)))
    a["head"] = Zt(0.43 + 0.83 * ease(f, 59, 103)) @ X(-0.2)
    M, W = put(pho, f, a, (0, 0, 0), pos, 0)
    # Both feet remain locked at touchdown. Heat returns slowly in the tram.
    seven_ice.lock(pho, f, M, W, 1 - ease(f, 80, 188))
    head = W @ M["head"] @ pho.rest["head"].inverted()
    for i, crystal in enumerate(frost):
        x = -156 + i * 24
        z = 69 + 31 * math.sin(i * 0.88)
        size = 0.01 + (0.55 + 0.35 * (i % 3)) * (1 - ease(f, 54 + i * 3, 134 + i * 3))
        key(
            crystal,
            f,
            location=head @ phoboman.lay(x, z, 12),
            rotation_euler=(
                head.to_quaternion() @ Zt(x / 227) @ X(-z / 185)
            ).to_euler(),
            scale=(size,) * 3,
        )
    for s, panel_obj in zip((-1, 1), panels):
        key(
            panel_obj,
            f,
            location=(cx + s * (0.75 + 1.47 * (1 - ease(f, 97, 117))), door_y, 0),
        )
    for piece in street:
        key(piece, f, location=(1.55 * departure, 0, 0))
    shot(
        cam,
        f,
        (cx - 0.29 + 0.29 * ease(f, 1, 79), -5.92 + 0.19 * ease(f, 112, 192), 1.16),
        (cx, 0, 1.08),
        40,
    )
    if Path(out).name == "tram-side":
        shot(cam, f, (1.46, -3.1, 1.14), (-0.58, -0.38, 0.96), 49)
if Path(out).name == "tram-side":
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and not obj.parent and obj.bound_box[6][0] < -1.6:
            obj.hide_render = True
if not want:
    draft_review.review(out, "threshold", frames, {"R": r, "F": pho}, cam)
render(out, 192, [], want)
