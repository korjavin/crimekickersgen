"""Cold store (05c, 05d) and the cellar corridor behind it (05e), two builds in one file. Metres.

Both need kit.stage(night=coldstore.NIGHT) (or DARK for the corridor): blue light means cool light here, red light means lamplight. The lights come with the place.
build(): x -2.6 to 2.6, y -4.5 to 5, 3.3 high; steel door in the wall at y 5. Shelves stand along both side walls up to y 2.4. Free floor: x -1.45 to 1.45, y -4 to 4.7,
  wide (x -2.4 to 2.4) before the door. The camera looks from -Y to +Y, also square to the door. Key light: SUN for each picture.
  Returns: door (hinge on its right side, turn z 0 to -1.6), handle (turn y 0 to .8), keyhole (empty on the sill of the keyhole, .30 m high, .10 wide: Marcel at KEY of his size stands there,
  the hole goes .11 m deep), plate (empty in the middle of the lock plate, on its face), fans (turn y), key (cool light), torch (spot for the electric flashlight: move and turn it with the hand).
corridor(): x -3.1 to 3.1, y -5 to 16, vault 3.7 high. Look along +Y or slantwise, from y -4. Four people fit side by side, x -2.5 to 2.5.
  Returns: lantern (warm point light: put it at Pho-boman's helmet), wind (cool light in front of Windman).
SHOTS: eye, target, lens for each storyboard picture."""
import math

import bpy
import kit
import numpy as np
from kit import ball, box, hexc, tube
from mathutils import Vector
from sets.lab import T, UP, blocks, cuboid, finish, gather, hoop, light, merge, pipe, plate, root, solid, studs, turned

NIGHT = ((1.15, 1.02, .66), (.80, .84, 1.02), (.26, .31, .52, .001, .002, .006))         # flashlight, cool light, darkness
DARK = ((1.15, .74, .36), (.62, .74, .98), (.11, .12, .20, .001, .001, .004))              # Pho-boman's glow, wind light, darkness
SHOTS = {"05c": ((.05, -3.95, 1.25), (.05, 1, 1.12), 27), "05d": ((-.55, .55, 1.28), (-.55, 5, 1.20), 32), "05e": ((.55, -4.3, 1.15), (.05, 1, 1.42), 26)}
SUN = {"05c": (-.85, .12, -.70), "05d": (.55, .62, -.55)}
KEY = .13


def frost(name, spots, seed=1, size=1.0, lumps=True):
    """Snow along edges with icicles under it. spots: (start, end, way the edge looks) for every edge."""
    rnd = np.random.default_rng(seed)
    snow, ice = [], []
    for a, b, out in spots:
        a, b, out = Vector(a), Vector(b), Vector(out).normalized()
        l, along = (b - a).length, (b - a).normalized()
        t = 0
        while t < l:
            w = rnd.uniform(.07, .13) * size
            p = a + along * min(t, l) + out * .012
            if lumps:
                r = [abs(along[i]) * w + abs(out[i]) * rnd.uniform(.022, .034) * size + (rnd.uniform(.020, .034) * size if i == 2 else 0) for i in range(3)]
                snow.append(ball(p, r))
            t += w * 1.15
        t = rnd.uniform(.02, .06)
        while t < l - .02:
            h, r = rnd.choice((.05, .08, .11, .17)) * size * rnd.uniform(.8, 1.2), rnd.uniform(.012, .018) * size
            p = a + along * t + out * .014
            ice.append(kit.rings([[tuple(p + Vector((math.cos(g) * r * k, math.sin(g) * r * k, -h * u))) for g in np.linspace(0, 2 * math.pi, 9, endpoint=False)] for u, k in ((-.05, 1.1), (.0, 1.1), (.35, .72), (.7, .40), (1, .06))]))
            t += rnd.uniform(.035, .10) * size
    white, blue = T("snow", "#dfe8f6"), T("ice", "#b9cdea")
    out = [solid(name + " snow", merge(snow), white, .005, 180)] if snow else []
    out.append(solid(name + " icicles", merge(ice), blue, .004, 180))
    for o in out:
        o.visible_shadow = False
    return out


def keyhole(cx, cz, r, half, low, wide, n=40):
    """Outline of a keyhole round (cx, cz): circle of radius r, slot down to `low`, `half` wide on top and `wide` below; n points, first at the right."""
    a0 = math.asin(half / r)
    arc = [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in np.linspace(-math.pi / 2 + a0, 1.5 * math.pi - a0, n - 6)]
    x, z = half, cz - r * math.cos(a0)
    left = [(cx - x - (wide - x) * t, z + (low - z) * t) for t in (.5, 1)]
    right = [(cx + x + (wide - x) * t, z + (low - z) * t) for t in (1, .5)]
    return arc + left + [(cx - wide * .33, low), (cx + wide * .33, low)] + right


