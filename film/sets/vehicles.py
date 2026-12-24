"""The company truck without a driver and the yellow school bus (scene 6). Metres; both look to their own -Y, wheels stand on z 0.

    t, b = vehicles.truck(), vehicles.bus()          each a dict; "root" is the one empty that a scene moves and turns

Truck: 7.5 long, 2.4 wide, 3.4 high (mirrors 2.9). The cab is a real empty cab: open window frames, two seats, a steering wheel (dict "steering", turns on its own z).
Bus: 10.6 long, 2.4 wide, 3.0 high. Every side window is a real opening, 1.0 wide, from 0.66 to 1.24 above the floor (z 0.95): a child of 1.25 m standing at
b["windows"]["left" or "right"][i] (points on the floor, in the bus's own space, just inside the wall) looks out and can lean out
(at most 0.1 nearer to the wall, or the clothes come through it; bend spine and chest). left = +x, right = -x, where the door is.
Both dicts have "wheels" [empties], "radius". roll(vehicle, frame, metres) keys them for the distance travelled (forward is positive). On a slope tilt root on x.
Both are painted with kit.toon and so take the light of the street. Writing: GASTRODEFENSE on the truck, nothing on the bus."""
import math

import bpy
import kit
from kit import tube
from mathutils import Matrix, Vector
from sets.street import INKY, arch, cube, empty, lathe, moved, parts, pour, prism, wheel

BOLD = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def letters(name, text, width, colour, depth=.02, parent=None, ink=0, slant=.18, font=BOLD, shadow=False):
    """Upright writing as a thin solid, middle at the origin, readable from -Y. Returns the object."""
    from sets.street import paint
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.font, c.align_x, c.align_y, c.extrude, c.shear, c.resolution_u = text, bpy.data.fonts.load(font, check_existing=True), "CENTER", "CENTER", depth, slant, 4
    t = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    k, mx, my = width / (max(xs) - min(xs)), (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - mx) * k, -v.co.z, (v.co.y - my) * k)
    me.materials.clear()
    me.materials.append(paint(colour))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent, o.visible_shadow = parent, shadow
    if ink:
        kit.ink_outline(o, ink)
        bpy.data.objects[o.name + ".ink"].parent = parent
    return o


def ringed(r, thick, n=28):
    """A hoop lying flat, for the steering wheel."""
    return kit.rings([[((r + thick * math.cos(b)) * math.cos(a), (r + thick * math.cos(b)) * math.sin(a), thick * math.sin(b)) for b in (2 * math.pi * j / 8 for j in range(8))]
                      for a in (2 * math.pi * k / n for k in range(n + 1))])


def seat(x, y, z, w, colour, bag, back=.75):
    bag[colour] += [cube((x - w / 2, x + w / 2), (y - .24, y + .22), (z + .30, z + .44)), prism([(y + .16, z + .40), (y + .27, z + .40), (y + .36, z + .40 + back), (y + .25, z + .40 + back)], (x - w / 2, x + w / 2))]
    bag[INKY].append(cube((x - w / 2 + .08, x + w / 2 - .08), (y - .18, y + .18), (z, z + .30)))


def steering(name, at, tilt, parent, r=.21):
    hub = empty(name, at, parent=parent)
    hub.rotation_euler.x = tilt
    pour(name, {INKY: [ringed(r, .022), tube([(-r, 0, 0, .018, .014), (r, 0, 0, .018, .014)], 4, 6), tube([(0, 0, 0, .03, .03), (0, 0, -.40, .03, .03)], 4, 8, (1, 0, 0))]}, .006, hub, True)
    return hub


def roll(vehicle, frame, metres):
    for w in vehicle["wheels"]:
        w.rotation_euler.x = metres / vehicle["radius"]
        w.keyframe_insert("rotation_euler", frame=frame)


