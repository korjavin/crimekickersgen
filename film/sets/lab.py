"""Laboratory (scene 2, 02c-02h) and the canteen kitchen that became a robot factory (02b): two builds in one file. Metres, day.

build(): x -3.3 to 5.2, y -5 to 4.2, 3.6 high. The camera stands at -Y and looks at +Y; the left wall may be seen, the wall behind the camera is missing.
  Free floor: x -2.4 to 2.8, y -2 to 0.3, and the way from the door (back wall, left) along x -2.4. Sun: (.35, .75, -.75), power 3.
  After the flash: kit.stage(night=lab.NIGHT) before anything else; build() then makes the windows dark and adds the lamp's own light and a weak moon.
  Returns: door (hinge, turn z from 0 to -1.6), helmet (root), visor (hinge of its glass, z), broth (still soup in the helmet, hidden), robot (root of the headless body),
  trolley (root; carries pot, lid, bowls), pot (root), lid (root), tables (the two in front, roots: move them out of the way), lamp (root), needle (gauge, turn y), signals (green, yellow, red), light.
kitchen(): x -2.9 to 5, y -6 to 5.6, 4.1 high. The conveyor runs along y at x 0 toward -Y, its top is at BELT. Look from the +X side toward (-X, +Y). Sun: (-.55, .75, -.8), power 3.
  Returns: spots (four places for robots on the belt), trays (roots, one before each spot at hand height), belt (ribs: move y down by up to RIB and start again), pots (roots), carts (roots).
SHOTS: camera for each storyboard picture: eye, target, lens. The helpers at the top are used by sets/basement.py and sets/coldstore.py too."""
import math

import bpy
import kit
import numpy as np
from kit import ball, box, hexc, tube
from mathutils import Matrix, Vector

NIGHT = ((1.02, .74, .42), (.30, .31, .44), (.13, .12, .19, .004, .004, .008))         # lamp, moon, darkness
BELT, RIB = .62, .125
SHOTS = {"02b": ((3.7, -5.24, 2.2), (.05, -1.05, 1.86), 33), "02c": ((0, -4.2, 1.35), (0, 1, 1.28), 30), "02e": ((-.1, -4.2, 1.35), (-.1, 1, 1.28), 30), "02h": ((0, -4.35, .13), (0, 0, .62), 26)}
UP = (0, 0, 1)


# ---------- helpers ----------

def T(name, light, dark=None):
    return kit.toon(name, hexc(light), hexc(dark) if dark else None)