def rounded(cx, cz, w, h, c, n):
    """Rounded rectangle with n points; point i looks the same way from the middle as point i of keyhole()."""
    out = []
    for t in np.linspace(-math.pi / 2 + .1, 1.5 * math.pi - .1, n):
        x, z = math.cos(t), math.sin(t)
        k = (abs(x / w) ** c + abs(z / h) ** c) ** (-1 / c)
        out.append((cx + x * k, cz + z * k))
    return out


HX, HZ, LOW = .34, 1.13, .93               # keyhole: middle of the round part, sill
DX, DH, DT = .82, 2.42, .11                # door: half width, height, thickness


def build():
    old = set(bpy.data.objects)
    X, Y0, Y1, H = 2.6, -4.5, 5.0, 3.3
    wall, floor_, seam, steel, dark = T("wall", "#8f95aa"), T("floor", "#747d96"), T("seam", "#737a92"), T("steel", "#a2a7b8"), T("dark", "#4a5064")
    pale, post = T("pale", "#bcc0cc"), T("post", "#5d6784")
    box("room floor", (-X, X), (Y0, Y1), (-.2, 0), floor_, 0)
    box("room ceiling", (-X, X), (Y0, Y1), (H, H + .2), T("ceiling", "#5a6280"), 0)
    for s in (-1, 1):
        box("room wall", tuple(sorted((s * X, s * (X + .2)))), (Y0, Y1), (0, H), wall, 0)
        box("room wall", tuple(sorted((s * (DX + .02), s * X))), (Y1, Y1 + .2), (0, H), wall, 0)
        for y in np.arange(Y0 + .6, Y1, .8):
            box("room seam", tuple(sorted((s * (X - .004), s * X))), (y - .008, y + .008), (0, H), seam, 0)
        for x in (1.45, 2.05):
            box("room seam", (s * x - .007, s * x + .007), (Y1 - .004, Y1), (0, H), seam, 0)
        box("room skirting", tuple(sorted((s * (DX + .16), s * X))), (Y1 - .035, Y1), (0, .20), steel, .008)
    box("room wall", (-DX - .02, DX + .02), (Y1, Y1 + .2), (DH + .02, H), wall, 0)
    box("room dark", (-DX - .02, DX + .02), (Y1 + .5, Y1 + .52), (-.1, DH + .1), kit.flat("behind", hexc("#0b0d16"), glow=True), 0)
    blocks("room frame", [((-DX - .15, -DX - .012), (Y1 - .05, Y1 + .19), (0, DH + .14)), ((DX + .012, DX + .15), (Y1 - .05, Y1 + .19), (0, DH + .14)), ((-DX - .0115, DX + .0115), (Y1 - .05, Y1 + .19), (DH + .012, DH + .14))], steel, .012)
    studs("room frame rivets", [(s * (DX + .08), Y1 - .052, z) for s in (-1, 1) for z in np.arange(.25, DH, .42)], .017, pale, .004)
    for x in np.arange(-2, 2.1, 1.0):
        box("room beam", (x - .06, x + .06), (Y0, Y1), (H - .14, H - .001), dark, .008)

    # The door: a thick leaf with a keyhole that goes in deep, seen from inside; hinges on the right.
    door, out = root("door", (DX, Y1 - .03, 0)), {}

    def leaf():
        n, x = 40, HX - DX
        kx = lambda pts: pts
        hole = keyhole(x, HZ, .072, .034, LOW, .056, n)
        q = .33                                                                             # a square round the lock is cut out of the leaf
        front = kit.toon("leaf", hexc("#9ba0b3"))
        for a, b in (((-2 * DX, x - q), (.012, DH)), ((x + q, 0), (.012, DH)), ((x - q, x + q), (HZ + q, DH)), ((x - q, x + q), (.012, HZ - q))):
            box("leaf", a, (0, DT), b, front, 0)
        kit.edges(kit.mesh("leaf rim", (lambda v: (v, [(0, 1, 2, 3)]))([(-2 * DX, -.001, .012), (0, -.001, .012), (0, -.001, DH), (-2 * DX, -.001, DH)]), front, False), .012).hide_render = True
        plate("leaf lock", [(x + max(-q, min(q, (a - x) * 9)), HZ + max(-q, min(q, (b - HZ) * 9))) for a, b in rounded(x, HZ, .2, .2, 30, n)], hole, (0, DT), front, 0)
        plate("lock plate", rounded(x, HZ - .03, .225, .30, 7, n), hole, (-.034, -.001), pale, .009)
        studs("lock screws", [(x + s * .17, -.036, HZ - .03 + t * .235) for s in (-1, 1) for t in (-1, 1)], .024, steel, .005)
        box("lock dark", (x - .2, x + .2), (DT + .001, DT + .01), (LOW - .1, HZ + .2), kit.flat("behind", hexc("#0b0d16"), glow=True), 0)
        out["keyhole"], out["plate"] = root("keyhole", (x, .02, LOW)), root("plate", (x, -.034, HZ - .03))
        # Edge strips with rivets.
        blocks("leaf strip", [((-2 * DX + .002, -.002), (-.012, -.001), (.013, .15)), ((-2 * DX + .002, -2 * DX + .12), (-.012, -.001), (.1505, DH - .1005)), ((-.12, -.002), (-.012, -.001), (.1505, DH - .1005)), ((-2 * DX + .002, -.002), (-.012, -.001), (DH - .10, DH - .001))], steel, .008)
        studs("leaf rivets", [(-2 * DX + .06, -.014, z) for z in np.arange(.35, DH - .15, .42)] + [(-.06, -.014, z) for z in np.arange(.35, DH - .15, .42)] + [(x_, -.014, .08) for x_ in np.arange(-2 * DX + .2, -.1, .31)], .018, pale, .004)
        # Lever handle.
        hx, hz = -.27, 1.78
        kit.slab("handle plate", rounded(hx, hz, .10, .17, 5, 36), (-.030, -.001), pale, .008)
        studs("handle screws", [(hx + s * .062, -.032, hz + t * .115) for s in (-1, 1) for t in (-1, 1)], .016, steel, .004)
        lever = out["handle"] = root("handle", (hx, -.03, hz))

        def bar():
            turned("handle hub", (0, 0, 0), (0, -1, 0), [(0, .055), (.07, .05), (.075, .03)], steel, .006, 32, (1,))
            solid("handle bar", tube([(0, -.075, 0, .032, .034), (-.10, -.095, 0, .032, .034), (-.30, -.10, -.004, .032, .036), (-.47, -.10, -.012, .034, .038), (-.52, -.10, -.014, .030, .034)], 30, 20, UP), pale, .007)
        gather(lever, bar)
        for z in (.55, 1.95):
            turned("hinge", (.035, -.045, z - .17), UP, [(0, .042), (.34, .042)], pale, .007, 28, (0, 1))
            turned("hinge ring", (.035, -.045, z - .02), UP, [(0, .042), (0, .049), (.04, .049), (.04, .042), (0, .042)], steel, .005, 28)
            box("hinge arm", (-.20, -.012), (-.032, -.0125), (z - .10, z + .10), pale, .008)
        frost("leaf frost", [((-2 * DX + .02, -.012, DH - .01), (-1.0, -.012, DH - .01), (0, -1, 0)), ((-1.62, -.012, .155), (-1.30, -.012, .155), (0, -1, 0)), ((-.62, -.012, .155), (-.01, -.012, .155), (0, -1, 0))], 4, .8)
    gather(door, leaf)
    frost("room frost", [((-DX - .15, Y1 - .055, DH + .14), (DX + .15, Y1 - .055, DH + .14), (0, -1, 0))], 8, 1.0)

    # Cooling unit over the door.
    ux, uz, uy = .0, 2.90, Y1 - .55
    box("unit", (ux - .72, ux + .72), (uy, Y1 - .002), (uz - .27, uz + .27), steel, .012)
    fans = []
    for s in (-1, 1):
        x = ux + s * .33
        turned("unit ring", (x, uy, uz), (0, -1, 0), [(.0, .20), (0, .245), (.03, .245), (.03, .20), (0, .20)], pale, .007, 48, (2, 3))
        turned("unit dark", (x, uy, uz), (0, -1, 0), [(0, .20), (.004, .20)], kit.flat("unit dark", hexc("#1d2436"), glow=False), 0, 40)
        f = root("fan", (x, uy - .012, uz))

        def blades():
            for i in range(5):
                a = i * 2 * math.pi / 5
                p = [(math.sin(a + t) * r, -.03 * t * r, math.cos(a + t) * r) for r, t in ((.03, -.3), (.18, -.12), (.18, .38), (.03, .6))]
                kit.edges(kit.mesh("fan blade", (p, [(0, 1, 2, 3)]), post, False), .006)
            turned("fan hub", (0, .004, 0), (0, -1, 0), [(0, .045), (.02, .04), (.021, .005)], dark, .005, 20)
        gather(f, blades)
        fans.append(f)
        solid("unit wire", merge([hoop((x, uy - .034, uz), (0, 1, 0), r, .006, 40, 6) for r in (.07, .135)] + [tube([(x + math.sin(a) * r, uy - .034, uz + math.cos(a) * r, .006, .006) for r in (-.21, .21)], 2, 6, (.3, 1, .3)) for a in (0, math.pi / 2)]), dark, .002)
    frost("unit frost", [((ux - .71, uy - .002, uz - .265), (ux + .71, uy - .002, uz - .265), (0, -1, 0)), ((ux - .71, uy, uz + .275), (ux + .71, uy, uz + .275), (0, -1, 0))], 3, 1.15)
    pipe("room pipe", [(ux + .72, Y1 - .25, uz + .05), (X - .14, Y1 - .25, uz + .05), (X - .14, Y0, uz + .05)], .045, post, .007)

    # Shelves on both sides with boxes, tubs and pots.
    rnd = np.random.default_rng(12)
    levels, ys = (.14, .82, 1.50, 2.18), (-4.2, -2.55, -.9, .75, 2.4)
    goods = {n: [] for n in ("carton", "tub", "tin", "lid")}
    tape, cans = [], []
    edges = []
    for s in (-1, 1):
        a, b = 1.62, 2.52
        side = lambda p, q: tuple(sorted((s * p, s * q)))
        blocks("shelf", [(side(a, b), (ys[0], ys[-1]), (z, z + .045)) for z in levels], T("shelf", "#7f8aa8"), .010)
        blocks("shelf post", [(side(p - .028, p + .028), (y - .028, y + .028), (0, 2.75)) for y in ys for p in (a - .03, b + .03)], post, .009)
        blocks("shelf post holes", [(side(a - .0615, a - .059), (y - .009, y + .009), (z, z + .035)) for y in ys for z in np.arange(.12, 2.7, .11)], kit.flat("post holes", hexc("#20263a")), 0)
        for z in levels:
            edges.append(((s * a, ys[0] + .05, z + .045), (s * a, ys[-1] - .05, z + .045), (-s, 0, 0)))
            y = ys[0] + .08
            while y < ys[-1] - .45:
                w, h, d = rnd.uniform(.42, .72), rnd.uniform(.24, .50), rnd.uniform(.42, .62)
                kind = rnd.choice(("carton", "tub", "tub", "tin", "none"))
                x0, z0 = 1.74 + rnd.uniform(0, .08), z + .046
                w = min(w, ys[-1] - .06 - y)
                if kind in ("carton", "tub"):
                    goods[kind].append((side(x0, x0 + d), (y, y + w), (z0, z0 + h)))
                    if kind == "carton":
                        tape.append((side(x0 - .004, x0 - .001), (y + w / 2 - .035, y + w / 2 + .035), (z0 + h * .62, z0 + h - .008)))
                        if h < .32 and w > .5:
                            goods["carton"].append((side(x0 + .05, x0 + d - .06), (y + .06, y + w - .10), (z0 + h + .001, z0 + h + .19)))
                    else:
                        goods["lid"].append((side(x0 - .025, x0 + d + .02), (y - .02, y + w + .02), (z0 + h + .001, z0 + h + .05)))
                        edges.append(((s * (x0 - .025), y, z0 + h + .05), (s * (x0 - .025), y + w, z0 + h + .05), (-s, 0, 0)))
                elif kind == "tin":
                    w = .40
                    cans.append(((s * (x0 + .2), y + .2, z0), min(h, .42)))
                y += w + rnd.uniform(.06, .16)
    for n, c in (("carton", "#a08a80"), ("tub", "#8397bb"), ("lid", "#a3b4d2")):
        blocks(n, goods[n], T(n, c), .009)
    blocks("tape", tape, T("tape", "#c4b39c"), 0)
    for (x, y, z), h in cans:
        turned("can", (x, y, z), UP, [(0, .185), (h, .185), (h, .20), (h + .03, .20), (h + .07, .12), (h + .075, .03), (h + .10, .03), (h + .101, .005)], T("can", "#98a5c0"), .008, 40, (1, 3))
    frost("shelf frost", edges, 6, 1.1)
    drift = [tube([(s * 1.60, y, 0, rnd.uniform(.08, .20), rnd.uniform(.03, .07)) for y in np.arange(-4.3, 2.6, .3)], 140, 16, (1, 0, 0)) for s in (-1, 1)]
    drift += [ball((x, Y1 - .05, 0), (.13, .05, .035)) for x in np.arange(-2.4, 2.5, .19) if abs(x) > .95]
    solid("drift", merge(drift), T("snow", "#dfe8f6"), .005, 180).visible_shadow = False

    key = kit.sun(SUN["05c"], 4)
    key.data.color, key.name = (0, 0, 1), "key"
    torch = light("torch", (.75, -1.35, 1.12), (2.3, .15, 1.15), 260, 48)
    finish("coldstore", old, ("room", "shelf post holes", "unit", "fan"))
    return dict(door=door, fans=fans, key=key, torch=torch, **out)


