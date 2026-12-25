"""Helpers for the scenes of film two. Warehouse scenes: kit.stage(bg=warehouse.BG...) as in s208_boss.py, the example for all of them."""
import math

import hands
import motion
from mathutils import Vector
from s07_people import X, look
from s09_common import *  # noqa: F401,F403 parse, span, cutter, put, Stroll, show, brace, WALK


def to(a, b):
    """Turn of a rig that stands at a and looks at b."""
    return math.atan2(b[0] - a[0], a[1] - b[1])


def reach(h, f, a, r, Wd, k, p, much=1.0, way=(0, 0, -1), palm=None, pole=(0, .5, -1)):
    """motion.touch with fingertips p, way and palm given in the room (Wd: the hero's space, s07_people.where). To hold a thing let the tips pass it by .08."""
    q = Wd.inverted()
    turn = q.to_3x3()
    return motion.touch(h, f, a, r, k, q @ Vector(p), much, turn @ Vector(way), pole, palm=turn @ Vector(palm) if palm else None)


def stand(h, f, Wd, aim, lean=0.0, seed=0.0, much=1.0):
    """Standing with weight and breath; bends forward by `lean` with the feet where they are."""
    a, r = motion.idle(h, f, f / 24 + seed), Vector((.012 * math.sin(f * .045 + seed), .22 * lean, -.10 * lean))
    a["spine"], a["chest"] = X(.75 * lean), X(1.0 * lean + .010 * math.sin(f * .07 + seed))
    a = {**a, **motion.planted(h, r)}
    return look(h, a, r, Wd, aim, much, 1.2, .25), r


def knees(h, f, a, r, much=1.0, only="LR"):
    """Hands on the thighs: somebody who looks down at a thing. only="L": the other hand holds something."""
    for k in only:
        sd = 1 if k == "L" else -1
        t = Vector(h.joints["shin." + k][0])
        a = motion.touch(h, f, a, r, k, t + Vector((sd * .02, -.16, .10)), much, (-sd * .2, -.35, -1), (sd, .5, -.2), palm=(0, 1, -.1))
    return a
