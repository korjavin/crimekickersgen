"""The closed café, evening, inside (scenes 7, 8, 9a). Metres; the usual camera stands at -Y and looks to +Y, where window, door and street are.

Room: x -4.3 to 3.6, y -5.0 to 2.7, ceiling 3.1. Round table at (0, .4), lamp over it (rim 1.92 high). Free floor: x -2.3 to 2.3, y -3.6 to 2.4 apart from the table;
with wrecked=True all tables and chairs lie about (08b, 08d, 09a) and x -1.9 to 2.4, y -1.3 to 2.4 is free.
Door: a leaf of 1.0 and one of .6, together 1.6 wide and 2.4 high, for the robot: he waits outside at (1.95, 3.45) and comes in along x 1.95.
Primm leaves through the bare wall between shelf and door: walk along x .60 to y 2.7 (the wall is .25 thick; the street behind it is another place).
Cameras: anywhere, best towards +Y. The usual one: eye (.1, -2.35, 1.3), lens 36, level.

Light: kit.stage(bg="#14265c", night=cafe.NIGHT), then build(), heroes, sun = kit.sun(cafe.SUN, 3) (another way per shot if needed), rtv02.crisp(robot, sun),
Primm's coat, and last cafe.only_people(sun, ...): the sun then shapes people and things brought along, while the room is lit by its own lamp, which throws everybody's shadow.

build(wrecked=False) returns objects to move, or to switch with show(object, on, frame):
  table, chairs [4 round it: Marcel, Windman, Pho-boman, Primm; the sitter faces the chair's own -Y], bowls [4], tray, stacks [small tables with two chairs on top], lamp (hangs from the ceiling, may swing)
  doors [leaf, side leaf] (hinges: open inward with rotation z -1.9 and 1.9), amber [light of the robot on the floor, in the panes] (hidden), plus
  mess (wrecked only: broken bowls and soup), waiting: where the robot stands, way_out: Primm's point on the wall."""
import math
import random
from pathlib import Path

import bpy
import kit
from kit import ball, box, tube
from mathutils import Matrix, Vector
from sets.home import bowl, chair, facing, group, inked, patches, plain, plant, show, solid, tone  # noqa: F401  (show is for scenes)

PICS = Path(__file__).parent / "cafe"
NIGHT = ((1.04, .88, .72), (.42, .26, .30), (.42, .26, .30))                   # lit, moon (none here: the same as shade), shade
SUN = (.45, .70, -.60)
X0, X1, Y0, Y1, H = -4.3, 3.6, -5.0, 2.7, 3.1


def only_people(*suns):
    """Keep these suns off the room. Call last: heroes make their own light links before."""
    for s in suns:
        c = s.light_linking.receiver_collection
        if not c:
            c = s.light_linking.receiver_collection = bpy.data.collections.new(f"{s.name}.receiver")
        room = bpy.data.collections["cafe.room"]
        if room.name not in c.children:
            c.children.link(room)
            next(l for l, k in zip(c.collection_children, c.children) if k == room).light_linking.link_state = "EXCLUDE"


