"""Scene 10, second half (10e, 10f): blender -b --python scenes/s10_two.py -- <out dir> [half] [first-last | frame frame ...]
one: the machine is full of soup; Windman holds Primm's hand and their light runs together into one huge shape. They look at each other, and it lets go; the hands do not.
fall: with its light gone the machine coughs, dies and spits out the last soup; the wave takes their feet away and they land on their backs. Nobody breathes. Then one of them giggles.
laugh: both lie on the wet floor, hand in hand, and laugh."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Vector
from s09_common import X, Yt, Zt, cutter, look, moods, parse, put, show, span, where
from s07_people import between
from scene import ease, jumps, key, lerp, render, shot
from sets import basement
from spark import clear

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#0c0c14", night=basement.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = basement.build()
lad, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
for h, n in ((dad, 3), (lad, 3), (wind, 5)):
    moods(h.face, n)
cam = kit.camera(*basement.SHOTS["10a"])
R = math.radians
C = dict(one=1, close=196, fall=268, laugh=366, faces=420, stop=534)
now, along = cutter(C)
frames = span(want, C["stop"])
bpy.context.view_layer.update()
INSIDE = place["inside"].matrix_world.copy()
AWAY = (0, -60, 0)
W_AT, L_AT, HANDS = Vector((-.52, -.70, 0)), Vector((.40, -.70, 0)), Vector((-.02, -.80, .82))
DIE, SLIP, LAND = C["fall"] + 14, C["fall"] + 21, C["fall"] + 33              # the machine goes out; the wave is at their heels; their backs are on the floor
JOIN, PEAK, PART, APART = 40, 122, 214, 244                                 # frames: light begins, both nearly one, they decide, two again


def one(f):
    """0: two, 1: one."""
    return .93 * ease(f, JOIN, PEAK) * (1 - ease(f, PART, APART)) + .012 * math.sin(f * .2) * ease(f, PEAK - 10, PEAK)


def pair(f):
    calm, meet = ease(f, JOIN, JOIN + 30), ease(f, C["close"] + 4, C["close"] + 16)
    ease(f, APART - 6, APART + 6)
    for h, spot, side, turn, mate in ((wind, W_AT, "L", R(6), L_AT), (lad, L_AT, "R", R(-6), W_AT)):
        W = where(spot, turn)
        sd = 1 if side == "L" else -1
        a, r = motion.idle(h, f, f / 24 + sd), Vector((sd * .015 * math.sin(f * .045), 0, -.004))
        a["spine"], a["chest"] = X(-.02 - .04 * calm * (1 - meet)), X(-.02 - .06 * calm * (1 - meet) + .015 * math.sin(f * .11 + sd))
        a.update(motion.planted(h, r))
        up = -.20 * calm * (1 - meet)
        a["neck"], a["head"] = X(up * .5), Zt(sd * .85 * meet) @ X(up + .04 * meet) @ Yt(-sd * .10 * calm * (1 - meet))
        if meet:
            a["chest"] = Zt(sd * .12 * meet) @ a["chest"]
        other = "R" if side == "L" else "L"
        hands.shape(h, side, hold=.9), hands.shape(h, other, open=.6 * calm)
        squeeze = .02 * math.sin(math.pi * ease(f, PART + 4, PART + 18))
        p = W.inverted() @ (HANDS + Vector((-sd * .055, .012 * sd, squeeze)))
        a = motion.touch(h, f, a, r, side, p, 1, (sd * .22, -.18, -1), (sd, .6, -.5), palm=(sd, 0, 0))
        a = motion.touch(h, f, a, r, other, (-sd * (.46 + .05 * calm), -.16, 1.00 + .06 * calm), 1, (-sd * .35, -.45, -.8), (-sd, .6, -.4), palm=(0, -.9, .2))
        if h is lad:
            a = primm.clear(lad, a)
        if f >= SLIP:
            drop(h, f, a, r, spot, turn, sd)
        else:
            put(h, f, a, r, spot, turn)


def drop(h, f, a, r, spot, turn, sd):
    """From standing to lying: the feet shoot out towards us, the back comes down, the hands stay together."""
    u = min((f - SLIP) / (LAND - SLIP), 1)
    b, x = back_pose(h, f, 0)
    a, r = motion.mix(h, (a, r), (b, Vector()), ease(u, 0, .8))
    fly = math.sin(math.pi * min(u * 1.1, 1))
    tilt = -math.pi / 2 * u ** 1.3
    bump = .05 * math.sin(math.pi * ease(f, LAND, LAND + 7)) if f > LAND else 0
    mid0, mid1 = Vector((spot.x, spot.y, .95)), Vector((x, -1.55 + .95, BACK[h]))     # the middle of the body falls like a stone
    mid = mid0.lerp(mid1, u)
    mid.z = mid0.z + (mid1.z - mid0.z) * u * u + bump
    q = Matrix.Rotation(turn * (1 - u), 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
    at = mid - q.to_3x3() @ Vector((0, 0, .95))
    W = Matrix.Translation(at) @ q
    side = "L" if sd > 0 else "R"
    grip = HANDS.lerp(Vector((-.03, -.69, .19)), u) + Vector((-sd * .055 * (1 - u) - sd * .01 * u, 0, .22 * fly))
    a = motion.touch(h, f, a, r, side, W.inverted() @ grip, 1, (sd * .4, -.1, -1), (sd, .4, -.3), palm=(sd * (1 - u), (1 if h is wind else -1) * u, 0))
    other = "R" if side == "L" else "L"
    a = motion.touch(h, f, a, r, other, (-sd * .66, -.12, 1.62), fly, (-sd * .6, -.2, 1), (-sd, .3, -.4), palm=(0, -1, 0))
    h.pose(f, a, r)
    key(h.rig, f, location=at, rotation_euler=q.to_euler(), scale=(1, 1, 1))


def by_side(f):
    if now(f) == "faces":
        key(pho.rig, f, location=AWAY), key(dad.rig, f, location=AWAY)
        return
    fright = ease(f, SLIP, SLIP + 6) * (1 - ease(f, C["laugh"] - 4, C["laugh"] + 10))
    down = [(SLIP, (-.1, -.6, .5))] if f >= SLIP else []
    spot, turn = Vector((-1.72, -.85, 0)), R(14 + 20 * ease(f, SLIP, SLIP + 14))
    a = motion.idle(pho, f, f / 24)
    a["chest"] = X(.04 + .015 * math.sin(f * .1))
    a = look(pho, a, Vector(), where(spot, turn), between(f, [(1, (-.1, -.7, 1.4)), (JOIN + 20, (0, -.6, 2.2)), (PART + 4, (-.1, -.7, 1.3)), *down], 20 if f < SLIP else 8), chest=.15, much=.8)
    for sd, k in ((1, "L"), (-1, "R")):                                     # hands on his belly, at peace
        hands.shape(pho, k, relax=1)
        a = motion.touch(pho, f, a, Vector(), k, (sd * .10, -.30, .57 + .004 * math.sin(f * .1)), 1, (-sd * .8, -.5, .1), (sd, .3, -.8), palm=(-sd * .2, 1, 0))
    put(pho, f, a, Vector(), spot, turn)
    spot, turn = Vector((1.72, -.45, 0)), R(-16 - 24 * ease(f, SLIP, SLIP + 14))
    W = where(spot, turn)
    a = motion.idle(dad, f, f / 24 + 2)
    ease(f, JOIN + 14, JOIN + 34) * (1 - ease(f, APART, APART + 12))
    bend = ease(f, LAND + 8, LAND + 26) * (1 - ease(f, C["laugh"] + 4, C["laugh"] + 22))                  # leans over them: are they alive?
    a["spine"], a["chest"] = X(-.02 + .16 * bend), X(-.03 + .16 * bend + .02 * math.sin(f * .12))
    a = look(dad, a, Vector(), W, between(f, [(1, (0, -.7, 1.5)), (JOIN + 14, (0, -.6, 2.6)), (PART + 6, (0, -.7, 1.5)), *down], 18 if f < SLIP else 8), chest=.18, much=.85)
    for k, sd, cross, way, pole, palm in (("R", -1, (.17, -.235, 1.24), (1, .06, .10), (-1, -.1, -.5), (0, 1, 0)), ("L", 1, (-.17, -.285, 1.18), (-1, .10, .12), (1, -.1, -.5), (0, 1, 0))):
        hands.shape(dad, k, open=.9 * fright)                                # arms crossed; they fly out to catch what is out of reach
        a = motion.touch(dad, f, a, Vector(), k, Vector(cross).lerp(Vector((sd * .30, -.44, 1.12)), fright), 1, Vector(way).lerp(Vector((sd * .15, -1, .1)), fright), pole, palm=Vector(palm).lerp(Vector((-sd * .8, 0, -.6)), fright))
    put(dad, f, a, Vector(), spot, turn)


def back_pose(h, f, ha):
    """The pose of one who lies on his back, and his place across the room."""
    x, side, late = (-.56, "L", 0) if h is wind else (.50, "R", 4)
    sd = 1 if side == "L" else -1
    a = {**motion.idle(h, 0, 0)}
    a["spine"], a["chest"] = X(.03 * ha), X(.05 * ha)
    a["neck"], a["head"] = X(.30 + .08 * ha), Zt(sd * (.42 + .10 * math.sin((f - C["laugh"]) * .06 + late)) * ease(f, LAND + 14, LAND + 34)) @ X(.22 - .10 * ha)
    for s_, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k] = Vector((s_ * .24, -.04 - (.16 if k == side else 0), -1)), Vector((s_ * .16, .05 + (.16 if k == side else 0), -1))
        a["foot." + k] = Vector((s_ * .45, -1, .12))
    r = Vector()
    other = "R" if side == "L" else "L"
    hands.shape(h, side, hold=.9), hands.shape(h, other, open=.5)
    meet = (sd * (.53 + (.01 if h is wind else -.01)), .02 + (-.03 if h is wind else .03), .86)
    a = motion.touch(h, f, a, r, side, meet, 1, (sd * .55, .05, -1), (sd, .3, -.2), palm=(0, 1, 0) if h is wind else (0, -1, 0))
    a = motion.touch(h, f, a, r, other, (-sd * .62, .06, 1.12), 1, (-sd * .9, .1, -.35), (-sd, .3, -.2), palm=(0, -1, 0))
    return a, x


def lying(f):
    """On their backs, feet to us, heads to the machine, hand in hand on the floor. The laughter starts small."""
    t = f - C["laugh"]
    for h, late in ((wind, 0), (lad, 4)):
        ha = (.5 + .5 * math.sin((t - late) * .85)) * (.35 + .65 * (.5 + .5 * math.sin((t - late) * .13 + 1))) * ease(t, (GIGGLE if h is lad else GIGGLE + 14) - C["laugh"], 6)
        a, x = back_pose(h, f, ha)
        h.pose(f, a, Vector())
        key(h.rig, f, location=(x, -1.55, BACK[h] + .006 * ha), rotation_euler=(-math.pi / 2, 0, 0), scale=(1, 1, 1))


GIGGLE = C["laugh"] - 22                                                    # Primm first
BACK = {wind: .20, lad: .17}
broth = place["soup"][0].parent
flood = fx.Flood(INSIDE @ Vector((.1, -.75, -.498)), (.22, -1, 0), 3.4, 3.6, seed=2)
drip = [fx.Burst(Vector((x, y, .05)), "soup", count=5, size=.02, speed=.9, seconds=.4, seed=i) for i, (x, y) in enumerate(((-1.6, .2), (-.9, .4)))]

dead = [kit.mesh("s10.dead", ([INSIDE @ Vector((.95 * math.cos(q), -.70, .90 + .95 * math.sin(q))) for q in (2 * math.pi * k / 72 for k in range(72))], [tuple(range(72))]), clear("s10.dead", "#07070c", .78), False)]
dead[0].visible_shadow = False
# the last gasp of the machine: its glass lights up white, then it is out
flash = kit.mesh("s10.flash", ([INSIDE @ Vector((1.02 * math.cos(q), -.74, .90 + 1.02 * math.sin(q))) for q in (2 * math.pi * k / 72 for k in range(72))], [tuple(range(72))]), clear("s10.flash", "#fff4d0", .5), False)
flash.visible_shadow = False
veil = next(n.inputs[0] for n in flash.active_material.node_tree.nodes if n.type == "MIX_SHADER")
splash = fx.Burst(Vector((-.03, -.75, .12)), "soup", count=34, size=.045, speed=2.6, seconds=.8, seed=5)
spit = fx.Burst(INSIDE @ Vector((0, -.8, .1)), "soup", way=(.2, -1, .5), count=26, size=.05, speed=2.8, seconds=.8, seed=8)
record = {}
for f in frames:
    n, u = now(f), along(f)
    last = f >= DIE                                                         # the machine is dead
    (lying if f > LAND + 8 else pair)(f)
    by_side(f)
    e = kit.smoothstep(u)
    eye, target, lens = {"one": lambda: (lerp((.05, -5.0, 1.45), (.05, -4.6, 1.50), e), lerp((.05, 1, 1.35), (.05, 1, 1.62), e), 29),
                         "close": lambda: (lerp((-.06, -2.75, 1.42), (-.06, -2.55, 1.40), e), (-.06, 0, 1.36), 33),
                         "fall": lambda: (lerp((.05, -5.0, 1.62), (.05, -4.75, 1.72), e), lerp((.05, 1, 1.05), (.03, 1, .70), ease(f, SLIP, LAND + 6)), 29),
                         "laugh": lambda: (lerp((-.05, -4.5, 1.95), (-.05, -4.2, 2.0), e), (-.02, .2, .66), 31),
                         "faces": lambda: (lerp((-.03, -1.15, 2.15), (-.03, -1.02, 1.98), e), (-.03, -.12, .20), 36)}[n]()
    shot(cam, f, eye, target, lens)
    record[f] = (one(f) if n != "fall" and not last else 0, wind.rig.location.copy(), lad.rig.location.copy(), cam.location.copy())
    show(place["deal"], False, f)
    for o in place["soup"]:
        key(o, f, hide_render=last)
    key(place["inner"].data, f, energy=0 if last else basement.INNER_POWER)
    for l in place["lamps"]:
        key(l.data, f, energy=150 if last else 420)
    wave = ease(f, DIE, SLIP + 3) * (1 - ease(f, LAND - 2, LAND + 22))
    flood.at(f, .55 + .45 * ease(f, 1, 40), .035 + .25 * wave)
    splash.at(f, min(max((f - LAND + 1) / 20, 0), 1), cam)
    spit.at(f, min(max((f - DIE) / 20, 0), 1), cam)
    key(flash, f, hide_render=not DIE - 2 <= f < DIE + 5)
    veil.default_value = {DIE - 2: .35, DIE - 1: .7, DIE: .85, DIE + 1: .6, DIE + 2: .4, DIE + 3: .22, DIE + 4: .1}.get(f, 0)
    veil.keyframe_insert("default_value", frame=f)
    for o in dead:
        key(o, f, hide_render=not last)
    for i, b in enumerate(drip):
        b.at(f, ((f + 23 * i) % 46) / 14 if f >= C["laugh"] and (f + 23 * i) % 46 < 14 else 0, cam)
    key(place["key"], f, rotation_euler=Vector((.30, .62, -.95) if f >= C["laugh"] else basement.SUN["10a"]).to_track_quat("-Z", "Y").to_euler())

place["door"].rotation_euler.z = 0
for l in place["doors"]:
    l.rotation_euler.z = 0
DOWN = LAND + 9                                                             # he lies still from here on
stills = want and "-" not in want[0]
for a, b in ((1, C["fall"] - 1), (C["fall"], SLIP)):
    if stills:
        for f in frames:
            if a <= f <= b:
                primm.coat(lad, f, f)
    elif frames[0] <= b and frames[-1] >= a:
        primm.coat(lad, max(a, frames[0]), min(b, frames[-1]))
if frames[-1] > SLIP:
    # On his back the coat has no "behind" to hang to and its solver flips now and then: one good pose is found and kept, the fall runs into it.
    flaps = [b for b in lad.rig.pose.bones if b.name.startswith("coat")]
    lie = next((f for f in frames if f >= DOWN), None)
    if lie:
        primm.coat(lad, lie, lie)
        s.frame_set(lie)
        flat = {b.name: b.rotation_quaternion.copy() for b in flaps}
        s.frame_set(SLIP)
        up = {b.name: b.rotation_quaternion.copy() for b in flaps}
        for f in frames:
            if f > SLIP:
                for b in flaps:
                    q = flat[b.name] if f >= DOWN else up[b.name].slerp(flat[b.name], ease(f, SLIP, LAND + 2))
                    b.rotation_quaternion = q
                    b.keyframe_insert("rotation_quaternion", frame=f)
    if not stills:
        jump, was = 0, None
        for f in range(max(frames[0], C["fall"]), frames[-1] + 1):
            s.frame_set(f)
            at = [b.rotation_quaternion.copy() for b in flaps]
            jump = max([jump] + [p.rotation_difference(q).angle for p, q in zip(was or at, at)])
            was = at
        print(f"COAT largest turn between two frames: {math.degrees(jump):.0f} degrees")
        assert jump < R(60), "the coat flips"
two = fx.Twin(wind, lad, light=True, height=3.05)
for f, (v, p, q, eye) in record.items():
    wind.rig.location, lad.rig.location, cam.location = p, q, eye
    two.at(f, v, cam)

# ---------- faces ----------
say = lambda n: json.load(open(FILM / f"sound/board/{n}.json"))["letters"]
P_SAY, W_SAY = C["faces"] + 12, C["faces"] + 50
for h in (wind, lad):
    for f, v in ((1, dict(smile=0)), (JOIN + 10, dict(smile=0)), (JOIN + 40, dict(smile=.7)), (PART + 20, dict(smile=.7)), (APART, dict(smile=1)), (DIE, dict(smile=1, o=0, laugh=0)), (SLIP, dict(smile=0, o=1)), (LAND + 6, dict(o=.8)), (LAND + 14, dict(o=.15, smile=0)), (GIGGLE - 2, dict(o=.15, smile=0, laugh=0)), (GIGGLE + 6, dict(o=0, smile=1 if h is lad else .5)), (C["laugh"] - 1, dict(smile=1, laugh=0)), (C["laugh"], dict(smile=0, laugh=1))):
        h.face.set(f, **v)
for f in range(C["laugh"], C["stop"], 4):
    for h, line, off in ((wind, (W_SAY, 20), 0), (lad, (P_SAY, 30), 2)):
        talk = line[0] - 4 <= f <= line[0] + line[1] + 4
        h.face.set(f, laugh=0 if talk else .72 + .28 * math.sin(f * 1.1 + off), smile=.5 if talk else 0)
motion.speak(lad.face, say("10f_0"), P_SAY), motion.speak(wind.face, say("10f_1"), W_SAY)
for f, v in ((JOIN, 0), (JOIN + 12, 1), (PART - 8, 1), (PART - 3, 0)):       # Marcel does not dare to look away: his fear is seen in his face
    dad.face.set(f, scared=.7 * v)
for f, v in ((APART, 0), (APART + 10, .9), (DIE, .9), (SLIP, 0), (C["laugh"] + 2, 0), (C["laugh"] + 14, 1)):
    dad.face.set(f, smile=v)
for f, v in ((DIE, 0), (SLIP, 1), (C["laugh"] - 6, 1), (C["laugh"] + 8, 0)):
    dad.face.set(f, scared=v)
for f in (22, 90, 160, APART + 8):
    motion.blink(dad.face, f)
pho.face.set(1, calm=1), pho.face.set(APART, calm=1, happy=0), pho.face.set(APART + 10, calm=1, happy=1)
for f, v in ((DIE, 0), (SLIP, 1), (C["laugh"], 1), (C["laugh"] + 10, 0)):
    pho.face.set(f, surprised=v, happy=1 - v)
sounds = [("board/music/machine", 1, .30, DIE), ("board/fx/flood", 1, .30), ("board/fx/bubble", 60, .35), ("board/10e_0", 66, 1.15), ("board/fx/grow", JOIN + 4, .45), ("board/fx/split", PART + 2, .7),
          ("board/fx/boom", DIE - 2, .40), ("board/fx/off", DIE + 1, .5), ("board/fx/flood", DIE + 2, .55, LAND + 24), ("fx/heavy", LAND, .8), ("fx/heavy", LAND + 2, .6), ("board/fx/slap", LAND, .5), ("fx/laugh", GIGGLE, .22, C["laugh"] + 3), ("board/music/roof", C["laugh"], .30), ("fx/laugh", C["laugh"] + 4, .55), ("board/10f_0", P_SAY, 1.0), ("board/10f_1", W_SAY, 1.0), ("fx/laugh", W_SAY + 24, .5)]
jumps(cam, cam.data, place["key"], place["inner"].data, *(l.data for l in place["lamps"]), *(h.rig for h in (lad, dad, wind, pho)))
render(out, C["stop"], sounds, want)
