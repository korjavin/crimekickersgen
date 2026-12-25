"""Scene 12, the first part (12a to 12c): blender -b --python scenes/s12a_hall.py -- <out dir> [half] [first-last | frame frame ...]
The seat for DAD; the rule "sticker, item, box"; the doors fly open: the four, Marcel with the sticker on his chest. s12.py goes on from here."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s12a_extras import R, ROW, SEAT, STAGE, Quaternion, Vector, X, Yt, Zt, away, begin, between, facing, look, pick, put, sit, stance, swing, talk_time, to, where
import bpy
import hands, kit, mocap, motion, things
from heroes import boss, daughter, phoboman, primm, rtv02, tiebi, windman
from scene import ease, jumps, key, lerp, render, shot, steps

out, want, place = begin(sys.argv, ("lady", "suit", "beige", "green", "purple"))
C = dict(seat=1, slap=145, rule=170, robot=278, clap=392, doors=446, dad=542, seen=632, stop=684)
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
people = place["people"]
dad, girl, chief, robot, wind, blob = tiebi.build(), None, boss.build(), rtv02.build(), windman.build(), phoboman.build()
knight = primm.build()
girl = daughter.build()
spin = windman.hold(wind)
things.stick(dad, "T-04")
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
WALK, STAND = mocap.Move("02_01"), mocap.Move("19_08")
A, B = CYCLE = WALK.cycle()
WALK.cycle = lambda start=0.0: CYCLE

# ---------- the stage: boss, dummy, robot, box, button ----------
CHIEF, DUMMY, BOT = Vector((-1.22, 6.02, STAGE)), Vector((-.55, 5.86, STAGE)), Vector((.12, 6.62, STAGE))
BOX = Vector((1.35, 6.0, STAGE))
SAY, SLAP, ON = C["slap"] + 32, C["slap"] + 13, C["robot"]               # boss speaks, his hand hits the dummy, robot starts
GOAL = Vector((1.13, 5.99, 0))                                           # where the dummy goes down
place["box"].location = BOX
dummy, card = things.dummy(), things.sticker("ITEM", .234)
mark = next(o for o in dummy.children_recursive if o.name.startswith("things.dummy.sticker"))
desk = kit.box("console", (-.19, .19), (-.16, .16), (0, .34), kit.toon("console", kit.hexc("#5b5d68")))
desk.location = (1.95, 5.33, STAGE)
desk.visible_shadow = False
alarm = things.button("ALL")
alarm.location = desk.location + Vector((0, 0, .34))


def chief_at(f):
    n = f - C["rule"]
    a, r = STAND.at(chief, 4 + f / 24 * .8)
    a, r = motion.calm(chief, a, 1), Vector((r.x * .3, r.y * .3, r.z))
    W = where(CHIEF, .10)
    chest = W.inverted() @ (DUMMY + Vector((.05, -.135, 1.155)))
    s0 = C["slap"]
    show = Vector((.42, -.50, 1.62))                                      # the sticker held up for everybody
    back = 1 - ease(f, SLAP + 6, SLAP + 15)
    say = lambda t: SAY + t
    # one hand: shows the sticker, slaps it on; then points: sticker, box, and wags a finger
    p = between(f, [(s0, show), (SLAP - 7, show + Vector((-.02, .04, .10))), (SLAP - 3, chest)], 4)
    hands.shape(chief, "L", open=.8 * back, point=1 - back)
    if f < SLAP + 15:
        lean = ease(f, SLAP - 5, SLAP)
        r = r + Vector((.10, -.02, -.01)) * lean * back
        if n < 0:                                                         # only in the close picture, his legs do not show
            a.update(motion.planted(chief, r))
        a["chest"] = Yt(.24 * lean * back) @ Zt(.24 * lean * back) @ (a["chest"] if isinstance(a["chest"], Quaternion) else Quaternion())
        a = motion.touch(chief, f, a, r, "L", p, max(back, .0), lerp((.2, -.2, 1), (1, .1, .15), ease(f, SLAP - 6, SLAP - 2)), (.6, .3, -1), palm=(0, 1, 0))
    sees = ease(f, say(14), say(19)) * (1 - ease(f, say(29), say(34)))
    far = ease(f, say(34), say(41)) * (1 - ease(f, say(56), say(62)))
    no = ease(f, say(62), say(68)) * (1 - ease(f, say(104), say(114)))
    if sees:
        a = motion.touch(chief, f, a, r, "L", chest + Vector((-.13, -.10, .04)), sees, (1, .1, .02), (.6, .3, -1), palm=(0, 0, -1))
    if far:
        a = motion.touch(chief, f, a, r, "L", (.80, -.34, 1.42), far, (1, -.1, 0), (.6, .3, -1), palm=(0, 0, -1))
    if no:
        a = motion.touch(chief, f, a, r, "L", (.34 + .09 * math.sin((f - SAY) * .75), -.42, 1.76), no, (.12 * math.sin((f - SAY) * .75), -.1, 1), (.8, .1, -1), palm=(0, -1, 0))
    proud = ease(f, ON + 92, ON + 100)                                    # arms wide: applause, please
    for sd, k in ((1, "L"), (-1, "R")):
        if proud:
            hands.shape(chief, k, open=proud)
            a = motion.touch(chief, f, a, r, k, (sd * .62, -.35, 1.52), proud, (sd * .8, -.3, .5), (sd * .5, .3, -1), palm=(0, -.4, 1))
    aim = between(f, [(1, (0, -2, 1.6)), (SLAP - 8, DUMMY + Vector((0, 0, 1.2))), (say(4), (0, -2, 1.5)), (say(16), DUMMY + Vector((0, 0, 1.2))), (say(32), BOX + Vector((0, 0, .6))), (say(52), (.4, -2, 1.5)), (ON + 6, DUMMY + Vector((0, 0, 1.2))), (ON + 48, BOX + Vector((0, 0, .9))), (ON + 90, (0, -3, 1.5))], 8)
    a = look(chief, a, r, W, aim, 1, 1.0, .25)
    a["head"] = a["head"] @ X(.05 * math.sin(f * .5) * (SAY < f < SAY + 95))
    return a, r, CHIEF, .10


TURN0, TURN1 = to(BOT, DUMMY), to(BOT, GOAL)
WAIST = 1.0
SLAM = ON + 89


def dummy_at(f):
    n = f - ON
    up, over, down = ease(n, 27, 41), ease(n, 40, 60), ease(n, 61, 74)
    a, b = to(BOT, DUMMY), to(BOT, GOAL)
    t = a + (b - a) * over
    far = (DUMMY - BOT).xy.length * (1 - over) + (GOAL - BOT).xy.length * over
    p = BOT + Vector((math.sin(t) * far, -math.cos(t) * far, 0))
    shake = .02 * math.sin(n * 1.4) * up * (1 - down)
    return Vector((p.x, p.y, STAGE + .66 * up - 1.46 * down)), Vector((shake, shake * .6, .10 + .5 * over)), over, down


def bot_at(f):
    n = f - ON
    at, _, over, down = dummy_at(f)
    a, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    turn = TURN0 * ease(n, 0, 14) if n < 40 else TURN0 + (TURN1 - TURN0) * over
    tread = lambda t0, t1, k: max(0, math.sin((n - t0) / (t1 - t0) * math.tau + (0 if k == "L" else math.pi))) if t0 < n < t1 else 0
    r.z -= .015 * (tread(0, 14, "L") + tread(40, 60, "R"))
    a = stance(robot, a, r, {k: (0, 0, .07 * (tread(0, 14, k) + tread(40, 60, k)), 0, 0) for k in "LR"})
    W = where(BOT, turn)
    hold = ease(n, 14, 26) * (1 - ease(n, 71, 76))
    bow = .30 * ease(n, 12, 26) * (1 - .6 * ease(n, 28, 42)) + .28 * down
    a["spine"], a["chest"] = X(.45 * bow), X(.55 * bow)
    a["head"] = Zt(TURN0 * .8 * ease(f, C["rule"] + 24, C["rule"] + 40) * (1 - ease(n, 0, 14))) @ X(.10 + .25 * down)
    grip = at + Vector((0, 0, WAIST))
    side = Vector((math.cos(turn), math.sin(turn), 0))
    for sd, k in ((1, "L"), (-1, "R")):
        rtv02.grip(robot, k, -ease(n, 10, 18) * (1 - ease(n, 24, 28)) + .35 * ease(n, 24, 28) * (1 - down))
        if hold:
            a = motion.touch(robot, f, a, r, k, W.inverted() @ (grip + side * sd * .19 + (at - BOT) * Vector((1, 1, 0)) * .06), hold, (-sd * .10, -1, .02), (sd * .5, .3, -1))
    push = ease(n, 73, 79) * (1 - ease(n, 92, 104))                        # his left hand brings the lid over
    if push:
        edge = place["lid"].matrix_local
        q = lid_angle(f)
        top = BOX + Vector((-.36, .36 - math.cos(q) * .55 - .13 * math.sin(q), .58 - math.sin(q) * .55 + .13 * math.cos(q)))
        a = motion.touch(robot, f, a, r, "L", W.inverted() @ top, push, (.1, -1, -.25), (1, .2, -.6))
    return a, r, BOT, turn


def lid_angle(f):
    n = f - ON
    return R(-105) * (1 - ease(n, 77, 89) ** 1.6) - R(4) * math.exp(-max(n - 89, 0) * .4) * (n > 89) * abs(math.sin(n))


# ---------- the four at the doors ----------
FOUR = dict(wind=(wind, 1.42, 0), dad=(dad, .48, .3), knight=(knight, -.48, .55), blob=(blob, -1.42, .1))
gone = lambda h, t: WALK.on(h, A, .6, .05)[1].y - WALK.on(h, A + t, .6, .05)[1].y


def when(h, way):
    """Seconds after which this hero has walked `way` metres: feet do not slide, the row keeps together."""
    lo, hi = 0.0, 9.0
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gone(h, mid) < way else (lo, mid)
    return lo


def style(h, a):
    return windman.carry(h, a) if h is wind else primm.clear(h, a) if h is knight else a


HALT = C["dad"] + 62                                                     # in the second picture they stand, then Marcel goes on alone
def four_at(name, f):
    h, x, phase = FOUR[name]
    if f < C["dad"]:
        way = (f - C["doors"]) / 24 * 1.12
        a, r = WALK.on(h, A + when(h, way), .6, .05)
        base = WALK.on(h, A, .6, .05)[1].y
        a = style(h, motion.calm(h, a, .25) if h is dad else a)
        return a, Vector((r.x, r.y - base, r.z)), Vector((x, -8.75, 0)), math.pi
    n = f - C["dad"]
    spot, turn = Vector((x, -5.1 - .25 * abs(x), 0)), math.pi
    if h is dad and f >= HALT:
        t = (f - HALT) / 24
        a, r = WALK.on(h, A + t * 1.05, .6, .05)
        r = Vector((r.x, r.y - WALK.on(h, A, .6, .05)[1].y, r.z))
        a = motion.mix(h, (motion.idle(h, f, f / 24), Vector((0, r.y, 0))), (motion.calm(h, a, .2), r), ease(f, HALT, HALT + 7))
        return a[0], a[1], spot, turn
    a, r = STAND.at(h, 1.2 + phase * 4 + n / 24 * .8, .03)
    a, r = motion.calm(h, a, 1), Vector((r.x * .3, r.y * .3, r.z))
    W = where(spot, turn)
    a = style(h, a)
    if h is dad:                                                          # looks at the sticker, smooths it flat, looks ahead
        smooth = ease(n, 8, 18) * (1 - ease(n, 46, 56))
        down = ease(n, 4, 12) * (1 - ease(n, 36, 44))
        a = look(h, a, r, W, between(f, [(1, (0, 5.5, 2.0)), (C["dad"] + 40, (.0, 5.5, 1.95))]))
        a["head"] = X(.62 * down) @ a["head"]
        a["chest"] = X(.05 * down - .06 * ease(n, 40, 48)) @ a["chest"]
        slide = -.02 + .13 * math.sin(max(0, min(1, (n - 20) / 22)) * math.pi * 2)
        hands.shape(h, "R", open=.35 * smooth)
        a = motion.touch(h, f, a, r, "R", (slide + .06, r.y - .195, 1.32), smooth, (1, -.05, .22), (-1, -.25, -.7), palm=(0, 1, 0))
        fist = ease(n, 46, 56)
        hands.shape(h, "L", fist=.8 * fist)
    else:                                                                 # the others look at him, then nod
        nod = .16 * math.sin(max(0, min(1, (n - 44 - 4 * phase) / 12)) * math.pi)
        a = look(h, a, r, W, between(f, [(1, (0, 5.5, 1.8)), (C["dad"] + 6 + int(phase * 8), (.48, -5.2, 1.6)), (C["dad"] + 66, (.4, 0, 1.6))]), 1, .95, .2)
        a["head"] = a["head"] @ X(nod)
    return a, r, spot, turn


# ---------- the front row ----------

def girl_at(f):
    now, n = cut(f), f - C[cut(f)]
    W = where((ROW["girl"], -.4, 0), facing(ROW["girl"]))
    seat = Vector((ROW["dad"], -.4, 0))
    pat = {"seat": ease(n, 14, 28) * (1 - ease(n, 58, 72)), "clap": .0}.get(now, 0)
    a, r = sit(girl, f, 1.3)
    kick = .16 * math.sin(f * .16) * (1 if now == "seat" else 0)
    for sd, k in ((1, "L"), (-1, "R")):                                   # her feet do not reach the floor
        a["shin." + k] = Vector((sd * .04, -.22 + sd * kick, -1))
    a["spine"], lean = Yt(.42 * pat) @ a["spine"], Yt(.30 * pat)
    if now == "seat":
        aim = between(f, [(1, seat + Vector((0, .1, .75))), (66, (ROW["girl"] + 1.6, -4.5, 1.5)), (106, (-.8, 6, 1.6))], 14)
        much = 1
    elif now == "clap":
        aim, much = between(f, [(1, (-.8, 6, 1.7)), (C["clap"] + 8, seat + Vector((0, .1, .75))), (C["clap"] + 30, (-.3, -7, 1.5))], 9), 1
    elif now == "doors":
        aim, much = Vector((.3, -6, 1.4)), 1
    else:
        aim, much = between(f, [(1, (.3, -5, 1.5)), (C["seen"] + 12, (.2, -2.4, 1.55))], 30), 1
    a = look(girl, a, r, W, aim, much, 1.45 if now != "seat" else 1.3, .55)
    a["chest"] = lean @ a["chest"]
    r.x += .16 * pat                                                      # she slides over to the other chair
    if pat:                                                               # straightens the paper
        spot = W.inverted() @ (place["sign"].matrix_world @ Vector((.10, -.012, .10)))
        hands.shape(girl, "L", open=.5 * pat)
        tap = .02 * max(0, math.sin(n * .5)) * (30 < n < 58)
        a = motion.touch(girl, f, a, r, "L", spot + Vector((0, -.012 - tap, 0)), pat, (.75, .5, .25), (.3, -.2, -1), palm=(0, 1, 0))
    if now == "seen":                                                     # up from the chair
        rise = ease(n, 26, 46)
        r = r * (1 - rise) + Vector((0, -.30 * rise, 0))
        a = stance(girl, a, r, {"L": (0, -.30), "R": (0, -.30)})
        for sd, k in ((1, "L"), (-1, "R")):
            a = motion.touch(girl, f, a, r, k, (sd * .06, r.y - .18, .86 + r.z), ease(n, 6, 18) * (1 - rise), (-sd * .5, -.1, .8), (sd, 0, -.8), palm=(0, 1, 0))
    return a, r, Vector((ROW["girl"], -.4, 0)), facing(ROW["girl"])


def guest_at(name, f):
    """The buyers: polite, then pleased, then curious."""
    i = list(people).index(name)
    now, n = cut(f), f - C[cut(f)]
    h, (x, y) = people[name], SEAT[name]
    W = where((x, y, 0), facing(x, y))
    applaud = ease(f, ON + 94 + 3 * i, ON + 102 + 3 * i) * (1 - ease(f, C["clap"] + 38 + 4 * i, C["clap"] + 48 + 4 * i))
    a, r = sit(h, f, i * 1.7, applaud)
    aim = between(f, [(1, (.2 * i, 6, 1.8)), (C["clap"] + 14 + 6 * i, (x + (.8 if i % 2 else -.8), -.2, 1.1)), (C["clap"] + 30 + 2 * i, (0, 6, 1.8)), (C["doors"] + 9 + 4 * i, (.2, -7, 1.6))], 9)
    a = look(h, a, r, W, aim, 1, 1.45 if now in ("doors", "seen") else .8, .5 if f > C["doors"] else .2)
    a["head"] = a["head"] @ X(.07 * math.sin(f * .35 + i) * (now == "clap" and n < 30))
    return a, r, Vector((x, y, 0)), facing(x, y)


crowd = [(o, o.location.copy(), o.rotation_euler.z, math.copysign(1, o.location.x)) for o in bpy.data.objects if o.instance_type == "COLLECTION"]
SHOW = dict(seat=("row",), slap=("stage",), rule=("stage",), robot=("stage",), clap=("row",), doors=("row", "four"), dad=("four",), seen=("row", "four"))
for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    stage, row, four = ("stage" in SHOW[now]), ("row" in SHOW[now]), ("four" in SHOW[now])
    for h, at, seen in ((chief, chief_at, stage), (robot, bot_at, stage), (girl, girl_at, row)):
        if not seen:
            away(h, f)
            continue
        a, r, spot, turn = at(f)
        M = h.pose(f, a, r)
        put(h, f, spot, turn)
        if h is chief:
            hand = where(spot, turn) @ M["hand.L"]
    for name, h in people.items():
        a, r, spot, turn = guest_at(name, f)
        h.pose(f, a, r)
        put(h, f, spot, turn)
    for name in FOUR:
        h = FOUR[name][0]
        if not four or C["doors"] <= f < C["doors"] + 6:                  # behind shut doors: only their shadows would show
            away(h, f)
            continue
        a, r, spot, turn = four_at(name, min(f, C["seen"] - 1)) if now == "seen" else four_at(name, f)
        h.pose(f, a, r)
        put(h, f, spot, turn)
    key(spin, f, rotation_euler=(0, R(13 * f), 0))
    for i, (o, spot, z, sd) in enumerate(crowd):                          # the still guests breathe; at the bang they shift round on their chairs
        t = ease(f, C["doors"] + 10 + i % 5 * 2, C["doors"] + 19 + i % 5 * 2) * (now == "doors")
        key(o, f, location=spot + Vector((0, 0, .04 * math.sin(math.pi * t))), rotation_euler=(.015 * math.sin(f * .05 + i * 2.1), 0, z + .85 * sd * t + .04 * math.sin(f * .031 + i * 1.3)))
    # dummy, sticker, lid
    at, tip, _, _ = dummy_at(f)
    key(dummy, f, location=at, rotation_euler=tip)
    held = now == "slap" and f < SLAP
    if held:
        t = ease(f, SLAP - 4, SLAP - 1)
        p = hand @ Vector((0, .17, 0)) + Vector((.05, -.02, -.02))
        key(card, f, location=p.lerp(DUMMY + Vector((0, -.125, 1.13)), t), rotation_euler=(0, .10 * (1 - t), 0))
    key(card, f, hide_render=not held)
    for o in card.children_recursive:
        key(o, f, hide_render=not held)
    key(mark, f, hide_render=f < SLAP)
    key(place["lid"], f, rotation_euler=(lid_angle(f), 0, 0))
    hide = f > SLAM
    for o in dummy.children_recursive:
        if o is not mark:
            key(o, f, hide_render=hide)
        elif hide:
            key(o, f, hide_render=True)
    swing(place, f, ease(f, C["doors"] + 5, C["doors"] + 15) + .05 * math.sin((f - C["doors"]) * .7) * math.exp(-max(f - C["doors"] - 14, 0) * .15) * (f > C["doors"] + 14))
    bang = .03 * math.exp(-(f - C["doors"] - 14) * .3) * math.sin(f * 2.3) * (f >= C["doors"] + 14)
    look_ = {"seat": lambda: (lerp((-2.0, 3.3, 1.50), (-2.75, 1.75, 1.12), ease(f, 1, 120)), lerp((-2.75, -.4, .92), (-3.0, -.4, .86), ease(f, 1, 120)), 38),
             "slap": lambda: (lerp((-.72, 3.95, 1.98), (-.76, 4.15, 1.96), u), (-.92, 6.0, 2.03), 45),
             "rule": lambda: (lerp((-.10, .75, 1.95), (-.05, 1.15, 1.90), u), (.10, 6.0, 1.72), 33),
             "robot": lambda: (lerp((.35, 1.45, 1.95), (.55, 2.05, 1.95), ease(n, 0, 70)), lerp((.05, 6.0, 1.72), (.45, 6.0, 1.62), ease(n, 10, 60)), 35),
             "clap": lambda: (lerp((-1.0, 3.0, 1.55), (-1.25, 2.6, 1.5), u), (-2.45, -.4, 1.0), 33),
             "doors": lambda: (lerp((-.35, 1.0, 1.55), (-.15, .25, 1.5), u), (-.05, -6.0, 1.15 + bang), 38),
             "dad": lambda: (lerp((.10, -1.95, 1.62), (.22, -2.35, 1.56), ease(n, 0, 60)), lerp((.30, -5.3, 1.32), (.25, -5.3, 1.30), u), 33),
             "seen": lambda: (lerp((-1.05, -1.30, 1.28), (-1.25, -1.20, 1.28), u), lerp((-2.62, -.40, 1.0), (-2.62, -.45, 1.06), u), 40)}[now]()
    shot(cam, f, *look_)
    way = {"seat": (-.35, -.62, -.70), "clap": (-.35, -.62, -.70), "seen": (-.70, .40, -.60), "dad": (-.45, -.60, -.66), "doors": (.18, .80, -.52)}.get(now, (-.42, .72, -.75))
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

# ---------- faces ----------
motion.speak(chief.face, talk_time("board/12b_0"), SAY)
for h, fs in ((girl, (12, 60, 104, 132, C["clap"] + 28, C["seen"] + 8)), (chief, (SAY + 30, SAY + 70, ON + 40)), (dad, (C["dad"] + 5, C["dad"] + 40)), *[(p, (30 + 17 * i, 100 + 9 * i, C["clap"] + 24 + 5 * i, C["doors"] + 30 + 7 * i, C["seen"] + 14 + 5 * i)) for i, p in enumerate(people.values())]):
    for f in fs:
        motion.blink(h.face, f)
for f, v in ((1, dict(happy=.8, worried=0, amazed=0)), (60, dict(happy=.7, worried=0)), (78, dict(happy=0, worried=.7)), (108, dict(happy=0, worried=.6)), (124, dict(happy=.35, worried=.2)), (C["clap"], dict(happy=0, worried=.8, amazed=0)), (C["doors"] - 14, dict(worried=.8, amazed=0)),
             (C["doors"], dict(worried=0, amazed=.9)), (C["seen"] + 12, dict(amazed=1, happy=0, worried=0)), (C["seen"] + 26, dict(amazed=0, happy=1))):
    girl.face.set(f, **v)
for i, p in enumerate(people.values()):
    for f, v in ((1, 0), (C["doors"] + 8 + 3 * i, 0), (C["doors"] + 13 + 3 * i, .6), (C["seen"] + 40, .4)):
        p.face.set(f, shocked=v)
for f, v in ((1, dict(down=0)), (C["dad"], dict(down=.4)), (C["dad"] + 40, dict(down=.3)), (C["dad"] + 48, dict(down=1))):
    dad.face.set(f, **v)
blob.face.set(C["doors"], angry=.5), knight.face.set(C["doors"], down=.7), wind.face.set(C["doors"], down=1)
for f, g, x in ((1, .6, 0), (C["rule"] + 24, .6, 0), (ON, .6, 0), (ON + 5, 1, 0), (ON + 9, 1, -.8), (ON + 16, 1, .8), (ON + 22, 1, 0), (ON + 72, 1, 0), (ON + 80, .6, 0)):
    rtv02.scan(robot, f, glow=g, spot=x)
for a, b in ((C["doors"], C["dad"] - 1), (C["dad"], C["stop"])):
    if frames[-1] >= a and frames[0] <= b:
        primm.coat(knight, max(a, frames[0]), min(b, frames[-1]))
jumps(cam, cam.data, sun, *(h.rig for h in (dad, girl, robot, chief, wind, blob, knight, *people.values())))

VOICE = ON + 6
sounds = [("board/music/show", 1, .30), ("fx/hall", 1, .5), ("board/12a_0", 22, 1.0), ("board/fx/slap", SLAP, .9), ("board/12b_0", SAY, 1.0), ("s12_robot", VOICE, 1.0), ("board/fx/lid", SLAM - 3, .9), ("board/fx/applause", ON + 92, .45),
          ("board/fx/doors", C["doors"] + 3, .9), ("fx/heavy", ON + 6, .3), ("fx/heavy", ON + 13, .3), ("fx/heavy", ON + 46, .3), ("fx/heavy", ON + 56, .3), ("fx/sniff", C["seen"] + 14, .4)]
steps(sounds, WALK, C["doors"] + 14, C["dad"], A, 1.0, "fx/step", .7)
sounds += [("board/fx/tap", C["dad"] + 22, .5), ("fx/step", HALT + 9, .5), ("fx/step", HALT + 22, .5)]
render(out, C["stop"], sounds, want)
