"""Marcel's small kitchen (scenes 1, 3, 17). Metres; the usual camera stands at -Y and looks to +Y.

Room: x -2.1 (window) to 2.75, y -3.4 to 2.3, ceiling 2.28. Free floor: x -1.0 to 1.9, y -3.2 to 1.6; from x 2.2 on the TV sideboard needs y -2.0 to -0.5.
Cameras may look anywhere; the room throws no shadow, so any sun reaches in. The usual one: eye (-.6, -3.2, 1.05), lens 37, level.
Morning: kit.stage(bg="#dba876"), kit.sun(home.SUN, 3); the light from the window is painted on floor, walls and cupboard.
Evening: kit.stage(bg="#2b1c26", night=home.EVENING), same sun; then the table is laid at (-.35, .10) for five, jug and fruit stand on the sill, and the ceiling is mended.

build(tv=(pictures,)) returns, all of them objects to move, or to switch with show(object, on, frame):
  table (empty; the cloth and, in the morning, jug and fruit go with it; for the view from the sill move it to y 1.2), jug, fruit
  chairs [2, evening 5: Marcel, the girl, Windman, Primm, Pho-boman] (the sitter faces the chair's own -Y, seat .46 high), supper, bowls, pot, lid (evening, on the table)
  fridge (stands at (2.24, 2.0), door to -Y; for 01e bring it to (.62, .15), turn z -.25), invitation, drawing (on its door, drawing hidden in the morning)
  screens (TV pictures 4:3: show one, hide the rest), tv, phone, handset (shake them when it rings), door (hinge, turn z to 1.5 to open)
  cracks (hidden), rubble (plaster on the floor, hidden), crumbs [10 lumps waiting at the hole, hidden; let them fall], mend (board over the hole, evening)
  sill: point on the window sill to stand on, hole: middle of the cracks under the ceiling."""
import math
import random
from pathlib import Path

import bpy
import kit
from kit import ball, box, hexc, tube
from mathutils import Vector

PICS = Path(__file__).parent / "home"
SUN = (.60, .52, -.60)
EVENING = ((1.0, .80, .62), (.47, .30, .30), (.47, .30, .30))                  # lit, moon (none here: the same as shade), shade
X0, X1, Y0, Y1, H = -2.1, 2.75, -3.4, 2.3, 2.28
W0, W1, WZ0, WZ1 = -.5, 1.35, .93, 2.06                                        # window opening: y, z


# ---------- helpers, also used by cafe.py ----------

def tone(name, lit, dark=None):
    return bpy.data.materials.get(name) or kit.toon(name, hexc(lit), hexc(dark) if dark else None)


def plain(name, c, glow=False):
    return bpy.data.materials.get(name) or kit.flat(name, hexc(c), glow)


def show(o, on, frame=None):
    """Switch a thing with all its parts on or off, from a frame on if given."""
    for p in (o, *o.children_recursive):
        p.hide_render = not on
        if frame is not None:
            p.keyframe_insert("hide_render", frame=frame)


def group(name, make, at=(0, 0, 0), turn=0.0, parent=None):
    """Everything that make() builds round the origin, hung on one empty."""
    old = set(bpy.data.objects)
    make()
    base = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(base)
    for o in set(bpy.data.objects) - old - {base}:
        if not o.parent:
            o.parent = base
    base.location, base.rotation_euler.z, base.parent = at, turn, parent
    return base


def join(geos):
    v, f = [], []
    for a, b in geos:
        f += [tuple(i + len(v) for i in q) for q in b]
        v += a
    return v, f


def solid(rows, m=32, at=(0, 0), eps=.003):
    """Upright turned thing with crisp corners: rows (z, half width x, half depth y, power 2 = round ... 8 = square)."""
    rows = [(r + (r[1], 2))[:4] if len(r) == 2 else (*r, 2)[:4] for r in rows]
    fine = []
    for i, r in enumerate(rows):
        for q in ([rows[i - 1]] if i else []) + [None] + rows[i + 1:i + 2]:
            if q is None:
                fine.append(r) if i in (0, len(rows) - 1) else None
                continue
            d = math.dist(r[:3], q[:3])
            t = min(.45, eps / max(d, 1e-6))
            fine.append(tuple(a + (b - a) * t for a, b in zip(r, q)))
    out = []
    for z, rx, ry, p in fine:
        out.append([(at[0] + max(rx, 1e-4) * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)), at[1] + max(ry, 1e-4) * math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)), z)
                    for a in (2 * math.pi * (k + .5) / m for k in range(m))])
    return kit.rings(out)


def inked(name, geo, mat, width=.006):
    o = kit.mesh(name, geo, mat)
    kit.ink_outline(o, width)
    return o


def patches(name, polys, mat):
    """Flat polygons in one mesh: lines on a floor, light on a wall."""
    v, f = [], []
    for p in polys:
        f.append(tuple(range(len(v), len(v) + len(p))))
        v += p
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    o.visible_shadow = False
    return o


def facing(polys, way):
    """Turn polygons so that their front looks `way`: the light depends on it."""
    out = []
    for p in polys:
        n = (Vector(p[1]) - Vector(p[0])).cross(Vector(p[2]) - Vector(p[1]))
        out.append(p if n.dot(Vector(way)) > 0 else p[::-1])
    return out