def truck(name="vehicles.truck"):
    root, bag, R = empty(name), parts(), .46
    white, dark, grey, orange = "#f3efe9", "#3a3c48", "#9ea3b0", "#ee6420"
    C, F, B = 1.08, -2.62, 2.35                                      # half width of the cab, front and rear axle
    # Cab: lower body with wheel arches, short sloping nose, posts, roof, back wall; all windows are open.
    bag[white] += [prism([(-1.42, .62)] + arch(F, .60, .62, R)[::-1] + [(-3.50, .62), (-3.56, 1.05), (-3.44, 1.38), (-2.98, 1.62), (-1.42, 1.62)], (-C, C)),
                   prism([(-2.52, 2.50), (-2.62, 2.58), (-2.40, 2.72), (-1.42, 2.76), (-1.42, 2.50)], (-C + .02, C - .02)),
                   cube((-C + .02, C - .02), (-1.50, -1.42), (1.62, 2.50))]
    for s in (-1, 1):
        x = tuple(sorted((s * (C - .10), s * (C - .02))))
        bag[white] += [prism([(-2.98, 1.62), (-2.86, 1.62), (-2.46, 2.50), (-2.58, 2.50)], x), cube(x, (-1.66, -1.50), (1.62, 2.50))]
        bag[dark] += [cube(tuple(sorted((s * (C - .07), s * (C - .03)))), (-2.86, -1.66), (1.60, 1.66)), cube(tuple(sorted((s * C, s * (C + .03)))), (-1.80, -1.58), (1.42, 1.47)),
                      cube(tuple(sorted((s * (C + .10), s * (C + .30)))), (-2.98, -2.90), (1.66, 2.16)), cube(tuple(sorted((s * (C - .02), s * (C + .14)))), (-2.96, -2.92), (1.74, 1.78)),
                      cube(tuple(sorted((s * (C - .02), s * (C + .14)))), (-2.96, -2.92), (2.04, 2.08)),
                      cube(tuple(sorted((s * .55, s * C))), (-1.95, -1.50), (.40, .47))]
        bag["#7d828f"].append(cube(tuple(sorted((s * C, s * (C + .012)))), (-1.56, -1.54), (.70, 1.60)))         # joint of the door
        bag["*#ffe9a0"].append(cube(tuple(sorted((s * .66, s * 1.0))), (-3.60, -3.50), (.84, 1.06)))
        bag["*#ff9a35"].append(cube(tuple(sorted((s * (C - .04), s * (C + .025)))), (-3.44, -3.30), (.90, 1.02)))
    bag[dark] += [cube((-.58, .58), (-3.60, -3.50), (.80, 1.20)), cube((-1.0, 1.0), (-1.95, -1.50), (.47, .62)), cube((-.95, .95), (-3.0, -2.84), (1.60, 1.67))]
    bag[grey] += [cube((-.52, .52), (-3.62, -3.60), (z, z + .045)) for z in (.86, .95, 1.04, 1.13)] + [cube((-1.12, 1.12), (-3.74, -3.56), (.46, .70))]
    bag["*#ffb545"] += [cube((x - .08, x + .08), (-2.50, -2.40), (2.68, 2.755)) for x in (-.7, 0, .7)]
    bag["#6f7484"].append(cube((-C + .12, C - .12), (-1.52, -1.50), (1.62, 2.48)))                                # inside of the cab
    for x in (.50, -.50):
        seat(x, -1.86, 1.16, .52, "#34405f", bag, .72)
    bag[dark].append(prism([(-2.95, 1.63), (-2.42, 1.63), (-2.42, 1.66), (-2.75, 1.80), (-2.95, 1.80)], (-C + .12, C - .12)))
    # Frame and cargo box.
    L0, L1, W, Z0, Z1 = -1.30, 3.72, 1.20, .98, 3.40
    bag[dark] += [cube((-.45, .45), (-1.5, 3.6), (.55, .80)), cube((-1.1, 1.1), (3.55, 3.70), (.42, .56)), cube((-W + .1, W - .1), (L0 + .05, L1 - .05), (.80, .98))]
    bag[white].append(cube((-W, W), (L0, L1), (Z0, Z1)))
    for s in (-1, 1):
        bag[grey] += [cube(tuple(sorted((s * (W - .04), s * (W + .03)))), (L0 - .02, L1 + .02), z) for z in ((Z0 - .02, Z0 + .10), (Z1 - .10, Z1 + .02))]
        bag[grey] += [cube(tuple(sorted((s * (W - .07), s * (W + .03)))), y, (Z0 + .10, Z1 - .10)) for y in ((L0 - .02, L0 + .07), (L1 - .07, L1 + .02))]
        bag["*#ff9a35"].append(cube(tuple(sorted((s * (W - .30), s * (W - .12)))), (L0 - .05, L0 - .01), (Z1 - .22, Z1 - .13)))
        bag["#c8372f"].append(cube(tuple(sorted((s * (W - .30), s * (W - .08)))), (L1 + .02, L1 + .05), (Z0 + .14, Z0 + .32)))
        bag[orange].append(cube(tuple(sorted((s * W, s * (W + .025)))), (L0 + .28, L1 - .28), (1.72, 2.80)))
        bag[dark].append(prism([(1.35, .98), (1.35, .72), (1.42, .72), (1.42, .98)], tuple(sorted((s * .70, s * W)))))
        o = letters(name, "GASTRODEFENSE", 4.05, "#fff3df", .012, root)
        o.matrix_basis = Matrix.Translation((s * (W + .037), (L0 + L1) / 2, 2.26)) @ Matrix.Rotation(s * math.pi / 2, 4, "Z") @ Matrix.Scale(1.45, 4, (0, 0, 1))
    bag["#c9c6c4"] += [cube((x - .02, x + .02), (L1, L1 + .02), (Z0 + .1, Z1 - .1)) for x in (0,)] + [cube((x - .02, x + .02), (L1 + .02, L1 + .05), (Z0 + .1, Z1 - .1)) for x in (-.3, .3)]
    pour(name, bag, .014, root)
    wheels = [wheel(name + ".wheel", R, w, (s * x, y, R), root) for y, x, w in ((F, .94, .26), (B, .90, .46)) for s in (-1, 1)]
    return dict(root=root, wheels=wheels, radius=R, steering=steering(name, (.50, -2.30, 1.92), math.radians(28), root))


