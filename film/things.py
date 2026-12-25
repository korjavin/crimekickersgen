"""Small things that heroes hold, wear or use. Each function returns one empty; its origin is where a hand grips the thing.
A thing stands upright (Z) and faces -Y. Moving parts hang on it as custom properties: things.box()["lid"].

    b = things.badge(); things.give(hero, b, "R")            card: pinched, front to the palm side. "card back", "fist", "palm", "under", "torch": see WAYS
                                                             "torch" for the flashlight: its light goes between the thumb and the fingertips; point the fingers a little below the target
    things.wear(hero, things.badge(), .085, 1.36)            badge flat on Marcel's shirt, rigid, at x, z of the unposed hero
    things.stick(hero, "T-04")                               sticker that lies on the clothes and bends with them; "P-03", "ITEM"; width, x, z to move it, back=True: between the shoulders
                                                             Marcel z 1.31 (then his badge at z 1.46), Primm 1.33, boss 1.43 with width .30 (13b)
Held:   badge, wallet ["leaf"] (turn z: 0 open, 2.7 shut), photo, drawing, bowl, spoon, flashlight ["beam"], clipboard, folder, sign (paper DAD), seal (paper on the door, 16a), sticker
Large, origin on the floor below the middle: box ["lid", "grip"] (lid: turn x, 0 shut, -1.83 open), carton ["flaps"], chair (empty, for DAD), dummy,
        button ["cap"] (press along -Z by .035), stamp ["base", "lower", "upper", "head"] (arm with rubber stamp: turn base z, the others x), robot_head (of a broken robot, 17c)
On a wall, origin in the middle of its back: switch ["handle"] (MAIN: turn x from 0 up to 2.1 down)
On the robot: apron(robot) (01b), muffs(robot) (film two: ear protectors).
Pictures: python3 things/draw.py; the photo of the daughter: blender -b --python things.py -- photo."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import hands
import kit
from kit import ball, box as cube, hexc, tube
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from sets.home import bowl as soup_bowl, group, inked, join, plain, show, solid, tone

PICS = Path(__file__).resolve().parent / "things"
# How a hand holds: thing's Z and front as letters of the hand (w: to the fingertips, m: to the thumb, d: out of the palm), place along w and d in metres, shape of the fingers.
WAYS = {"card": ("w", "d", .112, .015, dict(hold=1)), "card back": ("w", "-d", .106, .026, dict(hold=1)), "fist": ("m", "w", .078, .030, dict(fist=.92)),
        "palm": ("d", "w", .085, .026, dict(open=.6)), "torch": ("mw", "d", .085, .030, dict(fist=.92)), "under": ("-w", "d", .125, .030, dict(hold=1))}


def T(n, lit, dark=None):
    return tone("things." + n, lit, dark)


def make(name, build, quiet=True):
    """One empty with everything that build() makes; what build() returns becomes its custom properties."""
    out = {}
    root = group(name, lambda: out.update(build() or {}))
    for o in root.children_recursive:
        o.name = "things." + o.name
        if quiet and o.type == "MESH":
            o.visible_shadow = False                          # so near a body small shadows are all rags
    root.name = "things." + name
    root.empty_display_size = .03
    for k, v in out.items():
        root[k] = v
    return root


def hinge(name, at, parts):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = at
    for p in parts:
        p.parent = e                                          # parts are built round the hinge
    return e


def pic(name, x, z, y, file):
    return kit.picture(name, x, z, y, file)


# ---------- giving and wearing ----------

def give(h, thing, hand="R", way="card", shift=(0, 0, 0), close=True):
    """Put a thing into a hand for good and close the fingers round it. shift: metres in the thing's own axes. close=False: only the shape in WAYS."""
    o, w, m, d, size, _ = h.grids[hand]
    axis = {"w": w, "m": m, "d": d, "-w": -w, "-d": -d, "mw": (m + w).normalized()}
    up, front, along, off, fingers = WAYS[way]
    z, y = axis[up], -axis[front]
    assert abs(z.dot(y)) < .05, "thing would be sheared"
    turn = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    bone = h.rig.data.bones["hand." + hand]
    thing.parent, thing.parent_type, thing.parent_bone = h.rig, "BONE", bone.name
    thing.matrix_parent_inverse = Matrix()
    thing.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted() @ Matrix.Translation(o + (w * along + d * off) * size) @ turn @ Matrix.Translation(shift)
    hands.shape(h, hand, **fingers)
    if close:
        hands.grip(h, hand, thing)
    return thing