def chair(name, wood):
    """Wooden chair; the sitter faces -Y, seat .46 high."""
    def make():
        legs = [tube([(s * .15, y * .8, .44, .02, .02), (s * .185, y, .0, .016, .016)], 6, 10) for s in (1, -1) for y in (-.17, .17)]
        rungs = [tube([(s * .172, -.155, .20, .011, .011), (s * .172, .155, .20, .011, .011)], 4, 8) for s in (1, -1)] + [tube([(-.172, 0, .20, .011, .011), (.172, 0, .20, .011, .011)], 4, 8, (0, 1, 0))]
        back = [tube([(s * .175, .165, .44, .02, .02), (s * .19, .20, .68, .018, .018), (s * .195, .245, .88, .016, .016)], 8, 10) for s in (1, -1)]
        bars = [tube([(x, .172, .45, .011, .011), (x * 1.08, .205, .68, .011, .011), (x * 1.1, .24, .87, .011, .011)], 6, 8) for x in (-.095, -.032, .032, .095)]
        rail = tube([(-.215, .235, .89, .042, .016), (0, .255, .915, .055, .016), (.215, .235, .89, .042, .016)], 12, 14, (0, 0, 1))
        for part in (join(legs + rungs + back + bars), rail, solid([(.435, .20, .195, 4), (.445, .212, .205, 4), (.465, .212, .205, 4)], 40)):
            inked("chair", part, wood, .006)
    return group(name, make)


def plant(leaf, pot, soil, vines, seed=2, size=.05):
    """Hanging plant in a clay pot, round the origin; vines: (angle, reach, drop)."""
    inked("pot", solid([(0, .075), (.12, .10), (.12, .112), (.16, .112), (.16, .095), (.145, .095)]), pot, .005)
    kit.mesh("soil", solid([(.143, .094), (.147, .094)], 20), soil)
    rnd, leaves, stems = random.Random(seed), [], []
    spots = [((.13 * k ** .5 * math.cos(k * 2.4) / 2.6, .13 * k ** .5 * math.sin(k * 2.4) / 2.6, .22 + .10 * rnd.random() + .06 * (k < 8)), k * 2.4) for k in range(20)]
    for a, reach, drop in vines:
        pts = [(math.cos(a) * reach * t ** .5, math.sin(a) * reach * t ** .5, .17 + .06 * math.sin(math.pi * min(t * 2, 1)) - drop * t * t) for t in [i / 8 for i in range(9)]]
        stems.append(tube([(*p, .005, .005) for p in pts], 16, 6, (.3, .9, .2)))
        spots += [((p[0] + .02 * (-1) ** i, p[1], p[2]), a + (-1) ** i * .9) for i, p in enumerate(pts) if i > 1]
    inked("stems", join(stems), leaf, .003)
    for (x, y, z), a in spots:
        s = size * rnd.uniform(.85, 1.2)
        u, down = Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, -1))
        p = [Vector((x, y, z)) + u * s * k + down * s * q for k, q in ((0, 0), (.5, .12), (1.1, .6), (1.7, 1.5))]
        leaves.append(tube([(*p[0], s * .2, .006), (*p[1], s * .75, .008), (*p[2], s * .6, .007), (*p[3], s * .08, .004)], 8, 10, (-u.y, u.x, 0)))
    inked("leaves", join(leaves), leaf, .004)


def bowl(clay, band, soup, r=.085, h=.075):
    """Bowl of soup, round the origin."""
    inked("bowl", solid([(0, r * .5), (.01, r * .5), (.012, r * .62), (h * .55, r * .93), (h, r), (h, r * .93), (h * .8, r * .88)]), clay, .004)
    kit.mesh("band", solid([(h * .56, r * .935 + .003), (h * .76, r * .967 + .003)], 32), band)
    kit.mesh("soup", solid([(h * .8, r * .9), (h * .84, r * .9)], 32), soup)


# ---------- the kitchen ----------

