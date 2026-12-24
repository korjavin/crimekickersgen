"""Roof of the factory before dawn (scene 11), the demo stock seen through its glass roof, and the endless hall (17e): two builds in one file. Metres.

build(): kit.stage(night=rooftop.NIGHT) first. Flat wet roof x -22..22, y 0..26, z 0. Its edge runs along x at y 0: a kerb KERB high and .5 deep to sit on,
  legs hanging to -Y: hips at y .22 (Pho-boman, short legs: y .04), x at SEATS (Marcel, Windman, Primm, Pho-boman). Below the edge a ledge at z LOW, then the glass roof, x -13..13, down to y -50.
  Free floor on the roof: x -2.7..2.8, y .6..20. 11a, 11b: camera in the air at -Y, looking to +Y. 11c: the four stand at y .95, x at STAND (mirrored, so that Marcel is on
  the left again as in the storyboard), camera behind them, looking to -Y and down.
  Under the glass: hall with its floor at z FLOOR, a hundred robots under tablecloths, ten by ten.
  Returns: panes [6 rows of dark window panes, nearest first: open_panes(place, frame) lets the hall light up row by row], covered [95 robots], bare [5 (robot, cloth) in the front row,
  for uncover()], key (cool light on the roof), lamp (warm lamp on the machine room), hall_light.
endless(): kit.stage(night=rooftop.DARK, bg="#08080c"). Robots in rows from y 0 to 300, the first alone in front; look to +Y from 2.6 m up or higher.
  Returns: rows [[objects], ...] nearest first; wake(objects, frame) lights their amber stripes; key (cool light).
Pieces for other places: legion(cols, rows, bare) for the back of the demo hall (14b); uncover(cloth, frame) pulls a tablecloth off backwards (+Y); light_robot() is a copy of
the robot as one still mesh, to be repeated: b = a.copy() shares it, and b["glow"] 0..1 is its own amber stripe.
SHOTS: eye, target, lens for each storyboard picture."""
import math
import random
from pathlib import Path

import bpy
import kit
from kit import box, hexc, tube
from mathutils import Vector
from sets.home import inked, join, patches, facing, solid

NIGHT = ((1.08, .80, .50), (.80, .72, .86), (.34, .29, .47, .0, .0, .004))           # lamplight, cool light, darkness
DARK = ((1.08, .80, .50), (1.0, .97, .93), (.30, .29, .36))
KERB, LOW, FLOOR, GLASS = .16, -1.35, -9.0, (-1.45, -50.0)
SEATS = (-1.62, -.56, .50, 1.55)
STAND = (1.9, .68, -.62, -1.9)
SHOTS = {"11a": ((0, -4.35, .95), (0, 0, .40), 35), "11b": ((1.55, -2.2, .98), (1.55, 0, .82), 36), "11c": ((0, 6.4, 4.5), (0, -6.6, -2.25), 35),
         "17e": ((0, -6.2, 2.6), (0, 0, 1.55), 38)}


# ---------- robots by the hundred ----------

