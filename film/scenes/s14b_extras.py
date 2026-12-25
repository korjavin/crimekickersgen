"""Scene 14 from the steam on, and scene 15: the hall after the army has marched out, the heap of robots, the ceiling that breaks. Used by s14b_*.py, s15_*.py.

place = begin(sys.argv, empty=False)[2]   hall with the open, empty store behind the stage. empty: the guests have fled, their chairs stand and lie about
heap = Heap(); heap.lie(f) / heap.fly(f, start)      the robots in the corner at HEAP, or on their way there; heap.glow(f, 0..1) their stripes
roof = Roof()                             a ceiling whose middle can fall: roof.pieces {name: object}, roof.home {name: place}; roof.crack(frame) shows the cracks, roof.broken(frame) only the rim
light = Beams()                           sunlight through the hole: light.at(f, 0..1)"""
import math, random, sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import bmesh
import bpy
import kit, mocap, things
from heroes import rtv02
from kit import box, hexc, tube
from mathutils import Matrix, Quaternion, Vector, noise
from scene import ease, key
from sets import rooftop
from spark import clear
from s12a_extras import X, Zt
import s14a_army

H, HEAP = 3.7, Vector((5.45, 3.55, 0))
WALK, RUN = mocap.Move("104_19"), mocap.Move("16_35")


def begin(argv, empty=False):
    out, want, place = s14a_army.begin(argv, ())
    place["back"] = s14a_army.Back(0, 0, 0)
    place["back"].slide(1, 1)
    crowd = [o for o in bpy.data.objects if o.instance_type == "COLLECTION"]
    place["crowd"] = []
    if empty:
        seat = things.chair()
        home = bpy.data.collections.new("empty chair")
        for o in (seat, *seat.children_recursive):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            home.objects.link(o)
        rnd = random.Random(4)
        for i, o in enumerate(crowd):
            o.instance_collection, o.scale = home, (1, 1, 1)
            o.rotation_euler.z += rnd.uniform(-.25, .25)
            if i % 5 == 2:                                                  # knocked over as they ran
                o.rotation_euler.x, o.location.z = -math.pi / 2, .24
    else:
        for o in crowd:
            if abs(o.location.x) < 3.6 and o.location.y > -1.7:
                o.hide_render = True
            else:
                place["crowd"].append((o, o.location.copy(), o.rotation_euler.z))
    return out, want, place


def fuss(place, f):
    """The guests who still sit there lean, look and shrink back."""
    for i, (o, at, z) in enumerate(place["crowd"]):
        key(o, f, location=at + Vector((0, 0, .03 * abs(math.sin(f * .31 + i)))), rotation_euler=(-.10, .07 * math.sin(f * .33 + i), z + .15 * math.sin(f * .13 + i)))


def walker(h, t, move=WALK, start=1.2, level=.05):
    """A walk that has lasted t seconds: (aims, root over the start, metres gone)."""
    a, r = move.on(h, start + t, start, level)
    return a, Vector((r.x, 0, r.z)), move.on(h, start, start, level)[1].y - r.y


def speed(h, move=WALK, start=1.2):
    return walker(h, 5, move, start)[2] / 5


ahead = lambda turn: Vector((math.sin(turn), -math.cos(turn), 0))


# ---------- robots as whole pieces ----------

def stiff(name, ratio, **bent):
    """The robot as one still mesh with other arms and legs: bent = {"armL": direction, ...}. Origin in the middle of the barrel."""
    real = rtv02.build

    def build():
        h = real()
        h.hang.update({b[:-1] + "." + b[-1]: Vector(v) for b, v in bent.items()})
        return h
    rtv02.build = build                                                     # light_robot poses what build() hangs
    try:
        o = rooftop.light_robot(name, ratio)
    finally:
        rtv02.build = real
    o.data.transform(Matrix.Translation((0, 0, -1.15)))
    o.rotation_mode, o["glow"] = "QUATERNION", 1.0
    return o


