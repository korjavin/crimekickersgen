"""Scene 8 in the wrecked cafe: blender -b --python scenes/s08_cafe.py -- <out dir> <flee|back> [half] [first-last | frame frame ...]
flee: Primm slips under the steel hand and out through the bare wall (08a begins here).
back (08b-08d): he comes back through the same wall and stands in front of his friends; the steel hand has him, his blue dies; sticker, box, lid;
the robot carries the box out of the door, Windman runs after him and stops in the doorway (scene 9 goes on there)."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, mocap, motion, things
from heroes import phoboman, primm, rtv02, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s09_common import Stroll
from s07_people import X, Yt, Zt, look, moods, where
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import cafe

args = sys.argv[sys.argv.index("--") + 1:]
out, part, half, want = args[0], args[1], "half" in args, [a for a in args[2:] if a != "half"]
BACK = part == "back"
s = kit.stage(bg="#14265c", night=cafe.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = cafe.build(wrecked=True)
lad, dad, wind, pho, robot = primm.build(), tiebi.build(), windman.build(), phoboman.build(), rtv02.build()
FRIENDS = (dad, wind, pho)
cam, sun = kit.camera((.1, -2.35, 1.3), (.1, 1, 1.2), 36), kit.sun(cafe.SUN, 3)
R = math.radians
RUN, WALK = mocap.Move("16_35"), mocap.Move("104_19")
GAIT = rtv02.Gait(robot, WALK)
C = dict(guard=1, steel=119, stick=231, box=273, carry=405, stop=561) if BACK else dict(flee=1, stop=64)
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
stills = sorted(map(int, want)) if want and "-" not in want[0] else None
frames = range(1, C["stop"] + 1)                                          # always all: the coat swings from frame to frame
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
FACE = {}
for h, o in ((dad, 3), (wind, 5), (lad, 3)):
    moods(h.face, o)
GONE = Vector((0, 0, -30))


def put(h, f, a, r, spot, turn, size=1):
    M = h.pose(f, a, r)
    W = where(spot, turn, size)
    key(h.rig, f, location=W.translation, rotation_euler=(0, 0, turn), scale=(size,) * 3)
    FACE[h] = W @ (M["head"] @ Vector((0, .10, 0)))
    return M, W


def blade(f, side, M, grip, way, edge=(0, 0, 1)):
    """Drawn sword with its handle at grip, pointing along way (hero's own space)."""
    n, rest = "sword." + side, lad.rest
    b = lad.rig.pose.bones[n]
    q = rest[n].to_3x3().col[1].rotation_difference(Vector(way).normalized())
    goal = Matrix.Translation(Vector(grip) + Vector(way).normalized() * .07) @ (q.to_matrix() @ rest[n].to_3x3()).to_4x4()
    b.matrix_basis = (M["chest"] @ rest["chest"].inverted() @ rest[n]).inverted() @ goal
    b.keyframe_insert("location", frame=f), b.keyframe_insert("rotation_quaternion", frame=f)


def stride(f, a, b, start, end, at=.6):
    """The robot walks from start to end between frames a and b: (aims, root, spot)."""
    d = Vector(end) - Vector(start)
    t0 = at
    z0 = GAIT.at(t0)[1]
    span = (b - a) / 24
    z1 = GAIT.at(t0 + span)[1]
    u = min(max(f, a), b)
    aims, root = GAIT.at(t0 + (u - a) / 24)
    gone = (z0.y - root.y) / max(z0.y - z1.y, 1e-4)
    stop = ease(f, b - 5, b + 5)
    rest = dict(robot.hang)
    aims, r2 = motion.mix(robot, (aims, Vector((root.x, 0, root.z))), (rest, Vector()), stop)
    return aims, r2, Vector(start) + d * gone


def reach_out(f, a, r, W, point, much, side="R", shut=0.0, way=None, pole=(-.4, .3, -1)):
    rtv02.grip(robot, side, -1 + 2 * shut)
    p = W.inverted() @ Vector(point)
    return motion.touch(robot, f, a, r, side, p, much, way or (0, -1, .05), pole) if much else a


HOME = {dad: (Vector((-1.78, .40, 0)), R(76)), wind: (Vector((-1.42, 1.45, 0)), R(62)), pho: (Vector((-.86, .62, 0)), R(60))}


def crowd(f, now):
    """The three friends: they shrink back from the robot; when Primm lands in front of them they lean towards him."""
    for i, h in enumerate(FRIENDS):
        spot, turn = HOME[h]
        size = 1
        if now == "box":
            if h is not dad:
                put(h, f, motion.idle(h, f, 0), Vector(), GONE, 0)
                continue
            spot, turn, size = Vector((-1.15, 1.70, 0)), R(24), .62
        W = where(spot, turn, size)
        see = FACE.get(robot, Vector((1.6, .8, 2)))
        if BACK and now == "guard":
            see = see.lerp(FACE[lad], ease(f, 16 + 3 * i, 26 + 3 * i))
        if now in ("steel", "box"):
            see = FACE[lad] if now == "steel" else Vector((.35, .4, 1.0))
        a = motion.idle(h, f, f / 24 + i * 1.4)
        fear = 1.0 if not BACK else 1 - .5 * ease(f, 18, 34)
        a["spine"], a["chest"] = X(-.05 * fear), X(-.06 * fear + .02 * math.sin(f * .12 + i))
        a = look(h, a, Vector(), W, see)
        for sd, k in ((1, "L"), (-1, "R")):
            tall = .70 if h is pho else 1.18
            breath = .012 * math.sin(f * .16 + i + sd)
            hands.shape(h, k, open=.8)
            goal = Vector((sd * (.26 if h is dad else .34 if h is wind else .30), -.34 if h is not pho else -.36, tall + breath + .06 * sd * (i - 1)))
            if now == "box":
                goal = Vector((sd * .24, -.34 - .04 * math.sin(f * .2), 1.20 + breath))
            a = motion.touch(h, f, a, Vector(), k, goal, 1, (sd * .2, -.45, 1), (sd * .8, .4, -.8), palm=(0, -1, .1))
        put(h, f, a, Vector(), spot, turn, size)


# ---------- flee ----------
def flee(f):
    bot0, bot1 = Vector((1.95, 2.0, 0)), Vector((1.30, .62, 0))
    a, r, spot = stride(f, 1, 24, bot0, bot1)
    turn = R(-38 - 30 * ease(f, 22, 40))
    W = where(spot, turn)
    primm_flee(f)
    grab = ease(f, 8, 20) * (1 - ease(f, 34, 50))
    a = reach_out(f, a, r, W, (.78, .62, 1.35 - .22 * ease(f, 17, 23)), grab, shut=ease(f, 21, 25))
    a["head"] = Zt(max(-1, min(1, .55 * ease(f, 22, 36)))) if f > 1 else Quaternion()
    put(robot, f, a, r, spot, turn)
    crowd(f, "flee")


def primm_flee(f):
    """Ducks under the hand, runs, is through the wall. Walks along x .60 to the wall at y 2.7."""
    WALL = 40                                                                # his chest is at the wall
    t = f - WALL
    a, r = RUN.on(lad, 1.75 + t / 24, .3, .1)
    end = RUN.on(lad, 1.75, .3, .1)[1].y
    duck = ease(f, 8, 16) * (1 - ease(f, 24, 32))
    a = primm.clear(lad, a)
    a["spine"], a["chest"] = X(.30 * duck + .10), X(.28 * duck + .08)
    root = Vector((r.x, r.y - end, r.z))
    spot, turn = Vector((.60, 2.7, 0)), math.pi
    a["head"] = Zt(-.5 * (1 - ease(f, 16, 26))) @ X(.1)
    M = lad.pose(f, a, root)
    key(lad.rig, f, location=spot, rotation_euler=(0, 0, turn), scale=(1, 1, 1))
    FACE[lad] = where(spot, turn) @ M["head"].translation
    return root


# ---------- back ----------
LAND, HOLD = Vector((.02, .42, 0)), 78                                      # where he plants his feet; the hand closes
BOT = (Vector((1.95, 1.25, 0)), Vector((1.40, .62, 0)))
GUARD = R(48)
GRIP = Vector((.13, -.155, 1.30))                                            # on his coat, his own space: lapel, left


def guard(f):
    a, r, spot = stride(f, -14, 12, *BOT)
    turn = R(-66)
    W = where(spot, turn)
    # Primm: out of the wall at full run, two steps, feet apart, swords up.
    land = ease(f, 16, 27)
    p, q = RUN.on(lad, .72 + f / 24, .3, .1)
    q0 = RUN.on(lad, .72 + 22 / 24, .3, .1)[1].y
    run_spot = Vector((.60, 2.95, 0)).lerp(LAND, min(max((f - 1) / 21, 0), 1) ** .9)
    hit = ease(f, HOLD - 6, HOLD) - .5 * ease(f, HOLD + 6, HOLD + 20)
    b = motion.idle(lad, f, f / 24)
    low = -.10
    b["spine"], b["chest"] = X(.08 - .10 * hit), X(.02 - .16 * hit + .015 * math.sin(f * .2))
    for sd, k in ((1, "L"), (-1, "R")):
        b["foot." + k] = (sd * .35, -1, -.12)
        foot = Vector(lad.joints["foot." + k][0])
        J = lad.joints
        size = lambda n: (Vector(J[n + k][1]) - Vector(J[n + k][0])).length
        hip = Vector(J["thigh." + k][0]) + Vector((0, 0, low))
        b["thigh." + k], b["shin." + k] = kit.reach(hip, Vector((sd * .34, .10 * -sd, foot.z)), size("thigh."), size("shin."), (sd * .5, -1, 0))
    a2, root = motion.mix(lad, (primm.clear(lad, p), Vector((0, 0, q.z))), (b, Vector((0, 0, low))), land)
    here = run_spot
    lad_turn = R(-14 * (1 - land)) + GUARD * land
    WP = where(here, lad_turn)
    up = ease(f, 14, 26)
    see = FACE.get(robot, Vector((1.3, .6, 2.0)))
    a2 = {**a2, **{k: v for k, v in look(lad, a2, root, WP, see, much=max(up, .01), chest=.12).items() if k in ("head", "neck") and up > .2}}
    parry = ease(f, HOLD - 13, HOLD - 5)
    fall = f - HOLD
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(lad, k, fist=up * (1 - ease(f, HOLD, HOLD + 4)), open=ease(f, HOLD, HOLD + 4))
        goal = Vector((sd * .62, -.20, 1.28 + .015 * math.sin(f * .17 + sd)))
        goal = goal.lerp(Vector((sd * .10 + .16, -.40, 1.46)), parry * (1 - .55 * ease(f, HOLD, HOLD + 10)))
        a2 = motion.touch(lad, f, a2, root, k, goal, up, (sd * (1 - parry * .8), -.35, .10 + .6 * parry), (sd, .5, -.8), palm=(0, -.2, -1))
    # Robot: stops, looks down at him, takes him as one takes a parcel.
    raise_ = ease(f, HOLD - 22, HOLD)
    coat_at = WP @ (GRIP + Vector((0, 0, low)))
    a = reach_out(f, a, r, W, coat_at + Vector((.10, .0, .28)) * (1 - ease(f, HOLD - 10, HOLD)), raise_, shut=ease(f, HOLD - 4, HOLD + 1), way=(.25, -1, -.05))
    a["head"] = X(.22 * ease(f, 28, 42))
    put(robot, f, a, r, spot, turn)
    M, _ = put(lad, f, a2, root, here, lad_turn)
    inv = WP.inverted()
    for sd, k in ((1, "L"), (-1, "R")):
        palm = M["hand." + k] @ Vector((0, .055, 0))
        way = Vector((sd * .95, -.42, .28 + (.9 * (1 - ease(f, 24, 34)) if sd < 0 else 0))).lerp(Vector((-sd * .55 + .2, -.35, .85)), parry)
        if fall <= -1:
            if f < 14:
                key_sheathed(f, k)
            else:
                blade(f, k, M, palm, way)
        else:                                                               # knocked out of his hands: up, over, onto the floor
            t = fall / 24
            z0 = WP @ Vector((sd * .10 + .16, -.45, 1.36))
            v = Vector((-.7 if sd < 0 else -.25, -1.3 if sd < 0 else -1.0, 2.0))
            T = .78
            tt = min(t, T)
            p3 = z0 + v * tt + Vector((0, 0, -4.9 * tt * tt))
            p3.z = max(p3.z, .03)
            spin = Quaternion((.3, 1, .2), -11 * tt)
            d = (spin @ Vector((-.2, -.2, 1))).normalized()
            d = d.lerp(Vector((.8 * sd, .5, 0)), ease(tt, T - .16, T)).normalized()
            blade(f, k, M, inv @ p3, inv.to_3x3() @ d)
    crowd(f, "guard")


def key_sheathed(f, k):
    b = lad.rig.pose.bones["sword." + k]
    b.matrix_basis = Matrix()
    b.keyframe_insert("location", frame=f), b.keyframe_insert("rotation_quaternion", frame=f)


def lay_swords(f, M, W):
    inv = W.inverted()
    for sd, k in ((1, "L"), (-1, "R")):
        blade(f, k, M, inv @ Vector((-.35 - .3 * sd, -1.15, .03)), inv.to_3x3() @ Vector((.8 * sd, .5, 0)))


TRY = (8, 30, 54)                                                           # he pulls and wants to be air: whole, half, only the fingertips


def steel(f):
    t = f - C["steel"]
    spot, turn = Vector((1.05, .62, 0)), R(-52)
    a, r = dict(robot.hang), Vector((0, 0, .004 * math.sin(f * .1)))
    WP = where((.02, .42, 0), R(30))
    pull = sum(ease(t, k, k + 5) - ease(t, k + 11, k + 20) for k in TRY[:2]) + .4 * (ease(t, 54, 60) - ease(t, 78, 92))
    b = motion.idle(lad, f, f / 24)
    b["spine"], b["chest"] = X(-.05 - .10 * pull), X(-.05 - .12 * pull) @ Zt(.08 * pull)
    root = Vector((-.02 * pull, .05 * pull, -.03 - .03 * pull))
    hand = Vector((-.25, -.50, 1.42))
    see = between_looks(t, WP @ GRIP, WP @ hand, FACE.get(robot, Vector((1, .5, 2))))
    b = look(lad, b, root, WP, see, chest=.10)
    for k in "LR":
        hands.shape(lad, k, open=1)
    tremble = .006 * math.sin(f * 2.3) * (ease(t, 40, 50) - ease(t, 80, 92))
    sink = ease(t, 84, 104)
    b = motion.touch(lad, f, b, root, "R", hand + Vector((tremble, 0, tremble - .10 * sink)), 1, (.10, -.35 - .4 * sink, 1 - .3 * sink), (-1, .3, -.8), palm=(.25, -.95, 0))
    b = motion.touch(lad, f, b, root, "L", Vector((.40, -.20, 1.16)).lerp(Vector((.34, -.30, .95)), sink), 1, (.2, -1, .2), (1, .4, -.8), palm=(-1, 0, 0))
    M, _ = put(lad, f, b, root, (.02, .42, 0), R(30))
    grip_at = WP @ (M["chest"] @ lad.rest["chest"].inverted() @ GRIP)
    a = reach_out(f, a, r, where(spot, turn), grip_at, 1, shut=1, way=(.45, -1, 0))
    a["head"] = Zt(.30) @ X(.20) if t > 0 else Quaternion()
    put(robot, f, a, r, spot, turn)
    lay_swords(f, M, WP)
    crowd(f, "steel")


def between_looks(t, grip, hand, face):
    p = grip.lerp(face, ease(t, 20, 28)).lerp(grip, ease(t, 32, 40))
    return p.lerp(hand, ease(t, 48, 56)).lerp(face, ease(t, 94, 104))


def stick(f):
    t = f - C["stick"]
    WP = where((.02, .42, 0), R(12))
    b = motion.idle(lad, f, f / 24)
    hit = math.exp(-max(t - 13, 0) * .22) * (t >= 13)
    b["spine"], b["chest"] = X(.02 - .05 * hit), X(.03 - .08 * hit)
    b = look(lad, b, Vector(), WP, WP @ Vector((0, -.9, 1.2)).lerp(Vector((0, -.45, 1.15)), ease(t, 20, 28)), chest=.05)
    b = primm.clear(lad, b)
    M, _ = put(lad, f, b, Vector((0, .02 * hit, 0)), (.02, .42, 0), R(12))
    spot, turn = Vector((.86, .20, 0)), R(-72)
    a = dict(robot.hang)
    chest = WP @ Vector((.0, -.17, 1.37))
    far = chest + Vector((.42, -.42, .18))
    p = far.lerp(chest, ease(t, 5, 13) - ease(t, 17, 30))
    a = reach_out(f, a, Vector(), where(spot, turn), p, 1, side="L", shut=0, way=(-.35, -1, 0), pole=(.6, .3, -1))
    put(robot, f, a, Vector(), spot, turn)
    lay_swords(f, M, WP)
    crowd(f, "steel")


BOX, SHUT = Vector((.25, .35, 0)), 74
crate = things.box()


def box(f):
    t = f - C["box"]
    push = ease(t, 40, SHUT) ** 1.5
    x = -1.75 + 1.75 * push - .025 * math.exp(-max(t - SHUT, 0) * .4) * abs(math.sin((t - SHUT) * 1.2)) * (t > SHUT)
    key(crate["lid"], f, rotation_euler=(x, 0, 0))
    s.frame_set(f)
    bpy.context.view_layer.update()
    grip = crate["lid"].matrix_world @ Vector((.44, -.40, .13))              # flat hand on the lid, near its corner
    # Primm: knees up, arms round them; he ducks under the lid. shortcut: he sinks through the bottom of the box as it shuts, nobody sees in; pose a real crouch if a camera ever looks from above
    WP = where(BOX + Vector((0, .12, 0)), 0)
    duck = 1 - ease(-x, R(20), R(98))                                      # just ahead of the lid
    b = motion.idle(lad, f, f / 24)
    b["spine"], b["chest"] = X(.10 + .35 * duck), X(.12 + .35 * duck)
    for sd, k in ((1, "L"), (-1, "R")):
        b["thigh." + k], b["shin." + k], b["foot." + k] = (sd * .30, -.70, .72), (-sd * .10, .38, -1), (sd * .1, -1, -.25)
        hands.shape(lad, k)
    root = Vector((0, .02, .15 + .05 - lad.joints["thigh.L"][0][2] - .50 * duck))
    see = Vector((-.2, -3.2, 1.25)).lerp(FACE.get(dad, Vector((-1, 1.7, 1))), ease(t, 12, 20) - ease(t, 32, 40))
    b = look(lad, b, root, WP, see, chest=.1)
    b["head"] = b["head"] @ X(.35 * duck)
    for sd, k in ((1, "L"), (-1, "R")):
        b = motion.touch(lad, f, b, root, k, Vector((-sd * .02, -.44, root.z + 1.12)), 1, (-sd, -.35, -.1), (sd, .2, -.6), palm=(0, 1, 0))
    M, _ = put(lad, f, b, root, WP.translation, 0)
    lay_swords(f, M, WP)
    spot, turn = BOX + Vector((1.06, -.04, 0)), R(-72)
    a = dict(robot.hang)
    J, low = robot.joints, Vector((0, .10 * push, -.26 * push))            # bends his knees to press
    for sd, k in ((1, "L"), (-1, "R")):
        size = lambda n: (Vector(J[n + k][1]) - Vector(J[n + k][0])).length
        a["thigh." + k], a["shin." + k] = kit.reach(Vector(J["thigh." + k][0]) + low, Vector(J["foot." + k][0]), size("thigh."), size("shin."), (sd * .12, -1, 0))
    lean = .10 + .70 * push
    a["spine"], a["chest"] = X(lean * .5), X(lean * .5)
    a = reach_out(f, a, low, where(spot, turn), grip, 1, shut=.15, way=(.2, -1, -.2 - .3 * push), pole=(-.8, .2, .3))
    a["head"] = Zt(.25 * (1 - ease(t, SHUT + 4, SHUT + 16))) @ X(.18)
    put(robot, f, a, low, spot, turn)
    crowd(f, "box")


CHAIR = place["chairs"][1].location.copy()
START, LEAVE = Vector((1.72, .35, 0)), 22                                     # he has lifted the box and walks
OUT = (Vector((1.98, 6.2, 0)) - START).normalized()
CHASE = Stroll(wind, (-.75, .55, 0), (1.62, 1.95, 0), C.get("carry", 0) + 42, 1.25) if BACK else None


def carry(f):
    """He takes the box in both arms like a parcel and walks out into the night."""
    t = f - C["carry"]
    a, r = GAIT.at(.6 + max(t - LEAVE, 0) / 24 * .9)
    y0 = GAIT.at(.6)[1].y
    go = ease(t, LEAVE - 3, LEAVE + 8)
    up = ease(t, 0, LEAVE - 4)
    spot, turn = START + OUT * (y0 - r.y), math.atan2(OUT.x, -OUT.y)
    a, r = motion.mix(robot, (dict(robot.hang), Vector()), (a, Vector((r.x, 0, r.z))), go)
    W = where(spot, turn)
    hold = Vector((0, -.86, .42 + .36 * up + r.z))
    key(crate, f, location=W @ hold, rotation_euler=(0, 0, turn))
    key(crate["lid"], f, rotation_euler=(0, 0, 0))
    a["spine"] = X(.10 * (1 - up)) @ (a["spine"] if isinstance(a.get("spine"), Quaternion) else Quaternion())
    for sd, k in ((1, "L"), (-1, "R")):
        rtv02.grip(robot, k, -.2)
        a = motion.touch(robot, f, a, r, k, hold + Vector((sd * .60, .12, .34)), 1, (-sd * .05, -1, -.1), (sd, .5, -.5))
    a["head"] = Quaternion()
    put(robot, f, a, r, spot, turn)
    M, WP = put(lad, f, primm.clear(lad, motion.idle(lad, f, 0)), Vector(), GONE, 0)
    lay_swords(f, M, WP)
    see = FACE[robot]
    a, r, spot, turn = CHASE.at(f)
    turn += (R(170) - turn) * ease(f, CHASE.b - 12, CHASE.b + 4)
    W = where(spot, turn)
    a = look(wind, a, r, W, see, chest=.15)
    reach_ = ease(f, CHASE.b - 14, CHASE.b) * (1 - ease(f, CHASE.b + 22, CHASE.b + 44))
    hands.shape(wind, "R", open=reach_)
    a = motion.touch(wind, f, a, r, "R", (-.16, -.62, 1.34), reach_, (0, -1, .15), (-1, .3, -.6), palm=(0, -.3, -1))
    put(wind, f, a, r, spot, turn)
    for h, spot, turn, size in ((pho, Vector((-1.35, .95, 0)), R(68), 1), (dad, Vector((-1.15, 1.70, 0)), R(80), .62)):
        W = where(spot, turn, size)
        a = motion.idle(h, f, f / 24)
        a["chest"] = X(.05 + .015 * math.sin(f * .12))
        put(h, f, look(h, a, Vector(), W, see, chest=.2), Vector(), spot, turn, size)


ACT = dict(flee=flee, guard=guard, steel=steel, stick=stick, box=box, carry=carry)
for f in frames:
    now = cut(f)
    for d, open_ in zip(place["doors"], (-1.75, 1.9)):
        key(d, f, rotation_euler=(0, 0, open_ if now == "carry" else 0))
    key(place["chairs"][1], f, location=(.62, 2.02, .21) if now == "carry" else CHAIR)     # not in the way out
    key(crate, f, location=BOX if now == "box" else GONE, rotation_euler=(0, 0, 0))
    if now == "flee":
        flee(f)
    else:
        ACT[now](f)
    u = (f - C[now]) / ([*C.values()][list(C).index(now) + 1] - C[now])
    shake = .05 * math.sin((f - 5) * 2.6) * math.exp(-(f - 5) / 4) * (f >= 5) if now == "flee" else 0
    eye, aim, lens = {
        "flee": lambda: (lerp((.0, -3.5, 1.35), (.1, -3.2, 1.35), u), (.0, 1.2, 1.08 + shake), 32),
        "guard": lambda: (lerp((.05, -3.55, 1.35), (.05, -3.10, 1.35), u), (-.10, 1, 1.00), 32),
        "steel": lambda: (lerp((.18, -1.62, 1.50), (.10, -1.42, 1.48), u), lerp((.34, .5, 1.47), (.22, .5, 1.47), u), 31),
        "stick": lambda: (lerp((.05, -1.25, 1.45), (.05, -1.12, 1.45), u), (.10, .42, 1.42), 38),
        "box": lambda: (lerp((-.05, -3.35, 1.40), (-.05, -3.10, 1.36), u), (.15, 1, .98), 32),
        "carry": lambda: (lerp((-1.25, -2.75, 1.45), (-.75, -2.35, 1.45), u), lerp((.62, 1, 1.12), (.80, 1, 1.12), u), 30)}[now]()
    shot(cam, f, eye, aim, lens)
    way = {"steel": (.30, .80, -.60), "stick": (.30, .80, -.55), "box": (.35, .75, -.70)}.get(now, cafe.SUN)
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())
print("built")