def light_robot(name="stock", ratio=1.0, bones=None, centre=False):
    """The robot as drawn, as one still mesh. ratio < 1: fewer faces. bones: only these parts. centre: middle and underside to the origin."""
    from heroes import rtv02
    old = set(bpy.data.objects)
    h = rtv02.build()
    h.pose(1, dict(h.hang), Vector())
    bpy.context.view_layer.update()
    dg, made = bpy.context.evaluated_depsgraph_get(), []
    parts = [o for o in h.rig.children_recursive if o.type == "MESH" and not o.name.endswith(".ink") and not o.hide_render]
    width = {o.data: o.modifiers["swell"].strength for o in h.rig.children_recursive if "swell" in o.modifiers}
    for o in parts:
        if bones and not {g.name for g in o.vertex_groups} & set(bones):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        me.materials.clear()
        me.materials.append(o.material_slots[0].material)
        c = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(c)
        if ratio < 1 and len(me.vertices) > 60:
            c.modifiers.new("less", "DECIMATE").ratio = ratio
            kit.bake(c)
        made.append(c)
        if o.data in width:
            ink = c.copy()
            ink.data = c.data.copy()
            ink.data.materials[0] = bpy.data.materials["ink"]
            n = [tuple(v.co + v.normal * width[o.data]) for v in ink.data.vertices]
            ink.data.vertices.foreach_set("co", [x for p in n for x in p])
            bpy.context.collection.objects.link(ink)
            made.append(ink)
    keep = set(made)
    for o in set(bpy.data.objects) - old - keep:
        bpy.data.objects.remove(o)
    o = merge(name, made)
    if centre:
        lo, hi = (Vector([f(v.co[i] for v in o.data.vertices) for i in range(3)]) for f in (min, max))
        o.data.transform(__import__("mathutils").Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    o["glow"], o["spot"], o["point"] = 0.0, 0.0, 0.0
    return o


def merge(name, objects):
    """Several objects as one mesh; materials and attributes stay."""
    with bpy.context.temp_override(active_object=objects[0], object=objects[0], selected_objects=objects, selected_editable_objects=objects):
        bpy.ops.object.join()
    objects[0].name = objects[0].data.name = name
    return objects[0]


PROFILE = [(0, 2.30, .02, .02), (.10, 2.285, .11, .11), (.26, 2.20, .245, .235), (.48, 2.00, .345, .325), (.72, 1.88, .60, .42), (.95, 1.75, .75, .48), (1.30, 1.42, .81, .52), (1.75, .98, .84, .56), (2.45, .30, .88, .60)]
LONG = PROFILE[-1][0]                                                                  # (way from the crown, height, half width, half depth)


def drape(seed, slip=0.0, n=42, m=112):
    """Points of a round tablecloth over a robot, after it has been pulled `slip` metres backwards."""
    keys = kit.smooth([r for r in PROFILE], 120)
    out = []
    for j in range(n):
        d = LONG * max(j, .02) / (n - 1)
        for i in range(m):
            a = 2 * math.pi * i / m
            x, s = d * math.sin(a), -d * math.cos(a) + slip                           # place on the flat cloth; +s is behind
            far, b = math.hypot(x, s), math.atan2(x, -s)
            r = keys[min(int(far / LONG * 119), 119)]
            t = min(far / LONG * 119, 119) % 1
            q = keys[min(int(far / LONG * 119) + 1, 119)]
            z, rx, ry = (r[k] * (1 - t) + q[k] * t for k in (1, 2, 3))
            w = kit.smoothstep((far - .75) / 1.2)
            fold = 1 + w * (.058 * math.cos(9 * b + seed * 1.7) + .030 * math.cos(17 * b + seed * 2.9 + 1))
            over = far - LONG
            if over > 0:                                                              # past the hem it heaps up on the floor
                grow = .55 * (1 - math.exp(-over / .9))
                z = max(.03, .30 - over * 1.1) + .10 * math.exp(-over / 2.5) * (1 + math.sin(over * 7 + 5 * b)) * min(1, over * 3)
                rx, ry = rx + grow, ry + grow
            else:
                z += .022 * w * math.cos(9 * b + seed * 1.7)
            out.append((rx * fold * math.sin(b), -ry * fold * math.cos(b), z))
    return out


def tablecloth(name, seed, white):
    n, m = 42, 112
    f = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m)]
    o = kit.mesh(name, (drape(seed), f + [tuple(range(m))]), white)
    kit.calm_light(o, 3)
    return o


STEPS = [LONG * 2.15 * i / 9 for i in range(1, 10)]


def uncover(cloth, frame, length=16):
    """Pull the tablecloth of a bare robot off, from `frame` on; it stays on the floor behind the robot."""
    if not cloth.data.shape_keys:
        cloth.shape_key_add(name="on")
        for i, s in enumerate(STEPS):
            cloth.shape_key_add(name=f"off{i}").data.foreach_set("co", [c for p in drape(cloth["seed"], s) for c in p])
    keys = [cloth.data.shape_keys.key_blocks[f"off{i}"] for i in range(len(STEPS))]
    for f in range(length + 1):
        at = len(STEPS) * (f / length) ** 1.6                                         # slow start, then it flies
        for i, k in enumerate(keys):
            k.value = max(0, 1 - abs(at - i - 1))
            k.keyframe_insert("value", frame=frame + f)


