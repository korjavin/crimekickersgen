"""Scene 14: the wall behind the stage opens, a hundred robots stand there, and some of them walk about in the hall. Used by s14a_*.py; made for 14e to 15c too.

place = begin(sys.argv)[2]          hall as after 13c: shut box and red button on the stage, the front row with real people (s12a_extras.begin)
back = Back()                       wall in two halves and the store behind it; back.slide(f, 0..1); back.wake(frame) cloths fly off and stripes light up; back.awake() all bare and lit from the start
army = Army(12)                     cheap robots that move: army.walk(i, f, spot, turn, seconds), army.pose(i, f, aims, root, spot, turn), army.away(i, f); aims as for the real robot (army.master)
Everything is keyed; robots that nobody poses stay under the floor."""
import math
import bpy
import kit, mocap, things
from heroes import rtv02
from kit import box, hexc
from mathutils import Matrix, Vector
from scene import ease, key
from sets import rooftop
import s12a_extras
from s12a_extras import R, STAGE, away, where

BOX, DESK = Vector((1.35, 6.0, STAGE)), Vector((1.95, 5.33, STAGE))
CYCLE = (2.6333, 3.8417)                                                   # two like moments of the steady part of walk 104_19
FIRST = 9.3                                                                 # front row of the store


def begin(argv, seats=("lady", "suit", "jumper", "grey", "purple")):
    out, want, place = s12a_extras.begin(argv, seats)
    place["box"].location, place["lid"].rotation_euler.x = BOX, 0
    desk = box("console", (-.19, .19), (-.16, .16), (0, .34), kit.toon("console", hexc("#5b5d68")))
    desk.location, desk.visible_shadow = DESK, False
    place["button"] = things.button("ALL")
    place["button"].location = DESK + Vector((0, 0, .34))
    return out, want, place


class Back:
    def __init__(self, cols=10, rows=10, bare=6):
        wall = bpy.data.objects["back wall"]
        mat = wall.data.materials[0]
        for o in [o for o in bpy.data.objects if o.name.startswith("back wall")]:
            bpy.data.objects.remove(o)
        dark, floor, edge = kit.toon("store wall", hexc("#4b4656"), hexc("#393444")), kit.toon("store floor", hexc("#5d5662"), hexc("#454050")), kit.toon("console", hexc("#5b5d68"))
        new = []
        for s in (1, -1):
            new.append(box("back wall", tuple(sorted((s * 3.7, s * 7.5))), (7.6, 7.66), (0, 3.7), mat, 0))
            new.append(box("store side", tuple(sorted((s * 10, s * 10.2))), (7.8, 33), (0, 5), dark, 0))
        new += [box("back wall", (-3.7, 3.7), (7.6, 7.66), (3.05, 3.7), mat, 0), box("store back", (-10, 10), (33, 33.2), (0, 5), dark, 0), box("store floor", (-10, 10), (7.6, 33), (-.2, 0), floor, 0), box("store top", (-10, 10), (7.8, 33), (4.2, 4.4), dark, 0)]
        lamp = kit.flat("lamp", hexc("#fff4d2"), glow=True)
        new += [box("store lamp", (x - .8, x + .8), (y, y + .25), (4.16, 4.19), lamp, 0) for x in (-5, 0, 5) for y in (10, 15, 20, 25, 30)]
        self.leaves = [box("gate", tuple(sorted((0, s * 3.75))), (7.67, 7.75), (.0, 3.1), mat, 0) for s in (1, -1)]
        for s, l in zip((1, -1), self.leaves):
            rail = box("gate edge", tuple(sorted((0, s * .05))), (7.665, 7.755), (.0, 3.1), edge, 0)
            rail.parent = l
            new += [l, rail]
        for o in new:
            o.visible_shadow = False
        for o in [o for o in bpy.data.objects if o.name.startswith("banner")]:
            o.location.z += .32                                             # so that it does not hang before the heads
        d = rooftop.legion(cols, rows, bare, (1.75, 2.3), "stock")
        self.covered, self.pairs = d["covered"], d["bare"]
        for o in [*self.covered, *[o for p in self.pairs for o in p]]:
            o.location.y += FIRST
        self.lit = []
        for o in self.covered:
            r = self.pairs[0][0].copy()
            r.location = o.location
            bpy.context.collection.objects.link(r)
            self.lit.append(r)

    def slide(self, f, amount):
        for s, l in zip((1, -1), self.leaves):
            key(l, f, location=(s * 3.72 * amount, 0, 0))

    def wake(self, frame, gap=3):
        """The cloths of the front row fly off one after another, those behind drop to the floor row by row."""
        for i, (r, cloth) in enumerate(self.pairs):
            rooftop.uncover(cloth, frame + abs(2 * i - len(self.pairs) + 1), 14)
            rooftop.wake([r], frame + 8 + abs(2 * i - len(self.pairs) + 1))
        for o, r in zip(self.covered, self.lit):
            j = round((o.location.y - FIRST) / 2.3)
            t = frame + 4 + gap * j + round(abs(o.location.x)) % 3
            y, x = o.location.y, o.location.x
            for k in range(9):
                key(o, t + k, location=(x, y + .10 * k, -2.6 * (k / 8) ** 1.5), hide_render=k == 8)
            key(o, 0, hide_render=False)
            rooftop.wake([r], t + 6)

    def awake(self):
        for o in (*self.covered, *[c for _, c in self.pairs]):
            for x in (o, *o.children):
                x.hide_render = True
        for r in (*self.lit, *[r for r, _ in self.pairs]):
            r["glow"] = 1.0