def _front(h, s=1):
    """Function (x, z) -> how far forward the unposed hero's clothes reach. s=-1: the same for the back, seen from behind."""
    trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]) for o in h.rig.children
             if o.type == "MESH" and o.parent_type == "OBJECT" and not any(w in o.name for w in (".ink", ".caster", ".still", "things."))]
    return lambda x, z: min((s * hit[0].y for t in trees for hit in [t.ray_cast(Vector((s * x, -2 * s, z)), Vector((0, s, 0)))] if hit[0]), default=0)


def wear(h, thing, x, z, bone="chest"):
    """Fix a flat thing on the clothes by its middle (thing["middle"]: height of the middle over the origin)."""
    at, c = _front(h), thing.get("middle", 0)
    e = .025
    side, up = Vector((2 * e, at(x + e, z) - at(x - e, z), 0)).normalized(), Vector((0, at(x, z + e) - at(x, z - e), 2 * e)).normalized()
    up = (up - side * up.dot(side)).normalized()
    turn = Matrix((side, up.cross(side), up)).transposed().to_4x4()
    b = h.rig.data.bones[bone]
    thing.parent, thing.parent_type, thing.parent_bone, thing.matrix_parent_inverse = h.rig, "BONE", bone, Matrix()
    thing.matrix_basis = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted() @ Matrix.Translation((x, at(x, z) - .006, z)) @ turn @ Matrix.Translation((0, 0, -c))
    return thing


