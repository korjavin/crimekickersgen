"""Radio on the left shoulder of the retrieval unit, in metres."""

from mathutils import Vector

import kit
from sets.home import group

MOUNT = Vector((0.484, 0.045, 1.882))
LIGHT = Vector((-0.013, -0.058, 0.054))


def build(h=None, lit=True):
    """Return a free radio with origin at the foot, or skin it to h.arm.L."""
    black = kit.toon("radio", kit.hexc("#161729"))
    steel = kit.toon("radio trim", kit.hexc("#526078"))
    blue = kit.flat("radio light", kit.hexc("#60edff" if lit else "#185773"), True)
    origin = MOUNT if h else Vector((0, 0, 0))

    def fixed(o):
        if h:
            h.skin(o, ["arm.L"])
        return o

    def part(x, y, z, w, d, a, m):
        p, q, r = origin + Vector((x, y, z))
        return fixed(
            kit.box(
                "receiver",
                (p - w / 2, p + w / 2),
                (q - d / 2, q + d / 2),
                (r - a / 2, r + a / 2),
                m,
                0.001,
            )
        )

    def body():
        part(0, 0, 0.005, 0.154, 0.101, 0.023, steel)
        part(0, 0, 0.057, 0.168, 0.11, 0.092, black)
        part(0.054, 0, 0.109, 0.032, 0.034, 0.018, steel)
        part(0.054, 0, 0.16, 0.012, 0.012, 0.096, black)
        fixed(
            kit.mesh(
                "aerial",
                kit.ball(origin + Vector((0.054, 0, 0.21)), (0.011,) * 3),
                black,
            )
        )
        part(*LIGHT, 0.094, 0.007, 0.024, blue)
        for j in range(3):
            part(0.045 + 0.011 * j, -0.056, 0.054, 0.005, 0.005, 0.046, steel)

    if h:
        body()
    else:
        return group("radio", body)
