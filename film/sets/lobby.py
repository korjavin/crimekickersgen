"""Ground-floor lobby with the security desk, at night (scene 4). Metres; the camera side is -Y, the street is behind +Y.

build() returns the parts that move: arm (turnstile), reader (light), doors (left, right), screens (pictures on the monitor: show one, hide the rest).
"""
import math
from pathlib import Path

import bpy
import kit
from kit import box, hexc, slab
from mathutils import Matrix, Vector

NIGHT = ((1.05, .78, .46), (.16, .32, .80, .0, .01, .04), (.045, .085, .23, .003, .008, .028))        # lamp, moon, darkness


def build(screens=(Path(__file__).parent / "lobby" / "screen_idle.png",)):
    T = lambda n, c: kit.toon(n, hexc(c))
    wall, pale, metal, dark, floor_ = T("wall", "#c9b8a6"), T("pale", "#d8d3c8"), T("metal", "#b9b8b8"), T("dark", "#4b4a50"), T("floor", "#b4aeae")
    seam, gold, green, paper, wood = T("seam", "#77727a"), T("gold", "#f0a631"), T("leaf", "#7f8f2e"), T("paper", "#f3eee0"), T("wood", "#8a5a34")
    glow = lambda n, c: kit.flat(n, hexc(c), glow=True)

    # Shell of the room. Ceiling and walls also keep the moon out, so that it falls only through the glass.
    box("floor", (-9, 10), (-7, 10), (-.2, 0), floor_, 0)
    for i in range(-9, 11):
        box("seam", (i * 1.2 - .008, i * 1.2 + .008), (-7, 10), (0, .003), seam, 0)
    for i in range(-5, 9):
        box("seam", (-9, 10), (i * 1.2 - .008, i * 1.2 + .008), (0, .003), seam, 0)
    H = 4.2
    box("ceiling", (-9, 10), (-7, 10), (H, H + .2), wall, 0)
    for i in range(-7, 9):
        box("seam", (i * 1.2 - .012, i * 1.2 + .012), (-7, 10), (H - .004, H), dark, 0)
    for i in range(-5, 9):
        box("seam", (-9, 10), (i * 1.2 - .012, i * 1.2 + .012), (H - .004, H), dark, 0)
    for x, y in ((-3.6, 3.6), (-3.6, 7.2), (0, 3.6), (0, 7.2), (3.6, 7.2)):
        box("panel", (x + .05, x + 1.15), (y + .05, y + .55), (H - .03, H), glow("panel", "#4a78c8"))
    box("left wall", (-6.4, -6.1), (-7, 10), (0, H), wall)
    box("right end", (9, 9.3), (-7, 10), (0, H), wall)
    box("inner wall", (-9, 10), (-7.3, -7), (0, H), wall)                  # behind the usual camera place: lifts to the offices
    for x in (-4.6, -2.4, 1.4):
        box("lift frame", (x - .72, x + .72), (-7, -6.94), (0, 2.45), dark)
        for a, b in ((x - .6, x - .005), (x + .005, x + .6)):
            box("lift door", (a, b), (-6.94, -6.92), (.02, 2.32), metal)
    for x, y in ((-5.2, 1.7), (-6, 8.6), (3.1, 8.6)):
        box("pillar", (x, x + .8), (y, y + .8), (0, H), wall)

    # Glass front with a sliding door in the middle, the street behind it.
    G = 9.3
    for x in (-5.2, -3.8, 1.8, 3.1):
        box("post", (x - .06, x + .06), (G, G + .12), (0, H), dark)
    for x in (-2.4, .4):
        box("post", (x - .06, x + .06), (G, G + .12), (2.6, H), dark)
        box("post", (x - .08, x + .08), (G, G + .12), (0, 2.6), dark)
    for z in (.06, 2.6, H - .06):
        box("beam", (-6.1, 3.9), (G, G + .12), (z - .06, z + .06), dark)
    doors = []
    for s, x0, x1 in ((-1, -2.32, -1.0), (1, -1.0, .32)):
        root = bpy.data.objects.new("door", None)
        bpy.context.collection.objects.link(root)
        bits = [box("leaf", (a, b), (G - .1, G - .03), c, dark) for a, b, c in (
            (x0, x0 + .09, (.02, 2.5)), (x1 - .09, x1, (.02, 2.5)), (x0 + .09, x1 - .09, (.02, .14)), (x0 + .09, x1 - .09, (2.38, 2.5)))]
        inner = x1 - .2 if s < 0 else x0 + .2
        bits.append(box("handle", (inner - .025, inner + .025), (G - .18, G - .13), (.95, 1.5), pale))
        for b in bits:
            b.parent = root
        doors.append(root)
    w = 17.0
    kit.picture("street", (-1 - w / 2, -1 + w / 2), (-1.6, -1.6 + w * 9 / 16), 15, Path(__file__).parent / "lobby" / "street.png")
    box("pavement", (-10, 10), (10, 15), (-.2, -.02), floor_, 0)

    # Wall with the emblem, right behind the guard's chair.
    W = 3.0
    box("emblem wall", (4.3, 9), (W, W + .3), (0, H), wall)
    for x in (5.9, 7.6):
        box("seam", (x - .006, x + .006), (W - .005, W), (0, H), seam, 0)
    cx, cz, n = 5.65, 2.75, 12
    gear = []
    for i in range(n):
        for d, r in ((-.32, .72), (-.24, .86), (.24, .86), (.32, .72)):
            a = (i + d) * 2 * math.pi / n
            gear.append((cx + r * math.sin(a), cz + r * math.cos(a)))
    slab("gear", gear, (W - .1, W - .01), gold)
    slab("plate", kit.oval(cx, cz, .6, .6, 40), (W - .12, W - .09), dark)

    def turned(pts, a):
        return [(cx + x * math.cos(a) + z * math.sin(a), cz - x * math.sin(a) + z * math.cos(a)) for x, z in pts]
    fork = [(-.035, -.5), (.035, -.5), (.035, .1), (.12, .18), (.12, .46), (.085, .46), (.085, .24), (.055, .24), (.055, .46), (.018, .46), (.018, .24), (-.018, .24), (-.018, .46), (-.055, .46), (-.055, .24), (-.085, .24), (-.085, .46), (-.12, .46), (-.12, .18), (-.035, .1)]
    slab("fork", turned(fork, -.75), (W - .15, W - .12), gold)
    baton = [(.05 * math.cos(a), z + .05 * math.sin(a)) for z, a0 in ((.46, 0), (-.46, math.pi)) for a in [a0 + i * math.pi / 8 for i in range(9)]]
    slab("baton", turned(baton, .75), (W - .19, W - .16), gold)
    for z in (-.44, -.38, -.32, -.26):                                 # the grip, so that it reads as a police baton
        slab("grip", turned([(-.06, z), (.06, z), (.06, z + .025), (-.06, z + .025)], .75), (W - .20, W - .19), dark, 0)

    # Desk. The guard sits behind it, facing the camera; the monitor faces him.
    box("desk body", (.35, 4.35), (0, .75), (.1, .94), wall)
    box("plinth", (.42, 4.28), (.06, .7), (0, .1), dark)
    box("desk top", (.25, 4.45), (-.1, .85), (.94, 1.03), pale)
    for x in (1.35, 3.35):
        box("seam", (x - .006, x + .006), (-.004, 0), (.1, .94), seam, 0)
    turn = Matrix.Translation((1.35, .42, 0)) @ Matrix.Rotation(-.35, 4, "Z")
    bits = [box("monitor", (-.36, .36), (-.03, .03), (1.2, 1.66), dark), box("neck", (-.04, .04), (-.05, -.01), (1.05, 1.3), dark), box("foot", (-.17, .17), (-.12, .1), (1.03, 1.055), dark)]
    pages = [kit.picture("screen", (.33, -.33), (1.235, 1.63), .032, p) for p in screens]
    for b in bits + pages:
        b.matrix_world = turn @ b.matrix_world
    clip = [box("board", (-.13, .13), (-.18, .18), (1.03, 1.042), wood, .008), box("sheet", (-.11, .11), (-.16, .14), (1.042, 1.046), paper, .004), box("clip", (-.05, .05), (.13, .18), (1.042, 1.06), metal, .006)]
    clip += [box("line", (-.09, .09), (y - .002, y + .002), (1.0465, 1.047), dark, 0) for y in (-.12, -.08, -.04, 0, .04, .08)]
    for b in clip:
        b.matrix_world = Matrix.Translation((3.05, .3, 0)) @ Matrix.Rotation(-.12, 4, "Z") @ b.matrix_world
    pen = box("pen", (-.07, .07), (-.008, .008), (1.031, 1.047), dark, .004)
    pen.matrix_world = Matrix.Translation((3.38, .3, 0)) @ Matrix.Rotation(-.7, 4, "Z")
    box("tray", (3.72, 4.08), (.2, .5), (1.03, 1.14), dark)
    box("cards", (3.8, 4.0), (.3, .4), (1.14, 1.2), paper)
    box("pen pot", (.86, .96), (.3, .4), (1.03, 1.17), dark)
    for dx in (-.02, .02):
        box("pencil", (.91 + dx - .008, .91 + dx + .008), (.34, .356), (1.17, 1.28), paper, .005)
    box("shelf", (5.0, 9), (W - .6, W), (0, 1.12), wall)
    box("shelf top", (4.95, 9), (W - .65, W), (1.12, 1.18), pale)
    for i in range(4):
        box("binder", (5.6 + i * .13, 5.72 + i * .13), (W - .45, W - .15), (1.18, 1.52), dark)
        box("label", (5.63 + i * .13, 5.69 + i * .13), (W - .455, W - .45), (1.34, 1.46), paper, .004)

    def plant(x, y, z, size, leaves=13):
        box("pot", (x - .3 * size, x + .3 * size), (y - .3 * size, y + .3 * size), (z, z + .55 * size), pale)
        for i in range(leaves):
            a = i * 2.4
            reach, up = size * (.35 + .3 * ((i * 7) % 5) / 4), size * (.35 + .45 * ((i * 3) % 4) / 3)
            p = [Vector((x + reach * u * math.cos(a), y + reach * u * math.sin(a), z + .5 * size + up * (1.7 * u - .95 * u * u))) for u in (0, .2, .4, .6, .8, 1)]
            side = Vector((-math.sin(a), math.cos(a), 0))
            v = [q + side * size * w * k + Vector((0, 0, abs(k) * size * w * .4)) for q, w in zip(p, (.02, .07, .1, .095, .06, .004)) for k in (-1, 0, 1)]
            f = [(3 * r + c, 3 * r + c + 1, 3 * r + c + 4, 3 * r + c + 3) for r in range(5) for c in range(2)]
            leaf = kit.mesh("leaf", ([tuple(q) for q in v], f), green, False)
            kit.ink_outline(leaf, .010 * size ** .5)
    plant(.6, .4, 1.03, .42)
    plant(8.0, W - .3, 1.18, .55)
    plant(-5.3, 1.1, 0, 1.25)
    plant(-5.4, 6.6, 0, 1.0)

    # Chair.
    box("seat", (2.45, 2.95), (1.35, 1.85), (.46, .56), dark)
    slab("back", [(2.44, .72), (2.96, .72), (3.0, 1.2), (2.93, 1.27), (2.47, 1.27), (2.4, 1.2)], (1.84, 1.93), dark)
    box("stem", (2.66, 2.74), (1.56, 1.64), (.08, .46), metal)
    for a in range(5):
        leg = box("leg", (0, .32), (-.025, .025), (.04, .09), metal)
        leg.matrix_world = Matrix.Translation((2.7, 1.6, 0)) @ Matrix.Rotation(a * 2 * math.pi / 5, 4, "Z")

    # Gate: turnstile, badge reader, rails.
    slab("gate", [(-3.45, 0), (-2.95, 0), (-2.95, .98), (-3.02, 1.04), (-3.38, 1.04), (-3.45, .98)], (-.15, .75), metal)
    lamp_ok = kit.flat("gate light", hexc("#ff5a3c"), glow=True)
    box("gate light", (-3.3, -3.1), (-.156, -.15), (.93, .97), lamp_ok, .006)
    arm = bpy.data.objects.new("arm", None)
    bpy.context.collection.objects.link(arm)
    arm.location = (-2.95, .3, .82)
    for i in range(3):                                                    # three bars on a slanted hub; a third of a turn lets one person in
        axis = Vector((1, 0, -1)).normalized()
        d = Matrix.Rotation(i * 2 * math.pi / 3, 3, axis) @ Vector((1, 0, 0))
        bar = kit.mesh("bar", kit.tube([(*(d * .02), .026, .026), (*(d * .68), .026, .026)], n=6, m=12, wide=(0, 1, 0)), metal)
        bar.parent = arm
        kit.ink_outline(bar, .008)
    hub = kit.mesh("hub", kit.ball((0, 0, 0), (.075, .075, .075)), dark)
    hub.parent = arm
    kit.ink_outline(hub, .008)
    box("reader post", (-1.99, -1.87), (.24, .36), (.06, .98), metal)
    box("reader foot", (-2.06, -1.8), (.17, .43), (0, .06), metal)
    box("reader", (-2.05, -1.81), (.2, .4), (.98, 1.28), dark)
    reader = kit.flat("reader", hexc("#6fd0ff"), glow=True)
    box("reader pad", (-2.0, -1.86), (.194, .2), (1.03, 1.23), T("pad", "#22252e"), .005)
    for r in (.03, .055, .08):
        arc = [(-1.93 + q * math.sin(a), 1.08 + q * math.cos(a)) for q, aa in ((r + .008, 1), (r - .004, -1)) for a in [aa * (-.8 + i * .2) for i in range(9)]]
        slab("wave", arc, (.188, .194), reader, 0)
    for path in ([(-1.45, .3, 0), (-1.45, .3, .9), (-1.36, .3, 1.0), (.2, .3, 1.0)], [(-1.45, .3, .32), (.3, .3, .32)], [(-3.5, .3, 1.0), (-5.2, .3, 1.0)], [(-3.5, .3, .32), (-5.2, .3, .32)], [(-4.6, .3, 0), (-4.6, .3, 1.0)]):
        for a, b in zip(path, path[1:]):
            rail = kit.mesh("rail", kit.tube([(*a, .03, .03), (*b, .03, .03)], n=6, m=12, wide=(0, 1, 0)), metal)
            kit.ink_outline(rail, .009)

    # Canteen in the dark at the back.
    box("counter", (4.2, 8.5), (6.6, 7.4), (0, .95), wall)
    box("counter top", (4.1, 8.5), (6.5, 7.5), (.95, 1.0), pale)
    for x in (4.3, 6.0):
        box("shield", (x, x + .04), (6.7, 7.2), (1.0, 1.5), metal)
    box("shield top", (4.25, 6.1), (6.7, 7.25), (1.5, 1.54), metal)
    box("stripe", (3.9, 9), (9.6, 9.7), (1.7, 1.95), gold)
    box("back wall", (3.9, 9), (9.7, 9.8), (0, H), wall)
    for x in (2.2, 3.4):
        box("table", (x - .4, x + .4), (6.9, 7.5), (.72, .76), pale)
        box("table leg", (x - .03, x + .03), (7.17, 7.23), (0, .72), metal)
        for s in (-1, 1):
            box("chair seat", (x + s * .62 - .19, x + s * .62 + .19), (7.0, 7.4), (.43, .47), metal)
            box("chair back", (x + s * .8 - .02, x + s * .8 + .02), (7.0, 7.4), (.47, .88), metal)
            for dy in (.02, .38):
                box("chair leg", (x + s * .62 - .17, x + s * .62 - .14), (7.0 + dy - .015, 7.0 + dy + .015), (0, .43), metal, .008)

    # The lamp over the desk, and the moon outside.
    lx, ly, lz = 2.7, .75, 2.75
    rim = [(.52, 0), (.50, .1), (.42, .22), (.28, .31), (.14, .35), (.12, .46), (.05, .48)]
    shade = kit.mesh("shade", kit.rings([[(lx + r * math.cos(a), ly + r * math.sin(a), lz + z) for a in [i * math.pi / 24 for i in range(48)]] for r, z in rim]), T("shade", "#3a3840"))
    kit.ink_outline(shade, .012)
    shade.visible_shadow = False
    kit.mesh("bowl", kit.rings([[(lx + r * math.cos(a), ly + r * math.sin(a), lz + z) for a in [i * math.pi / 24 for i in range(48)]] for r, z in ((.49, .0), (.3, .01), (.02, .012))]), glow("bowl", "#ffc94d")).visible_shadow = False
    kit.mesh("bulb", kit.ball((lx, ly, lz + .01), (.15, .15, .07)), glow("bulb", "#fff3c4")).visible_shadow = False
    box("cord", (lx - .015, lx + .015), (ly - .015, ly + .015), (lz + .46, H), dark, 0)
    spot = bpy.data.lights.new("lamp", "SPOT")
    spot.color, spot.energy, spot.spot_size, spot.spot_blend, spot.shadow_soft_size = (1, 0, 0), 560, math.radians(168), 0, 0
    o = bpy.data.objects.new("lamp", spot)
    o.location = (lx, ly, lz)
    bpy.context.collection.objects.link(o)
    fill = bpy.data.lights.new("screen light", "SPOT")                     # the monitor lights the guard's face
    fill.color, fill.energy, fill.spot_size, fill.spot_blend, fill.shadow_soft_size = (1, 0, 0), 60, math.radians(100), 0, 0
    f = bpy.data.objects.new("screen light", fill)
    f.location, f.rotation_euler = (1.45, .55, 1.45), (math.radians(97), 0, math.radians(-15))
    bpy.context.collection.objects.link(f)
    wash = bpy.data.lights.new("emblem light", "SPOT")                     # a round pool of lamplight around the emblem
    wash.color, wash.energy, wash.spot_size, wash.spot_blend, wash.shadow_soft_size = (1, 0, 0), 900, math.radians(50), 0, 0
    g = bpy.data.objects.new("emblem light", wash)
    g.location = (cx, .6, 2.9)
    g.rotation_euler = (Vector((cx, W, cz - .1)) - g.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(g)
    moon = kit.sun((.22, -1, -.52), 5)
    moon.data.color = (0, 0, 1)
    return dict(arm=arm, reader=reader, gate_light=lamp_ok, doors=doors, screens=pages, lamp=o)
