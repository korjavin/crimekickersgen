"""Basement of the company at night (scenes 9 and 10): the hall with the machine, and the stairs with the picture manual. Metres; the camera looks at +Y.

Both need kit.stage(night=basement.NIGHT): blue light means clear cool light here, red light means lamplight. The lights come with the place.
build(): x -7 to 8, y -7 to 12, 4.6 high. Free floor: x -1 to 5, y -6 to 0.8. Cameras: from -Y to +Y at the machine (10a-10c, 10e, 10f), or from the
  middle to -Y at the double door (10d; turn the key light with SUN["10d"] and hide `behind`).
  Returns: door (round glass door, hinge on the left: turn z 0 to -1.5), inside (empty: where Primm stands, floor of the vessel), soup (the vessel full of soup, hidden),
  deal (the yellow picture; hide it and the broken screen with the gears is seen), gears (roots, turn y), slot (empty between the gears where the badge is jammed),
  button (root, press along its own -Z by .03), wheel (valve, turn y), needle (gauge, turn y), doors (left and right leaf of the doorway, turn z; built open), behind (the bright light in the doorway),
  key (cool sun), lamps (warm lights at the back), door_light (warm light through the doorway, 0 until the scene sets its energy to DOOR_POWER), inner (light in the vessel, INNER_POWER; 0 leaves it dark, as in 10f).
stairs(): the steps lead up to +Y from y 0 (width 2.2, x -1.1 to 1.1, ten steps to a passage at TOP); the manual hangs on the wall y 0 at x MANUAL. Free floor: x -3 to 8, y -6 to -0.3.
  Returns: below (warm light at the foot of the stairs), passage (light of the lamp on top), key (cool sun, energy 0 for 09b, 4 for 09c), cage (lamp in the passage), manual (the picture).
step(i) is the place of a foot on step i. SHOTS: eye, target, lens for each storyboard picture; SUN: direction of the key light."""
import math
from pathlib import Path

import bpy
import kit
import numpy as np
from kit import box, hexc, tube
from mathutils import Vector
from sets.lab import T, UP, bench, blocks, finish, gather, gauge, hanging_lamp, hazard, hoop, lathe, light, merge, pipe, plate, root, solid, soup, studs, turned

PICS = Path(__file__).parent / "basement"
NIGHT = ((1.12, .80, .46), (.88, .86, .98), (.33, .30, .46, .002, .001, .006))         # lamplight, clear light, darkness
SHOTS = {"09b": ((0, -2.0, .95), (0, 1.2, 1.75), 27), "09c": ((4.2, -5.5, 1.45), (4.2, 0, 1.38), 30), "10a": ((.05, -4.9, 1.40), (.05, 1, 1.34), 30), "10d": ((0, -1.6, 1.15), (0, -7, 1.25), 36),
         "10c": ((.3, -4.9, 1.4), (.3, 1, 1.5), 27), "10f": ((-.2, -5.2, 1.3), (-.1, 1, .98), 29)}
SUN = {"10a": (.42, .75, -.72), "10d": (.42, -.75, -.72), "09c": (.55, .62, -.75)}
DOOR_POWER, INNER_POWER, TOP, MANUAL = 900, 300, 1.8, (5.0, 1.76)


def step(i):
    return Vector((0, .15 + .30 * i, .18 * (i + 1)))


def lit(name, x, z, y, path):
    """A printed picture on the wall: unlike kit.picture it does not shine, night falls on it too."""
    o = kit.picture(name, x, z, y, path)
    if kit.NIGHT:
        m = o.data.materials[0]
        node, op, mix, _ = kit._tools(m)
        tex, e = (next(n for n in m.node_tree.nodes if n.type == t) for t in ("TEX_IMAGE", "EMISSION"))
        m.node_tree.links.new(kit._night(node, op, mix, tex.outputs[0]), e.inputs[0])
    return o


