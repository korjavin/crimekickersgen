"""Scene 10, first half (10a-10d): blender -b --python scenes/s10_machine.py -- <out dir> [half] [first-last | frame frame ...]
choice: Marcel between Primm behind the glass and the picture of his own way home. lad, deal, eyes: he looks at both and says No. strike, jam: the badge goes into the gears.
hold: the round door wants to shut; Marcel grows and holds it. doors: Windman and Pho-boman. take: Windman takes Primm's hand. pour: Pho-boman fills the machine with soup."""
import json, math, random, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Vector
from s09_common import Stroll, X, Zt, brace, cutter, look, moods, parse, put, show, span, where
from s07_people import between
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import basement

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#0c0c14", night=basement.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = basement.build()
lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
for h, n in ((dad, 3), (lad, 3), (wind, 5)):
    moods(h.face, n)
tag = things.stick(lad, "P-03", z=1.33)
cam = kit.camera(*basement.SHOTS["10a"])
R = math.radians
C = dict(choice=1, lad=134, deal=186, eyes=242, strike=306, jam=356, hold=392, doors=512, take=612, pour=656, stop=744)
now, along = cutter(C)
frames = span(want, C["stop"])
bpy.context.view_layer.update()

INSIDE = place["inside"].matrix_world.copy()
SLOT, HINGE = place["slot"].matrix_world.translation.copy(), place["door"].matrix_world.translation.copy()
FACING = R(9.17)                                                            # the machine is turned a little
CELL = INSIDE @ Vector((0, -.34, 0))
AWAY = (0, -60, 0)
HIT, NO = C["strike"] + 22, C["eyes"] + 38
CRY = C["hold"] + 58

badge = things.give(dad, things.badge(), "R", "card")
jammed = things.badge()                                                     # the same badge, left between the gears
jammed.matrix_world = Matrix.Translation(SLOT + Vector((-.035, -.10, .03))) @ Matrix.Rotation(R(-14), 4, "Z") @ Matrix.Rotation(R(-62), 4, "X") @ Matrix.Rotation(R(24), 4, "Y")


class Sparks:
    """Glowing streaks that fly out of a point: at(f) after bursts [(frame, strength), ...]."""

    def __init__(self, point, bursts, n=44, seed=2, glass=False):
        rnd, self.bits = random.Random(seed), []
        shard = kit.flat("s10.shard", kit.hexc("#9fc3d6"), glow=True)
        self.fall = 6.5 if glass else 3.6
        hot, warm = kit.flat("s10.spark", kit.hexc("#fff0b0"), glow=True), kit.flat("s10.spark2", kit.hexc("#ffa028"), glow=True)
        for b, (at, power) in enumerate(bursts):
            for i in range(round(n * power)):
                o = kit.mesh("s10.spark", kit.ball((0, 0, 0), (.008, .008, .05 + .035 * (i % 3))), hot if i % 3 else warm)
                if glass:
                    z = rnd.uniform(.03, .07)
                    o = kit.mesh("s10.shard", ([(rnd.uniform(-.03, .03), 0, z), (z * .7, .005, -z * .6), (-z * .5, 0, -z * .5)], [(0, 1, 2)]), shard, False)
                o.visible_shadow = False
                o.rotation_mode = "QUATERNION"
                v = Vector((rnd.uniform(-1.5, 1.1), rnd.uniform(-2.0, -.5), rnd.uniform(-.6, 2.2))) * (.7 + .8 * power)
                self.bits.append((o, at + rnd.randint(0, 3), rnd.uniform(9, 17) * (1.5 if glass else 1), v))
        self.point = Vector(point)

    def at(self, f):
        for o, born, life, v in self.bits:
            t = (f - born) / 24
            on = 0 <= f - born < life
            p = self.point + v * t + Vector((0, 0, -self.fall * t * t))
            key(o, f, hide_render=not on, location=p, rotation_quaternion=(v + Vector((0, 0, -2 * self.fall * t))).to_track_quat("Z", "Y"), scale=(1 - .6 * max(t, 0) * 24 / life,) * 3 if on else (1, 1, 1))


