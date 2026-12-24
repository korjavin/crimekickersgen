"""Real people's movement (moves/*.bvh, CMU database) put on our heroes."""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from kit import reach
from mathutils import Matrix, Quaternion, Vector

MAP = {"hips": "Hips", "spine": "LowerBack", "chest": "Spine1", "neck": "Neck1", "head": "Head"}
for _k, _s in (("L", "Left"), ("R", "Right")):
    MAP.update({f"arm.{_k}": _s + "Arm", f"fore.{_k}": _s + "ForeArm", f"hand.{_k}": _s + "Hand",
                f"thigh.{_k}": _s + "UpLeg", f"shin.{_k}": _s + "Leg", f"foot.{_k}": _s + "Foot"})
TURN = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))          # their y-up, facing +z -> our z-up, facing -y


class Move:
    """A recorded move. `at(hero, seconds)` gives (aims, root) for Hero.pose(), heading along -Y from the start point."""

    def __init__(self, name):
        words = iter((Path(__file__).parent / "moves" / f"{name}.bvh").read_text().split())
        self.off, self.up, self.kids, self.ch, stack, j = {}, {}, {}, [], [], None
        for w in words:
            if w in ("ROOT", "JOINT"):
                j = next(words)
                self.up[j] = stack[-1] if stack else None
                self.kids.setdefault(self.up[j], []).append(j)
            elif w == "End":
                next(words)
                j = None
            elif w == "{":
                stack.append(j)
            elif w == "}":
                stack.pop()
            elif w == "OFFSET":
                o = Vector([float(next(words)) for _ in range(3)])
                if stack[-1]:
                    self.off[stack[-1]] = o
            elif w == "CHANNELS":
                self.ch += [(stack[-1], next(words)) for _ in range(int(next(words)))]
            elif w == "Frames:":
                n = int(next(words))
            elif w == "Time:":
                self.fps = 1 / float(next(words))
                break
        self.data = np.array([float(x) for x in words]).reshape(n, -1)[1:]       # the first frame is a T-pose
        self.length = (len(self.data) - 1) / self.fps
        a, b = (self._joints(i)[1]["Hips"] for i in (0, len(self.data) - 1))
        d = b - a
        if d.xy.length < 15:                                                     # standing: use where the hips face
            d = self._joints(0)[0]["Hips"] @ Vector((0, -1, 0))
        self.spin = Quaternion((0, 0, 1), math.atan2(-1, 0) - math.atan2(d.y, d.x))
        self.start = a
        self.ground = min(self._joints(i)[1][s + "Foot"].z for i in range(0, len(self.data), 10) for s in ("Left", "Right"))

    def _joints(self, i):
        rot, pos = {}, {}
        loc, q = {}, {}
        for (j, c), v in zip(self.ch, self.data[i]):
            if c.endswith("position"):
                loc.setdefault(j, Vector((0, 0, 0)))["XYZ".index(c[0])] = v
            else:
                ax = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[c[0]]
                q[j] = q.get(j, Quaternion()) @ Quaternion(ax, math.radians(v))
        for j, p in self.up.items():
            rot[j] = (rot[p] if p else Quaternion()) @ q.get(j, Quaternion())
            pos[j] = pos[p] + rot[p] @ self.off[j] if p else loc[j].copy()
        T = TURN.to_quaternion()
        return {j: T @ r @ T.inverted() for j, r in rot.items()}, {j: TURN @ p for j, p in pos.items()}

    @lru_cache(maxsize=None)
    def _frame(self, i):
        rot, pos = self._joints(i)
        return {j: self.spin @ r for j, r in rot.items()}, {j: self.spin @ Vector((p.x - self.start.x, p.y - self.start.y, p.z - self.ground)) for j, p in pos.items()}

    @lru_cache(maxsize=None)
    def _lift(self, hero, size):
        """Raise the hips until the straightest leg of the whole move is almost straight; else heroes look crouched."""
        J, best = hero.joints, 1.0
        full = sum((Vector(J[b][1]) - Vector(J[b][0])).length for b in ("thigh.L", "shin.L")) * .997
        for i in range(0, len(self.data), 5):
            aims, root = self.at(hero, i / self.fps, fit=False)
            hips = Vector(J["hips"][0])
            for k, S in (("L", "Left"), ("R", "Right")):
                hip = hips + root + aims["hips"] @ (Vector(J["thigh." + k][0]) - hips)
                foot = self._frame(i)[1][S + "Foot"] * size + Vector((0, 0, J["foot.L"][0][2]))
                flat = (hip - foot).xy.length
                best = min(best, math.sqrt(max(0, full ** 2 - flat ** 2)) - (hip.z - foot.z))
        return best

    @lru_cache(maxsize=None)
    def cycle(self, start=0.0):
        """(from, to) seconds of the two moments after `start` that look most alike: one full cycle of a walk or a run."""
        n, keys = len(self.data), [i for i, (_, c) in enumerate(self.ch) if c.endswith("rotation")]
        legs = [i for i in keys if any(w in self.ch[i][0] for w in ("Leg", "Foot", "Arm"))]
        lo, best = round(start * self.fps), None
        for a in range(lo, n - round(.55 * self.fps), 2):
            for b in range(a + round(.55 * self.fps), min(n, a + round(1.4 * self.fps)), 2):
                d = np.abs((self.data[a, legs] - self.data[b, legs] + 180) % 360 - 180).mean()
                best = min(best or (d, a, b), (d, a, b))
        return best[1] / self.fps, best[2] / self.fps

    def on(self, hero, seconds, start=0.0, level=0.0):
        """Like at(), but goes on for ever by repeating one cycle."""
        a, b = self.cycle(start)
        turns, t = divmod(max(seconds - a, 0), b - a)
        aims, root = self.at(hero, min(seconds, a) if seconds < a else a + t, level)
        gone = self.at(hero, b, level)[1] - self.at(hero, a, level)[1]
        return aims, root + Vector((gone.x, gone.y, 0)) * turns

    def at(self, hero, seconds, level=0.0, fit=True):
        """level: radians to lift the chin, for people recorded looking at the floor."""
        i = min(max(round(seconds * self.fps), 0), len(self.data) - 1)
        rot, pos = self._frame(i)
        J = hero.joints
        way = lambda b: (Vector(J[b][1]) - Vector(J[b][0]))
        aims = {b: rot[MAP[b]] for b in ("hips", "spine", "chest", "neck", "head")}
        aims["head"] = aims["head"] @ Quaternion((1, 0, 0), -level)
        for k, s in (("L", 1), ("R", -1)):
            for b, roll in (("arm.", .15), ("fore.", .55), ("hand.", .85)):
                flat = way(b + k).rotation_difference(Vector((s, 0, 0)))
                aims[b + k] = rot[MAP[b + k]] @ Quaternion((1, 0, 0), -math.pi / 2 * roll) @ flat
        # Hips and feet keep their recorded places, scaled to our hero's legs, so that feet do not slide.
        up, lo = way("thigh.L").length, way("shin.L").length
        size = (up + lo) / (self.off["LeftLeg"].length + self.off["LeftFoot"].length)
        base = Vector((0, 0, J["foot.L"][0][2]))
        hips = Vector(J["hips"][0])
        mid = (Vector(J["thigh.L"][0]) + Vector(J["thigh.R"][0])) / 2
        root = (pos["LeftUpLeg"] + pos["RightUpLeg"]) / 2 * size + base - aims["hips"] @ (mid - hips) - hips
        root.z += self._lift(hero, size) if fit else 0
        for k, S in (("L", "Left"), ("R", "Right")):
            hip = hips + root + aims["hips"] @ (Vector(J["thigh." + k][0]) - hips)
            foot = pos[S + "Foot"] * size + base
            knee = pos[S + "Leg"] - (pos[S + "UpLeg"] + pos[S + "Foot"]) / 2
            for b, want in zip(("thigh.", "shin."), reach(hip, foot, up, lo, knee + Vector((0, -.5, 0)))):
                q = rot[MAP[b + k]]
                aims[b + k] = (q @ way(b + k)).rotation_difference(want) @ q
            aims["foot." + k] = rot[MAP["foot." + k]] @ way("foot." + k).rotation_difference(TURN @ self.off[S + "ToeBase"])
        return aims, root