# ---------- faces, blue, sounds ----------
if BACK:
    tag = things.stick(lad, "P-03", z=1.33)
    for o in (tag, *tag.children_recursive):
        for f, on in ((1, False), (C["stick"] + 13, True)):
            key(o, f, hide_render=not on)
    T = C["steel"]
    for f, v in ((1, dict(e=.4)), (T - 1, dict(e=.6)), (T, dict(e=.8, o=0)), (T + 50, dict(e=.8, o=0)), (T + 58, dict(e=0, o=.5)), (T + 88, dict(o=.5, sad=0)), (T + 98, dict(o=0, sad=1)), (C["stick"], dict(sad=1)), (C["stop"], dict(sad=1))):
        lad.face.set(f, **v)
    for f in (T + 26, T + 70, C["stick"] + 6, C["box"] + 24):
        motion.blink(lad.face, f)
    for f, v in ((1, dict(scared=1)), (C["guard"] + 24, dict(scared=1)), (C["guard"] + 32, dict(scared=.35)), (HOLD, dict(scared=.4)), (HOLD + 5, dict(scared=1)), (C["stop"], dict(scared=1))):
        dad.face.set(f, **v)
    for f in (40, C["box"] + 20, C["box"] + 66, C["box"] + 108):
        motion.blink(dad.face, f)
    for f, m in ((1, "afraid"), (22, "afraid"), (30, "surprised"), (HOLD, "surprised"), (HOLD + 6, "afraid")):
        pho.face.set(f, calm=1, **{m: 1})
    for f, o_ in ((1, .3), (24, .3), (30, .8), (54, .1), (HOLD, .1), (HOLD + 4, .8)):
        wind.face.set(f, o=o_)
    said = json.load(open(FILM / "sound/board/08d_0.json"))["letters"]
    SAY = C["box"] + SHUT + 14
    for f, g in ((1, .8), (T, .8), (C["box"], .7), (SAY - 2, .7)):
        rtv02.scan(robot, f, glow=g, spot=0)
    for f in range(SAY, SAY + 27, 3):
        rtv02.scan(robot, f, glow=.35 + .65 * ((f - SAY) // 3 % 2))
    rtv02.scan(robot, SAY + 30, glow=.7)
    WALKS = C["carry"] + LEAVE
    wind.face.set(C["carry"], o=.7), wind.face.set(CHASE.b + 20, o=.7), wind.face.set(CHASE.b + 40, o=.1)
else:
    lad.face.set(1, e=.5), dad.face.set(1, scared=1), wind.face.set(1, o=.6), pho.face.set(1, calm=1, afraid=1)
    rtv02.scan(robot, 1, glow=1, spot=0)

spans = zip(list(C.values())[:-1], [v - 1 for v in list(C.values())[1:-1]] + [C["stop"]])
for a, b in spans:
    primm.coat(lad, a, b)
ghost = fx.Phase(lad, wall=((0, 2.699, 0), (0, -1, 0)))
for f in frames:
    if not BACK:
        ghost.at(f, .95 * ease(f, 24, 36), near=1 if f > 24 else 0)
    elif cut(f) == "guard":
        ghost.at(f, 1 - ease(f, 12, 26), near=1 if f < 26 else 0)
    elif cut(f) == "steel":
        t = f - C["steel"]
        body = max(fx.stutter(t, TRY[0], 14), .55 * fx.stutter(t, TRY[1], 14))
        tips = ease(t, TRY[2] - 6, TRY[2]) * (1 - ease(t, 76, 88)) * (1 - .45 * (math.sin(t * 1.9) > .5) * (t > 62))
        ghost.at(f, body, tips=tips)
    else:
        ghost.at(f, 0)
rtv02.crisp(robot, sun)
for o in bpy.data.objects:                                                  # indoors the lamp and the sun light him; the amber patch is his own
    if o.type == "LIGHT" and o.data.type == "SUN" and o.parent == sun:
        o.data.energy = sun.data.energy * .8
cafe.only_people(*[o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"])
if BACK:
    T = C["steel"]
    sounds = [("board/music/betrayal", 1, .34), ("board/fx/phase", 1, 1.0), ("fx/heavy", 6, .45), ("board/08b_0", 34, 1.0), ("board/fx/clang", HOLD - 3, .8), ("fx/swords", HOLD + 17, .7),
              ("board/fx/phase", T + TRY[0], .9), ("board/fx/phase", T + TRY[1], .6), ("board/fx/phase", T + TRY[2], .35, T + 84), ("board/08c_0", T + 82, 1.0),
              ("board/fx/slap", C["stick"] + 13, .9), ("board/fx/lid", C["box"] + SHUT - 2, 1.0), ("board/fx/lock", C["box"] + SHUT + 6, .35), ("board/08d_0", SAY, 1.0),
              ("board/08e_0", C["carry"] + 40, 1.0), ("fx/creak", C["carry"] + 4, .4)]
    steps(sounds, WALK, WALKS, C["stop"] - 20, .6, .9, "fx/heavy", .5)
    steps(sounds, CHASE.move, CHASE.a, CHASE.b - 4, CHASE.t0, 1.25, "fx/step", .5)
else:
    sounds = [("board/music/betrayal", 1, .34), ("board/fx/crash", 1, .7), ("fx/heavy", 6, .45), ("fx/heavy", 18, .45), ("board/fx/phase", 30, 1.0)]
jumps(*place["doors"], place["chairs"][1], cam, cam.data, lad.rig, robot.rig, dad.rig, wind.rig, pho.rig, sun)
render(out, C["stop"], sounds, want)