def stick(h, text="T-04", width=.30, x=0.0, z=1.31, bones=("chest",), back=False):
    """The big orange sticker on a hero's clothes. Returns the object (hide it, or parent it elsewhere)."""
    s = -1 if back else 1
    at, high, n, m = _front(h, s), width * 448 / 928, 12, 6
    o = pic("things.sticker." + h.rig.name, (0, 1), (0, 1), 0, label(text))
    o.data.clear_geometry()
    ys = [[at(x + width * (i / n - .5), z + high * (j / m - .5)) for i in range(n + 1)] for j in range(m + 1)]
    ys = [[min(ys[min(max(j + b, 0), m)][min(max(i + a, 0), n)] for a in (-1, 0, 1) for b in (-1, 0, 1)) for i in range(n + 1)] for j in range(m + 1)]           # over buckles, not through them
    ys = [[min(max(y, min(map(min, ys))), min(map(min, ys)) + .09) for y in row] for row in ys]                    # paper does not follow deep folds
    v = [(x + width * (i / n - .5), sum(ys[min(max(j + b, 0), m)][min(max(i + a, 0), n)] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9 - .012, z + high * (j / m - .5)) for j in range(m + 1) for i in range(n + 1)]
    o.data.from_pydata([(s * a, s * b, c) for a, b, c in v], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)])
    uv = o.data.uv_layers.new()
    for loop in o.data.loops:
        uv.data[loop.index].uv = (loop.vertex_index % (n + 1) / n, loop.vertex_index // (n + 1) / m)
    h.skin(o, list(bones))
    return o


def label(text):
    p = Path(__file__).resolve().parent / "sets/hall/sticker.png" if text == "T-04" else PICS / f"sticker_{text}.png"
    assert p.exists(), f"no sticker {text!r}: add it to things/draw.py"
    return p


# ---------- held ----------

def badge():
    """Marcel's white badge: a card with an orange stripe, a gold star and a clip, 6 x 9 cm. Gripped at its lower edge."""
    def b():
        white, orange, gold, steel = T("badge", "#f6f2e8", "#c9c0b6"), T("badge.stripe", "#f0852a", "#a8551c"), T("gold", "#e9ab2c", "#97651a"), T("steel", "#c3c6cc", "#7b7e88")
        cube("badge.card", (-.031, .031), (-.002, .002), (-.012, .078), white, .003)
        cube("badge.stripe", (-.0295, .0295), (-.0030, -.0021), (.060, .072), orange, 0)
        kit.slab("badge.star", [(r * math.sin(a), .026 + r * math.cos(a)) for i in range(10) for a, r in [(math.pi * i / 5, .020 if i % 2 == 0 else .0088)]], (-.0042, -.0021), gold, .0018)
        cube("badge.clip", (-.008, .008), (-.0055, .0045), (.074, .094), steel, .003)
        return {"middle": .033}
    return make("badge", b)


def photo():
    """Photo of the daughter with a white border, 8 x 10.4 cm. Gripped at its lower edge."""
    def b():
        cube("photo.paper", (-.040, .040), (-.0012, .0012), (-.012, .092), T("photo", "#f8f4ea", "#cfc6ba"), .003)
        pic("photo.picture", (-.035, .035), (-.005, .087), -.0022, PICS / "photo.png")
        return {"middle": .040}
    return make("photo", b)


def wallet():
    """Open wallet: cards on the left, her photo on the right. Gripped at the lower edge of the right half."""
    def b():
        hide, inner = T("wallet", "#7a3f26", "#4a2419"), T("wallet.inner", "#9a5733", "#5f301f")
        half = lambda s: [cube("wallet.cover", tuple(sorted((0, s * .094))), (0, .005), (-.012, .108), hide, .0035), cube("wallet.lining", tuple(sorted((s * .005, s * .089))), (-.003, 0), (-.007, .103), inner, .0025)]
        right = half(1)
        right += [cube("wallet.photo", (.013, .081), (-.0042, -.003), (.004, .094), T("photo", "#f8f4ea", "#cfc6ba"), .002), pic("wallet.picture", (.0165, .0775), (.0085, .0895), -.0050, PICS / "photo.png")]
        left = half(-1)
        for i, c in enumerate(("#5b86c8", "#f3efe4", "#d8503c")):
            left.append(cube("wallet.card", (-.080, -.014), (-.0045 - .0008 * i, -.003), (.030, .084 - i * .015), T("card" + c, c), .002))
        left.append(cube("wallet.pocket", (-.084, -.010), (-.0076, -.003), (.000, .040), inner, .0025))
        for o in right + left:
            o.matrix_basis = Matrix.Translation((-.047, 0, 0)) @ o.matrix_basis if o in right else o.matrix_basis
        leaf = hinge("wallet.leaf", (-.047, 0, 0), left)
        leaf.rotation_euler.z = .35
        return {"leaf": leaf}
    return make("wallet", b)


def _paper(name, w, h, file, tint="#fbf5e8"):
    def b():
        cube(name + ".paper", (-w / 2, w / 2), (-.0012, .0012), (-.010, h - .010), T("paper" + tint, tint), .003)
        pic(name + ".picture", (-w / 2 + .002, w / 2 - .002), (-.008, h - .012), -.0024, file)
        return {"middle": h / 2 - .010}
    return make(name, b)


def drawing():
    """CRIME KICKERS, drawn by his daughter, 32 x 24 cm. Gripped at the lower edge."""
    return _paper("drawing", .32, .24, PICS.parent / "sets/home/drawing.png", "#f6efdf")


def sign():
    """Paper that reads DAD, 24 x 15 cm: lean it on the empty chair or lay it on the seat (turn x -1.45)."""
    return _paper("sign", .24, .15, PICS / "dad.png")


def seal():
    """Paper for the door of the company, 50 x 62 cm (16a). Origin at its lower edge."""
    return _paper("seal", .50, .62, PICS / "closed.png", "#f7e3a4")


def sticker(text="T-04", width=.30):
    """A flat sticker, for a dummy, a box or a hand that brings it. On clothes use stick()."""
    def b():
        z = width * 448 / 928
        pic("sticker.picture", (-width / 2, width / 2), (0, z), -.0015, label(text))
        cube("sticker.back", (-width / 2, width / 2), (-.0008, .0008), (0, z), T("sticker", "#f0701c", "#b04710"), 0)
        return {"middle": z / 2}
    return make("sticker", b)


def bowl():
    """Bowl of soup with noodles, egg and herbs, 18 cm wide. Origin under its foot."""
    def b():
        from sets.lab import soup
        soup_bowl(T("clay", "#fbf5e8", "#c9b8ac"), T("band", "#4064b4", "#2f447e"), T("soup", "#e88a24", "#b3611c"), .09, .078)
        parts = soup(.074, .0665, 3)
        egg = kit.mesh("egg", tube([(.026, .024, .066, .021, .017), (.026, .024, .0705, .019, .015)], 8, 24), T("egg", "#fffaf0", "#d8ccc0"))
        kit.mesh("yolk", tube([(.026, .024, .069, .010, .009), (.026, .024, .0725, .009, .008)], 8, 18), T("yolk", "#ffb422", "#c97a1a"))
        kit.ink_outline(egg, .0015)
        assert parts
    return make("bowl", b)


def spoon():
    """Soup spoon, 17 cm. Gripped in the middle of the handle, bowl on the thumb side."""
    def b():
        steel = T("steel", "#c3c6cc", "#7b7e88")
        inked("spoon", join([tube([(0, .004, -.055, .0065, .002), (0, 0, -.02, .0045, .0022), (0, -.002, .030, .0035, .0022), (0, .002, .052, .006, .003)], 24, 12),
                             tube([(0, .002, .048, .007, .003), (0, .006, .062, .0165, .0055), (0, .006, .080, .0185, .006), (0, .002, .098, .009, .004)], 20, 18)]), steel, .002)
    return make("spoon", b)


def flashlight(beam=True):
    """Black electric flashlight, 19 cm; the light leaves at the top, along Z, on the thumb side of a fist. ["beam"]: see-through cone of light, 2.6 m long."""
    def b():
        black, steel = T("torch", "#41434e", "#24252d"), T("steel", "#c3c6cc", "#7b7e88")
        inked("torch.body", solid([(-.075, .0125), (-.070, .0155), (.050, .0155), (.054, .018), (.082, .030), (.112, .032), (.114, .028)], 32), black, .003)
        for z in (-.045, -.005, .030):
            kit.mesh("torch.ring", solid([(z, .0163), (z + .008, .0163)], 32), steel)
        inked("torch.switch", ball((0, -.0165, .015), (.006, .004, .011)), T("red", "#d2432f", "#8f2a26"), .0015)
        kit.mesh("torch.glass", solid([(.1142, .0265), (.1155, .0265)], 32), plain("things.torchlight", "#fff6cf", True))
        if beam:
            from spark import clear
            cone = [[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * i / 40 for i in range(40))] for z, r in ((.118, .028), (2.7, .56))]
            v = [p for ring in cone for p in ring]
            return {"beam": kit.mesh("torch.beam", (v, [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)]), bpy.data.materials.get("things.beam") or clear("things.beam", "#fff0b4", .16))}
    return make("flashlight", b)