BURSTS = [(HIT, 1.0), (HIT + 9, .5), (HIT + 19, .6), (C["jam"] + 4, .6), (C["jam"] + 17, .7), (C["jam"] + 29, .4), (C["hold"] + 14, .4), (C["hold"] + 70, .4)]
sparks = Sparks(SLOT + Vector((-.02, -.12, .02)), BURSTS)
glass = Sparks(SLOT + Vector((-.02, -.12, .02)), [(HIT, 1)], 30, 5, True)
jet = [fx.Steam(size=.55, reach=1.7, life=30, count=16, spread=.35, seed=i, name=f"jet{i}") for i in range(3)]
seam = fx.Steam(size=.30, reach=.9, life=26, count=10, spread=.3, seed=9, name="seam")


# ---------- the round door ----------
def door(f):
    """Its angle: 0 shut, -1.5 wide open. In `hold` it wants to shut and he holds against it."""
    n = now(f)
    if n == "hold":
        t = f - C["hold"]
        z = -1.22 + .40 * ease(t, 2, 20) - .62 * ease(t, 26, 46)
        z += .10 * ease(t, 56, 78) - .06 * ease(t, 84, 96) + .012 * math.sin(f * 1.9) * ease(t, 8, 14)
        return z
    if n in ("take", "pour"):
        return -1.36 + .010 * math.sin(f * 1.9)
    return 0


def on_door(z, x, high):
    """A point of the inner side of the door in the room; x along the door from its hinge."""
    a = FACING + z
    return HINGE + Vector((math.cos(a) * x - math.sin(a) * .012, math.sin(a) * x + math.cos(a) * .012, high - HINGE.z))


# ---------- Marcel ----------
SPOT = Vector((.33, -.35, 0))
FACE_L, SCREEN = Vector((-1.35, .95, 2.05)), Vector((2.35, 1.6, 1.75))
FROM, TO = Vector((.55, .10, 0)), Vector((1.26, 1.26, 0))