def legion(cols=10, rows=10, bare=5, step=(2.2, 2.7), name="legion"):
    """Robots under tablecloths, facing -Y; first row at y 0, the rest behind it, on z 0. The middle `bare` of the front row can be uncovered."""
    white = kit.toon(name + ".cloth", hexc("#f4f1ec"), hexc("#a9a3b4"))
    feet = light_robot(name + ".feet", .22, ("foot.L", "foot.R", "shin.L", "shin.R"))
    kinds = []
    for seed in range(3):
        c = tablecloth(name + ".cloth", seed, white)
        kit.ink_outline(c, .009)
        rim = next(o for o in bpy.context.scene.collection.objects if o.data == c.data and o != c)
        rim.data = c.data.copy()
        rim.data.materials[0] = bpy.data.materials["ink"]
        rim.material_slots[0].link = "DATA"
        kit.bake(rim)
        shoes = feet.copy()
        shoes.data = feet.data.copy()
        bpy.context.collection.objects.link(shoes)
        kinds.append(merge(f"{name}.covered{seed}", [c, rim, shoes]))
    bpy.data.objects.remove(feet)
    body, covered, pairs = light_robot(name + ".robot", .5) if bare else None, [], []
    first = (cols - bare) // 2
    rnd = random.Random(3)
    for j in range(rows):
        for i in range(cols):
            at = Vector(((i - (cols - 1) / 2) * step[0], j * step[1], 0))
            if j == 0 and first <= i < first + bare:
                r = body.copy()
                c = tablecloth(name + ".loose", i % 3, white)
                c["seed"] = i % 3
                kit.ink_outline(c, .009)
                rim = next(o for o in bpy.context.scene.collection.objects if o.data == c.data and o != c)
                rim.parent = c
                r.location = c.location = at
                bpy.context.collection.objects.link(r)
                pairs.append((r, c))
                continue
            o = kinds[rnd.randrange(3)].copy()
            bpy.context.collection.objects.link(o)
            o.location = at
            covered.append(o)
    for o in (*kinds, *([body] if body else [])):
        bpy.data.objects.remove(o)
    return {"covered": covered, "bare": pairs}


def wake(objects, frame, jump=True):
    """Amber stripes of these robots or rows go on at `frame`."""
    for o in objects:
        for f, v in ((frame - (1 if jump else 6), 0.0), (frame, 1.0)):
            o["glow"] = v
            o.keyframe_insert('["glow"]', frame=f)


# ---------- light ----------

def lamp_sun(name, way, power, colour):
    s = kit.sun(way, power)
    s.name, s.data.color = name, colour
    return s


def only(lamp, objects, name):
    """Link a lamp to these objects alone, for light and for shadow."""
    c = bpy.data.collections.new(name)
    for o in objects:
        c.objects.link(o)
    lamp.light_linking.receiver_collection = lamp.light_linking.blocker_collection = c
    return c


def spare(lamp, group):
    """Keep a lamp off a collection."""
    c = bpy.data.collections.new(lamp.name + ".receiver")
    c.children.link(group)
    c.collection_children[0].light_linking.link_state = "EXCLUDE"
    lamp.light_linking.receiver_collection = c


# ---------- the roof ----------

