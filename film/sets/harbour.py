"""Harbour of film two (scenes 2, 4, 11, 12, 14): snowy road, warehouse wall, steps, beach, sea, thousands of robots. Metres; the shore runs along x, the sea is at -Y.

    kit.stage(night=harbour.LOOK[look]); place = harbour.build(look)          look: "night", "sunrise", or "news" (another town, at dusk)
    cam = kit.camera(...); cam.data.clip_end = 1500                           the horizon is 1200 m away

Night and sunrise are one place. The warehouse front stands at y 0, x -62..18, 11 high. From the wall to the sea:
  road     y -6.8..-1.0, x -120..50, z 0; free for five people side by side; kerb, bollards and chain at y -7. Things stand along the wall (y > -1.6) and never on the road.
  gate     x -3.6..3.6, 5.6 high, two leaves; hatch x 5.8..7.1, z .80 to 2.10, its belt sticks out to y -2.7 (top at z .80)
  steps    x -3.9..3.9, y -7..-12, ten steps of .17; free over the whole width
  beach    y -12 to the water line (about y -21; west of x -32 the sea comes up to the quay), z about -1.7; snow, then wet sand
  sea      flat at z WATER. ground(x, y) is the height of the floor or sea bed at any place
Cameras: on road and beach all round but not to +X beyond x 45; over the roof up to 40 m. Usual ways: along the road to -X (sea on the left, wall on the right: 204c, 204d, 211a), from the steps to -X-Y
and -Y (214), from high above the roof's east end (212h; there set sun.data.shadow_maximum_resolution to .02, or the shadow store runs full). SHOTS holds eye, target, lens of the storyboard pictures.
News: a ramp comes down to -Y, x -38..38, into the sea at y 0; quay with people at x < -40, rail at x -40.4. The camera stands over the water and looks to +Y.

build() returns a dict:
  sun, lamps [warm lights], sky (empty with moon or sun, clouds: turn z), army (see Army; at(dark=n) puts out rows 0..n-1, about 18 of them ahead of `first`), first (spot) and turn: where the first robot stands; no cheap robot is there, put heroes.rtv02 there and dress() it
  gate [left, right] (hinges on the floor: turn z to -1.9 / 1.9 to open inwards, or x to FALLEN), hatch (hinge: x 0 shut, HATCH_OPEN), belt (see run), aerial (Vector, its tip),
  at_belt (where the bowl is put down), at_hatch (where the bowl vanishes). News: sun, sky, army, people.
Pieces: run(place, f, metres) moves the belt; dress(robot) hangs seaweed and a crab on a real robot; footprints(a, b); gull(); crab().
Water, foam and gulls move by themselves with the frame. The painter of light is kit's night scheme in every look: the red lamp gives LOOK's first tint, the blue one its second."""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import kit
import numpy as np
from kit import ball, hexc, tube
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from sets import street
from sets.street import INKY, cube, empty, join, lathe, light, moved, parts, patch, pour, prism, ridge, snow

LOOK = {"night": ((1.08, .82, .50), (.30, .34, .60, .003, .005, .016), (.075, .09, .24, .002, .004, .015)),
        "sunrise": ((1.03, .95, .93), (.80, .66, .78), (.62, .50, .66, .01, .0, .01)),
        "news": ((1.05, .86, .74), (.62, .52, .70), (.42, .34, .52, .01, .0, .02))}
WATER, LOW, DROP, TOP = -2.5, -1.7, 5.0, 11.0
FALLEN, HATCH_OPEN = -math.radians(87), math.radians(80)
TURN = math.pi - math.radians(35)                                           # the robots look to the gate side: +Y, a third of the way to +X
SPEED = 1.1                                                                 # metres a second of the recorded walk, set exactly by Army
SHOTS = {"202a": ((-39.0, -38, 2.2), (-26, -4, -.3), 27), "204c": ((-24.4, -5.6, 1.62), (-34, -4.1, .95), 30), "204d": ((10.4, -6.3, 1.65), (3.6, -2.7, 1.20), 26),
         "211a": ((13.2, -16.0, -.75), (8.2, -13.8, -.35), 21), "212h": ((25, 9, 24), (-10, -13, 9.5), 24), "214a": ((4.5, -15.2, -.2), (-1.6, -27, -1.35), 32),
         "214b": ((4.4, -9.8, .1), (-.4, -17.2, -1.1), 47), "214c": ((5.2, -13.6, -.3), (-.2, -10.6, -.5), 25), "214d": ((.4, -7.8, .35), (-.5, -17, -.55), 30)}


# ---------- the ground ----------

def shore(x):
    """y of the water line."""
    return -21 + 1.1 * math.sin(.19 * x + .6) + .5 * math.sin(.47 * x) + 18 * kit.smoothstep((-x - 28) / 24)


def sink(off, look):
    """Depth of the sea, off metres from the water line."""
    d = min(.030 * off, .36) + .011 * max(0, off - 12)
    return min(d, .50) if look == "sunrise" else min(d + .05 * max(0, off - 70), 2.3)


def ground(x, y, look="night"):
    if look == "news":
        return WATER + (.062 * y if y > 0 else max(.045 * y, -2.6))
    if y > -7:
        return 0.0
    if y > -7 - DROP and abs(x) < 3.9:
        return -.17 * min(10, math.floor((-7 - y) / (DROP / 10)) + 1)
    s = y - shore(x)
    return min(LOW, WATER + .058 * s) if s > 0 else WATER - sink(-s, look)


def grid(name, xs, ys, z, mat, **more):
    """Sheet over a net of places, with a number per point for the painter: name=function(x, y)."""
    n = len(xs)
    o = kit.mesh(name, ([(x, y, z(x, y)) for y in ys for x in xs], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(len(ys) - 1) for i in range(n - 1)]), mat, False)
    for k, fn in more.items():
        o.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", [fn(x, y) for y in ys for x in xs])
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    return o


def stretch(a, b, step, far, grow=1.25):
    """Numbers from a to b in even steps, then ever wider ones out to -far and far."""
    out, d = list(np.arange(a, b + 1e-6, step)), step
    while out[-1] < far:
        d *= grow
        out.append(out[-1] + d)
    d = step
    while out[0] > -far:
        d *= grow
        out.insert(0, out[0] - d)
    return out


