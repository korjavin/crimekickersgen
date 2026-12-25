"""Shared by scenes 9 and 10: the inside of the box as Windman sees it, a cube of glowing lines on black, high over the warehouse, and the way he sits in it.
Cube space (K): the camera looks along +y, the cardboard side is the wall x = +CW, seen on the right of the picture. In the room this wall lies in the plane y = WALL, the same as the front of the real box."""
import math

import bpy
import fx, hands, kit, motion
from kit import hexc
from mathutils import Matrix, Vector
from spark import clear
from two_common import X, look, reach

CW, CD, CH, WALL = .64, .62, 1.28, -3.02                                   # half width, half depth, height; plane of the free side
K = Matrix.Translation((10.86, WALL - CW, 80)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
TURN = math.pi / 2                                                         # a hero turned by t in the cube is turned by t + TURN in the room
at = lambda *p: K @ Vector(p)
way = lambda *p: K.to_3x3() @ Vector(p)


def lines(paths, name, r=.0062, halo=3.0, alpha=.26):
    """Glowing lines in cube space, with a soft halo. Returns the objects."""
    out = []
    for n, k, m in (("", 1, kit.flat(name, hexc(fx.LINE), glow=True)), (".halo", halo, clear(name + ".halo", "#2a9cff", alpha))):
        geo = [kit.rings([[tuple(p + (u * math.cos(a) + v * math.sin(a)) * r * k) for a in [i * math.pi / 4 for i in range(8)]] for p, u, v in _frames(path)]) for path in paths]
        o = fx._still(kit.mesh("fx." + name + n, fx._join(geo), m, False))
        o.matrix_world = K
        out.append(o)
    return out


def _frames(path):
    p = [Vector(q) for q in path]
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 0, 1))).normalized()
        yield q, u, d.cross(u)


def cube():
    c = [(x, y, z) for x in (-CW, CW) for y in (-CD, CD) for z in (0, CH)]
    return lines([(a, b) for i, a in enumerate(c) for b in c[i + 1:] if sum(p != q for p, q in zip(a, b)) == 1], "cube")


def sits(h, f, x=-.12, turn=.7, aim=(.6, -.6, .9), bow=.18, twist=0.0, breath=1.0, sway=0.0):
    """Folded up on the floor of the cube, knees before his chest: (aims, root, spot, turn, space), all in the room. aim: where his face goes, in the cube."""
    a = motion.idle(h, f, f / 24)
    r = Vector((0, .25, .185 - h.joints["thigh.L"][0][2]))                 # with these thighs the soles are on the floor
    puff = .022 * breath * math.sin(f * .16 * (1 + .6 * (breath > 1.5)))
    a["spine"], a["chest"] = X(bow * .6 + puff * .4), X(bow + puff)
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (s * .26, -.60, .80), (s * .04, .02, -1), (s * .12, -1, -.12)
    if twist or sway:
        from mathutils import Quaternion
        q = Quaternion((0, 0, 1), twist) @ Quaternion((0, 1, 0), sway)
        a["spine"], a["chest"] = q.slerp(Quaternion(), .5) @ a["spine"], q @ a["chest"]
    spot = at(x, .06, 0)
    W = Matrix.Translation(spot) @ Matrix.Rotation(turn + TURN, 4, "Z")
    return look(h, a, r, W, at(*aim), 1, 1.2, .15), r, spot, turn + TURN, W


def on_knee(h, f, a, r, W, k="L", much=1.0):
    """The hand lies on his shin just under the knee."""
    s = 1 if k == "L" else -1
    hip = Vector(h.joints["thigh." + k][0]) + r
    knee = hip + Vector(a["thigh." + k]).normalized() * (Vector(h.joints["thigh." + k][1]) - Vector(h.joints["thigh." + k][0])).length
    hands.shape(h, k, hold=.5)
    return motion.touch(h, f, a, r, k, knee + Vector((-s * .06, -.095, -.05)), much, (-s * .8, -.25, -.45), (s, .4, -.6), palm=(0, 1, 0))


def fan(h, f, a, r, W, p, to=(.75, -.6, .1), much=1.0, palm=(.62, .78, 0)):
    """His right fist with the fan at p (cube space), blades towards `to`."""
    return reach(h, f, a, r, W, "R", at(*p), much, way(*to), way(*palm), pole=(-.6, .3, -1))


def lit(place, f, eye, target, inside):
    """The lamps of the hall for a camera in cube space; no green edge in there."""
    place["light"](f, eye, target)
    for s in place["rims"]:
        s.data.energy = 0 if inside else 3.2
        s.data.keyframe_insert("energy", frame=f)