def city(rnd):
    """Dark houses all round as flat cards, with lit windows."""
    glow, cards = kit.flat("lights", hexc("#ffb84a"), True), {}
    panes, dim = [], []
    for ring, (r, c, low, high) in enumerate(((82, "#141a40", .5, 4.2), (135, "#1e2652", 2, 11), (215, "#2c3468", 5, 23))):
        a, shapes = rnd.random(), []
        while a < 2 * math.pi + .4:
            w, top = rnd.uniform(9, 20) * (1 + ring * .35), rnd.uniform(low, high) * rnd.choice((.6, .8, 1, 1.15))
            q = r + rnd.uniform(-6, 6)
            out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            at = lambda u, z, near=0.0: tuple(out * (q - near) + side * u + Vector((0, 0, z)))
            shapes.append([at(-w / 2, -60), at(w / 2, -60), at(w / 2, top), at(-w / 2, top)])
            if rnd.random() < .45:
                u = rnd.uniform(-w * .25, w * .15)
                shapes.append([at(u, top - 1), at(u + w * .22, top - 1), at(u + w * .22, top + rnd.uniform(1.2, 2.6)), at(u, top + 1.6)])
            if rnd.random() < .25:
                shapes.append([at(-.14 * r / 80, top), at(.14 * r / 80, top), at(.10 * r / 80, top + 5), at(-.10 * r / 80, top + 5)])
            s = .62 * (1 + ring * .5)
            for i in range(int(w / (2.5 * s))):
                for j in range(int((top + 8) / (3 * s))):
                    if rnd.random() < .36:
                        u, z = -w / 2 + (.6 + 2.4 * i) * s, top - (2.4 + 3 * j) * s
                        (panes if rnd.random() < .7 else dim).append([at(u, z, .5), at(u + 1.15 * s, z, .5), at(u + 1.15 * s, z + 1.45 * s, .5), at(u, z + 1.45 * s, .5)])
            a += (w + rnd.uniform(-1, 2.5)) / q
        patches(f"city{ring}", shapes, kit.flat(f"city{ring}", hexc(c), True))
    patches("city lights", panes, glow)
    patches("city dim lights", dim, kit.flat("dim lights", hexc("#c9783c"), True))


def sky():
    N, L = (t := bpy.context.scene.world.node_tree).nodes, t.links
    tex = N.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(str(Path(__file__).parent / "rooftop" / "sky.png"))
    L.new(tex.outputs[0], next(n for n in N if n.type == "BACKGROUND").inputs[0])


def finish(old, still=lambda o: True):
    """Names begin with the name of the place; the shell throws no shadow."""
    made = [o for o in bpy.data.objects if o not in old]
    for o in made:
        if not o.name.startswith("rooftop."):
            o.name = "rooftop." + o.name
        if o.type == "MESH" and still(o):
            o.visible_shadow = False
    return made