def root(name, at=(0, 0, 0), turn=0.0, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler.z, o.parent, o.empty_display_size = at, turn, parent, .1
    return o


def merge(parts):
    """Several shapes as one."""
    v, f = [], []
    for pv, pf in parts:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += [tuple(p) for p in pv]
    return v, f


def cuboid(x, y, z):
    return [(a, b, c) for a in x for b in y for c in z], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def blocks(name, spans, mat, ink=.012):
    """Many boxes as one object: [(x, y, z), ...] of (low, high)."""
    o = kit.mesh(name, merge([cuboid(*s) for s in spans]), mat, False)
    return kit.edges(o, ink) if ink else o


def about(axis, m, start=0.0):
    a = Vector(axis).normalized()
    u = (Vector((1, 0, 0)) - a * a.x).normalized() if abs(a.x) < .9 else Vector((0, 1, 0))
    w = a.cross(u)
    return a, [u * math.cos(t) + w * math.sin(t) for t in np.linspace(start, start + 2 * math.pi, m, endpoint=False)]


def hoop(at, axis, big, small, m=48, k=8):
    """Ring of round wire."""
    a, out = about(axis, m)
    v = [Vector(at) + d * (big + small * math.cos(2 * math.pi * j / k)) + a * small * math.sin(2 * math.pi * j / k) for d in out for j in range(k)]
    return [tuple(p) for p in v], [(i * k + j, i * k + (j + 1) % k, (i + 1) % m * k + (j + 1) % k, (i + 1) % m * k + j) for i in range(m) for j in range(k)]


def lathe(at, axis, prof, m=48):
    """Turned shape: (distance along the axis, radius). A profile that ends where it began makes a ring with an open middle."""
    a, out = about(axis, m)
    v, f = kit.rings([[tuple(Vector(at) + a * h + d * max(r, .0005)) for d in out] for h, r in prof])
    return v, f[:-2] if tuple(prof[0]) == tuple(prof[-1]) else f


def solid(name, geo, mat, ink=.006, sharp=38):
    """Round shape with crisp edges and an outline."""
    o = kit.mesh(name, geo, mat)
    o.data.set_sharp_from_angle(angle=math.radians(sharp))
    if ink:
        kit.ink_outline(o, ink)
    return o


def turned(name, at, axis, prof, mat, ink=.006, m=48, lines=()):
    """Turned part; lines: numbers of the profile points that get an ink ring."""
    o = solid(name, lathe(at, axis, prof, m), mat, ink)
    if lines:
        a = Vector(axis).normalized()
        solid(name + " line", merge([hoop(Vector(at) + a * prof[i][0], axis, prof[i][1], ink * .45, m, 6) for i in lines]), kit.flat("line", kit.INK, glow=True), 0).visible_shadow = False
    return o


def pipe(name, points, r, mat, ink=.007, bend=None, joints=True):
    """Pipe through corner points, with round bends and a collar at both ends of each bend."""
    p, bend = [Vector(q) for q in points], bend or r * 2.2
    line, rings = [p[0]], []
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = (a - b).normalized(), (c - b).normalized()
        s, e = b + u * bend, b + w * bend
        line += [s] + [s.lerp(b, t).lerp(b.lerp(e, t), t) for t in (.17, .33, .5, .67, .83)] + [e]
        rings += [(s + u * r * .5, u), (e + w * r * .5, w)]
    line.append(p[-1])
    loops, m, out = [], 20, None
    for i, q in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        out = about(t, m)[1][0] if out is None else (out - t * out.dot(t)).normalized()
        w = t.cross(out)
        loops.append([tuple(q + (out * math.cos(g) + w * math.sin(g)) * r) for g in np.linspace(0, 2 * math.pi, m, endpoint=False)])
    o = solid(name, kit.rings(loops), mat, ink)
    if joints and rings:
        solid(name + " collar", merge([lathe(c - a * r * .28, a, [(0, r * 1.05), (0, r * 1.32), (r * .56, r * 1.32), (r * .56, r * 1.05)], 20) for c, a in rings]), mat, ink)
    return o


def studs(name, places, r, mat, ink=.003):
    """Rivets and bolt heads; they throw no shadow, which would only fray."""
    o = solid(name, merge([ball(p, (r, r, r)) for p in places]), mat, ink)
    o.visible_shadow = False
    return o


def plate(name, outer, inner, y, mat, ink=.012):
    """Board with a hole: two outlines with the same number of (x, z) points; y = (front, back)."""
    n = len(outer)
    v = [(a, d, b) for d in y for o in (outer, inner) for a, b in o]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    o = kit.mesh(name, (v, f), mat, False)
    if ink:                                                      # only the outlines are inked, not the joints between them
        loops = [[(a, d, b) for a, b in o_] for d in y for o_ in (outer, inner)]
        wire = merge([tube([(*p, ink / 2, ink / 2), (*q, ink / 2, ink / 2)], 2, 6, (.3, .5, .8)) for l in loops for p, q in zip(l, l[1:] + l[:1])])
        e = kit.mesh(name + " line", wire, kit.flat("line", kit.INK, glow=True), False)
        e.visible_shadow = False
        e.parent = o
    return o


def hazard(name, x0, x1, z0, z1, y, step=.16):
    """Black and yellow slanted stripes standing at depth y; the black is a little in front."""
    box(name, (x0, x1), (y - .006, y), (z0, z1), T(name, "#f0b020", "#a87418"), .006)
    v, f = [], []

    def clip(pts, side):                                         # keep the part of the outline where side(x, z) > 0
        keep = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            m, n = side(*p), side(*q)
            if m > 0:
                keep.append(p)
            if m * n < 0:
                keep.append(tuple(i + (j - i) * m / (m - n) for i, j in zip(p, q)))
        return keep
    for c in np.arange(z0 - x1 + step * .3, z1 - x0, step):
        pts = clip(clip([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], lambda x, z: z - x - c), lambda x, z: c + step / 2 - z + x)
        if len(pts) > 2:
            f.append(tuple(range(len(v), len(v) + len(pts))))
            v += [(x, y - .010, z) for x, z in pts]
    return kit.mesh(name + " black", (v, f), T(name + " black", "#2a2a30", "#19191e"), False)


def gather(parent, make):
    """Everything that make() builds hangs on `parent`, built round its origin."""
    old = set(bpy.data.objects)
    out = make()
    for o in set(bpy.data.objects) - old:
        if not o.parent:
            o.parent = parent
    return out


def finish(place, old, still=()):
    """Names start with the name of the place; room parts (names in `still`) throw no shadow."""
    for o in set(bpy.data.objects) - old:
        if o.name.split(".")[0].startswith(tuple(still)):
            o.visible_shadow = False
        o.name = f"{place} {o.name}"


def light(name, at, target, power, wide=150, color=(1, 0, 0)):
    """Hard-edged lamp for night places: red means lamplight, blue means moonlight."""
    l = bpy.data.lights.new(name, "SPOT")
    l.color, l.energy, l.spot_size, l.spot_blend, l.shadow_soft_size = color, power, math.radians(wide), 0, 0
    o = bpy.data.objects.new(name, l)
    o.location, o.rotation_euler = at, (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    return o


# ---------- things used more than once ----------

def soup(r, z, seed=1, glow=False):
    """Still soup: a disc with noodles, carrots and herbs on it. Returns every object, for hiding."""
    rnd, old = np.random.default_rng(seed), set(bpy.data.objects)
    solid("soup", lathe((0, 0, z - .01), UP, [(0, r), (.01, r)]), kit.flat("soup", hexc("#e88a24"), glow), 0)
    at = lambda k: (lambda a, q: (q * math.cos(a), q * math.sin(a)))(rnd.uniform(0, 2 * math.pi), r * k * math.sqrt(rnd.uniform(.02, 1)))
    rope = []
    for _ in range(9):
        x, y = at(.62)
        a, l = rnd.uniform(0, 6.28), r * .42
        rope.append(tube([(x + math.cos(a) * l * t - math.sin(a) * l * .22 * math.sin(7 * t), y + math.sin(a) * l * t + math.cos(a) * l * .22 * math.sin(7 * t), z + .002, r * .022, r * .022) for t in np.linspace(-.9, .9, 11)], 40, 8))
    solid("noodles", merge(rope), kit.flat("noodles", hexc("#ffd772"), glow), r * .008)
    for n, c, k in (("carrot", "#f0601c", 7), ("herb", "#5f8a24", 9)):
        solid(n, merge([lathe((*at(.8), z + (.002 if n == "herb" else 0)), UP, [(0, r * .075), (.006, r * .07)], 14 if n == "carrot" else 5) for _ in range(k)]), kit.flat(n, hexc(c), glow), 0)
    out = [o for o in bpy.data.objects if o not in old]
    for o in out:
        o.visible_shadow = False
    return out


def pot(name, r, h, at=(0, 0, 0), full=True):
    """Steel soup pot with two handles; its root stands under the middle of the bottom."""
    p = root(name, at)

    def make():
        steel = T("pot steel", "#c3c2c6", "#7f7d86")
        ink = max(.005, r * .018)
        turned("pot", (0, 0, 0), UP, [(0, r * .93), (.02, r), (h, r), (h, r * 1.05), (h + r * .06, r * 1.05), (h + r * .06, r * .95), (h * .75, r * .95)], steel, ink, 64, (2,))
        turned("pot shine", (0, 0, 0), UP, [(h * .06, r * 1.003), (h * .94, r * 1.003)], steel, 0).data = wedge(r * 1.004, h * .08, h * .93, (-.95, -.72), (-.62, -.56))
        for s in (1, -1):
            solid("pot handle", tube([(s * r * q, y * r, h * .80, r * .045, r * .045) for q, y in ((.97, -.24), (1.2, -.22), (1.26, 0), (1.2, .22), (.97, .24))], 20, 12, UP), steel, ink * .8)
        soup(r * .95, h * .92)
    gather(p, make)
    return p


def wedge(r, z0, z1, *spans):
    """Mesh of light streaks on a cylinder; angles from -Y, in radians."""
    v, f = [], []
    for a, b in spans:
        for i in range(8):
            t = a + (b - a) * i / 7
            v += [(r * math.sin(t), -r * math.cos(t), z0), (r * math.sin(t), -r * math.cos(t), z1)]
            if i:
                n = len(v)
                f.append((n - 4, n - 2, n - 1, n - 3))
    me = bpy.data.meshes.new("shine")
    me.from_pydata(v, [], f)
    me.materials.append(bpy.data.materials.get("steel shine") or kit.flat("steel shine", hexc("#ecebec")))
    return me


def lid(name, r):
    l = root(name)
    gather(l, lambda: (turned("lid", (0, 0, 0), UP, [(0, r * 1.04), (.012, r * 1.04), (.03, r * .8), (.045, r * .3), (.048, .01)], T("lid steel", "#c3c2c6", "#7f7d86"), .005),
                       turned("lid knob", (0, 0, .045), UP, [(0, .012), (.02, .012), (.024, .026), (.04, .024), (.044, .005)], T("lid knob", "#4c4c55"), .004, 24)))
    return l


def hanging_lamp(at, r, ceiling, cord=True):
    x, y, z = at
    turned("shade", at, UP, [(0, r), (r * .05, r), (r * .22, r * .93), (r * .42, r * .7), (r * .56, r * .34), (r * .62, r * .2), (r * .85, r * .18), (r * .87, .02)], T("shade", "#5a5c66", "#3a3b44"), .009, 48, (1,)).visible_shadow = False
    turned("glow", at, UP, [(.003, r * .93), (.004, .01)], kit.flat("glow", hexc("#ffe3a0"), glow=True), 0).visible_shadow = False
    turned("bulb", (x, y, z + .02), (0, 0, -1), [(0, r * .42), (r * .12, r * .36), (r * .2, r * .2), (r * .22, .005)], kit.flat("bulb", hexc("#fff8dc"), glow=True), 0).visible_shadow = False
    if cord:
        box("cord", (x - .012, x + .012), (y - .012, y + .012), (z + r * .85, ceiling), T("cord", "#3a3b44"), 0).visible_shadow = False


def gauge(at, r, brass, back=.05):
    """Dial facing -Y; returns the needle (turn y: positive is clockwise)."""
    x, y, z = at
    turned("gauge", (x, y, z), (0, -1, 0), [(0, r * .9), (back, r), (back + .02, r), (back + .02, r * .84), (back + .004, r * .84)], brass, .006, 48, (2,))
    f = y - back - .006
    turned("dial", (x, f, z), (0, -1, 0), [(0, r * .85), (.002, r * .85)], kit.flat("dial", hexc("#f2ecdc")), 0)
    ticks = []
    for i in range(9):
        a = -2.2 + i * .55
        d = Vector((math.sin(a), 0, math.cos(a)))
        ticks.append(tube([(*(Vector((x, f - .004, z)) + d * r * k), r * .025, r * .025) for k in (.62, .76)], 2, 6, (.3, 1, .3)))
    kit.mesh("ticks", merge(ticks), kit.flat("line", kit.INK, glow=True))
    n = root("needle", (x, f - .008, z))
    m = kit.mesh("needle hand", tube([(0, 0, -r * .16, r * .04, .003), (0, 0, r * .60, r * .02, .003)], 4, 8), kit.flat("needle", hexc("#c0301c")))
    m.parent = n
    n.rotation_euler.y = .6
    return n


def bench(name, w, d, h, feet=True, drawers=0):
    """Steel table round its own middle, front at -Y."""
    top, leg, dark = T("table top", "#b4b6c2", "#7d7f8e"), T("table", "#8b8d9b", "#5c5d6c"), T("table foot", "#3c3d47")
    box("top", (-w / 2, w / 2), (-d / 2, d / 2), (h - .06, h), top)
    for x in (-1, 1):
        for y in (-1, 1):
            cx, cy = x * (w / 2 - .07), y * (d / 2 - .07)
            box("leg", (cx - .04, cx + .04), (cy - .04, cy + .04), (.05, h - .06), leg)
            turned("foot", (cx, cy, 0), UP, [(0, .042), (.05, .036)], dark, .005, 20)
    if drawers:
        box("chest", (-w / 2 + .12, w / 2 - .12), (-d / 2 + .06, d / 2 - .04), (.22, h - .061), leg)
        n = drawers
        for i in range(n):
            for j in range(3):
                a, b = -w / 2 + .16 + i * (w - .32) / n, -w / 2 + .13 + (i + 1) * (w - .32) / n
                z = .25 + j * (h - .33) / 3
                box("drawer", (a, b), (-d / 2 + .035, -d / 2 + .059), (z, z + (h - .33) / 3 - .035), top, .008)
                box("grip", ((a + b) / 2 - .07, (a + b) / 2 + .07), (-d / 2 + .005, -d / 2 + .034), (z + .10, z + .125), dark, .005)
    else:
        box("rail", (-w / 2 + .1, w / 2 - .1), (-d / 2 + .06, -d / 2 + .10), (h - .16, h - .061), leg)


# ---------- the laboratory ----------

def body(at):
    """The new robot, 2.02 m to the collar, without a head. Rigid; stands on `at`."""
    r = root("robot", at)

    def make():
        steel, dark, brass, copper = T("robot steel", "#a4acc2", "#656c84"), T("robot joint", "#4a4d5c", "#2e303c"), T("brass", "#dca23c", "#8f5f1c"), T("copper", "#b5673a", "#743c20")
        P = lambda rows: [(z, 0, hx, f, b) for z, hx, f, b in rows]
        solid("torso", kit.stack(P([(1.17, .20, -.17, .15), (1.24, .27, -.24, .20), (1.38, .39, -.30, .25), (1.56, .47, -.33, .28), (1.70, .49, -.32, .28), (1.80, .45, -.28, .25), (1.86, .33, -.21, .20), (1.89, .20, -.15, .15)]), 60, 64, 2.6), steel, .009, 60)
        turned("collar", (0, 0, 1.84), UP, [(0, .20), (.04, .22), (.13, .22), (.17, .20), (.17, .15), (.05, .15)], brass, .007, 56, (2, 3))
        turned("collar hole", (0, 0, 1.94), UP, [(0, .152), (.003, .152)], kit.flat("hole", hexc("#241d22")), 0)
        turned("waist", (0, 0, 1.02), UP, [(0, .17), (.05, .20), (.10, .17), (.15, .20), (.20, .17)], dark, .006, 48, (1, 3))
        solid("pelvis", kit.stack(P([(.86, .10, -.11, .11), (.92, .19, -.17, .15), (1.0, .27, -.20, .18), (1.06, .26, -.19, .17), (1.075, .2, -.15, .13)]), 24, 48, 2.8), steel, .008, 60)
        box("buckle", (-.09, .09), (-.225, -.19), (.93, 1.10), steel, .008)
        turned("grille", (0, -.30, 1.60), (0, -1, 0), [(0, .13), (.05, .13), (.06, .12), (.06, .095), (.02, .095)], brass, .006, 40, (1,))
        turned("grille hole", (0, -.33, 1.60), (0, -1, 0), [(0, .096), (.003, .096)], kit.flat("hole", hexc("#241d22")), 0)
        blocks("grille bars", [((-.088 * k, .088 * k), (-.352, -.338), (1.60 + z - .009, 1.60 + z + .009)) for z, k in ((-.055, .8), (-.018, 1), (.02, 1), (.057, .8))], brass, .004)
        for s in (1, -1):
            for i in range(3):
                x = .17 + i * .055
                solid("hose", tube([(s * (x + .02), -.27, 1.72 - i * .01, .02, .02), (s * (x + .02), -.36, 1.68, .02, .02), (s * (x + .015), -.375, 1.56, .02, .02), (s * x, -.33 + i * .02, 1.42 + i * .02, .02, .02), (s * (x - .01), -.24, 1.38 + i * .02, .02, .02)], 24, 12), copper, .004).visible_shadow = False
            c = Vector((s * .60, 0, 1.72))
            solid("shoulder", ball(c, (.21, .24, .20)), steel, .008)
            turned("shoulder band", c + Vector((s * .045, 0, -.12)), (s * .1, 0, -1), [(-.02, .150), (-.02, .172), (.03, .165), (.03, .12)], brass, .006, 48, (1, 2))
            E, W = Vector((s * .68, 0, 1.30)), Vector((s * .76, -.06, .96))
            turned("upper arm", c + Vector((s * .03, 0, -.12)), E - c, [(0, .10), (.12, .095), (.27, .09)], steel, .007)
            turned("elbow", E, (1, 0, 0), [(-.095, .06), (-.085, .085), (.085, .085), (.095, .06)], brass, .006, 40, (1, 2))
            turned("forearm", E + (W - E) * .12, W - E, [(0, .085), (.04, .115), (.18, .12), (.29, .10), (.29, .06)], steel, .007, 40, (3,))
            turned("wrist band", E + (W - E) * .78, W - E, [(0, .112), (.045, .108)], brass, .005, 40, (0, 1))
            H = W + Vector((s * .005, -.015, -.05))
            solid("palm", ball(H + Vector((0, 0, -.03)), (.055, .085, .085)), dark, .006)
            solid("knuckle plate", ball(H + Vector((s * .03, 0, -.02)), (.045, .075, .07)), steel, .005)
            for i in range(4):
                y = -.066 + i * .043
                solid("finger", merge([tube([(*(H + Vector((s * a, y + b, z))), q, q) for a, b, z, q in seg], 8, 12) for seg in
                                       ([(.01, 0, -.08, .021), (.022, -.004, -.15, .021)], [(.02, -.006, -.17, .020), (-.006, -.008, -.225, .018)])]), steel, .004)
            solid("thumb", tube([(*(H + Vector((s * a, b, z))), .022, .022) for a, b, z in ((-.02, -.06, -.03), (-.03, -.105, -.08), (-.035, -.11, -.14))], 12, 12), steel, .004)
            hip, knee, ankle = Vector((s * .20, 0, .99)), Vector((s * .27, -.03, .62)), Vector((s * .32, .02, .17))
            solid("hip", ball(hip, (.13, .14, .12)), dark, .006)
            turned("thigh", hip + (knee - hip) * .12, knee - hip, [(0, .125), (.05, .155), (.20, .15), (.28, .125), (.28, .08)], steel, .008, 48, (3,))
            solid("knee joint", ball(knee, (.115, .12, .11)), dark, .006)
            turned("knee", knee + Vector((0, -.09, 0)), (0, -1, .05), [(0, .105), (.03, .10), (.055, .075), (.06, .01)], brass, .006, 40, (1,))
            turned("shin", knee + (ankle - knee) * .2, ankle - knee, [(0, .11), (.04, .135), (.20, .165), (.30, .175), (.30, .1)], steel, .008, 48)
            turned("ankle band", knee + (ankle - knee) * .82, ankle - knee, [(-.02, .182), (.045, .186), (.045, .12)], brass, .006, 48, (0, 1))
            solid("boot", kit.stack([(.0, s * .335, .155, -.31, .17), (.03, s * .335, .165, -.32, .18), (.09, s * .335, .16, -.30, .18), (.15, s * .33, .14, -.20, .17), (.20, s * .325, .12, -.12, .14)], 24, 48, 2.6), steel, .008, 60)
            solid("toe band", kit.stack([(.006, s * .335, .172, -.333, -.19), (.055, s * .335, .172, -.328, -.19)], 6, 48, 2.6), brass, .005, 50)
            studs("rivets", [Vector((s * x, -math.sqrt(max(0, 1 - (x / .50) ** 2)) * .34 - .003, z)) for x, z in ((.10, 1.75), (.18, 1.35), (.09, 1.33))] + [knee.lerp(ankle, .85) + Vector((math.sin(a) * .19, -math.cos(a) * .19, 0)) for a in (-.9, -.3, .3, .9)], .013, brass)
    gather(r, make)
    return r


def helmet(at):
    """Open brass diving helmet, 0.6 m wide, looking at -Y; `at` is the middle of its bottom."""
    r, out, R = root("helmet", at), {}, .27

    def make():
        brass, pale, dark = T("brass", "#dca23c", "#8f5f1c"), T("pale brass", "#f0bd58", "#a8742a"), kit.flat("hole", hexc("#2b1a16"))
        c = Vector((0, 0, .36))
        a0 = math.radians(47)
        turned("ball", c, (0, 1, 0), [(-R * math.cos(a), R * math.sin(a)) for a in np.linspace(a0, math.pi - .01, 40)] + [(-(R - .012) * math.cos(a), (R - .012) * math.sin(a)) for a in np.linspace(math.pi - .01, a0, 40)] + [(-R * math.cos(a0), R * math.sin(a0))], brass, .007, 72)
        v, f = lathe(c, (0, 1, 0), [(-(R - .02) * math.cos(a), (R - .02) * math.sin(a)) for a in np.linspace(a0 + .02, math.pi - .01, 30)], 64)
        o = solid("inside", (v, f[:-2] + f[-1:]), dark, 0)
        o.visible_shadow = False
        q = R * math.sin(a0)
        f = c + Vector((0, -R * math.cos(a0), 0))
        turned("rim", f + Vector((0, .02, 0)), (0, -1, 0), [(0, q - .012), (0, q + .035), (.05, q + .035), (.058, q + .025), (.058, q - .012), (0, q - .012)], pale, .006, 64, (2, 4))
        studs("rim bolts", [f + Vector((math.sin(a) * (q + .012), -.040, math.cos(a) * (q + .012))) for a in np.linspace(.2, 2 * math.pi + .2, 12, endpoint=False)], .010, pale)
        turned("neck", (0, 0, 0), UP, [(0, .24), (.035, .25), (.045, .21), (.10, .17), (.14, .19)], brass, .007, 64, (1, 2))
        studs("neck bolts", [(math.sin(a) * .225, -math.cos(a) * .225, .043) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], .012, pale)
        turned("vent", (0, 0, .36 + R - .03), UP, [(0, .13), (.05, .13), (.05, .11)], brass, .006, 48, (1,))
        turned("vent hole", (0, 0, .36 + R + .015), UP, [(0, .10), (.045, .10)], dark, 0)
        solid("vent posts", merge([tube([(math.sin(a) * .112, math.cos(a) * .112, .36 + R + z, .009, .009) for z in (.01, .07)], 3, 8) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]), pale, .003)
        turned("vent top", (0, 0, .36 + R + .06), UP, [(0, .10), (0, .135), (.03, .135), (.045, .10), (.05, .07)], pale, .006, 48, (1, 2))
        for s in (1, -1):
            d = Vector((s, .12, 0)).normalized()
            turned("port", c + d * (R - .03), d, [(0, .115), (.05, .115), (.06, .105), (.06, .085), (.03, .085)], pale, .006, 40, (1,))
            turned("port hole", c + d * (R + .003), d, [(0, .087), (.003, .087)], dark, 0)
            _, e = about(d, 4)
            solid("port bars", merge([tube([(*(c + d * (R + .02) + e[i] * o_ + e[(i + 1) % 4] * k * .088), .007, .007) for k in (-1, 1)], 3, 8) for i, o_ in ((0, -.03), (0, .03), (1, -.03), (1, .03))]), pale, .003)
        # The visor hangs on its left side (seen from the front: right) and stands open.
        v = out["visor"] = root("visor", f + Vector((q + .045, -.05, 0)))

        def glass():
            x = q + .045
            turned("visor ring", (-x, 0, 0), (0, -1, 0), [(0, q - .01), (0, q + .028), (.035, q + .028), (.035, q - .01), (0, q - .01)], pale, .006, 64, (1, 2))
            turned("visor glass", (-x, -.012, 0), (0, -1, 0), [(0, q - .008), (.008, q - .008)], kit.flat("visor glass", hexc("#a9d3e6")), 0)
            for k, w in ((-.05, .035), (.02, .014)):
                for y in (-.0225, -.0095):
                    kit.mesh("visor shine", ([(-x + a, y, b) for a, b in ((k - .09, -.09), (k - .09 + w, -.09), (k + .09 + w, .09), (k + .09, .09))], [(0, 1, 2, 3)]), kit.flat("visor shine", hexc("#e6f5fa")), False)
            for z in (-.06, .06):
                turned("visor hinge", (0, -.012, z - .03), UP, [(0, .016), (.06, .016)], brass, .004, 16)
        gather(v, glass)
        v.rotation_euler.z = math.radians(152)
        out["broth"] = soup(.205, .245, 3)
        for o in out["broth"]:
            o.hide_render = True
    gather(r, make)
    return r, out["visor"], out["broth"]


def build():
    old = set(bpy.data.objects)
    X0, X1, Y0, Y1, H = -3.3, 5.2, -5.0, 4.2, 3.6
    wall, trim, floor_, dark, steel = T("wall", "#8e93ab", "#6c7088"), T("trim", "#6a6e84", "#50546a"), T("floor", "#8b90a8", "#5d6178"), T("dark", "#474a58", "#30323e"), T("steel", "#a6a9b8", "#6d7082")
    brass, ink = T("brass", "#dca23c", "#8f5f1c"), kit.flat("line", kit.INK, glow=True)
    night = bool(kit.NIGHT)
    glow = lambda n, c: kit.flat(n, hexc(c), glow=True)

    # Shell. The door is in the back wall, a warm corridor behind it.
    D0, D1, DH = -2.75, -1.8, 2.2
    box("room floor", (X0, X1), (Y0, Y1), (-.2, 0), floor_, 0)
    box("room ceiling", (X0, X1), (Y0, Y1), (H, H + .2), T("ceiling", "#7b8098", "#7b8098"), 0)
    for x, z in (((X0, D0), (0, H)), ((D1, X1), (0, H)), ((D0, D1), (DH, H))):
        box("room wall", x, (Y1, Y1 + .15), z, wall, 0)
    box("room wall", (X0 - .15, X0), (Y0, Y1), (0, H), wall, 0)
    box("room wall", (X1, X1 + .15), (Y0, Y1), (0, H), wall, 0)
    for x in ((X0, D0 - .1), (D1 + .1, X1)):
        box("room skirting", x, (Y1 - .02, Y1), (0, .12), trim, .006)
    box("room skirting", (X0, X0 + .02), (Y0, Y1), (0, .12), trim, .006)
    for i in range(-2, 5):
        box("room seam", (i * 1.6 - .706, i * 1.6 - .694), (Y0, Y1), (0, .002), trim, 0)
    for i in range(-3, 3):
        box("room seam", (X0, X1), (i * 1.6 - .006, i * 1.6 + .006), (0, .002), trim, 0)
    box("room corridor", (D0 - .6, D1 + .9), (Y1 + 1.9, Y1 + 2), (0, 2.8), glow("corridor", "#5b4a40" if night else "#d9b78c"), 0)
    box("room corridor", (D0 - .6, D1 + .9), (Y1 + .15, Y1 + 1.9), (-.2, 0), glow("corridor floor", "#46393a" if night else "#b8926e"), 0)
    box("room corridor", (D0 - .6, D1 + .9), (Y1 + .15, Y1 + 1.9), (2.5, 2.6), glow("corridor ceiling", "#4d403a" if night else "#ead0a6"), 0)
    box("room corridor lamp", (D0 + .2, D1 - .2), (Y1 + .8, Y1 + 1.2), (2.47, 2.49), glow("corridor lamp", "#fff3cc"), .006)
    box("room corridor stripe", (D0 - .6, D1 + .9), (Y1 + 1.88, Y1 + 1.9), (.0, .9), glow("corridor stripe", "#4b3d38" if night else "#b98d64"), .008)
    blocks("room door frame", [((D0 - .1, D0), (Y1 - .05, Y1 + .16), (0, DH + .1)), ((D1, D1 + .1), (Y1 - .05, Y1 + .16), (0, DH + .1)), ((D0, D1), (Y1 - .05, Y1 + .16), (DH, DH + .1))], trim)
    door = root("door", (D0 + .005, Y1 - .05, 0))

    def leaf():
        w = D1 - D0 - .01
        box("leaf", (0, w), (0, .05), (.01, DH - .01), T("door", "#767b92", "#565a70"))
        for y in ((-.012, -.001), (.051, .062)):
            box("leaf window", (.28, w - .28), y, (1.25, 1.95), glow("leaf glass", "#45506a" if night else "#a9cbe0"), .010)
            box("leaf plate", (w - .13, w - .06), y, (.92, 1.14), steel, .006)
            solid("leaf knob", ball((w - .095, y[0] - .03 if y[0] < 0 else y[1] + .03, 1.05), (.032, .032, .032)), brass, .004)
    gather(door, leaf)

    # Window in the left wall: sky, bars, sill.
    a, b, c, d = 1.0, 3.5, 1.35, 3.1
    box("room sky", (X0 - .02, X0 + .004), (a, b), (c, d), glow("sky", "#1c2338" if night else "#8fc3ee"), 0)
    if not night:
        for k, w in ((1.2, .30), (1.75, .12), (2.6, .34)):
            kit.mesh("room sky shine", ([(X0 + .008, y, z) for y, z in ((k, c), (k + w, c), (min(k + w + .7, b), d), (min(k + .7, b), d))], [(0, 1, 2, 3)]), glow("sky shine", "#c3e1f7"), False)
    blocks("room window", [((X0 + .01, X0 + .07), (y - .025, y + .025), (c, d)) for y in np.linspace(a, b, 6)] + [((X0 + .012, X0 + .06), (a, b), (z - .02, z + .02)) for z in np.linspace(c, d, 4)], dark, .006)
    box("room sill", (X0, X0 + .14), (a - .08, b + .08), (c - .07, c - .021), steel, .008)

    # Round platform with hazard stripes, lamplight on the floor round it.
    P = Vector((0, 1.0, 0))
    turned("pool", (*P[:2], .003), UP, [(0, 1.45), (.002, 1.45)], T("pool", "#c2b6ae", "#77717e"), 0, 72)
    turned("platform", P, UP, [(0, 1.02), (.05, 1.02), (.05, .96), (.16, .96), (.18, .94), (.18, .01)], T("platform", "#7e8295", "#565a6c"), .009, 72, (1, 3))
    v, f = [], []
    for i in range(96):                                                                     # stripes on the front left and front right
        g = -1.32 + i * .0275
        if abs(g) < .30:
            continue
        n = len(v)
        for s, z in ((0, .062), (.0277, .062), (.0277, .148), (0, .148)):
            v.append((P.x + .966 * math.sin(g + s), P.y - .966 * math.cos(g + s), z))
        f.append((n, n + 1, n + 2, n + 3))
    kit.mesh("stripe", (v, f), T("yellow", "#f0b020", "#a87418"), False)
    v, f = [], []
    for g in np.arange(-1.30, 1.16, .15):
        if -.44 < g < .30:
            continue
        n = len(v)
        v += [(P.x + .970 * math.sin(g + s), P.y - .970 * math.cos(g + s), z) for s, z in ((0, .060), (.035, .060), (.07, .060), (.13, .150), (.095, .150), (.06, .150))]
        f += [(n, n + 1, n + 4, n + 5), (n + 1, n + 2, n + 3, n + 4)]
    kit.mesh("stripe black", (v, f), T("stripe black", "#2a2a30", "#19191e"), False)
    robot = body(P + Vector((0, .05, .18)))

    # Lamp on a jointed arm.
    lamp = root("lamp", (0, .95, 2.62))

    def lamp_parts():
        hanging_lamp((0, 0, 0), .46, 0, cord=False)
        for p, q in (((0, 0, .40), (0, 0, .62)), ((.0, 0, .60), (1.25, .15, .42)), ((1.25, .15, .42), (1.75, .2, H - 2.62))):
            solid("arm", tube([(*p, .028, .028), (*q, .028, .028)], 4, 12, (0, 1, 0)), dark, .006)
        for p in ((0, 0, .60), (1.25, .15, .42)):
            turned("arm joint", Vector(p) + Vector((0, -.06, 0)), (0, 1, 0), [(0, .075), (.12, .075)], dark, .007, 32, (0,))
            turned("arm bolt", Vector(p) + Vector((0, -.075, 0)), (0, 1, 0), [(0, .03), (.015, .035)], steel, .004, 16)
    gather(lamp, lamp_parts)
    for o in lamp.children:
        o.visible_shadow = False

    # Stand with the helmet, cables from its top to the ceiling.
    S = Vector((1.5, .85, 0))
    stand = root("stand", S)

    def stand_parts():
        box("stand top", (-.31, .31), (-.27, .27), (1.0, 1.06), steel)
        turned("stand post", (0, 0, .14), UP, [(0, .055), (.35, .055), (.35, .04), (.86, .04)], steel, .006, 28, (1,))
        for i in range(4):
            g = math.pi / 4 + i * math.pi / 2
            e = Vector((math.cos(g), math.sin(g), 0)) * .36
            solid("stand leg", tube([(0, 0, .20, .03, .028), (*(e * .7 + Vector((0, 0, .15))), .026, .024), (*(e + Vector((0, 0, .09))), .022, .022)], 10, 12), steel, .005)
            turned("stand foot", e, UP, [(0, .045), (.03, .045), (.045, .02), (.09, .018)], dark, .005, 20)
    gather(stand, stand_parts)
    head, visor, broth = helmet(S + Vector((0, 0, 1.06)))
    for i, c in enumerate(("#b5673a", "#a03a30", "#3f5f9a", "#4a4d5c")):
        x, y = S.x - .06 + i * .04, S.y + .02 * (i % 2)
        solid("cable", tube([(x, y, 1.70, .016, .016), (x, y, 1.84, .016, .016), (x + .22 + i * .02, y + .2, 2.2, .016, .016), (x + .50 + i * .03, y + .5, 2.65, .016, .016), (x + .52 + i * .04, y + .8, H, .016, .016)], 30, 10), T(f"cable{i}", c), .004).visible_shadow = False

    # Cabinet with flasks.
    x0, x1, y0 = -1.5, -.5, 3.62
    box("cabinet", (x0, x1), (y0, Y1 - .03), (.06, 2.15), steel)
    for i in range(2):
        l = x0 + .04 + i * .47
        box("cabinet inside", (l, l + .45), (y0 - .008, y0 - .001), (.98, 2.08), glow("shelf dark", "#262a38") if night else T("shelf dark", "#6c7690", "#4e566e"), .008)
        box("cabinet door", (l, l + .45), (y0 - .025, y0 - .001), (.10, .94), T("cabinet door", "#9497a8", "#64677a"), .008)
        box("cabinet grip", (l + (.38 if i == 0 else .04), l + (.41 if i == 0 else .07)), (y0 - .05, y0 - .026), (.62, .80), dark, .004)
        box("cabinet shelf", (l + .01, l + .44), (y0 - .03, y0 - .009), (1.50, 1.53), steel, .005)
        for j, (dx, z, col) in enumerate(((.13, 1.53, "#4f8fd8"), (.32, 1.53, "#e0b83a"), (.12, .985, "#58a85a"), (.31, .985, "#b06a34"))):
            if j < 2:
                turned("flask", (l + dx, y0 - .09, z), UP, [(0, .07), (.015, .078), (.13, .022), (.22, .022), (.22, .03), (.235, .03)], T("flask glass", "#d3dde8", "#9aa6b8"), .004, 24)
                turned("flask fill", (l + dx, y0 - .09, z), UP, [(.004, .073), (.016, .081), (.085, .049), (.086, .01)], T("flask " + col, col), 0, 24)
            else:
                turned("bottle", (l + dx, y0 - .09, z), UP, [(0, .055), (.14, .055), (.18, .022), (.22, .022)], T("flask " + col, col), .004, 24)

    # Pipes, signals, gauge, grille on the back wall.
    for x, r in ((2.12, .035), (2.28, .035), (3.0, .055)):
        pipe("wall pipe", [(x, Y1 - .10, H), (x, Y1 - .10, 2.25 if x < 2.9 else 1.62)] + ([(3.55, Y1 - .10, 1.62)] if x > 2.9 else []), r, dark, .007)
        for z in (2.6, 3.1):
            turned("wall pipe ring", (x, Y1 - .10, z), UP, [(0, r * 1.35), (.05, r * 1.35)], dark, .006, 20)
    box("signal box", (2.02, 2.38), (Y1 - .16, Y1 - .001), (1.72, 2.25), T("signal box", "#6f7386", "#4d5062"))
    signals = []
    for z, c in ((2.13, "#4fc24a"), (1.98, "#f0b93a"), (1.83, "#e2432e")):
        o = turned("signal", (2.2, Y1 - .16, z), (0, -1, 0), [(0, .045), (.02, .042), (.035, .02), (.036, .005)], glow("signal " + c, c), .006, 24)
        signals.append(o)
    turned("gauge pipe", (3.62, Y1 - .10, 1.0), UP, [(0, .05), (.70, .05)], brass, .006, 24)
    needle = gauge((3.62, Y1 - .13, 1.95), .27, brass, .07)
    box("grille", (3.3, 4.15), (Y1 - .05, Y1 - .001), (2.6, 3.15), trim)
    blocks("grille slats", [((3.36, 4.09), (Y1 - .062, Y1 - .051), (z, z + .035)) for z in np.arange(2.66, 3.09, .075)], T("grille dark", "#3a3d4a", "#2a2c38"), .005)

    # Benches along the walls.
    left = root("bench", (X0 + .42, 1.65, 0), math.pi / 2)
    gather(left, lambda: bench("bench", 2.3, .74, .92, drawers=4))
    right = root("bench", (4.05, Y1 - .42, 0))
    gather(right, lambda: bench("bench", 2.1, .74, .92, drawers=3))
    vise = root("vise", (X0 + .50, 1.35, .92), .5)

    def vise_parts():
        blue = T("vise", "#4c6484", "#30425c")
        box("vise foot", (-.12, .12), (-.10, .10), (0, .05), blue, .007)
        box("vise body", (-.05, .15), (-.07, .07), (.051, .24), blue, .007)
        box("vise jaw", (-.15, -.08), (-.07, .07), (.08, .24), blue, .007)
        turned("vise screw", (-.26, 0, .13), (1, 0, 0), [(0, .016), (.2, .016)], steel, .004, 16)
        turned("vise bar", (-.24, -.10, .13), (0, 1, 0), [(0, .010), (.2, .010)], steel, .004, 12)
    gather(vise, vise_parts)
    box("tool box", (X0 + .32, X0 + .62), (1.75, 2.15), (.922, 1.10), T("tool box", "#9a6a48", "#684630"), .008)
    for i, c in enumerate(("#cf3a2c", "#cf3a2c", "#cf3a2c", None, None)):
        p = (X0 + .40 + (i % 2) * .13, 1.81 + i * .07, 1.05)
        if c:
            turned("tool", p, UP, [(0, .008), (.15, .008), (.15, .02), (.29, .022), (.30, .012)], T("tool red", c), .004, 14)
        else:
            solid("spanner", merge([cuboid((p[0] - .008, p[0] + .008), (p[1] - .014, p[1] + .014), (p[2], p[2] + .2)), hoop((p[0], p[1], p[2] + .235), (1, 0, 0), .026, .012, 20, 8)]), steel, .004)
    box("scope", (3.28, 3.68), (3.55, 3.9), (.922, 1.24), T("scope", "#c6c8d0", "#8b8d9a"), .008)
    box("scope screen", (3.31, 3.65), (3.535, 3.549), (1.03, 1.215), glow("scope screen", "#163a2c"), .007)
    kit.mesh("scope wave", tube([(3.33 + i * .02, 3.531, 1.122 + .055 * math.sin(i * 1.05), .0045, .0045) for i in range(16)], 60, 6, (0, 1, 0)), glow("scope wave", "#7df0a0"))
    for x in (3.36, 3.48, 3.60):
        turned("scope knob", (x, 3.55, .975), (0, -1, 0), [(0, .022), (.02, .02)], dark, .004, 16)
    blocks("rack", [((3.85, 4.33), (3.6, 3.75), (.922, .95)), ((3.85, 4.33), (3.6, 3.75), (1.06, 1.08))], T("rack", "#9a6a48", "#684630"), .006)
    for i, c in enumerate(("#58a85a", "#4f8fd8", "#e0b83a", "#d2452e")):
        turned("tube", (3.92 + i * .115, 3.675, .955), UP, [(0, .012), (.012, .024), (.13, .024)], T("tube " + c, c), .004, 16)
        turned("tube glass", (3.92 + i * .115, 3.675, 1.085), UP, [(0, .024), (.09, .024), (.09, .029), (.10, .029)], T("flask glass", "#d3dde8", "#9aa6b8"), .004, 16)

    # The two tables in front, with a drawing and gears.
    tables = [root("table", (-1.62, -2.72, 0)), root("table", (1.62, -2.72, 0))]
    paper = T("paper", "#efe3c4", "#b7a98c")

    def drawing():
        bench("table", 1.5, 1.0, .88)
        s = root("sheet", (.32, .05, .881), .22)

        def sheet():
            box("sheet", (-.33, .33), (-.24, .24), (0, .004), paper, .005)
            man = [[(-.10, .15), (.10, .15), (.13, .05), (.05, -.02), (.06, -.18), (.01, -.18), (0, -.06), (-.01, -.18), (-.06, -.18), (-.05, -.02), (-.13, .05), (-.10, .15)], [(-.13, .13), (-.17, .0), (-.16, -.05)], [(.13, .13), (.17, .0), (.16, -.05)]]
            ring_ = [(.23 + .05 * math.cos(t), .08 + .05 * math.sin(t)) for t in np.linspace(0, 6.283, 17)]
            lines = [[(x - .07, y) for x, y in l] for l in man] + [ring_, [(.17, .01), (.29, .01)], [(-.29, -.21), (.29, -.21)], [(.17, -.05), (.29, -.05)], [(.17, -.09), (.29, -.09)]]
            kit.mesh("sheet lines", merge([tube([(*p, .0055, .0022, .0022), (*q, .0055, .0022, .0022)], 2, 6) for l in lines for p, q in zip(l, l[1:])]), kit.flat("pencil", hexc("#6a5a4a")))
        gather(s, sheet)
        turned("roll", (-.15, .36, .92), (1, .08, 0), [(0, .035), (.75, .035)], paper, .005, 24)

    def gears():
        bench("table", 1.5, 1.0, .88)
        for (x, y), r, n in (((-.36, .22), .15, 12), ((-.60, .06), .085, 9)):
            pts = [(x + math.sin(t) * q, y + math.cos(t) * q) for i in range(n) for k, q in ((-.30, .8), (-.2, 1), (.2, 1), (.30, .8)) for t in [(i + k) * 2 * math.pi / n] for q in [q * r]]
            m = len(pts)
            o = kit.mesh("gear", ([(a_, b_, z) for z in (.881, .93) for a_, b_ in pts], [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), dark, False)
            kit.edges(o, .006)
            turned("gear hub", (x, y, .931), UP, [(0, r * .45), (.02, r * .42), (.021, .01)], steel, .005, 28)
            turned("gear hole", (x, y, .953), UP, [(0, r * .16), (.002, r * .16)], ink, 0, 16)
    gather(tables[0], drawing)
    gather(tables[1], gears)

    # Soup trolley.
    trolley = root("trolley", (1.0, -1.0, 0))
    kettle = pot("soup pot", .20, .27, (-.08, 0, .84))
    kettle.parent = trolley

    def cart():
        W, D = .36, .24
        for x in (-W, W):
            for y in (-D, D):
                solid("trolley post", tube([(x, y, .12, .015, .015), (x, y, .86 if x < 0 else .92, .015, .015)], 4, 12), steel, .005)
                turned("trolley wheel", (x, y - .018, .055), (0, 1, 0), [(0, .035), (.0, .055), (.036, .055), (.036, .035)], dark, .005, 28)
                box("trolley fork", (x - .02, x + .02), (y - .03, y + .03), (.09, .13), steel, .005)
        for z in (.30, .80):
            box("trolley shelf", (-W - .015, W + .015), (-D - .015, D + .015), (z, z + .035), steel, .008)
        solid("trolley handle", merge([tube([(W, y, .90, .015, .015), (W + .06, y, 1.0, .015, .015), (W + .13, y, 1.02, .015, .015)], 10, 12) for y in (-D, D)] + [tube([(W + .13, -D, 1.02, .016, .016), (W + .13, D, 1.02, .016, .016)], 4, 12)]), steel, .005)
        for i in range(5):
            turned("bowl", (-.05, 0, .336 + i * .034), UP, [(0, .05), (.015, .055), (.07, .11), (.075, .11), (.07, .10)], T("bowl", "#f2f0ea", "#b3aeb0"), .004, 32)
        box("towel", (.16, .33), (-D - .040, -D - .018), (.58, .85), T("towel", "#f2f0ea", "#b3aeb0"), .006)
        for z in (.62, .66):
            box("towel stripe", (.16, .33), (-D - .043, -D - .0405), (z, z + .015), T("towel stripe", "#6aa05c"), 0)
    gather(trolley, cart)
    top = lid("soup lid", .20)
    top.parent, top.location, top.rotation_euler = trolley, (-.335, -.02, .955), (0, math.radians(-74), 0)

    out = dict(door=door, helmet=head, visor=visor, broth=broth, robot=robot, trolley=trolley, pot=kettle, lid=top, tables=tables, lamp=lamp, needle=needle, signals=signals, light=None)
    if night:
        out["light"] = light("lamp light", (0, .95, 2.66), (0, .95, 0), 620, 118)
        moon = kit.sun((.7, .55, -.6), 4)
        moon.data.color = (0, 0, 1)
        moon.name = "moon"
    finish("lab", old, ("room", "wall pipe", "gauge", "grille", "signal"))
    return out


# ---------- the kitchen ----------

def tray(name, at):
    r = root(name, at)
    gather(r, lambda: tray_parts())
    return r


def tray_parts(z=0.0):
    steel, low = T("tray", "#c3c2c6", "#7f7d86"), T("tray low", "#9a99a2", "#6b6974")
    box("tray", (-.27, .27), (-.18, .18), (z, z + .012), low, .006)
    blocks("tray rim", [((-.27, .27), (-.18, -.155), (z + .0125, z + .035)), ((-.27, .27), (.155, .18), (z + .0125, z + .035)), ((-.27, -.245), (-.1545, .1545), (z + .0125, z + .035)), ((.245, .27), (-.1545, .1545), (z + .0125, z + .035)), ((-.01, .01), (-.1545, .1545), (z + .0125, z + .035)), ((.0105, .2445), (-.01, .01), (z + .0125, z + .035))], steel, .005)


def kitchen():
    old = set(bpy.data.objects)
    X0, X1, Y0, Y1, H = -2.9, 5.0, -6.0, 5.6, 4.1
    cream, green, floor_, steel, dark = T("wall", "#ecd8b4", "#bfa684"), T("tiles green", "#8fae8c", "#67846a"), T("floor", "#dcc7a4", "#a08a70"), T("steel", "#b9b6b8", "#7c7880"), T("dark", "#4a464e", "#322f36")
    seam, belt_, rail = T("seam", "#c9b38e", "#a08a6c"), T("belt", "#5d575c", "#413c42"), T("rail", "#9a96a0", "#66626c")
    glow = lambda n, c: kit.flat(n, hexc(c), glow=True)

    # Walls with tile lines, a green band, floor with some green tiles.
    box("room floor", (X0, X1), (Y0, Y1), (-.2, 0), floor_, 0)
    box("room ceiling", (X0, X1), (Y0, Y1), (H, H + .2), cream, 0)
    box("room wall", (X0 - .15, X0), (Y0, Y1), (0, H), cream, 0)
    box("room wall", (X0, X1), (Y1, Y1 + .15), (0, H), cream, 0)
    box("room band", (X0, X0 + .004), (Y0, Y1), (1.05, 1.95), green, 0)
    box("room band", (X0 + .004, X1), (Y1 - .004, Y1), (1.05, 1.95), green, 0)
    t = .30
    for z in np.arange(t, H, t):
        box("room seam", (X0 + .004, X0 + .007), (Y0, Y1), (z - .005, z + .005), seam, 0)
        box("room seam", (X0, X1), (Y1 - .007, Y1 - .004), (z - .005, z + .005), seam, 0)
    for y in np.arange(Y0 + t, Y1, t):
        box("room seam", (X0 + .007, X0 + .010), (y - .005, y + .005), (0, H), seam, 0)
    for x in np.arange(X0 + t, X1, t):
        box("room seam", (x - .005, x + .005), (Y1 - .010, Y1 - .007), (0, H), seam, 0)
    for i in range(14):
        box("room seam", (X0 + i * .6 - .006, X0 + i * .6 + .006), (Y0, Y1), (.003, .005), seam, 0)
    for i in range(20):
        box("room seam", (X0, X1), (Y0 + i * .6 - .006, Y0 + i * .6 + .006), (.005, .007), seam, 0)
    for i, j in ((7, 6), (8, 9), (9, 7), (10, 11), (8, 13), (11, 8), (9, 15), (12, 13), (7, 11), (10, 4)):
        box("room tile", (X0 + i * .6, X0 + (i + 1) * .6), (Y0 + j * .6, Y0 + (j + 1) * .6), (0, .002), T("tile green", "#bcc4a0", "#87907a"), 0)

    # Openings to the old dining room: garden behind, chairs in front.
    def view(name, w, h):
        box(name + " inside", (-w / 2, w / 2), (-.006, -.001), (0, h), glow("dining", "#f3dcae"), 0)
        n = 3
        for i in range(n):
            a = -w / 2 + .1 + i * (w - .2) / n
            box(name + " garden", (a, a + (w - .2) / n - .06), (-.010, -.007), (h * .42, h * .88), glow("garden sky", "#b9e0ee"), .008)
            kit.mesh(name + " trees", ([(a + x * ((w - .2) / n - .06), -.012, h * z) for x, z in ((0, .42), (1, .42), (1, .60), (.7, .68), (.45, .58), (.2, .66), (0, .60))], [tuple(range(7))]), glow("garden", "#7fae4e"), False)
        for i in range(4):
            a = -w / 2 + .10 + i * (w - .2) / 4
            blocks(name + " chair", [((a, a + .22), (-.02, -.014), (.02, .19)), ], glow("chair", "#c98a4a"), .006)
        blocks(name + " frame", [((-w / 2 - .07, w / 2 + .07), (-.05, 0), (-.08, -.0005)), ((-w / 2 - .07, w / 2 + .07), (-.05, 0), (h + .0005, h + .07)), ((-w / 2 - .07, -w / 2 - .0005), (-.05, 0), (0, h)), ((w / 2 + .0005, w / 2 + .07), (-.05, 0), (0, h))], steel, .009)
    gather(root("hatch", (X0 + .012, 3.0, 2.36), math.pi / 2), lambda: view("room hatch", 2.2, .85))
    gather(root("hatch", (-1.3, Y1 - .012, 2.36)), lambda: view("room hatch", 2.0, .85))
    turned("room clock", (.45, Y1 - .01, 3.35), (0, -1, 0), [(0, .27), (.05, .27), (.05, .23), (.03, .23)], dark, .008, 48, (1,))
    turned("room clock face", (.45, Y1 - .038, 3.35), (0, -1, 0), [(0, .235), (.003, .235)], kit.flat("face", hexc("#fbf4e2")), 0)
    kit.mesh("room clock hands", merge([tube([(.45, Y1 - .05, 3.35, .012, .004), (.45 + x, Y1 - .05, 3.35 + z, .008, .004)], 3, 8, (.7, 0, .7)) for x, z in ((.09, .10), (-.02, .19))] + [ball((.45 + .19 * math.sin(a), Y1 - .046, 3.35 + .19 * math.cos(a)), (.011, .004, .011)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]), kit.flat("line", kit.INK, glow=True))

    # Conveyor.
    B0, B1, W = -3.05, Y1, .56
    box("belt", (-W, W), (B0 + .1, B1), (BELT - .12, BELT), belt_, .010)
    turned("belt end", (-W, B0 + .1, BELT - .06), (1, 0, 0), [(0, .06), (2 * W, .06)], belt_, .008, 24)
    n = int((B1 - B0 - .3) / RIB)
    ribs = kit.mesh("belt ribs", merge([cuboid((-W + .01, W - .01), (B0 + .25 + i * RIB, B0 + .25 + i * RIB + .022), (BELT - .005, BELT + .006)) for i in range(n)]), T("rib", "#38343a", "#2a272c"), False)
    ribs.visible_shadow = False
    for s in (1, -1):
        x = tuple(sorted((s * (W + .012), s * (W + .10))))
        box("belt side", x, (B0, B1), (BELT - .20, BELT + .045), rail)
        studs("belt bolts", [(s * (W + .10), y, BELT - .08) for y in np.arange(B0 + .3, B1, .55)], .022, steel, .004)
        for y in (-2.45, -.85, .75, 2.35, 3.95):
            a = tuple(sorted((s * (W + .015), s * (W + .145))))
            box("belt leg", a, (y - .09, y + .09), (.03, BELT - .205), rail, .010)
            box("belt foot", tuple(sorted((s * (W - .02), s * (W + .20)))), (y - .15, y + .15), (0, .03), rail, .008)
            turned("belt knob", (s * (W + .10), y, BELT - .10), (s, 0, 0), [(0, .07), (.04, .07), (.05, .05), (.051, .01)], steel, .006, 28, (1,))
            if s > 0:
                h = root("leg stripes", (W + .1455, y, 0), math.pi / 2)
                gather(h, lambda: hazard("leg stripes", -.085, .085, .06, BELT - .22, 0, .13))
    # The dish washer they come out of.
    m0, m1, mw, mh = 4.55, Y1, .95, 3.05
    blocks("washer", [((-mw, -W - .14), (m0, m1), (0, mh)), ((W + .14, mw), (m0, m1), (0, mh)), ((-W - .1395, W + .1395), (m0, m1), (2.92, mh))], steel, .014)
    box("washer dark", (-W - .14, W + .14), (m0 + .5, m0 + .52), (BELT + .05, 2.92), kit.flat("washer dark", hexc("#2a2226")), 0)
    blocks("washer flaps", [((-W - .12 + i * .16, -W + .02 + i * .16), (m0 + .06, m0 + .075), (2.45 + .05 * (i % 2), 2.91)) for i in range(9)], dark, .008)
    gather(root("washer stripes", (0, m0 - .001, 0)), lambda: hazard("washer stripes", W + .15, mw - .01, .75, 2.6, 0, .24))

    # Stove line with big pots, the hood over it.
    sx, sy = (X0 + .02, -1.45), (-4.6, .75)
    box("stove", sx, sy, (.08, 1.02), steel)
    box("stove top", (sx[0], sx[1] + .05), (sy[0] - .03, sy[1] + .03), (1.021, 1.08), T("stove top", "#d2cfd0", "#8f8b92"))
    for i, y in enumerate((-4.2, -3.1, -2.0, -.9, .2)):
        box("stove door", (sx[1] + .001, sx[1] + .03), (y - .48, y + .48), (.16, .72), rail, .010)
        box("stove grip", (sx[1] + .031, sx[1] + .07), (y - .3, y + .3), (.62, .66), dark, .006)
        for d in (-.25, .25):
            turned("stove knob", (sx[1], y + d, .87), (1, 0, 0), [(0, .055), (.045, .05), (.046, .01)], T("knob red", "#c8402e"), .006, 24)
    pots = [pot("big pot", .46, .70, (-2.2, -2.75, 1.08)), pot("big pot", .40, .60, (-2.2, -1.55, 1.08)), pot("big pot", .30, .42, (-2.15, -.3, 1.08))]
    solid("spoon", tube([(-2.2, -2.85, 1.6, .03, .012), (-2.2, -2.45, 1.92, .025, .012), (-2.2, -2.18, 2.14, .032, .012)], 16, 12), T("wood", "#a8683a"), .006)
    hood = [(X0 + .02, 2.55), (-1.35, 2.55), (-1.35, 2.72), (-2.0, 3.35), (-2.0, H), (X0 + .02, H)]
    o = kit.mesh("hood", ([(x, y, z) for y in (-4.8, .5) for x, z in hood], [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]), steel, False)
    kit.edges(o, .014)
    blocks("hood slats", [((-2.6, -1.6), (y, y + .05), (2.53, 2.549)) for y in np.arange(-4.6, .4, .16)], dark, 0)
    # Rail with skimmers on the left wall, behind the first robot.
    solid("rail", tube([(X0 + .10, 1.15, 2.72, .016, .016), (X0 + .10, 2.45, 2.72, .016, .016)], 4, 12), dark, .006)
    for i, y in enumerate((1.3, 1.62, 1.94, 2.26)):
        solid("skimmer", tube([(X0 + .11, y, 2.70, .012, .012), (X0 + .11, y, 2.25, .012, .012)], 4, 10), steel, .005)
        turned("skimmer pan", (X0 + .10, y, 2.16), (1, 0, 0), [(0, .10), (.03, .11), (.03, .09), (.012, .02)], steel, .006, 32)
        studs("skimmer holes", [(X0 + .125, y + .045 * math.sin(a), 2.16 + .045 * math.cos(a)) for a in np.linspace(0, 6.28, 6, endpoint=False)], .010, dark, 0)
    # Pipes and lamps.
    pipe("air pipe", [(X0 + .3, .9, 1.2), (X0 + .3, .9, 3.62), (X0 + .3, 5.25, 3.62), (X1, 5.25, 3.62)], .10, dark, .010, .3)
    pipe("air pipe", [(X0 + .6, .9, H), (X0 + .6, .9, 3.80), (X0 + .6, 5.0, 3.80), (X1, 5.0, 3.80)], .15, rail, .012, .4)
    for at, r in (((-1.35, -.55, 3.15), .42), ((-1.2, 2.2, 3.12), .40), ((-.9, 4.35, 3.4), .36)):
        hanging_lamp(at, r, H)

    # Fruit table at the end of the belt, two carts of trays, a plant on the wall.
    table = root("fruit table", (-.75, -3.85, 0))

    def fruit():
        bench("fruit table", 1.15, 1.2, .98)
        turned("fruit bowl", (.28, .35, .981), UP, [(0, .10), (.015, .11), (.13, .23), (.145, .235), (.145, .215), (.10, .18)], T("bowl", "#f2f0ea", "#b3aeb0"), .006, 48, (3,))
        for x, y, z in ((.18, .28, 1.13), (.34, .25, 1.13), (.40, .40, 1.13), (.27, .36, 1.19)):
            solid("apple", ball((x, y, z), (.075, .075, .068)), T("apple", "#d8392c", "#8f2420"), .005)
            solid("stalk", tube([(x, y, z + .06, .007, .007), (x + .01, y, z + .09, .007, .007)], 3, 8), dark, .002)
        for k in range(3):
            solid("banana", tube([(.10 + k * .035, .52 - k * .03, 1.10, .012, .012), (.08 + k * .035, .43 - k * .03, 1.18, .028, .028), (.09 + k * .035, .33 - k * .03, 1.22, .028, .028), (.13 + k * .035, .24 - k * .03, 1.22, .010, .010)], 16, 10), T("banana", "#f2c531", "#a8801c"), .005)
        # A checked cloth over the corner of the table.
        v, f, zone = [], [], []
        path = [(-.28, .985), (-.40, .985), (-.583, .985), (-.587, .90), (-.587, .52)]
        long = [0]
        for p, q in zip(path, path[1:]):
            long.append(long[-1] + math.dist(p, q))
        rows, cols, size = int(long[-1] / .055), 8, .055
        for i in range(rows + 1):
            x, z = (-float(np.interp(i * size, long, [p[k] for p in path])) if k == 0 else float(np.interp(i * size, long, [p[k] for p in path])) for k in (0, 1))
            v += [(x + (.010 * math.sin(j * 1.9) ** 2 if z < .9 else 0), -.38 + j * size + (.012 * math.sin(j * 1.3) if z < .9 else 0), z) for j in range(cols + 1)]
        cells = [(i, j) for i in range(rows) for j in range(cols)]
        for name, c, d, want in (("cloth white", "#f4ece0", "#b8aaa4", (0,)), ("cloth pink", "#e58f86", "#a8605c", (1,)), ("cloth red", "#c73a34", "#842624", (2,))):
            kit.mesh(name, (v, [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i, j in cells if i % 2 + j % 2 in want]), T(name, c, d), False)
        edge = [v[i * 9] for i in range(rows + 1)] + v[rows * 9:rows * 9 + 9] + [v[i * 9 + 8] for i in range(rows, -1, -1)] + v[8::-1]
        kit.mesh("cloth line", tube([(*p, .004, .004) for p in edge], 120, 6, (.4, .5, .7)), kit.flat("line", kit.INK, glow=True)).visible_shadow = False
    gather(table, fruit)

    def cart():
        W_, D = .34, .30
        for z in (.16, .62):
            box("cart shelf", (-W_, W_), (-D, D), (z, z + .035), steel, .009)
        for x in (-W_, W_):
            solid("cart frame", tube([(x, -D, .12, .018, .018), (x, -D, 1.0, .018, .018), (x, -D + .06, 1.12, .018, .018), (x, D - .06, 1.12, .018, .018), (x, D, 1.0, .018, .018), (x, D, .12, .018, .018)], 40, 12, (1, 0, 0)), steel, .006)
            for y in (-D, D):
                turned("cart wheel", (x - .02, y, .06), (1, 0, 0), [(0, .035), (0, .06), (.04, .06), (.04, .035)], dark, .006, 28)
        for z0, n_ in ((.20, 13), (.66, 17)):
            blocks("cart trays", [((-.27, .27), (-.21, .21), (z0 + i * .030, z0 + i * .030 + .017)) for i in range(n_)], T("tray", "#c3c2c6", "#7f7d86"), .007)
            blocks("cart trays between", [((-.25, .25), (-.19, .19), (z0, z0 + n_ * .030 - .014))], T("tray low", "#77747e", "#55525c"), 0)
    carts = [root("cart", (2.0, .55, 0), .55), root("cart", (1.75, 2.75, 0), .35)]
    for c in carts:
        gather(c, cart)
    box("plant shelf", (1.0, 1.7), (Y1 - .32, Y1 - .012), (3.2, 3.25), steel, .008)
    turned("plant pot", (1.3, Y1 - .17, 3.251), UP, [(0, .10), (.17, .14), (.20, .14), (.20, .11)], T("clay", "#b9764c"), .007, 32, (1,))
    rnd = np.random.default_rng(5)
    leaves = []
    for k in range(16):
        x, dx = 1.3, (k - 7.5) * .045
        for j in range(3 + k % 3):
            z = 3.50 - j * .13 - .07 * (k % 2)
            c = Vector((x + dx * (1 + j * .35), Y1 - .36 - .02 * (k % 3), z))
            leaves.append(ball(c, (.055, .02, .075), Matrix.Rotation(rnd.uniform(-.7, .7), 4, "Y")))
    solid("plant leaves", merge(leaves), T("leaf", "#5c9a3c", "#3c6a2a"), .006).visible_shadow = False
    spots = [(0, y, BELT + .006) for y in (-2.5, -.5, 1.5, 3.4)]
    trays = [tray("tray", (x, y - .52, BELT + 1.02)) for x, y, _ in spots]
    finish("lab kitchen", old, ("room", "air pipe", "hood", "rail", "skimmer"))
    return dict(spots=spots, trays=trays, belt=ribs, pots=pots, carts=carts)
