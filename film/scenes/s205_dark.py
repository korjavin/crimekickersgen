"""Film two, scene 5, dark: blender -b --python scenes/s205_dark.py -- <out dir> <torch|sight|proud> [half] [first-last | frame frame ...]
torch (205b): just crawled in, a weak torch shows one box, then dies. sight (205c, 205ca): Windman snaps the fan open, a wave of lines runs through the hall; gate, aerial, pipes.
proud (205d-205f): he lifts mouse-small Tiebi on a column of air to a high shelf, marches on and waves Primm's hand away; then the dark aisle as it is, empty."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion, things
from heroes import phoboman, primm, tiebi, windman
from kit import hexc
from mathutils import Matrix, Vector
from s07_people import X, Zt, between, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import warehouse
from two_common import Stroll, cutter, look, parse, put, reach, span, stand, to

out, part, half, want = parse(sys.argv, ("torch", "sight", "proud"))
TORCH, SIGHT, PROUD = (part == n for n in ("torch", "sight", "proud"))
C = dict(torch=1, stop=132) if TORCH else dict(wave=1, end=137, stop=227) if SIGHT else dict(lift=1, high=73, march=121, aisle=253, stop=313)
s = kit.stage(bg="#02040a" if PROUD else "#000000", night=warehouse.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = warehouse.build()
lad = None if SIGHT else primm.build()
dad = None if SIGHT else tiebi.build()
wind = None if TORCH else windman.build()
pho = phoboman.build() if TORCH else None
heroes = [h for h in (dad, lad, wind, pho) if h]
for h in (lad, dad):
    if h:
        moods(h.face)
if wind:
    moods(wind.face, 5)
    spin = windman.hold(wind)
talk = lambda n: json.loads((FILM / "sound/board" / (n + ".json")).read_text())["letters"]
frames, (cut, along) = span(want, C["stop"]), cutter(C)
cam = kit.camera((0, -18, 1.4), (0, -14, 1), 36)

# ---------- things and effects ----------
if TORCH:
    ROOM, NARR, DIES = 12, 90, 84
    ON = lambda f: f < 64 or f in range(67, 71) or f in range(73, 80) or f in range(82, DIES)      # it flickers, then it is over
    for o in bpy.data.objects:                                             # nothing of the hall: only what the torch shows
        if o.type == "MESH" and o.name.startswith("warehouse"):
            o.animation_data_clear()
            o.hide_render = True
    GOAL = Vector((1.05, -20.85, 0))
    carton = warehouse.carton("one box", (.62, .52, .44), GOAL, .22)
    carton["fold"](1, 0)
    pool = kit.mesh("pool", ([(GOAL.x - .08 + 1.12 * math.cos(a), GOAL.y - .05 + .78 * math.sin(a), .001) for a in (2 * math.pi * i / 40 for i in range(40))], [tuple(range(40))]), kit.toon("pool", hexc("#b08a3a"), hexc("#3a2c18")), False)
    lamp = things.give(dad, things.flashlight(), "L", "torch")
    GLASS = [o for o in bpy.data.objects if "torch.glass" in o.name]
    for v in lamp["beam"].data.vertices[40:]:                              # it runs on under the floor; a black floor cuts it off
        v.co = (v.co.x * 1.7, v.co.y * 1.7, 7.0)
    kit.mesh("night", ([(x, y, -.004) for x, y in ((-9, -30), (9, -30), (9, -9), (-9, -9))], [(0, 1, 2, 3)]), things.plain("night", "#000000", True), False)
elif SIGHT:
    SNAP, SMALL = 24, 88                                                   # the fan opens; "It is not a small room."
    SPOT = Vector((-1.45, -25.0, 0))
else:
    TINY = .30                                                             # small as a mouse, but to be seen on a phone
    BASE, TOP = Vector((.45, -22.5, 0)), Vector((2.02, -21.9, 4.62))
    SPOT = Vector((-1.15, -22.3, 0))
    axis = lambda v: BASE.lerp(TOP + Vector((0, 0, .5)), v) + Vector((-.35 * math.sin(math.pi * v), 0, 0))
    helix = [[axis(v) + Vector((math.cos(12 * v + ph), math.sin(12 * v + ph), 0)) * (.20 + .16 * v + .02 * (i % 3)) for v in [x / 60 for x in range(61)]] for i, ph in enumerate([math.tau * k / 9 for k in range(9)])]
    fan_at = SPOT + Vector((.30, -.55, 1.45))
    feed = [[Vector(p) for p in kit.smooth([tuple(p) for p in (fan_at, fan_at.lerp(BASE, .5) + Vector((0, .1 * (i - 2), .28)), BASE + Vector((-.1, .06 * (i - 2), .10)), axis(.12) + Vector((.2, .05 * (i - 2), 0)))], 30)] for i in range(5)]
    rise = fx.Wind(helix + feed, .018, 1.1, .6, 2, name="rise")
    A = C["march"]
    GOES = Stroll(wind, (-.10, -19.6, 0), (-.10, -8.0, 0), A - 36, .92, go=False)
    AFTER = Stroll(lad, (-1.00, -20.55, 0), (-1.00, -8.0, 0), A - 36, .92, t0=1.55, go=False)
    NOTHERE, NOHAND, NARR = C["high"] + 14, A + 8, A + 55
kit.clean_light()
if not TORCH:
    keep = [*heroes, spin.parent]
    flow = fx.Wind(warehouse.gusts(), width=.03, long=1.6)
    sight = fx.Sight(keep=keep, dim=60)


# ---------- torch ----------
def torch_at(h, f):
    up = ease(f, 1, 16)                                                    # they get up from the floor
    if h is dad:
        spot, turn = Vector((-.10, -20.1, 0)), .62
        Wd = where(spot, turn)
        a, r = stand(dad, f, Wd, between(f, [(1, GOAL + Vector((0, 0, .3))), (ROOM + 26, (.9, -22.6, 1.5)), (60, GOAL + Vector((0, 0, .4))), (DIES - 10, spot + Vector((.4, -.8, 1.0))), (DIES + 12, (.3, -23.4, 1.5))], 8), .52 - .34 * up, 2)
        knock = .05 * abs(math.sin((f - 66) * .55)) * (66 < f < DIES + 14)   # he shakes the torch
        p = spot + Vector((.30, -.46, 1.02 - .10 * (1 - up) + knock))
        way = (GOAL + Vector((-.1, 0, .05)) - p).normalized() + Vector((0, 0, -.72))
        a = reach(dad, f, a, r, Wd, "L", p, 1, way, (-.75, -.55, -.1), pole=(.7, .5, -.7))
        hands.shape(dad, "L", held=1)
        return a, r, spot, turn
    if h is lad:
        spot, turn = Vector((-.74, -19.72, 0)), .72
        Wd = where(spot, turn)
        a, r = stand(lad, f, Wd, between(f, [(1, GOAL), (DIES + 4, (.1, -20.3, 1.1)), (DIES + 22, (.5, -23.4, 1.5))], 9), .46 - .30 * up, 4)
        M, W = P[dad]
        shoulder = W @ M["arm.R"].to_translation()
        hands.shape(lad, "L", hold=.45)
        return reach(lad, f, a, r, Wd, "L", shoulder + Vector((.06, -.07, .055)), 1, (.55, -.75, -.25), (.1, 0, -1), pole=(.7, .5, -.5)), r, spot, turn
    spot, turn = Vector((-1.12, -20.35, 0)), .75
    a, r = stand(pho, f, where(spot, turn), between(f, [(1, GOAL), (DIES + 6, (-.1, -20.3, 1.2)), (DIES + 26, (.3, -23.4, 1.4))], 9), .22 - .16 * up, 5)
    for sd, k in ((1, "L"), (-1, "R")):
        hands.shape(pho, k, hold=.6)
        a = motion.touch(pho, f, a, r, k, (sd * .10, -.44, .66 + .02 * math.sin(f * .5)), 1, (-sd * .8, -.2, .3), (sd, .3, -.7), palm=(0, 1, 0))
    return a, r, spot, turn


# ---------- sight ----------
def wave_at(f):
    """He draws the fan low, snaps it open and sweeps it up and out into the hall."""
    turn = .62
    Wd = where(SPOT, turn)
    go, proud = ease(f, SNAP - 2, SNAP + 14), ease(f, SMALL - 14, SMALL)
    r = Vector((0, -.04 * go, -.06 * (1 - go)))
    a = motion.idle(wind, f, f / 24)
    a.update(motion.planted(wind, r))
    a["spine"], a["chest"] = X(.14 - .22 * go), Zt(-.30 + .55 * go - .25 * proud) @ X(.22 - .34 * go)
    a = look(wind, a, r, Wd, between(f, [(1, (-.8, -26.2, .8)), (SNAP - 2, (2.2, -21, 2.6)), (SMALL - 12, (.2, -29, 1.6))], 12), .9, 1.1, .1, 0)
    low, high, rest = Vector((-.26, -.44, .98)), Vector((-.36, -.44, 1.92)), Vector((-.48, -.42, 1.50))
    p = low.lerp(high, go).lerp(rest, proud)
    a = motion.touch(wind, f, a, r, "R", p, 1, Vector((.1, -.8, -.5)).lerp(Vector((.35, -.7, .55)), go).lerp(Vector((-.2, -.9, .25)), proud), (-.8, .4, -.6), palm=(1, 0, .1))
    hands.shape(wind, "L", open=.5 * go, fist=.5 * proud)
    return motion.touch(wind, f, a, r, "L", Vector((.34, -.12, .84)).lerp(Vector((.60, -.02, 1.02)), go).lerp(Vector((.27, -.10, .98)), proud), 1, Vector((.1, -.2, -1)).lerp(Vector((.8, -.2, -.3)), go).lerp(Vector((-.7, -.2, -.6)), proud), (.8, .7, -.1), palm=Vector((-1, 0, 0)).lerp(Vector((0, -.6, -1)), go).lerp(Vector((-.6, .2, .6)), proud)), r, SPOT, turn


# ---------- proud ----------
def proud_at(h, f):
    now, n = cut(f), f - C[cut(f)]
    if now == "aisle" or (h is lad) != (now == "march") and h is not wind or h is wind and now == "high":
        return None
    if now == "march":
        if h is wind:
            a, r, spot, turn = GOES.at(f)
            a["chest"] = X(-.14) @ a["chest"]
            Wd = where(spot, turn)
            a = windman.carry(wind, a, 1)
            a["head"] = Zt(-.06) @ X(-.16 + .02 * math.sin(f * .26))
            off = ease(n, 4, 12) * (1 - ease(n, 36, 48))                    # the back of his hand: no, thank you
            flick = math.sin(max(n - 12, 0) * .52) * (12 < n < 37)
            hands.shape(wind, "L", open=.9 * off)
            a = motion.touch(wind, f, a, r, "L", (.62 + .10 * flick, -.06, 1.22 + .02 * flick), off, (.55 + .5 * flick, -.15, .8 - .3 * flick), (.8, .5, -.8), palm=(-.5, -.8, .2))
            return a, r, spot, turn
        a, r, spot, turn = AFTER.at(f)
        a["spine"], a["chest"] = X(.10) @ a["spine"], X(.16) @ a["chest"]
        Wd = where(spot, turn)
        B, W = P[wind]
        elbow = W @ B["fore.L"].to_translation()
        a = look(lad, a, r, Wd, elbow.lerp(Vector((spot.x, spot.y + 4, 1.5)), ease(n, 40, 56)), .9, 1.0, .15)
        offer, grope = 1 - ease(n, 26, 40), ease(n, 40, 58)
        hands.shape(lad, "R", open=.7), hands.shape(lad, "L", open=.8)
        w = .06 * math.sin(f * .23)
        a = motion.touch(lad, f, a, r, "R", Vector((-.38, -.62, 1.14)).lerp(Vector((-.24 + w, -.58, 1.22 + w)), grope), max(offer, grope, .35), (-.15, -1, .15), (-.7, .4, -.7), palm=(.5, 0, .6) if grope < .5 else (0, -.5, -.8))
        a = motion.touch(lad, f, a, r, "L", (.30 - w, -.50, 1.16 - w), max(.55, grope), (.1, -1, .2), (.7, .4, -.7), palm=(0, -.5, -.8))
        return a, r, spot, turn
    if h is wind:                                                          # lift: the fan draws the air up
        turn = .55
        Wd = where(SPOT, turn)
        up = ease(f, 14, 62)
        r = Vector((0, .02, -.05 * (1 - up)))
        a = motion.idle(wind, f, f / 24)
        a.update(motion.planted(wind, r))
        a["spine"], a["chest"] = X(.08 - .16 * up), Zt(.12) @ X(.10 - .24 * up)
        a = look(wind, a, r, Wd, axis(up) + Vector((0, 0, .3)), .85, 1.1, .1)
        beat = .04 * math.sin(f * .5)
        a = motion.touch(wind, f, a, r, "R", Vector((-.42, -.52, 1.10)).lerp(Vector((-.44, -.40, 1.80)), up) + Vector((0, 0, beat)), 1, Vector((.45, -1, .0)).lerp(Vector((.45, -.6, .8)), up), (-.8, .4, -.6), palm=(1, .3, .1))
        hands.shape(wind, "L", open=.5)
        return motion.touch(wind, f, a, r, "L", (.50, -.36, 1.10 + .24 * up - beat), .9, (.3, -.6, .5), (.8, .4, -.7), palm=(0, -.2, 1)), r, SPOT, turn
    # Tiebi: small as a mouse, up on the air; then close by, before a high shelf.
    small = 1 - (1 - TINY) * ease(f, 4, 15) + .10 * math.sin(math.pi * ease(f, 13, 20))
    v = ease(f, 18, 66)
    spin_ = 5.2 * v if now == "lift" else 0
    spot = axis(v / 1.1) if now == "lift" else TOP + Vector((.014 * math.sin(n * .21), .010 * math.sin(n * .17), .018 * math.sin(n * .26)))
    look_down = ease(n, 8, 15) if now == "high" else 0
    turn = .5 + spin_ if now == "lift" else 1.25 - 1.75 * look_down
    Wd = where(spot, turn, small)
    a = motion.idle(dad, f, f / 24)
    air = 1 if now == "high" else ease(f, 16, 24)
    r = Vector((0, 0, 0))
    a["spine"], a["chest"] = X(.10 * air), X(.12 * air + .12 * look_down)
    for i, (sd, k) in enumerate(((1, "L"), (-1, "R"))):                    # his legs look for the ground
        kick = math.sin(f * .45 + i * math.pi) * air
        a["thigh." + k], a["shin." + k], a["foot." + k] = Vector((sd * .10, -.30 * air - .28 * kick, -1)), Vector((sd * .06, .40 * air + .22 * kick, -1)), Vector((sd * .1, -1, -.12 - .6 * air))
    a = look(dad, a, r, Wd, Vector((2.7, -21.6, 4.8)).lerp(Vector((.55, -23.4, 4.55)), look_down) if now == "high" else Vector((.0, -27, 1.2)), 1, 1.2, .15)
    hands.shape(dad, "R", hold=.7), hands.shape(dad, "L", open=.8)
    a = motion.touch(dad, f, a, r, "R", (-.13, -.05, 1.80), air, (.45, .1, .7), (-1, -.2, .2), palm=(.6, 0, -.8))      # holds his beret
    wave = .12 * math.sin(f * .55)
    return motion.touch(dad, f, a, r, "L", (.52, -.32 + wave, 1.15 - .1 * wave), air, (.7, -.6, .2), (.6, .4, -.8), palm=(0, 0, -1)), r, spot, turn, small


# ---------- the loop ----------
for f in frames:
    now, n, u = cut(f), f - C[cut(f)], along(f)
    P = {}
    for h in ((dad, lad, pho) if TORCH else (wind,) if SIGHT else (wind, lad, dad)):
        got = torch_at(h, f) if TORCH else (wave_at(f) if now == "wave" else None) if SIGHT else proud_at(h, f)
        if not got:
            key(h.rig, f, location=(0, 0, -60), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
            continue
        P[h] = put(h, f, *got)
    if TORCH:
        for o in (pool, lamp["beam"], *GLASS, *[c for c in carton["root"].children_recursive if c.type == "MESH"]):
            key(o, f, hide_render=not ON(f))
        key(place["key"].data, f, energy=3.0 if ON(f) else .0)
    elif SIGHT:
        opened = ease(f, SNAP, SNAP + 4)
        pop = 1 + .18 * math.sin(math.pi * ease(f, SNAP + 1, SNAP + 9))
        key(spin, f, rotation_euler=(0, 1.0 * max(f - SNAP, 0), 0), scale=((.14 + .86 * opened) * pop, 1, (.75 + .25 * opened) * pop))
        run = min(max((f - SNAP - 3) / 50, 0), 1)
        sight.at(f, 1, .01 + 90 * run ** 1.7 if now == "wave" else 999, tuple(SPOT + Vector((0, 0, 1))))
        flow.at(f, ease(f, SNAP + 14, SNAP + 40))
    else:
        on = now != "aisle"
        key(spin, f, rotation_euler=(0, 1.0 * f, 0))
        sight.at(f, 1 if on else 0)
        flow.at(f, .8 if on and now != "high" else 0)
        rise.at(f, ease(f, 12, 22) if now in ("lift", "high") else 0)
    sway = Vector((.012 * math.sin(f * .05), 0, .008 * math.sin(f * .07)))
    if PROUD and now == "march":
        w = P[wind][1].translation
        eye, target, lens = w + Vector(lerp((.10, 3.75, 1.20), (.05, 3.30, .62), ease(n, 30, 120))), w + Vector((-.30, 0, 1.20)), 34
    else:
        eye, target, lens = {"torch": lambda: (lerp((.10, -24.5, 1.40), (.06, -24.2, 1.38), u), (.02, -20.3, .98), 38),
                             "wave": lambda: (lerp((-.25, -28.3, 1.40), (.30, -29.0, 1.20), ease(f, SNAP - 6, 90)), lerp((-.35, -10, 2.0), (.05, 0, 3.6), ease(f, SNAP - 6, 80)), 28),
                             "end": lambda: (lerp((-1.5, 18.2, 1.5), (-1.45, 19.4, 1.55), u), (1.15, 36, 6.0), 20),
                             "lift": lambda: (lerp((.45, -27.2, 1.15), (.45, -26.9, 1.25), u), (.50, -20, lerp((1.5,), (3.7,), ease(f, 18, 64))[0]), 26),
                             "high": lambda: (lerp((.78, -23.15, 4.70), (.84, -23.05, 4.70), u), (2.02, -21.9, 4.88), 48),
                             "aisle": lambda: (lerp((0, 25, 1.45), (0, 24.2, 1.45), u), (0, 0, 1.75), 24)}[now]()
    eye = tuple(Vector(eye) + sway * (.2 if now == "high" else 1))
    shot(cam, f, eye, target, lens)
    place["light"](f, eye, target)

# ---------- cloth, faces, voices ----------
for h in heroes:
    if h is not pho:
        h.face.set(1, laugh=0, smile=0, sad=0)
if lad:
    a, b = (1, C["stop"] - 1) if TORCH else (C["march"], C["aisle"] - 1)
    if want and "-" not in want[0]:
        for f in frames:
            if a <= f <= b:
                primm.coat(lad, f, f)
    elif max(a, frames[0]) <= min(b, frames[-1]):
        primm.coat(lad, max(a, frames[0]), min(b, frames[-1]))
still = [cam, cam.data, place["key"], *place["rims"], *(h.rig for h in heroes)]
if TORCH:
    pho.face.set(1, calm=1, afraid=.5), pho.face.set(DIES, calm=1, afraid=.5), pho.face.set(DIES + 6, calm=1, afraid=1)
    motion.speak(dad.face, talk("205b_0"), ROOM)
    for f, v in ((1, 0), (DIES - 18, 0), (DIES - 10, .5), (DIES + 4, 1)):
        dad.face.set(f, scared=v)
    for h, at in ((dad, (24, 62, DIES + 24)), (lad, (34, DIES + 18)), (pho, (18, 58, DIES + 28))):
        for f in at:
            motion.blink(h.face, f)
    jumps(*still, place["key"].data)
    sounds = [("board/music/two_dark", 1, .28), ("fx/hall", 1, .4), ("board/205b_0", ROOM, 1.0), ("board/fx/tap", 68, .35), ("board/fx/tap", 75, .35), ("board/fx/torch", 62, .7), ("board/205b_1", NARR, 1.0)]
elif SIGHT:
    motion.speak(wind.face, talk("205c_0"), SMALL)
    for f, v in ((SMALL + 38, 0), (SMALL + 44, 1)):
        wind.face.set(f, smile=v)
    jumps(*still, spin)
    sounds = [("board/music/two_dark", 1, .30), ("fx/hall", 1, .4), ("board/fx/fansnap", SNAP - 1, .9), ("board/fx/wind", SNAP + 4, .7), ("board/205c_0", SMALL, 1.0), ("board/fx/wind", C["end"] - 6, .25), ("board/205ca_0", C["end"] + 10, 1.0)]
else:
    motion.speak(dad.face, talk("205d_0"), NOTHERE), motion.speak(wind.face, talk("205e_0"), NOHAND)
    for f, v in ((1, .8), (NOHAND - 3, .8), (NOHAND, 0), (NOHAND + 42, 0), (NOHAND + 48, 1)):
        wind.face.set(f, smile=v)
    for f, v in ((1, 0), (12, .8), (66, .8), (C["high"], .2)):
        dad.face.set(f, scared=v)
    motion.blink(dad.face, C["high"] + 7), motion.blink(lad.face, A + 30), motion.blink(lad.face, A + 84)
    jumps(*still, spin)
    sounds = [("board/music/two_dark", 1, .30, C["aisle"]), ("fx/hall", 1, .4), ("board/fx/shrink", 4, .55), ("board/fx/wind", 8, .55), ("board/205d_0", NOTHERE, 1.0), ("board/205e_0", NOHAND, 1.0), ("board/205e_1", NARR, 1.0),
              *[("fx/step", A + 4 + 13 * i, .25) for i in range(10)], ("fx/hall", C["aisle"] - 8, .5), ("board/fx/tap", C["aisle"] + 40, .15)]
if TORCH:                                                                  # the pool of light is where the cone meets the floor
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    ring = [lamp["beam"].matrix_world @ v.co for v in lamp["beam"].data.vertices]
    for i, v in enumerate(pool.data.vertices):
        p, q = ring[i], ring[i + 40]
        assert q.z < 0 < p.z, "the torch must point at the floor"
        v.co = p.lerp(q, (p.z - .002) / (p.z - q.z))
render(out, C["stop"] - 1, sounds, want)