def marcel(f):
    n = now(f)
    if n in ("doors", "jam", "take"):
        return key(dad.rig, f, location=AWAY)
    breath = .014 * math.sin(f * .14)
    if n in ("choice", "lad", "deal", "eyes"):
        a, r = motion.idle(dad, f, f / 24), Vector()
        spot, turn = SPOT, math.pi - .10
        see = between(f, [(1, FACE_L), (72, SCREEN), (C["lad"], FACE_L), (C["deal"], SCREEN), (C["eyes"] + 14, FACE_L)], 14)
        if n == "eyes":
            turn = math.pi - .20
        W = where(spot, turn)
        a["spine"], a["chest"] = X(.02), X(.02 + breath)
        weight = .03 * math.sin(f * .035)
        r = Vector((weight, 0, -.004))
        a.update(motion.planted(dad, r))
        a = look(dad, a, r, W, see, chest=.22, most=1.15)
        sink = ease(f, C["eyes"] + 22, C["eyes"] + 32) * (1 - ease(f, NO - 2, NO + 4))
        if n == "eyes":
            a["head"] = a["head"] @ X(.20 * sink)
        raise_ = ease(f, C["eyes"] + 20, C["eyes"] + 34)
        hands.shape(dad, "L", fist=.9 * raise_)
        a = motion.touch(dad, f, a, r, "R", Vector((-.30, -.22, 1.02)).lerp(Vector((-.20, -.30, 1.42)), raise_), 1 if n == "eyes" else 0, (.1, -.75, -.3 + 1.2 * raise_), (-1, .4, -.7), palm=(.9, 0, .1))
        size = 1
    elif n == "strike":
        t = f - C["strike"]
        go, back, hit = ease(t, 2, 13), ease(t, 0, 10), kit.smoothstep(min(max((f - HIT + 6) / 6, 0), 1))
        d = SLOT - TO
        turn = math.atan2(d.x, -d.y)
        spot = FROM.lerp(TO, go)
        a = motion.idle(dad, f, f / 24)
        wind_ = back * (1 - hit)
        tremble = .008 * math.sin(f * 2.4) * (f > HIT)
        r = Vector((0, .10 * wind_ - .16 * hit, -.05 * wind_ - .13 * hit))
        a["hips"] = Zt(-.30 * wind_ + .25 * hit)
        a["spine"], a["chest"] = X(-.08 * wind_ + .32 * hit) @ Zt(-.20 * wind_ + .18 * hit), X(-.06 * wind_ + .25 * hit) @ Zt(-.35 * wind_ + .28 * hit)
        a["neck"], a["head"] = X(-.22 * hit), Zt(.45 * wind_ - .30 * hit) @ X(-.10 * hit)
        step = math.sin(math.pi * go)
        a = brace(dad, a, r, {"L": (.12, -.10 - .14 * go, .10 * step), "R": (-.13, .10 + .42 * go, .05 * step)})
        W = where(spot, turn)
        goal = W.inverted() @ (SLOT + Vector((-.055, -.115, .0)))
        draw = Vector((-.34, .10, 1.52))
        way = (W.inverted().to_3x3() @ Vector((.62, .75, .10))).normalized()
        hands.shape(dad, "L", fist=.95)
        a = motion.touch(dad, f, a, r, "R", draw.lerp(goal - way * .055, hit) + Vector((tremble, 0, tremble)), ease(t, 0, 8), Vector((.1, -1, .1)).lerp(way, hit), (-1, .6, -.3), palm=(.4, .1, -1))
        a = motion.touch(dad, f, a, r, "L", (.34, .12, 1.02), ease(t, 0, 10), (.2, -.8, -.2), (1, 1, -.3), palm=(-1, 0, 0))
        size = 1
    elif n == "pour":                                                       # small again, out of breath, he watches
        spot, turn, size = Vector((2.25, -1.00, 0)), R(-122), 1
        a, r = motion.idle(dad, f, f / 24), Vector((0, .02, -.03 + .012 * math.sin(f * .45)))
        a["spine"], a["chest"] = X(.10), X(.10 + .05 * math.sin(f * .45))
        a.update(motion.planted(dad, r))
        a = look(dad, a, r, where(spot, turn), between(f, [(1, L_POUR + Vector((0, 0, 1.6))), (C["pour"] + 24, MOUTH)], 12), chest=.15)
    else:
        t = f - C["hold"]
        z = door(f)
        grow = ease(t, 20, 44) + .05 * math.sin(math.pi * ease(t, 40, 52))
        size = 1 + .72 * grow
        turn = FACING + z                                                   # he looks through the door: along its outer side
        a_ = FACING + z
        push = Vector((math.sin(a_), -math.cos(a_), 0))                     # the way it opens
        mid = on_door(z, 2.30 - .25 * grow, 0)
        spot = mid - push * (.74 * size)
        spot.z = 0
        W = where(spot, turn, size)
        weak = .10 * math.sin(f * .9) * ease(t, 58, 70) 
        r = Vector((0, -.24, -.12 - .02 * math.sin(f * .5) - .04 * ease(t, 56, 80)))
        a = motion.idle(dad, f, f / 24)
        a["spine"], a["chest"] = X(.40), X(.32 + .02 * math.sin(f * .45))
        cry = ease(f, CRY - 8, CRY + 2) * (1 - ease(f, CRY + 50, CRY + 60))
        a["neck"], a["head"] = X(-.15 - .15 * cry), Zt(.85 * cry) @ X(.12 - .22 * cry + .03 * weak)
        a = brace(dad, a, r, {"L": (.16, -.36, 0), "R": (-.16, .56, 0)})
        inv = W.inverted()
        for sd, k, small, big in ((1, "L", (2.34, 1.18), (2.33, 1.74)), (-1, "R", (2.32, 1.62), (1.96, 2.20))):
            x, high = lerp(small, big, grow)
            hands.shape(dad, k, open=.8)
            a = motion.touch(dad, f, a, r, k, inv @ on_door(z, x, high) + Vector((0, .012, .05)), 1, (0, -.15, 1), (sd, .5, -.5), palm=(0, -1, 0))
    put(dad, f, a, r, spot, turn, size)


