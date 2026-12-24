"""Demo hall on Family Day (scenes 12-15). Metres; the audience sits at -Y and looks at the stage at +Y. Free floor: y 0.6 to 4.4.

build(audience=True) returns {"box": empty of the orange transport box, "lid": its lid (turn x to shut)}. The room throws no shadow: any sun reaches in."""
import math
from pathlib import Path

import bpy
import kit
from kit import ball, box, hexc, tube

PICS = Path(__file__).parent / "hall"
LOOKS = [                                       # skin, hair, clothes, trousers, tie, hair shape
    ("#f0a868", "#6b3f22", "#33333d", "#2b2b33", "#8f2f35", "short"), ("#e99d5c", "#3c2820", "#d9bd8e", "#34405e", None, "long"),
    ("#8a5533", "#201a1a", "#7a4a8a", "#3b3b46", None, "curly"), ("#f0a868", "#a9a5a2", "#33333d", "#2b2b33", "#35549a", "short"),
    ("#d98e4e", "#231f22", "#4f7a55", "#4a3c34", None, "short"), ("#f3b27a", "#c98a3a", "#b3423c", "#3a4668", None, "long"),
    ("#a86b3f", "#231f22", "#33333d", "#2b2b33", "#d99a2b", "bun"), ("#f0a868", "#dcd6cf", "#6a86a8", "#5a4a50", None, "curly")]


def person(i, look):
    """A seated guest, facing -Y, in a collection of its own that is then repeated."""
    skin, hair, cloth, legs, tie, cut = look
    home = bpy.data.collections.new(f"guest{i}")
    old = set(bpy.data.objects)
    T = lambda n, c: kit.toon(f"guest{i}.{n}", hexc(c))
    ink = kit.flat(f"guest{i}.ink", kit.INK)
    B = lambda c, r: ball(c, r)
    arms = [tube([(s * .17, .03, 1.03, .06, .06), (s * .245, .0, .88, .058, .058), (s * .25, -.05, .74, .05, .05), (s * .17, -.19, .66, .045, .045), (s * .07, -.29, .64, .042, .042)], 20, 16) for s in (1, -1)]
    body = kit.blob("cloth", [tube([(0, .03, .50, .17, .13), (0, .03, .66, .165, .12), (0, .04, .88, .18, .115), (0, .04, 1.03, .165, .09), (0, .03, 1.10, .07, .06)], 24, 28), *arms], T("cloth", cloth), .012, 6)
    lower = kit.blob("legs", [tube([(s * .09, .06, .53, .095, .085), (s * .10, -.2, .54, .085, .08), (s * .105, -.40, .53, .075, .075), (s * .105, -.46, .43, .066, .066), (s * .105, -.45, .10, .052, .055)], 24, 16) for s in (1, -1)], T("legs", legs), .012, 5)
    shoes = kit.blob("shoes", [B((s * .11, -.52, .05), (.05, .125, .05)) for s in (1, -1)], T("shoes", "#2b2426"), .012, 3)
    flesh = kit.blob("skin", [tube([(0, .03, 1.06, .05, .05), (0, .01, 1.22, .052, .052)], 8, 16), B((0, -.01, 1.31), (.108, .118, .138)), B((0, -.03, 1.235), (.075, .085, .06)), B((0, -.128, 1.285), (.014, .018, .016)),
                               *[B((s * .11, .01, 1.30), (.018, .026, .034)) for s in (1, -1)], *[B((s * .035, -.32, .645), (.045, .055, .035)) for s in (1, -1)]], T("skin", skin), .006, 4)
    top = [B((0, .025, 1.36), (.122, .122, .115))]
    if cut == "long":
        top += [B((s * .10, .03, 1.24), (.045, .07, .14)) for s in (1, -1)] + [B((0, .09, 1.24), (.10, .05, .15))]
    if cut == "curly":
        top += [B((.12 * math.cos(a), .04 + .08 * math.sin(a), 1.40 + .05 * math.sin(3 * a)), (.06, .06, .06)) for a in [k * math.pi / 5 for k in range(-1, 7)]]
    if cut == "bun":
        top += [B((0, .10, 1.48), (.055, .055, .05))]
    locks = kit.blob("hair", top, T("hair", hair), .008, 3)
    for o in (body, lower, shoes, flesh, locks):
        kit.ink_outline(o, .006)
    for s in (1, -1):
        kit.mesh("eye", B((s * .042, -.121, 1.315), (.012, .006, .018)), ink)
        kit.mesh("brow", B((s * .044, -.118, 1.355), (.022, .006, .005)), ink)
    kit.mesh("mouth", B((0, -.119, 1.232), (.024, .005, .0045)), ink)
    if tie:
        kit.mesh("shirt", ([(-.045, -.066, 1.09), (.045, -.066, 1.09), (0, -.088, .86)], [(0, 1, 2)]), kit.flat(f"guest{i}.shirt", hexc("#f3eee6")), False)
        kit.mesh("tie", ([(-.014, -.070, 1.08), (.014, -.070, 1.08), (.018, -.092, .90), (0, -.094, .86), (-.018, -.092, .90)], [(0, 1, 2, 3, 4)]), kit.flat(f"guest{i}.tie", hexc(tie)), False)
    metal = bpy.data.materials.get("chair") or kit.toon("chair", hexc("#9b9ca3"))
    box("seat", (-.21, .21), (-.20, .20), (.42, .45), metal, .008)
    box("back", (-.20, .20), (.20, .225), (.62, .92), metal, .008)
    for s in (1, -1):
        kit.mesh("tube", tube([(s * .215, .27, .0, .011, .011), (s * .215, .21, .5, .011, .011), (s * .205, .215, .95, .011, .011)], 8, 8), metal)
        kit.mesh("tube", tube([(s * .215, -.24, .0, .011, .011), (s * .215, .16, .47, .011, .011)], 6, 8), metal)
    for o in set(bpy.data.objects) - old:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        home.objects.link(o)
    return home


