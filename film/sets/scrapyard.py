"""Scrapyard on a winter night (17c). Metres; kit.stage(night=scrapyard.NIGHT) first.
The heap stands round the origin, the broken head lies on its top at HEAD and faces -Y. Camera at -Y, x -1.5..1.5, y -4..-2, low, looking to +Y.
Behind it: wrecked cars on the left, a crane with a grab, a shed with lit windows on the right, fence, moon and clouds.
build() returns: head (["lamp"]["glow"] 0..1), grab (empty: turn x or y a little and it swings), key (moonlight), warm (light of the lamps)."""
import math
import random

import bpy
import kit
from kit import ball, box, hexc, tube
from mathutils import Matrix, Vector
from sets import street
from sets.home import facing, group, inked, join, patches, solid

NIGHT = ((1.08, .80, .50), (.52, .60, .86), (.17, .19, .36))               # lamplight, moonlight, darkness
HEAD, SPARK = Vector((.05, .0, .80)), Vector((.05, .02, 1.07))
SHAPE = [(0, 2.3, 1.7), (.25, 1.9, 1.4), (.50, 1.25, .95), (.72, .62, .5), (.80, .3, .25)]
high = lambda q: .80 * (1 - q ** 1.5)                                      # of the heap at q 0..1 from the middle


def gear(r, n=14):
    return [(r * k * math.cos(a), r * k * math.sin(a)) for i in range(n) for a, k in [((i + d) * 2 * math.pi / n, k) for d, k in ((-.27, .82), (-.2, 1), (.2, 1), (.27, .82))]]


def piece(kind, T, rnd):
    l, c = rnd.uniform(.55, 1.15), T(*rnd.choice((("rust", "#a0563a", "#5c3030"), ("rust2", "#7d4a3c", "#4a2c30"), ("iron", "#6c7084", "#3d4058"), ("steel", "#9a9eb0", "#555a74"))))
    if kind == "beam":
        for z in ((-.09, -.07), (.07, .09)):
            box("beam", (-l / 2, l / 2), (-.075, .075), z, c, .008)
        box("beam", (-l / 2, l / 2), (-.012, .012), (-.07, .07), c, .006)
    elif kind == "pipe":
        r = rnd.uniform(.055, .10)
        lie = lambda m: ([(z, x, y) for x, y, z in m[0]], m[1])
        inked("pipe", lie(solid([(-l / 2, r), (l / 2, r)], 24)), c, .008)
        for z in (-l / 2, l / 2 - .06):
            inked("pipe rim", lie(solid([(z, r * 1.25), (z + .06, r * 1.25)], 24)), c, .008)
        kit.mesh("pipe hole", lie(solid([(l / 2 + .002, r * .75), (l / 2 + .004, r * .75)], 20)), T("hole", "#1b1c2c"))
    elif kind == "gear":
        r = rnd.uniform(.16, .26)
        kit.slab("gear", gear(r), (-.03, .03), c, .008)
        for y in (-.034, .034):
            kit.mesh("gear hole", tube([(0, y - .002, 0, r * .3, r * .3), (0, y + .002, 0, r * .3, r * .3)], 2, 18), T("hole", "#1b1c2c"))
    else:
        w = rnd.uniform(.2, .36)
        box("plate", (-l * .4, l * .4), (-w / 2, w / 2), (-.012, .012), c, .008)
        for x in (-.3, 0, .3):
            kit.mesh("rivet", ball((x * l, -w * .36, .014), (.018, .018, .01)), c)


def cloud(x, z, w, seed, F):
    rnd = random.Random(seed)
    for y, up, c in ((71, 0, "#39436c"), (70, -.10, "#252d52")):           # lit rim, dark body
        kit.mesh("cloud", join([ball((x + w * t, y, z + (up + rnd.uniform(-.02, .02)) * w * .3), (w * .2 * (1.1 - abs(t)), .1, w * .11 * (1.25 - 1.6 * abs(t)))) for t in (-.5, -.35, -.2, -.05, .1, .25, .4, .52)]), F("cloud" + c, c, True))


