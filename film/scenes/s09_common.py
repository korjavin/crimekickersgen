"""Shared by scenes 9 and 10: arguments, frames, walking from one place to another."""
import math

from mathutils import Vector
import kit, mocap, motion
from s07_people import X, Yt, Zt, look, moods, seated, where  # noqa: F401  (used by the scenes)
from scene import ease, key

WALK, RUN = mocap.Move("104_19"), mocap.Move("16_35")


def parse(argv, parts=()):
    """(out, part, half, want) from `-- <out dir> [part] [half] [first-last | frame frame ...]`."""
    a = argv[argv.index("--") + 1:]
    part = a.pop(1) if parts else ""
    assert not parts or part in parts, f"part must be one of {parts}"
    return a[0], part, "half" in a, [x for x in a[1:] if x != "half"]


def span(want, stop):
    """Frames to pose: the part that is drawn, or single stills."""
    if want and "-" not in want[0]:
        return sorted(map(int, want))
    first, last = map(int, want[0].split("-")) if want else (1, stop)
    return range(max(1, first - 12), last + 1)


def cutter(C):
    """(name of the shot at frame f, how far it has come 0..1)."""
    names = [k for k in C if k != "stop"]
    now = lambda f: max((k for k in names if C[k] <= f), key=lambda k: C[k])
    after = {k: C[n] for k, n in zip(C, [*C][1:])}
    return now, lambda f: (f - C[now(f)]) / (after[now(f)] - C[now(f)])


def put(h, f, a, r, spot, turn, size=1):
    """Pose and place a hero. Returns the bones and the hero's space in the room."""
    M = h.pose(f, a, r)
    W = where(spot, turn, size)
    key(h.rig, f, location=W.translation, rotation_euler=(0, 0, turn), scale=(size,) * 3)
    return M, W


class Stroll:
    """Recorded steps from `start` to `end`, beginning at frame a. .b: the frame of arrival. at(f): (aims, root, spot, turn)."""

    def __init__(self, h, start, end, a, speed=1.0, move=WALK, t0=1.0, level=.1, go=True, stop=True, quiet=0.0):
        self.h, self.start, self.end, self.a, self.speed, self.move, self.t0, self.level, self.go, self.stop, self.quiet = h, Vector(start), Vector(end), a, speed, move, t0, level, go, stop, quiet
        d = self.end - self.start
        self.long, self.turn, self.way = d.length, math.atan2(d.x, -d.y), d.normalized()
        self.y0 = move.on(h, t0, t0, level)[1].y
        n = 1
        while self.gone(a + n) < self.long and n < 2000:
            n += 1
        self.b = a + n

    def gone(self, f):
        return self.y0 - self.move.on(self.h, self.t0 + max(f - self.a, 0) / 24 * self.speed, self.t0, self.level)[1].y

    def at(self, f, rest=None):
        """rest: aims to stop in (standing if not given)."""
        u = min(max(f, self.a), self.b)
        a, r = self.move.on(self.h, self.t0 + (u - self.a) / 24 * self.speed, self.t0, self.level)
        if self.quiet:
            a = motion.calm(self.h, a, self.quiet)
        still = max(ease(f, self.b - 6, self.b + 5) if self.stop else 0, 1 - ease(f, self.a - 3, self.a + 5) if self.go else 0)
        a, r = motion.mix(self.h, (a, Vector((r.x * .5, 0, r.z))), (rest or motion.idle(self.h, f, f / 24), Vector()), still)
        return a, r, self.start + self.way * min(self.gone(u), self.long), self.turn


def show(o, on, f):
    for p in (o, *o.children_recursive):
        key(p, f, hide_render=not on)


def brace(h, a, root, feet, knees=.15):
    """Legs that carry a body moved by root while each foot stands at feet["L" / "R"] (ankle point on the floor, hero's own space, z = height over the floor)."""
    J, out, root = h.joints, dict(a), Vector(root)
    for s, k in ((1, "L"), (-1, "R")):
        hip, knee, foot = (Vector(J[b + k][0]) for b in ("thigh.", "shin.", "foot."))
        goal = Vector(feet[k]) + Vector((0, 0, foot.z))
        out["thigh." + k], out["shin." + k] = kit.reach(hip + root, goal, (knee - hip).length, (foot - knee).length, (s * knees, -1, 0))
        out["foot." + k] = Vector((s * .25, -1, -.13))
    return out