def build(tv=(PICS / "tv.png",)):
    evening = kit.NIGHT is not None
    T = lambda n, c, d=None: tone("home." + n, c, d)
    F = lambda n, c, glow=False: plain("home." + n, c, glow)
    old, out = set(bpy.data.objects), {}
    wall, dado, floor_, ceil = T("wall", "#dcaa78", "#bb875e"), T("dado", "#858553", "#64663f"), T("floor", "#bf6a3f", "#8f4630"), T("ceiling", "#c18a58", "#c18a58")
    wood, frame, dark = T("wood", "#b8703a", "#87492a"), T("frame", "#a4622f", "#7c4426"), T("dark", "#4a3a36", "#2f2424")
    cream, white, steel, brass = T("cream", "#f2e4c8", "#c9b096"), T("white", "#fbf5e8", "#cdbba8"), T("steel", "#b9bac0", "#74757f"), T("brass", "#d9a035", "#94601f")
    blue, red, leaf = T("blue", "#5b7fc4", "#40548f"), T("red", "#d2432f", "#8f2a26"), T("leaf", "#6f9a3a", "#456a2c")

    # Shell. Lines lie a few millimetres in front of what they are drawn on.
    box("floor", (X0, X1), (Y0, Y1), (-.2, 0), floor_, 0)
    line = lambda a, b, w, n: facing([[tuple(Vector(a) - Vector(w)), tuple(Vector(b) - Vector(w)), tuple(Vector(b) + Vector(w)), tuple(Vector(a) + Vector(w))]], n)[0]
    span = lambda a, b, step: [a + step * k for k in range(1, math.ceil((b - a) / step - .01))]
    patches("floor lines", [line((x, Y0, .006), (x, Y1, .006), (.006, 0, 0), (0, 0, 1)) for x in span(X0, X1, .33)] + [line((X0, y, .006), (X1, y, .006), (0, .006, 0), (0, 0, 1)) for y in span(Y0, Y1, .33)], F("floor line", "#96502f"))
    box("ceiling", (X0, X1), (Y0, Y1), (H, H + .2), ceil, 0)
    patches("ceiling lines", [line((X0, y, H - .004), (X1, y, H - .004), (0, .006, 0), (0, 0, -1)) for y in span(Y0, Y1, .19)], F("ceiling line", "#7d4d2c"))
    box("back wall", (X0, X1), (Y1, Y1 + .2), (0, H), wall, 0)
    box("front wall", (X0, X1), (Y0 - .2, Y0), (0, H), wall, 0)
    box("right wall", (X1, X1 + .2), (Y0, Y1), (0, H), wall, 0)
    for y, z in (((Y0, W0), (0, H)), ((W1, Y1), (0, H)), ((W0, W1), (0, WZ0 - .04)), ((W0, W1), (WZ1, H))):
        box("window wall", (X0 - .3, X0), y, z, wall, 0)
    D, G = .82, F("groove", "#5a5c38")                                            # green boards
    box("dado", (X0 + .02, X1 - .02), (Y1 - .02, Y1), (0, D), dado, 0)
    box("dado", (X0 + .02, X1 - .02), (Y0, Y0 + .02), (0, D), dado, 0)
    box("dado", (X0, X0 + .02), (Y0, Y1), (0, D), dado, 0)
    box("dado", (X1 - .02, X1), (Y0, Y1), (0, D), dado, 0)
    grooves = [line((x, y, .1), (x, y, D), (.005, 0, 0), (0, n, 0)) for y, n in ((Y1 - .027, -1), (Y0 + .027, 1)) for x in span(X0, X1, .16)]
    grooves += [line((x, y, .1), (x, y, D), (0, .005, 0), (n, 0, 0)) for x, n in ((X0 + .027, 1), (X1 - .027, -1)) for y in span(Y0, Y1, .16)]
    patches("grooves", grooves, G)
    for z, d in (((0, .1), .035), ((D, D + .035), .04)):
        for x, y in (((X0 + d, X1 - d), (Y1 - d, Y1)), ((X0 + d, X1 - d), (Y0, Y0 + d)), ((X0, X0 + d), (Y0, Y1)), ((X1 - d, X1), (Y0, Y1))):
            box("rail", x, y, z, dado, .008)
    for x, y in ((X0, Y1), (X1, Y1), (X1, Y0), (X0, Y0)):                         # ink where walls meet
        box("corner", (x - .005, x + .005), (y - .005, y + .005), (D, H), F("ink", "#1c1210"), 0)

    # Window with a deep sill, and the street behind it bent round it.
    box("sill", (X0 - .27, X0 + .10), (W0 - .14, W1 + .14), (WZ0 - .04, WZ0), wood, .006)
    for y, z in (((W0 - .1, W0), (WZ0, WZ1 + .1)), ((W1, W1 + .1), (WZ0, WZ1 + .1)), ((W0, W1), (WZ1, WZ1 + .1))):
        box("casing", (X0, X0 + .035), y, z, frame, .010)
    for y, z in (((W0, W0 + .02), (WZ0, WZ1)), ((W1 - .02, W1), (WZ0, WZ1)), ((W0 + .02, W1 - .02), (WZ1 - .02, WZ1))):
        box("lining", (X0 - .29, X0 - .002), y, z, frame, .008)
    mid, panes = (W0 + W1) / 2, []
    for a, b in ((W0 + .02, mid), (mid, W1 - .02)):
        b0, b1, z0, z1 = a + .055, b - .055, WZ0 + .065, WZ1 - .08
        for y, z in (((a, b0), (WZ0, WZ1 - .02)), ((b1, b), (WZ0, WZ1 - .02)), ((b0, b1), (WZ0, z0)), ((b0, b1), (z1, WZ1 - .02))):
            box("sash", (X0 - .29, X0 - .23), y, z, frame, .008)
        c = (b0 + b1) / 2
        box("bar", (X0 - .275, X0 - .245), (c - .016, c + .016), (z0, z1), frame, .006)
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            box("bar", (X0 - .272, X0 - .248), (b0, b1), (z - .016, z + .016), frame, .006)
        panes += [(y0, y1, z0 + (z1 - z0) * k / 3 + .016, z0 + (z1 - z0) * (k + 1) / 3 - .016) for y0, y1 in ((b0, c - .016), (c + .016, b1)) for k in range(3)]
    kit.mesh("latch", ball((X0 - .215, mid, 1.45), (.016, .016, .04)), brass)
    view = kit.picture("view", (0, 1), (0, 1), 0, PICS / ("view_evening.png" if evening else "view_day.png"))
    n, R = 24, 3.3
    arc = [(X0 - .3 - R * math.sin(math.pi * k / n), .4 + R * math.cos(math.pi * k / n)) for k in range(n + 1)]
    view.data.clear_geometry()
    view.data.from_pydata([(x, y, z) for z in (-.95, 2.95) for x, y in arc], [], [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)])
    uv = view.data.uv_layers.new()
    for loop in view.data.loops:
        k, top = loop.vertex_index % (n + 1), loop.vertex_index // (n + 1)
        uv.data[loop.index].uv = (1 - abs(1 - 2 * k / n), top)

    # Morning light, painted: every pane thrown along the light onto floor, wall and boards.
    if not evening:
        def thrown(d, axis, level, lo, hi):
            """Panes along direction d onto the plane axis = level, cut off at the corners lo and hi."""
            res = []
            for y0, y1, z0, z1 in panes:
                p = []
                for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1)):
                    o = Vector((X0 - .25, y, z))
                    p.append(o + Vector(d) * ((level - o[axis]) / d[axis]))
                for k in {0, 1, 2} - {axis}:
                    for s, edge in ((1, lo[k]), (-1, hi[k])):
                        q = []
                        for a, b in zip(p, p[1:] + p[:1]):
                            u, w = s * (a[k] - edge), s * (b[k] - edge)
                            if u >= 0:
                                q.append(a)
                            if u * w < 0:
                                q.append(a.lerp(b, u / (u - w)))
                        p = q
                        if len(p) < 3:
                            break
                    if len(p) < 3:
                        break
                else:
                    res.append([tuple(c) for c in p])
            return res
        low, high = (.62, 1.0, -.24), (.80, .13, -.50)
        a, b = Vector((X0 + .05, Y0, 0)), Vector((X1, Y1 - .05, H))
        lit = lambda n_, polys, way, c, d: patches(n_, facing(polys, way), T(n_, c, d))
        lit("light wall", thrown(low, 1, Y1 - .004, (X0, 0, D + .035), (-.75, 0, H)), (0, -1, 0), "#f8d98c", "#bb875e")
        lit("light dado", thrown(low, 1, Y1 - .024, (X0, 0, .1), (-.75, 0, D)), (0, -1, 0), "#c3b263", "#64663f")
        lit("light floor", thrown(high, 2, .003, a, b), (0, 0, 1), "#f0ae5c", "#8f4630")

    # Along the back wall: cupboard, cooker, fridge; tiles and shelf above, the telephone beside them where no guest hides it.
    box("tiles", (.40, X1), (Y1 - .012, Y1), (.86, 1.47), T("tiles", "#ecd3ac", "#c09a78"), .008)
    patches("tile lines", [line((x, Y1 - .018, .9), (x, Y1 - .018, 1.465), (.004, 0, 0), (0, -1, 0)) for x in span(.40, X1, .145)] + [line((.405, Y1 - .018, z), (X1, Y1 - .018, z), (0, 0, .004), (0, -1, 0)) for z in (1.035, 1.18, 1.325)], F("tile line", "#c79f77"))
    front = 1.72
    box("cupboard", (.36, 1.18), (front, Y1 - .045), (.09, .86), dado)
    box("plinth", (.39, 1.17), (front + .05, Y1 - .045), (0, .09), dark, 0)
    box("worktop", (.33, 1.19), (front - .04, Y1 - .014), (.86, .90), wood)
    for a, b in ((.40, .765), (.775, 1.14)):
        box("drawer", (a, b), (front - .018, front), (.67, .83), dado, .009)
        box("cupboard door", (a, b), (front - .018, front), (.13, .65), dado, .009)
        box("panel", (a + .06, b - .06), (front - .026, front - .018), (.19, .59), dado, .007)
        inked("knob", ball(((a + b) / 2, front - .035, .75), (.016, .018, .016)), brass, .004)
        inked("knob", ball((b - .03 if a < .5 else a + .03, front - .035, .55), (.016, .018, .016)), brass, .004)

    def crock():
        inked("crock", solid([(0, .055), (.13, .058), (.13, .05), (.12, .05)]), white, .004)
        kit.mesh("ring", solid([(.095, .0595), (.108, .0597)]), blue)
        for x, y, lean, w in ((-.02, .01, -.14, .024), (.015, -.01, .05, .028), (.03, .02, .22, .02)):
            inked("spoon", join([tube([(x, y, .09, .007, .007), (x + lean * .15, y, .24, .007, .007)], 4, 8), ball((x + lean * .20, y, .27), (w, .008, .04))]), wood, .004)
    group("crock", crock, (.58, 1.98, .90))

    def moka():
        inked("moka", solid([(0, .05), (.075, .042), (.085, .038), (.095, .042), (.175, .052), (.18, .054), (.2, .02)], 8), steel, .004)
        inked("moka knob", ball((0, 0, .212), (.013, .013, .013)), dark, .003)
        inked("moka handle", tube([(.045, 0, .165, .009, .009), (.09, 0, .16, .010, .010), (.085, 0, .085, .009, .009)], 10, 8, (0, 1, 0)), dark, .004)
    group("moka", moka, (.93, 1.96, .90))

    def cooker():
        box("cooker", (-.29, .29), (-.29, .27), (.05, .88), cream)
        box("cooker foot", (-.27, .27), (-.25, .25), (0, .05), dark, 0)
        box("hob", (-.28, .28), (-.26, .26), (.88, .895), dark, .007)
        for x in (-.13, .13):
            for y in (-.12, .12):
                inked("burner", solid([(.895, .065), (.915, .065)], 20, (x, y)), dark, .005)
        for k in range(4):
            inked("cooker knob", tube([(-.18 + k * .12, -.29, .80, .028, .028), (-.18 + k * .12, -.315, .80, .025, .025)], 6, 20), dark, .004)
        box("oven", (-.255, .255), (-.31, -.29), (.12, .71), cream, .009)
        box("oven glass", (-.18, .18), (-.318, -.31), (.24, .54), dark, .008)
        inked("oven bar", tube([(-.22, -.35, .655, .012, .012), (.22, -.35, .655, .012, .012)], 6, 12, (0, 1, 0)), steel, .004)
        for x in (-.2, .2):
            box("oven bar foot", (x - .012, x + .012), (-.345, -.31), (.645, .665), steel, 0)
        box("towel", (-.09, .12), (-.374, -.364), (.36, .67), white, .007)
        patches("towel stripes", [line((x, -.380, .365), (x, -.380, .665), (.007, 0, 0), (0, -1, 0)) for x in (-.06, -.03, .06, .09)] + [line((-.085, -.383, z), (.115, -.383, z), (0, 0, .007), (0, -1, 0)) for z in (.40, .43, .60)], red)
    group("cooker", cooker, (1.49, 2.01, 0))

    round_ = lambda x0, x1, z0, z1, r: [(cx + r * math.cos(a), cz + r * math.sin(a)) for cx, cz, q in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 1), (x0 + r, z0 + r, 2), (x1 - r, z0 + r, 3)) for a in [math.pi / 2 * (q + k / 5) for k in range(6)]]

    def sheet_(name, x, z, picture, pins):
        def make():
            box("paper back", (x[0], x[1]), (-.335, -.331), z, white, .006)
            kit.picture(name + " picture", (x[0] + .003, x[1] - .003), (z[0] + .003, z[1] - .003), -.339, PICS / picture)
            for (px, pz), c in pins:
                inked("magnet", ball((px, -.343, pz), (.016, .010, .016)), T("magnet" + c, c), .004)
        return group(name, make)

    def fridge():
        shell = T("fridge", "#f5ead6", "#c9b49c")
        kit.slab("fridge body", round_(-.32, .32, .05, 1.72, .07), (-.27, .27), shell)
        kit.slab("fridge top door", round_(-.32, .32, .69, 1.72, .07), (-.33, -.275), shell)
        kit.slab("fridge low door", round_(-.32, .32, .06, .68, .03), (-.33, -.275), shell)
        box("fridge foot", (-.28, .28), (-.24, .24), (0, .05), dark, 0)
        inked("handle", tube([(-.27, -.332, 1.10, .011, .011), (-.27, -.366, 1.07, .013, .013), (-.27, -.366, .82, .013, .013), (-.27, -.332, .79, .011, .011)], 18, 12), steel, .004)
        inked("handle", tube([(-.28, -.332, .60, .011, .011), (-.25, -.366, .60, .013, .013), (-.08, -.366, .60, .013, .013), (-.05, -.332, .60, .011, .011)], 18, 12, (0, 0, 1)), steel, .004)
        out["invitation"] = sheet_("invitation", (-.17, .20), (1.16, 1.598), "invitation.png", [((-.15, 1.578), "#3567c4"), ((.18, 1.578), "#d2432f"), ((-.15, 1.18), "#e8b52a"), ((.18, 1.18), "#4f9a3e")])
        out["drawing"] = sheet_("drawing", (-.21, .29), (1.19, 1.565), "drawing.png", [((.04, 1.55), "#d2432f")])
    out["fridge"] = group("fridge", fridge, (2.24, 2.0, 0))
    show(out["invitation" if evening else "drawing"], False)

    box("shelf", (.62, 1.80), (Y1 - .24, Y1), (1.68, 1.715), wood)
    for x in (.74, 1.68):
        o = kit.mesh("bracket", ([(x + s * .018, y, z) for s in (-1, 1) for y, z in ((Y1 - .19, 1.674), (Y1 - .002, 1.674), (Y1 - .002, 1.50), (Y1 - .05, 1.52), (Y1 - .08, 1.62))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]), wood, False)
        kit.edges(o, .009)
    for x, h, c in ((.78, .17, "#fbf5e8"), (.95, .22, "#f0c052"), (1.12, .16, "#5b3524")):
        def jar():
            inked("jar", solid([(0, .062), (.01, .068), (h * .85, .068), (h * .95, .052), (h, .052)]), T("jar", "#dfe0cf", "#ab9f8a"), .005)
            kit.mesh("jar food", solid([(.015, .0705), (h * .62, .0705)]), T("food" + c, c))
            inked("jar lid", solid([(h, .058), (h + .025, .058)]), brass, .005)
        group("jar", jar, (x, Y1 - .12, 1.715))
    group("plant", lambda: plant(leaf, T("clay", "#c9653a", "#8f4228"), dark, [(-2.4, .20, .62), (-1.9, .16, .42), (-1.2, .17, .50), (-.5, .17, .25), (3.6, .17, .22)]), (1.42, Y1 - .13, 1.715))

    def phone():
        kit.slab("phone body", [(-.075, -.12), (.075, -.12), (.062, .07), (-.062, .07)], (-.075, 0), dark, .007)
        inked("dial", tube([(0, -.075, -.03, .052, .052), (0, -.092, -.03, .050, .050)], 6, 28), dark, .003)
        kit.mesh("dial ring", tube([(0, -.090, -.03, .044, .044), (0, -.096, -.03, .043, .043)], 6, 28), white)
        kit.mesh("dial middle", tube([(0, -.092, -.03, .022, .022), (0, -.101, -.03, .021, .021)], 6, 24), dark)
        for k in range(9):
            a = .5 + k * .62
            kit.mesh("dial hole", ball((.033 * math.cos(a), -.0985, -.03 + .033 * math.sin(a)), (.0062, .004, .0062)), dark)
        for s in (1, -1):
            box("cradle", (s * .045 - .011, s * .045 + .011), (-.07, -.02), (.07, .10), dark, .005)
        out["handset"] = group("handset", lambda: inked("handset", join([tube([(-.10, -.05, .085, .024, .024), (-.09, -.05, .12, .020, .020), (0, -.05, .135, .015, .015), (.09, -.05, .12, .020, .020), (.10, -.05, .085, .024, .024)], 22, 12, (0, 1, 0))]), dark, .005))
        inked("cord", tube([(-.10, -.04, .07, .006, .006), (-.125, -.03, -.08, .006, .006), (-.09, -.03, -.20, .006, .006), (-.03, -.03, -.13, .006, .006)], 20, 8, (0, 1, 0)), dark, .003)
    out["phone"] = group("phone", phone, (.27, Y1, 1.48))

    box("painting frame", (-1.84, -1.44), (Y1 - .035, Y1), (1.36, 1.84), frame)
    kit.picture("painting", (-1.80, -1.48), (1.40, 1.80), Y1 - .040, PICS / "painting.png")

    # Right wall: sideboard with the television; the light of the window falls on its front.
    box("sideboard", (X1 - .50, X1 - .045), (-1.98, -.50), (.08, .74), wood)
    box("sideboard top", (X1 - .53, X1 - .045), (-2.02, -.46), (.74, .775), wood)
    box("sideboard foot", (X1 - .46, X1 - .05), (-1.92, -.56), (0, .08), dark, 0)
    for a, b in ((-1.95, -1.245), (-1.235, -.53)):
        box("sideboard door", (X1 - .515, X1 - .50), (a, b), (.12, .70), wood, .009)
        inked("knob", ball((X1 - .53, b - .06 if a < -1.3 else a + .06, .45), (.018, .016, .016)), brass, .004)
    checks("runner", 6, 22, .06, (0, 0), 0, [T("runner0", "#f6e2cc", "#c9a58c"), T("runner1", "#e08a72", "#a85a4c"), T("runner2", "#c23c33", "#842823")]).location = (X1 - .29, -1.24, .784)
    n_tv = []

    def set_():
        box("tv", (-.37, .37), (-.19, .16), (.05, .58), T("tv wood", "#8f4a2a", "#5f2c1e"))
        for x in (-.28, .28):
            box("tv foot", (x - .03, x + .03), (-.15, .10), (0, .05), dark, .008)
        ring = lambda cx, cz, rx, rz, p, y: [(cx + rx * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)), y, cz + rz * math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a))) for a in (2 * math.pi * (k + .5) / 64 for k in range(64))]
        loops = [ring(-.09, .315, .262, .245, 24, -.192), ring(-.09, .315, .262, .245, 24, -.213), ring(-.09, .315, .238, .188, 5, -.213), ring(-.09, .315, .232, .182, 5, -.199)]
        v = [p for r in loops for p in r]
        kit.mesh("tv bezel", (v, [(i * 64 + k, i * 64 + (k + 1) % 64, (i + 1) * 64 + (k + 1) % 64, (i + 1) * 64 + k) for i in range(3) for k in range(64)]), cream, False)
        for r, w in ((loops[1], .006), (loops[2], .006)):
            c = [(*p, w, w) for p in r]
            kit.mesh("tv line", tube(c + c[:1], 130, 6, (0, 1, 0)), F("ink", "#1c1210")).visible_shadow = False
        for i, path in enumerate(tv):
            p = kit.picture("screen", (-.335, .155), (.122, .508), -.1995, path)
            p.hide_render = i > 0
            n_tv.append(p)
        box("tv panel", (.19, .345), (-.206, -.19), (.08, .55), dark, .007)
        for z in (.47, .36):
            inked("tv knob", tube([(.267, -.206, z, .036, .036), (.267, -.232, z, .032, .032)], 6, 24), steel, .005)
            box("tv mark", (.262, .272), (-.242, -.230), (z - .025, z + .025), dark, 0)
        for k in range(7):
            box("tv slit", (.21, .325), (-.212, -.206), (.105 + k * .026, .117 + k * .026), wood, 0)
    out["tv"] = group("tv", set_, (X1 - .27, -1.24, .79), -math.pi / 2)
    out["screens"] = n_tv
    group("vase", lambda: (inked("vase", solid([(0, .045), (.02, .06), (.10, .062), (.17, .042), (.20, .05), (.20, .04), (.19, .038)]), white, .005), kit.mesh("ring", solid([(.045, .0625), (.06, .0635)]), blue),
                           [inked("spoon", join([tube([(x, y, .14, .008, .008), (x * 2.2, y * 2, .32, .008, .008)], 4, 8), ball((x * 2.5, y * 2.3, .37), (.026, .026, .045))]), wood, .005) for x, y in ((.0, .022), (-.012, -.018), (.018, -.004))]), (X1 - .20, -.70, .775))

    def apples(bowl_r=.12):
        inked("fruit bowl", solid([(0, .06), (.012, .06), (.05, .10), (.085, bowl_r), (.085, bowl_r - .01), (.076, .10)]), white, .005)
        kit.mesh("ring", solid([(.062, .1105), (.072, .1165)]), blue)
        for k, (x, y, z, c) in enumerate(((-.05, -.03, .10, "#e8952c"), (.05, -.035, .10, "#d2432f"), (.0, .055, .10, "#d2432f"), (.005, -.005, .15, "#e0683a"))):
            inked("fruit", ball((x, y, z), (.042, .042, .039)), T("fruit" + c, c), .004)
    group("bowl of fruit", apples, (X1 - .42, -.66, .775))
    box("small shelf", (X1 - .22, X1), (-1.98, -1.70), (1.52, 1.55), wood)
    group("plant", lambda: plant(leaf, bpy.data.materials["home.clay"], dark, [(math.pi, .17, .55), (2.4, .16, .38), (3.9, .15, .62)], 5), (X1 - .12, -1.83, 1.55))

    # Door behind the usual camera.
    box("door frame", (.42, 1.42), (Y0, Y0 + .05), (0, 2.08), frame)
    def leaf_():
        box("door", (0, .84), (0, .035), (.01, 2.0), wood)
        for z in ((.15, .85), (1.0, 1.85)):
            box("door panel", (.12, .72), (.035, .043), z, wood, .008)
        inked("door knob", ball((.77, .07, .98), (.025, .03, .025)), brass, .005)
    out["door"] = group("door", leaf_, (.50, Y0 + .055, 0))
    room = set(bpy.data.objects) - old                                            # from here on: things that throw a shadow

    # Table, chairs.
    def table():
        for x in (-.37, .37):
            for y in (-.37, .37):
                box("table leg", (x - .032, x + .032), (y - .032, y + .032), (0, .71), wood)
        box("table top", (-.424, .424), (-.424, .424), (.71, .758), wood, 0)
        checks("cloth", 14, 14, .85 / 14, (4, 4), .035, [T("cloth0", "#fbf3e2", "#c9b7ae"), T("cloth1", "#a3b8dc", "#7d86b0"), T("cloth2", "#5f80c0", "#48588f")]).location.z = .770
    out["table"] = group("table", table, (-.35, .10, 0) if evening else (-1.58, .12, 0))
    out["chairs"] = []
    for x, y, a in ((-1.46, .42, 66), (-.92, -.46, 112), (-.72, .92, 0), (-.04, .94, -5), (.60, .30, -62)) if evening else ((-1.72, -.40, 186), (.10, .75, 60)):
        c = chair("chair", wood)
        c.location, c.rotation_euler.z = (x, y, 0), math.radians(a)
        out["chairs"].append(c)

    def jug():
        inked("jug", solid([(0, .05), (.03, .064), (.09, .064), (.15, .042), (.185, .05), (.185, .042), (.17, .036)]), white, .005)
        kit.mesh("ring", solid([(.10, .0615), (.112, .0575)]), blue)
        inked("jug handle", tube([(-.046, 0, .155, .008, .008), (-.095, 0, .15, .008, .008), (-.09, 0, .09, .008, .008), (-.056, 0, .06, .008, .008)], 14, 8, (0, 1, 0)), white, .004)
        rnd, stems, buds, green = random.Random(3), [], [], []
        for k in range(11):
            a, lean, up = k * 2.4, .05 + .10 * (k % 4) / 3, .27 + .10 * ((k * 5) % 7) / 6
            tip = Vector((math.cos(a) * lean * 1.5, math.sin(a) * lean * 1.5, .15 + up))
            stems.append(tube([(0, 0, .16, .004, .004), (tip.x * .5, tip.y * .5, .17 + up * .55, .004, .004), (*tip, .004, .004)], 8, 6, (.6, .8, 0)))
            for j in range(13):
                p = Vector((0, 0, .17)).lerp(tip, .45 + j * .045) + Vector([rnd.uniform(-.03, .03) for _ in range(3)])
                buds.append(ball(p, (.0145,) * 3))
            q = Vector((math.cos(a + 1.1) * (lean + .10), math.sin(a + 1.1) * (lean + .10), .19 + up * .45))
            green.append(tube([(0, 0, .17, .008, .004), (*(Vector((0, 0, .19)).lerp(q, .6)), .020, .005), (*q, .004, .003)], 8, 8, (-math.sin(a + 1.1), math.cos(a + 1.1), 0)))
        inked("mimosa green", join(stems + green), leaf, .003)
        inked("mimosa", join(buds), T("mimosa", "#fbd23a", "#e0a324"), .0035)
    on_table = None if evening else out["table"]
    out["jug"] = group("jug", jug, (X0 - .06, .95, WZ0) if evening else (-.19, .24, .776), 0, on_table)
    out["fruit"] = group("fruit", apples, (X0 - .06, .55, WZ0) if evening else (-.20, -.13, .776), 0, on_table)

    if evening:
        soup, green = T("soup", "#d9812a", "#a3551f"), T("herbs", "#4f8a3a", "#34602c")

        def supper():
            out["bowls"] = [group("bowl", lambda: bowl(white, blue, soup, .072, .062), (x, y, 0)) for x, y in ((-.31, .08), (-.20, -.27), (-.18, .30), (.10, .32), (.33, .22))]

            def pot():
                inked("pot", solid([(.012, .10), (.02, .108), (.13, .110), (.135, .116), (.142, .116), (.142, .102), (.115, .102)]), white, .005)
                kit.mesh("pot soup", solid([(.114, .103), (.120, .103)]), soup)
                for s in (1, -1):
                    inked("pot ear", tube([(s * .105, -.03, .115, .007, .007), (s * .14, -.022, .12, .007, .007), (s * .14, .022, .12, .007, .007), (s * .105, .03, .115, .007, .007)], 12, 8, (0, 0, 1)), dark, .004)
            out["pot"] = group("pot", pot, (.13, .02, 0))
            out["lid"] = group("lid", lambda: (inked("lid", solid([(0, .114), (.008, .114), (.03, .06), (.034, .02)]), white, .005), inked("lid knob", ball((0, 0, .046), (.018, .018, .014)), dark, .004)), (0, 0, .144), 0, out["pot"])
            show(out["lid"], False)
            inked("mat", solid([(0, .125), (.010, .125)]), T("mat", "#c9a052", "#8f6a30"), .004).location = (.13, .02, 0)
            inked("plate", solid([(0, .05), (.012, .085), (.016, .085), (.012, .07)]), white, .004).location = (-.03, -.27, 0)
            inked("herbs", join([ball((-.03 + .045 * math.cos(k * 2.4) * (k / 9) ** .5, -.27 + .045 * math.sin(k * 2.4) * (k / 9) ** .5, .025 + .012 * (k < 4)), (.022, .02, .014)) for k in range(10)]), green, .004)
            inked("dish", solid([(0, .025), (.022, .038), (.022, .03), (.018, .03)]), white, .004).location = (-.10, -.12, 0)
            kit.mesh("chili", solid([(.017, .031), (.0195, .031)]), red).location = (-.10, -.12, 0)
            for k in range(3):
                inked("lime", ball((-.30 + .03 * k, -.12 - .035 * (k % 2), .016), (.021, .015, .016)), T("lime", "#a8c23a", "#6f8a2a"), .004)
        out["supper"] = group("supper", supper, (0, 0, .776), 0, out["table"])
    room |= set(bpy.data.objects) - old - room - {o for t in (out["table"], *out["chairs"]) for o in (t, *t.children_recursive)}

    # The hole Marcel's back makes in the ceiling.
    rnd, hole = random.Random(11), Vector((-.15, 1.50, H - .006))
    crack_ink, plaster = F("crack", "#2a1712"), T("plaster", "#ead7bd", "#b39a84")

    def shard(size):
        c = [Vector((sx * rnd.uniform(.5, 1), sy * rnd.uniform(.4, 1), sz * rnd.uniform(.2, .45))) * size for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        o = kit.mesh("plaster", ([tuple(p) for p in c], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), plaster, False)
        return kit.edges(o, max(.004, size * .10))

    def cracks():
        strips = []

        def run(p, a, w, n, step):
            left, right = [], []
            for i in range(n + 1):
                k, side = w * (1 - i / n) + .003, Vector((-math.sin(a), math.cos(a), 0))
                left.append(tuple(p + side * k))
                right.append(tuple(p - side * k))
                if i in (3, 5) and w > .02:
                    run(p.copy(), a + rnd.choice((-1, 1)) * rnd.uniform(.6, 1.1), w * .55, 4, step * .8)
                p = p + Vector((math.cos(a), math.sin(a), 0)) * step * rnd.uniform(.7, 1.3)
                a += rnd.uniform(-.75, .75)
            strips.extend([left[i], left[i + 1], right[i + 1], right[i]] for i in range(n))
        for a in (.1, 1.3, 2.6, 3.7, 5.2):
            run(Vector((.06 * math.cos(a), .06 * math.sin(a), 0)), a, .026, 9, .17)
        rim = [(r * math.cos(a), r * math.sin(a) * .7) for a, r in ((k * math.pi / 7, .17 + .13 * (k * 5 % 3) / 2) for k in range(14))]
        patches("plaster edge", [[(x * 1.25, y * 1.25, -.004) for x, y in rim][::-1]], plaster)
        patches("hole", [[(x, y, -.008) for x, y in rim][::-1]], crack_ink)
        patches("cracks", facing(strips, (0, 0, -1)), crack_ink)
    out["cracks"] = group("cracks", cracks, hole)
    out["crumbs"] = []
    for k in range(10):
        o = shard((.05, .035, .06, .03, .045, .025, .04, .03, .055, .025)[k])
        o.location, o.rotation_euler = hole + Vector((rnd.uniform(-.16, .16), rnd.uniform(-.10, .10), -.05)), (k, k * 2, k * 3)
        out["crumbs"].append(o)

    def rubble():
        for k in range(13):
            a, r = k * 2.4, .10 * (k + .5) ** .5
            s = .03 + .03 * (k * 7 % 5) / 4
            shard(s).location = (r * math.cos(a) * 1.3, r * math.sin(a), s * .35 + .012)
    out["rubble"] = group("rubble", rubble, (hole.x + .1, hole.y - .55, 0))

    def mend():
        box("board", (-.24, .24), (-.12, .12), (-.022, 0), T("board", "#d9a868", "#d9a868"), .010)
        for x in (-.2, .2):
            for y in (-.08, .08):
                kit.mesh("nail", ball((x, y, -.026), (.012, .012, .006)), dark)
    out["mend"] = group("mend", mend, hole + Vector((0, 0, .002)), .12)
    show(out["mend"], evening)
    for o in (out["cracks"], out["rubble"], *out["crumbs"]):
        show(o, False)

    for o in room | {p for t in (out["mend"], out["cracks"], out["jug"], out["fruit"], *([out["supper"]] if evening else [])) for p in t.children_recursive}:
        o.visible_shadow = False
    for o in set(bpy.data.objects) - old:
        o.name = "home." + o.name
    return {**out, "sill": Vector((X0 - .05, -.05, WZ0)), "hole": hole}


def checks(name, nx, ny, cell, over, fold, mats):
    """Checked cloth, `over` cells hanging down on each side; colours: plain, one band, two bands crossing."""
    hx, hy, kx, ky = nx * cell / 2, ny * cell / 2, nx + 2 * over[0], ny + 2 * over[1]

    def at(i, j):
        u, w = (i - kx / 2) * cell, (j - ky / 2) * cell
        x, y = min(max(u, -hx), hx), min(max(w, -hy), hy)
        du, dw = u - x, w - y
        d = math.hypot(du, dw)
        if d < 1e-6:
            return x, y, 0
        out = .012 + d * .10 + fold * d / .24 * math.sin((x - y) * 11)
        return x + du / d * out, y + dw / d * out, -d
    v = [at(i, j) for j in range(ky + 1) for i in range(kx + 1)]
    f = [(j * (kx + 1) + i, j * (kx + 1) + i + 1, (j + 1) * (kx + 1) + i + 1, (j + 1) * (kx + 1) + i) for j in range(ky) for i in range(kx)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        i, j = p.index % kx, p.index // kx
        p.material_index = i % 2 + j % 2
    kit.ink_outline(o, .005)
    ink = bpy.data.objects[name + ".ink"]
    for s in ink.material_slots:
        s.link, s.material = "OBJECT", bpy.data.materials["ink"]
    return o