def build():
    assert kit.NIGHT, "kit.stage(night=scrapyard.NIGHT) comes first"
    import things
    from sets.rooftop import lamp_sun
    rnd = random.Random(8)
    T = lambda n, c, d=None: bpy.data.materials.get("yard." + n) or kit.toon("yard." + n, hexc(c), hexc(d) if d else None)
    F = lambda n, c, g=False: bpy.data.materials.get("yard." + n) or kit.flat("yard." + n, hexc(c), g)
    box("yard floor", (-90, 90), (-8, 90), (-.3, 0), T("snow", "#e6ebfa", "#98a6d2"), 0)
    patches("yard tracks", facing([[(x0 - .16 + s, -4, .01), (x0 + .16 + s, -4, .01), (x1 + .16 + s, 30, .01), (x1 - .16 + s, 30, .01)] for x0, x1 in ((-4.4, -1.0), (3.2, 1.6)) for s in (0, 1.5)], (0, 0, 1)), T("track", "#8f9cc6", "#6373a4"))

    # The heap.
    kit.mesh("heap", solid([(z, x, y) for z, x, y in SHAPE], 40), T("heap", "#4a3b44", "#2a2436"))
    for i in range(110):
        q, a = rnd.uniform(.13, 1.02) ** .8, i * 2.4
        o = group("scrap", lambda: piece(rnd.choice(("beam", "beam", "pipe", "plate", "gear", "plate")), T, rnd))
        o.location = (2.2 * q * math.cos(a), 1.6 * q * math.sin(a), max(high(min(q, 1)), 0) + (.04 if q > .4 else -.02))
        if abs(o.location.x) < .6 and -1.1 < o.location.y < .1:
            o.location.z -= .10 if o.location.y > -.5 else .01                                          # nothing in front of his lamp
        o.rotation_euler = (rnd.uniform(-.6, .6) * min(q * 1.6, 1) + (1.1 if i % 7 == 0 and q > .5 else 0), rnd.uniform(-.6, .6) * min(q * 1.6, 1), rnd.uniform(0, 6.3))
    drifts = []
    for i in range(26):
        q, a = rnd.uniform(.42, .98), i * 2.4 + .7
        x, y = 2.2 * q * math.cos(a), 1.6 * q * math.sin(a)
        drifts.append(ball((x, y, high(q) + .11), (rnd.uniform(.10, .24), rnd.uniform(.08, .18), .045)))
    drifts += [street.ridge((-2.7, -1.7, 0), (2.7, -1.8, 0), .4, .16, 3), street.ridge((-2.7, -1.7, 0), (-2.9, 1.5, 0), .4, .2, 4), street.ridge((2.7, -1.8, 0), (2.9, 1.5, 0), .4, .2, 5)]
    head = things.robot_head()
    head.location, head.rotation_euler = HEAD - Vector((0, 0, .06)), (.02, -.13, -.16)
    street.snow("yard.snow", drifts)

    # Cars that nobody drives any more.
    for i, (x, y, z, turn, lean, c) in enumerate(((-7.4, 10.5, 0, 1.9, 0, "#7a4a44"), (-7.0, 10.6, 1.35, 1.4, .06, "#8a8f9c"), (-7.6, 10.4, 2.72, 1.75, -.07, "#8c4038"), (-11.8, 12, 0, 1.2, 0, "#53617e"), (-11.5, 12.2, 1.36, 1.7, .05, "#7a4a44"), (7.6, 14, 0, 1.2, 0, "#53617e"))):
        o = street.car(f"yard.car{i}", (x, y, z), turn, c)
        o.rotation_euler.x = lean

    # Crane with a grab.
    yellow, dark = T("crane", "#c98a2c", "#74502e"), T("dark", "#4a4c5e", "#2a2b40")
    box("crane track", (-3.7, -1.5), (15, 18), (0, .7), dark, .03)
    box("crane body", (-3.6, -1.5), (15.1, 17.8), (.8, 2.1), yellow, .03)
    box("crane cab", (-3.6, -2.6), (15.0, 16.2), (2.1, 3.4), yellow, .03)
    box("crane glass", (-3.45, -2.75), (14.96, 15.0), (2.4, 3.25), F("glass", "#ffcf73", True), .02)
    inked("crane arm", tube([(-2.0, 16, 2.0, .24, .3), (-2.4, 16, 5.0, .22, .28), (-1.5, 16, 7.0, .18, .24)], 30, 12, (0, 1, 0)), yellow, .03)
    inked("crane arm", tube([(-1.6, 16, 7.0, .17, .2), (.4, 16, 6.6, .15, .18), (1.3, 16, 5.6, .12, .14)], 30, 12, (0, 1, 0)), yellow, .03)

    def claw():
        inked("grab", tube([(0, 0, 0, .05, .05), (0, 0, -.9, .05, .05)], 4, 8), dark, .02)
        inked("grab", ball((0, 0, -1.0), (.28, .28, .22)), dark, .03)
        for k in range(4):
            a = k * math.pi / 2 + .5
            u = lambda r, z, w: (r * math.cos(a), r * math.sin(a), z, w, w)
            inked("grab finger", tube([u(.2, -1.0, .09), u(.75, -1.35, .10), u(.70, -1.9, .08), u(.22, -2.25, .03)], 20, 8, (-math.sin(a), math.cos(a), 0)), dark, .025)
    grab = group("grab", claw, (1.3, 16, 5.6))

    # Shed, lamps, fence.
    box("shed", (6.2, 19), (17, 26), (0, 4.6), T("shed", "#5d617c", "#34365a"), .03)
    patches("shed ribs", facing([[(x - .03, 16.98, 0), (x + .03, 16.98, 0), (x + .03, 16.98, 4.6), (x - .03, 16.98, 4.6)] for x in [6.6 + .45 * i for i in range(27)]], (0, -1, 0)), F("rib", "#23264a", True))
    for x in (7.2, 9.8, 12.4):
        box("shed window", (x, x + 1.9), (16.9, 16.96), (2.6, 3.4), F("window", "#ffc25c", True), .03)
    street.snow("yard.roof", [street.ridge((6.0, 17.2, 4.6), (19, 17.2, 4.6), .8, .34, 6)])
    from spark import clear
    for x, y, z in ((4.3, 11, 5.2), (-.4, 24, 5.0), (-14, 22, 5.4)):
        inked("lamp post", tube([(x, y, 0, .07, .07), (x, y, z, .06, .06)], 4, 10), dark, .02)
        for s in (-.32, .32):
            box("lamp", (x + s - .22, x + s + .22), (y - .16, y), (z - .05, z + .26), F("lamp", "#fff0b8", True), .03)
        beam = kit.mesh("lamp beam", ([(x - .4, y - .2, z), (x + .4, y - .2, z), (x + 2.2, y - .3, .1), (x - 2.2, y - .3, .1)], [(0, 1, 2, 3)]), clear("yard.beam", "#ffc878", .10), False)
        beam.visible_shadow = False
        patches("lamp pool", facing([[(x + 2.4 * math.cos(a), y - .3 + 1.5 * math.sin(a), .012) for a in (2 * math.pi * i / 40 for i in range(40))]], (0, 0, 1)), F("pool", "#f0cf9a", True))
    wire = [tube([(x, 28, 0, .05, .05), (x, 28, 2.6, .05, .05)], 2, 6) for x in range(-40, 41, 4)] + [tube([(-40, 28, z, .03, .03), (40, 28, z, .03, .03)], 2, 6) for z in (.5, 1.2, 1.9, 2.6)]
    kit.mesh("fence", join(wire), F("fence", "#2b3258", True))

    # Sky: the moon, clouds lit from behind.
    kit.mesh("moon halo", ball((-21, 74, 31), (5.6, .1, 5.6)), F("halo", "#273566", True))
    kit.mesh("moon", ball((-21, 73, 31), (3.4, .1, 3.4)), F("moon", "#f2f0dc", True))
    for x, z, r in ((-22, 32, .7), (-20.2, 30.2, .5), (-20, 32.4, .35)):
        kit.mesh("moon spot", ball((x, 72.8, z), (r, .05, r)), F("moon spot", "#d2d2c6", True))
    for i, (x, z, w) in enumerate(((-13, 27, 20), (14, 36, 24), (-34, 23, 18), (30, 22, 20), (4, 18, 22))):
        cloud(x, z, w, i, F)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("cloud", "moon", "fence", "lamp", "yard floor", "crane", "shed")):
            o.visible_shadow = False
    key = lamp_sun("yard.key", (.50, .62, -.60), 3, (0, 0, 1))
    warm = lamp_sun("yard.warm", (-.85, .10, -.30), 1.6, (1, 0, 0))
    return {"head": head, "grab": grab, "key": key, "warm": warm}
