"""Film two, scene 11, inside: blender -b --python scenes/s211_notes.py -- <out dir> <corner|gate> [half] [first-last | frame frame ...]
corner (211b-211d): the boss sits by the empty box, sure they will put him back; Windman offers his hand; the boss holds it with both of his and whistles, very quietly, the tune.
gate (211e): the blows are louder than the tune. All look at the gate, then at each other: "They will never hear that." """
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import hands, kit, motion
from heroes import boss, phoboman, primm, tiebi, windman
from mathutils import Vector
from organ_air import Notes, brows, lips, whistled
from s07_people import X, between, look, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import cutter, parse, put, reach, span, stand, to
import tune

out, part, half, want = parse(sys.argv, ("corner", "gate"))
C = {"corner": dict(corner=1, offer=121, hold=241, stop=411), "gate": dict(gate=1, faces=53, stop=165)}[part]
s = kit.stage(bg="#02040a", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build("dented")
box = warehouse.transport("transport", (1.72, 17.30, 0), math.pi + .12)
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, 22, 1.4), (0, 19, 1), 30)
lad, dad, wind, pho, chief = heroes = [h.build() for h in (primm, tiebi, windman, phoboman, boss)]
spin = windman.hold(wind)
moods(wind.face, 5), moods(lad.face), moods(dad.face)
notes = Notes()

if part == "corner":
    BACK, DARK, GIVE, TAKE, WHISTLE, BLOW = 24, C["offer"] + 26, C["offer"] + 6, C["hold"] - 8, C["hold"] + 28, C["hold"] + 146
    births, t = [], 0.0
    for _, long in tune.NOTES:
        births.append(WHISTLE + round(t * 24))
        t += long * tune.KINDS["shaky"][5]
    HITS = (4, 76, BLOW)
else:
    ENDS, NEVER = C["faces"] + 6, C["faces"] + 58
    HITS = (3, 27, C["faces"] - 1, C["faces"] + 50, C["faces"] + 98)

GATE = Vector((0, 36, 2.4))
SEAT, KNEEL = Vector((1.70, 18.42, 0)), Vector((.96, 19.02, 0))
FACES = to(SEAT, (.85, 20.2))                                              # the boss on the floor, his back to the box
PALM = Vector((1.50, 18.88, .66))                                          # where the two hands meet


def sits(f):
    """On the floor, knees up, hands round them; then both hands round Windman's."""
    J, Wd = chief.joints, where(SEAT, FACES)
    a, r = motion.idle(chief, f, f / 24), Vector((0, .02, .13 - J["thigh.L"][0][2]))
    bend = .10 + .16 * ease(f, C["offer"] + 60, TAKE + 4)
    a["spine"], a["chest"] = X(bend), X(bend + .012 * math.sin(f * .11))
    for sd, k in ((1, "L"), (-1, "R")):
        hip, knee, foot = (Vector(J[b + k][0]) for b in ("thigh.", "shin.", "foot."))
        a["thigh." + k], a["shin." + k] = motion.reach(hip + r, Vector((sd * .17, -.42, foot.z)), (knee - hip).length, (foot - knee).length, Vector((sd * .25, -.3, 1)))
        a["foot." + k] = (sd * .15, -1, -.35)
    eyes = Vector((.75, 19.1, 1.45))
    aim = between(f, [(1, (1.3, 17.7, .9)), (BACK - 4, (1.2, 17.6, .9)), (BACK + 14, eyes), (GIVE + 14, PALM), (DARK + 14, eyes), (C["offer"] + 84, PALM), (WHISTLE - 8, PALM + Vector((-.2, .9, .10))), (BLOW + 5, (.7, 24, 1.7))], 9)
    a = look(chief, a, r, Wd, aim, .9, 1.2, .12)
    hold = ease(f, TAKE - 8, TAKE + 8)
    B, W = held
    wrist = W @ B["hand.L"].to_translation()
    mid = W @ B["hand.L"] @ Vector((0, .10, 0))                            # where his palm really is
    way = (mid - wrist).normalized()
    fear = .004 * math.sin(f * 1.7) * (1 - hold)
    for sd, k in ((1, "L"), (-1, "R")):
        knee = SEAT + (Wd.to_3x3() @ Vector((-sd * .06, -.50, .40 + .02 * sd + fear)))
        rest_way, rest_palm = Wd.to_3x3() @ Vector((-sd, -.25, -.1)), Wd.to_3x3() @ Vector((0, 1, 0))
        up = -1 if k == "R" else 1                                         # the right hand under it, the left hand on it
        inn = Wd.to_3x3() @ Vector((-sd, 0, 0))                            # to the other side of him
        goal = mid + inn * .10 + Vector((0, 0, .052 if up > 0 else -.034)) - way * .01
        hands.shape(chief, k, hold=.45 + .15 * hold)
        a = reach(chief, f, a, r, Wd, k, knee.lerp(goal, hold), 1, rest_way.lerp((goal - Wd @ Vector((sd * .2, 0, .62))).normalized() + inn * .6, hold), rest_palm.lerp(Vector((0, 0, -up)), hold), pole=(sd * .9, .3, -.6))
    return a, r, SEAT, FACES


