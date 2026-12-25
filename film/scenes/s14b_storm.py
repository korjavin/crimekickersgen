"""Scene 14f: blender -b --python scenes/s14b_storm.py -- <out dir> [half] [first-last | frame frame ...]
Primm turns blind Windman towards the robots; one swing of the fan throws them all on a heap at the far end. The ceiling cracks. No steel is near Primm now: he turns blue and runs into the wall."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s14b_extras import HEAP, RUN, Heap, Roof, ahead, begin, fuss, pale, rock
from s12a_extras import R, STAGE, Quaternion, Vector, X, Yt, Zt, away, between, look, onto, pick, put, stance, to, where
import fx, hands, kit, motion
from heroes import phoboman, primm, windman
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv)
C = dict(aim=1, storm=47, crack=172, blue=200, wall=254, stop=290)
SWING, DOWN = C["storm"] + 14, C["storm"] + 104                             # the fan comes forward; the ceiling begins to crack
frames = pick(want, C["stop"])
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
knight, wind, blob = primm.build(), windman.build(), phoboman.build()
spin = windman.hold(wind)
heap, roof = Heap(), Roof(sky=False)
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
AT = Vector((-1.7, 1.9, 0))
WAY = to(AT, HEAP)
W = where(AT, WAY)
nose = W @ Vector((-.16, -1.05, 1.45))
gale = fx.Wind(fx.storm(nose, HEAP + Vector((-1.0, -.3, 1.6)), 1.7, 30, seed=2), width=.075, speed=1.8, long=.55)
whirl = fx.Wind(fx.around(HEAP + Vector((-.3, -.2, 0)), 1.9, .3, 3.0, 7, 1.0, 3), width=.06, speed=1.3, long=.5, name="whirl")
mist = [fx.Cloud((0, 0, 0), (2.6, .5, .5), .95, 30, 2 + i, f"mist{i}") for i in range(2)]
dust = [fx.Burst((0, 0, 0), "dust", (0, 0, -1), count=10, size=.34, speed=.7, seconds=1.4, seed=i) for i in range(4)]
pale(dust)
thuds = [fx.Burst((0, 0, 0), "dust", (0, 0, 1), count=9, size=.42, speed=1.4, seconds=.9, seed=8 + i) for i in range(3)]
chips = [rock("chip", .06 + .02 * (i % 3), i) for i in range(16)]


def wind_at(f):
    """Blind he is turned round by the shoulders; then draws back, swings, stands against the kick of his own storm."""
    n = f - C["aim"]
    if cut(f) == "aim":
        turned = ease(n, 9, 26)
        a, r = motion.idle(wind, f, f / 24), Vector((0, 0, -.05))
        ready = ease(n, 32, 44)
        a["spine"], a["chest"] = X(.06), Zt(.18 * math.sin(math.pi * turned) - .12 * ready) @ X(.03)
        a = windman.carry(wind, a)
        hop = lambda t0: .05 * math.sin(math.pi * min(max((n - t0) / 8, 0), 1))
        a = stance(wind, a, r, {"L": (.08, -.12, hop(9), 0, 0), "R": (-.08, .12, hop(17), 0, 0)})
        hands.shape(wind, "L", open=.8 * (1 - ready), fist=.9 * ready)
        a = motion.touch(wind, f, a, r, "L", Vector((.34, -.50, 1.12 + .04 * math.sin(n * .3))).lerp(Vector((.34, -.28, 1.05)), ready), 1, (.2, -1, .1), (1, .3, -.6), palm=(-.2, 0, -1))
        a["head"] = Zt(.45 * (1 - turned)) @ X(-.06 + .12 * ready) @ Yt(.12 * (1 - turned))
        return a, r, WAY - R(62) * (1 - turned)
    push = -ease(f, C["storm"], SWING - 5) + 2 * ease(f, SWING - 5, SWING) - ease(f, DOWN - 14, DOWN + 4)
    k, sway = max(push, 0), .03 * math.sin(f * .7) * (f > SWING)
    rest = ease(f, DOWN - 14, DOWN + 4)
    a = motion.idle(wind, f, f / 24)
    a["hips"], a["spine"], a["chest"] = X(.12 * k), X(.16 * push) @ Zt(-.18 * (1 - k)), X(.24 * push + sway * k) @ Zt(.22 * k - .30 * (1 - k) * (1 - rest))
    r = Vector((0, .10 - .20 * k, -.13 + .06 * rest))
    a["head"] = X(.10 * k) @ Zt(-.05)
    a = stance(wind, a, r, {"L": (.05, -.34, 0), "R": (-.05, .36, .02, .12, -.4)})
    a = motion.touch(wind, f, a, r, "R", (-.30 + .14 * k, -.38 - .52 * k, 1.20 + .22 * k + .012 * math.sin(f * 2.2) * k), 1, (0, -1, .10), (-1, .3, -.7), palm=(1, 0, 0))
    hands.shape(wind, "L", open=.7)
    a = motion.touch(wind, f, a, r, "L", (.52, -.10 + .20 * k, 1.05), 1, (.35, -.7, -.5), (1, .3, -.4))
    return a, r, WAY


def knight_aim(f, M, Ww, turn):
    """Behind Windman, both hands on his shoulders."""
    n = f - C["aim"]
    go = ease(n, 34, 44)
    spot = AT - ahead(turn) * (.56 + .30 * go)
    Wk = where(spot, turn)
    a, r = motion.idle(knight, f, f / 24), Vector((0, 0, -.03))
    a["spine"], a["chest"] = X(.10 * (1 - go)), X(.06)
    a = primm.clear(knight, a)
    hop = lambda t0: .05 * math.sin(math.pi * min(max((n - t0) / 8, 0), 1))
    a = stance(knight, a, r, {"L": (.06, -.06, hop(11) + hop(34)), "R": (-.06, .10, hop(19) + hop(39))})
    for s, k in ((1, "L"), (-1, "R")):
        J = Vector(wind.joints["arm." + k][0])
        p = Wk.inverted() @ onto(Ww, M, wind, "chest", J + Vector((-s * .015, .0, .085)))
        hands.shape(knight, k, open=.2)
        a = motion.touch(knight, f, a, r, k, p + Vector((0, -.05, 0)), 1 - go, (-s * .1, -1, -.25), (s, .3, -.4), palm=(0, -.2, -1))
    a = look(knight, a, r, Wk, between(f, [(1, AT + Vector((0, 0, 1.6))), (15, HEAP + Vector((-2, 0, 1.6)))], 8), 1, 1.2, .3)
    return a, r, spot


for f in frames:
    now, n = cut(f), f - C[cut(f)]
    u = n / ([*C.values()][list(C).index(now) + 1] - C[now])
    fuss(place, f)
    for o, at, _ in place["crowd"]:                                         # half a face at the edge of the picture is worse than nobody
        key(o, f, hide_render=f >= C["wall"] and at.x < -2.6 and at.y > -1.2)
    if now in ("aim", "storm"):
        a, r, turn = wind_at(f)
        M = wind.pose(f, a, r)
        put(wind, f, AT, turn)
    else:
        away(wind, f)
    if now == "aim":
        a, r, spot = knight_aim(f, M, where(AT, turn), turn)
        knight.pose(f, a, r)
        put(knight, f, spot, turn)
    elif now == "storm":                                                    # shelters behind his friend, coat in the draught
        a, r = motion.idle(knight, f, f / 24), Vector((0, .05, -.16))
        a["spine"], a["chest"] = X(.22), X(.10 + .02 * math.sin(f * .6)) @ Zt(-.2)
        a = stance(knight, a, r, {"L": (.08, -.26, 0), "R": (-.08, .30, .03, .3, -.3)})
        hands.shape(knight, "L", open=.8), hands.shape(knight, "R", fist=.6)
        up = 1 - ease(f, DOWN - 16, DOWN)
        a = motion.touch(knight, f, a, r, "L", (.10, -.42, 1.52), up, (-.7, -.4, .5), (1, -.2, -.3), palm=(0, -1, 0))
        a["head"] = X(.10 - .35 * ease(f, DOWN + 3, DOWN + 12)) @ Zt(.15)
        knight.pose(f, a, r)
        put(knight, f, (-2.45, 1.10, 0), WAY + .10)
    elif now == "blue":
        W2 = where((-4.1, 1.95, 0), R(-105))
        a, r = motion.idle(knight, f, f / 24), Vector((0, 0, -.02))
        a = primm.clear(knight, a)
        back = 1 - ease(n, 9, 17)                                           # first he looks at the heap behind him
        raise_, go = ease(n, 12, 22), ease(n, 42, 52)
        a["spine"], a["chest"] = X(.10 * go), Zt(-.55 * back) @ X(.03 + .14 * go)
        a = stance(knight, a, r + Vector((0, -.10 * go, -.06 * go)), {"L": (.06, -.10 - .12 * go, 0), "R": (-.06, .12, 0, .3 * go)})
        r = r + Vector((0, -.10 * go, -.06 * go))
        hands.shape(knight, "R", open=.85 * raise_ * (1 - go), fist=.9 * go)
        a = motion.touch(knight, f, a, r, "R", (-.20 + .02 * math.sin(n * .2), -.46, 1.44), raise_ * (1 - go), (.15, -.25, 1), (-1, .2, -.8), palm=(.35, 1, 0))
        a = look(knight, a, r, W2, between(f, [(1, HEAP + Vector((0, 0, 1.4))), (C["blue"] + 11, W2 @ Vector((-.18, -.46, 1.42))), (C["blue"] + 40, (-7.5, 1.4, 1.5))], 8), 1, 1.35, .25)
        knight.pose(f, a, r)
        put(knight, f, (-4.1, 1.95, 0), R(-105))
    elif now == "wall":
        a, r = RUN.on(knight, .3 + n / 24, .3, .1)
        r = Vector((r.x, r.y - RUN.on(knight, .3, .3, .1)[1].y, r.z))
        a = primm.clear(knight, a)
        a = motion.touch(knight, f, a, r, "R", (-.16, r.y - .74, 1.45), ease(n, 4, 12), (0, -1, .1), (-1, .3, -.4), palm=(0, 0, -1))
        knight.pose(f, a, r)
        put(knight, f, (-5.35, 2.1, 0), R(-90))
    else:
        away(knight, f)
    # Pho-boman holds on to the edge of the stage
    if now == "storm":
        a, r = motion.idle(blob, f, f / 24), Vector((0, 0, -.14))
        a["spine"], a["chest"], a["head"] = X(.20), X(.10) @ Yt(.02 * math.sin(f * .8)), Zt(.35)
        a = stance(blob, a, r, {"L": (.10, -.10, 0), "R": (-.10, .10, 0)})
        for s, k in ((1, "L"), (-1, "R")):
            hands.shape(blob, k, fist=.8)
            a = motion.touch(blob, f, a, r, k, (s * .38, -.40, 1.05), 1, (-s * .2, -.8, .5), (s, .3, -.4))
        blob.pose(f, a, r)
        put(blob, f, (-2.9, 6.25, STAGE), .75)
    else:
        away(blob, f)
    key(spin, f, rotation_euler=(0, R(6 * f + 38 * max(0, min(f, DOWN - 10) - C["storm"])), 0))
    # robots, wind, steam, ceiling
    lands = heap.fly(f, SWING + 2) if now in ("aim", "storm") else heap.lie(f, math.exp(-n * .3) if now == "crack" else 0)
    if f == frames[0]:
        print("INFO last robot lands", round(max(Heap.fly(heap, 0, SWING + 2))))
        heap.fly(f, SWING + 2) if now in ("aim", "storm") else heap.lie(f)
    blow = ease(f, SWING - 2, SWING + 4) * (1 - ease(f, DOWN - 16, DOWN - 2)) if now == "storm" else 0
    gale.at(f, blow), whirl.at(f, blow * ease(f, SWING + 14, SWING + 26))
    gone = ease(f, SWING, SWING + 26)
    for c, p in zip(mist, (Vector((2.6, 4.6, .45)), Vector((-3.6, 4.4, .45)))):
        c.at(f, (1 - gone) if now in ("aim", "storm") else 0, p.lerp(HEAP + Vector((.5, .5, 1.2)), gone * .8))
    for i, b in enumerate(thuds):
        b.at(f, (f - SWING - 36 - 17 * i) / 22 if now == "storm" else 0, cam, HEAP + Vector((-1.6 + .5 * i, -1.2, .1)))
    for i, b in enumerate(dust):
        b.at(f, (f - (DOWN + 4 + 7 * i if now == "storm" else C["crack"] + 3 + 5 * i)) / 34 if now in ("storm", "crack") else 0, cam, Vector((-1.4 + .9 * i, 2.0 + .5 * (i % 2), 3.62)))
    for i, o in enumerate(chips):
        t = (f - (DOWN + 2 if now == "storm" else C["crack"]) - 1.7 * i) / 24
        z = 3.65 - 4.9 * t * t if t > 0 else -9
        key(o, f, location=(-1.7 + .23 * i, 1.5 + .43 * (i * 7 % 5), z if z > .03 else (.03 if t > 0 else -9)), rotation_euler=(min(t, .86) * 7, i, 0))
    s = .010 * math.sin(f * 2.2) * blow + .02 * math.sin(f * 2.6) * math.exp(-abs(f - DOWN - 3) * .2) * (f >= DOWN + 3)
    see = {"aim": lambda: (lerp((.15, -.85, 1.55), (-.05, -.55, 1.55), u), (-1.85, 1.95, 1.38), 34),
           "storm": lambda: (lerp((1.10, -4.9, 1.75 + s), (1.35, -4.6, 1.85 + s), u), lerp((1.35, 3.0, 1.55 + s), (1.50, 3.0, 1.75 + s), u), 25),
           "crack": lambda: (lerp((.3, -2.6, .95), (.2, -2.3, .95), u), (0, 2.1, 3.35 + .02 * math.sin(f * 2.4)), 25),
           "blue": lambda: (lerp((-6.35, .75, 1.50), (-6.15, .85, 1.52), u), (-4.0, 1.95, 1.40), 30),
           "wall": lambda: (lerp((-3.5, -.55, 1.55), (-3.7, -.45, 1.5), u), (-6.5, 2.1, 1.22), 27)}[now]()
    shot(cam, f, *see)
    way = (.72, .30, -.62) if now == "blue" else (-.62, .45, -.62) if now == "wall" else (-.42, .72, -.75)
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())
roof.crack(DOWN)
for a, b in ((C["aim"], C["storm"] - 1), (C["storm"], C["crack"] - 1), (C["blue"], C["wall"] - 1), (C["wall"], C["stop"])):
    if frames[-1] >= a and frames[0] <= b:
        primm.coat(knight, max(a, frames[0]), min(b, frames[-1]))
ghost = fx.Phase(knight, wall=((-7.5, 0, 0), (1, 0, 0)))
B = C["blue"]
for f in frames:
    ghost.at(f, .9 * ease(f, B + 24, B + 40) if f < C["wall"] else 1, tips=ease(f, B + 14, B + 24), near=1 if f >= C["wall"] else 0)
for f, v in ((1, dict(o=0, e=0, up=.3)), (30, dict(e=0, up=.3)), (42, dict(e=.7, up=0, down=.8)), (SWING, dict(e=.7, o=0, down=1)), (DOWN - 10, dict(e=.7, down=1)), (DOWN + 4, dict(e=.2, down=0, up=.5))):
    wind.face.set(f, **v)
for f, v in ((1, dict(down=.3, up=0, e=0, o=0)), (C["storm"], dict(down=.8)), (DOWN + 4, dict(down=0, up=.8)), (B, dict(up=0, down=0, e=0)), (B + 20, dict(up=0, o=0)), (B + 27, dict(up=1, o=.45)), (B + 36, dict(up=.4, o=0, e=.5)), (B + 44, dict(up=0, down=.6, e=.45))):
    knight.face.set(f, **v)
for f in (20, B + 10, B + 34):
    motion.blink(knight.face, f)
blob.face.set(1, angry=.6)
jumps(cam, cam.data, sun, *(h.rig for h in (knight, wind, blob)))
sounds = [("board/music/fight", 1, .30), ("board/fx/steam", 1, .25, C["storm"]), ("board/fx/slap", 8, .25), ("board/fx/wind", SWING - 4, .75, DOWN + 6), ("board/fx/storm", SWING - 4, .55, DOWN + 4), *[("board/fx/clang", SWING + 38 + 11 * i, .32) for i in range(5)], ("board/fx/crash", SWING + 58, .45),
          ("board/fx/crack", DOWN, .9), ("board/fx/crack", C["crack"] + 6, .7), ("fx/creak", C["crack"] + 2, .5), ("board/fx/phase", B + 14, .7), ("board/fx/phase", C["wall"] + 14, .8), *[("fx/step", C["wall"] + 1 + 7 * i, .6) for i in range(3)]]
render(out, C["stop"], sounds, want)