def wires(name):
    """Empty material: (material, node, op, mix, attr, position, seconds)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    node, op, mix, attr = kit._tools(m)
    x, y, _ = node("ShaderNodeSeparateXYZ", node("ShaderNodeNewGeometry", all_outputs=True)[0], all_outputs=True)
    clock = m.node_tree.nodes.new("ShaderNodeValue")
    clock.outputs[0].driver_add("default_value").driver.expression = "frame / 24"
    return m, node, op, mix, attr, x, y, clock.outputs[0]


def noise(node, op, x, y, t, sx, sy, st, detail=1.0):
    v = node("ShaderNodeCombineXYZ", op("MULTIPLY", x, sx), op("MULTIPLY", y, sy), op("MULTIPLY", t, st))
    return node("ShaderNodeTexNoise", v, None, 1.0, detail)


def finish(m, colour, clear=None):
    N, L = m.node_tree.nodes, m.node_tree.links
    e, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    L.new(colour, e.inputs[0])
    if clear is None:
        L.new(e.outputs[0], out.inputs[0])
        return m
    k = N.new("ShaderNodeMixShader")
    L.new(clear, k.inputs[0])
    L.new(N.new("ShaderNodeBsdfTransparent").outputs[0], k.inputs[1])
    L.new(e.outputs[0], k.inputs[2])
    L.new(k.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


def beach_paint():
    """Snow, dry sand, wet sand by the number `land` (metres from the water line)."""
    m, node, op, mix, attr, x, y, _ = wires("harbour.beach")
    n = noise(node, op, x, y, 0.0, .8, .8, 1, 3.0)
    s = op("ADD", attr("land"), op("MULTIPLY", op("SUBTRACT", n, .5), 5.0))
    c = mix(op("GREATER_THAN", s, 3.0), hexc("#8d705f"), hexc("#b8947c"))
    c = mix(op("GREATER_THAN", s, 4.9), c, hexc("#c9cfe6"))                 # a darker rim shows that the snow lies on top
    c = mix(op("GREATER_THAN", s, 5.15), c, hexc("#f3f5fd"))
    soft = noise(node, op, x, y, 0.0, .33, .9, 1, 1.0)
    c = mix(op("MULTIPLY", op("GREATER_THAN", soft, .60), op("GREATER_THAN", s, 5.6)), c, hexc("#dfe5f6"))
    return finish(m, kit._night(node, op, mix, c))


SEA = {   # deep, water, light, glitter, foam, rings on it when the robots stand still
    "night": ("#0b1838", "#132a56", "#27477f", "#e8ecdf", "#b9cdf0"), "sunrise": ("#a8769c", "#cc90aa", "#efb0b6", "#ffdf9c", "#fff4f2"), "news": ("#1c2550", "#303a70", "#6b4a80", "#ff9a55", "#e6d6ea")}


def sea_paint(look, way, mirror):
    """Water in flat steps: waves that grow with the distance, a path of light towards `way`, foam that comes and goes by the number `off`."""
    deep, water, pale, shine, foam = map(hexc, SEA[look])
    m, node, op, mix, attr, x, y, t = wires("harbour.sea")
    far = node("ShaderNodeCameraData", all_outputs=True)[2]
    fine, wide = noise(node, op, x, y, t, .42, 1.5, .45), noise(node, op, x, y, t, .065, .30, .25)
    k = op("MINIMUM", op("DIVIDE", far, 60.0), 1.0)
    wave = op("ADD", op("MULTIPLY", fine, op("SUBTRACT", 1.0, k)), op("MULTIPLY", wide, k))
    calm = op("MULTIPLY", op("MINIMUM", op("DIVIDE", far, 500.0), 1.0), .13)      # far away only the highest waves are drawn
    c = mix(op("GREATER_THAN", wave, op("ADD", .57, calm)), water, deep)
    c = mix(op("LESS_THAN", wave, op("SUBTRACT", .41, calm)), c, pale)
    ix, iy, _ = node("ShaderNodeSeparateXYZ", node("ShaderNodeNewGeometry", all_outputs=True)[4], all_outputs=True)
    flat_ = op("SQRT", op("ADD", op("MULTIPLY", ix, ix), op("MULTIPLY", iy, iy)))
    aside = op("ABSOLUTE", op("DIVIDE", op("SUBTRACT", op("MULTIPLY", ix, way.y), op("MULTIPLY", iy, way.x)), flat_))
    ahead = op("LESS_THAN", op("ADD", op("MULTIPLY", ix, way.x), op("MULTIPLY", iy, way.y)), 0.0)
    ripple = mix(k, noise(node, op, x, y, t, .9, 4.0, .9), noise(node, op, x, y, t, .10, .75, .5))
    glint = op("MULTIPLY", ahead, op("GREATER_THAN", op("SUBTRACT", ripple, op("MULTIPLY", aside, 3.4)), .43 if look != "night" else .47))
    c = mix(glint, c, shine)
    N, glow = m.node_tree.nodes, node("ShaderNodeShaderToRGB", node("ShaderNodeBsdfDiffuse", (1, 1, 1, 1)))
    lit = op("GREATER_THAN", node("ShaderNodeSeparateColor", glow, all_outputs=True)[0 if look != "night" else 2], .30)
    c = mix(lit, node("ShaderNodeVectorMath", c, (.68, .66, .74), operation="MULTIPLY"), c)
    # Surf: the rim runs up and down the sand, two or three lines of foam follow it.
    wob = op("MULTIPLY", op("SUBTRACT", noise(node, op, x, y, t, .45, .45, .12, 2.0), .5), 2.6)
    off = op("ADD", op("SUBTRACT", attr("off"), op("MULTIPLY", op("SINE", op("MULTIPLY", t, .95)), .55)), wob)
    lace = noise(node, op, x, y, t, 2.2, 2.6, .5, 2.0)
    rim = op("LESS_THAN", off, op("MULTIPLY", lace, .75))
    run = op("FRACT", op("DIVIDE", op("ADD", off, op("MULTIPLY", t, .6)), 4.2))
    line = op("MULTIPLY", op("LESS_THAN", run, op("MULTIPLY", op("SUBTRACT", lace, .34), .55)), op("LESS_THAN", off, op("MULTIPLY", noise(node, op, x, y, t, .16, .1, .1), 22.0)))
    white = op("MAXIMUM", rim, line)
    c = mix(white, c, foam)
    alpha = op("GREATER_THAN", off, 0.0)
    if mirror:                                                              # broken strips of the water let the robots' twins below it shine through
        strips = mix(k, noise(node, op, x, y, t, .5, 5.0, .7), noise(node, op, x, y, t, .12, 1.1, .4))
        see = op("MULTIPLY", op("MULTIPLY", op("LESS_THAN", strips, .56), op("SUBTRACT", 1.0, op("MAXIMUM", white, glint))), .62)
        alpha = op("MULTIPLY", alpha, op("SUBTRACT", 1.0, see))
    return finish(m, c, alpha)


# ---------- sky ----------

SKY = {   # from the horizon up; below the horizon; cloud, its shade; azimuth from -Y towards -X and height of the disc
    "night": ([(0, "#2a3f78"), (5, "#1c2c5e"), (18, "#121d46"), (45, "#0b1230"), (90, "#080d24")], "#132a56", "#3b4c7e", "#26345f", (68, 17)),
    "sunrise": ([(0, "#ffc79a"), (3, "#ffa9a0"), (10, "#f78fa8"), (26, "#e58bb4"), (55, "#c593c6"), (90, "#a893cc")], "#cc90aa", "#ea7f9e", "#cf6c98", (33, 1.1)),
    "news": ([(0, "#ff9a4e"), (4, "#f4685a"), (12, "#b34f7c"), (28, "#5d3c7d"), (90, "#30265c")], "#303a70", "#6d4080", "#4d3470", (180 + 14, 2.2))}


def heading(az, up=0.0):
    """Direction: az degrees from -Y (0) towards -X (90)."""
    a, e = math.radians(az), math.radians(up)
    return Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def heaven(look):
    bands, below, cloud, dim, (az, high) = SKY[look]
    rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    n = 2048
    up = np.linspace(-90, 90, n)
    pic = np.ones((n, 8, 4), np.float32)
    for i in range(3):
        pic[..., i] = np.where(up < 0, rgb(below)[i], np.interp(up, [b[0] for b in bands], [rgb(b[1])[i] for b in bands]))[:, None]
    image = bpy.data.images.new("harbour.sky", 8, n)
    image.pixels.foreach_set(pic.ravel())
    image.pack()
    t = bpy.context.scene.world.node_tree
    tex = t.nodes.new("ShaderNodeTexEnvironment")
    tex.image = image
    t.links.new(tex.outputs[0], next(q for q in t.nodes if q.type == "BACKGROUND").inputs[0])
    root, R = empty("harbour.sky"), 1150
    F = lambda c: kit.flat("harbour.sky" + c, hexc(c), glow=True)

    def disc(a, e, r, c, near=0):
        d = heading(a, e)
        q = d.to_track_quat("Y", "Z")
        o = kit.mesh("harbour.disc", ([tuple(d * (R - near) + q @ Vector((r * math.cos(u), 0, r * math.sin(u)))) for u in (math.tau * i / 64 for i in range(64))], [tuple(range(64))]), F(c), False)
        o.parent, o.visible_shadow = root, False
    if look == "night":
        disc(az, high, 40, "#3a4d84"), disc(az, high, 29, "#f4f0da", 1)
        for a, e, r in ((-.5, .3, 6), (.45, -.35, 4.5), (.5, .55, 3), (-.35, -.6, 3)):
            disc(az + a, high + e, r, "#d8d5c2", 2)
        rnd, stars = random.Random(4), []
        for _ in range(260):
            d = heading(rnd.uniform(-180, 180), 4 + 80 * rnd.random() ** 1.6) * (R + 20)
            x = d.cross(Vector((0, 0, 1))).normalized() * rnd.choice((.8, .8, 1.1, 1.6))
            z = x.cross(d).normalized() * x.length
            stars.append(([tuple(d + x), tuple(d + z), tuple(d - x), tuple(d - z)], [(0, 1, 2, 3)]))
        kit.mesh("harbour.stars", join(stars), F("#c9d4f6"), False).parent = root
    else:
        disc(az, high, 44 if look == "sunrise" else 48, "#ffd28c"), disc(az, high, 33 if look == "sunrise" else 34, "#fff0b0", 1)
    rnd, bag = random.Random(11), {dim: [], cloud: []}
    for i in range(110):
        a, e = rnd.uniform(-180, 180), 4 + 34 * rnd.random() ** 1.3
        w = rnd.uniform(5, 15) * (.5 + e / 24)
        h = w * rnd.uniform(.06, .11)
        for c, k, lift, near in ((dim, 1, 0, 6), (cloud, .72, .18, 8)):
            bumps = [1 + .5 * math.sin(j * 1.9 + i) * math.sin(j * .7 + 2 * i) for j in range(17)]
            rim = [(a + w * k * (j / 8 - 1), e + lift + h * k * bumps[j] * (1 - (j / 8 - 1) ** 2) ** .6) for j in range(17)]
            rim += [(a + w * k * (1 - j / 8), e + lift - .30 * h * k * (1 - (j / 8 - 1) ** 2)) for j in range(1, 16)]
            bag[c].append(([tuple(heading(p, q) * (R - near)) for p, q in rim], [tuple(range(len(rim)))]))
    for c, geos in bag.items():
        o = kit.mesh("harbour.cloud", join(geos), F(c), False)
        o.parent, o.visible_shadow = root, False
    return root


# ---------- small things ----------

def solid(name, bag, ink, soft=True):
    """Shapes by colour as one still mesh with its outline in it, ready to be repeated."""
    from sets.rooftop import merge
    made = []
    for c, geos in bag.items():
        o = kit.mesh(name, join(geos), street.paint(c), soft)
        made += [o, hull(o, ink)]
    return merge(name, made)


def hull(o, width):
    kit.ink_outline(o, width)                                               # makes the material when there is none yet
    twin = bpy.data.objects[o.name + ".ink"]
    bpy.data.objects.remove(twin)
    c = o.copy()
    c.data = o.data.copy()
    c.data.materials.clear()
    c.data.materials.append(bpy.data.materials["ink"])
    c.data.vertices.foreach_set("co", [x for v in o.data.vertices for x in v.co + v.normal * width])
    bpy.context.collection.objects.link(c)
    return c


def gull(yaw=0.0, nod=0.0, tail=0.0, name="harbour.gull"):
    """A gull that sits, .40 m long, looks to -Y; its feet at the origin."""
    turn = Matrix.Translation((0, -.095, .225)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(nod, 4, "X")
    H = lambda g: moved(g, turn)
    bag = {"#ffffff": [tube([(0, -.13, .175, .045, .045), (0, -.07, .15, .078, .075), (0, .03, .135, .075, .068), (0, .13, .130 + tail, .035, .03)], 14, 14), tube([(0, -.09, .16, .05, .05), (0, -.10, .23, .038, .040)], 8, 12), H(ball((0, -.008, .035), (.041, .052, .042)))],
           "#aab4c6": [tube([(s * .058, -.08, .165, .020, .040), (s * .078, .02, .155, .022, .050), (s * .045, .15, .145 + tail, .012, .026)], 12, 10) for s in (1, -1)],
           "#33343c": [tube([(s * .035, .14, .143 + tail, .012, .018), (s * .012, .235, .135 + tail * 1.6, .006, .008)], 6, 8) for s in (1, -1)] + [H(ball((s * .036, -.028, .045), (.008, .010, .011))) for s in (1, -1)],
           "#f2a02c": [H(tube([(0, -.05, .030, .013, .014), (0, -.085, .026, .010, .012), (0, -.112, .012, .004, .006)], 8, 8))] + [tube([(s * .028, .01, .09, .008, .008), (s * .030, .0, .004, .008, .008), (s * .030, -.045, .004, .014, .005)], 8, 8) for s in (1, -1)]}
    return solid(name, bag, .005)


def crab(name="harbour.crab"):
    """A small red crab, .26 m wide, looks to -Y; stands on the origin."""
    red, dark = [ball((0, 0, .055), (.075, .055, .036))], []
    for s in (1, -1):
        red += [tube([(s * .06, -.03, .055, .012, .012), (s * .115, -.055, .085, .013, .013), (s * .105, -.095, .105, .012, .012)], 8, 8), ball((s * .098, -.115, .118), (.024, .034, .022))]
        dark += [tube([(s * .05, y, .05, .008, .008), (s * .11, y * 1.5, .075, .008, .008), (s * .145, y * 2, .0, .005, .005)], 8, 8) for y in (-.012, .012, .034)] + [tube([(s * .022, -.045, .075, .006, .006), (s * .026, -.055, .112, .006, .006)], 4, 8)]
    return solid(name, {"#e2502e": red, "#b23a24": dark, "#23202a": [ball((s * .026, -.058, .118), (.011, .011, .011)) for s in (1, -1)]}, .005)


def weed(tree, name="harbour.weed", seed=0):
    """Seaweed that lies over both shoulders. tree: skin of the unposed robot, facing -Y."""
    rnd, bag = random.Random(seed), {"#7b8432": [], "#56622a": []}
    for s in (1, -1):
        for k in range(13):
            x, down = s * rnd.uniform(.30, .62), rnd.uniform(.14, .62) * (1 if k % 4 else 1.35)
            front, pts = -1 if rnd.random() < .75 else 1, []
            for y in (.10, 0):
                hit = tree.ray_cast(Vector((x, -front * y, 3)), Vector((0, 0, -1)))[0]
                if hit:
                    pts.append(hit + Vector((0, 0, .015)))
            if not pts:
                continue
            z = pts[-1].z - .10
            while z > pts[0].z - down:
                w = x + .025 * math.sin(z * 14 + k)
                hit = tree.ray_cast(Vector((w, front * 2, z)), Vector((0, -front, 0)))[0]
                y = hit.y if hit and front * hit.y > 0 else pts[-1].y
                y = max(y, pts[-1].y) if front > 0 else min(y, pts[-1].y)       # it hangs straight below the shoulder
                pts.append(Vector((w, y + front * .018, z)))
                z -= .10
            if len(pts) < 3:
                continue
            wide = [.036 * (1 + .75 * (i % 2)) * (1 - .65 * i / len(pts)) + .005 for i in range(len(pts))]
            bag["#7b8432" if k % 3 else "#56622a"].append(tube([(*p, w, .010) for p, w in zip(pts, wide)], len(pts) * 4, 8))
    return solid(name, bag, .005)


def tree_of(objects):
    v, f = [], []
    for o in objects:
        f += [[i + len(v) for i in p.vertices] for p in o.data.polygons]
        v += [q.co for q in o.data.vertices]
    return BVHTree.FromPolygons(v, f)


def dress(h):
    """Seaweed on the shoulders and a crab on the lid of a real robot (heroes.rtv02, still unposed). Returns (weed, crab), fixed to its bones."""
    t = tree_of([o for o in h.rig.children if o.type == "MESH" and not o.name.endswith((".ink", ".still"))])
    out = []
    for o, bone, at in ((weed(t), "chest", None), (crab(), "head", t.ray_cast(Vector((0, 0, 4)), Vector((0, 0, -1)))[0])):
        if at:
            o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(.5, 4, "Z") @ Matrix.Scale(1.15, 4))
        h.skin(o, [bone])
        out.append(o)
    return out


def footprints(a, b, z=.004, step=.36, wide=.09, name="harbour.print"):
    """A trail in the snow from a to b (x, y): one object per foot, so that a scene can let them appear one by one."""
    a, b = Vector((*a, z)), Vector((*b, z))
    d = (b - a).normalized()
    side, out = Vector((-d.y, d.x, 0)), []
    for i in range(int((b - a).length / step)):
        c = a + d * step * i + side * wide * (1 if i % 2 else -1)
        geo = [[tuple(c + d * (o + r * math.cos(u)) + side * w * math.sin(u)) for u in (math.tau * k / 14 for k in range(14))] for o, r, w in ((.05, .085, .050), (-.085, .045, .038))]
        o = kit.mesh(name, join([(g, [tuple(range(14))]) for g in geo]), street.paint("#a3b0d8"), False)
        o.visible_shadow = False
        out.append(o)
    return out


# ---------- robots by the thousand ----------

PIECES = {"chest": ("hips", "spine", "chest", "neck", "cuffs"), "head": ("head",), **{b + k: (b + k,) for k in "LR" for b in ("arm.", "fore.", "thigh.", "shin.", "foot.")}, **{"hand." + k: ("hand." + k, *[f"grip{i}.{k}" for i in range(3)]) for k in "LR"}}


def still(h, name, ratio, aims, pieces=None):
    """A posed hero as one mesh with outlines. pieces: write into `piece` which of them each point belongs to."""
    from sets.rooftop import merge
    h.pose(1, aims, Vector())
    bpy.context.view_layer.update()
    dg, made = bpy.context.evaluated_depsgraph_get(), []
    width = {o.data: o.modifiers["swell"].strength for o in h.rig.children_recursive if "swell" in o.modifiers}
    for o in [o for o in h.rig.children_recursive if o.type == "MESH" and not o.name.endswith((".ink", ".caster")) and not o.hide_render and not o.hide_viewport]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        me.materials.clear()
        me.materials.append(o.material_slots[0].material)
        c = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(c)
        if ratio < 1 and len(me.vertices) > 60:
            c.modifiers.new("less", "DECIMATE").ratio = ratio
            kit.bake(c)
        if pieces:
            groups = {g.name for g in o.vertex_groups}
            i = next((i for i, bones in enumerate(pieces.values()) if groups & set(bones)), 0)
            c.data.attributes.new("piece", "INT", "POINT").data.foreach_set("value", [i] * len(c.data.vertices))
        made.append(c)
        if o.data in width:
            made.append(hull(c, width[o.data]))
    return merge(name, made)


class Army:
    """Thousands of robots as instances of a few meshes. army.at(f, seconds=, dark=, stand=, gulls=, weed=) keys them all:

    seconds  how long they have walked since the start (freeze it and they freeze in the step)
    dark     the stripes of the rows 0 .. dark-1 are off; row 0 is the one nearest to the gate, army.rows is their number
    stand    1: all stand upright on their spots; 0: they walk
    gulls    share 0..1 of the standing robots that have a gull on the lid;   weed: share with seaweed
    army.show(f, on) hides or shows them; army.speed: metres a second. Detail follows the camera by itself."""

    def __init__(self, points, rows, turn, bed, mirror=False):
        from heroes import rtv02
        from sets import rooftop
        import mocap
        old = set(bpy.data.objects)
        h = rtv02.build()
        gait, hang = rtv02.Gait(h, mocap.Move("104_19")), dict(h.hang)
        a, b = 2.6333, 3.8417                                               # two like moments of the walk
        self.count = n = round((b - a) * 24)
        ya, yb = gait.at(a)[1].y, gait.at(b)[1].y
        self.speed, self.rows, self.turn = (ya - yb) / (b - a), rows, turn
        near, *less = (still(h, f"harbour.robot{q}", q, hang, PIECES) for q in (.4, .10, .025))
        rest = [h.pose(1, hang, Vector())[p].inverted() for p in PIECES]
        poses = []
        for i in range(n):
            aims, r = gait.at(a + (b - a) * i / n)
            M = h.pose(1, aims, Vector((r.x, 0, r.z)))
            poses.append([M[p] @ q for p, q in zip(PIECES, rest)])
        poses.append([Matrix() for _ in PIECES])
        skin = BVHTree.FromPolygons([v.co for v in near.data.vertices], [p.vertices for p in near.data.polygons])
        lid = skin.ray_cast(Vector((0, 0, 4)), Vector((0, 0, -1)))[0].z
        green = weed(skin)
        green.data.attributes.new("piece", "INT", "POINT")
        for o in set(bpy.data.objects) - old - {near, *less, green}:
            bpy.data.objects.remove(o)
        scan = next(m for m in near.data.materials if m.name.startswith("scan"))
        for q in scan.node_tree.nodes:
            if q.type == "ATTRIBUTE" and q.attribute_name == "glow":
                q.attribute_type = "INSTANCER"
        T = lambda c, d: kit.toon("harbour.far" + c, hexc(c), hexc(d))
        tone = (T("#d8d4ce", "#a8a29c"), T("#585253", "#353031"), scan)
        far = [rooftop.merge("harbour.far", [kit.mesh("harbour.far", g, m) for g, m in rooftop.crude(k, tone)]) for k in (1, 0)]        # the first shines, so its amber is drawn a little larger
        self.kit = {k: bpy.data.collections.new("harbour." + k) for k in ("bodies", "greens", "gulls", "casters", "bands")}
        thin = less[-1].copy()                                              # unseen and a little thinner: it alone throws the shadows, or outlines and joints fill the shadow store with rags
        thin.data = less[-1].data.copy()
        cut = bmesh.new()
        cut.from_mesh(thin.data)
        ink = [i for i, q in enumerate(thin.data.materials) if q.name == "ink"]
        bmesh.ops.delete(cut, geom=[q for q in cut.faces if q.material_index in ink], context="FACES")
        for v in cut.verts:
            v.co -= v.normal * .022
        cut.to_mesh(thin.data)
        cut.free()
        for k, sources in (("bodies", (near, *less)), ("greens", (green,)), ("casters", (thin,))):
            for j, src in enumerate(sources):
                self._poses(src, poses, self.kit[k], f"harbour.{k}{j}")
        for i, o in enumerate(far):
            self.kit["bodies"].objects.link(o)
            o.name = f"harbour.bodies9.{i}"
        for i, (yaw, nod, tail) in enumerate(((0, 0, 0), (.7, 0, 0), (-.8, .05, 0), (.25, .45, .01), (0, 0, .025), (-1.5, .1, 0))):
            self.kit["gulls"].objects.link(gull(yaw, nod, tail, f"harbour.gull{i}"))
        band = kit.mesh("harbour.band", kit.stack([(z, 0, .315, -.295, .295) for z in (1.925, 2.02)], n=2, m=12, power=2.3), scan, False)
        self.kit["bands"].objects.link(band)
        ring = join([self._ring(.46, .045, 1), self._ring(.72, .022, 2)])
        foam = kit.mesh("harbour.ring", ring, kit.flat("harbour.ring", hexc(SEA[bed["look"]][4]), glow=True), False)
        for k, c in self.kit.items():
            for o in c.objects:
                o.visible_shadow, o.visible_camera = k == "casters", k != "casters"
                for home in [q for q in o.users_collection if q != c]:
                    home.objects.unlink(o)
        self.ctrl = empty("harbour.army.ctrl")
        me = bpy.data.meshes.new("harbour.army")
        me.from_pydata([p[:3] for p in points], [], [])
        me.attributes.new("row", "INT", "POINT").data.foreach_set("value", [p[3] for p in points])
        foam.hide_render, foam.visible_shadow = True, False
        self.body = bpy.data.objects.new("harbour.army", me)
        bpy.context.collection.objects.link(self.body)
        self.body.modifiers.new("army", "NODES").node_group = self._tree(bed, foam, lid, mirror)
        self.at(1, 0, 0, 0, 0, 0)

    @staticmethod
    def _ring(r, w, seed):
        rnd, v, f = random.Random(seed), [], []
        for i in range(40):
            u, k = math.tau * i / 40, w * (.55 + .5 * math.sin(i * .9 + seed) + rnd.random() * .3)
            v += [((r + q) * 1.2 * math.cos(u), (r + q) * math.sin(u), 0) for q in (-k / 2, k / 2)]
            if k > w * .35:
                f.append((2 * i, 2 * i + 1, (2 * i + 3) % 80, (2 * i + 2) % 80))
        return v, f

    @staticmethod
    def _poses(src, poses, home, name):
        n = len(src.data.vertices)
        co, piece = np.empty(n * 3), np.empty(n, int)
        src.data.vertices.foreach_get("co", co)
        src.data.attributes["piece"].data.foreach_get("value", piece)
        co = np.c_[co.reshape(-1, 3), np.ones(n)]
        for i, M in enumerate(poses):
            me = src.data.copy()
            me.vertices.foreach_set("co", np.einsum("nij,nj->ni", np.array(M)[piece], co)[:, :3].ravel())
            o = bpy.data.objects.new(f"{name}.{i:02d}", me)
            home.objects.link(o)
        bpy.data.objects.remove(src)

    def _tree(self, bed, foam, lid, mirror):
        """Geometry nodes: where each robot is, which mesh it shows, whether its stripe burns."""
        t = bpy.data.node_groups.new("harbour.army", "GeometryNodeTree")
        t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

        def node(kind, props=(), out=0, **ins):
            q = t.nodes.new(kind)
            for k, v in dict(props).items():
                setattr(q, k, v)
            for k, v in ins.items():
                s = next(i for i in q.inputs if i.enabled and i.name.replace(" ", "_") == k) if not k.startswith("i_") else q.inputs[int(k[2:])]
                if isinstance(v, bpy.types.NodeSocket):
                    t.links.new(v, s)
                else:
                    s.default_value = v
            return next(o for o in q.outputs if o.enabled and o.name == out) if isinstance(out, str) else q.outputs[out]
        op = lambda kind, a, b=0.0: node("ShaderNodeMath", {"operation": kind}, i_0=a, i_1=b)
        vec = lambda x, y, z: node("ShaderNodeCombineXYZ", i_0=x, i_1=y, i_2=z)

        def split(v):
            q = t.nodes.new("ShaderNodeSeparateXYZ")
            t.links.new(v, q.inputs[0])
            return q.outputs
        rnd = lambda seed, id_=None: node("FunctionNodeRandomValue", {"data_type": "FLOAT"}, "Value", Seed=seed, **({"ID": id_} if id_ else {}))
        info = lambda o, out, props=(): node("GeometryNodeObjectInfo", props, out, Object=o)
        seconds, dark, stand = split(info(self.ctrl, "Location"))
        birds, greens, _ = split(info(self.ctrl, "Scale"))
        clock = node("GeometryNodeInputSceneTime", out="Seconds")
        G = node("NodeGroupInput")
        way = Vector((math.sin(self.turn), -math.cos(self.turn), 0))
        gone = op("MULTIPLY", op("MULTIPLY", seconds, self.speed), op("SUBTRACT", 1.0, stand))
        G = node("GeometryNodeSetPosition", Geometry=G, Offset=vec(op("MULTIPLY", gone, way.x), op("MULTIPLY", gone, way.y), 0.0))
        x, y, _ = split(node("GeometryNodeInputPosition"))
        hit = node("GeometryNodeRaycast", {}, "Hit Position", Target_Geometry=info(bed, "Geometry"), Source_Position=vec(x, y, 60.0), Ray_Direction=(0, 0, -1), Ray_Length=100.0)
        G = node("GeometryNodeSetPosition", Geometry=G, Position=vec(x, y, split(hit)[2]))
        row = node("GeometryNodeInputNamedAttribute", {"data_type": "INT"}, "Attribute", Name="row")
        lit = op("SUBTRACT", 1.0, op("LESS_THAN", row, dark))
        G = node("GeometryNodeStoreNamedAttribute", {"data_type": "FLOAT", "domain": "POINT"}, "Geometry", Geometry=G, Name="glow", Value=lit)
        G = node("GeometryNodeStoreNamedAttribute", {"data_type": "FLOAT", "domain": "POINT"}, "Geometry", Geometry=G, Name="floor", Value=split(node("GeometryNodeInputPosition"))[2])
        eye = info(node("GeometryNodeInputActiveCamera"), "Location")
        P = node("GeometryNodeInputPosition")
        away = node("ShaderNodeVectorMath", {"operation": "DISTANCE"}, "Value", i_0=P, i_1=eye)
        m = self.count + 1
        step = op("MODULO", op("ADD", op("FLOOR", op("ADD", op("MULTIPLY", seconds, 24.0), .01)), op("FLOOR", op("MULTIPLY", rnd(3), 5.0))), float(self.count))
        pose = op("ADD", op("MULTIPLY", step, op("SUBTRACT", 1.0, stand)), op("MULTIPLY", stand, float(self.count)))
        mid, dull = op("LESS_THAN", away, 75.0), op("SUBTRACT", 1.0, lit)
        level = op("ADD", op("GREATER_THAN", away, 8.0), op("GREATER_THAN", away, 20.0))
        closer = op("ADD", pose, op("MULTIPLY", level, float(m)))
        any_ = op("ADD", op("MULTIPLY", mid, op("ADD", pose, 2.0 * m)), op("MULTIPLY", op("SUBTRACT", 1.0, mid), op("ADD", 3.0 * m, dull)))
        crowd = lambda c: node("GeometryNodeCollectionInfo", {}, "Instances", Collection=c, Separate_Children=True, Reset_Children=True)
        wz = node("GeometryNodeInputNamedAttribute", {"data_type": "FLOAT"}, "Attribute", Name="floor")       # the points are moved later, this stays

        def put(what, index, sel, at=None, turn=self.turn, size=(1, 1, 1)):
            g = G if at is None else node("GeometryNodeSetPosition", Geometry=G, Position=at)
            rot = node("FunctionNodeEulerToRotation", i_0=vec(0.0, 0.0, turn))
            more = {} if index is None else dict(Pick_Instance=True, Instance_Index=node("FunctionNodeFloatToInt", {"rounding_mode": "ROUND"}, i_0=index))
            return node("GeometryNodeInstanceOnPoints", Points=g, Selection=node("FunctionNodeCompare", {"data_type": "FLOAT", "operation": "GREATER_THAN"}, A=sel, B=.5), Instance=what, Rotation=rot, Scale=size, **more)
        px, py, pz = split(P)
        seen = op("GREATER_THAN", wz, WATER - 2.25)
        beat = op("FLOOR", op("DIVIDE", op("ADD", clock, op("MULTIPLY", rnd(5), 9.0)), 1.4))
        index = node("GeometryNodeInputIndex")
        bird = op("FLOOR", op("MULTIPLY", rnd(11, node("FunctionNodeFloatToInt", i_0=op("ADD", op("MULTIPLY", index, 977.0), beat))), 5.99))
        wet = op("MULTIPLY", op("LESS_THAN", wz, WATER - .03), op("GREATER_THAN", wz, WATER - 2.1))
        puls = op("ADD", .92, op("MULTIPLY", op("SINE", op("ADD", op("MULTIPLY", clock, 2.2), op("MULTIPLY", rnd(15), 6.3))), .10))
        wide = op("ADD", .92, op("MULTIPLY", .58, op("MINIMUM", 1.0, op("MAXIMUM", 0.0, op("DIVIDE", op("SUBTRACT", away, 14.0), 60.0)))))      # the farther, the wider the amber, or nobody sees the rows go dark from above
        out = [put(crowd(self.kit["bands"]), 0.0, op("MULTIPLY", lit, op("MULTIPLY", op("GREATER_THAN", away, 14.0), op("GREATER_THAN", wz, WATER - 1.95))), size=vec(wide, wide, 1.0)),
               put(crowd(self.kit["bodies"]), op("ADD", op("MULTIPLY", mid, closer), op("MULTIPLY", op("SUBTRACT", 1.0, mid), any_)), seen),
               put(crowd(self.kit["casters"]), pose, op("MULTIPLY", op("LESS_THAN", away, 45.0), op("GREATER_THAN", wz, WATER - 1.2))),
               put(crowd(self.kit["greens"]), pose, op("MULTIPLY", mid, op("LESS_THAN", rnd(7), greens))),
               put(crowd(self.kit["gulls"]), bird, op("MULTIPLY", stand, op("LESS_THAN", rnd(9), birds)), vec(px, py, op("ADD", pz, lid - .004)), op("ADD", self.turn, op("MULTIPLY", op("SUBTRACT", rnd(13), .5), 2.6)), (1.3,) * 3),
               put(info(foam, "Geometry"), None, op("MULTIPLY", wet, mid), vec(px, py, WATER + .012), self.turn, vec(puls, puls, 1.0))]
        if mirror:
            out.append(put(crowd(self.kit["bodies"]), any_, op("LESS_THAN", wz, WATER), vec(px, py, op("SUBTRACT", 2 * WATER, pz)), self.turn, (1, 1, -1)))
        q, end = t.nodes.new("GeometryNodeJoinGeometry"), t.nodes.new("NodeGroupOutput")
        for g in out:
            t.links.new(g, q.inputs[0])
        t.links.new(q.outputs[0], end.inputs[0])
        return t

    def show(self, f, on):
        self.body.hide_render = not on
        self.body.keyframe_insert("hide_render", frame=f)

    def at(self, f, seconds=0.0, dark=0, stand=0, gulls=0.0, weed=.35):
        c = self.ctrl
        c.location, c.scale = (seconds, dark, stand), (gulls, weed, 1)
        c.keyframe_insert("location", frame=f), c.keyframe_insert("scale", frame=f)


def field(first, turn, cols, rows, step, keep):
    """Straight rows; row 0 is the foremost. keep(x, y) says who is there; the one at `first` is left out."""
    d, out = Vector((math.sin(turn), -math.cos(turn))), []
    side = Vector((-d.y, d.x))
    for k in range(rows[0], rows[1]):
        for i in range(cols[0], cols[1]):
            p = Vector(first).xy - d * k * step[1] + side * i * step[0]
            if (k or i) and keep(p.x, p.y):
                out.append((p.x, p.y, 0, k))
    low = min(p[3] for p in out)
    return [(x, y, z, k - low) for x, y, z, k in out], max(p[3] for p in out) - low + 1


# ---------- the building ----------

WALLS = {"night": ("#525873", "#41475f", "#646b87", "#767d98", "#59607c"), "sunrise": ("#a9a3b8", "#8f89a2", "#bbb5c6", "#cbc6d4", "#9a97ae")}       # wall, rib, post, rim, gate


def leaf(w, h, look):
    """Half of the gate, hinge edge at x 0, to +x: planks with a frame and two diagonals."""
    _, RIB, POST, _, GATE = WALLS[look]
    b = parts()
    b[GATE].append(cube((0, w), (-.06, .06), (.04, h)))
    b[RIB] += [cube((x - .012, x + .012), (-.068, -.06), (.3, h - .3)) for x in np.arange(.55, w - .2, .42)]
    b[POST] += [cube((0, w), (-.13, -.06), z) for z in ((.04, .34), (h - .30, h), (h * .5 - .13, h * .5 + .13))] + [cube(x, (-.13, -.06), (.04, h)) for x in ((0, .28), (w - .28, w))]
    for lo, hi in ((.34, h * .5 - .13), (h * .5 + .13, h - .30)):
        b[POST].append(prism([(.28, lo), (.28, lo + .28), (w - .5, hi), (w - .28, hi), (w - .28, hi - .28), (.5, lo)], (-.115, -.06), "y"))
    b[INKY] += [moved(lathe([(.045, 0), (.045, .02), (.025, .035)], 8), Matrix.Translation((x, -.13, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")) for x in (.14, w - .14) for z in (.2, h * .25, h * .5, h * .75, h - .15)]
    return b


def warehouse(look):
    WALL, RIB, POST, RIM, GATE = WALLS[look]
    night, white, bag, back = look == "night", [], parts(), parts()
    GX, GZ, H0, H1, Z0, Z1 = 3.6, 5.6, 5.8, 7.1, .80, 2.10
    y = (0, .4)
    bag[WALL] += [cube((-62, -GX), y, (-.2, TOP)), cube((-GX, GX), y, (GZ, TOP)), cube((GX, H0), y, (-.2, TOP)), cube((H1, 18), y, (-.2, TOP)), cube((H0, H1), y, (-.2, Z0)), cube((H0, H1), y, (Z1, TOP)),
                  cube((17.6, 18), (.4, 60), (-.2, TOP)), cube((-62, -61.6), (.4, 60), (-.2, TOP))]
    pour("harbour.wall", bag, 0, shadow=False)
    posts = [x for x in range(-60, 18, 8) if abs(x) > GX + .6] + [-4.35, 4.35]
    back[POST] += [cube((x - .28, x + .28), (-.28, 0), (-.2, TOP + .25)) for x in posts]
    back[RIM] += [cube((-62.2, 18.2), (-.20, 0), (7.1, 7.38)), cube((-62.2, 18.2), (-.34, .5), (TOP, TOP + .3)), cube((-GX - .35, GX + .35), (-.36, 0), (GZ, GZ + .38))]
    back[RIM] += [cube((17.5, 18.34), (.5, 60), (TOP, TOP + .3))]
    pour("harbour.posts", back, .02, shadow=False)
    ribs = [x for x in np.arange(-61.4, 17.8, .8) if not (abs(x) < 4.7 or 5.5 < x < 7.4)]
    pour("harbour.ribs", {RIB: [cube((x - .05, x + .05), (-.03, 0), (0, 7.1)) for x in ribs] + [cube((x - .05, x + .05), (-.03, 0), (7.38, TOP)) for x in np.arange(-61.4, 17.8, .8)]}, 0, shadow=False)
    for a, b in zip([-62, *range(-52, 18, 10)], [*range(-52, 18, 10), 18]):
        white += [ridge((a, .06, TOP + .30), (b, .06, TOP + .30), .40, .22, a, .8), ridge((a, -.10, 7.38), (b, -.10, 7.38), .12, .11, a + 1, .7)]
    white += [ridge((18, a, TOP + .30), (18, a + 12, TOP + .30), .40, .22, a, .8) for a in range(0, 60, 12)] + [ridge((-GX - .3, -.18, GZ + .38), (GX + .3, -.18, GZ + .38), .19, .15, 5, .5)]
    white += [ridge((a, -.12, 0), (b, -.12, 0), .42, .26, a, .5) for a, b in ((-61, -50), (-49, -38), (-37, -27), (-26, -16), (-15, -4.8), (8.2, 17.5))]
    # Roof with its boxes and the aerial over the gate.
    roof = parts()
    roof["#6b7796"].append(cube((-61.6, 17.6), (.4, 60), (TOP - .2, TOP)))
    pour("harbour.roof", roof, 0, shadow=False)
    top = parts()
    for x, yy, w in ((11, 9, 1.0), (-14, 7, .8), (-30, 12, 1.0), (-44, 8, .8)):
        top["#7f8aa6"] += [cube((x - w, x + w), (yy - w, yy + w), (TOP, TOP + .35)), moved(lathe([(w * .62, .35), (w * .62, .9), (w * .85, .92), (w * .85, 1.05), (w * .3, 1.35)], 18), Matrix.Translation((x, yy, TOP)))]
        white.append(patch(x + 2.8, yy + 1, 1.6, 1.0, TOP, round(x), .08))
    q = random.Random(9)
    white += [patch(q.uniform(-58, 14), q.uniform(3, 30), q.uniform(1.2, 3.4), q.uniform(.5, 1.3), TOP, i, .05) for i in range(34)]
    pour("harbour.roof_seams", {"#565f7c": [cube((x - .03, x + .03), (.5, 60), (TOP - .01, TOP + .012)) for x in range(-60, 18, 4)]}, 0, shadow=False)
    tip = Vector((0, 2.2, TOP + 7.4))
    mast = lambda s, t, z: Vector((s * .55 * (1 - z / 8.2), 2.2 + t * .55 * (1 - z / 8.2), TOP + z))
    slant = (.3, .9, .3)                                                     # kit.tube divides by zero when `wide` runs along the bar
    iron = [tube([(*mast(s, t, 0), .06, .06), (*mast(s, t, 6.2), .05, .05)], 4, 6, slant) for s in (1, -1) for t in (1, -1)]
    for k in range(7):
        for (s, t), (u, v) in (((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)), ((-1, 1), (1, 1))):
            iron += [tube([(*mast(s, t, k * .88), .032, .032), (*mast(u, v, k * .88 + .88), .032, .032)], 3, 6, slant), tube([(*mast(s, t, k * .88 + .88), .032, .032), (*mast(u, v, k * .88 + .88), .032, .032)], 3, 6, slant)]
    iron += [tube([(0, 2.2, TOP + 6, .05, .05), (*tip, .03, .03)], 4, 8, slant)] + [tube([(-w, 2.2, TOP + z, .025, .025), (w, 2.2, TOP + z, .025, .025)], 4, 6, slant) for z, w in ((5.2, .9), (5.9, .7), (6.6, .45))] + [cube((-.9, .9), (1.3, 3.1), (TOP, TOP + .22))]
    top["#8b95ae"] += iron
    top["#dfe4ee"].append(moved(lathe([(.02, 0), (.32, .05), (.55, .18), (.56, .20), (.32, .08), (.02, .03)], 20), Matrix.Translation((.35, 1.85, TOP + 3.2)) @ Matrix.Rotation(math.radians(80), 4, "X")))
    top["*#ff4a36"].append(ball(tip, (.10, .10, .10)))
    pour("harbour.roof_things", top, .012, shadow=False)
    # Gate, and what is seen through it.
    gate = []
    for s in (1, -1):
        hinge = empty("harbour.gate", (-s * GX, .20, 0))
        for c, geos in leaf(GX, GZ, look).items():
            pour("harbour.gate", {c: [moved(g, lambda p, s=s: Vector((p.x * s, p.y, p.z))) for g in geos]}, .014 if c in (POST, GATE) else 0, hinge, shadow=False)
        if not night:
            hinge.rotation_euler.x = FALLEN
        gate.append(hinge)
    hall = parts()
    hall["*#231f2c" if night else "*#6e5a5c"] += [cube((-9, 9), (16, 16.1), (0, 7)), cube((-9.1, -9), (.4, 16), (0, 7)), cube((9, 9.1), (.4, 16), (0, 7)), cube((-9, 9), (.4, 16), (6.9, 7))]
    hall["*#1b1824" if night else "*#8f7a74"].append(cube((-9, 9), (.4, 16), (-.1, .01)))
    if not night:
        hall["*#ffe3a0"] += [cube((x - .16, x + .16), (q, q + 2.6), (6.7, 6.8)) for x in (-4, 0, 4) for q in (3, 7.5, 12)]
        hall["*#4b4a5e"] += [cube((x - .06, x + .06), (q - .06, q + .06), (0, 6)) for x in (-5.2, -7.2, 5.2, 7.2) for q in (3, 6, 9, 12, 15)] + [cube(x, (3, 15), (z - .08, z)) for x in ((-7.2, -5.2), (5.2, 7.2)) for z in (.4, 2.3, 4.2)]
        r = random.Random(1)
        hall["*#c8713a"] += [cube(tuple(sorted((s * 5.25, s * 6.7))), (q, q + r.uniform(.9, 1.25)), (z, z + r.uniform(.9, 1.35))) for s in (1, -1) for z in (.4, 2.3, 4.2) for q in np.arange(3.2, 14, 1.45) if r.random() < .85]
    pour("harbour.hall", hall, .012, shadow=False)
    if not night:                                                           # broken rim where the leaves tore out
        pour("harbour.rubble", {"#8a8f9f": [ball((x, q, .08), (a, a * .8, a * .7)) for x, q, a in ((-3.2, -.5, .22), (-2.7, -.8, .13), (3.1, -.6, .2), (3.35, -1.0, .12), (2.6, .6, .15))]}, .010, None, False)
    stripes = [prism([(s * GX, z), (s * (GX + .30), z + .30), (s * (GX + .30), z + .60), (s * GX, z + .30)], (-.012, -.002), "y") for s in (1, -1) for z in np.arange(.1, 5.0, .6)]
    pour("harbour.stripes", {"#e0a92e": stripes, "#33343c": [cube(tuple(sorted((s * GX, s * (GX + .30)))), (-.008, .1), (0, GZ)) for s in (1, -1)]}, 0, shadow=False)
    # Hatch, tunnel, belt.
    f = parts()
    f["#8b95ae"] += [cube((H0 - .16, H0), (-.10, .4), (Z0 - .16, Z1 + .16)), cube((H1, H1 + .16), (-.10, .4), (Z0 - .16, Z1 + .16)), cube((H0, H1), (-.10, .4), (Z1, Z1 + .16)), cube((H0, H1), (-.10, .4), (Z0 - .16, Z0 - .06))]
    f[INKY] += [moved(lathe([(.03, 0), (.03, .015), (.015, .025)], 8), Matrix.Translation((x, -.10, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")) for x in (H0 - .08, H1 + .08) for z in (Z0 - .06, (Z0 + Z1) / 2, Z1 + .08)]
    f["*#070912"] += [cube((H0, H1), (6, 6.1), (Z0 - .1, Z1)), cube((H0 - .02, H0), (.4, 6), (Z0 - .1, Z1)), cube((H1, H1 + .02), (.4, 6), (Z0 - .1, Z1)), cube((H0, H1), (.4, 6), (Z1, Z1 + .02))]
    white.append(ridge((H0 - .16, -.03, Z1 + .16), (H1 + .16, -.03, Z1 + .16), .10, .09, 3, .3))
    pour("harbour.hatch_frame", f, .010, shadow=False)
    hatch = empty("harbour.hatch", ((H0 + H1) / 2, .10, Z1))
    w = (H1 - H0) / 2 - .01
    pour("harbour.hatch", {"#8b95ae": [cube((-w, w), (-.03, .03), (-(Z1 - Z0) + .02, 0))], "#6a7490": [cube((-w + .1, w - .1), (-.045, -.03), (z, z + .05)) for z in (-1.05, -.65, -.25)]}, .010, hatch, shadow=False)
    hatch.rotation_euler.x = HATCH_OPEN if night else 0
    B0, B1, a, b = H0 + .12, H1 - .12, -2.55, 5.8
    r = .10
    t = parts()
    loop = [(a, Z0 - 2 * r), (a - r * .7, Z0 - 1.7 * r), (a - r, Z0 - r), (a - r * .7, Z0 - .3 * r), (a, Z0), (b, Z0), (b, Z0 - 2 * r)]
    t["#3a3d4a"].append(prism(loop, (B0, B1)))
    pour("harbour.belt", t, .010)
    e = parts()
    e["#9aa3b8"] += [cube(x, (a - .02, -.10), (Z0 - .20, Z0 + .035)) for x in ((B0 - .07, B0 - .01), (B1 + .01, B1 + .07))]
    e["#7f8aa6"] += [cube((x - .045, x + .045), (q - .045, q + .045), (0, Z0 - .2)) for x in (B0 + .02, B1 - .02) for q in (a + .15, -.75)] + [cube((B0, B1), (q - .03, q + .03), (.22, .28)) for q in (a + .15, -.75)] + [cube((x - .1, x + .1), (q - .1, q + .1), (0, .03)) for x in (B0 + .02, B1 - .02) for q in (a + .15, -.75)]
    e["#dfe4ee"] += [moved(lathe([(.05, 0), (.05, .02)], 12), Matrix.Translation((x, a, Z0 - r)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y")) for x, s in ((B0 - .07, -1), (B1 + .07, 1))]
    pour("harbour.belt_frame", e, .010)
    belt = empty("harbour.belt")
    pour("harbour.belt_slats", {"#5a5f70": [cube((B0 + .02, B1 - .02), (q, q + .035), (Z0 - .01, Z0 + .006)) for q in np.arange(a, b - .3, .25)]}, 0, belt, shadow=False)
    snow("harbour.wall_snow", white, .012, shadow=False)
    # Lamps on bent arms.
    lamps, spots = [], (-54, -43, -32, -21, -10, 9.6)
    arm = parts()
    for x in spots:
        arm["#4a5370"] += [tube([(x, 0, 4.6, .05, .05), (x, -.3, 4.75, .05, .05), (x, -.55, 5.3, .05, .05), (x, -1.0, 5.55, .05, .05), (x, -1.4, 5.35, .05, .05), (x, -1.45, 5.2, .05, .05)], 20, 8), moved(lathe([(.08, .14), (.16, .10), (.36, -.10), (.34, -.12)], 18), Matrix.Translation((x, -1.45, 5.15)))]
        white_cap = moved(ball((0, 0, 0), (.25, .25, .09)), lambda p, x=x: Vector((x + p.x, -1.45 + p.y, 5.25 + max(p.z, 0))))
        snow("harbour.lamp_snow", [white_cap], .008, shadow=False)
        pour("harbour.bulb", {"*#ffe39a" if night else "#d9d6d2": [ball((x, -1.45, 5.02), (.17, .17, .10))]}, .006, None, True, False)
        if night:
            lamps.append(light("harbour.lamp", (x, -1.45, 4.95), 520, (x, -3.3, 0), size=70))
    for l in lamps:                                                         # each lights only what is near, or the shadow store runs full
        l.data.use_custom_distance, l.data.cutoff_distance = True, 11
    pour("harbour.lamp", arm, .010, None, True, False)
    return dict(gate=gate, hatch=hatch, belt=belt, aerial=tip, lamps=lamps, at_belt=Vector(((H0 + H1) / 2, -1.7, Z0 + .008)), at_hatch=Vector(((H0 + H1) / 2, .6, Z0 + .008)))


def run(place, f, metres):
    """Belt rolls into the hatch; a thing on it moves by the same way along +Y."""
    place["belt"].location.y = metres % .25
    place["belt"].keyframe_insert("location", frame=f)


def quay(look):
    night, rnd, bag, white = look == "night", random.Random(6), parts(), []
    road = kit.toon("harbour.road", hexc("#eef1fc"), hexc("#a9b8e4"))
    kit.mesh("harbour.road", cube((-130, 70), (-7, 60), (-3.2, 0)), road, False).visible_shadow = False
    stone, edge = "#8d8a9c", "#a5a3b4"
    for x0, x1 in ((-130, -3.9), (3.9, 70)):
        bag[stone].append(cube((x0, x1), (-7.45, -7.0), (-4.2, .0)))
        bag[edge].append(cube((x0, x1), (-7.52, -6.98), (.0, .22)))
    pour("harbour.quay", bag, .016, shadow=False)
    for x0, x1 in ((-128, -108), (-107, -88), (-87, -70), (-69, -54), (-53, -40), (-39, -27), (-26, -15), (-14, -4.6), (4.6, 16), (17, 30), (31, 50)):
        white.append(ridge((x0, -7.24, .20), (x1, -7.24, .20), .24, .13, x0, .5))
        white.append(ridge((x0, -6.75, 0), (x1, -6.75, 0), .28, .10, x0 + 1, .6))
    post, spots = parts(), [x for x in np.arange(-86, 46, 4.6) if abs(x) > 4.4]
    for x in spots:
        post["#6a5f68"].append(moved(lathe([(.24, 0), (.24, .06), (.17, .10), (.16, .55), (.25, .62), (.26, .74), (.20, .82), (.02, .84)], 18), Matrix.Translation((x, -7.24, .20))))
        white.append(moved(ball((0, 0, 0), (.25, .25, .13)), lambda p, x=x: Vector((x + p.x, -7.24 + p.y, 1.02 + max(p.z, -.03)))))
    for a, b in zip(spots, spots[1:]):
        if b - a < 5:
            pts = [(a + (b - a) * t, -7.24, .80 - .34 * (1 - (2 * t - 1) ** 2), .038 if i % 2 else .020, .030 if i % 2 else .020) for i, t in enumerate(np.linspace(.04, .96, 47))]
            post["#5a4a4a"].append(tube(pts, 140, 7))
    pour("harbour.bollards", post, .009, None, True)
    # Steps with side walls.
    st = parts()
    for i in range(10):
        st["#a49ca8"].append(cube((-3.9, 3.9), (-7 - (i + 1) * DROP / 10, -7 - i * DROP / 10 + .02), (-3, -.17 * (i + 1))))
        for k in range(3):                                                  # snow left in the corners and at the sides, a way trodden in the middle
            x = rnd.choice((-1, 1)) * rnd.uniform(1.9, 3.3)
            white.append(patch(x, -7 - (i + .52) * DROP / 10, rnd.uniform(.3, .75), .19, -.17 * (i + 1), 10 * i + k, .045))
    pour("harbour.steps", st, .014)
    side = [(-6.9, .22), (-7.3, .22), (-12.2, -1.45), (-12.5, -1.45), (-12.5, -3), (-6.9, -3)]
    pour("harbour.cheeks", {edge: [prism(side, x) for x in ((-4.25, -3.9), (3.9, 4.25))]}, .014, shadow=False)
    white += [ridge((x, -7.6, .14), (x, -12.1, -1.40), .19, .10, 3 + x, .5) for x in (-4.07, 4.07)]
    # Crates and barrels by the wall.
    wood = parts()
    for x, y, z, w in ((-24.5, -1.0, 0, .55), (-25.8, -.9, 0, .5), (-24.6, -.95, 1.1, .42), (13.0, -.95, 0, .55), (14.3, -.9, 0, .5), (-46, -1.0, 0, .55), (-6.6, -.9, 0, .5)):
        wood["#8a5e44"].append(cube((x - w, x + w), (y - w, y + w), (z, z + 2 * w)))
        wood["#a87550"] += [cube((x - w - .02, x + w + .02), (y - w - .03, y - w), q) for q in ((z + .02, z + .16), (z + 2 * w - .15, z + 2 * w - .01))] + [cube(q, (y - w - .03, y - w), (z + .16, z + 2 * w - .15)) for q in ((x - w - .02, x - w + .13), (x + w - .13, x + w + .02))]
        wood["#a87550"].append(prism([(x - w + .13, z + .16), (x - w + .30, z + .16), (x + w - .13, z + 2 * w - .15), (x + w - .30, z + 2 * w - .15)], (y - w - .025, y - w), "y"))
        if not (x == -24.5):
            white.append(moved(ball((0, 0, 0), (w * 1.02, w * 1.02, .14)), lambda p, c=(x, y, z + 2 * w): Vector((c[0] + p.x, c[1] + p.y, c[2] + max(p.z, -.02)))))
    pour("harbour.crates", wood, .011)
    drum = parts()
    for x, c in ((-17.0, "#a05040"), (-17.75, "#8a4a40"), (-39, "#4f6a80"), (-39.8, "#a05040"), (15.6, "#4f6a80")):
        drum[c].append(moved(lathe([(.30, 0), (.30, .30), (.32, .32), (.30, .34), (.30, .60), (.32, .62), (.30, .64), (.30, .92), (.27, .93)], 20), Matrix.Translation((x, -.75, 0))))
        white.append(moved(ball((0, 0, 0), (.29, .29, .12)), lambda p, x=x: Vector((x + p.x, -.75 + p.y, .92 + max(p.z, 0)))))
    pour("harbour.drums", drum, .010, None, True)
    snow("harbour.snow", white, .011)
    drifts = [patch(rnd.uniform(-90, 30), -rnd.uniform(1.8, 6.3), rnd.uniform(.5, 1.5), rnd.uniform(.12, .3), .001, i, .02) for i in range(46)]
    snow("harbour.drifts", drifts, 0, shadow=False)
    # Sheds farther along the road, some of their windows lit.
    shed, RIM = parts(), WALLS[look][3]
    for x0, x1, h, c in ((-84, -65, 7.0, WALLS[look][0]), (-106, -87, 8.5, WALLS[look][1]), (-130, -109, 6.5, WALLS[look][0])):
        shed[c] += [cube((x0, x1), (-.2, 14), (-.2, h))]
        shed[RIM].append(cube((x0 - .2, x1 + .2), (-.45, 14), (h, h + .25)))
        for i in range(4):
            a = x0 + 1.6 + i * (x1 - x0 - 2) / 4
            shed["*#ffc65c" if night and (i + round(x0)) % 3 else "#39405a"].append(cube((a, a + 2), (-.26, -.2), (3.6, 5.0)))
    pour("harbour.sheds", shed, .02, shadow=False)
    snow("harbour.shed_snow", [ridge((x0, -.2, h + .25), (x1, -.2, h + .25), .35, .3, x0, .9) for x0, x1, h in ((-84, -65, 7.0), (-106, -87, 8.5), (-130, -109, 6.5))], .012, shadow=False)


def shore_things(look):
    """Stones under snow, dry grass, seaweed on the sand: at the sides, the middle of the beach stays free."""
    rnd, rock, white, grass, green = random.Random(12), [], [], [], []
    for x, off, r in ((-7.5, 6.5, .55), (-8.6, 6.1, .32), (-12, 4.0, .45), (-17, 6.8, .7), (-23, 5.5, .5), (6.6, 6.8, .5), (7.5, 6.2, .3), (12.5, 5.5, .6), (17, 7.2, .8), (24, 6, .6), (-5.7, 3.4, .25), (31, 6.5, .9)):
        y = shore(x) + off
        z = ground(x, y)
        q = random.Random(x)
        lump = lambda k: moved(ball((0, 0, 0), (r, r * .8, r * .95)), lambda p: Vector((x, y, z)) + p * (1 + .13 * math.sin(p.x * 7 / r + x) * math.cos(p.y * 5 / r + k)))
        rock.append(lump(0))
        white.append(moved(ball((0, 0, 0), (r * .80, r * .64, r * .34)), lambda p: Vector((x, y, z + r * .68)) + p * (1 + .12 * math.sin(p.x * 6 / r + x))))
        white.append(patch(x + .2, y - .1, r * 1.7, r * 1.1, z, round(10 * x), .05))
        for _ in range(16 if r > .4 else 6):
            a, h = q.uniform(0, 6.3), q.uniform(.35, .75)
            gx, gy = x + r * 1.15 * math.cos(a), y + r * math.sin(a)
            lean = Vector((q.uniform(-.28, .28), q.uniform(-.2, .2), 0))
            gz = ground(gx, gy)
            grass.append(tube([(gx, gy, gz, .013, .010), (*(Vector((gx, gy, gz + h * .6)) + lean * .4), .010, .008), (*(Vector((gx, gy, gz + h)) + lean * 1.3), .003, .003)], 6, 5))
    for i in range(26):
        x = rnd.uniform(-28, 28)
        y = shore(x) + rnd.uniform(1.2, 3.8)
        green.append(patch(x, y, rnd.uniform(.12, .42), rnd.uniform(.05, .13), ground(x, y), i, .04))
    pour("harbour.rocks", {"#77707c": rock}, .012, None, True)
    snow("harbour.rock_snow", white, .010)
    pour("harbour.grass", {"#b58a5a": grass}, 0, None, True, False)
    pour("harbour.sand_weed", {"#5d682a": green}, .006, None, True, False)


def far_side(look, spots, land):
    """Cranes and low land on the horizon, flat and self-lit. spots: (azimuth, distance, scale, mirrored)."""
    dark = {"night": "#0c1636", "sunrise": "#9d6f9c", "news": "#352a5a"}[look]
    base = {"night": "#101d42", "sunrise": "#b9839f", "news": "#453262"}[look]
    bag, lamps, red, rnd = [], [], [], random.Random(7)
    for az, dist, k, s in spots:
        c, r = heading(az) * dist, heading(az + 90)                          # r: to the right as seen from here
        put = lambda pts: bag.append(([tuple(c + r * (x * s * k) + Vector((0, 0, WATER + z * k))) for x, z in pts], [tuple(range(len(pts)))]))
        beam = lambda a, b, w: put([(a[0] - w * (b[1] - a[1]) / math.dist(a, b), a[1] + w * (b[0] - a[0]) / math.dist(a, b)), (b[0] - w * (b[1] - a[1]) / math.dist(a, b), b[1] + w * (b[0] - a[0]) / math.dist(a, b)),
                                (b[0] + w * (b[1] - a[1]) / math.dist(a, b), b[1] - w * (b[0] - a[0]) / math.dist(a, b)), (a[0] + w * (b[1] - a[1]) / math.dist(a, b), a[1] - w * (b[0] - a[0]) / math.dist(a, b))])
        for a, b, w in (((-9, 0), (-7, 30), .9), ((9, 0), (7, 30), .9), ((-8, 14), (8, 14), .7), ((-8, 1), (8, 14), .4), ((-9, 30), (12, 30), 1.1), ((7, 30), (36, 54), .8), ((-3, 30), (-1, 48), .7), ((-1, 48), (22, 43), .35), ((-1, 48), (-9, 30), .4)):
            beam(a, b, w)
        red += [(c + r * (x * s * k) + Vector((0, 0, WATER + z * k)), .9 * k) for x, z in ((36, 55), (-1, 49))]
    for a0, a1, dist, h in land:
        n = 40
        rim = [heading(a0 + (a1 - a0) * i / n) * dist + Vector((0, 0, WATER + h * min(1, 5 * i / n, 5 - 5 * i / n) ** .5 * (.45 + .55 * abs(math.sin(i * .37 + a0)) * math.sin(math.pi * min(1, i / n * 1.02)) ** .5))) for i in range(n + 1)]
        low = [heading(a0 + (a1 - a0) * i / n) * dist + Vector((0, 0, WATER - 1)) for i in range(n, -1, -1)]
        o = kit.mesh("harbour.land", ([tuple(p) for p in rim + low], [(i, i + 1, 2 * n - i, 2 * n + 1 - i) for i in range(n)]), kit.flat("harbour.land", hexc(base), glow=True), False)
        o.visible_shadow = False
        if look != "sunrise":
            lamps += [(heading(rnd.uniform(a0, a1)) * (dist - 3) + Vector((0, 0, WATER + rnd.uniform(1, h * .5))), rnd.uniform(.5, 1.0) * dist / 420) for _ in range(int(abs(a1 - a0) * 2.4))]
    dots = lambda spots_: join([([tuple(p + p.cross(Vector((0, 0, 1))).normalized() * a * q + Vector((0, 0, b * q))) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)]) for p, q in spots_])
    things = [("harbour.cranes", join(bag), dark)] + ([("harbour.town", dots(lamps), "#ffc060")] if lamps else []) + ([("harbour.crane_lights", dots(red), "#ff4a3c")] if look != "sunrise" else [])
    for name, geo, c in things:
        kit.mesh(name, geo, kit.flat(name, hexc(c), glow=True), False).visible_shadow = False


# ---------- all together ----------

def lamp_sun(way, colour):
    o = kit.sun(way, 3)
    o.name, o.data.color = "harbour.sun", colour
    return o


def build(look="night", army=True):
    assert look in LOOK and kit.NIGHT == LOOK[look], f"start with kit.stage(night=harbour.LOOK[{look!r}])"
    old = set(bpy.data.objects)
    news = look == "news"
    out = dict(sky=heaven(look))
    way = heading(SKY[look][4][0])
    water = sea_paint(look, way, look == "sunrise")
    xs, ys = stretch(-75, 60, .75, 1300), [-y for y in stretch(0, 75, .75, 1250) if y > 7.4]
    if news:
        xs, ys = stretch(-80, 80, 4, 1300), stretch(-80, 80, 4, 1300)
        sea = grid("harbour.sea", xs, ys, lambda x, y: WATER, water, off=lambda x, y: -y if abs(x) < 38 else 40)
        bed = grid("harbour.bed", [-39, 39], [-130, -35, 0, 200], lambda x, y: ground(x, y, look), street.paint("#7b7488"))
        out.update(_news())
    else:
        sea = grid("harbour.sea", xs, ys[::-1], lambda x, y: WATER, water, off=lambda x, y: shore(x) - y)
        xs = np.arange(-62, 72, .4)
        sand = grid("harbour.beach", xs, [0, *np.arange(.04, 1.0001, .03)], lambda x, y: 0, beach_paint(), land=lambda x, y: 0)
        n, co, land = len(xs), [], []                                       # each column runs from the quay to 2.6 m past the water line
        for v in sand.data.vertices:
            x, t = v.co.x, v.co.y
            y = -7.3 + (min(shore(x), -7.3) - 2.6 + 7.3) * t
            s = y - shore(x)
            bump = .05 * math.sin(x * .9 + y * .5) * math.sin(y * 1.1 - x * .3) * kit.smoothstep((s - 3) / 3)
            co += [x, y, min(LOW, WATER + .058 * s) + bump]
            land.append(s)
        sand.data.vertices.foreach_set("co", co)
        sand.data.attributes["land"].data.foreach_set("value", land)
        kit.fix_normals(sand.data)
        sand.data.shade_smooth()
        if sand.data.polygons[0].normal.z < 0:
            sand.data.flip_normals()
        sand.visible_shadow = False
        bed = grid("harbour.bed", list(range(-140, 91, 3)), [-7.3, *[-12 - 1.5 * i for i in range(20)], *[-42 - 8 * i for i in range(20)]], lambda x, y: ground(x if abs(x) > 4 else 5, y, look), street.paint("#7b7488"))
        bed.hide_render = True
        quay(look)
        shore_things(look)
        out.update(warehouse(look))
        far_side(look, ((76, 520, 1.15, -1), (72, 560, 1.15, -1), (67.5, 540, 1.1, 1), (62, 600, 1.1, -1), (81, 640, 1.0, 1)), ((57, 84, 660, 9), (-88, -8, 800, 62)))
    bed["look"] = look
    sea.visible_shadow = bed.visible_shadow = False
    if news:
        out["sun"] = lamp_sun((.55, .45, -.60), (1, 0, 0))
        spots, rows = field((0, -34), 0.0, (-15, 16), (0, 78), (2.3, 2.7), lambda x, y: True)
        turn, first = 0.0, Vector((0, -34, ground(0, -34, look)))
    else:
        out["sun"] = lamp_sun((-.50, .52, -.72), (0, 0, 1)) if look == "night" else lamp_sun((-.74, -.30, -.62), (1, 0, 0))
        turn, first = TURN, Vector((8.0, shore(8.0) + 3.0, 0))
        first.z = ground(first.x, first.y)
        edge = .8 if look == "night" else -1.6
        spots, rows = field(first, turn, (-60, 61), (-18, 64), (2.3, 2.8), lambda x, y: -125 < x < 78 and -165 < y < shore(x) + edge and y < -12)
    if army:
        out["army"] = Army(spots, rows, turn, bed, look == "sunrise")
        out["army"].at(1, 0, 0 if look != "sunrise" else rows, look == "sunrise", .45 if look == "sunrise" else 0, 0 if news else .12 if look == "sunrise" else .40)
    out.update(first=first, turn=turn)
    for o in set(bpy.data.objects) - old:
        if not o.name.startswith("harbour."):
            o.name = "harbour." + o.name
    return out


def _news():
    """The harbour on television: ramp, quay, rail, people."""
    from heroes import children
    import motion
    bag, rnd = parts(), random.Random(3)
    bag["#8f8798"] += [cube((-140, -40), (-60, 200), (-5, 0))]
    bag["#a59dac"] += [cube((-40.6, -40), (-60, 200), (-5, .18)), cube((38.6, 39.6), (0, 200), (-5, .3))]
    bag["#7b7488"] += [cube((-39.9, -38.6), (0, 200), (-5, .1))]
    pour("harbour.quay", bag, .03, shadow=False)
    rail = [tube([(-41, -60, z, .035, .035), (-41, 150, z, .035, .035)], 3, 8) for z in (.55, 1.05)] + [tube([(-41, y, 0, .035, .035), (-41, y, 1.08, .035, .035)], 3, 8) for y in np.arange(-60, 150, 2.5)]
    pour("harbour.rail", {"#b9b3c4": rail}, .008, None, True, False)
    house = parts()
    for x0, x1, y0, y1, h in ((-90, -58, 20, 60, 11), (-100, -62, 70, 120, 15), (-95, -56, 130, 190, 10)):
        house["#6d5f86"].append(cube((x0, x1), (y0, y1), (0, h)))
        house["*#ffcf86"] += [cube((x1, x1 + .05), (y, y + 2.4), (z, z + 1.2)) for z in np.arange(2, h - 2, 3) for y in np.arange(y0 + 2, y1 - 3, 4) if rnd.random() < .75]
    pour("harbour.houses", house, .03, shadow=False)
    post = [tube([(-46, y, 0, .10, .10), (-46, y, 11, .07, .07)], 3, 8) for y in range(10, 190, 30)] + [cube((-47.2, -44.8), (y - .15, y + .15), (10.8, 11.3)) for y in range(10, 190, 30)]
    pour("harbour.floodlights", {"#4b3d66": post, "*#fff0c0": [cube((-47.1, -44.9), (y - .2, y - .15), (10.85, 11.25)) for y in range(10, 190, 30)]}, .012, shadow=False)
    snow("harbour.snow", [ridge((-40.3, y, .18), (-40.3, y + 11, .18), .26, .14, y, .6) for y in range(-60, 150, 12)] + [ridge((39.1, y, .3), (39.1, y + 11, .3), .4, .16, y, .7) for y in range(0, 180, 12)] + [patch(-48 + rnd.uniform(-5, 5), y, 2.5, 1.0, 0, y, .05) for y in range(-30, 120, 9)], .012, shadow=False)
    far_side("news", ((158, 420, 1.0, 1), (162, 460, 1.0, 1), (167, 520, .9, -1), (172, 640, .8, 1)), ((150, 176, 700, 30), (176, 206, 1000, 34), (206, 240, 1050, 22)))
    kinds = []
    for i, (skin, hair, top, second, legs, cut) in enumerate((("#f0a868", "#4a3020", "#7d5a48", "#c9a040", "#33333d", "messy"), ("#e8a070", "#2c2024", "#54648c", "#b04a42", "#2b2b33", "tail"), ("#d98e4e", "#7a4524", "#4b4d5c", "#c9a040", "#33333d", "tail"), ("#a86b3f", "#231f22", "#8c4a44", "#e8dcc8", "#3b3b46", "curly"))):
        old = set(bpy.data.objects)
        h = children._figure(f"harbour.watcher{i}", children.ADULT, skin, hair, top, second, legs, cut, "coat", adult=True)
        o = still(h, f"harbour.watcher{i}", .12, motion.idle(h, 1, i))
        for q in set(bpy.data.objects) - old - {o}:
            bpy.data.objects.remove(q)
        kinds.append(o)
    people = []
    for n in range(150):
        k = n % 3
        o = kinds[rnd.randrange(4)].copy()
        bpy.context.collection.objects.link(o)
        o.location, o.rotation_euler.z, o.visible_shadow = (-41.7 - k * .8 - rnd.random() * .3, -30 + n * .62 + rnd.uniform(-.2, .2), 0), math.pi / 2 + rnd.uniform(-.45, .2), False
        o.scale = (rnd.uniform(.94, 1.05),) * 3
        people.append(o)
    for o in kinds:
        bpy.data.objects.remove(o)
    return dict(people=people)