held = None


def people(h, f):
    now = cut(f)
    if part == "corner":
        if h is wind:
            turn = to(KNEEL, SEAT + Vector((0, .25, 0)))
            Wd = where(KNEEL, turn)
            down = ease(f, C["offer"] - 4, C["offer"] + 24)
            a, r = motion.idle(wind, f, f / 24 + 3), Vector((0, .12 * down, -.42 * down))
            a["spine"], a["chest"] = X(.30 * down), X(.32 * down + .01 * math.sin(f * .07))
            a = {**a, **motion.planted(wind, r, .05 * down)}
            a = look(wind, a, r, Wd, between(f, [(1, SEAT + Vector((-.1, .3, .9))), (BLOW + 6, (.4, 24, 1.8))], 9), .85, 1.2, .1)
            a = windman.carry(wind, a, .5 - .3 * down)
            hands.shape(wind, "L", open=.7 * ease(f, GIVE, GIVE + 14) * (1 - ease(f, TAKE, TAKE + 10)), hold=.35 * ease(f, TAKE, TAKE + 10))
            goal = PALM + Vector((0, 0, .012 * math.sin(f * .09)))
            a = reach(wind, f, a, r, Wd, "L", goal, ease(f, GIVE, GIVE + 18), (SEAT - KNEEL).normalized() + Vector((0, 0, -.10)), (0, 0, 1), pole=(.8, .4, -.8))
            return a, r, KNEEL, turn
        if h is chief:
            return sits(f)
        p, aim = {lad: (Vector((.12, 17.55, 0)), 4), dad: (Vector((-.42, 18.35, 0)), 2), pho: (Vector((-.62, 19.15, 0)), 5)}[h]
        turn = to(p, (1.0, 20.0) if h is not pho else (.2, 20.9))
        a, r = stand(h, f, where(p, turn), between(f, [(1, SEAT + Vector((0, .1, .95))), (GIVE + 18 + aim, PALM), (TAKE + 20 + aim, SEAT + Vector((-.1, .2, .95))), (BLOW + 3 + aim, (.2, 26, 1.9))], 9), .04, aim)
        return a, r, p, turn
    # all of them before the gate; for the two who speak we go round to their faces
    p, k = {lad: (Vector((.62, 19.55, 0)), 4), dad: (Vector((-.42, 19.75, 0)), 2), wind: (Vector((1.40, 18.95, 0)), 3), pho: (Vector((-1.25, 19.15, 0)), 5), chief: (Vector((.10, 18.60, 0)), 1)}[h]
    if now == "gate":
        aims = [(1, GATE)]
    else:
        lad_, dad_ = Vector((.62, 19.6, 1.62)), Vector((-.42, 19.8, 1.62))
        aims = {dad: [(1, GATE), (ENDS + 24, lad_ + Vector((0, .5, 0)))], lad: [(1, GATE), (ENDS + 8, dad_ + Vector((0, .5, 0))), (NEVER + 18, (.35, 22, 1.2)), (NEVER + 40, GATE)], chief: [(1, GATE), (NEVER + 14, (.2, 21, .7))],
                wind: [(1, GATE), (NEVER + 4, lad_ + Vector((0, .4, 0)))], pho: [(1, GATE), (ENDS + 12, dad_ + Vector((0, .5, 0))), (NEVER + 44, GATE)]}[h]
    turn = to(p, (p.x * .4, 36))
    jolt = max(math.exp(-(f - b - k) * .35) if f >= b + k else 0 for b in HITS)            # every blow goes through them
    a, r = stand(h, f, where(p, turn), between(f, aims, 9), -.05 * jolt + (.10 if h is chief else 0), k)
    if h is wind:
        a = windman.carry(wind, a, .7)
    return a, r, p, turn