# ---------- Primm ----------
W_TAKE, W_TAKE_TURN = Vector((-.86, -.11, 0)), R(196)                       # Windman before the hole, his back to us
W_POUR, W_TURN, L_POUR, L_TURN = Vector((.80, -1.05, 0)), R(-132), Vector((1.50, -1.05, 0)), R(-132)
HELD = Vector((1.15, -1.11, .86))


def primm_(f):
    n = now(f)
    if n == "doors":
        return key(lad.rig, f, location=AWAY)
    a, r, spot, turn = motion.idle(lad, f, f / 24), Vector((.015 * math.sin(f * .05), 0, 0)), CELL, FACING
    if n == "hold":
        spot = CELL + Vector((-.30, -.05, 0))
    if n == "take":
        spot = INSIDE @ Vector((.05, -.60, 0))
    W = where(spot, turn)
    head_of_dad = SPOT + Vector((-.1, 0, 1.62)) if n in ("choice", "lad", "deal", "eyes") else dad.rig.location + Vector((-.45, .0, 1.45 * dad.rig.scale.x))
    if n == "take":
        t = f - C["take"]
        go = ease(t, 20, 40)
        r = Vector((0, -.10 - .10 * go, -.16 - .05 * go))
        a["spine"], a["chest"] = X(.20 + .08 * go), X(.18 + .06 * go)
        a.update(motion.planted(lad, r))
        a = look(lad, a, r, W, W_TAKE + Vector((0, 0, 1.55)), chest=.10, much=.9)
        hands.shape(lad, "L", open=1 - ease(t, 12, 17), hold=.95 * ease(t, 12, 17))
        a = motion.touch(lad, f, a, r, "L", W.inverted() @ (CLASP(f) + Vector((-.035, -.07, -.005)) + Vector((.04, .26, .10)) * (1 - ease(t, 2, 14))), 1, (.1, -1, -.35), (1, .4, -.7), palm=(-.2, 0, -1))
        return put(lad, f, primm.clear(lad, a), r, spot, turn)
    if n == "pour":
        a["chest"] = X(.02 + .02 * math.sin(f * .2))
        a = look(lad, a, Vector(), where(L_POUR, L_TURN), between(f, [(1, W_POUR + Vector((0, 0, 1.55))), (C["pour"] + 26, MOUTH)], 12), chest=.12)
        hands.shape(lad, "L", hold=.95)
        a = motion.touch(lad, f, a, Vector(), "L", where(L_POUR, L_TURN).inverted() @ (HELD + Vector((.02, -.015, 0))), 1, (.2, -.2, -1), (1, .6, -.5), palm=(1, 0, 0))
        return put(lad, f, primm.clear(lad, a), Vector(), L_POUR, L_TURN)
    a["spine"], a["chest"] = X(.02), X(.03 + .015 * math.sin(f * .13))
    a.update(motion.planted(lad, r))
    open_ = n == "hold"
    a = look(lad, a, r, W, head_of_dad, much=.8, chest=.12)
    if n == "lad":                                                          # he shakes his head: go home
        a["head"] = Zt(.13 * math.sin((f - C["lad"] - 12) * .42) * (ease(f, C["lad"] + 12, C["lad"] + 16) - ease(f, C["lad"] + 36, C["lad"] + 42))) @ a["head"]
    if not open_:
        hands.shape(lad, "L", open=1)
        a = motion.touch(lad, f, a, r, "L", (.27, -.452, 1.60), 1, (.05, 0, 1), (1, .2, -.8), palm=(0, -1, 0))
    else:
        t = f - C["hold"]
        r = Vector((.10, -.10, -.03))
        a["spine"], a["chest"] = X(.16), X(.14)
        a.update(motion.planted(lad, r))
        hands.shape(lad, "R", hold=1), hands.shape(lad, "L", open=1)
        a = motion.touch(lad, f, a, r, "R", (-.47, -.50, 1.30), 1, (-.5, -.6, .4), (-1, .3, -.5), palm=(-.8, 0, .3))
        call = ease(t, 40, 56)
        a = motion.touch(lad, f, a, r, "L", (.42, -.62 - .03 * math.sin(f * .3), 1.30), call, (.3, -1, .15), (1, .4, -.6), palm=(-.3, 0, -1))
    put(lad, f, a, r, spot, turn)


