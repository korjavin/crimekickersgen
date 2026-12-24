"""Front of the company building (scenes 2 and 4). Metres; the front stands along x at y 0 and looks to -Y, cameras stand at -Y and look to +Y.

    kit.stage(night=street.LOOK["day" or "evening"]); place = front.build("morning" or "dusk")

Free floor: x -14..14, y -14..-1.4, z 0. A canopy block x -5.5..5.5 stands 1.2 m out of the wall over the two ways in; it is 3.3 m high inside.
Glass door for people x -2.8..-0.2, 2.3 high. Freight hatch x 1.5..4.0, z 0.10 to 1.50: a person must bend, a box fits. Behind both is a shallow stage room that
only fills the opening. Cameras: from x -9..9, y -14..-4 up to 5 m high; nothing is built behind them.

build() adds its own light. "sun" may be turned per shot: white in the morning; at dusk a blue lamp for the sky, and red lamps paint warm light (see street.py).
snow=False gives the green look of the storyboard pictures: leaves, bare hedges.

build() returns a dict: sun, sky, doors [left, right] (hinges: turn z to -1.2 / 1.2 to open outwards), hatch (hinge: x 0 shut, OPEN open), door_light and hatch_light (materials: emission
colour; RED, GREEN, OFF), and the spots at_door, at_hatch to stand on."""
import math
import random

import bpy
import kit
from kit import ball, hexc, tube
from mathutils import Matrix, Vector
from sets import street
from sets.street import GLASS, INKY, cube, empty, lathe, light, moved, parts, patch, pour, prism, ridge
from sets.vehicles import letters

OPEN = -math.radians(104)
RED, GREEN, OFF = "#ff3b2e", "#3dff5a", "#5a4a4c"
KINDS = {"morning": "day", "dusk": "evening"}


def signal(name, x, z, y, colour):
    """A small lamp on the wall with a flat halo of its own colour; both follow one material each."""
    on = colour != OFF
    m = kit.flat(name, hexc(colour), glow=True)
    kit.box(name + ".case", (x - .24, x + .24), (y - .09, y), (z - .085, z + .085), street.paint(INKY), .010).visible_shadow = False
    o = kit.box(name, (x - .19, x + .19), (y - .11, y - .09), (z - .045, z + .045), m, 0)
    o.visible_shadow = False
    if on:
        for k, (r, mixed) in enumerate(((.46, .16), (.32, .34))):
            halo = kit.mesh(name + ".halo", prism([(x + 1.35 * a, z + b) for a, b in kit.oval(0, 0, r, r * .62, 40)], (y - .012 - .012 * k, y - .002), "y"), veil(name + f".halo{k}", colour, mixed), False)
            halo.visible_shadow = False
    return m