def build(audience=True):
    T = lambda n, c, d=None: kit.toon(n, hexc(c), hexc(d) if d else None)
    old = set(bpy.data.objects)
    wall, floor_, stage_, skirt = T("wall", "#d8b8a0", "#b8937f"), T("floor", "#a5938f", "#75666a"), T("stage", "#a8744c", "#7a4f38"), T("skirt", "#39456f", "#232a49")
    seam, frame, grey = kit.flat("seam", hexc("#8a7672")), T("frame", "#5b5d68"), T("door", "#8b909c")
    X, Y0, Y1, H = 7.5, -8.0, 7.6, 3.7
    box("floor", (-X, X), (Y0, Y1), (-.2, 0), floor_, 0)
    box("ceiling", (-X, X), (Y0, Y1), (H, H + .2), T("ceiling", "#cdb5a6", "#cdb5a6"), 0)
    box("back wall", (-X, X), (Y1, Y1 + .2), (0, H), wall, 0)
    box("far wall", (-X, X), (Y0 - .2, Y0), (0, H), wall, 0)
    for s in (1, -1):
        box("side wall", tuple(sorted((s * X, s * (X + .2)))), (Y0, Y1), (0, H), wall, 0)
        box("skirting", tuple(sorted((s * (X - .03), s * X))), (Y0, Y1), (0, .14), frame, 0)
    for i in range(-5, 6):
        box("seam", (i * 1.25 - .01, i * 1.25 + .01), (Y0, Y1), (H - .004, H), seam, 0)
    for i in range(-6, 7):
        box("seam", (-X, X), (i * 1.25 - .01, i * 1.25 + .01), (H - .004, H), seam, 0)
    glow = kit.flat("lamp", hexc("#fff4d2"), glow=True)
    for x in (-3.75, 0, 3.75):
        for y in (-5, -1.25, 2.5, 5):
            box("lamp", (x - .6, x + .6), (y + .04, y + .58), (H - .02, H - .005), glow, 0)
    box("stage", (-3.7, 3.7), (5.0, Y1), (0, .62), stage_)
    box("skirt", (-3.72, 3.72), (4.96, 5.0), (0, .58), skirt)
    for i in range(-17, 18):
        box("pleat", (i * .21 - .006, i * .21 + .006), (4.95, 4.96), (.02, .56), kit.flat("pleat", hexc("#232a49")), 0)
    kit.picture("banner", (-2.1, 2.1), (2.15, 3.25), Y1 - .05, PICS / "banner.png")
    for x in (-5.6, 5.6):                                       # doors
        box("door frame", (x - .58, x + .58), (Y1 - .06, Y1), (0, 2.3), frame)
        box("door", (x - .5, x + .5), (Y1 - .1, Y1 - .05), (0, 2.2), grey)
        box("glass", (x + .12, x + .3), (Y1 - .12, Y1 - .1), (1.2, 1.9), kit.flat("glass", hexc("#7fa3c4")), .008)
    colours = [T(n, c) for n, c in (("flag.r", "#d23a3a"), ("flag.y", "#f2b322"), ("flag.b", "#2f58a8"))]
    line = kit.flat("string", kit.INK)

    def flags(a, b, n, sag):
        pts = [tuple(a[k] + (b[k] - a[k]) * t - (4 * sag * t * (1 - t) if k == 2 else 0) for k in range(3)) for t in [i / (n * 2) for i in range(n * 2 + 1)]]
        kit.mesh("string", tube([(*p, .006, .006) for p in pts], n * 3, 6, (0, 0, 1) if abs(a[2] - b[2]) < .5 and False else (.3, .3, 1)), line)
        for i in range(n):
            p, q = pts[2 * i], pts[2 * i + 1]
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 - .27)
            f = kit.mesh("flag", ([p, q, m], [(0, 1, 2)]), colours[i % 3], False)
            kit.edges(f, .01)
    flags((-7.4, 7.4, 3.55), (-2.2, 7.45, 3.35), 9, .35)
    flags((2.2, 7.45, 3.35), (7.4, 7.4, 3.55), 9, .35)
    for s in (1, -1):
        flags((s * 7.4, -7.5, 3.5), (s * 7.4, 0, 3.5), 12, .4)
        flags((s * 7.4, 0, 3.5), (s * 7.4, 7.5, 3.5), 12, .4)
        for k, (dx, z) in enumerate(((-.24, 2.55), (.22, 2.6), (0, 2.9))):      # balloons
            o = kit.mesh("balloon", ball((s * 4.45 + dx, 6.9, z), (.2, .2, .25)), colours[(k + (s > 0)) % 3])
            kit.ink_outline(o, .008)
            kit.mesh("string", tube([(s * 4.45 + dx, 6.9, z - .25, .004, .004), (s * 4.45, 6.95, 1.2, .004, .004)], 6, 6), line)
        box("pot", (s * 4.45 - .2, s * 4.45 + .2), (6.7, 7.1), (0, .45), T("pot", "#b9764c"))
        for k in range(11):                                                   # plant
            a, r, up = k * 2.4, .28 + .1 * (k % 3), .55 + .09 * (k % 4)
            c = (s * 4.45, 6.9, .45)
            leaf = tube([(*c, .015, .008), (c[0] + r * .6 * math.cos(a), c[1] + r * .6 * math.sin(a), c[2] + up, .07, .01), (c[0] + r * 1.5 * math.cos(a), c[1] + r * 1.5 * math.sin(a), c[2] + up * .8, .008, .004)], 10, 8, (-math.sin(a), math.cos(a), 0))
            kit.ink_outline(kit.mesh("leaf", leaf, bpy.data.materials.get("leaf") or T("leaf", "#4f8a3a")), .006)
    room = set(bpy.data.objects) - old
    for o in room:
        o.visible_shadow = False

    # Orange transport box, open towards the front.
    base = bpy.data.objects.new("box", None)
    bpy.context.collection.objects.link(base)
    orange, steel, inside = T("orange", "#f0701c", "#b04710"), T("steel", "#a7a9b0"), T("inside", "#4a4348", "#332e33")
    W, D, U, t = .56, .36, .58, .03
    parts = [box("wall", (-W, W), (-D, -D + t), (0, U), orange), box("wall", (-W, W), (D - t, D), (0, U), orange), box("wall", (-W, -W + t), (-D, D), (0, U), orange), box("wall", (W - t, W), (-D, D), (0, U), orange),
             box("lining", (-W + t, W - t), (-D + t, D - t), (.02, .30), inside, 0)]
    for x in (-W, W):
        for y in (-D, D):
            for z in (0, U):
                parts.append(box("corner", (x - .035, x + .035), (y - .035, y + .035), (z - .0 if not z else z - .07, z + .07 if not z else z), steel, .008))
    for x in (-.3, .3):
        parts.append(box("latch", (x - .05, x + .05), (-D - .02, -D), (.42, .55), steel, .008))
    lid = bpy.data.objects.new("lid", None)
    bpy.context.collection.objects.link(lid)
    lid.parent, lid.location = base, (0, D, U)
    for o in (box("lid", (-W, W), (-2 * D, 0), (.09, .12), orange), *[box("lid side", x, y, (0, .1), orange) for x, y in (((-W, W), (-2 * D, -2 * D + t)), ((-W, W), (-t, 0)), ((-W, -W + t), (-2 * D, 0)), ((W - t, W), (-2 * D, 0)))],
              box("lid lining", (-W + t, W - t), (-2 * D + t, -t), (.07, .09), inside, 0)):
        o.parent = lid
    lid.rotation_euler.x = math.radians(-105)
    for o in parts:
        o.parent = base

    if audience:
        homes = [person(i, l) for i, l in enumerate(LOOKS)]
        k = 0
        for row, y in enumerate((-.4, -1.55, -2.7, -3.85)):
            for s in (-1, 1):
                for j in range(4):
                    o = bpy.data.objects.new("guest", None)
                    bpy.context.collection.objects.link(o)
                    o.instance_type, o.instance_collection = "COLLECTION", homes[(k * 3 + row) % 8]
                    x = s * (1.75 + j * .85)
                    o.location, o.rotation_euler.z = (x, y, 0), math.pi + math.atan2(x, 4.5 - y) * .8
                    o.scale = (1, 1, .94 + .035 * (k * 7 % 4))
                    k += 1
    return {"box": base, "lid": lid}