def clipboard():
    """The boss's check list SAFETY CHECK (02c), 24 x 34 cm. Gripped at the lower edge."""
    def b():
        cube("clipboard.board", (-.12, .12), (0, .006), (-.012, .328), T("board", "#c58a4a", "#80532e"), .004)
        cube("clipboard.sheet", (-.108, .108), (-.0015, -.0002), (.000, .305), T("paper#fbf5e8", "#fbf5e8"), .002)
        pic("clipboard.picture", (-.106, .106), (.002, .303), -.0026, PICS / "check.png")
        cube("clipboard.clip", (-.040, .040), (-.008, .004), (.302, .336), T("steel", "#c3c6cc", "#7b7e88"), .003)
        return {"middle": .16}
    return make("clipboard", b)


def folder(name="folder", colour="#c9a45c"):
    """Closed folder with papers, 24 x 32 cm. Gripped at the lower edge."""
    def b():
        card = T("folder" + colour, colour)
        cube("folder.back", (-.12, .12), (.006, .009), (-.012, .315), card, .003)
        cube("folder.sheets", (-.113, .116), (-.004, .005), (-.006, .300), T("paper#fbf5e8", "#fbf5e8"), .002)
        cube("folder.front", (-.12, .12), (-.008, -.005), (-.012, .300), card, .003)
        cube("folder.label", (-.060, .060), (-.0095, -.0081), (.200, .245), T("paper#fbf5e8", "#fbf5e8"), .002)
        return {"middle": .15}
    return make(name, b)


# ---------- large ----------

def box():
    """The orange transport box of sets/hall.py, 1.12 x .72 x .70 m, open towards -Y; ["grip"]: the handle in the middle of the lid's front edge."""
    def b():
        orange, steel, inside = T("orange", "#f0701c", "#b04710"), T("box.steel", "#a7a9b0", "#6c6e78"), T("inside", "#4a4348", "#332e33")
        W, D, U, t = .56, .36, .58, .03
        for x, y in (((-W, W), (-D, -D + t)), ((-W, W), (D - t, D)), ((-W, -W + t), (-D, D)), ((W - t, W), (-D, D))):
            cube("box.wall", x, y, (0, U), orange)
        cube("box.lining", (-W + t, W - t), (-D + t, D - t), (.02, .10), inside, 0)
        for x in (-W, W):
            for y in (-D, D):
                for z in ((0, .07), (U - .07, U)):
                    cube("box.corner", (x - .035, x + .035), (y - .035, y + .035), z, steel, .008)
        for x in (-.3, .3):
            cube("box.latch", (x - .05, x + .05), (-D - .02, -D), (.42, .55), steel, .008)
        top = [cube("box.lid", (-W, W), (-2 * D, 0), (.09, .12), orange), cube("box.lid lining", (-W + t, W - t), (-2 * D + t, -t), (.07, .09), inside, 0)]
        top += [cube("box.lid side", x, y, (0, .1), orange) for x, y in (((-W, W), (-2 * D, -2 * D + t)), ((-W, W), (-t, 0)), ((-W, -W + t), (-2 * D, 0)), ((W - t, W), (-2 * D, 0)))]
        top.append(inked("box.handle", tube([(-.12, -2 * D - .002, .075, .012, .012), (-.11, -2 * D - .050, .080, .013, .013), (.11, -2 * D - .050, .080, .013, .013), (.12, -2 * D - .002, .075, .012, .012)], 24, 12, (0, 0, 1)), steel, .004))
        top += twins(top[-1])
        for o in top:
            o.visible_shadow = False                                                  # the edge of its own shadow in the lid is all teeth
        grip = bpy.data.objects.new("box.grip", None)
        bpy.context.collection.objects.link(grip)
        grip.location = (0, -2 * D - .05, .08)
        lid = hinge("box.hinge", (0, D, U), [*top, grip])
        lid.rotation_euler.x = math.radians(-105)
        return {"lid": lid, "grip": grip}
    return make("box", b, quiet=False)