def clear_glass():
    """Pale blue pane that one can see through."""
    m = kit.flat("glass", hexc("#5fa9c0"), glow=True)
    m.surface_render_method = "BLENDED"
    N, L = m.node_tree.nodes, m.node_tree.links
    mix = N.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = .14
    L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    L.new(next(n for n in N if n.type == "EMISSION").outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    return m


def bricks(name, x0, x1, z0, z1, mat, row=.42, long=1.05, seed=2, keep=.75):
    """Joints of big concrete blocks on a wall that faces -Y at y 0; some are left out, so that the wall stays calm."""
    rnd, spans = np.random.default_rng(seed), []
    for i, z in enumerate(np.arange(z0 + row, z1 - .1, row)):
        x = x0
        while x < x1:
            e = min(x + rnd.uniform(.9, 2.2), x1)
            if rnd.random() < keep:
                spans.append(((x, e), (-.004, -.001), (z - .006, z + .006)))
            x = e
        for k in np.arange(x0 + long * (.5 if i % 2 else 1), x1 - .05, long):
            if rnd.random() < keep * .8:
                spans.append(((k - .006, k + .006), (-.004, -.001), (z - row + .0065, z - .0065)))
    return blocks(name, spans, mat, 0)


def gear(name, r, n, y, mat, thick=.07):
    """Gear wheel standing upright round its root's origin, seen from -Y."""
    pts = [(math.sin(t) * q * r, math.cos(t) * q * r) for i in range(n) for k, q in ((-.30, .82), (-.2, 1), (.2, 1), (.30, .82)) for t in [(i + k) * 2 * math.pi / n]]
    kit.slab(name, pts, (y, y + thick), mat, .008)
    turned(name + " hub", (0, y, 0), (0, -1, 0), [(-.01, r * .5), (.018, r * .5), (.018, r * .36), (.03, r * .34), (.031, .005)], T(name + " hub", "#8d7f74"), .005, 32, (1,))
    studs(name + " bolts", [(math.sin(a) * r * .66, y - .002, math.cos(a) * r * .66) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)], r * .05, T(name + " bolt", "#3a3438"))


# ---------- the machine ----------

HUB, HOLE, RIM = 1.40, .97, 1.20            # height of the round door's middle, clear radius, outer radius