class Heap:
    RINGS = ((.40, 1.60, 12), (.95, 1.12, 9), (1.50, .62, 5), (1.95, .12, 2))

    def __init__(self, ratio=.30):
        kinds = [stiff("heap a", ratio, armL=(1, -.3, .5), foreL=(.6, -.5, .8), handL=(.6, -.5, .8), armR=(-1, .2, -.1), foreR=(-.8, -.6, .1), handR=(-.8, -.6, .1), thighL=(.3, -.7, -.8), shinL=(.2, .2, -1)),
                 stiff("heap b", ratio, armL=(.8, -.7, -.2), foreL=(.3, -1, .3), handL=(.3, -1, .3), armR=(-.8, -.3, .9), foreR=(-.5, -.4, 1), handR=(-.5, -.4, 1), thighR=(-.35, -.5, -.9), shinR=(-.3, .5, -1)),
                 stiff("heap c", ratio, armL=(1, .1, -.5), foreL=(.8, -.5, -.6), handL=(.8, -.5, -.6), armR=(-.9, -.6, .2), foreR=(-.3, -1, -.1), handR=(-.3, -1, -.1), thighL=(.5, .1, -1), thighR=(-.4, -.3, -1))]
        rnd, self.men, n = random.Random(11), [], 0
        for z, far, count in self.RINGS:
            for i in range(count):
                o = kinds[n] if n < 3 else kinds[n % 3].copy()
                if n >= 3:
                    bpy.context.collection.objects.link(o)
                a = math.tau * i / count + z * 2 + rnd.uniform(-.12, .12)
                slot = HEAP + Vector((far * math.cos(a), far * math.sin(a) * 1.05, z))
                out = Vector((math.cos(a + rnd.uniform(-.9, .9)), math.sin(a + rnd.uniform(-.9, .9)), rnd.uniform(-.35, .35)))
                q = Vector((0, 0, 1)).rotation_difference(out * rnd.choice((1, 1, -1))) @ Zt(rnd.uniform(0, 6.3))
                self.men.append((o, slot, q, rnd.uniform(0, 1), Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized()))
                n += 1

    def lie(self, f, shake=0.0):
        for i, (o, p, q, *_) in enumerate(self.men):
            key(o, f, location=p + Vector((0, 0, .02 * shake * math.sin(f * 2.3 + i))), rotation_quaternion=q)

    @staticmethod
    def spots():
        """Where they stand before the storm: half of them on the floor, the others on the stage and in the store."""
        free = [(1.0, 2.5), (1.9, 3.7), (2.6, 1.6), (3.5, 3.0), (4.5, 1.9), (5.3, 3.5), (3.0, 4.5), (4.6, 4.6), (6.2, 2.4), (.2, 4.2), (1.9, .7), (6.3, 4.8), (3.7, .5), (5.4, .6)]
        up = [(-2.8, 6.3), (.1, 6.4), (1.5, 7.3), (3.0, 6.3), (-1.4, 7.4), (2.6, 8.6), (.6, 9.0), (-.9, 9.2), (-2.6, 8.8), (1.5, 10.4), (-.2, 10.9), (3.1, 10.8), (-1.9, 10.8), (.8, 12.2)]
        return [Vector((x, y, 1.15)) for x, y in free] + [Vector((x, y, 1.15 + s14a_army.STAGE * (y < 7.7))) for x, y in up]

    def fly(self, f, start):
        """They grope about; from `start` on the storm takes them, the nearest first, whirls them round and throws them on the heap. Returns when each lands."""
        lands, spots = [], self.spots()
        way = (HEAP - Vector((-1.6, 1.9, 0))).normalized()
        side = Vector((-way.y, way.x, 0))
        for n, i in enumerate(sorted(range(len(self.men)), key=lambda i: self.men[i][1].z)):
            o, slot, q, u0, axis = self.men[i]
            p, t0, long = spots[n], start + 1.5 * n + 6 * u0, 30 + 8 * u0
            lands.append(t0 + long)
            u = min(max((f - t0) / long, 0), 1)
            grope = Zt(u0 * 6.3 + .5 * math.sin(f * .06 + 6 * u0)) @ X(.10 * math.sin(f * .2 + 5 * u0))
            if u <= 0:
                lean = ease(f, t0 - 9, t0)
                key(o, f, location=p + way * .25 * lean + Vector((.03 * math.sin(f * .2 + n), 0, 0)), rotation_quaternion=Quaternion(side, .45 * lean) @ grope)
                continue
            e, ph, whirl = u ** 1.35, 5 + 7 * u + 6 * u0, math.sin(math.pi * u)
            at = p.lerp(slot, e) + (side * math.cos(ph) * .8 + Vector((0, 0, math.sin(ph) * .45 + 1.0))) * whirl
            at.x, at.z = min(at.x, 6.9), min(max(at.z, .35), 2.9)
            if u >= 1:
                at.z += .06 * math.sin((f - t0 - long) * 1.4) * math.exp(-(f - t0 - long) * .3)
            key(o, f, location=at, rotation_quaternion=Quaternion(axis, 9 * (1 - u) * min(1, u * 5)) @ grope.slerp(q, e))
        return lands

    def glow(self, f, amount):
        for o, *_ in self.men:
            o["glow"] = float(amount)
            o.keyframe_insert('["glow"]', frame=f)