for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    key(spin, f, rotation_euler=(0, -.12 * f, 0))
    M = {}
    for h in (wind, lad, dad, pho, chief):                                  # Windman first: the boss holds his hand
        M[h] = put(h, f, *people(h, f))
        if h is wind:
            held = M[h]
    eye, aim, lens = {"corner": lambda: (lerp((.62, 22.75, 1.25), (.68, 22.35, 1.20), u), (.80, 18.8, .96), 35),
                      "offer": lambda: (lerp((.70, 21.75, 1.12), (.78, 21.5, 1.08), u), (1.16, 18.85, .92), 36),
                      "hold": lambda: (lerp((.72, 20.75, 1.00), (.82, 20.45, .97), u), (1.60, 18.70, .80), 38),
                      "gate": lambda: (lerp((-.35, 14.9, 2.35), (-.33, 15.5, 2.35), u), (.05, 36, 2.75), 33),
                      "faces": lambda: (lerp((.05, 22.9, 1.50), (.08, 22.6, 1.50), u), (.08, 19.4, 1.42), 34)}[now]()
    blow = max(math.exp(-(f - b) * .35) if f >= b else 0 for b in HITS)
    eye = Vector(eye) + Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07) + .02 * blow * math.sin(f * 2.4) * (part == "gate")))
    shot(cam, f, tuple(eye), aim, lens)
    place["light"](f, tuple(eye), aim)
    place["state"](f, "dented"), place["dent"](f, .8 + .2 * blow), place["glow"](f, .7 + .3 * blow)
    box["fold"](f, (1.0, .62, .9, .9))
    notes.at(f, whistled(f, births, lips(chief, *M[chief])[0], Vector((-.75, .1, .5)), life=34, size=.055, far=.34) if part == "corner" else [], eye)

# ---------- cloth, faces, voices ----------
bounds = [*C.values()]
if want and "-" not in want[0]:
    for f in frames:
        primm.coat(lad, f, f)
else:
    for a, b in zip(bounds, bounds[1:]):                                    # once per shot
        a, b = max(a, frames[0]), min(b - 1, frames[-1])
        if a <= b:
            primm.coat(lad, a, b)
for h in (dad, lad, wind):
    h.face.set(1, laugh=0, smile=0, sad=0)
pho.face.set(1, calm=1, sad=.6)
if part == "corner":
    chief.face.set(1, cold=0, scared=1, o=0), chief.face.set(DARK - 6, cold=0, scared=1), chief.face.set(DARK + 6, cold=1, scared=0)        # the thin smile goes out
    for f in (1, DARK - 6, DARK + 6):
        brows(chief.face, f, 1, 0)
    motion.speak(chief.face, talk("211b_0"), BACK + 6), motion.speak(wind.face, talk("211c_0"), DARK)
    end = births[-1] + 30
    chief.face.set(WHISTLE - 8, o=0)
    for f in range(WHISTLE - 2, end, 2):                                   # the lips tremble
        chief.face.set(f, o=.82 + .18 * math.sin(f * 2.7))
    chief.face.set(end + 6, o=0)
    for h in (wind, dad, lad):
        h.face.set(C["hold"] + 50, smile=0), h.face.set(C["hold"] + 66, smile=.5), h.face.set(BLOW, smile=.5), h.face.set(BLOW + 6, smile=0)
    blinks = {chief: (18, 92, 150, 214, C["hold"] + 18, C["hold"] + 100), wind: (), lad: (60, 180), dad: (44, 160), pho: (70,)}
    sounds = [("fx/hall", 1, .5), ("board/fx/gate", HITS[0], .14, HITS[0] + 40), ("board/fx/gate", HITS[1], .12, HITS[1] + 40), ("board/211b_0", BACK + 6, 1.0), ("board/211c_0", DARK, 1.0),
              ("board/fx/tune_shaky", WHISTLE, .9), ("board/fx/gate", BLOW, .6)]
else:
    chief.face.set(1, cold=1, scared=0, o=0)
    brows(chief.face, 1, 1, 0)
    motion.speak(dad.face, talk("211e_0"), ENDS), motion.speak(lad.face, talk("211e_1"), NEVER)
    for h in (dad, lad, wind):
        h.face.set(1, sad=.5)
    blinks = {dad: (C["faces"] + 4, 140), lad: (90, 150), chief: (70, 128), pho: (100,)}
    sounds = [("fx/hall", 1, .5), *[("board/fx/gate", b, .75 if b < C["faces"] - 2 else .45) for b in HITS], ("board/211e_0", ENDS, 1.0), ("board/211e_1", NEVER, 1.0)]
for h, at in blinks.items():
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, place["key"], *place["rims"], spin, *(h.rig for h in heroes))
render(out, C["stop"] - 1, sounds, want)
