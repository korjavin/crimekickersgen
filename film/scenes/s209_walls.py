"""Film two, scene 9, four walls: blender -b --python scenes/s209_walls.py -- <out dir> <box|lost> [half] [first-last | frame frame ...]
box (209a): Windman in the box: he snaps the fan, four walls light up, and after them there is nothing.
lost (209b-d): the three have lost the wheels at the crossing and point in three directions; the boss runs into a shelf; the boss alone in the dark, without his smile."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import fx, hands, kit, motion
from heroes import boss, phoboman, primm, tiebi, windman
from mathutils import Quaternion, Vector
from s07_people import X, Yt, Zt, between, moods, where
from s09_common import RUN
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import Stroll, cutter, look, parse, put, span, stand, to
import two_walls as tw
from two_walls import at

out, part, half, want = parse(sys.argv, ("box", "lost"))
BOX = part == "box"
C = dict(walls=1, stop=145) if BOX else dict(ways=1, post=121, hello=229, alone=267, stop=349)
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
lad, dad, pho, chief, wind = (None,) * 5
if BOX:
    wind = windman.build()
    moods(wind.face, 5)
    spin = windman.hold(wind)
    cube = tw.cube()
else:
    lad, dad, pho, chief = primm.build(), tiebi.build(), phoboman.build(), boss.build()
    moods(dad.face), moods(lad.face)
heroes = [h for h in (lad, dad, pho, chief, wind) if h]
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)
kit.clean_light()

if BOX:
    SNAP, CALL, NARR = 12, 34, 84
else:
    WHEELS, NO = 14, 76
    CAME = {dad: Stroll(dad, (1.10, -3.5, 0), (.95, -1.05, 0), -6, 1.35), lad: Stroll(lad, (-.05, -4.1, 0), (-.10, -1.45, 0), -6, 1.35, t0=1.3), pho: Stroll(pho, (-1.35, -3.0, 0), (-1.15, -1.0, 0), -8, 1.6)}
    POINTS = {dad: WHEELS + 36, lad: NO + 12, pho: NO + 24}
    POST = Vector((2.6, 8.6, 0))                                           # the first shelf after the crossing
    FLUSH, CHEEK = .19, .105                                               # his spot before the steel; from the neck joint to the cheek
    race = Stroll(chief, POST + Vector((-3.6, 0, 0)), POST + Vector((-FLUSH, 0, 0)), C["post"], 1.0, RUN, .3, go=False, stop=False)
    HIT = race.b
    stars = fx.Burst(POST + Vector((-.10, -.12, 1.74)), "stars", (-1, -.7, .5), size=.10)
    HELLO = C["hello"] + 20
    gropes = Stroll(chief, (-.55, .25, 0), (.75, -.55, 0), C["hello"], .55)


def ways_at(h, f):
    """They come after the wheels, stop, and point in three directions."""
    if h not in CAME:
        return None
    go, i = CAME[h], heroes.index(h)
    aim = between(f, {dad: [(1, (.3, 6, 1.5)), (WHEELS + 24, (6, 0, 1.5)), (NO + 6, (-.1, -1.4, 1.7)), (NO + 30, (6, 0, 1.6))],
                      lad: [(1, (0, 6, 1.6)), (WHEELS + 8, (.95, -1.0, 1.7)), (NO + 6, (-6, 0, 1.7))],
                      pho: [(1, (0, 6, 1.4)), (WHEELS + 20, (.9, -1.0, 1.7)), (NO + 6, (-.1, -1.4, 1.7)), (NO + 22, (-1.0, 1.2, 4.2))]}[h], 9)
    Wd = where(go.end, go.turn)
    a, r, spot, turn = go.at(f, stand(h, f, Wd, (0, 6, 1.5), 0, i)[0])
    a = look(h, a, r, where(spot, turn), aim, 1, 1.2, .25)
    if h is lad:
        a = primm.clear(lad, a)
    k, d = {dad: ("R", Vector((-1, -.18, .10))), lad: ("L", Vector((1, -.16, .16))), pho: ("L", Vector((.80, -.20, .75)))}[h]
    d.normalize()
    on = ease(f, POINTS[h] - 9, POINTS[h])
    J = h.joints
    long = sum((Vector(J[b + k][1]) - Vector(J[b + k][0])).length for b in ("arm.", "fore.", "hand."))
    hands.shape(h, k, point=on)
    jab = .03 * math.sin((f - POINTS[h]) * .6) * math.exp(-max(f - POINTS[h], 0) * .08) * (f > POINTS[h])
    a = motion.touch(h, f, a, r, k, Vector(J["arm." + k][0]) + r + d * long * (.95 + jab), on, d, (0, .5, -1), palm=(0, 0, -1) if h is not pho else (0, -1, 0))
    return a, r, spot, turn


def post_at(f):
    """Face first; then down the post, still smiling."""
    if f < HIT:
        a, r, spot, turn = race.at(f)
        a = look(chief, a, r, where(spot, turn), POST + Vector((-1.2, -4.0, 1.5)), .6 * (1 - ease(f, HIT - 8, HIT - 2)), 1.2, .1)      # looks back at us, not ahead
        return a, r, spot, turn
    n = f - HIT
    down, sit = ease(n, 8, 46), ease(n, 30, 66)
    J = chief.joints
    thigh, shin = ((Vector(J[b + ".L"][1]) - Vector(J[b + ".L"][0])).length for b in ("thigh", "shin"))
    bounce = .05 * math.sin(min(n, 8) / 8 * math.pi)
    a = motion.idle(chief, f, f / 24)
    t = Vector((0, -.02 - .20 * down * (1 - sit) - .72 * sit, -1 + .30 * sit)).normalized()
    b_ = Vector((0, .02 + 1.25 * down, -1 + .92 * down)).normalized()
    ankle = J["foot.L"][0][2] - .03 * down
    r = Vector((0, .03 + bounce + .16 * sit, ankle - (t.z * thigh + b_.z * shin) - J["thigh.L"][0][2]))
    for sd, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k] = t + Vector((sd * .10, 0, 0)), b_ + Vector((sd * .03, 0, 0))
        a["foot." + k] = Vector((sd * .1, -1, -.12)).lerp(Vector((sd * .1, .75, -1)), down)
    tilt, r0 = .04, Vector(r)
    for _ in range(7):                                                     # leans until his cheek lies on the steel
        a["spine"], a["chest"] = X(tilt * .7), X(tilt)
        a["neck"], a["head"] = Zt(-.50) @ X(tilt * .7), Zt(-.95) @ Yt(.10 + .16 * sit)
        tilt = min(max(tilt + 1.3 * (chief.pose(f, a, r0)["head"].translation.y + FLUSH - CHEEK), 0), .8)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(chief, k, open=.9)
        p = Vector((sd * .080, -FLUSH - .085, r.z + 1.36 - .12 * sit - .10 * sd))     # both hands hold on to the post
        a = motion.touch(chief, f, a, r, k, p, ease(n, -2, 3), (-sd * .12, -1, .35), (sd, .4, -.7), palm=(-sd, 0, 0))
    return a, r, POST + Vector((-FLUSH, 0, 0)), race.turn


def alone_at(f):
    a, r, spot, turn = gropes.at(f)
    Wd = where(spot, turn)
    a["spine"], a["chest"] = X(.05), X(.06)
    ahead = spot + Vector((math.sin(turn), -math.cos(turn), 0)) * 3
    side = Vector((math.cos(turn), math.sin(turn), 0))
    a = look(chief, a, r, Wd, between(f, [(1, ahead + side * -1.2 + Vector((0, 0, 1.6))), (HELLO + 2, ahead + Vector((0, 0, 1.6))), (HELLO + 22, ahead + side * 1.8 + Vector((0, 0, 1.7))), (HELLO + 52, ahead - side * 2.2 + Vector((0, 0, 1.6)))], 14), 1, 1.2, .3)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(chief, k, open=.9)
        a = motion.touch(chief, f, a, r, k, (sd * (.24 + .05 * math.sin(f * .11 + sd)), -.68, 1.40 + .07 * math.sin(f * .17 + 2 * sd)), 1, (sd * .10, -.6, .75), (sd, .3, -.8), palm=(0, -1, -.6))
    return a, r, spot, turn


def box_at(f):
    seen = ease(f, SNAP, SNAP + 6)
    aim = between(f, [(1, (.1, -2.5, .30)), (SNAP + 3, (0, -2, .95)), (CALL - 6, (1.6, -.9, 1.0)), (CALL + 14, (-1.7, -.9, 1.0)), (NARR + 4, (.5, -2.2, 1.5)), (NARR + 28, (.1, -2, .35))], 9)
    a, r, spot, turn, Wd = tw.sits(wind, f, -.02, .22, aim, .14 + .12 * ease(f, NARR + 24, NARR + 44), 0, 1.2)
    a = tw.on_knee(wind, f, a, r, Wd, "L")
    flick = math.sin(math.pi * min(max((f - SNAP + 5) / 10, 0), 1))
    a = tw.fan(wind, f, a, r, Wd, (-.24 - .03 * flick, -.42, .60 + .10 * flick), (.35, -.9, .15), palm=(.9, .35, 0))
    return a, r, spot, turn


for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    for h in heroes:
        got = box_at(f) if BOX else ways_at(h, f) if now == "ways" else None if h is not chief else post_at(f) if now == "post" else alone_at(f)
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        put(h, f, *got)
    sway = Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07)))
    if BOX:
        for o in cube:
            key(o, f, hide_render=f < SNAP or f in (SNAP + 2, SNAP + 3))
        key(spin, f, rotation_euler=(0, 9 * (1 - math.exp(-max(f - SNAP + 4, 0) / 14)), 0))
        eye, target, lens = at(*lerp((.04, -2.7, .92), (.0, -5.6, .86), ease(f, SNAP + 6, C["stop"]))), at(*lerp((0, 0, .74), (0, 0, .64), ease(f, SNAP + 6, 90))), 47
    else:
        stars.at(f, (f - HIT) / 20 if now == "post" else 0, cam)
        jolt = .03 * math.exp(-max(f - HIT, 0) * .4) * math.sin(f * 2.5) * (f >= HIT and now == "post")
        eye, target, lens = {"ways": lambda: (Vector(lerp((.10, 3.9, 1.50), (.0, 3.4, 1.50), u)) + sway, (.0, -1.2, 1.30), 32),
                             "post": lambda: (Vector(lerp((.85, 5.7, 1.35), (.95, 5.9, 1.15), ease(f, HIT + 6, HIT + 60))) + Vector((jolt, 0, 0)), lerp((1.85, 8.6, 1.10), (2.05, 8.6, .78), ease(f, HIT + 6, HIT + 60)), 32),
                             "hello": lambda: (Vector(lerp((1.10, -2.55, 1.56), (1.05, -2.35, 1.56), u)) + sway, (-.30, .05, 1.46), 42),
                             "alone": lambda: (Vector(lerp((0, -9.6, 2.5), (0, -10.4, 2.6), u)), (0, 3, 2.35), 18)}[now]()
    shot(cam, f, tuple(eye), tuple(target), lens)
    tw.lit(place, f, eye, target, BOX)

# ---------- cloth, faces, voices ----------
if BOX:
    wind.face.set(1, laugh=0, smile=0, sad=.5)
    motion.speak(wind.face, talk("209a_0"), CALL)
    for f, v in ((CALL - 4, .5), (CALL, 0), (CALL + 40, 0), (CALL + 48, .8)):
        wind.face.set(f, sad=v)
    wind.face.set(SNAP, up=0), wind.face.set(SNAP + 6, up=.8), wind.face.set(NARR, up=.8)
    sounds = [("board/music/two_walls", 1, .32), ("board/fx/fansnap", SNAP - 4, .7), ("fx/hall", 1, .4), ("board/209a_0", CALL, 1.05), ("board/209a_1", NARR, 1.0)]
else:
    if want and "-" not in want[0]:
        for f in frames:
            if cut(f) == "ways":
                primm.coat(lad, f, f)
    elif frames[0] < C["post"]:
        primm.coat(lad, frames[0], min(C["post"] - 1, frames[-1]))
    dad.face.set(1, laugh=0, smile=0, sad=0), lad.face.set(1, laugh=0, smile=0, sad=0), pho.face.set(1, calm=1, surprised=.6)
    motion.speak(dad.face, talk("209b_0"), WHEELS), motion.speak(lad.face, talk("209b_1"), NO), motion.speak(chief.face, talk("209d_0"), HELLO)
    pho.face.set(NO + 14, calm=1, surprised=.6), pho.face.set(NO + 24, calm=1, happy=.8)
    SMILES = ("mouth", "teeth", "chin", "cheek", "line", "tooth", "throat", "bite", "wrinkle")
    for f, v in ((C["hello"] - 1, 0), (C["hello"], 1)):                    # the smile is gone, only fear is left
        for name, o in chief.face.parts.items():
            kb = o.data.shape_keys and o.data.shape_keys.key_blocks.get("cold" if name.startswith(SMILES) else "scared")
            if kb:
                kb.value = v
                kb.keyframe_insert("value", frame=f)
    for h, ats in {dad: (10, 66, 100), lad: (24, 64, 112), chief: (HIT + 22, HIT + 50, HELLO - 8, HELLO + 26, HELLO + 60)}.items():
        for f in ats:
            motion.blink(h.face, f)
    print("HIT", HIT, "ARRIVE", [g.b for g in CAME.values()], "PARTS", list(chief.face.parts))
    sounds = [("board/music/two_walls", 1, .30), ("board/fx/squeak", 1, .22, 26), *[("fx/step", f, .35) for f in (4, 11, 18)], ("fx/hall", 1, .5), ("board/209b_0", WHEELS, 1.0), ("board/209b_1", NO, 1.0),
              *[("fx/step", f, .4) for f in range(C["post"] + 2, HIT - 4, 8)], ("board/209c_0", C["post"] + 5, 1.0), ("board/fx/clang", HIT, .7), ("board/fx/skid", HIT + 12, .22, HIT + 60), ("fx/hall", C["post"], .5), ("board/209d_0", HELLO, 1.0), ("fx/hall", C["hello"], .7)]
jumps(cam, cam.data, place["key"], *place["rims"], *(o.data for o in place["rims"]), *(h.rig for h in heroes))
render(out, C["stop"] - 1, sounds, want)
