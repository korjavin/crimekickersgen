"""Supplement the signed-normal test with evaluated mesh distances."""

import math
from pathlib import Path


def measure(inventor, unit, sc, frames, out):
    """Check arm-to-torso contacts against the posed mesh, including robot hardware."""
    import json

    import bpy
    from mathutils.bvhtree import BVHTree

    checks = {}

    def record(label, dist):
        if label not in checks or checks[label]["mm"] > 1000 * dist:
            checks[label] = {"mm": round(dist * 1000, 3), "frame": f}

    for f in frames:
        sc.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        for h, torso, prefix in (
            (inventor, "jacket", "Roti"),
            (unit, "barrel", "robot"),
        ):
            rig = h.rig.evaluated_get(deps)
            mat = rig.matrix_world
            parts = [
                o
                for o in h.rig.children
                if o.type == "MESH"
                and ".ink" not in o.name
                and "caster" not in o.name
                and not o.hide_render
            ]
            obj = next(o for o in parts if torso in o.name)
            tree = BVHTree.FromObject(obj, deps)
            for o in parts:
                groups = o.vertex_groups.keys()
                if not any(
                    n.startswith(
                        (
                            "hand.",
                            "grip",
                            "thumb",
                            "ring",
                            "pinky",
                            "index",
                            "middle",
                            "fore.",
                        )
                    )
                    for n in groups
                ):
                    continue
                if any(n.startswith("arm.") for n in groups):
                    continue
                label = prefix + "/" + o.name.split(":")[-1]
                mesh = o.evaluated_get(deps)
                if tree.overlap(BVHTree.FromObject(o, deps)):
                    record(label + "/torsoMesh", 0.0)
                if prefix == "Roti":
                    vertices = mesh.data.vertices
                    local = mat.inverted_safe() @ mesh.matrix_world
                    points = [local @ v.co for v in vertices[:][::16]]
                    record(
                        label + "/jacket", min(tree.find_nearest(v)[3] for v in points)
                    )
                    world = [mat @ v for v in points]
                    record(
                        label + "/table",
                        min(
                            max(math.hypot(*v.xy) - 0.469, v.z - 0.79, 0.703 - v.z)
                            for v in world
                        ),
                    )
                    record(
                        label + "/armrest",
                        min(
                            max(
                                abs(abs(v.y) - 0.348) - 0.045,
                                abs(v.x + 0.678) - 0.267,
                                v.z - 0.696,
                                0.33 - v.z,
                            )
                            for v in world
                        ),
                    )
                elif o.name.startswith("thumb"):
                    record(
                        label + "/barrel",
                        min(
                            tree.find_nearest(v.co)[3]
                            for v in mesh.data.vertices[:][::10]
                        ),
                    )
    Path(out, "clearance.json").write_text(json.dumps(checks, indent=2))