def carton(w=.40, d=.30, h=.26, full=True):
    """Cardboard box. As it is: carried out by the inspectors with papers, a pot plant and a frame (16a). carton(.95, .75, .62, False): a grown-up sits in it (14c)."""
    def b():
        card, inside, t = T("card", "#d3a064", "#94683f"), T("card.inside", "#8f6640", "#5e4230"), .008
        for x, y in (((-w / 2, w / 2), (-d / 2, -d / 2 + t)), ((-w / 2, w / 2), (d / 2 - t, d / 2)), ((-w / 2, -w / 2 + t), (-d / 2 + t, d / 2 - t)), ((w / 2 - t, w / 2), (-d / 2 + t, d / 2 - t))):
            cube("carton.wall", x, y, (0, h), card, .005)
        cube("carton.floor", (-w / 2 + t, w / 2 - t), (-d / 2 + t, d / 2 - t), (.004, h * .55 if full else .03), inside, 0)
        cube("carton.tape", (-.03, .03), (-d / 2 - .002, -d / 2), (.01, h * .55), T("tape", "#ecd3a0", "#b08c5c"), 0)
        if full:
            for i, (x, c) in enumerate(((-.13, "#5b7fc4"), (-.09, "#f3efe4"), (-.055, "#d2432f"))):
                o = cube("carton.binder", (x * w / .4 - .014, x * w / .4 + .014), (-.10, .10), (.03, h + .06 - .012 * i), T("binder" + c, c), .004)
                o.rotation_euler.y = -.05 * i
            pot, leaf = T("pot", "#b9764c", "#7a4a34"), T("leaf", "#5f9a40", "#38622c")
            inked("carton.pot", solid([(h * .6, .036), (h + .015, .046), (h + .030, .048)], 24, (.085, -.02)), pot, .003)
            for k in range(9):
                a, r = k * 2.4, .05 + .012 * (k % 3)
                inked("carton.leaf", tube([(.085, -.02, h + .02, .005, .003), (.085 + r * math.cos(a), -.02 + r * math.sin(a), h + .10 + .012 * (k % 4), .019, .004), (.085 + 1.7 * r * math.cos(a), -.02 + 1.7 * r * math.sin(a), h + .10, .004, .002)], 10, 10, (-math.sin(a), math.cos(a), 0)), leaf, .002)
            return {}
        flaps = []
        for i, (x, y, long, turn) in enumerate(((0, -d / 2, w, 0), (w / 2, 0, d, math.pi / 2), (0, d / 2, w, math.pi), (-w / 2, 0, d, -math.pi / 2))):
            f = hinge(f"carton.hinge{i}", (x, y, h), [cube("carton.flap", (-long / 2, long / 2), (0, t), (0, d * .40), card, .005)])
            f.rotation_euler = (2.2, 0, turn)
            f.children[0].visible_shadow = False                                      # thin and close to the wall: teeth
            flaps.append(f)
        return {f"flap{i}": f for i, f in enumerate(flaps)}
    return make("carton", b, quiet=False)


def chair():
    """The folding chair of the hall without a guest, seat .45 high, for the sign DAD; the sitter faces -Y."""
    def b():
        metal = T("chair", "#9b9ca3", "#65666f")
        cube("chair.seat", (-.21, .21), (-.20, .20), (.42, .45), metal, .008)
        cube("chair.back", (-.20, .20), (.20, .225), (.62, .92), metal, .008)
        for s in (1, -1):
            for pts in ([(s * .215, .27, 0, .011, .011), (s * .215, .21, .5, .011, .011), (s * .205, .215, .95, .011, .011)], [(s * .215, -.24, 0, .011, .011), (s * .215, .16, .47, .011, .011)]):
                inked("chair.tube", tube(pts, 8, 10), metal, .003)
    return make("chair", b, quiet=False)