PIECES = {"chest": ("hips", "spine", "chest", "neck", "cuffs"), "head": ("head",), **{b + k: (b + k,) for k in "LR" for b in ("arm.", "fore.", "thigh.", "shin.", "foot.")}, **{"hand." + k: ("hand." + k, *[f"grip{i}.{k}" for i in range(3)]) for k in "LR"}}


class Army:
    """n robots out of 14 still pieces each, moved like the real one. shortcut: hands do not open, the barrel does not bend; take heroes.rtv02 for close pictures."""

    def __init__(self, n, ratio=.35):
        self.master = m = rtv02.build()
        self.gait = rtv02.Gait(m, mocap.Move("104_19"))
        rest = m.pose(1, dict(m.hang), Vector())
        self.rest = {b: rest[b].inverted() for b in PIECES}
        away(m, 1)
        first = {}
        for b, bones in PIECES.items():
            first[b] = rooftop.light_robot("army." + b, ratio, bones)
            first[b].rotation_mode = "QUATERNION"
        self.men = [first] + [{b: o.copy() for b, o in first.items()} for _ in range(n - 1)]
        for man in self.men:
            for o in man.values():
                if not o.users_collection:
                    bpy.context.collection.objects.link(o)
                o["glow"] = 1.0
                o.location = (0, 0, -60)

    def __len__(self):
        return len(self.men)

    def pose(self, i, f, aims, root, spot, turn):
        M, W = self.master.pose(f, aims, root), where(spot, turn)
        for b, o in self.men[i].items():
            at, q, _ = (W @ M[b] @ self.rest[b]).decompose()
            key(o, f, location=at, rotation_quaternion=q)
        return M

    def walk(self, i, f, start, turn, t, much=lambda a, r: a):
        """He has walked t seconds from `start`, about 1.1 m a second. much(aims, root) may change the arms. Returns where he is."""
        A, B = CYCLE
        turns, s = divmod(t, B - A)
        y = lambda x: self.gait.at(x)[1].y
        a, r = self.gait.at(A + s)
        gone = (y(B) - y(A)) * turns + r.y - y(A)
        spot = Vector(start) - Vector((math.sin(turn), -math.cos(turn), 0)) * gone
        self.pose(i, f, much(a, r), Vector((r.x, 0, r.z)), spot, turn)
        return spot

    def away(self, i, f):
        for o in self.men[i].values():
            key(o, f, location=(0, 0, -60))