# ---------- Windman and Pho-boman ----------
IN_W, IN_P = Stroll(wind, (.60, -8.3, 0), (.60, -6.35, 0), C["doors"] - 4), Stroll(pho, (-.60, -7.45, 0), (-.60, -6.25, 0), C["doors"] - 4)
SAY = C["doors"] + 46
PHO_OUT, PHO_TURN = Vector((-.10, -1.25, 0)), R(214)


def CLASP(f):
    """Where the two hands meet."""
    return Vector((-1.12, .36, 1.40)).lerp(Vector((-1.10, .24, 1.35)), ease(f - C["take"], 20, 40))


def friends(f):
    n = now(f)
    if n not in ("doors", "take", "pour"):
        key(wind.rig, f, location=AWAY), key(pho.rig, f, location=AWAY)
        return
    if n == "doors":
        for h, walk_ in ((wind, IN_W), (pho, IN_P)):
            a, r, spot, turn = walk_.at(f)
            u = ease(f, walk_.b - 4, walk_.b + 10)
            a["head"] = Zt(-.05 * u) @ X((.06 if h is wind else -.02) * u)
            for sd, k in ((1, "L"), (-1, "R")):                              # they stand broad, fists ready
                hands.shape(h, k, fist=.95)
                if u:
                    where(spot, turn)
                    if h is wind:
                        a = motion.touch(h, f, a, r, k, (sd * .56, -.10, .92 + .01 * math.sin(f * .15)), u, (sd * .05, -.35, -1), (sd, .7, -.3), palm=(-sd, 0, 0))
                    else:
                        a = motion.touch(h, f, a, r, k, (sd * .44, -.12, .44 + .008 * math.sin(f * .15)), u, (0, -.35, -1), (sd, .7, -.3))
            put(h, f, a, r, spot, turn)
        return
    if n == "take":
        t = f - C["take"]
        W, pull = where(W_TAKE, W_TAKE_TURN), ease(t, 20, 40)
        r = Vector((0, -.06 + .12 * pull, -.05 * (1 - pull)))
        a = motion.idle(wind, f, f / 24)
        a["spine"], a["chest"] = X(.10 - .14 * pull), X(.08 - .12 * pull)
        a = brace(wind, a, r, {"L": (.18, -.14, 0), "R": (-.18, .18, 0)})
        a = look(wind, a, r, W, CELL + Vector((0, 0, 1.6)), chest=.12, much=.9)
        hands.shape(wind, "L", open=1 - ease(t, 12, 17), hold=.95 * ease(t, 12, 17))
        a = motion.touch(wind, f, a, r, "L", W.inverted() @ (CLASP(f) + Vector((.05, .10, -.035))), .55 + .45 * ease(t, 0, 10), (.1, -1, .35), (.6, .2, -1), palm=(.2, 0, 1))
        return put(wind, f, a, r, W_TAKE, W_TAKE_TURN), key(pho.rig, f, location=AWAY)
    t = f - C["pour"] + 24
    a, W = motion.idle(wind, f, f / 24), where(W_POUR, W_TURN)
    a["chest"] = X(.02 * math.sin(f * .2))
    a = look(wind, a, Vector(), W, MOUTH, chest=.12)
    hands.shape(wind, "R", hold=.95), hands.shape(wind, "L", fist=.6)
    a = motion.touch(wind, f, a, Vector(), "R", W.inverted() @ (HELD + Vector((-.02, .015, 0))), 1, (-.2, -.2, -1), (-1, .6, -.5), palm=(-1, 0, 0))
    put(wind, f, a, Vector(), W_POUR, W_TURN)
    b = motion.idle(pho, f, f / 24)
    lean = ease(t, 26, 36)
    b["spine"], b["chest"] = X(-.10 * ease(t, 18, 26) + .24 * lean), X(.20 * lean)
    root = Vector((0, .02, -.02 * lean))
    b.update(motion.planted(pho, root))
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(pho, k, fist=.9)
        b = motion.touch(pho, f, b, root, k, (sd * .40, -.12, .50), 1, (0, -.5, -1), (sd, .7, -.3))
    put(pho, f, b, root, PHO_OUT, PHO_TURN)