def machine(at, turn):
    base, out = root("machine", at, turn), {}
    steel, dark, pale = T("steel", "#80839c"), T("steel dark", "#5a5c74"), T("steel pale", "#a3a5b8")
    brass, red, black = T("brass", "#e0a336"), T("red", "#c8342c"), T("black", "#2f3040")

    def make():
        turned("base", (0, 0, 0), UP, [(0, 1.80), (.17, 1.80), (.17, 1.0)], dark, .010, 96, (1,))
        v, f, w, g = [], [], [], []
        for a in np.arange(-1.5, 1.5, .0625):
            n = len(v)
            v += [(1.806 * math.sin(t), -1.806 * math.cos(t), z) for t, z in ((a, .025), (a + .063, .025), (a + .063, .145), (a, .145))]
            f.append((n, n + 1, n + 2, n + 3))
        for a in np.arange(-1.5, 1.4, .16):
            n = len(w)
            w += [(1.811 * math.sin(a + t), -1.811 * math.cos(a + t), z) for t, z in ((0, .024), (.04, .024), (.08, .024), (.14, .146), (.10, .146), (.06, .146))]
            g += [(n, n + 1, n + 4, n + 5), (n + 1, n + 2, n + 3, n + 4)]
        kit.mesh("stripe", (v, f), T("yellow", "#f0b020"), False)
        kit.mesh("stripe black", (w, g), T("stripe black", "#2a2a30"), False)

        # The vessel, cut open behind the round door.
        prof = [(.17, 1.38), (.30, 1.48)] + [(z, 1.5) for z in np.linspace(.4, 2.7, 60)] + [(2.86, 1.45), (3.02, 1.32), (3.16, 1.10), (3.24, .80), (3.26, .62), (3.75, .62), (3.75, .78), (3.90, .78), (3.92, .5)]
        v, f = lathe((0, 0, 0), UP, prof, 120)
        mid = lambda q: sum((Vector(v[i]) for i in q), Vector()) / len(q)
        solid("vessel", (v, [q for q in f if (c := mid(q)).y > 0 or math.hypot(c.x, c.z - HUB) > 1.07]), steel, .012, 50)
        for z in (2.72, 3.26, 3.75):
            r = float(np.interp(z, [p[0] for p in prof], [p[1] for p in prof]))
            turned("band", (0, 0, z - .05), UP, [(0, r), (0, r + .05), (.09, r + .05), (.09, r), (0, r)], dark, .008, 96, (1, 2))
        # The drum of the door and the room behind the glass.
        turned("drum", (0, -.80, HUB), (0, -1, 0), [(0, HOLE), (0, 1.10), (.78, 1.10), (.78, RIM), (.90, RIM), (.90, HOLE), (0, HOLE)], dark, .010, 96, (3, 4, 5))
        for y, c in ((-1.66, "#4b8ba0"), (-1.05, "#3f7990"), (-.44, "#35687f")):            # three rings, each a shade darker: a room without lamps
            turned("chamber", (0, y, HUB), (0, 1, 0), [(0, HOLE - .001), (.60, HOLE - .001), (.60, HOLE + .02), (0, HOLE + .02), (0, HOLE - .001)], kit.flat("chamber" + c, hexc(c)), 0, 72)
            solid("chamber line", hoop((0, y + .60, HUB), (0, 1, 0), HOLE - .004, .007, 72), kit.flat("chamber ink", hexc("#1d3b4a"), glow=True), 0)
        turned("chamber back", (0, .16, HUB), (0, 1, 0), [(0, HOLE), (.01, HOLE)], kit.flat("chamber back", hexc("#5a9fb4")), 0, 72)
        for x in (-.45, 0, .45):
            h = math.sqrt(HOLE ** 2 - x * x) - .02
            box("chamber seam", (x - .008, x + .008), (.150, .158), (HUB - h, HUB + h), kit.flat("chamber ink", hexc("#1d3b4a"), glow=True), 0)
        box("chamber floor", (-.36, .36), (-1.60, .14), (.47, .50), T("chamber floor", "#4d6c7c"), .006)
        out["inside"] = root("inside", (0, -.95, .50))
        out["inner"] = light("inner", (0, -1.62, HUB + .80), (0, -.35, HUB - .35), INNER_POWER, 175, (0, 0, 1))

        # Round door: ring, glass, bolts, hinges on the left.
        hinge = out["door"] = root("door", (-RIM - .10, -1.72, HUB))

        def door_parts():
            X = RIM + .10
            turned("door ring", (X, 0, 0), (0, -1, 0), [(.004, HOLE - .03), (.004, RIM + .02), (.10, RIM + .02), (.14, RIM - .03), (.14, HOLE + .02), (.10, HOLE - .03), (.004, HOLE - .03)], pale, .010, 96, (2, 3, 4))
            studs("door bolts", [(X + math.sin(a) * 1.08, -.15, math.cos(a) * 1.08) for a in np.linspace(.15, 2 * math.pi + .15, 16, endpoint=False)], .038, pale, .006)
            g = kit.mesh("glass", ([(X + (HOLE - .02) * math.cos(a), -.05, (HOLE - .02) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], [tuple(range(72))]), clear_glass(), False)
            g.visible_shadow = False
            for k, w in ((-.30, .20), (.10, .07)):                                      # light streaks, cut to the circle
                pts = [(k + w * u + t * .55, t * .8) for u, t in ((0, -1), (1, -1), (1, 1), (0, 1))]
                pts = [(a * min(1, .90 / math.hypot(a, b)), b * min(1, .90 / math.hypot(a, b))) for a, b in pts]
                kit.mesh("glass streak", ([(X + a, -.056, b) for a, b in pts], [(0, 1, 2, 3)]), bpy.data.materials.get("streak") or streak(), False).visible_shadow = False
            for z in (-.55, .55):
                turned("hinge", (0, -.07, z - .20), UP, [(0, .075), (.40, .075)], pale, .008, 28, (0, 1))
                box("hinge arm", (.03, .42), (-.185, -.142), (z - .13, z + .13), pale, .010)
            turned("latch", (2 * X - .06, -.10, -.18), UP, [(0, .05), (.36, .05)], dark, .007, 24, (0, 1))
        gather(hinge, door_parts)
        for z in (-.55, .55):
            box("hinge block", (-RIM - .34, -RIM - .06), (-1.62, -1.10), (HUB + z - .24, HUB + z + .24), steel, .010)
        for s in (-1, 1):                                                                   # feet beside the door
            kit.slab("foot", [(s * 1.02, .172), (s * 1.42, .172), (s * 1.36, .62), (s * 1.12, .62)], (-1.52, -1.1), steel, .010)
            studs("foot bolts", [(s * 1.10, -1.53, .25), (s * 1.34, -1.53, .25)], .028, pale, .005)

        # Pipes, valve, gauge.
        pipe("pipe", [(-1.05, -.55, 4.6), (-1.05, -.55, 2.90)], .13, dark, .010)
        pipe("pipe gold", [(-.70, -.75, 4.6), (-.70, -.75, 3.55), (-.25, -.75, 3.55), (-.25, -.75, 3.10)], .085, brass, .008)
        pipe("pipe", [(1.0, -.6, 2.95), (1.0, -.6, 3.45), (1.0, .3, 3.45), (1.0, .3, 4.6)], .09, dark, .008)
        pipe("pipe gold", [(1.30, -.2, 2.55), (1.72, -.2, 2.55), (1.72, -.2, .25)], .07, brass, .008)
        for z in (.75, 2.0):
            pipe("pipe", [(-1.35, -.3, z), (-2.05, -.3, z), (-2.05, -.3, z + .7), (-3.6, -.3, z + .7)], .11, steel, .010)
        v_ = out["wheel"] = root("wheel", (-1.05, -.92, 3.02))

        def valve():
            solid("wheel", merge([hoop((0, 0, 0), (0, 1, 0), .20, .026, 48, 12)] + [tube([(math.cos(a) * r, 0, math.sin(a) * r, .017, .017) for r in (.03, .19)], 3, 10) for a in np.linspace(.3, 2 * math.pi + .3, 5, endpoint=False)]), red, .007)
            turned("wheel hub", (0, .05, 0), (0, -1, 0), [(0, .055), (.08, .055), (.10, .03), (.101, .005)], red, .006, 24)
        gather(v_, valve)
        turned("wheel stem", (-1.05, -.55, 3.02), (0, -1, 0), [(0, .04), (.33, .04)], pale, .006, 20)
        out["needle"] = gauge((.12, -1.30, 2.93), .23, pale, .08)
        turned("gauge neck", (.12, -1.22, 2.55), UP, [(0, .035), (.20, .035)], brass, .006, 20)

        broth = root("soup", (0, -1.60, HUB))
        out["soup"] = gather(broth, lambda: soup(HOLE - .02, 0, 7, True))
        broth.rotation_euler.x = math.pi / 2
        for o in out["soup"]:
            o.hide_render = True
    gather(base, make)
    return out


def streak():
    m = clear_glass()
    m.name = "streak"
    next(n for n in m.node_tree.nodes if n.type == "MIX_SHADER").inputs[0].default_value = .16
    next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = (*hexc("#e8fbff"), 1)
    return m


def screen(at, turn):
    base, out = root("screen", at, turn), {}
    steel, dark, pale, black = T("screen steel", "#74768c"), T("screen dark", "#4c4e62"), T("screen pale", "#9a9cb0"), kit.flat("screen black", hexc("#15151d"), glow=True)
    W, H, Z = .92, .5175, 1.68                                                              # half the picture, its middle

    def make():
        ow, oh, d = W + .15, H + .15, .30
        c = .07
        outer = [(ow, 0), (ow, oh - c), (ow - c, oh), (0, oh), (c - ow, oh), (-ow, oh - c), (-ow, 0), (-ow, c - oh), (c - ow, -oh), (0, -oh), (ow - c, -oh), (ow, c - oh)]
        inner = [(W, 0), (W, H - .001), (W - .001, H), (0, H), (.001 - W, H), (-W, H - .001), (-W, 0), (-W, .001 - H), (.001 - W, -H), (0, -H), (W - .001, -H), (W, .001 - H)]
        up = lambda pts: [(x, z + Z) for x, z in pts]
        plate("frame", up(outer), up(inner), (-.16, -.02), steel, .012)
        blocks("casing", [((-ow + .02, -W), (-.0195, d), (Z - oh + .02, Z + oh - .02)), ((W, ow - .02), (-.0195, d), (Z - oh + .02, Z + oh - .02)), ((-W + .0005, W - .0005), (-.0195, d), (Z + H, Z + oh - .02)), ((-W + .0005, W - .0005), (-.0195, d), (Z - oh + .02, Z - H))], dark, .010)
        box("casing back", (-W, W), (d - .03, d - .001), (Z - H, Z + H), kit.flat("casing back", hexc("#231f29"), glow=True), 0)
        studs("frame bolts", [(s * (W + .075), -.165, Z + t * (H + .075)) for s in (-1, 1) for t in (-1, 1)], .026, pale, .005)
        # The broken screen: black glass with a hole, cracks, gears behind.
        rnd = np.random.default_rng(11)
        ang = sorted([*np.linspace(0, 2 * math.pi, 26, endpoint=False), *[math.atan2(s * H, t * W) % (2 * math.pi) for s in (-1, 1) for t in (-1, 1)]])
        rect, hole = [], []
        for i, a in enumerate(ang):
            x, z = math.cos(a), math.sin(a)
            k = min(W / max(abs(x), 1e-6), H / max(abs(z), 1e-6)) * .998
            rect.append((x * k, z * k + Z))
            r = (.62 if i % 2 else .84) + rnd.uniform(-.07, .07)
            hole.append((x * r * .56, z * r * .40 + Z))
        glass = plate("broken glass", rect, hole, (-.070, -.045), black, 0)
        glass.visible_shadow = False
        crack = []
        for i in range(0, len(ang), 2):
            p, q = Vector((*hole[i], 0)), Vector((*rect[i], 0))
            m = p.lerp(q, .45) + Vector((rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), 0))
            ends = [p, m, p.lerp(q, .97)]
            crack.append([tuple(e) for e in ends])
            if i % 4 == 0:
                crack.append([tuple(m), tuple(m + Vector((rnd.uniform(-.16, .16), rnd.uniform(-.12, .12), 0)))])
        kit.mesh("cracks", merge([tube([(p[0], -.074, p[1], .0040, .0025), (q[0], -.074, q[1], .0028, .0025)], 2, 6) for l in crack for p, q in zip(l, l[1:]) if math.dist(p, q) > .01]), kit.flat("cracks", hexc("#a9b4c6"), glow=True)).visible_shadow = False
        edge = merge([tube([(p[0], -.0725, p[1], .006, .003), (q[0], -.0725, q[1], .006, .003)], 2, 6) for p, q in zip(hole, hole[1:] + hole[:1])])
        kit.mesh("broken edge", edge, kit.flat("broken edge", hexc("#66718a"), glow=True)).visible_shadow = False
        out["gears"] = []
        for x, z, r, n, y, c in ((.17, -.06, .22, 12, .06, "#7c6a62"), (-.17, .10, .17, 10, .10, "#5f5660"), (-.14, -.20, .15, 9, .04, "#6e6068"), (.36, .20, .14, 9, .11, "#5f5660")):
            g = root("gear", (x, 0, Z + z))
            gather(g, lambda: gear("gear", r, n, y, T("gear" + c, c)))
            out["gears"].append(g)
        out["slot"] = root("slot", (-.005, .02, Z + .02))
        out["deal"] = kit.picture("deal", (-W + .001, W - .001), (Z - H + .001, Z + H - .001), -.10, PICS / "deal.png")
        # Legs, console with the big button.
        for s in (-1, 1):
            box("leg", (s * .55 - .07, s * .55 + .07), (.02, .20), (0, Z - oh + .019), dark, .010)
        side = [(-.72, 0), (-.02, 0), (-.02, .98), (-.34, .98), (-.72, .70)]
        o = kit.mesh("console", ([(x, y, z) for x in (-.52, .52) for y, z in side], [tuple(range(5)), tuple(range(5, 10))[::-1]] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]), steel, False)
        kit.edges(o, .012)
        box("console plinth", (-.58, .58), (-.78, -.0), (.0, .06), dark, .010)
        studs("console bolts", [(s * .45, -.722, z) for s in (-1, 1) for z in (.14, .60)], .018, pale, .004)
        b = out["button"] = root("button", (0, -.53, .84))
        b.rotation_euler.x = math.atan2(.28, .38)
        turned("button seat", Vector((0, -.53, .84)), Vector((0, -.28, .38)), [(-.01, .17), (.03, .17), (.045, .15)], dark, .007, 40, (1,))
        gather(b, lambda: turned("button", (0, 0, .03), UP, [(0, .125), (.045, .125), (.07, .10), (.078, .05), (.079, .005)], T("button", "#f0641e"), .007, 40))
        for x in (.70, .82):
            pipe("screen pipe", [(x, -.05, Z - oh + .03), (x, -.05, .30 + (x - .7)), (x + .6, -.05, .30 + (x - .7))], .035, dark, .006)
    gather(base, make)
    return out