def veil(name, colour, amount):
    """See-through colour, for window panes and halos."""
    m = kit.flat(name, hexc(colour), glow=True)
    N, L = m.node_tree.nodes, m.node_tree.links
    e, out, mix = next(n for n in N if n.type == "EMISSION"), next(n for n in N if n.type == "OUTPUT_MATERIAL"), N.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = amount
    L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    L.new(e.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


def leafy(name, spots, seed=0):
    """Tree tops: heaps of round tufts."""
    rnd = random.Random(seed)
    light_, dark = [], []
    for c, r in spots:
        dark.append(ball(c, (r, r, r * .8)))
        for k in range(7):
            a = k * 2.4 + rnd.random()
            light_.append(ball((c[0] + r * .62 * math.cos(a), c[1] + r * .62 * math.sin(a), c[2] + r * rnd.uniform(.1, .5)), (r * .5, r * .5, r * .42)))
    pour(name, {"#4a7436": dark, "#6d9a3c": light_}, .012, None, True)


def build(kind="morning", snow=True):
    dusk = kind == "dusk"
    assert kit.NIGHT == street.LOOK[KINDS[kind]], f"start with kit.stage(night=street.LOOK[{KINDS[kind]!r}])"
    bag, white, back = parts(), [], parts()
    wall, trim, frame = "#d8cbbd", "#b9ac9f", "#4a5060"
    # Wings, set back, with two bands of windows.
    for x0, x1 in ((-17, -5.5), (5.5, 17)):
        back[wall].append(cube((x0, x1), (.8, 9), (-.3, 6.7)))
        back[trim] += [cube((x0, x1), (.62, 9), (6.7, 6.95)), cube((x0, x1), (.70, .8), (3.42, 3.62)), cube((x0, x1), (.68, .8), (0, .55))]
        n = 4
        for lo, hi in ((1.15, 2.85), (4.2, 5.9)):
            for i in range(n):
                a, b = x0 + .5 + (x1 - x0 - .6) * i / n, x0 + .5 + (x1 - x0 - .6) * (i + 1) / n - .4
                lit = dusk and (i * 5 + round(lo) + (x0 > 0)) % 3 != 1
                back[frame].append(cube((a - .08, b + .08), (.74, .8), (lo - .08, hi + .08)))
                back["*#ffc878" if lit else GLASS].append(cube((a, b), (.71, .74), (lo, hi)))
                back[frame] += [cube((a + (b - a) * k / 3 - .035, a + (b - a) * k / 3 + .035), (.67, .71), (lo, hi)) for k in (1, 2)] + [cube((a, b), (.67, .71), (lo + .42, lo + .49))]
                back["#c3dcf0" if not lit else "*#ffe6b0"].append(prism([(a + .15, lo + .55), (a + .42, lo + .55), (a + .80, hi - .1), (a + .53, hi - .1)], (.695, .71), "y"))
                white.append(ridge((a - .1, .68, lo - .08), (b + .1, .68, lo - .08), .09, .08, i, .5))
        white.append(ridge((x0, .75, 6.95), (x1, .75, 6.95), .26, .16, x0, .7))
    # Canopy block on two pillars.
    bag[wall] += [cube((-5.5, 5.5), (-1.2, 6), (3.3, 7.3)), cube((-5.5, -4.35), (-1.2, .8), (-.3, 3.3)), cube((4.35, 5.5), (-1.2, .8), (-.3, 3.3))]
    bag[trim] += [cube((-5.62, 5.62), (-1.36, 6.1), (7.3, 7.52)), *[cube(x, (-1.26, .8), (-.3, .34)) for x in ((-5.56, -4.29), (4.29, 5.56))]]
    white += [ridge((-5.5, -1.18, 7.52), (5.5, -1.18, 7.52), .3, .18, 3, .7), ridge((-4.6, -1.36, 6.62), (4.6, -1.36, 6.62), .12, .10, 5, .4)]
    # Wall behind it with the openings: glass front x -4 to 0.95, hatch x 1.5 to 4.0.
    H0, H1, Z0, Z1 = 1.5, 4.0, .10, 1.50
    bag[wall] += [cube((-4.35, -4.0), (0, .25), (0, 3.3)), cube((.95, H0), (0, .25), (0, 3.3)), cube((H1, 4.35), (0, .25), (0, 3.3)), cube((-4.0, .95), (0, .25), (2.78, 3.3)), cube((H0, H1), (0, .25), (Z1, 3.3)), cube((H0, H1), (0, .25), (-.2, Z0))]
    for x in (-3.96, -2.86, -.14, .91):
        bag[frame].append(cube((x - .05, x + .05), (.02, .16), (0, 2.78)))
    bag[frame] += [cube((-4.0, .95), (.03, .15), (2.32, 2.42)), cube((-4.0, .95), (.02, .16), (2.69, 2.78)), cube((-4.0, -2.9), (.03, .15), (0, .12)), cube((-.1, .95), (.03, .15), (0, .12))]
    bag["#777d8c"] += [cube((H0 - .09, H0), (-.03, .25), (Z0 - .06, Z1 + .09)), cube((H1, H1 + .09), (-.03, .25), (Z0 - .06, Z1 + .09)), cube((H0, H1), (-.03, .25), (Z1, Z1 + .09)), cube((H0 - .09, H1 + .09), (-.12, .25), (.02, Z0))]
    pour("front.wings", back, .024, shadow=False)
    pour("front.block", bag, .016)
    # Glass doors, each on its hinge.
    pane = veil("front.pane", "#a9cbe6" if not dusk else "#ffdfa8", .20)
    shine = veil("front.shine", "#eaf5ff" if not dusk else "#fff0cc", .32)

    def glass(x, z, y, parent=None):
        for geo, m in ((cube(x, (y, y + .012), z), pane), *((prism([(x[0] + (x[1] - x[0]) * a, z[0] + .25), (x[0] + (x[1] - x[0]) * (a + .16), z[0] + .25), (x[0] + (x[1] - x[0]) * (a + .52), z[1] - .2), (x[0] + (x[1] - x[0]) * (a + .36), z[1] - .2)], (y - .015, y - .004), "y"), shine) for a in ((.12,) if z[1] - z[0] > 1 else ()))):
            o = kit.mesh("front.glass", geo, m, False)
            o.parent, o.visible_shadow = parent, False
    for x in ((-3.91, -2.91), (-.09, .86)):
        glass(x, (.12, 2.32), .09)
    glass((-3.91, .86), (2.42, 2.69), .09)
    doors = []
    for s, hx in ((1, -2.81), (-1, -.19)):
        hinge, leaf, w = empty("front.door", (hx, .09, 0)), parts(), 1.30
        X = lambda a, b: tuple(sorted((s * a, s * b)))
        leaf[frame] += [cube(X(.0, .09), (-.05, .05), (.03, 2.30)), cube(X(w - .09, w), (-.05, .05), (.03, 2.30)), cube(X(.09, w - .09), (-.05, .05), (.03, .20)), cube(X(.09, w - .09), (-.05, .05), (2.18, 2.30))]
        pour("front.door", leaf, .012, hinge)
        pour("front.door", {"#e6e8ee": [tube([(s * (w - .17), -.06, .85, .018, .018), (s * (w - .17), -.15, .92, .022, .022), (s * (w - .17), -.15, 1.48, .022, .022), (s * (w - .17), -.06, 1.55, .018, .018)], 14, 8)]}, .008, hinge, True)
        glass(X(.09, w - .09), (.20, 2.18), 0, hinge)
        doors.append(hinge)
    # What is seen through the glass: a lobby that shines by itself.
    c = (lambda d, n: "*" + (n if dusk else d))
    inside = parts()
    inside[c("#7e93a8", "#d9a25e")].append(cube((-4.3, 1.2), (5.0, 5.1), (0, 3.3)))
    inside[c("#a9b7c4", "#c08a55")].append(cube((-4.3, 1.2), (.26, 5.0), (-.05, 0)))
    inside[c("#5f7488", "#b98549")] += [cube((-4.34, -4.3), (.26, 5.0), (0, 3.3)), cube((1.2, 1.24), (.26, 5.0), (0, 3.3))]
    inside[c("#93a6b8", "#e6b36c")].append(cube((-4.3, 1.2), (.26, 5.0), (3.02, 3.08)))
    inside[c("#f4fbff", "#fff3cf")] += [cube((x, x + 1.3), (y, y + .22), (2.98, 3.02)) for x in (-3.8, -1.3) for y in (1.5, 3.2)]
    inside[c("#8a5f42", "#8f5a34")].append(cube((-1.9, .7), (3.4, 4.0), (0, 1.0)))
    inside[c("#c4ccd4", "#f0cf98")].append(cube((-2.0, .8), (3.3, 4.1), (1.0, 1.08)))
    inside[c("#4a5668", "#8a6242")] += [cube((-3.7, -2.5), (4.93, 5.0), (0, 2.3)), cube((-3.14, -3.06), (4.90, 4.93), (.02, 2.28))]
    pour("front.lobby", inside, .012, shadow=False)
    for x, y in ((-3.45, 1.3), (.45, 1.2)):
        pour("front.plant", {c("#c9ced6", "#e0bd8c"): [cube((x - .2, x + .2), (y - .2, y + .2), (0, .5))]}, .010, shadow=False)
        leaves = [tube([(x, y, .5, .02, .01), (x + .22 * math.cos(a), y + .22 * math.sin(a), .95 + .12 * (k % 3), .075, .012), (x + .45 * math.cos(a), y + .45 * math.sin(a), .85 + .2 * (k % 3), .01, .006)], 9, 8, (-math.sin(a), math.cos(a), 0)) for k in range(9) for a in (k * 2.4,)]
        pour("front.plant", {c("#4b7a55", "#5f7a34"): leaves}, .008, None, True, False)
    # Store room behind the hatch, and the flap.
    store = parts()
    store[c("#5b5f6b", "#8f7c62")] += [cube((H0 - .4, H1 + .4), (3.0, 3.1), (-.1, 2.0)), cube((H0 - .44, H0 - .4), (.26, 3.0), (-.1, 2.0)), cube((H1 + .4, H1 + .44), (.26, 3.0), (-.1, 2.0))]
    store[c("#454954", "#6b5c4c")] += [cube((H0 - .4, H1 + .4), (.26, 3.0), (.04, .09)), cube((H0 - .4, H1 + .4), (.26, 3.0), (2.0, 2.04))]
    store["*#b9793f"] += [cube((H0 + .25 + dx, H0 + .78 + dx), (1.5, 2.1), (z, z + .40)) for dx, z in ((0, .22), (.57, .22), (.25, .64))]
    store["*#8a5a34"].append(cube((H0 + .15, H0 + 1.45), (1.4, 2.2), (.10, .19)))
    store["*#3f424e"] += [cube((x - .03, x + .03), (2.2, 2.26), (.09, 1.9)) for x in (H1 - .9, H1 + .2)] + [cube((H1 - .93, H1 + .23), (2.2, 2.7), (z, z + .05)) for z in (.5, 1.05)]
    store["*#a86c38"] += [cube((H1 - .78 + dx, H1 - .40 + dx), (2.25, 2.6), (z, z + .33)) for dx, z in ((0, .55), (.45, .55), (.2, 1.10))]
    store["*#fff0c0" if dusk else "*#cfd6de"].append(cube((H0 + .7, H0 + 1.5), (1.2, 1.32), (1.93, 1.99)))
    pour("front.store", store, .010, shadow=False)
    hatch, flap, w, h = empty("front.hatch", ((H0 + H1) / 2, -.05, Z1)), parts(), (H1 - H0) / 2, Z1 - Z0
    flap["#a7adb9"].append(cube((-w, w), (-.05, .02), (-h, 0)))
    flap["#8b919f"].append(cube((-w + .16, w - .16), (.02, .035), (-h + .28, -.14)))
    flap["#8b919f"] += [cube((-w + .14, w - .14), (-.062, -.05), (z, z + .035)) for z in (-.35, -.62, -.89)]
    flap[INKY].append(cube((-.22, .22), (-.11, -.05), (-h + .30, -h + .35)))
    n = 13
    for i in range(n):                                               # warning stripes along the lower edge, slanted, on both faces and the rim
        a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
        lean = lambda x: max(-w, min(w, x + .10))
        flap["#f2b32a" if i % 2 == 0 else "#33343c"].append(prism([(a, -h - .012), (b, -h - .012), (lean(b), -h + .17), (lean(a) if i else -w, -h + .17)], (-.066, .036), "y"))
    pour("front.hatch", flap, .010, hatch)
    hatch.rotation_euler.x = OPEN if dusk else 0
    door_light = signal("front.door_light", -1.5, 3.03, 0, RED if dusk else GREEN)
    hatch_light = signal("front.hatch_light", (H0 + H1) / 2, 2.62, 0, GREEN if dusk else RED)
    # The sign, screwed on over what the place used to be.
    old = letters("front.old_sign", "SCHOOL CANTEEN", 7.6, "#a8988b", .012, slant=0)
    old.location = (0, -1.21, 4.42)
    rnd = random.Random(8)
    worn = [prism([(x + r * k * math.cos(2 * math.pi * i / 14), z + .5 * r * k * math.sin(2 * math.pi * i / 14)) for i in range(14) for k in (rnd.uniform(.55, 1.2),)], (-1.236, -1.224), "y") for x, z, r in ((-3.3, 4.62, .28), (-2.1, 4.25, .22), (-.9, 4.60, .20), (.55, 4.28, .25), (1.7, 4.55, .2), (2.8, 4.24, .28), (3.6, 4.6, .2))]
    chips = [prism([(x + r * k * math.cos(2 * math.pi * i / 11), z + .45 * r * k * math.sin(2 * math.pi * i / 11)) for i in range(11) for k in (rnd.uniform(.6, 1.2),)], (-1.216, -1.19), "y") for x, z, r in ((-4.7, 4.3, .5), (4.6, 4.35, .55), (-4.2, 3.72, .4), (3.4, 3.75, .5), (-.4, 3.76, .35))]
    pour("front.worn", {wall: worn}, 0, shadow=False)
    pour("front.chips", {"#c6b3a2": chips}, 0, shadow=False)
    board = parts()
    board["*#f4711f" if dusk else "#ee6420"].append(cube((-4.7, 4.7), (-1.36, -1.22), (4.72, 6.62)))
    board["#f98a3c"].append(cube((-4.58, 4.58), (-1.372, -1.36), (6.46, 6.52)))
    board["#d9dce2"] += [moved(lathe([(.085, 0), (.085, .03), (.05, .045)], 14), Matrix.Translation((x, -1.36, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")) for x in (-4.48, 4.48) for z in (4.92, 6.32)]
    pour("front.sign", board, .018)
    name = letters("front.sign", "GASTRODEFENSE", 8.3, "*#fff1dc" if dusk else "#fff1dc", .04, ink=.022)
    name.location, name.scale.z = (0, -1.42, 5.66), 1.25
    bpy.data.objects[name.name + ".ink"].location, bpy.data.objects[name.name + ".ink"].scale.z = name.location, 1.25
    # Lamps on the pillars and under the canopy.
    for x in (-4.92, 4.92):
        pour("front.lamp", {"*#fff0bf" if dusk else "#f2efe6": [cube((x - .11, x + .11), (-1.36, -1.24), (2.0, 2.6))], INKY: [cube((x - .14, x + .14), (-1.39, -1.2), z) for z in ((1.92, 2.0), (2.6, 2.68))]}, .010)
        if dusk:
            light("front.lamp", (x, -1.62, 2.75), 260, size=90)
    for x in (-3, 0, 3):
        o, = pour("front.lamp", {"*#fff3cc" if dusk else "*#fdf8ea": [moved(lathe([(.22, 0), (.22, .03)], 20), Matrix.Translation((x, -.62, 3.275)))]}, .010, shadow=False)
    if dusk:
        light("front.lamp", (-1.5, -.75, 3.2), 300, size=96)
    # Ground, hedges, trees.
    stone = "#cdc3bc"
    pour("front.ground", {stone: [cube((-40, 40), (-16, 9), (-.4, 0))]}, 0)
    seams = [cube((x - .012, x + .012), (-16, .8), (-.01, .006)) for x in range(-20, 21, 2)] + [cube((-20, 20), (y - .012, y + .012), (-.01, .006)) for y in (-15, -13, -11, -9, -7, -5, -3, -1.3)]
    pour("front.seam", {"#9d9296": seams}, 0, shadow=False)
    pour("front.mat", {"#5a5d68": [cube((-2.9, -.1), (-1.15, -.25), (0, .03))]}, .012)
    for x0, x1 in ((-15, -6.3), (6.3, 15)):
        pour("front.bed", {trim: [cube((x0, x1), (-1.7, .55), (0, .42))]}, .016)
        rnd, tufts = random.Random(round(x0)), {"#4a7436": [cube((x0 + .15, x1 - .15), (-1.30, .30), (.40, 1.12))], "#6d9a3c": []}
        for i in range(int((x1 - x0) / .27)):
            for y, z in ((-1.32, .60), (-1.34, .85), (-1.22, 1.08), (-.85, 1.18), (-.4, 1.2)):
                q = rnd.uniform(.15, .23)
                tufts["#6d9a3c" if rnd.random() < .6 else "#4a7436"].append(ball((x0 + .2 + i * .27 + rnd.uniform(-.08, .08), y, z + rnd.uniform(-.06, .06)), (q, q, q * .8)))
        pour("front.hedge", tufts, .010, None, True)
        white += [ridge((x0 + .3, -.62, 1.30), (x1 - .3, -.62, 1.30), .46, .17, x0, .6), ridge((x0 - .2, -1.85, 0), (x1 + .1, -1.85, 0), .36, .2, x1, .6)]
    trees = ((-8.6, -4.6, 3), (9.2, -3.4, 2))
    for x, y, seed in trees:
        if snow:
            street.tree("front.tree", (x, y, 0), 6.4, seed)
        else:
            pour("front.tree", {"#5b4038": [tube([(x, y, -.1, .2, .2), (x + .05, y, 2, .15, .15), (x + .3, y, 4.6, .10, .10)], 14, 10)]}, .012, None, True)
            leafy("front.tree", [((x + dx, y + dy, 4.9 + dz), 1.0) for dx, dy, dz in ((0, 0, 0), (1.2, .2, .3), (-1.1, .1, .3), (.4, -.4, 1.1), (-.5, .5, 1.2), (1.9, .4, 1.0))], seed)
    if snow:
        street.snow("front.snow", white, .013)
        street.snow("front.drifts", [patch(x, y, rx, ry, 0, k) for k, (x, y, rx, ry) in enumerate(((-7.6, -6.2, 1.5, .5), (6.8, -5.2, 1.7, .5), (2.4, -8.6, 1.4, .4), (-3.2, -9.4, 1.2, .35), (7.6, -9, 1.6, .5), (-11, -9, 1.8, .6), (5.6, -2.0, .8, .35)))], 0, shadow=False)
    if dusk:
        sun = kit.sun((.45, .62, -.62), 4)
        sun.data.color = (0, 0, 1)
    else:
        sun = kit.sun((.50, .62, -.68), 3)
    return dict(sun=sun, sky=street.sky(KINDS[kind]), doors=doors, hatch=hatch, door_light=door_light, hatch_light=hatch_light, at_door=Vector((-1.5, -1.0, 0)), at_hatch=Vector(((H0 + H1) / 2, -2.0, 0)))
