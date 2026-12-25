"""Film two, scene 14, morning on the beach: blender -b --python scenes/s214_morning.py -- <out dir> <gulls|steps> [half] [first-last | frame frame ...]
gulls (214a, 214b): sunrise; the robots stand switched off in the surf, gulls on their lids. The boss, bent and without his smile, meets the Lunch Lady: "Settle." She gives him a bowl.
steps (214c, 214d): Windman stumbles on the steps, waves Primm's hand away, stops in the air, and takes it. The four walk to the sea, the two hand in hand."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import json

import bpy
import fx, hands, kit, motion, things
from mathutils import Vector
from s07_people import X, Zt, between, look, moods, pin, tips, where
from s09_common import WALK, Stroll, brace, cutter, parse, put, span
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour
from two_common import reach, stand, to

out, part, half, want = parse(sys.argv, ("gulls", "steps"))
GULLS = part == "gulls"
C = dict(robots=1, bowl=109, stop=109 + 158) if GULLS else dict(hand=1, sea=139, stop=139 + 138)
s = kit.stage(night=harbour.LOOK["sunrise"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = harbour.build("sunrise")
army = place["army"]
frames, (cut, along) = span(want, C["stop"] - 1), cutter(C)
letters = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
floor = lambda x, y: harbour.ground(x, y, "sunrise")
on = lambda x, y: Vector((x, y, floor(x, y)))
cam = kit.camera((4.5, -15.2, -.2), (-1.6, -27, -1.35), 32)
cam.data.clip_end = 1500
E = math.pi / 2

if GULLS:
    from heroes import boss, lunchlady
    from sets import lab
    chief, cook = boss.build(), lunchlady.build()
    old = set(bpy.data.objects)
    L = lab.build()
    trolley = L["trolley"]
    for o in set(bpy.data.objects) - old - {trolley, *trolley.children_recursive}:
        bpy.data.objects.remove(o)
    bowl = things.bowl()
    steam = fx.Steam(.10, .42, 34, 8, .30, 3, "bowl steam")
    heroes = [chief, cook]
    B = C["bowl"]
    ASKS, SETTLE = B + 26, B + 89
    COOK, HE = on(-.62, -15.0), on(.46, -15.0)                             # where they stand; the bowl passes over between them
    CT, HT = to(COOK, HE) + .38, to(HE, COOK) - .38                        # both a little open to us
    walk = Stroll(chief, (HE.x + 2.15, HE.y + .05, HE.z), HE, B - 14, .92, go=False)
    TAKE = SETTLE + 14
    G = Vector((-.08, -14.84, COOK.z + 1.13))                              # the bowl when she holds it out
    lid = max(v.co.z for v in max((o for o in army.kit["bodies"].objects if o.name.startswith("harbour.bodies0")), key=lambda o: o.name).data.vertices)
    front = min((v.co.xy for v in army.body.data.vertices), key=lambda p: (p - Vector((1.9, -21.6))).length)
    birds = [harbour.gull(yaw, nod, 0, f"morning.gull{i}") for i, (yaw, nod) in enumerate(((.5, 0), (-.6, 0), (-.2, .4)))]      # one on the lid of the robot in front, in three moods
    for o in birds:
        o.location, o.rotation_euler, o.scale = on(front.x, front.y) + Vector((0, 0, lid - .012)), (0, 0, place["turn"] - .9), (1.25,) * 3
    kit.clean_light()
else:
    from heroes import phoboman, primm, tiebi, windman
    lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
    heroes = [lad, dad, wind, pho]
    moods(dad.face), moods(lad.face), moods(wind.face, 5)
    TRIP, OFFER, SEE, STOPS, TAKES = 9, 16, 38, 52, 92                     # catches himself, Primm's hand, "I see it.", the hand stands in the air, he takes it
    NICER = C["sea"] + 26
    W0, P0 = on(1.10, -11.15), on(.16, -10.86)
    H = Vector((.50, -11.08, W0.z + 1.23))                                 # where the two hands meet
    WX, PX = .98, .26                                                      # the two on the way to the sea


def clasp(h, f, a, r, Wd, k, palm_at, much, way, palm, pole):
    """Like reach, but the middle of the hand comes to palm_at: measured and corrected, because a wrist that bends no further leaves the hand beside its goal."""
    p = Vector(palm_at) + Vector(way).normalized() * .08
    for _ in range(5):
        b = reach(h, f, a, r, Wd, k, p, 1, way, palm, pole)
        off = Vector(palm_at) - tips(h, Wd, h.pose(f, b, r), k, "middle1.", "hand.")
        if off.length < .004:
            break
        p += off
    return motion.mix(h, (a, r), (b, r), much)[0]


# ---------- gulls: the boss and the bowl ----------
def boss_at(f):
    a, r, spot, turn = walk.at(f)
    spot = on(spot.x, spot.y)
    there = ease(f, walk.b - 8, walk.b + 8)
    turn += (HT - turn) * there
    Wd = where(spot, turn)
    hope = ease(f, ASKS - 6, ASKS + 8) * (1 - .55 * ease(f, TAKE + 16, TAKE + 34))      # he lifts the head to ask, later looks into the bowl
    bend = 1 - .35 * hope
    q = a["spine"] if not isinstance(a["spine"], tuple) else X(0)
    a["spine"], a["chest"] = X(.20 * bend) @ q, X(.32 * bend + .012 * math.sin(f * .09))
    if there > .5:
        a.update(motion.planted(chief, r))
    else:
        a = motion.calm(chief, a, .65)
    aim = between(f, [(1, spot + Vector((math.sin(turn), -math.cos(turn), 0)) * 1.0 + Vector((0, 0, .1))), (walk.b - 10, G), (ASKS - 4, COOK + Vector((.05, .05, 1.48))), (SETTLE + 10, G), (TAKE + 26, held(f))], 9)
    a = look(chief, a, r, Wd, aim, 1, 1.0, .10)
    take = ease(f, SETTLE + 2, TAKE)
    if take:
        c = held(f)
        side = Wd.to_3x3()
        for sd, k in ((1, "L"), (-1, "R")):
            hands.shape(chief, k, hold=.8 * take)
            a = reach(chief, f, a, r, Wd, k, c + side @ Vector((sd * .066, -.070, .036)), take, side @ Vector((-sd * .50, -.85, .10)), side @ Vector((-sd, 0, .30)), (sd * .8, .3, -.8))
    return a, r, spot, turn


def held(f):
    """Where the bowl is: from the trolley to him, in her hand, then in his."""
    up = ease(f, B + 6, B + 30)
    p = Vector((-1.20, -14.72, COOK.z + 1.02)).lerp(G, up)
    mine = HE + Vector((math.sin(HT), -math.cos(HT), 0)) * .40 + Vector((0, 0, 1.16))
    return p.lerp(mine, ease(f, TAKE + 5, TAKE + 24)) + Vector((0, 0, .004 * math.sin(f * .2)))


def cook_at(f):
    Wd = where(COOK, CT)
    c = held(f)
    aim = between(f, [(1, HE + Vector((1.5, 0, 1.6))), (B + 12, HE + Vector((.3, 0, 1.72))), (SETTLE + 14, G), (TAKE + 18, HE + Vector((0, 0, 1.70)))], 10)
    a, r = stand(cook, f, Wd, aim, .02, 2)
    side = Wd.to_3x3()
    give = 1 - ease(f, TAKE + 3, TAKE + 18)
    way = (G - COOK).xy.normalized()
    hands.shape(cook, "R", open=.35 * give, hold=.25 * give)
    if give:                                                                # the bowl stands on her open hand
        a = reach(cook, f, a, r, Wd, "R", (c if f < TAKE + 4 else held(TAKE + 4)) + Vector((way.x * .085, way.y * .085, -.022)), give, (way.x, way.y, .06), (0, 0, 1), (-.7, .4, -.8))
    return a, r, COOK, CT


# ---------- steps: the hand ----------
def wind_steps(f):
    fall, back = ease(f, 1, TRIP) ** 1.4, ease(f, TRIP + 5, SEE - 4)
    r = Vector(lerp((0, .62, .26), (0, -.18, -.14), fall)).lerp(Vector((.01 * math.sin(f * .05), .20, -.035)), back)
    a = motion.idle(wind, f, f / 24)
    low = fall * (1 - back)
    a["spine"], a["chest"] = X(.12 + .34 * low - .10 * back), X(.10 + .42 * low - .08 * back + .012 * math.sin(f * .08))
    slip, step_ = ease(f, 1, TRIP), ease(f, 3, TRIP + 5)
    feet = {"L": lerp((.13, .40, .30), (.13, -.12, 0), slip), "R": Vector(lerp((-.13, .95, .34), (-.13, .36, .17), step_)) + Vector((0, 0, .10 * math.sin(math.pi * step_)))}
    a = brace(wind, a, r, feet)
    Wd = where(W0, 0)
    aim = between(f, [(1, (1.0, -14, -1.4)), (SEE - 10, (1.3, -16, -.75)), (STOPS + 14, P0 + Vector((.1, 0, 1.35))), (TAKES - 6, H), (TAKES + 14, P0 + Vector((.1, 0, 1.38)))], 9)
    a = look(wind, a, r, Wd, aim, 1, .95, .18)
    flap = .10 * math.sin(f * .9) * (1 - ease(f, TRIP, TRIP + 14))
    for k, p, way, until in (("L", (.74, -.22, 1.22 + flap), (1, -.4, .25), SEE - 8), ("R", (-.60, -.55, 1.30 - flap), (-.7, -.8, .35), OFFER + 14)):
        much = ease(f, -4, 4) * (1 - ease(f, until - 10, until + 4)) if k == "L" else 1 - ease(f, OFFER + 2, OFFER + 18)
        a = motion.touch(wind, f, a, r, k, p, much, way)
    # The right hand rises to push Primm's away, stands still in the air, then goes down into it.
    air, down = ease(f, SEE - 6, STOPS - 4), ease(f, TAKES - 12, TAKES)
    stop_ = Vector((.60, -11.40, W0.z + 1.44 + .012 * math.sin(f * .5) * (f > STOPS)))
    hands.shape(wind, "R", open=.7 * (1 - down), hold=.55 * down)
    if air:
        a = clasp(wind, f, a, r, Wd, "R", stop_.lerp(H + Vector((-.042, 0, .022)), down), air, Vector((-.55, -.45, .80)).lerp(Vector((-.95, .05, -.25)), down), Vector((-.8, .55, 0)).lerp(Vector((0, 0, -1)), down), (-.6, .5, -.8))
    return a, r, W0, 0


def lad_steps(f):
    turn = .80
    come = ease(f, 1, OFFER)
    spot = P0
    r0 = Vector((0, .42 * (1 - come), .17 * (1 - come)))
    Wd = where(spot, turn)
    a, r = stand(lad, f, Wd, between(f, [(1, W0 + Vector((0, 0, 1.2))), (SEE, W0 + Vector((0, 0, 1.72))), (TAKES - 4, H), (TAKES + 16, W0 + Vector((0, 0, 1.72)))], 9), .10, 4)
    r = r + r0
    step_ = ease(f, 1, 9), ease(f, 7, OFFER + 2)
    feet = {"L": Vector(lerp((.09, .42, .17), (.09, -.06, 0), step_[0])) + Vector((0, 0, .08 * math.sin(math.pi * step_[0]))), "R": Vector(lerp((-.09, .42, .17), (-.09, .05, 0), step_[1])) + Vector((0, 0, .08 * math.sin(math.pi * step_[1])))}
    a = brace(lad, a, r, feet)
    give = ease(f, 5, OFFER + 8)
    grip = ease(f, TAKES - 3, TAKES + 4)
    hands.shape(lad, "L", open=.45 * (1 - grip), hold=.6 * grip)
    a = clasp(lad, f, a, r, Wd, "L", H + Vector((.036, 0, -.022 + .006 * math.sin(f * .12))), give, (.95, -.05, -.10), (0, 0, 1), (.6, .5, -.8))
    return a, r, spot, turn


def watch(h, f, spot, seed):
    turn = to(spot, W0)
    aim = between(f, [(1, W0 + Vector((0, 0, 1.3))), (TAKES + 6, H), (TAKES + 26, W0 + Vector((0, 0, 1.6)))], 10)
    a, r = stand(h, f, where(spot, turn), aim, 0, seed)
    return a, r, spot, turn


def to_sea(h, f, x, t0, y0, pace=.95):
    """Along the beach to the water, all at one speed."""
    t = 1.3 + t0 + (f - C["sea"]) / 24 * pace
    a, r = WALK.on(h, t, 1.3)
    y = y0 + r.y - WALK.on(h, 1.3 + t0, 1.3)[1].y
    return a, Vector((r.x * .5, 0, r.z)), on(x, y), 0


def pair(f):
    """Windman and Primm in step, and the point where their hands hold each other."""
    w, l = to_sea(wind, f, WX, 0, -12.75), to_sea(lad, f, PX, 0, -12.75)
    swing = .10 * math.sin((f - C["sea"]) / 24 * .95 * math.tau / 1.1)
    m = Vector(((WX + PX) / 2 - .02, (w[2].y + l[2].y) / 2 - .06 + swing, (w[2].z + l[2].z) / 2 + .80 + .25 * swing * swing))
    got = []
    for h, (a, r, spot, turn), k, sd in ((wind, w, "R", -1), (lad, l, "L", 1)):
        Wd = where(spot, turn)
        if h is wind:                                                       # he turns to him to say it
            a = look(wind, a, r, Wd, between(f, [(C["sea"], (WX, spot.y - 6, .4)), (NICER - 6, l[2] + Vector((0, -.35, 1.68))), (NICER + 62, (WX, spot.y - 6, .4))], 10), 1, 1.05, .15)
        else:
            a = look(lad, a, r, Wd, between(f, [(C["sea"], (PX, spot.y - 6, .4)), (NICER + 10, w[2] + Vector((0, -.35, 1.68))), (NICER + 70, (PX, spot.y - 6, .4))], 10), 1, 1.0, .15)
        hands.shape(h, k, hold=.75)
        a = clasp(h, f, a, r, Wd, k, m + Vector((-sd * .020, .012 * sd, 0)), 1, (sd * .12, -.25, -1), (sd, 0, 0), (-sd * .5, .8, -.3))
        got.append((a, r, spot, turn))
    return got


# ---------- the loop ----------
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    if GULLS:
        for h, at in ((chief, boss_at), (cook, cook_at)):
            put(h, f, *at(f))
        pin(bowl, f, held(f), (0, -1, 0))
        key(trolley, f, location=on(-1.62, -15.25), rotation_euler=(0, 0, .25))
        steam.at(f, .55, held(f) + Vector((0, 0, .09)))
        mood = 2 if 60 < f < 74 else int(f / 24 % 2 > 1.1)
        for i, o in enumerate(birds):
            key(o, f, hide_render=i != mood)
        if now == "robots":
            for h in heroes:                                               # they come in the next picture
                key(h.rig, f, location=(0, 0, -60))
            for o in (bowl, trolley):
                key(o, f, location=(0, 0, -60))
            shot(cam, f, lerp((4.6, -15.3, -.25), (4.3, -15.7, -.28), u), lerp((.3, -24, -.72), (.2, -24, -.72), u), 38)
        else:
            shot(cam, f, lerp((.80, -10.9, .10), (.45, -11.2, .02), u), lerp((.32, -15.2, -.60), (.0, -15.2, -.52), u), 39)
    else:
        if now == "hand":
            put(wind, f, *wind_steps(f)), put(lad, f, *lad_steps(f))
            put(dad, f, *watch(dad, f, on(-1.10, -9.25), 1)), put(pho, f, *watch(pho, f, on(-1.45, -10.25), 5))
            shot(cam, f, lerp((1.05, -15.9, .02), (.62, -14.7, -.02), ease(f, 20, 110)), lerp((.25, -10.8, -.40), (.45, -10.9, -.24), ease(f, 20, 110)), 35)
        else:
            w, l = pair(f)
            put(wind, f, *w), put(lad, f, *l)
            put(dad, f, *to_sea(dad, f, -.78, .45, -12.95)), put(pho, f, *to_sea(pho, f, -1.80, .8, -13.2, 1.25))
            shot(cam, f, lerp((.0, -7.7, .42), (-.1, -9.0, .36), u), lerp((-.75, -17, -1.05), (-.75, -17.5, -.95), u), 32)

# ---------- cloth, faces, voices ----------
if GULLS:
    for name, o in chief.face.parts.items():                               # no smile any more: a thin mouth under worried brows
        shapes = o.data.shape_keys.key_blocks if o.data.shape_keys else {}
        for k in ("cold", "scared"):
            if k in shapes:
                shapes[k].value = float((k == "scared") == ("brow" in name))

    motion.speak(chief.face, letters("214b_0"), ASKS), motion.speak(cook.face, letters("214b_1"), SETTLE)
    blinks = {chief: (B + 14, B + 60, SETTLE + 5, TAKE + 20), cook: (B + 24, B + 75, TAKE + 12)}
    for f, v in ((B, .6), (ASKS - 6, .6), (ASKS + 4, 0), (TAKE + 20, 0), (TAKE + 30, .6)):
        chief.face.set(f, down=v)
else:
    if want and "-" not in want[0]:
        for f in frames:
            primm.coat(lad, f, f)
    else:
        for a, b in ((C["hand"], C["sea"] - 1), (C["sea"], C["stop"] - 1)):
            a, b = max(a, frames[0]), min(b, frames[-1])
            if a <= b:
                primm.coat(lad, a, b)
    for h in (dad, lad, wind):
        h.face.set(1, laugh=0, smile=0, sad=0)
    pho.face.set(1, calm=1)
    motion.speak(wind.face, letters("214c_0"), SEE), motion.speak(wind.face, letters("214d_0"), NICER)
    wind.face.set(1, o=.8), wind.face.set(TRIP + 6, o=.8), wind.face.set(TRIP + 14, o=0)
    for h, at in ((wind, TAKES + 4), (lad, TAKES + 8), (dad, TAKES + 16)):
        h.face.set(at - 1, smile=0), h.face.set(at + 9, smile=.9)
    blinks = {lad: (20, 70, 118), dad: (30, 84, 126)}
for h, at in blinks.items():
    for f in at:
        motion.blink(h.face, f)
jumps(cam, cam.data, *(h.rig for h in heroes))

if GULLS:
    sounds = [("board/music/two_morning", 1, .32), *[("board/fx/gulls", n, .5) for n in (1, 90, 180)], ("board/214a_0", 34, 1.0), *[("fx/step", B + n, .25) for n in (4, 17, 30)], ("board/214b_0", ASKS, 1.0), ("board/214b_1", SETTLE, 1.0)]
else:
    S = C["sea"]
    sounds = [("board/music/two_morning", 1, .32), ("board/fx/gulls", 1, .35), ("board/fx/gulls", 90, .3), ("board/fx/gulls", 180, .45), ("board/fx/skid", 2, .35, 16), ("fx/step", TRIP, .5), ("board/214c_0", SEE, 1.0), ("board/214d_0", NICER, 1.0), *[("fx/step", S + 5 + 13 * i, .22) for i in range(10)]]
render(out, C["stop"] - 1, sounds, want)
