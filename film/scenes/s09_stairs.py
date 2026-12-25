"""Scene 9 in the basement (09b, 09c): blender -b --python scenes/s09_stairs.py -- <out dir> [half] [first-last | frame frame ...]
down: Marcel comes down alone, the badge in his hand. wall: his flashlight finds the manual. two, bin: its two rows, read one after the other in the circle of light.
face: he understands. go: he looks to where the machine is and runs."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import hands, kit, motion, things
from heroes import tiebi
from mathutils import Matrix, Quaternion, Vector
from s09_common import RUN, Stroll, X, Zt, cutter, look, moods, parse, put, show, span, where
from s07_people import between
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import basement

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#0c0c14", night=basement.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place, dad = basement.stairs(), tiebi.build()
moods(dad.face)
cam = kit.camera((0, -2, 1), (0, 1, 1.7), 27)
R = math.radians
C = dict(down=1, wall=126, two=196, bin=262, face=334, go=392, stop=430)
now, along = cutter(C)
frames = span(want, C["stop"])
badge = things.give(dad, things.badge(), "R", "card back")
torch = things.give(dad, things.flashlight(), "R", "torch")
things_ = {badge: ("down",), torch: ("wall", "two", "bin", "face", "go")}

# Circle of light on the manual: everything outside it is darker.
MX, MZ = basement.MANUAL
RAD = .52
from spark import clear
ring = [(math.cos(a), math.sin(a)) for a in (2 * math.pi * i / 72 for i in range(72))]
shade = kit.mesh("s09.shade", ([(x * q, 0, z * q) for q in (1, 9) for x, z in ring], [(i, (i + 1) % 72, 72 + (i + 1) % 72, 72 + i) for i in range(72)]), clear("s09.shade", "#0a0a14", .52), False)
glow = kit.mesh("s09.glow", ([(x, 0, z) for x, z in ring], [tuple(range(72))]), clear("s09.glow", "#fff0b4", .13), False)
for o in (shade, glow):
    o.visible_shadow = False
ROW = {"two": MZ + .45, "bin": MZ - .45}

# ---------- stairs ----------
PACE = 15                                                                   # frames for one step of the stairs
STEP = lambda i: basement.step(i) + Vector((0, 0, 0))


def climb(f):
    """Goes down one step after the other. i: number of the step under each foot."""
    t = f / PACE
    n, u = divmod(t, 1)
    n = int(n)
    J = dad.joints
    J["foot.L"][0][2]
    first = 8                                                                # the left foot stands on this step at n = 0
    feet = {}
    for k, off in (("L", 0), ("R", 1)):
        turns = n + off                                                      # each foot moves in every second beat, two steps at a time
        moving = turns % 2 == 1
        at = first - off - 2 * (turns // 2) + (2 if off else 0)
        a, b = STEP(at), STEP(at - 2)
        w = kit.smoothstep(min(1, u / .92)) if moving else 0
        p = a.lerp(b, w)
        if at - 2 < 0:
            p = Vector((0, a.y - .30 * 2 * w, max(0, a.z * (1 - w))))
        if moving:
            p.z = max(p.z, a.z + .05 * math.sin(math.pi * u) if u < .5 else p.z) + .05 * math.sin(math.pi * u)
        roll = (.45 * math.sin(math.pi * u)) if moving else 0
        feet[k] = (p + Vector(((.095 if k == "L" else -.095), .02, 0)), roll)
    y = sum(p.y for p, _ in feet.values()) / 2
    min(p.z for p, _ in feet.values())
    body = basement.step(0).z + (y - basement.step(0).y) / .30 * .18
    body = body - .055 + .022 * math.cos(2 * math.pi * u)
    return Vector((0, y - .03, body)), feet, n + u


def down(f):
    spot, feet, beat = climb(f + 6)
    sway = math.sin(math.pi * beat)
    a = motion.idle(dad, f, f / 24)
    a["hips"] = Zt(.10 * sway)
    a["spine"], a["chest"] = X(.05), Zt(-.10 * sway) @ X(.05)
    look_down = ease(f, 40, 56) * (1 - ease(f, 78, 90))
    a["neck"], a["head"] = X(.10 + .15 * look_down), X(.14 + .26 * look_down) @ Zt(-.18 * look_down + .10 * math.sin(f * .05) * (1 - look_down))
    root = Vector((.02 * sway, 0, 0))
    q, J = Quaternion((0, 0, 1), .10 * sway), dad.joints
    hips = Vector(J["hips"][0])
    for s, k in ((1, "L"), (-1, "R")):
        p, roll = feet[k]
        hip = hips + root + q @ (Vector(J["thigh." + k][0]) - hips)
        ankle = p - spot + Vector((0, 0, J["foot." + k][0][2] + .02))
        a["thigh." + k], a["shin." + k] = kit.reach(hip, ankle, *((Vector(J[b + k][1]) - Vector(J[b + k][0])).length for b in ("thigh.", "shin.")), (s * .12, -1, 0))
        a["foot." + k] = Vector((s * .12, -math.cos(roll), -.12 - math.sin(roll)))
    swing = math.sin(math.pi * beat)
    a["arm.L"], a["fore.L"] = Vector((.18, .22 * swing, -1)), Vector((.06, -.18 + .20 * swing, -1))
    hands.shape(dad, "R", hold=1)
    a = motion.touch(dad, f, a, root, "R", (-.17, -.36, 1.35 + .01 * math.sin(f * .2)), 1, (.35, -.35, 1), (-1, .3, -.8), palm=(0, .9, -.3))
    put(dad, f, a, root, spot, 0)


# ---------- the wall ----------
ARRIVE = Stroll(dad, (1.05, -2.35, 0), (2.62, -1.55, 0), C["wall"] - 10)
STAND, TURN = Vector((2.62, -1.55, 0)), math.atan2(MX - 2.62, 1.55)         # he faces the middle of the manual


def beam_at(f):
    """The middle of the circle of light on the wall."""
    f - C["wall"]
    if now(f) == "wall":
        return between(f, [(1, (2.7, 0, .6)), (C["wall"] + 28, (MX - .5, 0, MZ - .35)), (C["wall"] + 48, (MX - .55, 0, MZ + .35))], 14)
    if now(f) in ROW:
        u = ease(f, C[now(f)] + 16, C[now(f)] + 40)
        return Vector((MX + lerp((-1.0,), (1.0,), u)[0], 0, ROW[now(f)]))
    return Vector((MX + .9, 0, MZ - .5))


def wall(f):
    t = f - C["wall"]
    if now(f) == "go":
        g = C["go"] + 8
        a, r = motion.idle(dad, f, f / 24), Vector()
        run = Stroll(dad, STAND, STAND + Vector((6, -.1, 0)), g, 1.05, RUN, .3, .1, stop=False)
        a, r, spot, way = run.at(f, a)
        turn = TURN + ((way - TURN + math.pi) % (2 * math.pi) - math.pi) * ease(f, C["go"], g + 5)
    elif now(f) == "wall":
        a, r, spot, way = ARRIVE.at(f)
        turn = way + (TURN - way) * ease(f, ARRIVE.b - 8, ARRIVE.b + 6)
    else:
        a, r, spot, turn = motion.idle(dad, f, f / 24), Vector(), STAND, TURN
    W = where(spot, turn)
    at = beam_at(f)
    shock = {"wall": .5 * ease(t, 46, 58), "face": 1, "two": .5, "bin": 1, "go": 1 - ease(f, C["go"], C["go"] + 8)}[now(f)]
    u = f - C["face"]
    if now(f) != "go":
        a["spine"], a["chest"] = X(-.06 * shock), X(-.08 * shock + .02 * math.sin(f * (.12 + .10 * shock)))
        see = at if now(f) != "face" else between(f, [(C["face"], at), (C["face"] + 34, (3.95, -1.35, 1.56))], 8)
        a = look(dad, a, r, W, see, chest=.12)
        lift = 1 if now(f) != "wall" else ease(t, 0, 10)
        drop = ease(u, 6, 26) if now(f) == "face" else 0
        hands.shape(dad, "R", fist=.95), hands.shape(dad, "L", open=.7 * shock)
        hand = Vector((-.20, -.40, 1.20)).lerp(Vector((-.24, -.34, 1.02)), drop)
        W.inverted() @ at - hand
        a = motion.touch(dad, f, a, r, "R", hand, lift, (.55, -1, -.25), (-1, .5, -.6), palm=(.9, .5, .1))
        a = motion.touch(dad, f, a, r, "L", (.34, -.16, .98), shock, (.35, -.5, -.9), (1, .5, -.6), palm=(-.2, 0, -1))
    else:
        hands.shape(dad, "R", fist=.95), hands.shape(dad, "L", fist=.8 * ease(f, C["go"], C["go"] + 10))
    M, W = put(dad, f, a, r, spot, turn)
    if now(f) == "go":
        key(torch, f, rotation_quaternion=BASIS.to_quaternion())
        key(torch["beam"], f, scale=(.5,) * 3, hide_render=False)
        return
    # The light has to meet the circle on the wall: turn the flashlight in his fist.
    bone = dad.rig.data.bones["hand.R"]
    H = W @ M["hand.R"] @ Matrix.Translation((0, bone.length, 0))
    grip = H @ BASIS.translation
    old = (H.to_3x3() @ BASIS.to_3x3()).col[2].normalized()
    q = old.rotation_difference((Vector(at) - grip).normalized())
    q = H.to_quaternion().inverted() @ q @ H.to_quaternion() @ BASIS.to_quaternion()
    key(torch, f, rotation_quaternion=q)
    far = (Vector(at) - grip).length / 2.7
    key(torch["beam"], f, scale=(far,) * 3, hide_render=now(f) in ROW)


kit.box("room end", (-3, 8), (-6.7, -6.5), (0, 3.1), basement.T("wall", "#7a7680"), 0)             # behind the camera of the wide view
torch.rotation_mode = "QUATERNION"
BASIS = torch.matrix_basis.copy()
for f in frames:
    n = now(f)
    for o, when in things_.items():
        show(o, n in when, f)
    down(f) if n == "down" else wall(f)
    dark = n == "down"
    key(place["key"].data, f, energy=0 if dark else 4)
    key(place["below"].data, f, energy=520 if dark else 0)
    at = beam_at(f)
    for o, y in ((shade, -.062), (glow, -.060)):
        key(o, f, location=(at[0], y, at[2]), scale=(torch["beam"].scale.x * .56 if n == "wall" else RAD * 1.12,) * 3, hide_render=n not in ROW and not (o is glow and n == "wall" and f > C["wall"] + 6))
    u = along(f)
    e = kit.smoothstep(u)
    eye, target, lens = {"down": lambda: (lerp((0, -2.35, .95), (0, -2.65, 1.0), u), lerp((0, 1.2, 2.0), (0, .8, 1.45), e), 27),
                         "wall": lambda: (lerp((3.85, -5.6, 1.50), (4.0, -5.1, 1.52), e), lerp((3.85, 0, 1.40), (4.0, 0, 1.46), e), 30),
                         "two": lambda: (lerp((MX, -2.75, MZ + .30), (MX, -2.55, MZ + .32), u), (MX, 0, MZ + .36), 30),
                         "bin": lambda: (lerp((MX, -2.75, MZ - .30), (MX, -2.55, MZ - .32), u), (MX, 0, MZ - .36), 30),
                         "face": lambda: (lerp((3.62, -.42, 1.62), (3.42, -.52, 1.62), e), (2.62, -1.55, 1.56), 38),
                         "go": lambda: ((4.0, -5.1, 1.52), (4.0, 0, 1.46), 30)}[n]()
    shot(cam, f, eye, target, lens)

for f, m in ((1, dict(scared=.0, down=.3)), (44, dict(down=1)), (80, dict(down=1)), (90, dict(down=.2)), (C["wall"] + 1, dict(down=0, scared=0)), (C["wall"] + 44, dict(scared=0, o=0)), (C["wall"] + 54, dict(scared=.8, o=.5)),
             (C["face"] - 1, dict(scared=1, o=.6, left=0, down=0)), (C["face"] + 12, dict(scared=1, o=.6)), (C["face"] + 30, dict(scared=.5, o=0, left=0, down=.6)), (C["face"] + 46, dict(scared=0, down=0)), (C["go"], dict(scared=0))):
    dad.face.set(f, **m)
for f in (30, 100, C["wall"] + 30, C["face"] + 24, C["face"] + 40):
    motion.blink(dad.face, f)
sounds = [("board/09b_0", 5, 1.0), ("board/09c_0", C["wall"] + 58, 1.0)]
sounds += [("fx/step", round(PACE * (k + .92)) - 6, .55) for k in range(8)]
steps(sounds, ARRIVE.move, C["wall"], ARRIVE.b, ARRIVE.t0 + 10 / 24, 1, "fx/step", .5)
sounds += [("fx/key", C["wall"] + 27, .5), ("board/fx/tap", C["bin"], .35)]
sounds += [("fx/step", C["go"] + 9 + 7 * i, .6) for i in range(5)]
jumps(cam, cam.data, place["key"].data, place["below"].data, shade, glow, torch, badge, dad.rig)
render(out, C["stop"], sounds, want)