def bus(name="vehicles.bus"):
    root, bag, R = empty(name), parts(), .50
    yellow, dark, W = "#f7b51c", "#2c2d36", 1.20
    F, B, FLOOR, SILL, TOP = -3.95, 2.75, .95, 1.60, 2.20
    y0, y1 = -3.05, 5.10
    # Nose.
    bag[yellow] += [prism([(y0, .60)] + arch(F, .64, .60, R)[::-1] + [(-5.12, .60), (-5.20, 1.05), (-5.10, 1.36), (-4.7, 1.52), (y0, 1.62)], (-.98, .98)),
                    *[prism([(-3.24, .60)] + [(F + .66 * math.cos(t), R + .66 * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))] + [(F - .80, .60), (F - .74, 1.02), (F - .42, 1.32), (F + .42, 1.32), (-3.24, 1.10)], tuple(sorted((s * .98, s * 1.14)))) for s in (-1, 1)]]
    bag[dark] += [cube((-.56, .56), (-5.24, -5.14), (.78, 1.26)), cube((-1.12, 1.12), (-5.40, -5.20), (.44, .70)), cube((-1.14, 1.14), (y1, y1 + .16), (.50, .76))]
    bag["#b9bcc6"] += [cube((-.50, .50), (-5.265, -5.24), (z, z + .05)) for z in (.84, .94, 1.04, 1.14)]
    for s in (-1, 1):
        bag["*#fff0b0"].append(cube(tuple(sorted((s * .64, s * .92))), (-5.24, -5.14), (.90, 1.14)))
        bag["*#ff9a35"].append(cube(tuple(sorted((s * .68, s * .90))), (-5.21, -5.10), (1.20, 1.28)))
    # Sides: wall below, posts, wall above. Seven bays; on the right the first one is the door.
    bays, post = 7, .13
    step = (y1 - .12 - (y0 + .34)) / bays
    mids = [y0 + .34 + step * (i + .5) for i in range(bays)]
    spots = dict(left=[], right=[])
    for s, side in ((1, "left"), (-1, "right")):
        x = tuple(sorted((s * (W - .07), s * W)))
        low = [(y0, .60), (y0, SILL)] + [(y1, SILL), (y1, .60)] + arch(B, .66, .60, R)[::-1]
        first = 0
        if side == "right":                                          # leave the doorway free
            a, b = mids[0] - .46, mids[0] + .46
            low = [(b, .60), (b, SILL), (y1, SILL), (y1, .60)] + arch(B, .66, .60, R)[::-1]
            bag[yellow] += [cube(x, (y0, a), (.60, SILL))]
            for d0, d1 in ((a, mids[0] - .01), (mids[0] + .01, b)):
                bag[dark] += [cube(x, (d0, d0 + .07), (.52, TOP)), cube(x, (d1 - .07, d1), (.52, TOP)), cube(x, (d0 + .07, d1 - .07), (.52, .62)), cube(x, (d0 + .07, d1 - .07), (TOP - .08, TOP)), cube(x, (d0 + .07, d1 - .07), (1.28, 1.36))]
                bag["#8fb4d6"].append(cube(tuple(sorted((s * (W - .05), s * (W - .03)))), (d0 + .07, d1 - .07), (.62, TOP - .08)))
            first = 1
        bag[yellow] += [prism(low, x), cube(x, (y0, y1), (TOP, 2.52))]
        edges_ = [y0 + .10] + [y0 + .34 + step * i for i in range(1, bays)] + [y1 - .10]
        for i, y in enumerate(edges_):
            bag[yellow].append(cube(x, (y - (post / 2 if 0 < i < bays else .10), y + (post / 2 if 0 < i < bays else .10)), (SILL, TOP)))
        for i, y in enumerate(mids):
            if i < first:
                continue
            a, b = y - step / 2 + post / 2, y + step / 2 - post / 2
            if i == 0:
                a = y0 + .20
            if i == bays - 1:
                b = y1 - .20
            f = tuple(sorted((s * (W - .06), s * (W + .012))))       # black frame, pane pushed up
            bag[dark] += [cube(f, (a, a + .04), (SILL, TOP)), cube(f, (b - .04, b), (SILL, TOP)), cube(f, (a + .04, b - .04), (SILL - .01, SILL + .035)), cube(f, (a + .04, b - .04), (TOP - .035, TOP + .01))]
            spots[side].append(Vector((s * (W - .28), y, FLOOR)))
        for z in (.82, 1.20, 1.46):
            r0 = y0 if side == "left" else mids[0] + .47
            cut = [(r0, y1)] if z > 1.17 else [(r0, B - .68), (B + .68, y1)]
            bag[dark] += [cube(tuple(sorted((s * (W - .01), s * (W + .03)))), c, (z, z + .06)) for c in cut]
        bag[dark] += [cube(tuple(sorted((s * (W + .10), s * (W + .32)))), (-3.62, -3.54), (1.62, 2.06)), tube([(s * (W - .1), y0 + .05, 2.38, .022, .022), (s * (W + .2), -3.52, 2.30, .022, .022), (s * (W + .2), -3.55, 2.04, .022, .022)], 8, 8)]
    # Front wall with the open windscreen, back wall, roof, floor.
    slope = lambda z: y0 - .16 + (z - 1.55) * .16
    face = lambda pts: moved(prism(pts, (0, .07), "y"), lambda p: Vector((p.x, p.y + slope(p.z), p.z)))
    bag[yellow] += [face([(-W, .60), (W, .60), (W, 1.60), (-W, 1.60)]), face([(-W, 1.60), (-W + .11, 1.60), (-W + .11, 2.30), (-W, 2.30)]), face([(W - .11, 1.60), (W, 1.60), (W, 2.30), (W - .11, 2.30)]), face([(-W, 2.30), (W, 2.30), (W, 2.52), (-W, 2.52)]),
                    cube((-W, W), (y1 - .07, y1), (.60, 1.60)), cube((-W, W), (y1 - .07, y1), (2.20, 2.52)), cube((-W, -.86), (y1 - .07, y1), (1.60, 2.20)), cube((.86, W), (y1 - .07, y1), (1.60, 2.20))]
    bag[dark] += [face([(-.03, 1.60), (.03, 1.60), (.03, 2.30), (-.03, 2.30)]), cube((-.86, .86), (y1 - .05, y1 + .01), (1.60, 1.64)), cube((-.86, .86), (y1 - .05, y1 + .01), (2.16, 2.20))]
    dome = [(1.24 * math.cos(t), 2.50 + .52 * math.sin(t) ** .8) for t in (math.pi * k / 14 for k in range(15))]
    pour(name, {yellow: [prism([(1.24, 2.44)] + dome + [(-1.24, 2.44)], (y0 - .22, y1 + .04), "y")]}, .009, root, True)
    for x, c in ((-.92, "#d8402c"), (-.62, "*#ff9a35"), (.62, "*#ff9a35"), (.92, "#d8402c")):
        bag[c] += [moved(lathe([(.095, 0), (.095, .07)], 16), Matrix.Translation((x, y, 2.63)) @ Matrix.Rotation(-math.pi / 2 if y < 0 else math.pi / 2, 4, "X").inverted()) for y in (y0 - .22, y1 + .04)]
    bag["#5e6272"] += [cube((-W + .07, W - .07), (y0 - .1, y1 - .08), (FLOOR - .06, FLOOR))]
    bag[dark] += [cube((-.5, .5), (y0, y1 - .1), (.45, .62)), cube((-W + .1, W - .1), (y0 - .12, y0 + .16), (1.42, 1.60))]
    pour(name, bag, .014, root)
    inside = parts()
    for y in mids[1:]:
        for x in (-.72, .72):
            seat(x, y + .36, FLOOR, .74, "#3f6f58", inside, .48)
    seat(.62, y0 + .74, FLOOR, .56, "#34405f", inside, .74)
    pour(name, inside, .010, root)
    wheels = [wheel(name + ".wheel", R, .28, (s * x, y, R), root, "#8d919e") for y, x in ((F, .98), (B, 1.03)) for s in (-1, 1)]
    return dict(root=root, wheels=wheels, radius=R, windows=spots, steering=steering(name, (.62, y0 + .24, 1.78), math.radians(38), root))


def build():
    """Both at once, side by side."""
    t, b = truck(), bus()
    b["root"].location.x = 4
    return dict(truck=t, bus=b)