# Soup: out of the open helmet into the machine, which fills from below.
VALVE = where(PHO_OUT, PHO_TURN) @ Vector((0, -.36, 1.40))
MOUTH = INSIDE @ Vector((-.15, -.55, .75))
stream = fx.Pour(VALVE, MOUTH, thick=.11, way=(0, 0, 1.7), noodles=7)
broth = place["soup"][0].parent
B0, RAD = broth.location.copy(), basement.HOLE - .02
splash = [fx.Burst(MOUTH + Vector((.1, -.2, .1)), "soup", way=(.2, -1, .8), seed=i, speed=2.8) for i in range(3)]
doors_, needle, wheel = place["doors"], place["needle"], place["wheel"]
OPEN = [l.rotation_euler.z for l in doors_]
NEEDLE = needle.rotation_euler.y

for f in frames:
    n, u = now(f), along(f)
    key(place["door"], f, rotation_euler=(0, 0, door(f)))
    marcel(f), primm_(f), friends(f)
    key(tag, f, hide_render=n == "pour")
    show(badge, C["eyes"] <= f < HIT + 12 or n == "choice", f), show(jammed, f >= HIT + 12, f)
    show(place["deal"], f < HIT or f in (HIT + 3, HIT + 4, HIT + 8), f)
    for i, g in enumerate(place["gears"]):
        way = 1 if i in (0, 3) else -1
        turned_ = min(f, HIT) * .05 + (.05 * math.sin(f * 2.2) * math.exp(-max(f - C["jam"], 0) / 26) if f >= HIT else 0)
        key(g, f, rotation_euler=(0, way * turned_ * (.22 / (.22, .17, .15, .14)[i]), 0))
    wild = ease(f, HIT, HIT + 20)
    key(needle, f, rotation_euler=(needle.rotation_euler.x, NEEDLE + .9 * ease(f, 1, HIT) + 1.1 * wild + (.05 + .18 * wild) * math.sin(f * 1.3), needle.rotation_euler.z))
    key(wheel, f, rotation_euler=(wheel.rotation_euler.x, f * (.03 + .10 * wild), wheel.rotation_euler.z))
    sparks.at(f)
    glass.at(f)
    holding = n in ("hold", "take", "pour")
    fade = 1 if n == "hold" else .6 if n == "take" else 1 - ease(f, C["pour"] + 10, C["pour"] + 26)
    for i, j in enumerate(jet):
        j.at(f, fade if holding else 0, INSIDE @ Vector(((-.75, .80, .1)[i], -.70, (.15, .35, 1.75)[i])), ((-.5, -1, .2), (.75, -1, .1), (.2, -1, .6))[i])
    seam.at(f, 1 if n == "jam" or n == "strike" and f > HIT + 6 else .0, INSIDE @ Vector((.95, -.80, 1.5)), (.7, -.6, .5))
    opened = 1 if n != "doors" else min(1, max(0, (f - C["doors"] - 3) / 7)) ** .7 + .06 * math.sin(max(0, f - C["doors"] - 10) * .8) * math.exp(-max(0, f - C["doors"] - 10) / 7)
    for l, z in zip(doors_, OPEN):
        key(l, f, rotation_euler=(0, 0, z * (opened if n == "doors" else 0)))
    key(place["door_light"].data, f, energy=basement.DOOR_POWER * min(1, opened) if n == "doors" else 0)
    sun = basement.SUN["10d"] if n == "doors" else basement.SUN["10a"]
    key(place["key"], f, rotation_euler=Vector(sun).to_track_quat("-Z", "Y").to_euler())
    # Soup.
    t = f - C["pour"] + 24
    stream.at(f, ease(t, 32, 44) if n == "pour" else 0, ease(t, 96, 106) if n == "pour" else 0)
    full = ease(t, 42, 98) if n == "pour" else 0
    key(broth, f, scale=(max(full, .01),) * 3, location=B0 - Vector((0, 0, RAD * (1 - full))))
    for o in place["soup"]:
        key(o, f, hide_render=full < .03)
    for i, b in enumerate(splash):
        age = ((t - 43 - 9 * i) % 27) / 19 if n == "pour" and t >= 43 + 9 * i and t < 102 else 0
        b.at(f, min(age, 1), cam)
    shake = Vector((.012 * math.sin(f * 2.7), 0, .012 * math.sin(f * 3.4))) * (1 if n == "hold" else math.exp(-(f - HIT) / 7) * 3 if HIT <= f < C["jam"] else 0)
    e = kit.smoothstep(u)
    eye, target, lens = {
        "choice": lambda: (lerp((.05, -4.9, 1.42), (.05, -4.5, 1.42), e), (.05, 1, 1.20), 30),
        "lad": lambda: (lerp((-.72, -1.30, 1.90), (-.78, -1.05, 1.92), e), (-1.40, 1.25, 1.96), 42),
        "deal": lambda: (lerp((1.80, .25, 1.70), (2.18, .60, 1.72), e), lerp((2.05, 1.7, 1.68), (2.40, 1.7, 1.73), e), 32),
        "eyes": lambda: (lerp((.42, 1.02, 1.62), (.42, .90, 1.60), e), (.34, -.35, 1.56), 40),
        "strike": lambda: (lerp((1.55, -2.0, 1.50), (1.62, -1.70, 1.50), e), (1.50, 1.5, 1.40), 30),
        "jam": lambda: (lerp((1.78, .55, 1.72), (1.86, .80, 1.72), e), (2.03, 1.75, 1.69), 40),
        "hold": lambda: (lerp((-1.05, -5.2, 1.40), (-1.12, -4.8, 1.45), e), (-.45, 1, lerp((1.35,), (1.62,), ease(f, C["hold"] + 20, C["hold"] + 46))[0]), 27),
        "doors": lambda: (lerp((0, -1.9, 1.10), (0, -2.3, 1.12), e), (0, -7, 1.10), 34),
        "take": lambda: (lerp((-1.50, -2.10, 1.86), (-1.46, -1.90, 1.82), e), (-1.22, .75, 1.68), 34),
        "pour": lambda: (lerp((.10, -5.5, 1.55), (.02, -5.0, 1.55), e), (-.10, 1, 1.32), 28)}[n]()
    shot(cam, f, Vector(eye) + shake, target, lens)

