"""Family Day, what the parts round s12.py share: hall with the doors at the back, the front row with real people, gestures. Used by s12a_hall.py, s13_sticker.py, s14a_*.py.

The hall is sets/hall.py unchanged; for the real people their still guests are taken out. Row of the seats at y -.4, all look at the stage (+Y):
x -4.3 lady, -3.45 empty chair DAD, -2.6 the girl, -1.75 man in a suit, 1.75 man in a jumper, 2.6 grey man. Second row at y -1.55: beige, green, purple."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import hands, kit, motion, things
from heroes import children
from kit import box, hexc
from mathutils import Matrix, Quaternion, Vector
from scene import ease, key
from sets import hall

R = math.radians
X = lambda a: Quaternion((1, 0, 0), a)                                     # > 0: chin down
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)                                    # > 0: to his left
where = lambda spot, turn, k=1: Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(k, 4)
facing = lambda x, y=-.4: math.pi + math.atan2(x, 4.5 - y) * .8           # as the guests of the hall
to = lambda a, b: math.atan2(b[0] - a[0], a[1] - b[1])                     # turn of a rig at a that looks at b
STAGE = .62
ROW = dict(lady=-4.3, dad=-3.45, girl=-2.6, suit=-1.75, jumper=1.75, grey=2.6)
SEAT = {**{n: (x, -.4) for n, x in ROW.items()}, "beige": (-1.75, -1.55), "green": (-2.6, -1.55), "purple": (1.75, -1.55)}
#             skin       hair       top        tie        trousers   hair    kind
PEOPLE = dict(suit=("#f0a868", "#6b3f22", "#33333d", "#8f2f35", "#2b2b33", "short", "coat"), lady=("#e99d5c", "#3c2820", "#b3423c", "#b3423c", "#34405e", "bob", "tee"),
              jumper=("#d98e4e", "#231f22", "#4f7a55", "#4f7a55", "#4a3c34", "short", "tee"), grey=("#f0a868", "#a9a5a2", "#3f4152", "#d99a2b", "#2b2b33", "bald", "coat"),
              granny=("#f0a868", "#e4ded8", "#7a4a8a", "#7a4a8a", "#5a4a50", "buns", "tee"), seller=("#a86b3f", "#231f22", "#e0a030", "#e0a030", "#35549a", "cap", "tee"),
              beige=("#f3b27a", "#c98a3a", "#d9bd8e", "#d9bd8e", "#3a4668", "bob", "tee"), green=("#d98e4e", "#231f22", "#4f7a55", "#4f7a55", "#4a3c34", "short", "tee"), purple=("#8a5533", "#201a1a", "#7a4a8a", "#7a4a8a", "#3b3b46", "curly", "tee"))
BODY = {**children.ADULT, "trunk": [(.85, .150, .122), (.90, .154, .122), *children.ADULT["trunk"][2:]]}      # jackets end at the hips, so that they can sit
_hair = children._hair
children._hair = lambda cut, c, k: ([kit.ball((0, c.y + .026 * k, c.z + .040 * k), (.122 * k, .114 * k, .106 * k)), kit.ball((0, c.y + .060 * k, c.z - .030 * k), (.100 * k, .066 * k, .080 * k))], []) if cut == "short" else _hair(cut, c, k)


def begin(argv, seats=("lady", "suit", "jumper", "grey"), **more):
    """Arguments, stage, hall, front row: (out, wanted frames, place). place: box, lid, leaves (doors at the back), people, chair, sign."""
    args = argv[argv.index("--") + 1:]
    s = kit.stage(bg="#d8b8a0")
    s.render.resolution_x, s.render.resolution_y = (1280, 720) if "half" in args else (1920, 1080)
    place = hall.build(**more)
    place["leaves"] = doors()
    gone = [SEAT[n] for n in (*seats, "girl", "dad") if n in SEAT]
    for o in [o for o in bpy.data.objects if o.instance_type == "COLLECTION" and any((o.location.xy - Vector(p)).length < .03 for p in gone)]:
        bpy.data.objects.remove(o)
    place["people"] = {n: adult(n) for n in seats}
    place["chairs"] = {}
    for x, y in gone:
        c = place["chairs"][x, y] = things.chair()
        c.location, c.rotation_euler.z = (x, y, 0), facing(x, y)
    place["sign"] = sign = things.sign()                                  # stands on the seat, leans on the back of the chair
    sign.scale = (1.5,) * 3
    M = where((ROW["dad"], -.4, 0), facing(ROW["dad"]))
    sign.location, sign.rotation_euler = M @ Vector((0, .165, .665)), (-.05, 0, facing(ROW["dad"]))
    return args[0], [a for a in args[1:] if a != "half"], place


def adult(name):
    skin, hair, top, tie, legs, cut, kind = PEOPLE[name]
    return children._figure(name, BODY, skin, hair, top, tie, legs, cut, kind, adult=True)


def doors(wide=1.95, high=2.55):
    """Double doors in the wall behind the audience, winter morning outside. Returns the two leaves: turn z of leaf i by -s * angle, see swing()."""
    wall = bpy.data.objects["far wall"]
    mat, Y = wall.data.materials[0], -8.0
    for o in [o for o in bpy.data.objects if o.name.startswith("far wall")]:
        bpy.data.objects.remove(o)
    frame, leaf_, glass = kit.toon("back door frame", hexc("#5b5d68")), kit.toon("back door", hexc("#8b909c")), kit.flat("back glass", hexc("#dff1fb"))
    for s in (1, -1):
        box("far wall", tuple(sorted((s * wide, s * 7.5))), (Y - .2, Y), (0, 3.7), mat, 0)
        box("door post", tuple(sorted((s * wide, s * (wide + .09)))), (Y - .02, Y + .05), (0, high + .09), frame)
    box("far wall", (-wide, wide), (Y - .2, Y), (high, 3.7), mat, 0)
    box("door head", (-wide, wide), (Y - .02, Y + .05), (high, high + .09), frame)
    box("outside", (-9, 9), (Y - 14.1, Y - 14), (-1, 9), kit.flat("morning", hexc("#fff3d6"), glow=True), 0)
    box("snow", (-9, 9), (Y - 14, Y - .2), (-.1, -.01), kit.flat("snowlight", hexc("#f4f8ff"), glow=True), 0)
    far, white = kit.flat("far town", hexc("#dfe3ea"), glow=True), bpy.data.materials["snowlight"]
    for x, w, h in ((-5.2, 2.4, 3.1), (-2.4, 2.0, 2.3), (.4, 2.6, 2.8), (3.3, 2.0, 2.2), (5.6, 2.2, 3.3)):                # snowy roofs across the street
        box("outside house", (x - w / 2, x + w / 2), (Y - 13.9, Y - 13.8), (0, h), far, 0)
        kit.slab("outside roof", [(x - w / 2 - .2, h), (x + w / 2 + .2, h), (x + w * .2, h + .8), (x - w * .2, h + .8)], (Y - 13.95, Y - 13.7), white, 0)
    leaves = []
    for s in (1, -1):
        a, b = sorted((0, -s * (wide - .01)))
        parts = [box("leaf", (a, b), (-.05, 0), (.01, high - .01), leaf_, .012), box("pane", ((a + b) / 2 - .16, (a + b) / 2 + .16), (-.055, .005), (1.35, 2.05), glass, .008),
                 box("push bar", (a + .2, b - .2), (0, .05), (1.02, 1.07), frame, .006)]
        leaves.append(things.hinge("leaf", (s * wide, Y, 0), parts))
    for o in bpy.data.objects:
        if o.name.startswith(("far wall", "door post", "door head", "leaf", "pane", "push bar", "snow", "outside")):
            o.visible_shadow = False
    return leaves


def swing(place, f, amount):
    """Doors at the back: 0 shut, 1 wide open into the hall."""
    for s, l in zip((1, -1), place["leaves"]):
        key(l, f, rotation_euler=(0, 0, -s * R(100) * amount))


def pick(want, stop):
    """Only what will be drawn is posed."""
    if want and "-" not in want[0]:
        return sorted(map(int, want))
    a, b = map(int, want[0].split("-")) if want else (1, stop)
    return range(max(1, a - 12), min(b, stop) + 1)


def put(h, f, spot, turn, k=1.0):
    key(h.rig if hasattr(h, "rig") else h, f, location=spot, rotation_euler=(0, 0, turn), scale=(k,) * 3)


def away(h, f):
    put(h, f, (0, 0, -60), 0)


def look(h, aims, root, world, target, much=1.0, most=1.25, chest=.30, tilt=0.0):
    """Head, and a part of the chest, turn to a place in the room. world: where(...) of the hero."""
    d = world.inverted() @ Vector(target) - (Vector(h.joints["head"][0]) + Vector(root) + Vector((0, 0, .10)))
    yaw = max(-most, min(most, math.atan2(d.x, -d.y))) * much
    pitch = max(-.75, min(.6, math.atan2(-d.z, math.hypot(d.x, d.y)))) * much
    a = dict(aims)
    for b, part in (("spine", .5), ("chest", 1)):
        a[b] = Zt(yaw * chest * part) @ (a[b] if isinstance(a.get(b), Quaternion) else Quaternion())
    a["neck"], a["head"] = Zt(yaw * .6) @ X(pitch * .4), Zt(yaw) @ X(pitch) @ Yt(tilt)
    return a


def stance(h, aims, root, feet, knees=(0, -1, 0)):
    """Legs to feet that stand where they are told. feet: {"L": (dx, dy, dz, tip, yaw)} from the unposed ankle; tip > 0 lifts the heel."""
    J, out, root = h.joints, dict(aims), Vector(root)
    hips, turn = Vector(J["hips"][0]), aims.get("hips")
    turn = turn if isinstance(turn, Quaternion) else Quaternion()
    for s, k in ((1, "L"), (-1, "R")):
        hip, knee, foot = (Vector(J[b + k][0]) for b in ("thigh.", "shin.", "foot."))
        dx, dy, dz, tip, yaw = (*feet[k], 0, 0, 0, 0)[:5]
        out["thigh." + k], out["shin." + k] = kit.reach(hips + root + turn @ (hip - hips), foot + Vector((dx, dy, dz)), (knee - hip).length, (foot - knee).length, Vector(knees) + Vector((s * .25, 0, 0)))
        out["foot." + k] = Zt(yaw) @ X(tip)
    return out


def sit(h, f, seed=0, clap=0.0, lap=1.0):
    """On a folding chair, breathing; hands in the lap, or clapping (0..1). Returns (aims, root)."""
    a = motion.idle(h, f, f / 24 + seed)
    J, big = h.joints, h.joints["hips"][0][2] > .8
    drop = J["thigh.L"][0][2] - .46 - (.075 if big else .05)
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (s * .14, -1, -.03), (s * .02, -.08, -1), (s * .1, -1, -.15)
    r = Vector((0, 0, -drop))
    a["spine"], a["chest"] = X(.02), X(.04 + .012 * math.sin(f * .07 + seed))
    hit = abs(math.sin(f * .42 + seed))
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=.45 * clap)
        if lap:
            a = motion.touch(h, f, a, r, k, (s * .045, -.36 if big else -.25, .645 if big else .60), lap * (1 - clap), (-s * .45, -1, -.15), (s, .3, -.5), palm=(0, 0, -1))
        if clap:
            a = motion.touch(h, f, a, r, k, (s * (.014 + .11 * hit), -.40, 1.06 if big else .92), clap, (0, -.75, .65), (s, .2, -.8), palm=(-s, 0, 0))
    return a, r


def talk_time(name):
    """Letters of a recording for motion.speak."""
    import json
    d = json.load(open(FILM / "sound" / (name + ".json")))
    return d["letters"] if isinstance(d, dict) else d


def onto(world, hero_pose, h, bone, p):
    """A point of the unposed hero, carried along with one bone, in the room."""
    return world @ hero_pose[bone] @ h.rest[bone].inverted() @ Vector(p)


def between(f, plan, slow=8):
    """plan: [(frame, point), ...]: from each frame on the point is the goal, reached after `slow` frames."""
    p = Vector(plan[0][1])
    for at, q in plan[1:]:
        p = p.lerp(Vector(q), ease(f, at, at + slow))
    return p