def build():
    old = set(bpy.data.objects)
    X0, X1, Y0, Y1, H = -7.0, 8.0, -7.0, 12.0, 4.6
    wall, floor_, post, beam, seam = T("wall", "#5b5a70"), T("floor", "#8b8494"), T("post", "#857d8c"), T("beam", "#4c4a5e"), T("seam", "#746e80")
    dark, yellow, red = T("dark", "#3b3a4a"), T("rail", "#c99a30"), T("red pipe", "#a83a38")
    box("room floor", (X0, X1), (Y0, Y1), (-.2, 0), floor_, 0)
    box("room ceiling", (X0, X1), (Y0, Y1), (H, H + .2), T("ceiling", "#3f3e50"), 0)
    box("room wall", (X0, X1), (Y1, Y1 + .2), (0, H), wall, 0)
    for s in ((X0 - .2, X0), (X1, X1 + .2)):
        box("room wall", s, (Y0, Y1), (0, H), wall, 0)
    for i in range(-3, 4):
        box("room seam", (i * 2.4 - .008, i * 2.4 + .008), (Y0, Y1), (0, .003), seam, 0)
    for i in range(-2, 5):
        box("room seam", (X0, X1), (i * 2.4 - .008, i * 2.4 + .008), (0, .003), seam, 0)
    box("room stripe", (X0, X1), (5.3, 5.42), (.003, .006), yellow, 0)
    for y in (4.2, 8.6):
        box("room beam", (X0, X1), (y - .22, y + .22), (H - .50, H - .001), beam, .014)
        for x in (-5.0, -.55, 3.0, 6.6):
            box("room post", (x - .28, x + .28), (y - .28, y + .28), (0, H - .95), post, .014)
            kit.slab("room post head", [(x - .28, H - .949), (x + .28, H - .949), (x + .80, H - .501), (x - .80, H - .501)], (y - .279, y + .279), post, .014)
    pipe("room red pipe", [(X0, 7.2, 3.55), (X1, 7.2, 3.55)], .07, red, .009)
    pipe("room grey pipe", [(X0, 7.6, 3.85), (X1, 7.6, 3.85)], .10, dark, .009)
    # Gallery along the far wall.
    box("room gallery", (X0, X1), (10.6, Y1), (2.0, 2.2), beam, .014)
    for z in (2.65, 3.10):
        solid("room gallery rail", tube([(X0, 10.7, z, .03, .03), (X1, 10.7, z, .03, .03)], 4, 10, UP), yellow, .008)
    for x in np.arange(X0 + .5, X1, 1.5):
        solid("room gallery post", tube([(x, 10.7, 2.2, .03, .03), (x, 10.7, 3.10, .03, .03)], 4, 10), yellow, .008)
    lamps = []
    for x, y in ((.75, 3.0), (3.1, 2.6), (4.9, 6.2), (-2.6, 6.4), (1.3, 6.6)):
        hanging_lamp((x, y, 3.05), .27, H)
        if y > 5:
            lamps.append(light("lamp light", (x, y, 3.05), (x, y, 0), 420, 86))
    out = machine((-1.62, 2.55, 0), .16)
    out.update(screen((2.05, 1.75, 0), -.20))

    # Doorway in the wall behind the usual camera: a frame, two leaves that open into the hall, bright light behind.
    gate, leafs = root("gate", (0, Y0, 0), math.pi), []
    A, HD = 1.32, 2.40
    pale, metal, brass = T("gate wall", "#54536a"), T("gate door", "#7d8a86"), T("brass", "#e0a336")

    def gate_parts():
        for x in ((-X1, -A), (A, -X0)):
            box("room front", x, (0, .2), (0, H), pale, 0)
        box("room front", (-A, A), (0, .2), (HD, H), pale, 0)
        for s in (-1, 1):
            x0 = A + .16 if s > 0 else -X1
            gather(root("room joints", (0, 0, 0)), lambda: bricks("room joints", x0, x0 + 4.5 if s > 0 else -A - .16, 0, H, T("joint", "#403f54"), seed=4 + s))
        blocks("gate frame", [((-A - .14, -A), (-.06, .21), (0, HD + .14)), ((A, A + .14), (-.06, .21), (0, HD + .14)), ((-A, A), (-.06, .21), (HD, HD + .14))], T("gate frame", "#5f6a6a"), .012)
        for s in (-1, 1):
            leaf = root("leaf", (s * (A - .005), -.07, 0))

            def leaf_parts():
                w = A - .012
                x = lambda a, b: tuple(sorted((-s * a, -s * b)))
                box("leaf", x(0, w), (0, .055), (.012, HD - .012), metal, .012)
                for y in ((-.014, -.001), (.056, .069)):
                    blocks("leaf panel", [(x(.16, w - .16), y, (.20, .92)), (x(.16, w - .16), y, (1.22, HD - .2))], T("leaf panel", "#8c9994"), .010)
                    box("leaf plate", x(w - .13, w - .04), y, (.94, 1.20), brass, .006)
                    side = -1 if y[0] < 0 else 1
                    solid("leaf knob", merge([kit.ball((-s * (w - .085), (y[0] if side < 0 else y[1]) + side * .055, 1.10), (.042, .042, .042)), lathe((-s * (w - .085), (y[0] if side < 0 else y[1]), 1.10), (0, side, 0), [(0, .018), (.05, .018)], 16)]), brass, .005)
                for z in (.35, 1.2, 2.05):
                    turned("leaf hinge", (0, -.012, z), UP, [(0, .022), (.14, .022)], brass, .005, 16)
            gather(leaf, leaf_parts)
            leaf.rotation_euler.z = s * 1.95
            leafs.append(leaf)
        glow = lambda n, c: kit.flat(n, hexc(c), glow=True)
        out["behind"] = [box("room light", (-3, 3), (1.6, 1.7), (-.2, 3.2), glow("light", "#fff6d0"), 0), box("room light floor", (-3, 3), (.2, 1.6), (-.2, -.001), glow("light floor", "#ffe9a8"), 0),
                         *[box("room light side", x, (.2, 1.6), (0, 3.2), glow("light side", "#ffeeb8"), 0) for x in ((-A - .16, -A - .15), (A + .15, A + .16))], box("room light top", (-A - .15, A + .15), (.2, 1.6), (HD + .15, HD + .16), glow("light side", "#ffeeb8"), 0)]
    gather(gate, gate_parts)
    key = kit.sun(SUN["10a"], 4)
    key.data.color, key.name = (0, 0, 1), "key"
    door_light = light("door light", (0, Y0 - 1.5, 2.0), (0, Y0 + 3, .3), 0, 100)
    out.update(doors=leafs, key=key, lamps=lamps, door_light=door_light)
    finish("basement", old, ("room", "gauge", "band", "casing", "console bolts", "frame", "screen pipe"))
    return out


