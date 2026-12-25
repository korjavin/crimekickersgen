"""Film two, scene 2, the news: blender -b --python scenes/s202_news.py -- <out dir> <sea|stripe> [half] [first-last | frame frame ...]
sea (202a, 202aa): a harbour far away at dusk; thousands of robots walk down a ramp into the sea; one of them close, up to its waist in the water.
stripe (202b): its lid half under water; in the amber stripe four small dark figures appear, one after the other: Tiebi, Windman, Primm, Pho-boman.
Everything is a television picture: sign, LIVE and a band hang in front of the camera."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import kit
from heroes import rtv02
from kit import hexc
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from s07_people import X
from s09_common import cutter, parse, put, span
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour
from sets.vehicles import letters
from two_army import March, without

out, part, half, want = parse(sys.argv, ("sea", "stripe"))
SEA = part == "sea"
C = dict(rows=1, waist=128, stop=203) if SEA else dict(stripe=1, stop=121)
s = kit.stage(night=harbour.LOOK["news"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = harbour.build("news")
army = place["army"]
frames, (cut, along) = span(want, C["stop"] - 1), cutter(C)
robot = rtv02.build()
march = March(robot, army.speed)
rtv02.crisp(robot, place["sun"])
cam = kit.camera((-39, -38, 2.2), (-26, -4, -.3), 27)
cam.data.clip_start, cam.data.clip_end = .02, 1500
START = Vector((0, -34 + 2.7 * (6 if SEA else 1), 0))                      # his place among the others at second 0
hole = without(army, lambda x, y: abs(x) < (4 if y < START.y - .1 else 1) and y < START.y + .3, copy=True)      # the same army without the ones between him and us


# ---------- the television ----------
def screen(lens):
    """Flat plates 12 cm before the camera, so that no wave comes through: x -1..1 and z -.5625..5625 are the edges of the picture."""
    k = 18 / lens
    root = bpy.data.objects.new("screen", None)
    bpy.context.collection.objects.link(root)
    F = lambda c: kit.flat("screen" + c, hexc(c), glow=True)

    def plate(pts, c, y):
        o = kit.mesh("screen.plate", ([(x, y, z) for x, z in pts], [tuple(range(len(pts)))]), F(c), False)
        o.parent, o.visible_shadow = root, False
    slab = lambda x0, x1, z0, z1, lean=.02: [(x0, z0), (x1, z0), (x1 + lean, z1), (x0 + lean, z1)]
    plate(slab(-1.1, 1.1, -.60, -.455, 0), "#1c2f78", 0)
    plate(slab(-1.1, 1.1, -.455, -.443, 0), "#e23a34", 0)
    for i in range(3):
        plate(slab(-.955 + .035 * i, -.935 + .035 * i, -.525, -.48, .025), "#ffffff", -.002)
    plate(slab(-.955, -.60, .395, .505), "#c9242c", 0)
    plate(slab(.725, .93, .420, .500), "#c9242c", 0)
    ball = [(-.895 + .036 * math.cos(math.tau * i / 28), .450 + .036 * math.sin(math.tau * i / 28)) for i in range(28)]
    plate(ball, "#ffffff", -.002)
    for q in (0, 1):                                                        # lines of the little globe
        plate([(-.895 + (.036 if q else .0035) * a, .450 + (.0035 if q else .036) * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "#c9242c", -.004)
    for text, w, x, z in (("NEWS", .20, -.745, .450), ("LIVE", .115, .848, .460)):
        o = letters("screen." + text, text, w, "*#ffffff", .001, root)
        o.location, o.visible_shadow = (x, -.006, z), False
    root.parent, root.matrix_local = cam, Matrix.Translation((0, 0, -.12)) @ Matrix.Scale(.12 * k, 4) @ Matrix.Rotation(-math.pi / 2, 4, "X")
    return root


LENS = dict(rows=27, waist=34, stripe=50)
screens = {k: screen(LENS[k]) for k in C if k != "stop"}


# ---------- four figures in the stripe ----------
def figures():
    """Flat shapes about 9 cm high laid on the amber strip. Coordinates in figure heights: x, z 0..1."""
    arc = lambda x, z, r, a=0, b=360, q=1.0, n=22: [(x + r * math.cos(math.radians(a + (b - a) * i / n)), z + q * r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    trunk = lambda w: [(-w, 0), (w, 0), (w, .16), (w * .72, .31), (.09, .37), (-.09, .37), (-w * .72, .31), (-w, .16)]
    curls = [p for i in range(9) for p in arc(.27 * math.cos(math.radians(-20 + 27.5 * i)), .67 + .23 * math.sin(math.radians(-20 + 27.5 * i)), .10, n=10)]
    spikes = [(.17, .55), (.27, .74), (.18, .74), (.22, .93), (.10, .85), (.05, 1.0), (-.03, .87), (-.13, .98), (-.13, .82), (-.26, .84), (-.18, .70), (-.17, .55)]
    sword = lambda k: [(k * x, z) for x, z in ((.15, .30), (.37, .80), (.43, .77), (.21, .27))]
    guard = lambda k: [(k * x, z) for x, z in ((.23, .63), (.41, .55), (.43, .60), (.25, .68))]
    return [[trunk(.36), arc(0, .57, .185, q=1.15), arc(.02, .80, .27, q=.42), arc(.06, .94, .03)],
            [trunk(.46), arc(0, .58, .21, q=1.1), arc(0, .70, .24), *[curls[i * 11:i * 11 + 11] for i in range(9)]],
            [trunk(.32), arc(0, .56, .165, q=1.2), spikes, sword(1), sword(-1), guard(1), guard(-1)],
            [trunk(.44), arc(0, .60, .34), arc(0, .93, .10, q=.7), arc(.36, .58, .10, q=1.3), arc(-.36, .58, .10, q=1.3)]]


def strip_figures():
    strip = robot.scan
    tree = BVHTree.FromPolygons([v.co for v in strip.data.vertices], [p.vertices for p in strip.data.polygons])
    zs = [v.co.z for v in strip.data.vertices if v.co.y < 0]
    low, high = min(zs), max(zs)
    dark, made, tall = kit.flat("figure", hexc("#3a1c10"), glow=True), [], (high - low) * .90
    for i, shapes in enumerate(figures()):
        v, f = [], []
        for shape in shapes:                                                # cut into a fan so that it follows the round strip
            c = Vector((sum(p[0] for p in shape) / len(shape), sum(p[1] for p in shape) / len(shape)))
            rows = [[c.lerp(Vector(p), q) for p in shape] for q in (.002, .5, 1)]
            n, base = len(shape), len(v)
            for row in rows:
                for p in row:
                    x, z = (i - 1.5) * tall * 1.30 + p.x * tall, low + (high - low) * .05 + p.y * tall
                    hit = tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]
                    v.append((x, hit.y - .0025, z))
            f += [(base + r * n + j, base + r * n + (j + 1) % n, base + (r + 1) * n + (j + 1) % n, base + (r + 1) * n + j) for r in range(2) for j in range(n)]
        o = kit.mesh(f"figure{i}", (v, f), dark, False)
        o.visible_shadow = False
        robot.skin(o, ["head"])
        made.append(o)
    return made


if SEA:
    SEES = []
else:
    LINE = 8
    SEES = [LINE + n for n in (20, 32, 44, 56)]
    four = strip_figures()
foam = bpy.data.objects["harbour.ring"]                                    # the ring of foam round him where he breaks the water
foam = foam.copy()
bpy.context.collection.objects.link(foam)
foam.visible_shadow = False

for f in frames:
    now, u = cut(f), along(f)
    sec = 1 + f / 24
    if now == "rows":
        army.at(f, sec, 0, 0, 0, 0)
        eye, target = lerp((-38.6, -39.5, 2.5), (-38.2, -37.5, 2.3), u), (-25, -4, -.6)
    elif now == "waist":                                                   # he comes to us, up to the waist, then to the chest
        sec = 1 + (f - C["waist"]) / 24
        army.at(f, sec, 0, 0, 0, 0)
    else:
        sec = 1 + f / 24 * .55
        army.at(f, sec, 0, 0, 0, 0)
    a, r, gone = march.at(sec)
    y = START.y - gone
    if now == "stripe":                                                     # deep: only the lid is above the water
        r, r.z = Vector((r.x, r.y, 0)), .4 * r.z
        floor = harbour.WATER - 1.91
        a["head"] = X(-.02) @ a["head"]
    else:
        floor = harbour.ground(0, y, "news")
    put(robot, f, a, r, Vector((0, y, floor)), 0)
    if now == "waist":
        eye, target = (.55, START.y - 7.9, harbour.WATER + .90), (.10, START.y - 2, harbour.WATER + .56)
    if now == "stripe":
        eye, target = (.06, y - lerp((2.1,), (.86,), ease(f, 1, SEES[1] + 8))[0] + .0006 * f, harbour.WATER + .17), (0, y - .3, harbour.WATER + lerp((.12,), (.062,), ease(f, 1, SEES[1] + 8))[0])
    for o, on in ((army.body, now == "rows"), (hole, now != "rows"), (foam, now != "rows")):
        key(o, f, hide_render=not on)
    key(robot.rig, f, scale=(1, 1, 1) if now != "rows" else (.001,) * 3)
    puls = (1.0 if now == "waist" else .72) * (1 + .06 * math.sin(f * .3))
    key(foam, f, location=(0, y, harbour.WATER + .012), scale=(puls, puls * (.8 if now == "waist" else 1), 1))
    rtv02.scan(robot, f, glow=1, spot=0 if not SEA else .8 * math.sin(f * .12), point=0)
    if not SEA:
        rtv02.scan(robot, f, spot=lerp((-1.2,), (1.2,), ease(f, 4, SEES[0] + 4))[0] if f < SEES[0] + 4 else 5)        # the light searches, then the strip is even
        for o, at in zip(four, SEES):
            key(o, f, hide_render=f < at or at + 2 <= f < at + 4)            # flickers once as it appears
    for k, root in screens.items():
        for o in root.children_recursive:
            key(o, f, hide_render=k != now)
    shot(cam, f, eye, target, LENS[now])
jumps(cam, cam.data, robot.rig)

if SEA:
    sounds = [("board/music/two_news", 1, .30), ("board/fx/sea", 1, .55), ("board/fx/sea", 110, .55), ("board/202a_0", 9, 1.0), ("fx/heavy", C["waist"] + 10, .5), ("fx/heavy", C["waist"] + 27, .5), ("fx/heavy", C["waist"] + 45, .5), ("fx/heavy", C["waist"] + 62, .5)]
else:
    sounds = [("board/fx/sea", 1, .5), ("board/202b_0", LINE, 1.0), *[("fx/blip", n, .45) for n in SEES]]
render(out, C["stop"] - 1, sounds, want)
