"""Shared by scenes 7 and 8: sitting down, looking at things, turning a place in the room into a hero's own space."""
import math

from mathutils import Matrix, Quaternion, Vector
from scene import ease

X = lambda a: Quaternion((1, 0, 0), a)                                     # > 0: chin down
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)                                    # > 0: to his left
where = lambda spot, turn, size=1: Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4)


def seated(h, aims, seat=.46, knees=.10):
    """Standing aims into sitting on a chair: (aims, root)."""
    J, a = h.joints, dict(aims)
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (s * knees, -1, -.03), (s * .02, .05, -1), (s * .1, -1, -.15)
    return a, Vector((0, 0, seat + .075 - J["thigh.L"][0][2]))


def between(f, plan, slow=10):
    """plan: [(frame, point), ...]: from each frame on the point is the goal, reached after `slow` frames."""
    p = Vector(plan[0][1])
    for at, q in plan[1:]:
        p = p.lerp(Vector(q), ease(f, at, at + slow))
    return p


def look(h, aims, root, world, target, much=1.0, most=1.25, chest=.30, tilt=0.0):
    """Head, and a part of the chest, turn to a place in the room. world: where(...) of the hero."""
    p = world.inverted() @ Vector(target)
    eye = Vector(h.joints["head"][0]) + Vector(root) + Vector((0, 0, .10))
    d = p - eye
    yaw = max(-most, min(most, math.atan2(d.x, -d.y))) * much
    pitch = max(-.75, min(.6, math.atan2(-d.z, math.hypot(d.x, d.y)))) * much
    a = dict(aims)
    a["spine"] = Zt(yaw * chest * .5) @ (a["spine"] if isinstance(a.get("spine"), Quaternion) else Quaternion())
    a["chest"] = Zt(yaw * chest) @ (a["chest"] if isinstance(a.get("chest"), Quaternion) else Quaternion())
    a["neck"] = Zt(yaw * .6) @ X(pitch * .4)
    a["head"] = Zt(yaw) @ X(pitch) @ Yt(tilt)
    return a


def moods(face, layer=3):
    """Three more shapes for a drawn mouth: laugh (wide open, corners up), smile, sad."""
    o = face.parts["mouth"]
    m = (len(o.data.vertices) - 1) // 7
    rim = [o.data.shape_keys.key_blocks["rest"].data[1 + 6 * m + i].co.copy() for i in range(m)]
    w, z0 = max(abs(p.x) for p in rim), sum(p.z for p in rim) / m
    half = m // 2
    lift = lambda k: [(p.x, z0 + (p.z - z0) * 1.1 + k * w * (p.x / w) ** 2) for p in rim]
    xs = [-math.cos(math.pi * i / (half - 1)) for i in range(half)]
    wide = lambda x, open_: (x * w * 1.02, z0 + .34 * w * x * x - open_ * math.sqrt(max(0, 1 - x * x)))
    turned = rim[0].x > 0
    laugh = [wide(x, -.06 * w) for x in xs] + [wide(x, 1.05 * w) for x in xs[::-1]]
    laugh = laugh[half:] + laugh[:half] if turned else laugh
    for name, pts in (("laugh", laugh), ("smile", lift(.30)), ("sad", lift(-.34))):
        k = o.shape_key_add(name=name)
        k.value = 0
        k.data.foreach_set("co", [c for p in face._lay(pts, layer) for c in p])


def pin(thing, f, at, front, up=(0, 0, 1)):
    """A thing in the room for one frame: its origin at `at`, its front towards `front`."""
    y = -Vector(front).normalized()
    z = (Vector(up) - y * y.dot(Vector(up))).normalized()
    thing.location, thing.rotation_euler = at, Matrix((y.cross(z), y, z)).transposed().to_euler()
    thing.keyframe_insert("location", frame=f), thing.keyframe_insert("rotation_euler", frame=f)


def tips(h, world, M, k, a="thumb2.", b="index2."):
    """Where the tips of two fingers meet, in the room."""
    end = lambda n: M[n] @ Vector((0, (Vector(h.joints[n][1]) - Vector(h.joints[n][0])).length, 0))
    return world @ end(a + k).lerp(end(b + k), .5)
