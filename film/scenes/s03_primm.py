"""Scene 3, Primm (03d, 03e): blender -b --python scenes/s03_primm.py -- <out dir> [half] [first-last | frame frame ...]
Through a breakfast, through a bath, and into a steel door."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, mocap, motion
import s03_extras as extras
from heroes import children, primm
from kit import ball, box, hexc, tube
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import home, street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#5f6b66")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
WALK, RUN, STAND = (mocap.Move(n) for n in ("104_19", "16_35", "19_08"))
C = dict(room=1, bath=101, door=147, stop=268)
HIT = C["door"] + 21
frames = range(1, C["stop"] + 1)                                         # always all: the coat swings from frame to frame
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
T = lambda c, d=None: home.tone("s03." + c, c, d)
sounds = [("board/music/powers", 1, .30), ("board/fx/phase", 1, .8), ("board/03d_0", 20, 1.0), ("board/fx/phase", 84, .7), ("board/fx/phase", 124, .7), ("board/fx/boom", HIT, 1.0), ("board/03e_0", HIT + 30, 1.0)]

# ---------- two rooms, cut open towards the camera ----------
A, B, D, BACK, H, FRONT = 0.0, -4.7, -7.9, 1.9, 2.75, -1.5
THICK = .24
old = set(bpy.data.objects)
kit.sun((.35, .72, -.75), 3)


def brick(x, dark="#5c281d"):
    """A wall whose left face lies at x; bricks on both faces and on the end that the cut shows."""
    box("wall", (x, x + THICK), (FRONT, BACK), (0, H), T("#b05a42", "#8a4433"))
    rows = range(20)
    sides = (x - .004, x + .001), (x + THICK - .001, x + THICK + .004)
    lines = [street.cube(w, (FRONT, BACK), (z - .006, z + .006)) for w in sides for z in (i * .14 + .14 for i in rows[:-1])]
    lines += [street.cube(w, (y - .006, y + .006), (i * .14, min(i * .14 + .14, H))) for w in sides for i in rows for y in (FRONT + .1 + .32 * j + .16 * (i % 2) for j in range(10)) if y < BACK]
    lines += [street.cube((x, x + THICK), (FRONT - .004, FRONT + .001), (z - .006, z + .006)) for z in (i * .14 + .14 for i in rows[:-1])]
    kit.mesh("joints", street.join(lines), kit.flat("joints", hexc(dark)), False)


def room(x0, x1, wall, floor_, plinth):
    box("floor", (x0, x1), (FRONT - 3, BACK), (-.1, 0), floor_, 0)
    box("back", (x0, x1), (BACK, BACK + .1), (0, H), wall, 0)
    box("ceiling", (x0, x1), (FRONT, BACK), (H, H + .2), T("#e9dfd0", "#b9ab9e"), .01)
    box("plinth", (x0, x1), (BACK - .03, BACK), (0, .11), plinth, .006)
    box("ink", (x0 - .006, x0 + .006), (BACK - .012, BACK), (0, H), kit.flat("ink line", kit.INK), 0)
    box("ink", (x1 - .006, x1 + .006), (BACK - .012, BACK), (0, H), kit.flat("ink line", kit.INK), 0)


white, wood, wood_d = T("#fbf5e8", "#cdbba8"), T("#a4622f", "#6b3a20"), T("#7c4a34", "#4b2a20")
room(B + THICK, A, T("#d9cdbb", "#a99c92"), T("#b98a5c", "#7d5636"), white)
room(D + THICK, B, T("#bfe0e2", "#86abb8"), T("#e6e9ee", "#a9b2c6"), white)
box("floor", (A, A + 4), (FRONT - 3, BACK), (-.1, 0), T("#b98a5c", "#7d5636"), 0)
box("floor", (D - 4, D + THICK), (FRONT - 3, BACK), (-.1, 0), T("#e6e9ee", "#a9b2c6"), 0)
for x in (A, B, D):
    brick(x)
line = kit.flat("board line", hexc("#8f6238"))
home.patches("boards", [[(x0, y, .003), (x1, y, .003), (x1, y + .008, .003), (x0, y + .008, .003)] for x0, x1 in ((B + THICK, A), (A + THICK, A + 4)) for y in (FRONT - 2.8 + .2 * i for i in range(29)) if y < BACK], line)
grout = kit.flat("grout", hexc("#8fbcc6"))
home.patches("tiles", [[(x, BACK - .004, 0), (x + .008, BACK - .004, 0), (x + .008, BACK - .004, 1.6), (x, BACK - .004, 1.6)] for x in (D + THICK + .2 * i for i in range(1, 15))]
             + [[(D + THICK, BACK - .004, z), (B, BACK - .004, z), (B, BACK - .004, z + .008), (D + THICK, BACK - .004, z + .008)] for z in (.2 * i for i in range(1, 9))], grout)
home.patches("floor tiles", [[(D + THICK, y, .003), (B, y, .003), (B, y + .008, .003), (D + THICK, y + .008, .003)] for y in (FRONT - 2.8 + .33 * i for i in range(18)) if y < BACK]
             + [[(x, FRONT - 3, .003), (x + .008, FRONT - 3, .003), (x + .008, BACK, .003), (x, BACK, .003)] for x in (D + THICK + .33 * i for i in range(1, 9))], kit.flat("floor grout", hexc("#b9c0d0")))
# window with winter behind it, curtains, a picture, a shelf
box("sky", (-4.05, -2.95), (BACK - .012, BACK - .002), (1.05, 2.25), kit.flat("sky", hexc("#a9d3f2"), True), 0)
for i, (x, w, h) in enumerate(((-3.98, .30, .42), (-3.62, .26, .62), (-3.30, .30, .36))):
    box("house", (x, x + w), (BACK - .016, BACK - .012), (1.05, 1.05 + h), T(("#b9a7b4", "#c98472", "#a9b4c6")[i]), .005)
    box("roof snow", (x - .01, x + w + .01), (BACK - .020, BACK - .012), (1.05 + h, 1.10 + h), white, .004)
for x in ((-4.12, -4.05), (-3.53, -3.47), (-2.95, -2.88)):
    box("frame", x, (BACK - .05, BACK), (1.0, 2.3), white, .007)
for z in ((.98, 1.05), (2.25, 2.32)):
    box("frame", (-4.14, -2.86), (BACK - .06, BACK), z, white, .007)
for x in (-4.24, -2.80):
    home.inked("curtain", home.solid([(.55, .13, .035), (1.4, .10, .035), (2.40, .15, .035)], 32, (x, BACK - .09)), T("#e8b04a", "#b17a2e"), .006)
home.inked("rod", tube([(-4.45, BACK - .09, 2.42, .014, .014), (-2.6, BACK - .09, 2.42, .014, .014)], 4, 10, (0, 1, 0)), wood_d, .004)
box("picture", (-2.15, -1.45), (BACK - .03, BACK), (1.45, 1.95), wood, .007)
box("picture in", (-2.09, -1.51), (BACK - .036, BACK - .03), (1.51, 1.89), T("#8fc0d8"), 0)
kit.mesh("hill", ([(-2.09, BACK - .038, 1.51), (-1.51, BACK - .038, 1.51), (-1.51, BACK - .038, 1.62), (-1.75, BACK - .038, 1.74), (-1.95, BACK - .038, 1.64), (-2.09, BACK - .038, 1.70)], [(0, 1, 2, 3, 4, 5)]), T("#6f9a3a"), False)
box("sideboard", (-1.15, -.10), (BACK - .40, BACK), (.08, .86), wood, .008)
for x in (-1.12, -.61):
    box("sideboard door", (x, x + .48), (BACK - .415, BACK - .40), (.14, .80), wood, .007)
home.group("plant", lambda: home.plant(T("#6f9a3a", "#456a2c"), T("#c8643c", "#8a3e28"), wood_d, ()), (-.62, BACK - .2, .86))
# the breakfast
TABLE = Vector((-2.75, .72, 0))
box("table", (TABLE.x - .72, TABLE.x + .72), (TABLE.y - .40, TABLE.y + .40), (.70, .745), wood, .008)
for x in (-.64, .64):
    for y in (-.32, .32):
        box("table leg", (TABLE.x + x - .03, TABLE.x + x + .03), (TABLE.y + y - .03, TABLE.y + y + .03), (0, .70), wood, .006)
SEATS = [(-3.86, .72, 90), (-3.15, 1.38, 0), (-2.42, 1.38, 0), (-1.66, .72, -90)]     # father looks at the wall, the boy has it behind him
for x, y, turn in SEATS:
    c = home.chair("chair", wood_d)
    c.location, c.rotation_euler.z = (x, y, 0), math.radians(turn)
blue, soup = T("#5b7fc4", "#40548f"), T("#f3d9a0", "#c9a25c")
for x, y in ((-.42, 0), (-.40, .22), (.33, .22), (.42, -.02)):
    home.group("bowl", lambda: home.bowl(white, blue, soup), (TABLE.x + x, TABLE.y + y, .745))
for x, y, c in ((-.18, .12, "#f6b038"), (.14, .10, "#f6b038"), (.26, -.16, "#fbf5e8")):
    home.inked("glass", home.solid([(.745, .028), (.86, .034)], 24, (TABLE.x + x, TABLE.y + y)), T(c), .004)
box("milk", (TABLE.x - .04, TABLE.x + .05), (TABLE.y + .20, TABLE.y + .29), (.745, .98), white, .006)
box("milk band", (TABLE.x - .042, TABLE.x + .052), (TABLE.y + .198, TABLE.y + .292), (.80, .87), blue, 0)
for i in range(5):
    home.inked("croissant", ball((TABLE.x - .02 + .07 * (i % 3), TABLE.y - .15 + .06 * (i // 3), .775 + .02 * (i // 3)), (.045, .030, .026)), T("#d9923a", "#9a5c22"), .004)
# the bath
TUB = Vector((-6.35, 1.18, 0))
tub = home.inked("tub", home.solid([(.06, .70, .30, 4), (.10, .76, .34, 4), (.52, .86, .42, 4), (.56, .90, .45, 4), (.585, .90, .45, 4), (.585, .83, .39, 4), (.42, .78, .35, 4)], 60, (TUB.x, TUB.y)), white, .010)
for x in (-.55, .55):
    for y in (-.24, .24):
        home.inked("tub foot", ball((TUB.x + x, TUB.y + y, .05), (.05, .05, .05)), T("#d9a035", "#94601f"), .004)
foam = kit.blob("foam", [ball((TUB.x - .62 + .135 * i, TUB.y + .15 * math.sin(i * 2.1), .57 + .035 * math.sin(i * 1.7)), (.15 + .03 * (i % 3), .17, .10 + .02 * (i % 2))) for i in range(10)], T("#ffffff", "#bcd2ee"), .02, 3)
kit.ink_outline(foam, .006)
home.inked("duck", ball((0, 0, 0), (.062, .048, .040)), T("#ffd23c", "#c98f1a"), .004)
duck = bpy.data.objects["duck"]
for name, geo, c in (("duck head", ball((-.040, 0, .055), (.034, .032, .032)), "#ffd23c"), ("duck bill", ball((-.076, 0, .050), (.018, .016, .008)), "#f07a28")):
    o = home.inked(name, geo, T(c), .003)
    for part in (o, bpy.data.objects.get(name + ".ink")):
        if part:
            part.parent = duck
if "duck.ink" in bpy.data.objects:
    bpy.data.objects["duck.ink"].parent = duck
home.inked("tap", tube([(TUB.x + .80, TUB.y, .50, .022, .022), (TUB.x + .80, TUB.y, .80, .022, .022), (TUB.x + .74, TUB.y, .86, .022, .022), (TUB.x + .62, TUB.y, .82, .020, .020)], 20, 14, (0, 1, 0)), T("#c3c8d2", "#7f8594"), .005)
home.inked("curtain rail", tube([(TUB.x - .95, TUB.y + .5, 2.2, .012, .012), (TUB.x + .95, TUB.y + .5, 2.2, .012, .012)], 4, 10, (0, 1, 0)), T("#c3c8d2", "#7f8594"), .004)
for i in range(5):
    home.inked("shower curtain", home.solid([(.62, .10, .03), (1.4, .085, .03), (2.18, .06, .03)], 24, (TUB.x + .42 + .12 * i, TUB.y + .52)), T("#f58fb0" if i % 2 else "#fbf5e8", "#b9607e" if i % 2 else "#cdbba8"), .005)
for o in set(bpy.data.objects) - old:
    if o.name.split(".")[0] in ("wall", "back", "ceiling", "curtain", "rod", "joints", "picture", "frame", "sky", "shower curtain", "curtain rail"):
        o.visible_shadow = False

# ---------- the corridor with the steel door, far off ----------
STEEL = Vector((40, 0, 0))
new = set(bpy.data.objects)
at = lambda a, b: (STEEL.x + a, STEEL.x + b)
grey, grey_d, purple = T("#b4b0bd", "#7f7a8c"), T("#8b8798", "#5d596b"), T("#6b5f86", "#463d5e")
box("corridor floor", at(-2.5, 2.5), (-9, .4), (-.1, 0), T("#8f8b99", "#625e70"), 0)
box("corridor end", at(-2.5, -1.62), (0, .2), (0, 3.2), grey, .012)
box("corridor end", at(1.62, 2.5), (0, .2), (0, 3.2), grey, .012)
box("corridor end", at(-1.62, 1.62), (0, .2), (2.72, 3.2), grey, .012)
box("corridor side", at(2.5, 2.7), (-9, .2), (0, 3.2), grey, .012)
box("corridor side", at(-2.7, -2.5), (-9, .2), (0, 3.2), grey, .012)
box("band", at(1.62, 2.49), (-.02, 0), (.95, 1.2), purple, .006)
box("band", at(-2.49, -1.62), (-.02, 0), (.95, 1.2), purple, .006)
box("band", at(2.47, 2.5), (-9, -.02), (.95, 1.2), purple, .006)
steel, steel_d, rivet = T("#9da3b0", "#686e7e"), T("#7b8190", "#4c5160"), T("#c3c8d2", "#7f8594")
for x, z in (((-1.62, -1.38), (0, 2.72)), ((1.38, 1.62), (0, 2.72)), ((-1.38, 1.38), (2.50, 2.72))):
    box("door frame", at(*x), (-.10, .2), z, steel_d, .012)
box("door", at(-1.38, 1.38), (.0, .3), (0, 2.50), steel, .012)
for x in (-1.50, 1.50):
    for i in range(9):
        home.inked("rivet", ball((STEEL.x + x, -.105, .22 + .28 * i), (.034, .020, .034)), rivet, .004)
for z in (.45, 1.25, 2.05):                                              # hinges, bolts, wheel
    box("hinge", at(1.26, 1.44), (-.16, -.02), (z - .13, z + .13), rivet, .008)
for i in range(6):
    box("warning", at(-1.38 + .46 * i, -1.15 + .46 * i), (-.006, 0), (2.32, 2.44), T("#e8b32a", "#a97816"), .004)
for z in (.12, 2.24):
    box("seam", at(-1.30, 1.30), (-.004, 0), (z, z + .012), kit.flat("ink line", kit.INK), 0)
box("lamp", at(1.92, 2.08), (-.07, 0), (1.55, 2.05), T("#fdf6df", "#fdf6df"), .010)
box("lamp", at(-2.08, -1.92), (-.07, 0), (1.55, 2.05), T("#fdf6df", "#fdf6df"), .010)
for o in set(bpy.data.objects) - new:
    if o.name.split(".")[0] in ("corridor side", "corridor end", "door frame", "lamp"):
        o.visible_shadow = False

# ---------- people ----------
p = primm.build()
dad = extras.adult("father", "#e2a06a", "#231f22", "#6f93c4", "#9a7a4c", "bald")
mum = extras.adult("mother", "#f3b07a", "#7a3f22", "#e6d3b0", "#4a4668", "bob")
girl, boy = children.build(1), children.build(0)
bather = extras.adult("bather", "#f0a868", "#6b3a20", "#f0a868", "#f0a868", "bald")
cam = kit.camera((0, -5, 1.5), (0, 0, 1))
family = [(dad, 6), (mum, 14), (girl, 20), (boy, 30)]
mug = home.group("mug", lambda: [home.inked("mug", home.solid([(-.045, .034), (.045, .036), (.045, .030), (.02, .028)], 24), T("#d2432f", "#8f2a26"), .004), home.inked("mug ear", tube([(.034, 0, .025, .008, .008), (.062, 0, .01, .008, .008), (.034, 0, -.025, .008, .008)], 12, 8, (0, 1, 0)), T("#d2432f", "#8f2a26"), .003)])
PATH = -.42
walk0 = WALK.on(p, 1.2, 1.2)[1].y


def primm_at(f):
    now = cut(f)
    if now == "room":
        a, r = WALK.on(p, 1.2 + (f - 1) / 24 * 1.28, 1.2, .1)
        a, r = primm.clear(p, a), Vector((r.x, r.y - walk0, r.z))
        hi = ease(f, 40, 52) * (1 - ease(f, 70, 82))                     # good morning
        hands.shape(p, "R", open=hi)
        wave = .16 * math.sin((f - 46) * .55) * hi
        a["head"] = Zt(-.40 * hi) @ a["head"]
        a = motion.touch(p, f, a, r, "R", (-.34 - wave, r.y - .22, 1.72), hi, (-.15 - wave, -.15, 1), (-1, .2, -.6), palm=(-.8, -.6, 0))
        return a, r, Vector((.52, PATH, 0)), -math.pi / 2
    if now == "bath":                                                    # he begins to like it: running, arms wide like wings
        a, r = RUN.on(p, .3 + (f - C["bath"]) / 24, .3, .12)
        glad = ease(f, C["bath"] + 6, C["bath"] + 18)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(p, k, open=glad)
        wing, _ = motion.idle(p, f, 0), 0
        for sd, k in ((1, "L"), (-1, "R")):
            wing["arm." + k], wing["fore." + k] = (sd, .10, .12 + .10 * math.sin(f * .3)), (sd, -.10, .28 + .12 * math.sin(f * .3))
            wing = motion.wrist(p, wing, k, (sd, -.05, .20), (0, -.1, -1))
        wing = {b: wing[b] if b[:-1] in ("arm.", "fore.", "hand.") else a[b] for b in a}
        a = motion.mix(p, (a, r), (wing, r), glad)[0]
        a["head"] = X(-.14 * glad) @ a["head"]
        return a, r, Vector((B + .95, PATH, 0)), -math.pi / 2
    if f < HIT:
        for k in "LR":
            hands.shape(p, k)
        end = RUN.on(p, 2.5, .3, .1)[1].y
        a, r = RUN.on(p, 2.5 - (HIT - f) / 24, .3, .1)
        return primm.clear(p, a), r, STEEL + Vector((0, -.17 + end, 0)), math.pi
    return *splat(f), STEEL + Vector((0, -.14, 0)), math.pi


def splat(f):
    """Flat on the steel, one cheek towards us; he slides down a little, comes off backwards like a plank."""
    t = f - HIT
    a = motion.idle(p, f, 0)
    ring = math.sin(t * 2.0) * math.exp(-t / 6) * .05
    limp = ease(t, 34, 52)
    a["spine"], a["chest"], a["neck"] = X(-.02), X(.02), Quaternion()
    a["head"] = Zt(1.15) @ Yt(.10 * limp) @ X(-.05)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(p, k, open=1 - .5 * limp)
        a["arm." + k], a["fore." + k] = (sd, -.22, .36 - .75 * limp + ring), (sd, -.12, .46 - .95 * limp + ring)
        a = motion.wrist(p, a, k, (sd, -.02, .60 - 1.0 * limp + ring), (0, -1, 0))
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * (.46 - .22 * limp), -.02, -1), (sd * (.42 - .26 * limp), .02, -1), (sd * .75, -.62, -.55)
    return a, Vector((0, 0, .20 - .10 * ease(t, 34, 52)))


see_at = lambda f: {"room": max(1 - ease(f, 34, 46), ease(f, 74, 84)), "bath": 1, "door": 1 - ease(f, HIT - 2, HIT + 1)}[cut(f)]
flat = None
for f in frames:
    now = cut(f)
    a, r, spot, turn = primm_at(f)
    M = p.pose(f, a, r)
    q = Matrix.Rotation(turn, 3, "Z")
    him = spot + q @ Vector((r.x, r.y, 0))
    tip = ease(f, HIT + 56, HIT + 78) ** 2 * 1.35                         # falls back over his heels, out of the picture
    key(p.rig, f, location=spot + (q @ Vector((0, .06 * tip, -.06 * min(tip * 3, 1)))), rotation_euler=(-tip, 0, turn))
    if f == HIT:
        flat = {b: (spot + q @ M[b].translation, spot + q @ (M[b] @ Vector((0, (Vector(p.joints[b][1]) - Vector(p.joints[b][0])).length, 0)))) for b in p.joints}
    # Breakfast stops.
    if now == "room" or f < C["bath"] + 2:
        for i, ((h, sees), (x, y, seat)) in enumerate(zip(family, SEATS)):
            a = motion.idle(h, f, f / 24 + i)
            w = math.radians(seat)
            shock = ease(f, sees, sees + 6)
            d = Matrix.Rotation(-w, 3, "Z") @ (Vector((him.x, him.y, 0)) - Vector((x, y, 0)))
            side = max(-1.25, min(1.25, math.atan2(d.x, -d.y)))
            spoon = .5 + .5 * math.sin(f * .16 + i * 2)
            lean = .16 * shock * (1 - .4 * ease(f, sees + 14, sees + 30))
            glad = ease(f, 62 + 6 * i, 74 + 6 * i) if h in (girl, boy) else 0
            a["spine"], a["chest"] = X(.10 - lean), Zt(side * .35 * shock) @ X(.10 - 1.2 * lean)
            a["head"] = Zt(side * shock) @ X(.22 * (1 - shock) - .06 * shock)
            tall = i < 2
            a, r = extras.seated(h, a, .46)
            if h in (girl, boy):                                         # their chairs are too big: feet dangle
                sw = .25 * math.sin(f * .3 + i)
                a["shin.L"], a["shin.R"] = (.03, -.25 - sw, -1), (-.03, -.25 + sw, -1)
            top = .80 if tall else .79
            for sd, k in ((1, "L"), (-1, "R")):
                hands.shape(h, k, hold=.8 * (k == "R") * (1 - glad))
                rest = Vector((sd * (.20 if tall else .15), -.42 if tall else -.33, top))
                lift = Vector((-.02, -.20 if tall else -.18, 1.17 if tall else 1.0)) if k == "R" and i else None
                goal = rest.lerp(lift, spoon * (1 - shock)) if lift else rest
                if i == 0 and k == "R":                                  # his mug stops half way
                    goal = Vector((-.10, -.30, 1.05))
                if glad:                                                 # the children wave after him
                    goal = goal.lerp(Vector((sd * .24 + .08 * math.sin(f * .7 + sd), -.12, 1.32)), glad)
                up = max(glad, shock * (i == 1))
                if shock and i == 1:
                    goal = goal.lerp(Vector((sd * .07, -.125, 1.13)), shock)      # hands to her cheeks
                a = motion.touch(h, f, a, r, k, goal, 1, (sd * -.1, -1 + .9 * up, .25 + .75 * up), (sd, .3, -.8))
            N = h.pose(f, a, r)
            key(h.rig, f, location=(x, y, 0), rotation_euler=(0, 0, w))
            if i == 0:
                g = N["middle0.R"].translation
                key(mug, f, location=Vector((x, y, 0)) + Matrix.Rotation(w, 3, "Z") @ (g + Vector((.02, -.03, .02))), rotation_euler=(0, .25 * shock * math.sin(f * .9) * (1 - ease(f, 30, 60)), w))
    if now == "bath" or f < 3:
        t = f - C["bath"]
        a = motion.idle(bather, f, f / 24)
        up = ease(t, 6, 14)
        d = him - (TUB + Vector((-.58, 0, 0)))
        side = max(-1.3, min(1.3, math.atan2(d.y, d.x)))
        a["spine"], a["chest"], a["head"] = X(-.42 + .40 * up), X(-.42 + .42 * up), Zt(side * up) @ X(-.20 * (1 - up))
        a, r = extras.seated(bather, a, .14)
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(bather, k, open=up)
            a = motion.touch(bather, f, a, r, k, Vector((sd * .34, -.30, .70)).lerp(Vector((sd * .30, -.32, 1.05)), up), 1, (sd * .2, -.3, 1), (sd, .3, -.8), palm=(0, -1, 0))
        bather.pose(f, a, r)
        key(bather.rig, f, location=TUB + Vector((-.52, 0, .10)), rotation_euler=(0, 0, math.pi / 2))
    key(duck, f, location=TUB + Vector((.34, -.12, .70 + .012 * math.sin(f * .35))), rotation_euler=(.10 * math.sin(f * .3), .08 * math.sin(f * .22), 1.2))
    if now == "room":
        u = ease(f, 1, C["bath"])
        shot(cam, f, lerp((-3.35, -4.0, 1.45), (-3.15, -3.75, 1.40), u), lerp((-1.55, .3, 1.05), (-3.05, .3, 1.05), ease(f, 14, 88)), 28)
    elif now == "bath":
        u = (f - C["bath"]) / (C["door"] - C["bath"])
        shot(cam, f, (-6.7, -3.35, 1.40), lerp((-5.9, .2, 1.05), (-6.7, .2, 1.05), u), 27)
    else:
        k = math.sin((f - HIT) * 2.4) * math.exp(-(f - HIT) / 5) * .07 if f >= HIT else 0
        v = ease(f, HIT + 6, C["stop"])
        shot(cam, f, STEEL + Vector(lerp((-1.95, -3.35, 1.50 + k), (-1.60, -3.05, 1.45 + k), v)), STEEL + Vector((.05, 0, 1.22 + k)), 27)

# ---------- his shape in the steel ----------
SIZE = {"hips": .15, "spine": .13, "chest": .15, "neck": .06, "head": .105, "arm.": .062, "fore.": .055, "hand.": .050, "thigh.": .085, "shin.": .066, "foot.": .055}


def capsules(grow, y):
    """His bones as he hit the door, as flat rounded bars on its face; .09 to the side, so that he covers them for the camera."""
    v, faces = [], []
    for b, (m, n) in flat.items():
        r = SIZE.get(b) or SIZE.get(b[:-1])
        if not r:
            continue
        m, n = Vector((m.x + .09, m.z - .02)), Vector((n.x + .09, n.z - .02))
        d = (n - m).normalized() if (n - m).length > .03 else Vector((0, 1))
        a0, i0 = math.atan2(d.y, d.x), len(v)
        for c, start in ((n, a0 - math.pi / 2), (m, a0 + math.pi / 2)):
            v += [(c.x + (r + grow) * math.cos(start + math.pi * j / 12), y, c.y + (r + grow) * math.sin(start + math.pi * j / 12)) for j in range(13)]
        faces.append(tuple(range(i0, len(v))))
    return v, faces


dent = [kit.mesh("dent rim", capsules(.050, -.0020), kit.flat("dent rim", hexc("#d3d8e2")), False), kit.mesh("dent ink", capsules(.026, -.0035), kit.flat("dent ink", kit.INK), False), kit.mesh("dent", capsules(.0, -.0050), kit.flat("dent in", hexc("#5d6372")), False)]
heart, rays = flat["chest"][0] + Vector((.09, 0, 0)), []
for i in range(22):
    w = math.tau * i / 22 + .13 * math.sin(i * 5)
    d, n = Vector((math.cos(w), 0, math.sin(w))), Vector((-math.sin(w), 0, math.cos(w)))
    r0, r1 = .36, .62 + .30 * ((i * 7) % 5) / 4
    r0 = .74 if abs(math.sin(w)) < .5 else r0
    r1 = max(r1, r0 + .22)
    rays.append([tuple(Vector((heart.x, -.0028, heart.z)) + q) for q in (d * r0 + n * .013, d * r0 - n * .013, d * (r0 + r1) / 2 + n * .03 - n * .013, d * r1, d * (r0 + r1) / 2 + n * .03 + n * .006)])
rays = [r for r in rays if all(.05 < z < 2.22 and abs(x - STEEL.x) < 1.24 for x, _, z in r)]
dent.append(home.patches("dent rays", home.facing(rays, (0, -1, 0)), kit.flat("dent ray", hexc("#4c5160"))))
for o in dent:
    o.visible_shadow = False
    key(o, 1, hide_render=True), key(o, HIT, hide_render=False)

primm.coat(p, 1, C["stop"])
ghost = fx.Phase(p, wall=((A - .004, 0, 0), (-1, 0, 0)))
face = Vector((STEEL.x - .12, -.25, 1.66))
stars, dust, thud = fx.Burst(face, "stars", (-.2, -1, .5), speed=2.0, seconds=1.1), fx.Burst(STEEL + Vector((0, -.12, .25)), "dust", (0, -1, .15)), fx.Burst(STEEL + Vector((0, -1.3, .12)), "dust", (0, -.4, 1), count=16, seed=4)
for f in frames:
    ghost.at(f, see_at(f))
    s.frame_set(f)
    stars.at(f, (f - HIT) / 32, cam), dust.at(f, (f - HIT) / 24, cam), thud.at(f, (f - HIT - 76) / 26, cam)
for h, sees in family + [(bather, C["bath"] + 7)]:
    word = "shocked" if h in (dad, mum, bather) else "unsure"
    h.face.set(sees, **{word: 0}), h.face.set(sees + 4, **{word: 1})
    if word == "unsure":
        h.face.set(62, unsure=1), h.face.set(72, unsure=0)
    for b in (sees - 6, sees + 34):
        h.face.set(b - 2, blink=0), h.face.set(b, blink=1), h.face.set(b + 3, blink=0)
for f, e in ((1, 0), (C["bath"] + 6, 0), (C["bath"] + 14, .8), (C["door"] + 4, .6), (HIT - 1, .6), (HIT, 1), (HIT + 34, 1), (HIT + 44, 0)):
    p.face.set(f, e=e)
for f, u in ((HIT - 1, 0), (HIT, 1), (HIT + 34, 1), (HIT + 42, 0)):
    p.face.set(f, up=u)
jumps(cam, cam.data, p.rig)
sounds.append(("board/fx/slap", HIT + 76, .6))
render(out, C["stop"], sounds, want)