def dummy(text="ITEM"):
    """Shop dummy on a wooden stand, 1.45 m, with the sticker on its chest (12b). ["grip"]: its waist, where the robot takes it."""
    def b():
        linen, wood = T("linen", "#ead9b8", "#b59a78"), T("dummy.wood", "#a4622f", "#6a3a22")
        body = kit.mesh("dummy.body", tube([(0, .01, .80, .135, .105), (0, .01, .88, .150, .112), (0, .01, 1.00, .118, .092), (0, 0, 1.14, .150, .112), (0, 0, 1.26, .168, .110), (0, .01, 1.33, .120, .075), (0, .01, 1.37, .052, .050), (0, .01, 1.41, .048, .046)], 60, 48), linen)
        kit.ink_outline(body, .005)
        inked("dummy.cap", solid([(1.425, .050), (1.440, .050), (1.446, .020), (1.475, .016)], 28, (0, .01)), wood, .004)
        for s in (1, -1):
            inked("dummy.stump", ball((s * .160, 0, 1.255), (.030, .062, .066)), wood, .004)
        inked("dummy.pole", solid([(.04, .016), (.80, .016)], 16, (0, .01)), wood, .004)
        for i in range(3):
            a = math.pi / 6 + i * 2 * math.pi / 3
            inked("dummy.foot", tube([(0, .01, .12, .017, .017), (.10 * math.cos(a), .01 + .10 * math.sin(a), .10, .016, .016), (.25 * math.cos(a), .01 + .25 * math.sin(a), .017, .015, .015)], 12, 12), wood, .004)
        o = pic("dummy.sticker", (0, 1), (0, 1), 0, label(text))
        o.data.clear_geometry()
        tree, n = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons]), 10
        o.data.from_pydata([(x, tree.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0].y - .006, z) for z in (1.13, 1.17, 1.21, 1.243) for x in [.234 * (i / n - .5) for i in range(n + 1)]], [], [(j * 11 + i, j * 11 + i + 1, j * 11 + i + 12, j * 11 + i + 11) for j in range(3) for i in range(n)])
        uv = o.data.uv_layers.new()
        for l in o.data.loops:
            uv.data[l.index].uv = (l.vertex_index % 11 / 10, l.vertex_index // 11 / 3)
        grip = bpy.data.objects.new("dummy.grip", None)
        bpy.context.collection.objects.link(grip)
        grip.location = (0, 0, 1.0)
        return {"grip": grip}
    return make("dummy", b, quiet=False)


def button(text="ALL"):
    """Big button on a steel base, 36 cm wide: red with "ALL" (14a), or orange without a word: button("") (04d)."""
    def b():
        steel = T("box.steel", "#a7a9b0", "#6c6e78")
        cube("button.base", (-.18, .18), (-.15, .15), (0, .045), steel, .007)
        for x in (-.15, .15):
            for y in (-.12, .12):
                inked("button.bolt", solid([(.045, .010), (.051, .008)], 12, (x, y)), steel, .002)
        inked("button.ring", solid([(.045, .125, .105), (.062, .120, .100)], 48), T("torch", "#41434e", "#24252d"), .004)
        c = T("button.red", "#dc2f28", "#8f1b20") if text else T("orange", "#f0701c", "#b04710")
        parts = [inked("button.cap", solid([(.055, .108, .088), (.095, .108, .088), (.112, .098, .080), (.118, .080, .064)], 48), c, .005)]
        parts += [p for p in kit.bpy.context.scene.collection.objects if p.name.startswith("button.cap") and p not in parts]
        if text:
            from sets.vehicles import letters
            t = letters("button.word", text, .115, "#fff6ea", .002, slant=0)
            t.rotation_euler.x = -math.pi / 2
            t.location = (0, 0, .1205)
            t.visible_shadow = False
            parts.append(t)
        return {"cap": hinge("button.press", (0, 0, 0), parts)}
    return make("button", b, quiet=False)


def switch():
    """Main switch of the electric room (14g): plate 44 x 66 cm, big red lever, MAIN over it. ["handle"]: turn x from 0 (up, on) to 2.1 (down, off); ["grip"] on its bar."""
    def b():
        iron, dark, red, steel = T("switch", "#5b5d6b", "#34353f"), T("torch", "#41434e", "#24252d"), T("button.red", "#dc2f28", "#8f1b20"), T("box.steel", "#a7a9b0", "#6c6e78")
        cube("switch.plate", (-.22, .22), (-.03, 0), (-.33, .33), iron, .008)
        cube("switch.slot", (-.095, .095), (-.040, -.03), (-.20, .155), dark, .006)
        for x in (-.19, .19):
            for z in (-.30, .30):
                inked("switch.bolt", tube([(x, -.028, z, .012, .012), (x, -.036, z, .010, .010)], 4, 14), steel, .002)
        cube("switch.sign", (-.17, .17), (-.044, -.03), (.195, .295), red, .006)
        from sets.vehicles import letters
        t = letters("switch.word", "MAIN", .24, "#fff6ea", .002, slant=0)
        t.location = (0, -.047, .245)
        inked("switch.axle", tube([(-.085, -.060, 0, .030, .030), (.085, -.060, 0, .030, .030)], 6, 24, (0, 1, 0)), steel, .004)
        arms = inked("switch.arms", join([tube([(s * .055, 0, 0, .014, .014), (s * .055, -.03, .16, .014, .014)], 8, 12) for s in (1, -1)]), red, .004)
        bar = inked("switch.bar", tube([(-.085, -.034, .175, .021, .021), (.085, -.034, .175, .021, .021)], 10, 20, (0, 1, 0)), red, .004)
        grip = bpy.data.objects.new("switch.grip", None)
        bpy.context.collection.objects.link(grip)
        grip.location = (0, -.034, .175)
        return {"handle": hinge("switch.handle", (0, -.060, 0), [arms, bar, *twins(arms, bar), grip]), "grip": grip}
    return make("switch", b)


def twins(*objects):
    """Their outlines, which kit makes as separate objects."""
    return [o for o in bpy.context.scene.collection.objects for p in objects if o.data == p.data and o != p]


def stamp():
    """Mechanical arm with a rubber stamp, 1.5 m, reaching to -Y (04b, 04e). Turn ["base"] on z, ["lower"], ["upper"], ["head"] on x; the stamp looks along -Y at rest."""
    def b():
        grey, dark, rubber, wood = T("arm", "#8e8c93", "#55535d"), T("torch", "#41434e", "#24252d"), T("rubber", "#b8452e", "#742a22"), T("dummy.wood", "#a4622f", "#6a3a22")
        pin = lambda z, y, r, w: tube([(-w, y, z, r, r), (w, y, z, r, r)], 6, 28, (0, 1, 0))
        def part(name, *made):
            os = [inked(f"stamp.{name}{i}", g, m, .005) for i, (g, m) in enumerate(made)]
            return os + twins(*os)
        cube("stamp.foot", (-.24, .24), (-.24, .24), (0, .07), dark, .008)
        head = hinge("stamp.head", (0, -.56, 0), part("head", (pin(0, 0, .050, .055), dark), (tube([(0, -.02, 0, .026, .026), (0, -.09, 0, .024, .024), (0, -.12, 0, .040, .040), (0, -.165, 0, .030, .030)], 20, 20), wood),
                      (kit.rings([[(x * .15, y, z * .075) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (-.160, -.200)]), grey), (kit.rings([[(x * .142, y, z * .068) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (-.201, -.222)]), rubber)))
        upper = hinge("stamp.upper", (0, 0, .62), [*part("upper", (pin(0, 0, .085, .080), grey), (tube([(0, -.02, 0, .055, .062), (0, -.30, .012, .045, .048), (0, -.56, 0, .038, .042)], 20, 20), grey), (pin(0, 0, .035, .092), dark)), head])
        lower = hinge("stamp.lower", (0, 0, .34), [*part("lower", (pin(0, 0, .105, .095), grey), (tube([(0, 0, 0, .062, .070), (0, 0, .34, .052, .055), (0, 0, .62, .050, .052)], 20, 20), grey), (pin(0, 0, .040, .108), dark)), upper])
        base = hinge("stamp.base", (0, 0, 0), [*part("base", (solid([(.07, .20), (.12, .19), (.15, .13), (.30, .11), (.36, .10)], 40), grey)), lower])
        lower.rotation_euler.x, upper.rotation_euler.x, head.rotation_euler.x = .35, -.55, .20
        return {"base": base, "lower": lower, "upper": upper, "head": head}
    return make("stamp", b, quiet=False)


def robot_head():
    """Head of a broken robot, lying on its own (17c): .60 m wide, origin under the rim, cracked, wires at one side. ["lamp"]: key its ["glow"] 0..1."""
    def b():
        from sets.rooftop import light_robot
        o = light_robot("robot_head", bones=("head",), centre=True)
        o["glow"] = 1.0
        tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
        paths = [[(.075, .285), (.10, .25), (.065, .215), (.105, .18), (.085, .15)], [(.10, .25), (.15, .235), (.165, .20)], [(.065, .215), (.02, .20)]]
        hit = lambda x, z: tree.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0] or Vector((x, 0, z))
        for p in paths:
            pts = [(1 - t) * Vector(a) + t * Vector(c) for a, c in zip(p, p[1:]) for t in (0, .25, .5, .75)] + [Vector(p[-1])]
            kit.mesh("head.crack", join([tube([(*hit(*a), .005, .005), (*hit(*c), .005, .005)], 3, 6, (.3, .2, 1)) for a, c in zip(pts, pts[1:])]), plain("things.ink", "#120e12"))
        for i, c in enumerate(("#c8382e", "#41434e", "#d99a2b", "#41434e")):
            y = -.10 + .055 * i
            inked("head.wire", tube([(.20, y, .02, .010, .010), (.33, y - .02, .035 + .02 * i, .010, .010), (.40, y + .02, .012, .010, .010), (.46 + .03 * i, y - .05, .030, .009, .009)], 24, 10, (0, 1, .2)), T("wire" + c, c), .003)
        return {"lamp": o}
    return make("robot_head", b, quiet=False)


def apron(h):
    """White kitchen apron on the robot (01b): bib, skirt, strings. Bends with chest and hips; needs the unposed robot. Returns the empty to hide it with."""
    at = _front(h)

    def b():
        white = T("apron", "#fbf8f0", "#c9c3ba")
        rows = [(z, .30 + .16 * kit.smoothstep((1.16 - z) / .10)) for z in [1.56 - .92 * j / 40 for j in range(41)]]
        v, lead = [], [min(at(w * u / 30, z + dz) for u in range(-28, 29) for dz in (0, .0115)) for z, w in rows]      # 1 cm apart: handcuffs and baton stay behind it
        skirt = min(l for l, (z, _) in zip(lead, rows) if z < 1.16) - .035       # the handcuffs swing forward in the hanging pose
        lead = [min(lead[max(j - 3, 0):j + 4]) if rows[j][0] > 1.16 else skirt for j in range(41)]
        lead = [sum(lead[min(max(j + k, 0), 40)] for k in range(-4, 5)) / 9 for j in range(41)]
        for j, (z, w) in enumerate(rows):
            for i in range(25):
                u = (i / 24 - .5) * 2
                v.append((u * w, lead[j] + .06 * u * u - .020 + .012 * math.sin(u * 14) * kit.smoothstep((1.10 - z) / .30), z))
        o = kit.mesh("apron.cloth", (v, [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(40) for i in range(24)]), white)
        s = o.modifiers.new("thick", "SOLIDIFY")
        s.thickness = .006
        kit.bake(o)
        o.data.shade_smooth()
    root = make("apron", b)
    for o in list(root.children):
        h.skin(o, ["chest", "hips"], .10)
        kit.ink_outline(o, .005)
    return root


def muffs(h):
    """Ear protectors on the robot of film two: a black band over the lid, an orange cup at each side. Returns the empty to hide them with."""
    from sets.lab import turned
    top, low = Vector(h.joints["head"][1]), Vector(h.joints["head"][0])
    trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]) for o in h.rig.children if o.name.split(".")[0] == "dome" and not o.name.endswith(".ink")]
    z = low.z + (top.z - low.z) * .36
    wide = max(hit[0].x for t in trees for hit in [t.ray_cast(Vector((2, low.y, z)), Vector((-1, 0, 0)))] if hit[0])

    def b():
        black, orange, steel = T("muff.black", "#34323a", "#17151b"), T("muff.orange", "#ff7a1c", "#b8430c"), T("muff.steel", "#a8a6a8", "#5f5d63")
        for s in (1, -1):
            at, out = (s * (wide - .012), low.y, z), (s, 0, 0)
            turned("muff.pad", at, out, [(0, .098), (.006, .108), (.038, .108), (.044, .100)], black, .005)
            turned("muff.cup", at, out, [(.044, .092), (.056, .096), (.088, .088), (.104, .070), (.110, .040), (.111, 0)], orange, .005, lines=(3,))
            inked("muff.arm", tube([(s * (wide + .052), low.y, z + .085, .010, .010), (s * (wide + .045), low.y, z + .15, .010, .010)], 8, 14), steel, .004)
        high = top.z + .11 - z - .10
        inked("muff.band", tube([(math.cos(a) * (wide + .045), low.y, z + .10 + math.sin(a) * high, .034, .011) for a in [math.pi * i / 24 for i in range(25)]], 60, 20, (0, 1, 0)), black, .005)
    root = make("muffs", b)
    for o in list(root.children):
        h.skin(o, ["head"])
    return root


if __name__ == "__main__" and "photo" in sys.argv:
    import motion
    from heroes import daughter
    kit.stage(700, 920, bg="#8fbf6a")
    girl = daughter.build()
    girl.pose(1, motion.idle(girl, 1, 0), Vector())
    girl.face.set(1, happy=1)
    kit.sun((-.4, .8, -.5), 3)
    kit.camera((-.10, -2.2, 1.12), (0, 0, 1.065), 125)
    kit.shoot(str(PICS / "photo.png"))
