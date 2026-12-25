"""Scene 14c: blender -b --python scenes/s14a_panic.py -- <out dir> [half] [first-last | frame frame ...]
"The product worked perfectly": robots everywhere, everybody becomes an ITEM: the official with the question, the balloon seller, even a balloon."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from s12a_extras import R, SEAT, STAGE, Matrix, Quaternion, Vector, X, Yt, Zt, away, between, facing, look, pick, put, sit, stance, where
from s14a_army import Army, begin
import hands, kit, mocap, motion, things
from heroes import rtv02
from kit import ball, hexc
from scene import ease, jumps, key, lerp, render, shot, steps

out, want, place = begin(sys.argv, ("lady", "suit", "jumper", "grey", "purple", "seller", "granny"))
C = dict(wide=1, official=61, seller=121, stop=190)
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
army, robot, people = Army(11), rtv02.build(), place["people"]
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.35, -.62, -.70), 3)
rtv02.crisp(robot, sun)
RUN = mocap.Move("16_35")
crowd = [(o, o.location.copy(), o.rotation_euler.z) for o in bpy.data.objects if o.instance_type == "COLLECTION"]
free = [o for o, at, _ in crowd if at.y > -3]         # their owners run about now
for o in free:
    o.hide_render = True
crowd = [c for c in crowd if c[0] not in free]

# cartons: the official in one, the seller and the granny in two more
CART = dict(grey=(Vector((1.30, .95, 0)), R(170)), seller=(Vector((-1.55, 1.05, 0)), R(172)), granny=(Vector((-2.75, .45, 0)), R(160)))
for spot, turn in CART.values():
    c = things.carton(.95, .75, .62, False)
    c.location, c.rotation_euler.z = spot, turn
tag = {n: things.stick(people[n], "ITEM", .30, z=1.27) for n in ("grey", "seller", "granny", "lady")}
card = things.sticker("ITEM")
BALL = Vector((.34, .10, .74))                                            # the red balloon, seen from the fist
HIT, POP = C["official"] + 27, C["seller"] + 36

# balloons of the seller, two of them labelled
line, colours = kit.flat("string", kit.INK), [bpy.data.materials[n] for n in ("flag.r", "flag.y", "flag.b")]
HOLD = CART["seller"][0] + Vector((.34, .36, 1.22))
loons = []
for i, (dx, dy, dz) in enumerate(((.34, .10, .74), (-.12, .16, .86), (.10, -.05, 1.12))):
    e, old = things.hinge(f"loon{i}", HOLD, []), set(bpy.data.objects)
    b = kit.mesh("loon", ball((dx, dy, dz), (.21, .21, .26)), colours[i])
    kit.ink_outline(b, .008)
    kit.mesh("loon string", kit.tube([(dx, dy, dz - .26, .004, .004), (0, 0, 0, .004, .004)], 6, 6), line)
    for o in [o for o in bpy.data.objects if o not in old and not o.parent]:
        o.parent = e
    if i:
        t = things.sticker("ITEM", .24)
        t.parent, t.location, t.rotation_euler = e, (dx, dy + .222, dz - .06), (0, 0, math.pi)
    loons.append(e)

def boxed(h, f, seed):
    """Sits in a carton, knees up; what shows is chest, arms, head."""
    a = motion.idle(h, f, f / 24 + seed)
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k] = (s * .12, -.75, .66), (s * .05, -.10, -1)
    a["spine"], a["chest"] = X(.10), X(.06 + .02 * math.sin(f * .3 + seed))
    return a, Vector((0, .16 if h is not people["grey"] else .06, .26 - h.joints["thigh.L"][0][2]))


def wave(h, f, a, r, seed, much=1.0):
    """Arms up, all fingers spread."""
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(h, k, open=much)
        a = motion.touch(h, f, a, r, k, (s * (.34 + .07 * math.sin(f * .75 + seed)), r.y - .16, 1.74 + r.z + .08 * math.sin(f * .85 + 2 * s + seed)), much, (s * .3, -.1, 1), (s, .1, -.5), palm=(0, -1, 0))
    return a


GONE = (lambda a, b: a.y - b.y)(RUN.on(people["suit"], .3 + 10, .1)[1], RUN.on(people["suit"], .3, .1)[1]) / 10       # metres a second, below 0


def runner(h, f, start, turn, t, seed):
    a, r = RUN.on(h, .3 + max(t, 0) * .95, .1)
    base = RUN.on(h, .3, .1)[1].y
    a = wave(h, f, a, Vector((r.x, 0, r.z)), seed)
    return a, Vector((r.x, r.y - base, r.z)), Vector(start), turn


def person_at(name, f):
    now, n = cut(f), f - C[cut(f)]
    h = people[name]
    if name in CART and (now != "wide" or name != "grey"):
        spot, turn = CART[name]
        W = where(spot, turn)
        a, r = boxed(h, f, len(name))
        if name == "grey":
            back = .06 * ease(f, HIT - 14, HIT - 4) + .10 * math.exp(-(f - HIT) * .2) * (f >= HIT)
            a["spine"] = X(-back) @ a["spine"]
            limp = ease(f, HIT + 8, HIT + 20)
            for s, k in ((1, "L"), (-1, "R")):
                hands.shape(h, k, open=1 - .6 * limp)
                a = motion.touch(h, f, a, r, k, (s * (.36 + .10 * limp), r.y - .16, (1.62 - .54 * limp) + r.z + .05 * math.sin(f * .9 + s) * (1 - limp)), 1, (s * .3, -.3, 1 - 1.2 * limp), (s, .1, -.5))
            a = look(h, a, r, W, between(f, [(1, (2.25, 1.15, 1.8)), (HIT + 8, W @ Vector((0, -.30, .6))), (HIT + 22, (.7, 4.2, 1.35))], 6), 1, 1.1, .1)
        elif name == "seller":                                             # holds the string tight, watches his balloon
            a = motion.touch(h, f, a, r, "R", W.inverted() @ HOLD, 1, (.0, -.1, 1), (-1, .1, -.5))
            hands.shape(h, "R", fist=.95)
            start = math.exp(-(f - POP) * .16) * (f >= POP)
            a["chest"] = X(-.22 * start) @ a["chest"]
            a = motion.touch(h, f, a, r, "L", (.30, r.y - .20, 1.40 + r.z), ease(f, POP, POP + 5), (.3, -.2, 1), (1, .1, -.5), palm=(0, -1, 0))
            a = look(h, a, r, W, between(f, [(1, (-2.6, 1.3, 1.9)), (C["seller"] + 14, HOLD + Vector((.3, 0, .7))), (POP + 14, (-.9, 4.2, 1.3))], 7), 1, 1.0, .1)
        else:
            a = wave(h, f, a, r, 3, .8)
            a = look(h, a, r, W, (-.5, 1.5, 1.6), 1, 1.0, .1)
        return a, r, spot, turn
    if now == "wide":
        go = {"suit": ((-2.2, 1.90, 0), R(92), 0), "jumper": ((3.4, 3.05, 0), R(-88), .2), "purple": ((.60, -2.4, 0), R(180), .1), "grey": ((1.9, -1.7, 0), R(40), .4)}
        if name in go:
            start, turn, late = go[name]
            return runner(h, f, start, turn, n / 24 + late, len(name))
        x, y = SEAT[name]                                                  # the lady stands on her chair
        r = Vector((0, .02, .45 + .03 * abs(math.sin(f * .5))))
        a = stance(h, motion.idle(h, f, f / 24), r, {k: (0, .02, r.z) for k in "LR"})
        a = wave(h, f, a, r, 1)
        return look(h, a, r, where((x, y, 0), facing(x, y)), (-1.5, 1, 1.5), 1, 1.0, .2), r, Vector((x, y, 0)), facing(x, y)
    if name == "suit":
        return runner(h, f, (3.6, -1.9, 0) if now == "official" else (-4.6, -1.9, 0), R(-88) if now == "official" else R(88), n / 24, 2)
    if name == "jumper" and now == "seller":
        return runner(h, f, (1.0, -2.9, 0), R(-90), n / 24, 5)
    return None


def bot_at(f):
    """The one close to the camera sticks the labels on. (aims, root, spot, turn), where the label is."""
    now, n = cut(f), f - C[cut(f)]
    a, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    if now == "official":
        spot = Vector((2.16, 1.50, 0))
        aim, hit = tag_spot["grey"], HIT
    else:
        spot = Vector((-.08, .92, 0))
        aim, hit = HOLD + BALL + Vector((.13, .06, -.10)), POP
    turn = math.atan2(aim.x - spot.x, spot.y - aim.y)
    W = where(spot, turn)
    reach_ = ease(f, hit - 13, hit - 1) * (1 - ease(f, hit + 9, hit + 24))
    draw = ease(f, hit - 26, hit - 15) * (1 - ease(f, hit - 13, hit - 1))
    low = .95 if now == "official" else .10
    a["spine"], a["chest"] = X(low * .5 * (.35 + .65 * reach_)), X(low * .6 * (.35 + .65 * reach_))
    if now == "official":                                                  # the man sits low: bend the knees and step into it
        stoop = ease(f, hit - 24, hit - 1) * (1 - ease(f, hit + 9, hit + 28))
        r += Vector((0, -.16, -.30)) * stoop
        a = stance(robot, a, r, {"L": (0, 0, 0), "R": (0, 0, 0)})
    side = "R"
    rtv02.grip(robot, side, -.5)
    goal = W.inverted() @ aim
    a = motion.touch(robot, f, a, r, side, (-.42, -.62, 1.62), draw, (.1, -.6, .8), (-1, .3, -.4))
    a = motion.touch(robot, f, a, r, side, goal + Vector((0, .02, 0)), reach_, (.1, -1, -.05), (-1, .3, -.2))
    watch = aim if f < POP + 8 or now == "official" else W @ Vector((-.3, -.8, 1.3))     # looks at the empty hand
    a = look(robot, a, r, W, watch, 1, 1.0, 0)
    if now == "seller" and f > POP + 8:
        up = ease(f, POP + 8, POP + 20)
        a = motion.touch(robot, f, a, r, side, (-.25, -.72, 1.45), up, (.2, -.6, .7), (-1, .3, -.6))
    return a, r, spot, turn


W = where(*CART["grey"])
people["grey"].pose(1, *boxed(people["grey"], 1, 4))
g_a, g_r = boxed(people["grey"], 1, 4)
g_a["spine"] = X(-.06) @ g_a["spine"]
g_M = people["grey"].pose(1, g_a, g_r)
tag_spot = {"grey": W @ g_M["chest"] @ people["grey"].rest["chest"].inverted() @ Vector((0, -.17, 1.27))}

#          start                turn        late   arms out
MARCH = {"wide": (((-.30, 3.2, 0), 0, 0), ((3.9, 1.9, 0), R(-12), .5), ((-5.0, -4.9, 0), R(90), .2), ((3.6, -5.2, 0), R(-90), .9), ((-3.5, 3.3, 0), R(-18), .3), ((3.3, 2.9, 0), R(20), .7), ((-.55, -2.4, 0), 0, .2), ((5.6, -1.4, 0), R(-70), .6), ((-5.8, .4, 0), R(25), .1), ((-3.6, -2.2, 0), R(80), .4), ((2.6, -2.9, 0), R(-120), .8)),
         "official": (((.1, -2.9, 0), R(180), 0), ((4.5, -1.10, 0), R(-90), .4), ((-1.2, -5.0, 0), R(90), .2), ((3.6, -6.0, 0), R(-90), .9), ((5.2, -1.2, 0), R(200), .5), ((2.4, -3.0, 0), R(-80), .3), ((-2.6, -2.9, 0), R(75), .6), ((-4.8, -1.0, 0), R(118), .2)),
         "seller": (((-4.3, -1.05, 0), R(90), 0), ((.2, -4.4, 0), R(180), .4), ((-3.2, -5.6, 0), R(60), .2), ((2.6, -5.4, 0), R(-90), .7), ((-6.6, 1.2, 0), R(88), .1), ((2.4, -1.6, 0), R(-85), .5), ((-1.5, -3.5, 0), R(150), .1), ((-5.9, -3.0, 0), R(95), .8))}


def grabbing(seed):
    """Both arms reach forward for the next one."""
    def much(a, r):
        for s, k in ((1, "L"), (-1, "R")):
            up = .55 + .35 * math.sin(seed * 2.1 + s)
            for b in ("arm.", "fore.", "hand."):
                a[b + k] = X(-up * (1.15 if b != "arm." else .8)) @ (a[b + k] if isinstance(a[b + k], Quaternion) else army.master.hang[b + k])
        return a
    return much


for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    for name, h in people.items():
        got = person_at(name, f)
        if not got:
            away(h, f)
            continue
        a, r, spot, turn = got
        M = h.pose(f, a, r)
        put(h, f, spot, turn)
        if name == "seller":
            fist = where(spot, turn) @ M["hand.R"] @ Vector((0, .07, 0))
    for i in range(len(army)):
        if i < len(MARCH[now]):
            start, turn, late = MARCH[now][i]
            army.walk(i, f, start, turn, n / 24 * .9 + late, grabbing(i))
        else:
            army.away(i, f)
    if now == "wide":
        away(robot, f)
    else:
        a, r, spot, turn = bot_at(f)
        M = robot.pose(f, a, r)
        put(robot, f, spot, turn)
        W = where(spot, turn)
        tip = W @ M["hand.R"] @ Vector((0, .20, 0))
    if f in (HIT, POP):                                                    # the hand has to be where the label is
        there = tag_spot["grey"] if f == HIT else fist + BALL
        assert (tip - there).length < .4, f"frame {f}: the hand misses the label by {(tip - there).length:.2f} m"      # the hand itself is .3 long
    # labels
    shown = {"grey": f >= HIT, "seller": True, "granny": True, "lady": False}
    for name, o in tag.items():
        for x in (o, *[c for c in people[name].rig.children if c.name.startswith(o.name + ".")]):
            key(x, f, hide_render=not shown[name])
    held = now == "official" and f < HIT or now == "seller"
    for o in card.children_recursive:
        key(o, f, hide_render=not held)
    if held:
        key(card, f, location=tip + Vector((0, 0, -.07)), rotation_euler=(0, 0, CART["grey"][1] if now == "official" else R(172)))
    for i, e in enumerate(loons):
        key(e, f, location=fist, rotation_euler=(.05 * math.sin(f * .11 + i), .06 * math.sin(f * .13 + 2 * i) - .10 * math.exp(-(f - POP) * .1) * math.sin((f - POP) * .5) * (f >= POP), 0))
        if not i:
            for o in e.children_recursive:
                key(o, f, hide_render=f >= POP)
    for i, (o, at, z) in enumerate(crowd):
        key(o, f, location=at + Vector((0, 0, .08 * abs(math.sin(f * .5 + i)))), rotation_euler=(-.09, .09 * math.sin(f * .6 + i), z + .15 * math.sin(f * .23 + i)))
    look_ = {"wide": lambda: (lerp((.35, 6.7, 2.75), (.15, 6.0, 2.60), u), (0, -.6, .95), 26),
             "official": lambda: (lerp((.35, 4.45, 1.62), (.50, 4.05, 1.55), u), lerp((1.66, .9, 1.26), (1.55, .9, 1.16), u), 32),
             "seller": lambda: (lerp((-1.30, 5.05, 1.62), (-1.25, 4.70, 1.64), u), (-1.05, .8, 1.52), 31)}[now]()
    shot(cam, f, *look_)
    key(sun, f, rotation_euler=Vector((-.35, -.62, -.70)).to_track_quat("-Z", "Y").to_euler())

for i, (name, h) in enumerate(people.items()):
    h.face.set(1, shocked=1)
    for k in range(3):
        motion.blink(h.face, 20 + 7 * i + 60 * k)
people["grey"].face.set(HIT + 12, shocked=1), people["grey"].face.set(HIT + 20, shocked=.25)
for f, g, x in ((1, 1, 0), (HIT + 8, 1, 0), (HIT + 14, 1, -.8), (HIT + 24, 1, .8), (POP - 20, 1, 0), (POP + 12, 1, 0), (POP + 17, 1, -.7), (POP + 24, 1, .7), (POP + 30, 1, 0)):
    rtv02.scan(robot, f, glow=g, spot=x)
jumps(cam, cam.data, sun, robot.rig, *(h.rig for h in people.values()), *(o for m in army.men for o in m.values()))
sounds = [("board/music/fight", 1, .30), ("board/fx/panic", 1, .38, 95), ("board/fx/panic", 96, .28, C["stop"]), ("board/fx/slap", HIT, .9), ("board/14c_0", HIT + 12, 1.0), ("board/fx/slap", POP - 1, .7), ("board/fx/crack", POP, .5, POP + 14), *[("fx/heavy", 6 + 14 * i, .40) for i in range(13)]]
render(out, C["stop"], sounds, want)
