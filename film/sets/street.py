"""Snowy city street out of doors (scenes 3, 4h, 5, 6, 9). Metres; the street runs along Y, usual cameras stand at -Y and look to +Y.

    kit.stage(night=street.LOOK[kind]); place = street.build(kind)          kind: "day", "evening", "night" or "steep"

Flat street: road x -4..4, wide pavement x -9.4..-4 (z = PAVE) with trees, bench and stall, narrow pavement x 4..8, house fronts at x -9.4 and 8,
y -44 to 76. Free: the whole road left of x 1.6, the wide pavement between x -8.6 and -5.4. Cameras: anywhere on the street up to 6 m high, both ways, and
over a dormer of the left row down to the road (04h: from (-10.9, -4.8, 15.4) to (1.6, -14, 1.5), lens 42).
Steep street ("steep"): level crossing y -6..3, z 0, open to both sides; above it the road climbs to y 58, below y -14 it falls to the bay.
Ground height in the middle of the road: hill(y); pavements are PAVE higher. A bus stands across the road in the crossing (vehicles.py).
Cameras: in the crossing all round, up and down the hill.

build() adds its own light. "sun" may be turned per shot like in the hall. By day it is white; otherwise kit's night colours are at work: a red lamp paints warm
lamplight, a blue one skylight. The steep street has a low red sun: everything it does not reach is in violet shade. Houses and trees throw no shadow, all else does.

build() returns a dict: sun, sky (its default_value[2] turns the painted horizon, in radians; on the steep street the low sun
is painted half way between +X and -Y and moves anticlockwise), lamps [empties], and for the flat street also
lights [the lamps' warm lights: hide_render switches one off],
lamp / lamp_bent (same spot; the bent one waits under the ground: swap their z by PAVE and -20), manhole (centre of the cover), stall (empty), stall_lid (turn x to 0 to shut),
stall_mint (the tray his hand goes into), cars [empties], bench. The pieces lamp(), tree(), car(), stall(), house(), snow(), sky() can be used by other places."""
import math
import random
from collections import defaultdict
from pathlib import Path

import bpy
import kit
from kit import ball, hexc, tube
from mathutils import Matrix, Vector

HERE = Path(__file__).parent
PAVE = .15
# Tints for kit.stage(night=...): lamplight, skylight, darkness (three factors, then three to add).
LOOK = {"day": None,
        "evening": ((1.10, .88, .62), (.72, .57, .76, .02, .01, .04), (.40, .30, .50, .015, .008, .035)),
        "night": ((1.05, .78, .46), (.13, .20, .44, .002, .008, .03), (.05, .08, .20, .003, .007, .025)),
        "steep": ((1.10, .86, .62), (.50, .36, .50, .03, .01, .04), (.50, .36, .50, .03, .01, .04))}
SNOW, SNOW_D, INKY = "#f4f7ff", "#b3c3ea", "#2b2f3a"
GLASS, LIT = "#5d7ea6", "*#ffd27a"


# ---------- building blocks ----------

def paint(colour, shade=None):
    """Material by colour, made once. '*#rrggbb' shines by itself."""
    name = "street." + colour
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if colour[0] == "*":
        return kit.flat(name, hexc(colour[1:]), glow=True)
    return kit.toon(name, hexc(colour), hexc(shade or SNOW_D) if shade or colour == SNOW else None)