def build(robots=True):
    assert kit.NIGHT, "kit.stage(night=rooftop.NIGHT) comes first"
    old, rnd = set(bpy.data.objects), random.Random(11)
    T = lambda n, c, s=None: kit.toon("rooftop." + n, hexc(c), hexc(s) if s else None)
    F = lambda n, c, g=False: kit.flat("rooftop." + n, hexc(c), g)
    sky()
    city(rnd)
    roof, kerb, wall, steel, dark = T("floor", "#59608a"), T("kerb", "#8d8d9a"), T("wall", "#82808c"), T("steel", "#9c9da6"), T("dark", "#5a5865")
    seam = F("seam", "#454b70")

    # Roof, edge, ledge.
    box("floor", (-22, 22), (.5, 26), (-.4, 0), roof, 0)
    patches("floor seams", facing([[(x - .014, .5, .004), (x + .014, .5, .004), (x + .014, 26, .004), (x - .014, 26, .004)] for x in (-9, -6, -3, 0, 3, 6, 9)] + [[(-22, y - .014, .004), (22, y - .014, .004), (22, y + .014, .004), (-22, y + .014, .004)] for y in (4, 8, 12, 16, 20)], (0, 0, 1)), seam)
    for i in range(-8, 8):                                                            # kerb stones
        box("kerb", (i * 2.75 + .01, (i + 1) * 2.75 - .01), (0, .5), (-.10, KERB), kerb, .009)
    box("kerb bed", (-22, 22), (.03, .5), (-.10, KERB - .03), dark, 0)
    for i in range(-7, 8):
        box("front joint", (i * 2.75 + 1.36, i * 2.75 + 1.39), (.044, .05), (LOW, -.10), seam, 0)
    box("front", (-22, 22), (.05, .5), (LOW, -.10), T("front", "#6b6c80"), .009)
    box("ledge", (-22, 22), (GLASS[0], .05), (LOW - .3, LOW), T("ledge", "#4c527a"), .009)
    for y0, y1 in ((25.6, 26),):
        box("far kerb", (-22, 22), (y0, y1), (0, .35), kerb, .012)

    # Rain on the roof: puddles, and in them the lights of the city and of the lamp.
    pools, streaks = [], []
    for x, y, r in ((-2.6, 3.2, 1.1), (1.0, 4.6, 1.7), (3.6, 2.4, .9), (-1.0, 9.5, 2.6), (5.5, 8.0, 2.2), (-7.5, 9.0, 1.8), (2.5, 15.0, 3.2)):
        pools.append([(x + r * (1 + .16 * math.sin(3 * a + x) + .08 * math.sin(5 * a)) * 1.25 * math.cos(a), y + r * .62 * (1 + .14 * math.sin(2 * a + y)) * math.sin(a), .008) for a in (2 * math.pi * i / 44 for i in range(44))])
    patches("puddles", facing(pools, (0, 0, 1)), F("puddle", "#38478a", True))
    for _ in range(46):
        x, y, l = rnd.uniform(-10, 12), rnd.uniform(3, 20), rnd.uniform(.5, 1.6)
        w = .022 + .006 * y
        streaks.append([(x + w * math.cos(a), y + l * math.sin(a), .013) for a in (2 * math.pi * i / 14 for i in range(14))])
    for _ in range(26):
        x, y, l = rnd.uniform(-5, 5), rnd.uniform(-1.1, -.3), rnd.uniform(.08, .25)
        streaks.append([(x + .02 * math.cos(a), y + l * math.sin(a), LOW + .008) for a in (2 * math.pi * i / 14 for i in range(14))])
    streaks += [[(-3.25 + (.10 - .02 * k) * math.cos(a) + .05 * (-1) ** k, 2.7 - .55 * k + .20 * math.sin(a), .013) for a in (2 * math.pi * i / 16 for i in range(16))] for k in range(4)]
    patches("reflections", facing(streaks, (0, 0, 1)), F("reflection", "#c98a4e", True))

    # Machine room with its lamp, pipes, a vent.
    X0, X1, Y0, Y1, H = -7.15, -2.95, 3.4, 7.0, 2.7
    box("room", (X0, X1), (Y0, Y1), (0, H), wall, .014)
    box("room top", (X0 - .12, X1 + .12), (Y0 - .12, Y1 + .12), (H, H + .16), kerb, .012)
    box("chimney", (-6.0, -5.2), (4.4, 5.2), (H + .16, H + 1.0), wall, .012)
    box("room door", (-6.7, -5.7), (Y0 - .05, Y0), (.05, 2.05), T("door", "#7a5a50"), .012)
    box("grille frame", (-4.75, -3.85), (Y0 - .04, Y0), (.55, 1.35), dark, .010)
    for k in range(5):
        box("grille", (-4.68, -3.92), (Y0 - .06, Y0 - .04), (.62 + k * .14, .69 + k * .14), steel, .007)
    pipe = lambda name, pts, r: inked(name, tube([(*p, r, r) for p in pts], 60, 18, (.3, 1, .2)), steel, .008)
    pipe("pipe", [(-2.80, 3.7, .0), (-2.80, 3.7, 1.0), (-2.80, 3.7, 2.4), (-2.80, 3.7, 3.35)], .055)
    pipe("pipe", [(-2.77, 4.2, .0), (-2.77, 4.2, 1.2), (-2.77, 4.2, 1.7), (-2.95, 4.2, 1.8)], .085)
    L = Vector((-3.28, Y0 - .20, 1.80))
    box("lamp arm", (L.x - .03, L.x + .03), (L.y, Y0), (L.z + .17, L.z + .22), dark, .006)
    inked("lamp cap", solid([(L.z + .13, .10), (L.z + .17, .10), (L.z + .22, .03)], 24, (L.x, L.y)), dark, .006)
    inked("lamp glass", solid([(L.z - .16, .055), (L.z - .13, .075), (L.z + .13, .085)], 24, (L.x, L.y)), F("bulb", "#ffd98a", True), .006)
    for x, y, k in ((3.35, 3.0, 1.0), (8.2, 6.5, 1.3), (-9.6, 3.0, 1.1)):
        box("vent base", (x - .33 * k, x + .33 * k), (y - .33 * k, y + .33 * k), (0, .42 * k), wall, .010)
        inked("vent", solid([(.42 * k, .22 * k), (.86 * k, .22 * k)], 36, (x, y)), steel, .008)
        inked("vent hat", solid([(.86 * k, .32 * k), (.92 * k, .34 * k), (1.10 * k, .10 * k), (1.13 * k, .04 * k)], 36, (x, y)), steel, .008)
    box("duct", (-4.9, -3.7), (.9, 1.75), (0, .62), steel, .012)
    for k in range(4):
        box("duct slot", (-4.78, -3.82), (1.75, 1.765), (.12 + k * .12, .17 + k * .12), dark, .006)

    # Glass roof: bars, and the panes that are dark until the light goes on below.
    A, B = GLASS
    bars = T("bars", "#4b4d62", "#34354a")
    n, rows = 6, 6
    xs, ys = [-13 + 26 * i / n for i in range(n + 1)], [A + (B - A) * i / rows for i in range(rows + 1)]
    for x in xs:
        box("glass bar", (x - .10, x + .10), (B, A), (LOW - .16, LOW + .02), bars, .016)
    for y in ys:
        box("glass beam", (-13, 13), (y - .10, y + .10), (LOW - .14, LOW + .01), bars, .016)
    for s in (1, -1):
        box("side roof", tuple(sorted((s * 13.1, s * 40))), (B - 30, A), (LOW - .4, LOW - .02), T("side", "#57567a"), 0)
    box("end roof", (-13.1, 13.1), (B - 30, B - .1), (LOW - .4, LOW - .02), bpy.data.materials["rooftop.side"], 0)
    night = F("pane", "#27305e", True)
    panes = [patches(f"panes{j}", facing([[(xs[i] + .1, ys[j] - .1, LOW - .05), (xs[i + 1] - .1, ys[j] - .1, LOW - .05), (xs[i + 1] - .1, ys[j + 1] + .1, LOW - .05), (xs[i] + .1, ys[j + 1] + .1, LOW - .05)] for i in range(n)], (0, 0, 1)), night) for j in range(rows)]
    out = {"panes": panes}
    shell = finish(old)

    # The hall below.
    hall_old = set(bpy.data.objects)
    ground, side = T("hall floor", "#b39a72", "#8a7458"), T("hall wall", "#9c875f", "#74644a")
    box("hall floor", (-13.5, 13.5), (B, A), (FLOOR - .3, FLOOR), ground, 0)
    for s in (1, -1):
        box("hall side", tuple(sorted((s * 13.5, s * 13.9))), (B, A), (FLOOR, LOW - .4), side, 0)
        patches("hall line", facing([[(s * 11.9, B, FLOOR + .01), (s * 12.05, B, FLOOR + .01), (s * 12.05, A, FLOOR + .01), (s * 11.9, A, FLOOR + .01)]], (0, 0, 1)), F("line", "#e8c25a"))
        for y in ys[1:-1]:
            box("hall post", tuple(sorted((s * 11.6, s * 11.98))), (y - .25, y + .25), (FLOOR, LOW - .4), side, .03)
    box("hall end", (-13.5, 13.5), (B - .4, B), (FLOOR, LOW - .4), side, 0)
    box("hall gate", (-3, 3), (B, B + .1), (FLOOR, FLOOR + 4.2), T("hall gate", "#7f7050", "#5e523c"), .03)
    for x in (-6.6, 0, 6.6):
        for y in ys[1:-1]:
            kit.mesh("hall lamp cord", tube([(x, y - 2, LOW - .1, .03, .03), (x, y - 2, LOW - 1.0, .03, .03)], 3, 6), dark)
            inked("hall lamp", solid([(LOW - 1.5, .55), (LOW - 1.45, .55), (LOW - 1.15, .16), (LOW - 1.0, .12)], 28, (x, y - 2)), T("shade", "#5c5444"), .02)
            kit.mesh("hall bulb", solid([(LOW - 1.56, .42), (LOW - 1.50, .46)], 24, (x, y - 2)), F("hall bulb", "#fff2c0", True))
    yellow, machine = T("gallery", "#e0a93a", "#9a7226"), T("machine", "#a8905c", "#75623f")
    for s in (1, -1):                                                                 # galleries with yellow rails, machines under them
        span = lambda a, b: tuple(sorted((s * a, s * b)))
        box("hall gallery", span(12.0, 13.5), (B, A), (FLOOR + 3.4, FLOOR + 3.6), side, .03)
        for z in (4.1, 4.6):
            box("hall rail", span(12.0, 12.08), (B, A), (FLOOR + z, FLOOR + z + .08), yellow, .02)
        for i in range(17):
            box("hall rail post", span(12.0, 12.08), (B + 1.5 + i * 2.9, B + 1.58 + i * 2.9), (FLOOR + 3.6, FLOOR + 4.6), yellow, .02)
        for i in range(9):
            h = rnd.uniform(1.0, 2.4)
            box("hall machine", span(12.3, 13.4), (B + 3 + i * 5, B + 5.2 + i * 5), (FLOOR, FLOOR + h), machine, .03)
            box("hall machine panel", span(12.24, 12.3), (B + 3.4 + i * 5, B + 4.3 + i * 5), (FLOOR + h * .5, FLOOR + h * .85), ground, .02)
    finish(hall_old)
    if robots:
        stock = legion(10, 10, 5, name="rooftop.stock")
        for o in (*stock["covered"], *(p for pair in stock["bare"] for p in pair)):
            o.rotation_euler.z = math.pi                                              # they face the roof edge, +Y
            o.location = (-o.location.x, -19.5 - o.location.y, FLOOR)
        out.update(stock)
    hall = [o for o in bpy.data.objects if o not in hall_old and o.type == "MESH"]

    out["hall_light"] = lamp_sun("rooftop.hall_light", (.45, -.55, -.80), 3, (1, 0, 0))
    room = only(out["hall_light"], hall, "rooftop.hall")
    out["key"] = lamp_sun("rooftop.key", (.52, .72, -.55), 3, (0, 0, 1))
    spare(out["key"], room)
    from sets.lab import light
    out["lamp"] = light("rooftop.lamp", tuple(L + Vector((0, -.05, -.05))), (L.x + .4, L.y + .1, 0), 150, 165)
    spare(out["lamp"], room)
    return out


