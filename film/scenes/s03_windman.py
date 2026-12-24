"""Scene 3, Windman (03a, 03b, 03c): blender -b --python scenes/s03_windman.py -- <out dir> [half] [first-last | frame frame ...]
The wind draws the street for him; steam wipes the drawing out; a lamp post."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, mocap, motion
import s03_extras as extras
from heroes import windman
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#9fc4ea")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = street.build("day")
w, walkers, dog = windman.build(), [extras.walker(i) for i in range(4)], extras.Dog()
spin = windman.hold(w)
cam = kit.camera((0, -5, 1.5), (0, 0, 1))
WALK, RUN, STAND, STROLL = (mocap.Move(n) for n in ("104_19", "16_35", "19_08", "02_01"))
C = dict(run=1, see=97, clang=205, stop=318)
HIT = C["clang"] + 23
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, C["stop"])
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)

PACE, HOLE, LAMP = 1.25, place["manhole"], place["lamp"].location.copy()
START = Vector((-2.45, 26.5, 0))
SLOW = C["clang"] - 52                                                   # the picture goes out: he brakes
clock = lambda f: .3 + (min(f, SLOW) + max(f - SLOW, 0) * .62) / 24 * PACE
TO = (LAMP - HOLE).xy.normalized()
TURN = math.atan2(TO.x, -TO.y)                                           # from the manhole straight at the lamp
AT = LAMP - Vector((*TO, 0)) * .27                                       # where his feet stop
half_step = (lambda c: (c[1] - c[0]) / 2 / PACE * 24)(RUN.cycle(.3))
sounds = [("board/music/powers", 1, .30), ("board/fx/wind", 1, .55), ("board/03a_0", 14, 1.0), ("board/fx/steam", 128, .75), ("board/03b_0", SLOW + 8, 1.0), ("board/fx/clang", HIT, 1.0)]
sounds += [("fx/step", round(k * half_step) + 4, .5) for k in range(int(SLOW / half_step))]

bent = place["lamp_bent"]
bent.rotation_euler.z = math.atan2(-TO.y, -TO.x)
bent.location.z = -20


def splat(f):
    """Face on the pole, arms and one leg flung out; then he comes off it, dizzy."""
    t = f - HIT
    off = ease(t, 34, 48)
    ring = math.sin(t * 1.9) * math.exp(-t / 9) * .06
    a = motion.idle(w, f, f / 24)
    a["spine"], a["chest"], a["neck"] = X(.20 * (1 - off) - .06 * off), X(.36 * (1 - off) - .10 * off), X(.30 * (1 - off))
    a["head"] = X(.10 * (1 - off)) @ Yt(.10 * math.sin(t * .22) * off) @ Zt(.12 * math.sin(t * .17) * off)
    r = Vector((0, -.05 + .30 * off, -.05))
    a.update(motion.planted(w, r, .10))
    if off < 1:                                                          # one leg still in the air behind him
        up = (1 - ease(t, 10, 26))
        for b, d in (("thigh.L", (.16, .34, -1)), ("shin.L", (.10, .95, -.55)), ("foot.L", (.10, -.55, -.85))):
            base = (Vector(w.joints[b][1]) - Vector(w.joints[b][0])).rotation_difference(Vector(d))
            now = a[b] if isinstance(a[b], Quaternion) else (Vector(w.joints[b][1]) - Vector(w.joints[b][0])).rotation_difference(Vector(a[b]))
            a[b] = now.slerp(base, up)
    for sd, k in ((1, "L"), (-1, "R")):
        fling = 1 - ease(t, 12, 30)
        a["arm." + k] = Vector((sd * .30, -.10, -1)).lerp(Vector((sd * 1, -.28, .10 + ring)), fling)
        a["fore." + k] = Vector((sd * .10, -.30, -1)).lerp(Vector((sd * .9, -.45, .45 + ring)), fling)
        a["hand." + k] = Vector((sd * .05, -.30, -1)).lerp(Vector((sd * .8, -.3, .7)), fling)
    hurt = ease(t, 44, 58)
    a = motion.touch(w, f, a, r, "L", (.05, r.y - .10, 1.66), hurt, (-.35, .30, 1), (1, -.2, -.5))
    grope = ease(t, 50, 66)                                              # the other hand looks for the fan
    a = motion.touch(w, f, a, r, "R", (-.42 + .10 * math.sin(t * .25), r.y - .46, 1.02), grope, (-.3, -1, -.1), (-1, .3, -.6))
    return a, r


def wind_at(f):
    if f < C["clang"]:
        a, r = RUN.on(w, clock(f), .3, .12)
        lost = ease(f, SLOW - 4, SLOW + 14)
        a = windman.carry(w, a)
        a["head"] = Zt(.45 * math.sin((f - SLOW) * .16) * lost) @ X(-.10 * lost) @ a["head"]
        if lost:                                                         # the free hand gropes ahead
            a = motion.touch(w, f, a, r, "L", (.22, r.y - .62, 1.28 + .05 * math.sin(f * .4)), lost, (0, -1, .25), (.8, .2, -1))
        return a, r, START, 0
    if f < HIT:
        end = RUN.on(w, 3, .3, .12)[1]
        a, r = RUN.on(w, 3 - (HIT - f) / 24 * PACE, .3, .12)
        a = windman.carry(w, a)
        a = motion.touch(w, f, a, r, "L", (.34, r.y - .55, 1.20), 1, (0, -1, .25), (.8, .2, -1))
        return a, r, AT - Matrix.Rotation(TURN, 3, "Z") @ Vector((0, end.y, 0)), TURN
    return *splat(f), AT, TURN


# ---------- people: (who, x, y at the start of the shot, way: -1 to the camera, seconds into the walk) ----------
CROWD = {"run": ((-5.6, 24.2, -1, 0), (-6.3, 25.5, 1, .4), (-5.7, 30.0, -1, .9), (-6.6, 18.8, 1, .2)),
         "see": ((-5.7, 18.6, -1, .3), (-5.9, 13.2, 1, 0), (-6.6, 19.5, -1, .7), (-5.6, 9.4, 1, .5)),
         "clang": ((-6.75, 3.3, 0, 0), (-7.75, 4.2, 0, .6), (-8.2, 9.5, -1, .2), (-7.2, 14, -1, .7))}


def walker_at(i, h, f, now, him):
    x, y, way, t0 = CROWD[now][i]
    t = (f - C[now]) / 24
    if way:
        a, r = STROLL.on(h, 1 + t0 + t * .95, 1.0)
        base = STROLL.on(h, 1 + t0, 1.0)[1]
        spot, turn = Vector((x, y, street.PAVE)), 0 if way < 0 else math.pi
        r = Vector((r.x, r.y - base.y, r.z))
    else:                                                                # they saw it happen
        a, r = STAND.at(h, 2 + t0 + t, .02)
        a = motion.calm(h, a, 1)
        spot, turn = Vector((x, y, street.PAVE)), math.radians(62 + 8 * i)
        jump = ease(f, HIT, HIT + 5) * (1 - ease(f, HIT + 60, HIT + 80))
        a["chest"] = X(-.10 * jump) @ a["chest"]
        for sd, k in ((1, "L"), (-1, "R")):
            if i == 0 or k == "R":
                hands.shape(h, k, open=.5 * jump)
                a = motion.touch(h, f, a, r, k, (sd * .05, r.y - .185, 1.535), jump, (-sd * .45, .12, 1), (sd * 1, -.1, -.8), palm=(0, 1, 0))
    where = spot + Matrix.Rotation(turn, 3, "Z") @ Vector((0, r.y, 0))
    d = Matrix.Rotation(-turn, 3, "Z") @ (him - where)
    side = max(-1.0, min(1.0, math.atan2(d.x, -d.y)))                     # heads follow him as he passes
    a["head"] = Zt(side * (1 if abs(math.atan2(d.x, -d.y)) < 2.2 else 0)) @ X(.04)
    return a, r, spot, turn


ring = fx.Wind(fx.around((0, 0, 0), .85, .3, 2.1, 8, .9, seed=4), width=.03, speed=.8, long=.8)
flow = []
for y in (26, 14):
    flow += fx.around((-4.75, y, 0), .5, .8, 3.6, 5, 1.1, seed=y)
for y in (22, 12.6):
    flow += fx.stream([(1.0, y - 6, 1.0), (1.4, y - 2.5, 1.1), (2.6, y, 1.65), (2.4, y + 3.5, 1.1), (1.2, y + 8, 1.3)], 4, .3, y)
for y in (24, 14, 8):
    flow += fx.stream([(-5.0, y - 6, 1.1), (-5.3, y - 2, 1.4), (-4.9, y + 2, 1.0), (-5.4, y + 7, 1.5)], 3, .5, y)
past = fx.Wind(flow, width=.035)
jet = fx.Steam(size=.95, reach=3.3, life=38, count=30, spread=.22, seed=3)
cloud = fx.Cloud(HOLE + Vector((-.45, -.25, 1.0)), (.95, .75, 1.05), .78)
pole = LAMP + Vector((0, 0, 1.55))
stars = fx.Burst(pole + Vector((.05, -.25, .25)), "stars", (.35, -.6, .6), speed=1.7, seconds=1.2)
flakes = [fx.Burst(LAMP + Vector((.1 * i, -.1, 3.6 - .5 * i)), "snow", (.2 - .3 * i, -.5, -.1), count=30, size=.06, speed=1.1, seconds=.95, seed=i) for i in range(2)]
loose, loose_spin = windman.fan()                                        # the fan that flies out of his hand
held = [o for o in spin.parent.children_recursive if o.type == "MESH"]
free = [o for o in loose.children_recursive if o.type == "MESH"]
LIE = Vector((-3.55, 2.45, .055))

for f in frames:
    now = cut(f)
    a, r, spot, turn = wind_at(f)
    step_up = street.PAVE * (ease(f, HIT - 7, HIT - 3) if now == "clang" else 0)
    w.pose(f, a, r)
    him = spot + Matrix.Rotation(turn, 3, "Z") @ Vector((r.x, r.y, 0))
    key(w.rig, f, location=spot + Vector((0, 0, step_up)), rotation_euler=(0, 0, turn))
    key(spin, f, rotation_euler=(0, math.radians(31 * f), 0))
    for i, h in enumerate(walkers):
        a, r, p, q = walker_at(i, h, f, now, him)
        h.pose(f, a, r)
        key(h.rig, f, location=p, rotation_euler=(0, 0, q))
    t = (f - C["see"]) / 24
    if now == "clang":
        dog.at(f, (-1.0, 9, -5), 0)
    else:
        dog.at(f, (-.65, 13.5 - 1.35 * t if now == "see" else 21 - 1.35 * (f / 24), 0), 0, step=1.35 * f / 24, stride=1, look=-.5)
    ring.root.location = him
    ring.root.keyframe_insert("location", frame=f)
    ring.at(f, ease(f, 1, 10) * (1 - ease(f, SLOW - 6, SLOW + 12)))
    past.at(f, ease(f, 1, 10) * (1 - ease(f, SLOW - 6, SLOW + 12)))
    jet.at(f, ease(f, 118, 130) if now != "clang" else 1 - .75 * ease(f, HIT + 20, HIT + 60), HOLE, (.10 - .55 * ease(f, SLOW, SLOW + 30), -.16, 1) if now != "clang" else (.25, .1, 1))
    cloud.at(f, 0 if now != "clang" else 1 - ease(f, HIT + 6, HIT + 44))
    stars.at(f, (f - HIT) / 30, cam)
    for i, b in enumerate(flakes):
        b.at(f, (f - HIT - 2 - 4 * i) / 23, cam)
    hit = f >= HIT
    key(place["lamp"], f, location=(*LAMP.xy, -20 if hit else street.PAVE))
    wob = math.sin((f - HIT) * 1.7) * math.exp(-(f - HIT) / 8) * .05 if hit else 0
    key(bent, f, location=(*LAMP.xy, street.PAVE if hit else -20), rotation_euler=(wob, 0, bent.rotation_euler.z))
    fly = min(max((f - HIT) / 17, 0), 1)
    hop = 4 * fly * (1 - fly) * 1.0 if fly < 1 else .10 * abs(math.sin((f - HIT - 17) * .42)) * math.exp(-(f - HIT - 17) / 5)
    p = lerp((AT.x + .5, AT.y - .3, 1.5), LIE, fly)
    key(loose, f, location=(p[0], p[1], p[2] + hop), rotation_euler=(math.radians(-90) * fly - 6.28 * (1 - fly), .5 * (1 - fly), 2.1 + 5 * (1 - fly)))
    key(loose_spin, f, rotation_euler=(0, math.radians(34 * min(f, HIT + 17) + 60 * (1 - math.exp(-max(f - HIT - 17, 0) / 9))), 0))
    for o in held:
        key(o, f, hide_render=hit)
    for o in free:
        key(o, f, hide_render=not hit)
    for group, on in ((w.open, hit), (w.fist, not hit)):                 # the right hand opens when the fan goes
        for k, o in group:
            if k == "R":
                for x in (o, bpy.data.objects[o.name + ".ink"]):
                    key(x, f, hide_render=not on)
    if now == "clang":
        k = math.sin((f - HIT) * 2.3) * math.exp(-(f - HIT) / 5) * .06 if hit else 0
        v = ease(f, HIT + 10, C["stop"])
        shot(cam, f, lerp((-2.45, -2.35, 1.35 + k), (-2.75, -1.95, 1.35 + k), v), (-3.95, 2.5, 1.22 + k), 33)
    else:
        back = 3.7 + 1.9 * ease(f, 112, SLOW + 2)
        shot(cam, f, (-2.65 + .5 * ease(f, 112, SLOW), him.y - back, 1.0), (-2.25 + .45 * ease(f, 112, SLOW), him.y, 1.12), 27)

see = fx.Sight(keep=[w, *[o for o in free + held]])
for f in frames:
    if cut(f) == "clang":
        see.at(f, 0)
    else:
        see.at(f, ease(f, C["see"], C["see"] + 9), reach=70 * ease(f, C["see"] + 2, C["see"] + 34) ** 2, centre=Vector((-2.4, START.y - 2.4 * clock(f), 1)), wipe=70 * ease(f, SLOW + 2, SLOW + 34) ** 2, steam=HOLE + Vector((0, 0, 1)))
for f, o in ((1, 0), (SLOW - 2, 0), (SLOW + 6, .55), (HIT - 2, .55), (HIT, 0), (HIT + 34, 0), (HIT + 42, .5), (HIT + 60, .3)):
    w.face.set(f, o=o)
for f, e in ((HIT - 2, 0), (HIT, 1), (HIT + 30, 1), (HIT + 40, 0)):
    w.face.set(f, e=e)
for i, h in enumerate(walkers):
    for f in (30 + 13 * i, 120 + 9 * i, HIT + 40 + 11 * i):
        h.face.set(f - 2, blink=0), h.face.set(f, blink=1), h.face.set(f + 3, blink=0)
    h.face.set(HIT, shocked=0), h.face.set(HIT + 5, shocked=1)
jumps(cam, cam.data, w.rig, *[h.rig for h in walkers], dog.root, place["lamp"], bent)
render(out, C["stop"], sounds, want)