def cube(x, y, z):
    return [(a, b, c) for a in x for b in y for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def prism(outline, span, axis="x"):
    """Outline pulled along an axis. Points are (y, z) for x, (x, z) for y, (x, y) for z."""
    put = {"x": lambda a, b, d: (d, a, b), "y": lambda a, b, d: (a, d, b), "z": lambda a, b, d: (a, b, d)}[axis]
    n = len(outline)
    return ([put(a, b, d) for d in span for a, b in outline],
            [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def lathe(profile, n=24):
    """Turned shape round the z axis: profile of (radius, z)."""
    return kit.rings([[(max(r, 1e-3) * math.cos(a), max(r, 1e-3) * math.sin(a), z) for a in (2 * math.pi * k / n for k in range(n))] for r, z in profile])


def moved(geo, how):
    """how: a Matrix or a function of a Vector."""
    f = (lambda p: how @ p) if isinstance(how, Matrix) else how
    return [tuple(f(Vector(p))) for p in geo[0]], geo[1]


def join(geos):
    v, f = [], []
    for gv, gf in geos:
        f += [tuple(i + len(v) for i in q) for q in gf]
        v += gv
    return v, f


def parts():
    """A bag of shapes sorted by colour: bag["#aabbcc"].append(shape), then pour()."""
    return defaultdict(list)


def pour(name, bag, ink=.012, parent=None, round_=False, shadow=True):
    """One object per colour. round_: smooth skin with an outline instead of inked edges."""
    out = []
    for colour, geos in bag.items():
        o = kit.mesh(name, join(geos), paint(colour), round_)
        if round_:
            o.data.set_sharp_from_angle(angle=math.radians(50))
        if ink:
            kit.ink_outline(o, ink) if round_ else kit.edges(o, ink)
        o.parent, o.visible_shadow = parent, shadow and colour[0] != "*"
        if ink and round_:
            bpy.data.objects[o.name + ".ink"].parent = parent
        out.append(o)
    return out


def empty(name, at=(0, 0, 0), turn=0.0, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler.z, o.parent = at, turn, parent
    return o


def ridge(a, b, r, h, seed=0, step=.45, rough=.35):
    """Lumpy snow lying along a line from a to b: r half width, h height above the line."""
    a, b, rnd = Vector(a), Vector(b), random.Random(seed)
    n = max(3, round((b - a).length / step))
    side = (b - a).cross(Vector((0, 0, 1))).normalized()
    pts = []
    for i in range(n + 1):
        k = (1 - rough + 2 * rough * rnd.random()) * (.55 if i in (0, n) else 1)
        pts.append((*a.lerp(b, i / n), r * (.5 + k / 2), h * k))
    return tube(pts, n * 3, 10, tuple(side))


def snow(name, geos, ink=.012, parent=None, shadow=True):
    return pour(name, {SNOW: geos}, ink, parent, True, shadow)


def patch(x, y, rx, ry, z=0.0, seed=0, height=.035, n=36):
    """A flat drift with a wavy rim."""
    rnd = random.Random(seed)
    waves = [(j, rnd.uniform(.03, .13), rnd.uniform(0, 6.3)) for j in (2, 3, 5)]
    k = [1 + sum(a * math.sin(j * 2 * math.pi * i / n + q) for j, a, q in waves) for i in range(n)]
    rim = lambda s, up: [(x + rx * s * k[i] * math.cos(2 * math.pi * i / n), y + ry * s * k[i] * math.sin(2 * math.pi * i / n), z + up) for i in range(n)]
    return kit.rings([rim(1, -.01), rim(.93, height * .8), rim(.6, height)])


def sky(kind):
    """Painted horizon all round. Returns the node whose rotation z turns it."""
    N, L = (t := bpy.context.scene.world.node_tree).nodes, t.links
    turn, tex = N.new("ShaderNodeMapping"), N.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(str(HERE / "street" / f"{kind}.png"))
    L.new(N.new("ShaderNodeTexCoord").outputs["Generated"], turn.inputs[0])
    L.new(turn.outputs[0], tex.inputs[0])
    L.new(tex.outputs[0], next(n for n in N if n.type == "BACKGROUND").inputs[0])
    return turn.inputs["Rotation"]


def light(name, at, power, target=None, size=165, parent=None):
    """A warm lamp for the night colours, shining down unless aimed."""
    l = bpy.data.lights.new(name, "SPOT")
    l.color, l.energy, l.spot_size, l.spot_blend, l.shadow_soft_size = (1, 0, 0), power, math.radians(size), 0, 0
    o = bpy.data.objects.new(name, l)
    bpy.context.collection.objects.link(o)
    o.location, o.parent = at, parent
    if target:
        o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------- things ----------

def lantern(z):
    """Head of a street lamp standing on height z: (iron, glass, snow) shapes."""
    ring = lambda *p: lathe([(r, z + h) for r, h in p], 6)
    iron = [ring((.06, 0), (.15, .05), (.15, .09)), ring((.27, .50), (.29, .53), (.16, .66), (.05, .70), (.04, .76), (.01, .80))]
    for k in range(6):
        c, s = math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)
        iron.append(tube([(.145 * c, .145 * s, z + .08, .013, .013), (.25 * c, .25 * s, z + .51, .013, .013)], 4, 6))
    return iron, [ring((.13, .085), (.235, .50))], [moved(ball((0, 0, 0), (.29, .29, .13)), lambda p: Vector((p.x, p.y, z + .60 + p.z)))]


def lamp(name, at, bent=False, shine=0, turn=0.0):
    """Lamp post, 4.2 m. bent: kinked at chest height and leaning 24 degrees to its own -X, as if somebody ran into it."""
    root = empty(name, at, turn)
    iron, glass, cap = lantern(3.4)
    pole = lathe([(.20, 0), (.20, .12), (.15, .18), (.13, .55), (.15, .60), (.085, .68), (.07, 1.0), (.066, 1.2), (.064, 1.35), (.062, 1.5), (.06, 1.8), (.055, 3.1), (.09, 3.16), (.055, 3.22), (.06, 3.42)], 12)
    foot = [ridge((-.30, .06, 0), (.32, -.04, 0), .24, .10, 3, .2)]

    def kink(p):
        a = -math.radians(24) * kit.smoothstep((p.z - .95) / .5)
        q = Matrix.Rotation(a, 3, "Y") @ Vector((p.x, p.y, p.z - 1.2))
        dent = .035 * math.exp(-((p.z - 1.28) / .13) ** 2)
        return q + Vector((-dent, 0, 1.2))
    if bent:
        iron, glass, cap, pole = [moved(g, kink) for g in iron], [moved(g, kink) for g in glass], [moved(g, kink) for g in cap], moved(pole, kink)
    pour(name, {INKY: iron + [pole]}, .009, root, True, not shine)
    pour(name, {"*#ffe39a" if shine else "*#fff3c8": glass}, 0, root, True)
    snow(name, cap + foot, .009, root, not shine)
    if shine:
        light(name, (0, 0, 3.62), shine, parent=root)
    return root


def tree(name, at, height=5.2, seed=1, ink=.012):
    """Bare tree with snow on its branches. It throws no shadow: that of thin twigs is all rags."""
    rnd, wood, white, root = random.Random(seed), [], [], empty(name, at)

    def grow(p, d, length, r, depth):
        mid = p + d * length * .5 + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * length * .07
        end = p + d * length
        wood.append(tube([(*p, r, r), (*mid, r * .85, r * .85), (*end, r * .68, r * .68)], 7, 7, (.8, .6, .1)))
        if depth and abs(d.z) < .93:
            up = Vector((0, 0, r * .8))
            a, b = p.lerp(end, .2) + up, p.lerp(end, .92) + up
            white.append(tube([(*a, r * .5, r * .4), (*a.lerp(b, .3), r * 1.0 + .012, r * .7 + .012), (*a.lerp(b, .75), r * .9 + .012, r * .6 + .012), (*b, r * .4, r * .4)], 7, 7, (.8, .6, .1)))
        if depth == 4:
            return
        n = (4, 3, 3, 2)[depth]
        for k in range(n):
            a = 2 * math.pi * (k + rnd.random() * .5) / n + depth
            out = Vector((math.cos(a), math.sin(a), 0))
            grow(p.lerp(end, 1 if k < 2 or depth == 0 else .6), (d * (.75 if depth else .6) + out * rnd.uniform(.55, .8)).normalized(), length * rnd.uniform(.58, .74), r * (.56 if depth < 2 else .66), depth + 1)
    grow(Vector((0, 0, -.1)), Vector((0, 0, 1)), height * .42, .14, 0)
    pour(name, {"#5b4038": wood}, ink, root, True, False)
    snow(name, white + [ridge((-.42, 0, 0), (.42, .06, 0), .36, .13, seed, .25)], ink * .8, root, False)
    return root


def wheel(name, r, width, at, parent, steel="#b9bcc6"):
    """A wheel turning on x: returns the empty to roll (see vehicles.roll)."""
    hub = empty(name, at, parent=parent)
    side = Matrix.Rotation(math.pi / 2, 4, "Y")
    w = width / 2
    tyre = lathe([(r * .60, -w * .6), (r * .60, -w), (r * .92, -w), (r, -w * .7), (r, w * .7), (r * .92, w), (r * .60, w), (r * .60, w * .6)], 28)
    pour(name, {"#2e2d35": [moved(tyre, side)]}, .009, hub, True)
    rim = [moved(lathe([(r * .58, -w * .82), (r * .58, w * .82)], 20), side), moved(lathe([(r * .20, -w * 1.02), (r * .20, w * 1.02)], 10), side)]
    holes = [moved(lathe([(r * .09, -w * .9), (r * .09, w * .9)], 8), Matrix.Rotation(k * 2 * math.pi / 5, 4, "X") @ Matrix.Translation((0, 0, r * .39)) @ side) for k in range(5)]
    pour(name, {steel: rim, "#3a3942": holes}, .006, hub)
    return hub


def arch(y, r, z, axle):
    """Points of a wheel arch cut into a lower edge at height z, from -y to +y."""
    a0 = math.asin(max(-1, min(1, (z - axle) / r)))
    return [(y - r * math.cos(a), axle + r * math.sin(a)) for a in (a0 + (math.pi - 2 * a0) * k / 10 for k in range(11))]


def car(name, at, turn=0.0, colour="#3f4c74", lights=False):
    """Parked saloon under snow, 4.4 m, nose to its own -Y."""
    root, bag, axle = empty(name, at, turn), parts(), .33
    half = lambda z: .84 - .20 * max(0, z - .93) / .5
    low = [(-2.16, .28)] + arch(-1.38, .42, .28, axle) + arch(1.32, .42, .28, axle) + [(2.12, .28), (2.2, .55), (2.14, .90), (1.45, .96), (-.92, .93), (-2.02, .80), (-2.2, .58)]
    bag[colour].append(prism(low, (-.88, .88)))
    cabin = prism([(-.98, .92), (-.30, 1.43), (.88, 1.45), (1.62, .94)], (-1, 1))
    bag[colour].append(moved(cabin, lambda p: Vector((p.x * half(p.z), p.y, p.z))))
    for s in (1, -1):
        for pane in ([(-.74, .99), (-.24, 1.36), (.26, 1.37), (.26, .99)], [(.36, .99), (.36, 1.37), (.84, 1.38), (1.36, .99)]):
            bag["#26324a"].append(moved(prism(pane, (0, .012)), lambda p, s=s: Vector((s * (half(p.z) + p.x), p.y, p.z))))
        bag["#23242c"] += [cube((s * .885 - .01, s * .885 + .01), (-.95, 1.0), (.42, .47)), cube(tuple(sorted((s * .84, s * 1.02))), (-.80, -.68), (.96, 1.08))]
        bag["*#fff0b0" if lights else "#f4ead0"].append(cube(tuple(sorted((s * .50, s * .80))), (-2.215, -2.1), (.56, .70)))
        bag["#c8372f"].append(cube(tuple(sorted((s * .55, s * .82))), (2.1, 2.205), (.62, .76)))
        for y in (-1.38, 1.32):
            wheel(name, .33, .22, (s * .80, y, axle), root)
    for a, b, m in (((-.98, .92), (-.30, 1.43), 1), ((1.62, .94), (.88, 1.45), -1)):
        (y0, z0), (y1, z1) = [(a[0] + (b[0] - a[0]) * t - m * .012, a[1] + (b[1] - a[1]) * t + .012) for t in (.12, .9)]
        w0, w1 = half(z0) - .07, half(z1) - .06
        bag["#26324a"].append(([(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)], [(0, 1, 2, 3)]))
    bag["#23242c"] += [cube((-.36, .36), (-2.225, -2.1), (.55, .69)), cube((-.86, .86), (-2.24, -2.1), (.34, .45)), cube((-.86, .86), (2.1, 2.24), (.36, .47))]
    pour(name, bag, .012, root)
    snow(name, [ball((0, .28, 1.42), (.62, .68, .13)), ball((0, -1.5, .84), (.74, .50, .10)), ball((0, 1.85, .92), (.72, .30, .09))], .010, root)
    return root


def bench(name, at, turn):
    root, bag = empty(name, at, turn), parts()
    for s in (-.75, .75):
        bag[INKY] += [cube((s - .03, s + .03), (-.24, .24), (.36, .42)), cube((s - .03, s + .03), (-.24, -.18), (0, .36)), cube((s - .03, s + .03), (.19, .25), (0, .92))]
    for i in range(3):
        bag["#8a5a3c"] += [cube((-.95, .95), (-.24 + i * .15, -.12 + i * .15), (.42, .46)), cube((-.95, .95), (.14, .18), (.54 + i * .14, .64 + i * .14))]
    pour(name, bag, .010, root)
    snow(name, [ridge((-.92, -.04, .47), (.92, -.04, .47), .19, .10, 4, .3), ridge((-.92, .17, .92), (.92, .17, .92), .06, .06, 5, .3)], .009, root)
    return root


def scoop_tray(x, y, z, seed):
    rnd = random.Random(seed)
    return [ball((x + dx * .105 + rnd.uniform(-.015, .015), y + dy * .12, z + rnd.uniform(0, .02)), (.085, .09, .06)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def stall(name, at, turn=0.0):
    """Ice-cream stall, 2.6 m wide, guests stand at its -Y side. Returns (empty, hinge of the freezer lid, middle of the mint tray)."""
    root, bag, X = empty(name, at, turn), parts(), 1.05
    T = .62                                                          # the freezer stands on this and leans towards the guests
    bag["#e8659a"].append(prism([(-.50, .04), (.40, .04), (.40, T + .20), (-.50, T)], (-X, X)))
    for i in range(1, 7):
        bag["#c94c82"].append(cube((-X + i * .30 - .012, -X + i * .30 + .012), (-.515, -.50), (.06, T - .02)))
    bag["#f2e4d0"] += [cube((s * X - .05, s * X + .05), (-.54, -.44), (0, T)) for s in (-1, 1)]
    tub, ice = empty(name, (0, -.50, T), parent=root), parts()
    tub.rotation_euler.x = math.radians(13)
    ice["#aeb6cc"] += [cube((-X - .06, X + .06), (-.08, 0), (0, .15)), cube((-X - .06, X + .06), (.88, .96), (0, .15)), cube((-X - .06, -X + .04), (0, .88), (0, .15)), cube((X - .04, X + .06), (0, .88), (0, .15)),
                       cube((-X, X), (0, .88), (.0, .03)), cube((-X + .04, X - .04), (.42, .46), (.03, .12)), *[cube((x - .02, x + .02), (0, .88), (.03, .12)) for x in (-.34, .34)]]
    trays = [("#a9e2bf", -.68, .21), ("#8a5236", 0, .21), ("#f58fb0", .68, .21), ("#fff1d2", -.68, .67), ("#f6bf38", 0, .67), ("#b67fd8", .68, .67)]
    pour(name, ice, .010, tub)
    for i, (c, x, y) in enumerate(trays):
        pour(name, {c: scoop_tray(x, y, .075, i)}, .005, tub, True)
    # Wooden booth behind it.
    for x in (-1.22, 1.22):
        bag["#a9683c"] += [cube((x - .07, x + .07), (.62, .76), (0, 2.55)), cube((x - .07, x + .07), (1.5, 1.64), (0, 2.45)), cube((x - .05, x + .05), (.76, 1.5), (.0, 1.2))]
    bag["#7c4a34"] += [cube((-1.15, 1.15), (1.55, 1.62), (0, 2.45))]
    bag["#a9683c"] += [cube((-1.15, 1.15), (1.20, 1.55), (1.42, 1.48)), cube((-1.15, 1.15), (.64, .74), (2.40, 2.52))]
    bag["#f7ead8"].append(moved(lathe([(.13, 0), (.17, .22)], 16), Matrix.Translation((.35, 1.36, 1.48))))
    for k in range(4):
        bag["#e0a04c"].append(moved(lathe([(.02, 0), (.055, .30)], 10), Matrix.Translation((.27 + .055 * k, 1.36 + .03 * (k % 2), 1.62 + .02 * (k % 2)))))
    for k in range(4):
        bag["#f08cb0" if k % 2 else "#fbe9e2"].append(moved(lathe([(.09, 0), (.11, .10)], 14), Matrix.Translation((.78, 1.36, 1.48 + .075 * k))))
    n, wd = 9, 2.8
    for i in range(n):                                               # striped awning with round tongues
        a, b = -wd / 2 + i * wd / n, -wd / 2 + (i + 1) * wd / n
        c = "#ee5d86" if i % 2 == 0 else "#fff1dc"
        bag[c].append(prism([(-.45, 2.32), (-.45, 2.36), (1.75, 2.84), (1.75, 2.80)], (a, b)))
        bag[c].append(prism([(a, 2.34), (b, 2.34)] + [((a + b) / 2 + (b - a) / 2 * math.cos(t), 2.19 - .10 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))], (-.475, -.45), "y"))
    # The cone on the front board.
    cone = [("#fbf3e6", [(.0 + x * 1.0, z) for x, z in kit.oval(0, .32, .23, .27, 30)], .515, .53), ("#e6a64a", [(-.10, .31), (.10, .31), (0, .08)], .53, .545),
            ("#8a5236", kit.oval(.06, .35, .075, .07, 20), .545, .555), ("#fff1d2", kit.oval(-.06, .36, .075, .07, 20), .555, .565), ("#f58fb0", kit.oval(0, .455, .08, .08, 20), .565, .575)]
    for c, pts, a, b in cone:
        bag[c].append(prism(pts, (-b, -a), "y"))
    bag["#a9683c"].append(cube((1.22, 1.95), (-.42, .30), (.02, .62)))      # crate at the side
    bag["#7c4a34"] += [cube((1.21, 1.96), (-.435, .315), (z, z + .03)) for z in (.20, .41)]
    pour(name, bag, .010, root)
    hinge = empty(name, (0, .92, .155), parent=tub)
    pour(name, {"#aeb6cc": [cube((-X - .06, X + .06), (-.98, 0), (0, .07))], "#d3daf0": [cube((-X + .06, X - .06), (-.88, -.10), (-.012, 0))], INKY: [cube((-.16, .16), (-1.03, -.98), (.02, .05))]}, .010, hinge)
    hinge.rotation_euler.x = -math.radians(112)
    snow(name, [ridge((-1.35, z_y, zz), (1.35, z_y, zz), .24, .10, k, .35) for k, (z_y, zz) in enumerate(((.10, 2.47), (.62, 2.58), (1.2, 2.71)))] + [ridge((1.28, -.05, .62), (1.9, -.05, .62), .32, .16, 9, .25),
                ridge((-1.0, -.58, 0), (1.9, -.52, 0), .13, .07, 11, .3)], .009, root)
    return root, hinge, empty(name, (-.68, .21, .12), parent=tub)


# ---------- houses ----------

def house(name, w, floors, wall, trim, ground="shop", roof="flat", shutters=None, lit=.2, seed=0, door=1, shop=True):
    """A house as a collection to be repeated: front at y 0 facing -Y, x 0..w, 8 m deep. ground: shop, door or stoop (door up some steps).
    lit: share of windows with light. door: 1 at the +x end, 0 at the other. shop: its window shines."""
    home, old, rnd = bpy.data.collections.new(name), set(bpy.data.objects), random.Random(seed)
    bag, white, D, G, F = parts(), [], 8, 3.7, 3.15
    H = G + (floors - 1) * F + .5
    bag[wall].append(cube((0, w), (0, D), (-6, H)))
    dark, frame = INKY, "#3b3a48"
    put = {"front": lambda u, d, z: cube(u, (-d[1], -d[0]), z), "right": lambda u, d, z: cube((w + d[0], w + d[1]), u, z), "left": lambda u, d, z: cube((-d[1], -d[0]), u, z)}

    def window(face, u, z, ww, hh, snowy=True):
        b = put[face]
        bag[trim] += [b((u - ww / 2 - .14, u + ww / 2 + .14), (0, .07), (z - .02, z + hh + .20)), b((u - ww / 2 - .2, u + ww / 2 + .2), (0, .20), (z - .16, z - .03))]
        bag[LIT if rnd.random() < lit else GLASS].append(b((u - ww / 2, u + ww / 2), (.07, .09), (z, z + hh)))
        bag[frame] += [b((u - .035, u + .035), (.09, .12), (z, z + hh)), b((u - ww / 2, u + ww / 2), (.09, .12), (z + hh * .62, z + hh * .62 + .07))]
        if shutters and face == "front":
            for s in (-1, 1):
                x = u + s * (ww * .75 + .16)
                bag[shutters].append(b((x - ww / 4, x + ww / 4), (0, .10), (z - .02, z + hh + .05)))
        if snowy and face == "front":
            white.append(ridge((u - ww / 2 - .17, -.13, z - .03), (u + ww / 2 + .17, -.13, z - .03), .10, .10, rnd.random(), .4))
    n = max(2, round(w / 2.4))
    for f in range(1, floors):
        z = G + (f - 1) * F + .95
        for i in range(n):
            window("front", w * (i + .5) / n, z, 1.05, 1.65)
        for face in ("left", "right"):
            for u in (2.2, 5.6):
                window(face, u, z, 1.05, 1.65)
    bag[trim].append(cube((-.06, w + .06), (-.16, D), (G - .12, G + .14)))
    white.append(ridge((.1, -.10, G + .13), (w - .1, -.10, G + .13), .09, .08, seed, .5))
    dx = w - 1.15 if door else 1.15
    if ground == "shop":
        a, b = (.45, w - 2.2) if door else (2.2, w - .45)
        glow = "*#ffdf96" if shop else GLASS
        bag[frame] += [cube((a - .12, b + .12), (-.12, 0), (0, 3.0)), cube((dx - .62, dx + .62), (-.12, 0), (0, 3.0))]
        bag[glow] += [cube((a, b), (-.15, -.12), (.62, 2.5)), cube((dx - .42, dx + .42), (-.15, -.12), (.35, 2.5))]
        bag[frame] += [cube((a + (b - a) * k / 3 - .04, a + (b - a) * k / 3 + .04), (-.19, -.15), (.62, 2.5)) for k in (1, 2)] + [cube((dx + .26, dx + .31), (-.24, -.15), (.9, 1.5))]
        if shop:                                                     # goods as dark shapes against the light
            for k in range(3):
                x0 = a + (b - a) * (k + .5) / 3
                bag["*#c98a45"] += [cube((x0 - .52, x0 + .52), (-.165, -.15), (1.42, 1.48))] + [cube((x0 - .42 + j * .3, x0 - .22 + j * .3), (-.165, -.15), (zz, zz + .16 + .12 * rnd.random())) for zz in (.64, 1.48) for j in range(3)]
        for i in range(m := round((b - a + .5) / .42)):              # awning
            x0, x1 = a - .25 + i * (b - a + .5) / m, a - .25 + (i + 1) * (b - a + .5) / m
            c = "#c23b45" if i % 2 == 0 else "#f3e6da"
            bag[c].append(prism([(-.12, 3.02), (-1.15, 2.55), (-1.15, 2.33), (-1.12, 2.33), (-1.12, 2.51), (-.12, 2.96)], (x0, x1)))
        white.append(ridge((a - .1, -.62, 2.78), (b + .1, -.62, 2.78), .34, .12, seed + 1, .5))
    else:
        up = 1.12 if ground == "stoop" else .16
        bag[trim].append(cube((dx - .80, dx + .80), (-.10, 0), (up, up + 2.75)))
        bag["#4b2f33" if ground == "stoop" else "#38473f"].append(cube((dx - .55, dx + .55), (-.14, -.10), (up, up + 2.15)))
        bag[LIT if lit else GLASS].append(cube((dx - .55, dx + .55), (-.13, -.10), (up + 2.22, up + 2.58)))
        bag["#c9a24a"].append(cube((dx + .36, dx + .43), (-.20, -.14), (up + .95, up + 1.05)))
        bag[dark] += [cube((dx - .40 + k * .44, dx - .04 + k * .44), (-.16, -.14), (up + z, up + z + .75)) for k in (0, 1) for z in (.2, 1.15)]
        for i in range(n - 1):
            window("front", (w - 2.4) * (i + .5) / (n - 1) + (0 if door else 2.4), 1.05 + (.45 if ground == "stoop" else 0), 1.05, 1.6)
        if ground == "stoop":
            for k in range(6):
                bag[trim].append(cube((dx - .75, dx + .75), (-.95 - .28 * (5 - k), 0), (k * .187 - (.3 if k == 0 else 0), (k + 1) * .187)))
            for s in (-1, 1):
                x = dx + s * .92
                bag[trim].append(cube((x - .16, x + .16), (-1.0, 0), (-.2, 1.36)))
                white.append(ridge((x, -.95, 1.36), (x, -.12, 1.36), .15, .10, seed, .25))
                bag[trim].append(cube((x - .24, x + .24), (-2.65, -2.15), (-.2, .62)))
                white.append(ball((x, -2.4, .72), (.36, .36, .34)))
                pour(name, {INKY: [tube([(x, -2.45, .95 + .2, .025, .025), (x, -1.0, 2.05, .025, .025), (x, -.14, 2.05, .025, .025)], 14, 8)] + [tube([(x, y, z0, .016, .016), (x, y, z1, .016, .016)], 4, 6) for y, z0, z1 in ((-1.95, .3, 1.5), (-1.5, .5, 1.75), (-1.0, 1.3, 2.05), (-.55, 1.3, 2.05))]}, .008, None, True, False)
    bag[trim] += [cube((-.12, w + .12), (-.30, D + .1), (H - .30, H)), cube((-.22, w + .22), (-.42, D + .2), (H, H + .16))]
    if roof == "flat":
        bag[wall].append(cube((.1, w - .1), (-.15, D), (H + .16, H + .70)))
        white += [ridge((0, -.12, H + .70), (w, -.12, H + .70), .26, .15, seed + 2, .6)]
        bag[SNOW].append(cube((.12, w - .12), (.1, D - .1), (H + .70, H + .78)))
        bag[trim].append(cube((w * .7, w * .7 + .8), (3, 3.8), (H + .7, H + 2.0)))
    else:
        top, m = H + .16, 7                                          # courses of slate, each lapping over the next
        rise = lambda y: top + (y + .42) * .72
        for side in (0, 1):
            for k in range(m):
                y0, y1 = -.42 + k * 4.42 / m, -.42 + (k + 1.08) * 4.42 / m
                q = [(y0, rise(y0) - .1), (y0, rise(y0) + .10), (y1, rise(y1) + .02), (y1, rise(y1) - .1)]
                bag["#4e5570"].append(prism(q if not side else [(8 - y, z) for y, z in q], (-.2, w + .2)))
        bag[wall] += [prism([(0, top), (4, rise(4) - .08), (8, top)], (0, w))]
        for x in (w * .22, w * .8):
            bag["#8a5a55"].append(cube((x - .45, x + .45), (3.0, 3.75), (H, H + 5.0)))
            bag[trim].append(cube((x - .53, x + .53), (2.92, 3.83), (H + 5.0, H + 5.15)))
            bag["#a9684f"] += [moved(lathe([(.15, 0), (.12, .55)], 10), Matrix.Translation((x + s * .22, 3.37, H + 5.15))) for s in (-1, 1)]
            white.append(ridge((x - .4, 3.0, H + 5.15), (x + .4, 3.0, H + 5.15), .10, .09, seed, .3))
        xm = w * .5                                                  # dormer
        bag[wall].append(cube((xm - .75, xm + .75), (.55, 3.0), (top, top + 2.2)))
        bag[LIT if lit else GLASS].append(cube((xm - .42, xm + .42), (.51, .55), (top + .85, top + 1.95)))
        bag[frame] += [cube((xm - .035, xm + .035), (.47, .51), (top + .85, top + 1.95)), cube((xm - .42, xm + .42), (.47, .51), (top + 1.45, top + 1.52))]
        bag["#4e5570"].append(prism([(xm - 1.0, top + 2.1), (xm, top + 2.95), (xm + 1.0, top + 2.1)], (.30, 3.4), "y"))
        white += [ridge((0, -.32, rise(-.32) + .10), (w, -.32, rise(-.32) + .10), .22, .14, seed + 3, .6), ridge((0, 4, rise(4) + .02), (w, 4, rise(4) + .02), .28, .16, seed + 4, .6),
                  ridge((xm, .35, top + 2.95), (xm, 2.6, top + 2.95), .22, .12, seed, .5)]
    pour(name, bag, .032, shadow=False)
    snow(name, white, .018, shadow=False)
    for o in set(bpy.data.objects) - old:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        home.objects.link(o)
    return home


def stand(home, at, turn):
    """Put up one copy of a house."""
    o = empty(home.name, at, turn)
    o.instance_type, o.instance_collection = "COLLECTION", home
    return o


# ---------- streets ----------

def hill(y):
    """Height of the steep road."""
    def climb(d, slope, soft=5):
        t = min(max(d / soft, 0), 1)
        return slope * (soft * (t ** 3 - t ** 4 / 2) + max(0, d - soft))
    return climb(min(y, 58) - 3, .42) - climb(-14 - max(y, -70), .28)


def strip(x, y0, y1, up=0.0, deep=9):
    """Ground that follows the hill."""
    n = max(1, round((y1 - y0) / .8))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    base = min(hill(y0), hill(y1)) - deep
    return prism([(y, hill(y) + up) for y in ys] + [(y1, base), (y0, base)], x)


ROAD, KERB, WALK = "#7d8598", "#a9aab8", "#dfe6f6"


def build(kind="day"):
    assert kit.NIGHT == LOOK[kind], f"start with kit.stage(night=street.LOOK[{kind!r}])"
    old = set(bpy.data.objects)
    out = (_steep if kind == "steep" else _flat)(kind)
    out["sky"] = sky(kind)
    for o in set(bpy.data.objects) - old:
        if not o.name.startswith("street"):
            o.name = "street." + o.name
    return out


def _flat(kind):
    day = kind == "day"
    share, shine = {"day": .0, "evening": .5, "night": .22}[kind], {"day": 0, "evening": 300, "night": 420}[kind]
    Y0, Y1 = -44, 76
    pour("street.road", {ROAD: [cube((-4.2, 4.2), (Y0, Y1), (-.5, 0))]}, 0)
    pour("street.kerb", {KERB: [cube((-4.22, -4), (Y0, Y1), (-.4, PAVE + .01)), cube((4, 4.22), (Y0, Y1), (-.4, PAVE + .01))]}, .02)
    ground = kit.toon("street.walk", hexc(WALK), hexc("#a8b8e2"))
    for x in ((-9.6, -4.2), (4.2, 8.2)):
        kit.box("street.walk", x, (Y0, Y1), (-.4, PAVE), ground, 0)
    rnd, white, flat_ = random.Random(3), [], []
    for s, x in ((-1, -4.18), (1, 4.18)):                            # banks thrown up by the snow plough
        y = Y0
        while y < Y1 - 6:
            n = rnd.uniform(3.5, 7)
            if not (s < 0 and y < 3.6 and y + n > 1.0):              # a way through at the lamp that gets bent
                white.append(ridge((x, y, .06), (x, y + n, .06), rnd.uniform(.34, .5), rnd.uniform(.2, .3), rnd.random()))
            y += n + rnd.uniform(.4, 1.6)
    for x in (-9.3, 7.9):
        white.append(ridge((x, Y0, PAVE), (x, Y1, PAVE), .3, .13, x, .8))
    for i in range(46):                                              # what is left on the road: between the ruts and at the sides
        x, y = rnd.choice((-3.2, -.2, .3, 2.0)) + rnd.uniform(-.3, .3), rnd.uniform(Y0 + 3, Y1 - 3)
        if math.hypot(x + 1.5, y - 4.2) > 1.7:
            flat_.append(patch(x, y, rnd.uniform(.16, .42), rnd.uniform(.8, 2.6), 0, i))
    snow("street.banks", white, .012)
    snow("street.drifts", flat_, 0, shadow=False)

    M = (-1.5, 4.2)                                                  # manhole
    disc = lambda r, z0, z1: moved(lathe([(r, z0), (r, z1)], 32), Matrix.Translation((*M, 0)))
    pour("street.manhole", {"#5c6272": [disc(.42, -.02, .02)], "#474b59": [disc(.35, 0, .032)], "#8b91a2": [cube((M[0] - k, M[0] + k), (M[1] + dy - .02, M[1] + dy + .02), (.03, .045)) for dy, k in ((-.2, .22), (-.1, .30), (0, .32), (.1, .30), (.2, .22))]}, 0)

    shops = [house("street.house.a", 9, 4, "#c9b09c", "#e2d2c0", "shop", "flat", None, share, 1), house("street.house.b", 8, 3, "#a9a0ae", "#cfc6ce", "shop", "pitched", None, share, 2, 0),
             house("street.house.c", 8, 3, "#d3b797", "#ead9bf", "door", "pitched", "#3f5a50", share or .0, 3), house("street.house.d", 9, 4, "#b05a45", "#dcc3ac", "shop", "flat", None, share, 4),
             house("street.house.e", 8, 4, "#a34f42", "#d9bfa8", "stoop", "flat", None, share, 5, 0)]
    width = dict(zip(shops, (9, 8, 8, 9, 8)))
    a, b, c, d, e = shops
    # Left row: the shops of the ice-cream corner (y 3 to 28), stone houses with shutters round y -12 to 3 for 05f.
    y = Y0
    for h in (a, c, b, c, c, a, b, c, d, a, b, c, b, a):
        stand(h, (-9.4, y, PAVE), math.pi / 2)
        y += width[h]
    y = Y0
    for h in (d, e, c, d, b, e, c, a, e, d, a, c, e, d):
        y += width[h]
        stand(h, (8, y, PAVE), -math.pi / 2)

    lamps = [lamp("street.lamp", (-4.75, 2.2, PAVE), shine=shine)]
    bent = lamp("street.lamp.bent", (-4.75, 2.2, -20), bent=True, shine=shine)
    lamps += [lamp("street.lamp", (x, y, PAVE), shine=shine) for x, ys in ((-4.75, (-33, -21.5, -9.8, 14, 26, 38, 50, 62)), (4.75, (-27, -15.5, -4, 8, 20, 32, 44, 56))) for y in ys]
    for i, (x, y) in enumerate(((-4.95, 8.4), (-4.95, 20), (-4.95, 32), (-4.95, 44), (-4.95, -15.6), (-4.95, -27), (5.0, 14.2), (5.0, 26), (5.0, 38), (5.0, -21), (5.0, -10))):
        tree("street.tree", (x, y, PAVE), 5.0 + .5 * (i % 3), i % 5 + 1, .012 if abs(y) < 20 else .018)
    cars = [car("street.car", (2.95 + .08 * (i % 2), y, 0), math.radians((-1) ** i * 1.5), c_, not day and i == 1) for i, (y, c_) in enumerate(((5.6, "#3f4c74"), (12.6, "#8d94a6"), (22, "#8f3b3b"), (30, "#4a6a63"), (-19, "#8d94a6"), (-24, "#3f4c74")))]
    seat = bench("street.bench", (-8.75, 12.4, PAVE), math.pi / 2)
    for y in (10.6, 14.4):
        pour("street.planter", {"#8a5a3c": [cube((-9.0, -8.3), (y - .35, y + .35), (PAVE, PAVE + .5))]}, .012)
        pour("street.planter", {"#4c6a4a": [ball((-8.65 + .16 * math.cos(k * 1.3), y + .16 * math.sin(k * 1.3), .80 + .05 * (k % 2)), (.22, .22, .2)) for k in range(5)]}, .009, None, True)
        snow("street.planter", [ridge((-8.92, y, .98), (-8.38, y, .98), .30, .16, y, .2)], .01)
    shed, lid, mint = stall("street.stall", (-5.55, 5.2, PAVE), math.radians(-24))
    if day:
        light_ = kit.sun((.52, .62, -.80), 3)
    else:
        light_ = kit.sun((.35, .55, -.80), 4)
        light_.data.color = (0, 0, 1)
        for y in (-14.6, -6.6):                                      # lantern on the wall between shutters and door
            iron, glass, cap = lantern(0)
            root = empty("street.lantern", (-8.75, y, PAVE + 2.75))
            pour("street.lantern", {INKY: iron + [tube([(-.62, 0, .3, .03, .03), (-.4, 0, .02, .025, .025), (0, 0, -.02, .03, .03)], 8, 8)]}, .009, root, True, False)
            pour("street.lantern", {"*#ffe39a": glass}, 0, root, True)
            light("street.lantern", (0, 0, .3), 170, parent=root)
    return dict(sun=light_, lamps=lamps, lights=[o for o in bpy.data.objects if o.type == "LIGHT" and o != light_], lamp=lamps[0], lamp_bent=bent, manhole=Vector((*M, .035)), stall=shed, stall_lid=lid, stall_mint=mint, cars=cars, bench=seat)


def _steep(kind):
    up_, down = 62, -56
    pour("street.road", {ROAD: [strip((-4.2, 4.2), down, up_), cube((-60, -4.2), (-6, 3), (-3, 0)), cube((4.2, 60), (-6, 3), (-3, 0))]}, 0)
    ground = kit.toon("street.walk", hexc(WALK), hexc("#a8b8e2"))
    kerbs, white, flat_, rnd = [], [], [], random.Random(4)
    for s in (-1, 1):
        x = lambda a, b: tuple(sorted((s * a, s * b)))
        for y0, y1 in ((3.2, up_), (down, -6.2)):
            kit.mesh("street.walk", strip(x(4.2, 8.4), y0, y1, PAVE), ground, False)
            kerbs.append(strip(x(4.0, 4.2), y0, y1, PAVE + .01))
        for y0, y1, k0, k1 in ((3.2, 5.0, 3.0, 3.2), (-8.0, -6.2, -6.2, -6.0)):       # pavements along the crossing
            kit.box("street.walk", x(8.4, 60), (y0, y1), (-3, PAVE), ground, 0)
            kerbs.append(cube(x(4.0, 60), (k0, k1), (-3, PAVE + .01)))
        for y0, y1 in ((4.4, 9), (10, 17), (18.5, 27), (28, 40), (41.5, 56), (-15, -8), (-28, -17), (-44, -30)):
            n = max(1, round((y1 - y0) / 3))
            pts = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
            white.append(join([ridge((s * 4.2, a, hill(a) + .06), (s * 4.2, b, hill(b) + .06), .4, .24, rnd.random()) for a, b in zip(pts, pts[1:])]))
        white += [ridge((s * 10, 3.15, .06), (s * 24, 3.15, .06), .35, .2, s), ridge((s * 9, -6.15, .06), (s * 20, -6.15, .06), .35, .2, s + 5)]
    pour("street.kerb", {KERB: kerbs}, .02)
    pour("street.line", {"#e8b23a": [strip((-.07, .07), y, y + 1.6, .02, .3) for y in range(5, 58, 4)] + [strip((-.07, .07), y, y + 1.6, .02, .3) for y in range(-48, -8, 4)]}, 0)
    for i in range(26):
        y, xx = rnd.uniform(5, 56), rnd.choice((-3.1, 3.1, -1.5, 1.6)) + rnd.uniform(-.3, .3)
        flat_.append(moved(patch(xx, y, rnd.uniform(.18, .4), rnd.uniform(.7, 2.0), 0, i), lambda p: p + Vector((0, 0, hill(p.y)))))
    flat_ += [patch(x, y, rx, ry, 0, i + 40) for i, (x, y, rx, ry) in enumerate(((-12, -4.9, 2.6, .4), (13, 2.0, 2.4, .35), (-9.5, 1.9, 1.8, .4), (10, -5.0, 2.2, .4), (-3.2, -11, .4, 1.4), (3.1, -9.4, .35, 1.2)))]
    snow("street.banks", white, .012)
    snow("street.drifts", flat_, 0, shadow=False)

    homes = {k: [house(f"street.house.{k}{d}", w, f, wall, trim, g, r, None, .12, sd, d, False) for d in (0, 1)] for k, w, f, wall, trim, g, r, sd in (
        ("brick", 9, 3, "#b5583f", "#e0c8ae", "stoop", "flat", 1), ("ochre", 9, 3, "#d9ab63", "#f0dcb4", "door", "flat", 2), ("grey", 9, 4, "#a08fa0", "#d3c4cc", "door", "pitched", 3), ("rose", 9, 3, "#c98472", "#ecd3c0", "stoop", "flat", 4))}
    W = 9
    for s, order in ((-1, ("ochre", "brick", "grey", "rose", "ochre", "brick")), (1, ("rose", "grey", "ochre", "brick", "rose", "grey"))):
        def row(k, y0):                                              # the door is at the upper end, level with the pavement there
            z = hill(y0 + W - 1.2) + PAVE
            stand(homes[k][1], (-8.2, y0, z), math.pi / 2) if s < 0 else stand(homes[k][0], (8.2, y0 + W, z), -math.pi / 2)
        corner = ("brick", "ochre")[s > 0]
        stand(homes[corner][s < 0], (-8.2 - W if s < 0 else 8.2, 5.0, PAVE), 0)       # corner houses look at the crossing
        stand(homes[("grey", "rose")[s > 0]][1], (-8.4 - 2 * W if s < 0 else 8.4 + W, 5.0, PAVE), 0)
        for i, k in enumerate(order[:5]):
            row(k, 13.2 + i * W)
        for i, k in enumerate(("rose", "grey", "ochre", "brick") if s < 0 else ("brick", "ochre", "rose", "grey")):
            row(k, -8.2 - (i + 1) * W)
        stand(homes[("ochre", "grey")[s > 0]][0], (-16.6 if s < 0 else 16.6 + W, -8.0, PAVE), math.pi)
    lamps = [lamp("street.lamp", (s * 4.8, y, hill(y) + PAVE)) for s, ys in ((-1, (12, 26, 40, -8.6, -22)), (1, (6.4, 19, 33, 47, -7.4, -19))) for y in ys]
    for i, (x, y) in enumerate(((-5.1, 19), (5.1, 12.6), (-5.1, 33), (5.1, 26), (-13, 4.2), (14, 4.2), (-5.1, -14.6), (5.1, -13))):
        tree("street.tree", (x, y, hill(y) + PAVE), 5 + .4 * (i % 3), i % 5 + 1, .014)
    low = kit.sun((-.55, .62, -.55), 4)
    low.data.color = (1, 0, 0)
    return dict(sun=low, lamps=lamps)