def open_panes(place, frame, step=5):
    """The hall lights up: the dark panes go, row by row from the far end."""
    for j, p in enumerate(reversed(place["panes"])):
        for f, off in ((frame + j * step - 1, False), (frame + j * step, True)):
            p.hide_render = off
            p.keyframe_insert("hide_render", frame=f)


# ---------- the endless hall ----------

def crude(k, tone):
    """A robot of a few faces, for the rows far away, as (shape, material) pieces at x 0. The farther (k), the more of its head is stripe, or the amber is lost."""
    enamel, iron, stripe = tone
    st = lambda rows, dx=0.0: kit.stack([(z, dx, rx, -ry, ry) for z, rx, ry in rows], n=len(rows), m=10, power=2.3)
    return [(st([(.95, .17, .15), (1.15, .30, .27), (1.55, .38, .33), (1.80, .30, .26)]), enamel), (st([(1.80, .30, .28), (1.93, .30, .28)]), enamel), (st([(1.925, .305 + .01 * k, .285 + .01 * k), (2.00 + .022 * k, .30 + .01 * k, .28 + .01 * k)]), stripe), (st([(2.00, .28, .26), (2.12, .20, .19), (2.20, .05, .05)]), stripe if k > 1 else enamel),
            *[(st([(1.32, .13, .13), (1.55, .16, .16), (1.72, .12, .12)], s * .50), enamel) for s in (1, -1)], *[(st([(.70, .10, .10), (.85, .13, .13), (1.32, .12, .12)], s * .58), iron) for s in (1, -1)],
            *[(st([(.0, .15, .22), (.12, .14, .17), (.45, .11, .12), (.95, .13, .14)], s * .22), enamel) for s in (1, -1)]]