def lamps_off(frame):
    """The lamps in the ceiling go out."""
    tree = bpy.data.materials["lamp"].node_tree
    c = next(n for n in tree.nodes if n.type == "EMISSION").inputs[0]
    for f, v in ((frame - 1, "#fff4d2"), (frame, "#a08f8c")):
        c.default_value = (*hexc(v), 1)
        c.keyframe_insert("default_value", frame=f)


# ---------- the ceiling ----------

HOLE = Vector((0, 2.35, 0))
SEEDS = {"mid": (0, 2.45), "left": (-1.05, 2.75), "right": (1.05, 2.60), "front": (-.25, 1.55), "back": (.25, 3.40), "fl": (-1.45, 1.55), "fr": (1.25, 1.40), "bl": (-1.35, 3.60), "br": (1.50, 3.65),
         "far l": (-2.15, 2.35), "far r": (2.15, 2.55)}


def _fine(points, step=.22):
    """An outline in short bits, bent by its place: every crack bends the same way for the pieces on both its sides."""
    out = []
    for a, b in zip(points, points[1:] + points[:1]):
        n = max(1, round((b - a).length / step))
        for i in range(n):
            p = a.lerp(b, i / n)
            v = noise.noise_vector(Vector((p.x * 2.6, p.y * 2.6, 3.3)))
            out.append(Vector((p.x + .13 * v.x, p.y + .13 * v.y, 0)))
    return out


def _rim():
    return [HOLE + Vector((2.55 * k * math.cos(a), 1.95 * k * math.sin(a), 0)) for a, k in ((math.tau * i / 14, 1 + .09 * math.sin(i * 2.3)) for i in range(14))]


def _cells():
    """The hole cut into pieces: each keeps what is nearest to its seed."""
    cells = {}
    for n, s in SEEDS.items():
        s, poly = Vector((*s, 0)), _rim()
        for m, t in SEEDS.items():
            if m == n:
                continue
            t = Vector((*t, 0))
            mid, d, new = (s + t) / 2, t - s, []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                u, v = (a - mid).dot(d), (b - mid).dot(d)
                if u <= 0:
                    new.append(a)
                if u * v < 0:
                    new.append(a.lerp(b, u / (u - v)))
            poly = new
        cells[n] = poly
    return cells


def concrete():
    return bpy.data.materials.get("concrete") or kit.toon("concrete", hexc("#b39a8e"), hexc("#75625f"))


def ink(o, width=.012):
    old = set(bpy.data.objects)
    kit.ink_outline(o, width)
    for c in set(bpy.data.objects) - old:
        c.parent, c.matrix_parent_inverse, c.matrix_basis = o, Matrix(), Matrix()
        for s in c.material_slots:
            s.link, s.material = "OBJECT", bpy.data.materials["ink"]
    return o


