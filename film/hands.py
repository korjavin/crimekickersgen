"""Jointed hands: every finger has three bones. Give a hero bones() before kit.Hero, build() after, then shape() each frame.

Shapes: relax, open, fist, point, hold. shape(h, "L", open=1) or a mix: shape(h, "L", open=.4, fist=.2); the rest is relax."""
import math

import kit
from mathutils import Quaternion, Vector

NAMES = ("index", "middle", "ring", "pinky", "thumb")
# Metres on a hand .19 long: distance from the wrist, offset to the thumb side, three joint lengths, radius.
FINGERS = ((.093, .0305, (.036, .023, .018), .0098), (.097, .0102, (.040, .026, .019), .0102), (.093, -.0100, (.037, .024, .018), .0097), (.085, -.0288, (.028, .018, .016), .0086))
THUMB = ((.026, .026, .010), (.058, .050, .016), (.086, .061, .020), (.110, .065, .022))
# Bend toward the palm in degrees for the three joints of each finger, then its lean to the thumb side.
SHAPES = {
    "relax": ((14, 20, 10, 2), (19, 26, 13, 0), (25, 31, 16, -1), (29, 32, 18, -4), (4, 10, 12, 0)),
    "open": ((-4, 4, 2, 6), (-3, 4, 2, 1), (-2, 5, 3, -5), (0, 6, 4, -13), (-8, -4, -6, 16)),
    "fist": ((78, 98, 58, 0), (82, 100, 60, 0), (84, 100, 60, 0), (86, 98, 58, 3), (38, 34, 42, -22)),
    "point": ((-2, 4, 2, 0), (76, 98, 58, 0), (82, 100, 60, 0), (86, 98, 58, 3), (34, 30, 38, -20)),
    "hold": ((30, 30, 18, 5), (34, 32, 20, 1), (36, 34, 20, -4), (38, 34, 20, -9), (22, 10, 14, 6))}


def frame(J, k, thumb, size=1.0, plump=1.0):
    """Wrist, and the directions along the hand, to the thumb and out of the palm. `thumb`: roughly to the thumb, `palm` follows.
    plump: how much thicker and wider than Marcel's."""
    o, tip = (Vector(p) for p in J["hand." + k][:2])
    w = (tip - o).normalized()
    m = (Vector(thumb) - w * w.dot(Vector(thumb))).normalized()
    return o, w, m, w.cross(m) * (1 if k == "L" else -1), size, plump


def bones(J, k, grid):
    o, w, m, d, z, e = grid
    at = lambda a, b, c: o + (w * a + (m * b + d * c) * e) * z
    for n, (a, b, ls, r) in zip(NAMES, FINGERS):
        up = "hand." + k
        for i, l in enumerate(ls):
            J[f"{n}{i}.{k}"] = (at(a, b, 0), at(a + l, b, 0), up)
            a, up = a + l, f"{n}{i}.{k}"
    up = "hand." + k
    for i in range(3):
        J[f"thumb{i}.{k}"] = (at(*THUMB[i]), at(*THUMB[i + 1]), up)
        up = f"thumb{i}.{k}"


def palm(grid):
    """Parts to melt into the forearm with kit.blob."""
    o, w, m, d, z, e = grid
    at = lambda a, b, c, r, q: (*(o + (w * a + (m * b + d * c) * e) * z), r * z * e, q * z * e)
    return [kit.tube([at(-.030, 0, 0, .0225, .0185), at(0, 0, 0, .0235, .0165), at(.022, .001, 0, .031, .0165), at(.055, .001, 0, .0395, .0160), at(.084, .001, 0, .0405, .0140), at(.094, .001, 0, .0370, .0115)], n=44, wide=m),
            kit.tube([at(.006, .012, .003, .014, .014), at(.032, .029, .009, .0155, .0145), at(.055, .044, .014, .0125, .0125)], wide=m)]


def build(h, add, k, grid, skin, ink=.0026):
    """Returns the five fingers."""
    made = []
    o, w, m, d, z, e = grid
    at = lambda a, b, c, r: (*(o + (w * a + (m * b + d * c) * e) * z), r * z * e, r * z * e)
    h.grids = {**getattr(h, "grids", {}), k: grid}
    for n, (a, b, ls, r) in zip(NAMES, FINGERS):
        pts, x = [at(a - .022, b, 0, r * .92), at(a - .004, b, 0, r)], a
        for i, l in enumerate(ls):
            pts += [at(x + l * .5, b, 0, r * (.97 - .06 * i)), at(x + l * (.96 if i < 2 else .82), b, 0, r * (.98 - .08 * i))]
            x += l
        f = add(kit.mesh(f"{n}.{k}", kit.tube(pts, n=34, m=18, wide=m), skin), [f"{n}{i}.{k}" for i in range(3)], .0035, ink)
        root = f.vertex_groups.new(name="hand." + k)            # the end inside the palm stays with the palm
        for v in f.data.vertices:
            stay = 1 - kit.smoothstep(((v.co - o).dot(w) / z - a + .007) / .010)
            for u in v.groups:
                u.weight *= 1 - stay
            root.add([v.index], stay, "REPLACE")
        g = f.vertex_groups.new(name="ink")                     # where a finger leaves the palm there is no line across it
        for v in f.data.vertices:
            g.add([v.index], kit.smoothstep(((v.co - o).dot(w) / z - a + .004) / .010), "REPLACE")
        made.append(f)
    pts = [at(*THUMB[0], .0125), at(*THUMB[1], .0122), at(.073, .0565, .018, .0112), at(*THUMB[2], .0112), at(.099, .064, .0215, .0104), at(.107, .065, .022, .0088)]
    f = add(kit.mesh(f"thumb.{k}", kit.tube(pts, n=34, m=18, wide=m), skin), [f"thumb{i}.{k}" for i in range(3)], .004, ink)
    g = f.vertex_groups.new(name="ink")
    for v in f.data.vertices:
        g.add([v.index], kit.smoothstep(((v.co - o).dot(w) / z - .046) / .014), "REPLACE")
    shape(h, k)
    return made + [f]


def shape(h, k, **mix):
    """Bend the fingers for every following Hero.pose()."""
    o, w, m, d, z, e = h.grids[k]
    mix["relax"] = 1 - sum(mix.values())
    for n, name in enumerate(NAMES):
        a, b, c, lean = (sum(SHAPES[s][n][i] * v for s, v in mix.items()) for i in range(4))
        for i, bend in enumerate((a, b, c)):
            ax = w.cross(d) if n < 4 else (w * .55 + m * .84).cross(d * .8 - m * .6)
            q = Quaternion(ax.normalized(), math.radians(bend))
            h.bend[f"{name}{i}.{k}"] = (Quaternion(w.cross(m).normalized(), math.radians(lean)) @ q) if not i else q


def turned(h, k, way, palm_way):
    """The turn of a hand that points `way` with its palm facing `palm_way`."""
    o, w, m, d, z, e = h.grids[k]
    q = w.rotation_difference(Vector(way))
    a, b, ax = q @ d, Vector(palm_way), Vector(way).normalized()
    a, b = a - ax * a.dot(ax), b - ax * b.dot(ax)
    if b.length < 1e-4:
        return q
    return Quaternion(ax, math.atan2(ax.dot(a.cross(b)), a.dot(b))) @ q
