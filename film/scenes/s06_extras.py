"""Scene 6, what its three parts share: the runaway truck on the hill, the bus with its children, mud, stance and swords. Used by s06_roll.py, s06_four.py, s06_cheer.py."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import kit, motion, things
from heroes import children
from kit import hexc
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree
from scene import ease, key
from sets import street, vehicles

R = math.radians
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
where = lambda spot, turn, k=1: Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(k, 4)
SLOPE = math.atan(.42)                                                  # of the hill above y 8


def begin(argv):
    """Arguments, stage and street: (out, wanted frames, place)."""
    args = argv[argv.index("--") + 1:]
    s = kit.stage(bg="#d59a8a", night=street.LOOK["steep"])
    s.render.resolution_x, s.render.resolution_y = (1280, 720) if "half" in args else (1920, 1080)
    return args[0], [a for a in args[1:] if a != "half"], street.build("steep")


def pick(want, stop):
    """Only what will be drawn is posed."""
    if want and "-" not in want[0]:
        return sorted(map(int, want))
    a, b = map(int, want[0].split("-")) if want else (1, stop)
    return range(max(1, a - 12), b + 1)


def badge_on(dad):
    return things.wear(dad, things.badge(), .085, 1.36)


# ---------- truck and bus ----------

class Truck:
    FRONT, LONG, NOSE = 2.62, 4.97, 3.56                                # front axle, wheelbase, front of the cab, metres from its origin

    def __init__(self):
        self.v = vehicles.truck()
        self.root = self.v["root"]

    def at(self, f, y, x=0.0, sink=0.0, nod=0.0, lock=None, shake=0.0, yaw=0.0):
        """Front wheels at y on the hill. sink: metres into the mud; lock: the wheels stand still as they were at this y. Returns its matrix."""
        back = y + self.LONG
        for _ in range(4):
            back = y + math.sqrt(self.LONG ** 2 - (street.hill(back) - street.hill(y)) ** 2)
        tilt = math.atan2(street.hill(back) - street.hill(y), back - y) + nod
        j = shake * math.sin(f * 2.4)
        spot = Vector((x, y + self.FRONT * math.cos(tilt), street.hill(y) + self.FRONT * math.sin(tilt) - sink + .5 * j))
        key(self.root, f, location=spot, rotation_euler=(tilt + .010 * j / .02, .012 * shake / .02 * math.sin(f * 1.7), yaw))
        vehicles.roll(self.v, f, -(y if lock is None else max(y, lock)) / math.cos(tilt))
        self.v["steering"].rotation_euler.z = .5 * math.sin(f * .16) + .2 * math.sin(f * .41)
        self.v["steering"].keyframe_insert("rotation_euler", frame=f)
        return Matrix.Translation(spot) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")


BUS = Vector((-1.0, -2.25, 0))                                          # it stands across the road, front to +X; its uphill wall is at y -1.05


class Bus:
    def __init__(self, kids=6):
        self.v = vehicles.bus()
        self.v["root"].location, self.v["root"].rotation_euler.z = BUS, math.pi / 2
        self.kids = [children.build(i) for i in range(kids)]

    def seat(self, i, uphill=True):
        p = self.v["windows"]["left" if uphill else "right"][i]
        return Vector((BUS.x - p.y, BUS.y + p.x, p.z)), math.pi if uphill else 0.0

    def kid(self, f, n, window, aims, uphill=True, root=(0, 0, 0), turn=0.0):
        h = self.kids[n]
        h.pose(f, aims, Vector(root))
        spot, way = self.seat(window, uphill)
        key(h.rig, f, location=spot, rotation_euler=(0, 0, way + turn))


# ---------- mud ----------

def mud(name, half, long, seed=0, ground=None, grain=1.0):
    """A thick lobed puddle, origin at its lower end, running along +Y. ground(y): height under it; scale x and y to let it spread."""
    n, m, tau = 60, 90, 2 * math.pi
    lit, dark = hexc("#7a4a26"), hexc("#43261a")
    mat = kit.toon(name, lit, dark, zone=hexc("#b98048"), zone_shade=hexc("#6b4029"))
    lobe = lambda a: 1 + .10 * math.sin(3 * a + seed) + .07 * math.sin(7 * a + 2 * seed) + .05 * math.sin(11 * a + 1)
    pts, faces = [], []
    for i in range(n + 1):
        for j in range(m):
            a, r = tau * j / m, i / n
            x, y = r * lobe(a) * math.cos(a) * half, long / 2 + r * lobe(a) * math.sin(a) * long / 2
            lump = noise.noise(Vector((x * 1.5 * grain, y * 1.1 * grain, seed)))
            z = max(.03, .065 + .085 * lump + .035 * math.sin(y * 7 * grain + 3 * lump)) * max(0, 1 - r ** 6) ** .5 - .012
            pts.append((x, y, z + (ground(y) if ground else 0)))
    for i in range(n):
        for j in range(m):
            k = (j + 1) % m
            faces.append((i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k))
    o = kit.mesh(name, (pts, faces), mat)
    kit.attribute(o, "zone", lambda x, y, z: .045 - abs(noise.noise(Vector((x * 2.2 * grain, y * 1.5 * grain, seed + 4))) - .16))
    o.visible_shadow = False
    kit.ink_outline(o, .014)
    ink = bpy.data.objects[name + ".ink"]
    ink.parent, ink.matrix_parent_inverse, ink.matrix_basis = o, Matrix(), Matrix()
    return o


def dirt(hero, spots):
    """Splashes of mud on the clothes. spots: (x, z, radius, bones) of the unposed hero, seen from the front."""
    trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]) for o in hero.rig.children
             if o.type == "MESH" and o.parent_type == "OBJECT" and not any(w in o.name for w in (".ink", ".caster", ".still", "things."))]
    mat = bpy.data.materials.get("s06.dirt") or kit.flat("s06.dirt", hexc("#6e4527"))
    for i, (cx, cz, r, bones) in enumerate(spots):
        n, rings = 26, 3
        flat = [(cx, cz)]
        for k in range(1, rings + 1):
            for j in range(n):
                a = 2 * math.pi * j / n
                q = r * k / rings * (1 + .30 * math.sin(3 * a + i) + .22 * math.sin(5 * a + 2 * i) + .12 * math.sin(8 * a))
                flat.append((cx + q * math.cos(a), cz + q * math.sin(a) * 1.15))
        near = lambda x, z: min((hit[0].y for t in trees for hit in [t.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))] if hit[0]), default=None)
        y0 = near(cx, cz)
        if y0 is None:
            continue
        pts = [(x, (lambda y: y if y is not None and abs(y - y0) < .05 else y0)(near(x, z)) - .004, z) for x, z in flat]
        faces = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + k * n + j, 1 + (k + 1) * n + j, 1 + (k + 1) * n + (j + 1) % n, 1 + k * n + (j + 1) % n) for k in range(rings - 1) for j in range(n)]
        o = kit.mesh("s06.dirt", (pts, faces), mat)
        o.visible_shadow = False
        hero.skin(o, bones)


# ---------- bodies ----------

def stance(hero, aims, root, feet, knees=(0, -1, 0)):
    """Legs to feet that stand where they are told. feet: {"L": (dx, dy, dz, tip, yaw)} moved from the unposed ankle; tip > 0 lifts the heel."""
    J, out, root = hero.joints, dict(aims), Vector(root)
    hips, turn = Vector(J["hips"][0]), aims.get("hips", Quaternion())
    turn = turn if isinstance(turn, Quaternion) else Quaternion()
    for s, k in ((1, "L"), (-1, "R")):
        hip, knee, foot = (Vector(J[b + k][0]) for b in ("thigh.", "shin.", "foot."))
        dx, dy, dz, tip, yaw = (*feet[k], 0, 0, 0)[:5]
        joint = hips + root + turn @ (hip - hips)
        out["thigh." + k], out["shin." + k] = kit.reach(joint, foot + Vector((dx, dy, dz)), (knee - hip).length, (foot - knee).length, Vector(knees) + Vector((s * .25, 0, 0)))
        out["foot." + k] = Zt(yaw) @ X(tip)
    return out


def blade(h, f, side, M, grip, way):
    """Drawn sword with its handle at grip, pointing along way (hero's own space)."""
    n, rest = "sword." + side, h.rest
    b, way = h.rig.pose.bones[n], Vector(way).normalized()
    q = rest[n].to_3x3().col[1].rotation_difference(way)
    goal = Matrix.Translation(Vector(grip) + way * .07) @ (q.to_matrix() @ rest[n].to_3x3()).to_4x4()
    b.matrix_basis = (M["chest"] @ rest["chest"].inverted() @ rest[n]).inverted() @ goal
    b.keyframe_insert("location", frame=f), b.keyframe_insert("rotation_quaternion", frame=f)


def put(h, f, spot, turn, k=1.0, tilt=0.0):
    key(h.rig, f, location=spot, rotation_euler=(tilt, 0, turn), scale=(k,) * 3)


def away(h, f):
    """Not in this shot."""
    key(h.rig, f, location=(0, 0, -60))