def rock(name, size, seed=0):
    """A broken lump of concrete about `size` across, flat faces."""
    rnd, b = random.Random(seed), bmesh.new()
    for _ in range(13):
        d = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized()
        b.verts.new((d.x * size * .5, d.y * size * .42, d.z * size * .30))
    hull = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=[v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(concrete())
    return ink(o, min(.012, size * .05))


def litter(spots, seed=0):
    """Lumps of concrete on the floor: (x, y, size)."""
    out = []
    for i, (x, y, size) in enumerate(spots):
        o = rock("litter", size, seed + i)
        o.location, o.rotation_euler.z = (x, y, size * .20), i * 1.7
        out.append(o)
    return out


class Roof:
    def __init__(self, sky=True):
        mat = bpy.data.objects["ceiling"].data.materials[0]
        for o in [o for o in bpy.data.objects if o.name.startswith("ceiling")]:
            bpy.data.objects.remove(o)
        lamps = [o for o in bpy.data.objects if o.name.startswith("lamp") and o.type == "MESH" and abs(o.data.vertices[0].co.x) < 1.5 and 1.5 < o.data.vertices[0].co.y < 4]
        rim = _fine(_rim())
        n, X1, Y0, Y1 = len(rim), 7.6, -8.1, 7.7
        ray = []
        for p in rim:                                                       # the ceiling round the hole, out to the walls
            d = p - HOLE
            ray.append(HOLE + d * min((math.copysign(X1, d.x) - HOLE.x) / d.x if abs(d.x) > 1e-6 else 99, ((Y1 if d.y > 0 else Y0) - HOLE.y) / d.y if abs(d.y) > 1e-6 else 99))
        v, f = [(p.x, p.y, H) for p in rim + ray], []
        for i in range(n):
            j = (i + 1) % n
            a, b = ray[i], ray[j]
            if abs(a.x - b.x) > 1e-3 and abs(a.y - b.y) > 1e-3:             # round a corner of the room
                v.append((math.copysign(X1, a.x + b.x), Y1 if a.y + b.y > 2 * HOLE.y else Y0, H))
                f.append((i, j, n + j, len(v) - 1, n + i))
            else:
                f.append((i, j, n + j, n + i))
        kit.mesh("roof", (v, f), mat, False)
        kit.mesh("roof edge", ([(p.x, p.y, z) for z in (H, H + .30) for p in rim], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), concrete(), False)
        line = kit.flat("roof ink", kit.INK, glow=True)
        ring = lambda pts, z, r: tube([(p.x, p.y, z, r, r) for p in pts + pts[:1]], len(pts) * 2, 6, (0, 0, 1))
        self.edge = kit.mesh("roof line", ring(rim, H, .012), line)

        self.whole = [kit.mesh("roof plug", ([(p.x, p.y, H) for p in rim], [tuple(range(n))]), mat, False)]     # an unbroken ceiling, until it cracks

        def inside(p):
            hit = False
            for a, b in zip(rim, rim[1:] + rim[:1]):
                if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (p.y - a.y) / (b.y - a.y) * (b.x - a.x):
                    hit = not hit
            return hit
        for o in [o for o in bpy.data.objects if o.name.startswith("seam")]:
            c = [q.co for q in o.data.vertices]
            lo, hi = ([fn(q[i] for q in c) for i in range(3)] for fn in (min, max))
            if lo[0] < 2.9 and hi[0] > -2.9 and lo[1] < 4.6 and hi[1] > .1:
                k, bits, m = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1, [], 96
                for i in range(m):
                    a, b = lo[:], hi[:]
                    a[k], b[k] = lo[k] + (hi[k] - lo[k]) * i / m, lo[k] + (hi[k] - lo[k]) * (i + 1) / m
                    if not inside(Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))):
                        bits.append([(a[0], a[1], H - .003), (b[0], a[1], H - .003), (b[0], b[1], H - .003), (a[0], b[1], H - .003)])
                kit.mesh("roof seam", ([p for q in bits for p in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(bits))]), o.data.materials[0], False)
                self.whole.append(o)                                        # the unbroken lines, until it cracks
        self.pieces, self.home, cracks = {}, {}, []
        steel, rnd = kit.toon("rebar", hexc("#6d5a57"), hexc("#43363a")), random.Random(2)
        for name, cell in _cells().items():
            pts = _fine(cell)
            c = sum(pts, Vector()) / len(pts)
            m, q = len(pts), [(p - c) * .985 for p in pts]
            geo = [(p.x, p.y, -.14) for p in q] + [(p.x * .93, p.y * .93, .14) for p in q]
            o = kit.mesh("slab " + name, (geo, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), concrete(), False)
            o.data.materials.append(mat)
            for p in o.data.polygons:
                if len(p.vertices) == m and p.center.z < 0:
                    p.material_index = 1
            ink(o, .014)
            for _ in range(3):                                              # iron that stuck in the concrete
                p = q[rnd.randrange(m)]
                a, b = p * .9, p + p.normalized() * rnd.uniform(.14, .30) + Vector((0, 0, rnd.uniform(-.11, .10)))
                bar = kit.mesh("rebar", tube([(a.x, a.y, 0, .013, .013), (*(a.lerp(b, .6) + Vector((0, 0, .02))), .013, .013), (*b, .013, .013)], 8, 8), steel)
                bar.parent = o
            o.location = self.home[name] = Vector((c.x, c.y, H + .142))
            o.rotation_mode = "QUATERNION"
            self.pieces[name] = o
            line_ = kit.mesh("cracks", ring([p - c for p in pts], -.147, .013), line)     # goes with its piece
            line_.parent = o
            cracks.append(line_)
        for o in lamps:                                                     # this lamp hangs on the middle piece and falls with it
            o.parent, o.matrix_parent_inverse = self.pieces["mid"], Matrix.Translation(-self.home["mid"])
        self.irons = []
        for i in range(11):                                                 # and out of the rim
            p = rim[(i * n) // 11]
            d = (HOLE - p).normalized()
            self.irons.append(kit.mesh("rebar", tube([(*(p + Vector((0, 0, H + .12))), .014, .014), (*(p + d * .20 + Vector((0, 0, H + .10))), .014, .014),
                                    (*(p + d * rnd.uniform(.3, .5) + Vector((rnd.uniform(-.1, .1), 0, H - rnd.uniform(-.05, .15)))), .014, .014)], 8, 8), steel))
        self.cracks = cracks + [c for o in self.pieces.values() for c in (o, *o.children) if not c.name.startswith(("cracks", "lamp"))]
        for o in (*self.cracks, self.edge, *self.irons, *self.whole):
            key(o, 0, hide_render=o not in self.whole)
        for o in bpy.data.objects:
            if o.name.startswith(("roof", "cracks", "rebar", "slab")):
                o.visible_shadow = False
        if sky:
            blue, white = kit.flat("day", hexc("#8fc7f0"), glow=True), kit.flat("cloud white", hexc("#ffffff"), glow=True)
            box("day", (-14, 14), (-8, 20), (11, 11.1), blue, 0).visible_shadow = False
            for x, y, w in ((-1.6, 4.6, 1.5), (2.2, 7.4, 1.9), (1.2, 1.6, 1.2), (-4.0, 8.5, 1.8)):
                kit.blob("day cloud", [kit.ball((x + w * dx, y + w * dy, 10.8), (w * r, w * r * .7, .1)) for dx, dy, r in ((0, 0, .5), (.5, .1, .36), (-.5, .05, .34), (.15, .28, .36))], white, .08, 2).visible_shadow = False

    def crack(self, frame):
        for o in (*self.cracks, self.edge, *self.whole):
            key(o, frame, hide_render=o in self.whole)

    def broken(self, frame=0):
        """From this frame on the pieces are loose: iron sticks out of the rim."""
        for o in (*self.cracks, self.edge, *self.whole, *self.irons):
            key(o, frame, hide_render=o in self.whole)


def pale(bursts):
    """Dust under a ceiling is lit by nothing: give it one light colour."""
    m = kit.flat("ceiling dust", hexc("#e6d8c8"))
    for b in bursts:
        for o in b.bits:
            o.data = o.data.copy()
            o.data.materials[0] = m


class Beams:
    """Shafts of winter sun that fall through the hole along `way`, and their light on the floor."""

    def __init__(self, way=(-.30, -.16, -1), alpha=.055):
        w = Vector(way) / -way[2]
        glow, floor = clear("sunbeam", "#ffe9b4", alpha), clear("sun on the floor", "#ffe7b0", .42)
        self.dials = [(next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER").inputs[0], a) for m, a in ((glow, alpha), (floor, .42))]
        for x, y, rx, ry in ((-1.45, 2.5, .42, .8), (-.45, 3.2, .30, .6), (.45, 2.2, .36, 1.0), (1.45, 2.8, .46, .8), (-.6, 1.4, .30, .45)):
            top = [Vector((x + rx * math.cos(a), y + ry * math.sin(a), H + .2)) for a in (math.tau * j / 12 for j in range(12))]
            kit.mesh("beam", ([tuple(p) for p in top + [p + w * (p.z - .02) for p in top]], [(j, (j + 1) % 12, 12 + (j + 1) % 12, 12 + j) for j in range(12)]), glow)
        rim = [p + Vector((0, 0, H)) for p in _fine(_rim())]
        kit.mesh("floor light", ([tuple(p + w * (p.z - .012)) for p in rim], [tuple(range(len(rim)))]), floor, False)
        self.parts = [o for o in bpy.data.objects if o.name.startswith(("beam", "floor light"))]
        for o in self.parts:
            o.visible_shadow = False

    def at(self, f, amount):
        for s, a in self.dials:
            s.default_value = a * amount
            s.keyframe_insert("default_value", frame=f)
        for o in self.parts:
            key(o, f, hide_render=amount <= 0)


# where the pieces end: on his back (14i), or on the floor round the free middle (scene 15)
K, GIANT = 2.45, Vector((0, 3.05, 0))                                     # Marcel under the ceiling: size and place
HELD = ("mid", "left", "right", "front", "back")
FLOOR = {"fl": ((-2.55, 1.00, .17), (.10, -.06, .5)), "fr": ((2.45, .95, .17), (.06, .10, -.6)), "far l": ((-3.35, 2.75, .30), (.05, .42, .3)), "far r": ((3.45, 2.55, .30), (-.08, -.40, -.2)),
         "bl": ((-2.65, 4.05, .16), (.05, .04, 1.1)), "br": ((2.75, 4.10, .16), (-.06, .05, -.8)),
         "mid": ((3.55, 3.45, .62), (.30, -.55, .4)), "left": ((-3.70, 3.60, .55), (-.20, .50, .2)), "right": ((3.95, 1.55, .52), (.15, -.48, 1.1)), "front": ((-3.75, 1.70, .50), (.10, .45, 2.0)), "back": ((.55, 4.62, .30), (.62, .05, .2))}
RUBBLE = [(-1.95, 1.75, .26), (-1.60, .55, .16), (1.75, 1.75, .22), (1.95, .35, .18), (-2.2, 3.3, .30), (2.1, 3.25, .26), (-1.2, 3.95, .20), (1.35, 4.05, .24), (-2.95, .25, .18), (3.05, .20, .22), (-.9, .15, .11), (.95, -.05, .12), (-3.4, 4.5, .2), (3.5, 4.55, .2), (.15, 4.1, .13)]


def laid(name):
    """(place, turn) of a piece on the floor in scene 15."""
    from mathutils import Euler
    p, e = FLOOR[name]
    return Vector(p), Euler(e).to_quaternion()
