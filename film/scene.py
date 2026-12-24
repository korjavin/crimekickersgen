"""What every scene script needs: keys, cuts, footsteps, rendering. See scenes/s12.py."""
import json, math, os, sys

import bpy
import kit
from mathutils import Vector


def ease(f, a, b):
    return kit.smoothstep(min(max((f - a) / (b - a), 0), 1))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def key(o, f, **fields):
    for k, v in fields.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


def shot(cam, f, eye, target, lens):
    kit.aim_camera(cam, eye, target)
    key(cam, f, location=cam.location, rotation_euler=cam.rotation_euler)
    key(cam.data, f, lens=lens)


def steps(sounds, move, a, b, start, speed=1.0, name="fx/step", loud=1.0):
    """Adds a sound each time a recorded foot comes down between frames a and b."""
    was, last = {}, -99
    for f in range(a, b):
        p = move._frame(min(round((start + (f - a) / 24 * speed) * move.fps), len(move.data) - 1))[1]
        for k in ("LeftFoot", "RightFoot"):
            low = p[k].z < 1.0
            if low and was.get(k) is False and f - last > 5:          # a foot may tremble as it lands
                sounds.append((name, f, loud))
                last = f
            was[k] = low


def jumps(*things):
    """Every frame is keyed: a cut must be a jump, not a glide."""
    for o in things:
        for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in c.keyframe_points:
                p.interpolation = "CONSTANT"


def render(out, stop, sounds, want):
    """want: [] all frames, ["10-90"] a part, ["12", "40"] stills. Writes sound.json for mix.py."""
    s = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    json.dump({"frames": stop, "sounds": sounds}, open(out + "/sound.json", "w"))
    s.frame_start, s.frame_end = 1, stop
    if want and "-" not in want[0]:
        for f in map(int, want):
            kit.shoot(f"{out}/still_{f:04d}.png", f)
        return
    if want:
        s.frame_start, s.frame_end = map(int, want[0].split("-"))
    s.render.filepath = out + "/f_"
    bpy.ops.render.render(animation=True)