def build(wrecked=False):
    assert kit.NIGHT, "kit.stage(night=cafe.NIGHT) comes first"
    old, out, by_night = set(bpy.data.objects), {}, kit.NIGHT
    kit.NIGHT = None                                                            # the room has its own two tones, people get those of NIGHT
    T = lambda n, c, d: tone("cafe." + n, c, d)
    F = lambda n, c, glow=False: plain("cafe." + n, c, glow)
    wall, dado, floor_ = T("wall", "#7d4f4c", "#553745"), T("dado", "#6d3f36", "#4a2c36"), T("floor", "#96604c", "#5a3a44")
    wood, table_wood, frame, dark = T("wood", "#b0602c", "#6e3a2c"), T("table", "#d9832f", "#8a4a28"), T("frame", "#6e3824", "#4c2826"), T("dark", "#3d2b30", "#2a1d26")
    white, blue, brass, leaf = T("white", "#f8ecd6", "#b99a8e"), T("blue", "#3f5cae", "#33427e"), T("brass", "#cf8a34", "#7d4a26"), T("leaf", "#5f8238", "#35502f")
    soup, red, ink = T("soup", "#e08a2c", "#a05a24"), T("red", "#cc3a28", "#84262a"), F("ink", "#120c12")
    line = lambda a, b, w, n: facing([[tuple(Vector(p) + Vector(w) * s) for p, s in ((a, -1), (b, -1), (b, 1), (a, 1))]], n)[0]
    span = lambda a, b, step: [a + step * k for k in range(1, math.ceil((b - a) / step - .01))]

    # Shell.
    A, B, WT, WB = -3.6, -1.0, 2.6, .80                                         # window
    DX0, DX1, DH = 1.15, 2.75, 2.4                                              # doorway
    box("floor", (X0, X1), (Y0, Y1 + .25), (-.2, 0), floor_, 0)
    patches("floor lines", [line((x, Y0, .006), (x, Y1, .006), (.006, 0, 0), (0, 0, 1)) for x in span(X0, X1, .4)] + [line((X0, y, .006), (X1, y, .006), (0, .006, 0), (0, 0, 1)) for y in span(Y0, Y1, .4)], F("floor line", "#4c3039"))
    box("ceiling", (X0, X1), (Y0, Y1), (H, H + .2), T("ceiling", "#5a3c44", "#4a313c"), 0)
    for x, z in (((X0, A), (0, H)), ((A, B), (0, WB - .04)), ((A, B), (WT, H)), ((B, DX0), (0, H)), ((DX0, DX1), (DH, H)), ((DX1, X1), (0, H))):
        box("back wall", x, (Y1, Y1 + .25), z, wall, 0)
    box("front wall", (X0, X1), (Y0 - .2, Y0), (0, H), wall, 0)
    box("side wall", (X0 - .2, X0), (Y0, Y1), (0, H), wall, 0)
    box("side wall", (X1, X1 + .2), (Y0, Y1), (0, H), wall, 0)
    D, grooves = .78, []
    for a, b in ((X0, DX0 - .12), (DX1 + .12, X1)):
        box("dado", (a, b), (Y1 - .02, Y1), (0, D), dado, 0)
        box("rail", (a, b), (Y1 - .04, Y1), (D, D + .04), frame, .008)
        box("skirting", (a, b), (Y1 - .035, Y1), (0, .12), frame, .008)
        grooves += [line((x, Y1 - .026, .12), (x, Y1 - .026, D), (.005, 0, 0), (0, -1, 0)) for x in span(a, b, .18)]
    for x, n in ((X0, 1), (X1, -1)):
        at = lambda d: tuple(sorted((x, x + n * d)))
        box("dado", at(.02), (Y0, Y1), (0, D), dado, 0)
        box("rail", at(.04), (Y0, Y1), (D, D + .04), frame, .008)
        box("skirting", at(.035), (Y0, Y1), (0, .12), frame, .008)
        grooves += [line((x + n * .026, y, .12), (x + n * .026, y, D), (0, .005, 0), (n, 0, 0)) for y in span(Y0, Y1, .18)]
    patches("grooves", grooves, F("groove", "#3c232b"))
    for x in (X0, X1):
        box("corner", (x - .006, x + .006), (Y1 - .006, Y1 + .006), (D, H), ink, 0)

    # Window, and the street behind window and door.
    box("sill", (A - .1, B + .1), (Y1 - .10, Y1 + .16), (WB - .04, WB), frame)
    for x, z in (((A - .1, A), (WB, WT + .1)), ((B, B + .1), (WB, WT + .1)), ((A, B), (WT, WT + .1))):
        box("casing", x, (Y1 - .04, Y1), z, frame)
    for k in range(4):
        x = A + (B - A) * k / 3
        box("post", (max(A, x - .045), min(B, x + .045)), (Y1 + .05, Y1 + .13), (WB, WT), frame, .009)
    for z, t in ((WB + .04, .04), (WT - .04, .04), (WT - .52, .04)):
        for k in range(3):
            a = A + (B - A) * k / 3 + .045
            box("beam", (a, a + (B - A) / 3 - .09), (Y1 + .055, Y1 + .125), (z - t, z + t), frame, .009)
    for k in range(3):
        a = A + (B - A) * (k + .5) / 3
        box("bar", (a - .016, a + .016), (Y1 + .075, Y1 + .105), (WB + .08, WT - .56), frame, .007)
        box("bar", (a - (B - A) / 6 + .045, a + (B - A) / 6 - .045), (Y1 + .073, Y1 + .107), (1.46, 1.492), frame, .007)
    box("street", (-8, 8), (Y1 + .25, 6.6), (-.2, -.004), T("street", "#1b2a5c", "#16224c"), 0)
    kit.picture("view", (-7, 7), (-.5, 5.5), 6.5, PICS / "street.png")

    # Door: a leaf and a narrow side leaf.
    for x, z in (((DX0 - .12, DX0), (0, DH + .12)), ((DX1, DX1 + .12), (0, DH + .12)), ((DX0, DX1), (DH, DH + .12))):
        box("door frame", x, (Y1 - .05, Y1 + .02), z, frame)
    amber = []

    def leaf_(w, s):
        """Hinge at the origin, the leaf reaches to s * w."""
        def make():
            X = lambda a, b: tuple(sorted((s * a, s * b)))
            glazed = w > .8
            low, top = (1.42, DH - .22) if glazed else (DH - .02, DH - .02)
            for x, z in ((X(.0, w), (.015, low)), *(((X(.0, .17), (low, top)), (X(w - .17, w), (low, top)), (X(.0, w), (top, DH - .015))) if glazed else ())):
                box("door", x, (.0, .05), z, wood, 0)
            box("door edge", X(.0, w), (.004, .046), (.012, DH - .012), F("no", "#000000"), .012)
            patches("planks", [line((s * x, -.006, .22), (s * x, -.006, low - .02), (.005, 0, 0), (0, -1, 0)) for x in span(.0, w, .165)], F("plank", "#43222a"))
            for z in ((.09, .20), (low - .02, low + .02) if glazed else (1.40, 1.50)):
                box("door rail", X(.012, w - .012), (-.018, -.003), z, wood, .009)
            if glazed:
                gx = X(.17, w - .17)
                c = (gx[0] + gx[1]) / 2
                kit.mesh("pane", ([(gx[0], .032, low), (gx[1], .032, low), (gx[1], .032, top), (gx[0], .032, top)], [(0, 1, 2, 3)]), F("pane", "#1c3068", True), False)
                amber.append(kit.mesh("pane amber", ([(gx[0], .026, low), (gx[1], .026, low), (gx[1], .026, top), (gx[0], .026, top)], [(0, 1, 2, 3)]), F("amber", "#f2a332", True), False))
                box("bar", (c - .014, c + .014), (.004, .022), (low, top), wood, .007)
                for k in (1, 2):
                    z = low + (top - low) * k / 3
                    box("bar", gx, (.006, .020), (z - .014, z + .014), wood, .007)
            inked("door knob", ball((s * (w - .08), -.05, 1.05), (.028, .035, .028)), brass, .005)
            box("lock", X(w - .11, w - .05), (-.012, -.002), (.92, 1.16), brass, .006)
        return make
    out["doors"] = [group("door", leaf_(.995, 1), (DX0, Y1 + .01, 0)), group("door", leaf_(.595, -1), (DX1, Y1 + .01, 0))]
    for o in [o for o in bpy.data.objects if o.name.startswith("door edge")]:   # only its ink is wanted
        if ".edges" not in o.name:
            o.hide_render = True

    def glow():
        """What the panes throw on the floor."""
        polys = []
        for i in range(2):
            for k in range(3):
                x0, y0 = 1.34 + i * .335, 1.95 - k * .42
                polys.append([(x0 - .10 * (2 - y0), y0, .011), (x0 + .30 - .10 * (2 - y0), y0, .011), (x0 + .30 - .10 * (2.38 - y0), y0 - .38, .011), (x0 - .10 * (2.38 - y0), y0 - .38, .011)])
        patches("amber floor", facing(polys, (0, 0, 1)), F("amber floor", "#d88a3c", True))
    out["amber"] = [group("amber", glow), *amber]

    # Shelf with mugs and a plant.
    mug = T("mug", "#c99a7c", "#7d5650")
    for z in (1.86, 1.50):
        box("shelf", (-.62, .08), (Y1 - .22, Y1), (z, z + .035), frame)
        for k in range(4):
            x = -.30 + k * .11 if z > 1.6 else -.46 + k * .14
            inked("mug", solid([(z + .035, .036), (z + .115, .040), (z + .115, .032), (z + .11, .032)], 20, (x, Y1 - .11)), mug, .004)
            inked("mug ear", tube([(x + .036, Y1 - .11, z + .10, .006, .006), (x + .062, Y1 - .11, z + .08, .006, .006), (x + .036, Y1 - .11, z + .055, .006, .006)], 10, 8, (0, 1, 0)), mug, .003)
    group("plant", lambda: plant(leaf, T("clay", "#a5502f", "#63322c"), dark, [(-2.7, .16, .50), (-2.0, .15, .36), (-1.3, .15, .58), (3.5, .16, .30), (-.6, .14, .22)], 7, .055), (-.50, Y1 - .13, 1.895))

    # Lamp over the table.
    def lamp():
        kit.mesh("lamp cord", tube([(0, 0, 0, .010, .010), (0, 0, -.90, .010, .010)], 4, 8), ink)
        inked("lamp shade", solid([(-1.18, .245), (-1.165, .245), (-1.09, .20), (-1.03, .11), (-.99, .05), (-.90, .04), (-.89, .02)], 48), T("shade", "#8a4a28", "#8a4a28"), .008)
        kit.mesh("lamp glow", solid([(-1.186, .232), (-1.182, .232)], 48), F("glow", "#ffc650", True))
        kit.mesh("bulb", ball((0, 0, -1.19), (.075, .075, .06)), F("bulb", "#fff3c4", True))
    out["lamp"] = group("lamp", lamp, (0, .4, H))
    l = bpy.data.lights.new("cafe.light", "SPOT")
    l.energy, l.spot_size, l.spot_blend, l.shadow_soft_size, l.shadow_filter_radius = 9000, math.radians(146), 0, 0, 0
    bpy.context.scene.eevee.shadow_step_count = 16                              # with the default 6 long shadows of a near lamp end in grain
    light = bpy.data.objects.new("light", l)
    bpy.context.collection.objects.link(light)
    light.parent, light.location = out["lamp"], (0, 0, -1.26)

    # Tables and chairs.
    def small():
        inked("small table", solid([(.715, .36), (.75, .36)], 40), table_wood, .007)
        inked("small foot", solid([(0, .20), (.02, .20), (.04, .035), (.715, .035)], 28), dark, .006)

    def big():
        inked("table", solid([(.70, .60), (.715, .66), (.76, .66)], 72), table_wood, .008)
        inked("table foot", solid([(0, .30), (.025, .30), (.07, .07), (.62, .06), (.70, .16)], 32), wood, .007)
    out["table"] = group("table", big, (0, .4, 0))
    seats = [(-.93, .28, 74), (-.46, 1.24, 14), (.46, 1.24, -14), (.93, .28, -74)]
    out["chairs"] = [chair("chair", wood) for _ in seats]
    for c, (x, y, a) in zip(out["chairs"], seats):
        c.location, c.rotation_euler.z = (x, y, 0), math.radians(a) if y > 1 else math.radians(a - 180 if x < 0 else a + 180) + math.pi

    def dish():
        bowl(white, blue, soup, .085, .078)
        inked("herb", ball((.02, .01, .067), (.018, .014, .008)), leaf, .003)
        inked("egg", tube([(-.025, -.02, .062, .02, .02), (-.025, -.02, .068, .02, .02)], 4, 16), white, .003)
    spots = [(-.42, -.10), (-.20, .32), (.20, .32), (.42, -.10)]
    out["bowls"] = [group("bowl", dish, (*p, .762), 0, out["table"]) for p in spots]

    def tray():
        inked("tray", solid([(0, .10), (.018, .105)], 32), wood, .004)
        for x, c, cap in ((-.055, "white", white), (0, "sauce", red), (.055, "chili", brass)):
            m = {"white": white, "sauce": dark, "chili": red}[c]
            inked(c, solid([(.018, .024), (.085, .024), (.10, .015), (.105, .015)] if c == "sauce" else [(.018, .024), (.085, .024)], 20, (x, 0)), m, .004)
            z = .105 if c == "sauce" else .085
            inked("cap", solid([(z, .018 if c == "sauce" else .025), (z + .022, .017 if c == "sauce" else .024)], 20, (x, 0)), cap, .004)
    out["tray"] = group("tray", tray, (.08, -.36, .762), .15, out["table"])
    out["stacks"], quiet = [], set()
    for x, y, a in ((-2.55, 1.75, .3), (-1.35, 2.05, 1.2), (3.05, 1.55, 1.9), (-3.4, -.2, .8), (2.95, -1.0, .4), (-3.2, -2.6, 1.7), (2.8, -3.2, 1.0)):
        base = group("stack", small, (x, y, 0), a)
        for s in (0, math.pi):
            c = chair("chair up", wood)
            c.parent = base
            c.location = (-math.sin(s) * .235, math.cos(s) * .235, .756 + .468)
            c.rotation_euler = (math.pi, 0, s + math.pi)
        out["stacks"].append(base)
        quiet |= set(base.children_recursive)

    if wrecked:
        def lay(o, x, y, z, turn, tilt, spin=0.0):
            """Tip a thing over: tilt round x, spin round its own axis, then turn on the floor."""
            o.parent = None
            o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(spin, 4, "Z")
        low = math.radians(-100)
        lay(out["table"], -2.75, -.35, .69, .9, math.radians(-65))
        for c, p in zip(out["chairs"], ((-1.95, -1.55, .21, .4, low, 0), (1.35, 1.75, .21, 2.2, low, 0), (2.25, -1.35, .21, -.7, low, 0), (-.4, 2.15, .21, 1.3, low, 0))):
            lay(c, *p)
        for b, (x, y, t) in zip(out["bowls"], ((-.75, -1.0, 1.9), (.05, -1.25, 2.4), (.95, .9, 1.7), (1.5, -.6, 3.1))):
            lay(b, x, y, .085 if t < 3 else .08, x * 3, t)
        lay(out["tray"], .55, -1.15, .012, .4, 0)
        for i, (x, y, t) in ((2, (2.75, .25, 1.1)), (4, (1.75, -1.75, -.6))):
            base = out["stacks"][i]
            kids = [c for c in base.children if c.type == "EMPTY"]
            lay(base, x, y, .37, t, math.radians(-88))
            for k, c in enumerate(kids):
                lay(c, x + (-.75, .35)[k] * (1 if i == 4 else .4), y + (.15, .75)[k], .21, t + 1.4 * k + 1, low)
                out["chairs"].append(c)
        rnd = random.Random(4)

        def mess():
            for x, y, r in ((-.85, -1.08, .20), (.0, -1.38, .26), (.98, .80, .16), (1.42, -.66, .15)):
                edge = [(x + r * (1 + .25 * math.sin(3 * a + x * 9) + .12 * math.sin(5 * a)) * math.cos(a), y + r * .7 * (1 + .2 * math.sin(2 * a + 1)) * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(40))]
                for grow, z, m in ((1.05, .010, ink), (1, .014, soup)):
                    patches("puddle", facing([[(x + (p - x) * grow, y + (q - y) * grow, z) for p, q in edge]], (0, 0, 1)), m)
            for k in range(12):
                x, y, a, s = rnd.uniform(-1.2, 1.6), rnd.uniform(-1.5, 1.1), rnd.uniform(0, 6), rnd.uniform(.03, .055)
                pts = [(x + s * q * math.cos(a + b), y + s * q * math.sin(a + b)) for b, q in ((0, 1), (1.9, .8), (3.6, 1.1))]
                kit.edges(kit.mesh("shard", ([(*p, z) for z in (.016, .032) for p in pts], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]), white, False), .005)
        out["mess"] = group("mess", mess)

    # The room is lit by its lamp alone; the shell and the piled-up chairs throw no shadow.
    made = set(bpy.data.objects) - old
    loud = {o for t in (out["table"], *out["chairs"]) for o in t.children_recursive}
    room = bpy.data.collections.new("cafe.room")
    for o in made:
        if o.type == "MESH":
            room.objects.link(o)
            if o not in loud:
                o.visible_shadow = False
    light.light_linking.receiver_collection = bpy.data.collections.new("cafe.light.receiver")
    light.light_linking.receiver_collection.children.link(room)
    for p in out["amber"]:
        show(p, False)
    for o in made:
        o.name = "cafe." + o.name
    kit.NIGHT = by_night
    return {**out, "waiting": Vector((1.95, 3.45, 0)), "way_out": Vector((.60, Y1, 0))}