for a, b in ((C["choice"], C["doors"] - 1), (C["take"], C["pour"] - 1), (C["pour"], C["stop"])):
    if want and "-" not in want[0]:
        for f in frames:
            if a <= f <= b:
                primm.coat(lad, f, f)
    elif frames[0] <= b and frames[-1] >= a:
        primm.coat(lad, max(a, frames[0]), min(b, frames[-1]))

# ---------- faces ----------
say = lambda n: json.load(open(FILM / f"sound/board/{n}.json"))["letters"]
E = C["eyes"]
for f, m in ((1, dict(scared=.3)), (E, dict(scared=.2, tender=.6, sad=.2, blink=0)), (E + 18, dict(tender=.6, blink=0, down=0)), (E + 24, dict(blink=1, tender=.4)), (NO - 5, dict(blink=1, scared=0, sad=0)), (NO - 1, dict(blink=0, tender=0)),
             (C["hold"], dict(scared=.5)), (CRY - 6, dict(scared=.3)), (CRY + 6, dict(scared=.8)), (C["pour"], dict(scared=.2)), (C["pour"] + 30, dict(scared=0, smile=.5))):
    dad.face.set(f, **m)
motion.speak(dad.face, say("10b_0"), NO), motion.speak(dad.face, say("10c_0"), CRY)
for f in (40, 100, C["hold"] + 30):
    motion.blink(dad.face, f)