# ---------- the stairs and the manual ----------

def stairs():
    old = set(bpy.data.objects)
    wall, floor_, stone, seam, dark = T("wall", "#7a7680"), T("floor", "#7f7a82"), T("step", "#8d8890"), T("joint", "#57535e"), T("dark", "#4a4852")
    rail, wood = T("rail", "#8a7f7c"), T("wood", "#8a6238")
    X0, X1, Y0, W, H, L = -3.0, 8.0, -6.5, 1.3, 3.0, 11.0
    top = 4.3
    box("room floor", (X0, X1), (Y0, .001), (-.2, 0), floor_, 0)
    box("room wall", (X0, -W), (0, .2), (0, top), wall, 0)
    box("room wall", (W, X1), (0, .2), (0, top), wall, 0)
    box("room wall", (-W, W), (0, .2), (H + .1, top), wall, 0)
    box("room wall", (X0 - .2, X0), (Y0, .2), (0, top), wall, 0)
    box("room wall", (X1, X1 + .2), (Y0, .2), (0, top), wall, 0)
    box("room ceiling", (X0, X1), (Y0, 0), (H + .1, H + .2), T("ceiling", "#55515c"), 0)
    for x in np.arange(X0 + .5, X1, 1.1):
        box("room joist", (x - .07, x + .07), (Y0, -.001), (H - .06, H + .099), wood, .010)
    for s in (-1, 1):
        box("room side", tuple(sorted((s * W, s * (W + .2)))), (.2, L), (0, top), wall, 0)
        r = root("room joints", (s * (W - .001), 5.6, 0), -s * math.pi / 2)
        gather(r, lambda: bricks("room joints", -5.4, 5.4, 0, top, seam, seed=7 + s))
    gather(root("room joints", (0, -.001, 0)), lambda: (bricks("room joints", W, X1, 0, H, seam, seed=3, keep=.8), bricks("room joints", X0, -W, 0, H, seam, seed=5)))
    # Ten steps, a passage at the top with an arch and a caged lamp.
    n = 10
    side = [(0, 0)] + [p for i in range(n) for p in ((.30 * i, .18 * (i + 1)), (.30 * (i + 1), .18 * (i + 1)))] + [(3.0, 0)]
    m = len(side)
    for i in range(n):
        box("step", (-W + .001, W - .001), (.30 * i, 3.0 if i == n - 1 else .30 * (i + 1) + .02), (.18 * i, .18 * (i + 1)), stone, .012)
    box("room top floor", (-W, W), (3.0, L), (TOP - .2, TOP - .001), floor_, 0)
    box("room top ceiling", (-W, W), (.2, L), (top - .1, top), dark, 0)
    box("room top end", (-W, W), (L, L + .2), (TOP - .1, top), T("end", "#4a4852"), 0)
    for y in (3.3, 6.0, 8.6):
        blocks("room arch", [((-W, -W + .28), (y, y + .30), (TOP, top - .45)), ((W - .28, W), (y, y + .30), (TOP, top - .45)), ((-W, W), (y, y + .30), (top - .4495, top - .10))], dark, .012)
    blocks("crate", [((.35, .95), (9.2, 9.8), (TOP, TOP + .55)), ((.42, .86), (9.25, 9.7), (TOP + .551, TOP + .95))], wood, .012)
    pipe("room top pipe", [(-W, 4.6, 3.75), (.80, 4.6, 3.75), (.80, 9, 3.75)], .08, dark, .008)
    cx, cy, cz = .80, 5.3, 3.35
    cage = root("cage", (cx, cy, cz))

    def cage_parts():
        glow = lambda n_, c: kit.flat(n_, hexc(c), glow=True)
        turned("cage top", (0, 0, .13), UP, [(0, .12), (.05, .11), (.10, .05), (.32, .04)], dark, .006, 28)
        solid("cage bulb", kit.ball((0, 0, 0), (.085, .085, .13)), glow("bulb", "#ffd98a"), 0)
        solid("cage wire", merge([hoop((0, 0, z), UP, .115, .008, 28) for z in (-.08, .04)] + [tube([(math.sin(a) * r, math.cos(a) * r, z, .008, .008) for r, z in ((.115, .14), (.115, -.08), (.05, -.16), (0, -.17))], 14, 8) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]), dark, .003)
    gather(cage, cage_parts)
    for o in cage.children:
        o.visible_shadow = False

    # Handrails beside the steps, pipes on the walls.
    for s in (-1, 1):
        x = s * (W - .11)
        solid("rail", tube([(x, -.45, .74, .032, .032), (x, -.30, .86, .032, .032), (x, 0, 1.02, .032, .032), (x, 3.0, 2.82, .032, .032), (x, 3.25, 2.90, .032, .032), (x, 3.6, 2.90, .032, .032)], 60, 14), rail, .008)
        for y in (.15, 1.65, 2.85):
            z = .18 * (int(y / .30) + 1)
            solid("rail post", tube([(x, y, z, .022, .022), (x, y, 1.02 + y * .6, .022, .022)], 4, 12), rail, .007)
    for i, z in enumerate((2.62, 2.86)):
        pipe("room pipe", [(-W + .10, .21, z), (-W + .10, 4.6, z + 1.1)], .07, dark, .008)
    pipe("room pipe big", [(W - .16, .9, 4.2), (W - .16, .9, 2.55), (W - .16, 3.2, 2.55), (W - .16, 3.2, 4.2)], .13, dark, .010, .3)
    # Wall with the manual; crate, tool box and a pipe on the left of it.
    (mx, mz), w, h = MANUAL, 1.62, .90
    box("manual board", (mx - w - .06, mx + w + .06), (-.045, -.006), (mz - h - .06, mz + h + .06), T("board", "#e9dfc8"), .012)
    manual = lit("manual", (mx - w, mx + w), (mz - h, mz + h), -.050, PICS / "manual.png")
    studs("manual screws", [(mx + s * (w + .015), -.048, mz + t * (h + .015)) for s in (-1, 1) for t in (-1, 1)], .022, T("screw", "#a7a4ac"), .004)
    pipe("room pipe", [(X1, -.16, 2.80 + .09), (1.42, -.16, 2.89), (1.42, -.16, 1.75), (W + .01, -.16, 1.75)], .075, dark, .009)
    stock = root("tool crate", (1.95, -.42, 0))

    def crate():
        box("tool crate", (-.33, .33), (-.27, .27), (0, .58), wood, .012)
        blocks("tool crate slats", [((-.35, .35), (-.29, -.271), (z, z + .09)) for z in (.0, .49)] + [((x, x + .08), (-.285, -.271), (.0905, .4895)) for x in (-.35, .27)], T("slat", "#a07544"), .008)
        box("tool chest", (-.22, .22), (-.14, .14), (.581, .80), T("chest", "#4f6a52"), .010)
        box("tool chest lid", (-.235, .235), (-.155, .155), (.801, .86), T("chest", "#4f6a52"), .010)
        solid("tool chest handle", tube([(-.10, 0, .86, .012, .012), (-.09, 0, .92, .012, .012), (.09, 0, .92, .012, .012), (.10, 0, .86, .012, .012)], 16, 10), dark, .004)
    gather(stock, crate)
    below = light("below", (.6, -2.4, 1.0), (0, 1.6, 1.4), 520, 130)
    passage = light("passage", (cx, cy - .05, cz - .2), (cx, cy, 0), 700, 178)
    key = kit.sun(SUN["09c"], 0)
    key.data.color, key.name = (0, 0, 1), "key"
    finish("basement", old, ("room", "rail", "manual", "crate"))
    return dict(below=below, passage=passage, key=key, cage=cage, manual=manual)
