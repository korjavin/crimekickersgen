"""The television advert of scene 1: blender -b --python scenes/s01_advert.py -- <out dir> cook|robot [frame frame ...]
Twenty years ago Lunch Lady gives soup to happy children; today the robot stands in her place and the children are less sure. s01_tv.py shows it on the screen."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, motion, things
from heroes import children, lunchlady, rtv02
from kit import box, flat, hexc, toon
from mathutils import Matrix, Quaternion, Vector
from scene import ease, key, lerp, shot
from sets import lab

out, who, *want = sys.argv[sys.argv.index("--") + 1:]
robot = who == "robot"
STOP = 102 if robot else 62
s = kit.stage(960, 756, bg="#fff3d6")
X = lambda a: Quaternion((1, 0, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
at = lambda p, turn: Matrix.Translation(p) @ Matrix.Rotation(turn, 4, "Z")

# The canteen: a pale wall with a green band, windows, the counter.
T = lambda n, a, b: toon(n, hexc(a), hexc(b))
box("floor", (-5, 5), (-3, 3.2), (-.1, 0), T("floor", "#d9b98c", "#a98a63"), 0)
box("wall", (-5, 5), (3.0, 3.1), (0, 5), flat("wall", hexc("#fff3d6"), glow=True), 0)
box("band", (-5, 5), (2.98, 2.995), (0, 1.25), flat("band", hexc("#bfd6b4"), glow=True), .012)
for i in range(3):
    x = 1.05 + i * .86
    box("window", (x, x + .74), (2.95, 2.97), (1.0, 2.1), flat("sky", hexc("#a9dcf2"), glow=True), .02)
    kit.mesh("tree", kit.ball((x + .4, 2.93, 1.18), (.36, .01, .24)), flat("tree", hexc("#8cbf5e"), glow=True))
    for a, b, c, d in ((x, x + .74, 1.52, 1.56), (x + .35, x + .39, 1.0, 2.1), (x - .05, x + .79, .95, 1.0), (x - .05, x + .79, 2.1, 2.15), (x - .05, x, .95, 2.15), (x + .74, x + .79, .95, 2.15)):
        box("frame", (a, b), (2.90, 2.93), (c, d), flat("frame", hexc("#fffaf0"), glow=True), .006)
logo = kit.picture("logo", (-.30, 2.05), (2.17, 3.07), 2.6, FILM / "things/logo.png")
box("counter", (-3, 3), (-1.05, -.45), (0, .62), T("counter", "#8fb0b8", "#5f7f8a"), .010)
box("counter top", (-3, 3), (-1.10, -.40), (.62, .66), T("counter top", "#f2efe8", "#bdb6b0"), .010)
KETTLE = Vector((-.66, -.78, .66))
pot = lab.pot("pot", .27, .27, KETTLE)
kit.sun((.45, .75, -.7), 3)
cam = kit.camera((-.02, -4.1, 1.45), (-.02, 0, 1.36), 51)

kids = [(children.build(2, uniform=True), (.34, -.12, 0), -1.32), (children.build(4, uniform=True), (.98, .10, 0), -1.15), (children.build(0, uniform=True), (.02, 1.75, 0), -.25), (children.build(3, uniform=True), (1.62, 1.3, 0), -.7)]
bowl = things.give(kids[0][0], things.bowl(), "L", "palm")
cook = rtv02.build() if robot else lunchlady.build()
W = at((-.80, -.02, 0) if robot else (-.86, -.04, 0), .80 if robot else .78)
if robot:
    things.apron(cook)
    spoon = lunchlady.ladle()
else:
    spoon = lunchlady.hold(cook)
steam = fx.Steam(.10, .30, seed=2, count=8)
BOWL = Vector((0, -.055, .394))
GIVE = Vector((-.06, -.28, 1.14))                                      # over the child's bowl


def pour(f):
    """0: over the pot, 1: over the bowl."""
    t = (f + 8) % 100
    return ease(t, 14, 36) * (1 - ease(t, 62, 88))


for f in (map(int, want) if want else range(1, STOP + 1)):
    k = pour(f)
    tip = (KETTLE + Vector((.05, 0, .36))).lerp(GIVE, k) + Vector((0, 0, .10 * math.sin(math.pi * k)))
    goal = tip_ = W.inverted() @ tip
    if robot:
        a = {**cook.hang}
        turn = Matrix(((-.80, .45, -.45), (0, 0, 0), (0, 0, 0)))        # the handle rises toward his hand
        up = Vector((.80, 0, -.60)).normalized()                       # from the hook to the bowl, in the picture
        front = (Vector((0, 0, 1)) - up * up.z).normalized()           # the bowl opens upward
        spin = Matrix((up.cross(front) * -1, -front, up)).transposed()
        if spin.determinant() < 0:
            spin = Matrix((up.cross(front), -front, up)).transposed()
        tilt = Quaternion(up, 1.0 * ease(k, .85, 1))
        spin = tilt.to_matrix() @ spin
        key(spoon, f, location=tip - spin @ BOWL)
        spoon.rotation_mode = "QUATERNION"
        key(spoon, f, rotation_quaternion=spin.to_quaternion())
        hold = W.inverted() @ (tip - up * .30)
        rtv02.grip(cook, "R", 1), rtv02.grip(cook, "L", .2)
        a["head"] = Zt(-.10 + .15 * k) @ X(.10)
        a = motion.touch(cook, f, a, Vector(), "R", hold + Vector((0, -.05, 0)), 1, (.35, -1, -.25), (-1, .2, -.6))
        a = motion.touch(cook, f, a, Vector(), "L", (.34, -.52, 1.02), 1, (0, -1, 0), (1, .3, -.6))
        cook.pose(f, a, Vector())
        rtv02.scan(cook, f, glow=1, spot=.5 * math.sin(f * .12))
    else:
        a, r = motion.idle(cook, f, f / 24, 1.1), Vector()
        a["chest"], a["head"] = X(.12), Zt(.12 * (1 - k)) @ X(.16 + .05 * math.sin(f * .2)) @ Quaternion((0, 1, 0), .10)
        carry = math.sin(math.pi * k)
        for _ in range(4):
            b = motion.touch(cook, f, a, r, "R", goal, 1, (0, -.9, -.45 + .5 * carry), (-1, .1, .2), palm=(1, 0, 0))
            cook.rig.location, cook.rig.rotation_euler = (0, 0, 0), (0, 0, 0)
            cook.pose(f, b, r)
            bpy.context.view_layer.update()
            goal = goal + (tip_ - spoon.matrix_world @ BOWL)
        a = motion.touch(cook, f, b, r, "L", W.inverted() @ Vector((-.30, -.62, .99)), .9, (-.3, -1, -.3), (.9, .3, -.8), palm=(0, 0, -1))
        cook.pose(f, a, r)
        cook.face.set(f, one=0, a=.55 + .25 * math.sin(f * .5), blink=.35)                         # a laughing cook
    key(cook.rig, f, location=W.translation, rotation_euler=W.to_euler())
    for i, (h, p, turn) in enumerate(kids):
        t = f / 24 + i * .7
        a = motion.idle(h, f, t)
        look = {0: X(-.34), 1: X(-.16) @ Zt(-.1)}.get(i, X(0))
        a["head"] = look @ Quaternion((0, 1, 0), .07 * math.sin(t * 3))
        if i == 0:
            a["chest"] = X(.06 + (-.16 if robot else 0))
            low = -.03 * ease(k, .8, 1)                                # the bowl sinks a little under the soup
            hands.shape(h, "L", open=.6), hands.shape(h, "R", open=.5)
            a = motion.touch(h, f, a, Vector(), "L", (.045, -.42, .80 + low), 1, (-.5, -1, .1), (1, .2, -1), palm=(0, 0, 1))
            a = motion.touch(h, f, a, Vector(), "R", (-.055, -.36, .85 + low), 1, (.4, -1, .1), (-1, .2, -1), palm=(1, 0, .4))
        elif not robot:
            a = children.cheer(h, t, "R" if i == 1 else "LR" if i == 2 else "L")
        hop = abs(math.sin(t * 5)) * .03 * (not robot and i > 0)
        h.pose(f, a, Vector((0, .05 if robot and i == 1 else 0, hop)))
        key(h.rig, f, location=p, rotation_euler=(0, 0, turn))
        h.face.set(f, unsure=float(robot), laugh=0 if robot else float(i and math.sin(t * 2) > .3))
    steam.at(f, .6, KETTLE + Vector((-.15, -.05, .27)))
    if want:
        kit.shoot(f"{out}/{who}_{f:04d}.png", f)
if not want:
    s.frame_start, s.frame_end = 1, STOP
    s.render.filepath = f"{out}/{who}_"
    bpy.ops.render.render(animation=True)