# ---------- the cellar corridor ----------

def corridor():
    old = set(bpy.data.objects)
    W, SPRING, RISE, Y0, Y1 = 3.1, 1.55, 2.15, -5.0, 16.0
    stone, mortar, slab_ = T("stone", "#7d7f92"), kit.flat("mortar", hexc("#2b2c3a")), T("slab", "#77788a")
    curve = lambda t, k=1.0, out=0.0: (math.cos(t) * (W + out) * k, SPRING + math.sin(t) * (RISE + out) * k)
    rnd = np.random.default_rng(4)
    # Shell behind the stones.
    ring = [(W, -.1), (W, SPRING)] + [curve(t) for t in np.linspace(.02, math.pi - .02, 160)] + [(-W, SPRING), (-W, -.1)]
    m = len(ring)
    kit.mesh("room shell", ([(x, y, z) for y in (Y0, Y1) for x, z in ring], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]), T("shell", "#4c4e60"))
    box("room ground", (-W, W), (Y0, Y1), (-.3, -.03), mortar, 0)
    box("room end", (-W - .5, W + .5), (Y1, Y1 + .1), (-.3, 4.2), kit.flat("end", hexc("#030408"), glow=True), 0)
    # Floor slabs with crooked joints.
    nx, ny = 9, 26
    P = [[Vector((-W + 2 * W * i / nx + (rnd.uniform(-.14, .14) if 0 < i < nx else 0) + (.18 if j % 2 else -.18) * (0 < i < nx), Y0 + (Y1 - Y0) * j / ny + rnd.uniform(-.10, .10), 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    parts = []
    for j in range(ny):
        for i in range(nx):
            q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
            c, top = sum(q, Vector()) / 4, rnd.uniform(-.006, .004)
            q = [c + (p - c) * (1 - .018 / max((p - c).length, .1)) for p in q]
            parts.append(([(p.x, p.y, z) for z in (-.06, top) for p in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    kit.edges(kit.mesh("room slabs", merge(parts), slab_, False), .012)
    # Wall stones, near enough to be seen.
    spans, z, row = [], 0.0, 0
    while z < SPRING - .1:
        h = (.34, .40, .36, .42)[row % 4]
        for s in (-1, 1):
            y = Y0 + rnd.uniform(0, .4)
            while y < Y1 - 1:
                l = rnd.uniform(.45, .95)
                d = rnd.uniform(.05, .11)
                spans.append((tuple(sorted((s * (W - d), s * (W + .02)))), (y + .012, y + l - .012), (z + .012, min(z + h, SPRING + .02) - .012)))
                y += l
        z += h
        row += 1
    blocks("room stones", spans, stone, .012)
    # Arches of wedge stones; the first one frames the picture.
    parts = []
    for y, deep, thick in ((-1.75, .55, .34), (2.4, .50, .30), (6.2, .50, .30), (10.0, .50, .30), (13.6, .5, .3)):
        n = 13
        for i in range(n):
            t0, t1 = (math.pi * (i + k) / n for k in (.03, .97))
            sec = [(curve(t, out=o)) for t, o in ((t0, -thick), (t1, -thick), (t1, .05), (t0, .05))]
            parts.append(([(x, yy, z_) for yy in (y, y + deep) for x, z_ in sec], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]))
        for s in (-1, 1):
            z = 0.0
            for h in (.40, .36, .42, .37):
                x = tuple(sorted((s * (W - thick + rnd.uniform(-.02, .02)), s * (W + .05))))
                parts.append(cuboid(x, (y, y + deep), (z + .010, z + h - .010)))
                z += h
    kit.edges(kit.mesh("arch", merge(parts), stone, False), .014)
    l = bpy.data.lights.new("lantern", "POINT")
    l.color, l.energy, l.shadow_soft_size = (1, 0, 0), 110, 0
    lantern = bpy.data.objects.new("lantern", l)
    lantern.location = (-2.0, -.9, 1.25)
    bpy.context.collection.objects.link(lantern)
    wind = light("wind", (1.0, -3.2, 2.5), (2.5, 1.2, 1.0), 520, 70, (0, 0, 1))
    finish("coldstore", old, ("room", "arch"))
    return dict(lantern=lantern, wind=wind)