def endless(rows=100, step=(2.0, 3.0)):
    assert kit.NIGHT, "kit.stage(night=rooftop.DARK) comes first"
    old = set(bpy.data.objects)
    T = lambda n, c, s=None: kit.toon("rooftop." + n, hexc(c), hexc(s) if s else None)
    F = lambda n, c, g=False: kit.flat("rooftop." + n, hexc(c), g)
    deep = rows * step[1]
    box("endless floor", (-260, 260), (-30, deep + 60), (-.3, 0), T("endless floor", "#54545e"), 0)
    box("endless ceiling", (-260, 260), (-30, deep + 60), (9.0, 9.4), F("endless ceiling", "#17171e", True), 0)
    box("endless end", (-260, 260), (deep + 59, deep + 60), (0, 9.4), F("endless end", "#121218", True), 0)
    post = T("post", "#4a4a56", "#2c2c36")
    for x in (-15, -35, -59, 15, 35, 59):
        for i in range(12 if abs(x) < 20 else 9):
            box("post", (x - .45, x + .45), (10.5 + i * 24, 11.4 + i * 24), (0, 9), post, .03 if i < 3 else 0)
    strips = [[(x - .22, y, 8.96), (x + .22, y, 8.96), (x + .22, y + 5, 8.96), (x - .22, y + 5, 8.96)] for x in (-20, -10, 0, 10, 20) for y in [4 + 12 * i for i in range(25)]]
    patches("ceiling lights", facing(strips, (0, 0, -1)), F("ceiling light", "#e9ecf4", True))
    finish(old)

    near, mid = light_robot("rooftop.near"), light_robot("rooftop.mid", .16)
    scan = next(m for m in near.data.materials if m.name.startswith("scan"))
    out, far = [], {}
    for j in range(rows):
        y, line = j * step[1], []
        half = 0 if j == 0 else 3 + int(.62 * (y + 8) / step[0])
        if j < 12:
            for i in range(-half, half + 1):
                o = (near if j < 3 and abs(i) < 5 else mid).copy()
                bpy.context.collection.objects.link(o)
                o.location = (i * step[0], y, 0)
                line.append(o)
        else:
            block = (j - 12) // 11
            if block not in far:                                                      # one row as one mesh, darker the farther away
                k = math.exp(-block * .30)
                dim = lambda c: tuple(a * k + b * (1 - k) for a, b in zip(hexc(c), hexc("#1c1c24")))
                tone = (kit.toon(f"rooftop.far{block}", dim("#d8d4ce"), dim("#a8a29c")), kit.toon(f"rooftop.iron{block}", dim("#585253"), dim("#353031")), scan)
                wide = 3 + int(.62 * ((12 + block * 11 + 11) * step[1] + 8) / step[0])
                per, made = {}, []
                for g, m in crude(block, tone):
                    per.setdefault(m, []).append(g)
                for m, gs in per.items():
                    v, f = join(gs)
                    count = len(v)
                    row = ([(x + i * step[0], q, z) for i in range(-wide, wide + 1) for x, q, z in v], [tuple(a + n * count for a in p) for n in range(2 * wide + 1) for p in f])
                    made.append(kit.mesh("rooftop.far", row, m))
                far[block] = merge(f"rooftop.far{block}", made)
                far[block].visible_shadow = False
            o = far[block].copy()
            bpy.context.collection.objects.link(o)
            o.location = (0, y, 0)
            line.append(o)
        for o in line:
            o["glow"], o["spot"], o["point"] = 0.0, 0.0, 0.0
        out.append(line)
    for o in (near, mid, *far.values()):
        bpy.data.objects.remove(o)
    return {"rows": out, "key": lamp_sun("rooftop.key", (.42, .50, -.85), 3, (0, 0, 1))}