for f, m in ((1, dict(o=.2, sad=.6)), (C["lad"], dict(o=.0, sad=.8)), (C["lad"] + 30, dict(sad=.8)), (C["lad"] + 44, dict(sad=.2, smile=.5)), (C["strike"], dict(sad=0, smile=0, o=.5)), (C["hold"] + 40, dict(o=.6)), (C["take"], dict(o=.4)), (C["take"] + 20, dict(o=0, smile=.8))):
    lad.face.set(f, **m)
for f in (30, C["lad"] + 8, C["lad"] + 34, C["hold"] + 25):
    motion.blink(lad.face, f)
motion.speak(wind.face, say("10d_0"), SAY)
for f, m in ((1, 0), (C["doors"], .8), (C["stop"], .8)):
    pho.face.set(f, calm=1 - m, angry=m)
for f in range(C["doors"], C["stop"], 6):                                    # it boils
    pho.face.set(f, swell=.35 + .35 * math.sin(f), slosh=.35 * math.sin(f * .7))

# ---------- sounds ----------
sounds = [("board/music/alone", 1, .30), ("board/fx/machine", 1, .30, 118), ("board/fx/machine", 119, .30, 240), ("board/fx/machine", 241, .28, HIT), ("board/10a_0", 9, 1.0), ("board/10b_0", NO, 1.0),
          ("board/music/machine", C["strike"], .30), ("board/fx/grind", HIT - 1, .7), ("board/fx/sparks", HIT, .6), ("board/fx/crack", HIT, .6), ("board/fx/off", HIT + 8, .5), ("board/fx/sparks", C["jam"] + 4, .5),
          ("board/fx/steam", C["hold"], .5), ("fx/creak", C["hold"] + 4, .6), ("board/fx/grow", C["hold"] + 20, .7), ("board/10c_0", CRY, 1.0), ("board/fx/steam", C["hold"] + 72, .35),
          ("board/fx/doors", C["doors"], .8), ("board/10d_0", SAY, 1.0), ("fx/step", C["take"] + 6, .5), ("board/fx/pour", C["pour"] + 6, .7), ("board/fx/flood", C["pour"] + 16, .8)]
steps(sounds, IN_W.move, C["doors"], IN_W.b, IN_W.t0 + 4 / 24, 1, "fx/step", .6)
jumps(cam, cam.data, place["door"], *place["gears"], needle, wheel, *doors_, place["door_light"].data, place["key"], broth, *(h.rig for h in (lad, dad, wind, pho)))
render(out, C["stop"], sounds, want)
