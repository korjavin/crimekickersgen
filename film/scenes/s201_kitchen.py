"""Film two, the kitchen of scenes 1 to 3: blender -b --python scenes/s201_kitchen.py -- <out dir> <dumpling|phone|tv|hum> [half] [first-last | frame frame ...]
dumpling (201a-201c): Primm helps, Windman moves the hand away and takes the cup alone; who ate the last dumpling? One breath of five is jagged: Tiebi, with a crumb on his chin.
phone (201d): the teacher calls; Tiebi listens, the girl beside him.
tv (202c): the five before the television, which we see from behind; its light is all there is.
hum (203c, 203d): Tiebi hums five notes and stops; the others wait for more; Windman gets up; they go, out of the door towards us."""
import json, math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import daughter, phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from s07_people import X, Yt, Zt, between, look, moods, pin, seated, where
from s09_common import Stroll, cutter, parse, put, show, span
from scene import ease, jumps, key, lerp, render, shot
from sets import home
from sets.lab import light
from spark import clear
from two_common import reach, to

out, part, half, want = parse(sys.argv, ("dumpling", "phone", "tv", "hum"))
C = {"dumpling": dict(elbow=1, plate=97, breath=193, crumb=292, stop=404), "phone": dict(phone=1, stop=157),
     "tv": dict(five=1, near=63, ear=152, stop=228), "hum": dict(hum=1, never=100, rise=182, door=262, stop=318)}[part]
BLUE = ((.75, .55, .50), (.66, .84, 1.22), (.20, .21, .36))               # tv: lamp (none), light of the screen, darkness
s = kit.stage(bg="#141a3a", night=BLUE if part == "tv" else home.EVENING)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = home.build()
SIT = part != "phone"
lad, dad, wind, pho = (primm.build() if SIT else None), tiebi.build(), (windman.build() if SIT else None), (phoboman.build() if SIT else None)
girl = daughter.build()
if part == "hum":
    windman.hold(wind)
cam = kit.camera((-.6, -3.2, 1.05), (-.6, 0, 1.05), 37)
if part == "tv":
    light("screen light", (-.35, -.98, .92), (-.35, .8, 1.0), 260, 165, (0, 0, 1))
else:
    kit.sun((.12, .80, -.55), 3)                                          # from the front, or the faces at the sides are dark
frames = span(want, C["stop"])
now, far = cutter(C)
R, V = math.radians, Vector
talk = lambda name: json.loads((FILM / "sound/board" / (name + ".json")).read_text())["letters"]
ALL = [dad, girl, wind, lad, pho]
ORDER = [h for h in ALL if h]
SEAT = {dad: ((-1.24, .16), 58), girl: ((-1.02, .74), 32), wind: ((-.40, .98), 0), lad: ((.24, .86), -22), pho: ((.52, .16), -62)}
if part == "tv":                                                          # they have turned to it
    SEAT.update({dad: ((-1.24, .16), 42), girl: ((-1.02, .74), 22), pho: ((.60, .16), -44)})
STOOL, TOP, PLATE = .19, .776, V((-.36, .0, .776))
CUP = {dad: V((-.66, .05, TOP)), girl: V((-.70, .34, TOP)), wind: V((-.42, .44, TOP)), lad: V((-.06, .40, TOP)), pho: V((.0, .06, TOP))}
W = {h: where((*SEAT[h][0], STOOL if h is pho else 0), R(SEAT[h][1])) for h in ORDER}
FACE = {h: W[h].translation + V((0, 0, {pho: 1.0, girl: .98}.get(h, 1.25))) for h in ORDER}
US = V((-.35, -3.0, 1.25))
for h in (dad, lad, wind):
    if h:
        moods(h.face, 5 if h is wind else 3)
PHONE = V((-1.22, 2.24, 1.50))
key(place["phone"], 1, location=PHONE + V((0, .06, 0)))

# ---------- what stands on the table ----------
show(place["supper"], False, 1)
T = home.tone
china, band, tea = T("home.white", "#fbf5e8", "#cdbba8"), T("home.blue", "#5b7fc4", "#40548f"), T("s201.tea", "#c06a26", "#8c451a")
cups = {h: home.group("cup", lambda: home.bowl(china, band, tea, .050, .074), CUP[h]) for h in ORDER}


def plate():
    home.inked("plate", home.solid([(0, .09), (.010, .15), (.018, .158), (.018, .150), (.010, .10)], 48), china, .004)
    for n_, z, q, m in (("plate ring", .0112, .128, band), ("plate middle", .0126, .119, china)):
        kit.mesh(n_, home.solid([(.009, q), (z, q)], 48), m)
    dough = T("s201.crumb", "#d99a45", "#9a6528")
    for i in range(9):
        a, q = i * 2.4, .028 * (i + .3) ** .5
        home.inked("crumb", kit.ball((q * math.cos(a), q * math.sin(a), .017), (.007 + .004 * (i % 3), .008, .007)), dough, .002)


home.group("plate", plate, PLATE)
for h in ORDER:
    key(place["chairs"][ALL.index(h)], 1, location=(*SEAT[h][0], 0), rotation_euler=(0, 0, R(SEAT[h][1])))
crumb = home.group("crumb", lambda: home.inked("crumb on chin", kit.ball((0, 0, 0), (.015, .009, .012)), T("s201.dough", "#fff3d2", "#d9c39a"), .003))
show(crumb, False, 1)

if part == "phone":                                                       # the handset leaves the wall, on its own cord
    ear = place["handset"]
    ear.parent = None
    cord = home.inked("cord", kit.tube([(t, 0, -.9 * t * (1 - t), .006, .006) for t in [i / 8 for i in range(9)]], 24, 8, (0, 1, 0)), T("home.dark", "#4a3a36", "#2f2424"), .003)
if part == "tv":                                                          # the set stands on a box before the table, its back to us
    wood, dark = T("home.wood", "#b8703a", "#87492a"), T("home.dark", "#4a3a36", "#2f2424")
    tv, back = place["tv"], home.group("tv back", lambda: (
        kit.box("tube", (-.17, .17), (.16, .25), (.16, .47), dark, .009), [kit.box("vent", (-.31, .31), (.158, .166), (z, z + .012), dark, 0) for z in (.09, .12, .51, .54)],
        [home.inked("aerial", kit.tube([(s_ * .02, .05, .58, .006, .006), (s_ * .20, .05, .86, .005, .005)], 4, 8, (0, 1, 0)), dark, .003) for s_ in (1, -1)]))
    back.parent = tv
    key(tv, 1, location=(-.35, -1.25, .44), rotation_euler=(0, 0, math.pi))
    kit.box("stool", (-.68, -.02), (-1.47, -1.03), (0, .44), wood, .010)
    for o in tv.children_recursive:
        o.visible_shadow = False

# ---------- when things happen ----------
SEE, AWAY, TAKE = 34, 27, 52                                              # dumpling
WHO = C.get("plate", 0) + 14
CURL, POINT = C.get("breath", 0) + 8, C.get("breath", 0) + 34
TELL, WIPE = C.get("crumb", 0) + 5, C.get("crumb", 0) + 46
RING = C.get("stop", 0) - 17
LIFT, EAR, HELLO = 8, 26, 30                                              # phone
HUM, STOP, THEN = 5, 57, 74                                               # hum
KNOW, UP, NEED = C.get("never", 0) + 8, C.get("rise", 0) + 2, C.get("rise", 0) + 16


def eyes(h, f):
    n, t, i = now(f), f - C[now(f)], ALL.index(h)
    plan = {
        "elbow": {wind: [(1, US)], lad: [(1, FACE.get(wind)), (AWAY + 4, V((-.05, .6, .95))), (AWAY + 22, FACE.get(wind))], girl: [(1, FACE.get(lad))], dad: [(1, FACE.get(lad))], pho: [(1, FACE.get(wind))]},
        "plate": {wind: [(1, US)], dad: [(1, PLATE), (120, FACE.get(pho)), (142, V((-.5, -1.2, 1.9)))], girl: [(1, PLATE), (118, FACE.get(pho)), (152, FACE[dad])], lad: [(1, PLATE), (116, FACE.get(pho)), (150, FACE[girl])],
                  pho: [(1, PLATE), (112, FACE.get(lad)), (136, FACE[girl]), (166, FACE[dad])]},
        "breath": {wind: [(1, US)], dad: [(1, V((-.5, -1.2, 1.7))), (POINT + 2, FACE.get(wind))], girl: [(1, V((-.3, -1.4, 1.2))), (POINT + 20, FACE[dad])], lad: [(1, V((-.3, -1.4, 1.3))), (POINT + 23, FACE[dad])], pho: [(1, V((-.4, -1.2, 1.2))), (POINT + 26, FACE[dad])]},
        "crumb": {wind: [(1, US)], dad: [(1, V((-.75, -.7, 1.5))), (WIPE + 26, V((-.55, -.35, 1.05))), (RING + 2, V((.2, -.15, 1.55)))], girl: [(1, FACE[dad]), (RING + 4, PHONE)], lad: [(1, FACE[dad])], pho: [(1, FACE[dad])]},
        "five": {h: [(1, V((-.35, -1.6, 1.0)))]}, "near": {h: [(1, V((-.35, -1.9, 1.0))), *([(130, FACE[dad])] if h is girl else [(134, FACE[girl])] if h is dad else [])]}, "ear": {h: [(1, V((-.35, -1.9, 1.0)))]},
        "hum": {dad: [(1, V((-.2, -1.6, 1.45)))], girl: [(1, FACE[dad])], wind: [(1, V((-1.0, -1.2, 1.3)))], lad: [(1, FACE[dad])], pho: [(1, FACE[dad])]},
        "never": {dad: [(1, V((-.2, -1.6, 1.45))), (104, FACE.get(lad)), (146, V((-.3, -1.4, 1.1)))], girl: [(1, FACE[dad])], wind: [(1, US)], lad: [(1, FACE[dad])], pho: [(1, FACE[dad])]},
        "rise": {wind: [(1, US), (NEED + 34, V((1.2, -2.6, 1.5)))], **{k: [(1, FACE[dad]), (UP + 4 + 3 * i, V((-.40, .9, 1.62))), (UP + 60 + 4 * i, FACE[dad] if k is girl else V((.8, -2.6, 1.4)))] for k in (dad, girl, lad, pho) if k}},
    }[n][h]
    if part == "dumpling" and h in (dad, pho) and n != "elbow":            # a little towards us, or we see only ears
        plan = [(at, p + V((0, -.95 if h is pho else -.5, 0)) if at < RING else p) for at, p in plan]
    if part == "hum" and h is pho:
        plan = [(at, p + V((0, -1.3, 0))) for at, p in plan]
    return between(f, plan, 9)


def sit(h, f, aim, lean=0.0, much=1.0, tilt=0.0, sway=0.0):
    """Sitting on his chair: (aims, root)."""
    i = ALL.index(h)
    a = motion.idle(h, f, f / 24 + i * 1.3)
    a["spine"], a["chest"] = X(.04 + .5 * lean), X(.04 + .5 * lean + .012 * math.sin(f * .08 + i)) @ Yt(sway)
    if h is pho:
        a, r = seated(h, a, knees=.35)[0], V()
    else:
        a, r = seated(h, a, knees=.24 if h is wind else .10)
        if h is girl:
            for sd, k in ((1, "L"), (-1, "R")):                           # her feet do not reach the floor
                a["shin." + k] = (0, -.12 + .16 * math.sin(f * .11 + sd), -1)
    return look(h, a, r, W[h], aim, much, 1.25, .15 if h is pho else .28, tilt), r


def around(h, f, a, r, which="LR", much=1.0):
    """Hands at both sides of the own cup on the table."""
    q = W[h].inverted() @ CUP[h]
    for sd, k in ((1, "L"), (-1, "R")):
        if k in which:
            hands.shape(h, k, hold=.7)
            a = motion.touch(h, f, a, r, k, q + V((sd * .056, -.035, .042)), much, (-sd * .18, -1, .02), (sd, .3, -.8), palm=(-sd, 0, .15))
    return a


def cup_at(h, f):
    """(place, tilt) of a cup."""
    if part == "dumpling" and h is wind:
        held = V((.17, .40, .95 + .008 * math.sin(f * .2)))
        lips = W[wind] @ V((.0, -.29, 1.21))
        own = W[wind] @ V((.05, -.42, 1.02))
        drink = ease(f, TAKE + 20, TAKE + 32) * (1 - ease(f, TAKE + 41, TAKE + 44))
        p = held.lerp(own, ease(f, TAKE + 8, TAKE + 22)).lerp(lips, drink)
        return (p, .5 * drink) if now(f) == "elbow" else (CUP[h], 0)
    return CUP[h], 0


def dumpling(f, M):
    n, t, act = now(f), f - C[now(f)], {}
    # Windman first: Primm's hand goes to his elbow, and his hand to Primm's.
    a, r = sit(wind, f, eyes(wind, f), 0, .8, tilt=.10 * (n == "plate") if n != "breath" else .16 * ease(t, 0, 14), sway=0)
    if n != "elbow":
        a["head"] = a["head"] @ X(-.10 if n == "plate" else -.10 + .22 * ease(t, 2, 16) - .22 * ease(f, POINT - 2, POINT + 8))
        a = around(wind, f, a, r, "LR" if n == "plate" else "L")
        if n != "plate":
            up = ease(f, POINT, POINT + 9) if n == "breath" else 1 - ease(f, WIPE + 10, WIPE + 22)
            a = around(wind, f, a, r, "R", 1 - up)
            hands.shape(wind, "R", point=up, hold=.7 * (1 - up))
            goal = W[wind].translation + V((-.84, -.56, 1.41 + .008 * math.sin(f * .3)))      # over the head of the girl
            way = V((-.80, -.55, -.02))
            a = reach(wind, f, a, r, W[wind], "R", goal, up, way, (0, 0, -1), pole=(-.6, .3, -1))
        act[wind] = a, r
    else:
        a["head"] = a["head"] @ X(-.16)
        cup, _ = cup_at(wind, f)
        rest, down = W[wind] @ V((.40, -.36, .84)), V((-.3, 0, -1))
        hands.shape(wind, "R", hold=.5)
        a = reach(wind, f, a, r, W[wind], "R", W[wind] @ V((-.36, -.34, .80)), 1, (.15, -1, -.05), (0, 0, -1), pole=(-1, .3, -.6))
        a = reach(wind, f, a, r, W[wind], "L", rest, 1, (-.25, -1, 0), down, pole=(1, .3, -.8))
        elbow = W[wind] @ wind.pose(f, a, r)["fore.L"].to_translation()
        # Primm: cup in his left, right hand on the elbow; it is pushed off and goes home.
        b, q = sit(lad, f, eyes(lad, f), .16)
        given = ease(f, TAKE + 10, TAKE + 24)
        hands.shape(lad, "L", hold=.8 * (1 - given))
        b = reach(lad, f, b, q, W[lad], "L", (cup_at(wind, min(f, TAKE + 7))[0] + V((-.005, -.075, .035))).lerp(W[lad] @ V((.16, -.42, .82)), given), 1, (-.9, .15, .05) if given < .4 else (-.3, -1, 0), (0, 1, .1) if given < .4 else (0, 0, -1), pole=(1, .2, -.7))
        off, back = ease(f, AWAY + 2, AWAY + 14), ease(f, AWAY + 20, AWAY + 34)
        on_ = elbow + V((-.02, -.06, .09))
        spot = (on_ + V((.12, -.14, .06))).lerp(on_, ease(f, 1, 9)).lerp(on_ + V((.12, -.34, -.03)), off).lerp(W[lad] @ V((-.16, -.40, .82)), back)
        hands.shape(lad, "R", open=.4 * off * (1 - back), hold=.6 * (1 - off))
        b = reach(lad, f, b, q, W[lad], "R", spot, 1, V((-.9, -.1, -.15)).lerp(V((-.3, -1, 0)), back), V((0, .3, -1)), pole=(-.4, .2, -1))
        wrist = W[lad] @ lad.pose(f, b, q)["hand.R"].to_translation()
        # Windman: the same left hand takes it by the wrist, sets it aside and goes for the cup.
        come, grab = ease(f, AWAY - 11, AWAY), ease(f, TAKE - 8, TAKE + 4)
        hands.shape(wind, "L", hold=.85, open=0)
        goal = rest.lerp(wrist + V((.045, -.055, .045)), come).lerp(cup + V((.0, .045, .045)), grab)
        way = V((-.25, -1, 0)).lerp(V((.85, -.45, -.10)), come).lerp(V((.55, -.8, .1)).lerp(V((-.4, -.9, .1)), ease(f, TAKE + 8, TAKE + 22)), grab)
        a = reach(wind, f, a, r, W[wind], "L", goal, 1, way, down.lerp(V((0, 0, -1)), come).lerp(V((-1, 0, .1)), grab), pole=(1, .3, -.8))
        act[wind], act[lad] = (a, r), (b, q)
    for h in (dad, girl, lad, pho):
        if h in act:
            continue
        start = ease(f, RING + 2, RING + 12)
        a, r = sit(h, f, eyes(h, f), {"plate": .22 - .10 * ease(t, 40, 60)}.get(n, .08) - .16 * start * (h is not pho))
        if h is dad and n == "crumb":                                     # feels his chin, finds it
            a = around(dad, f, a, r, "L")
            chin = ease(f, WIPE - 12, WIPE) * (1 - ease(f, WIPE + 16, WIPE + 28))
            a = around(dad, f, a, r, "R", 1 - chin)
            hands.shape(dad, "R", point=chin, hold=.7 * (1 - chin))
            head = dad.pose(f, a, r)["head"] @ dad.rest["head"].inverted()
            a = motion.touch(dad, f, a, r, "R", head @ (CHIN + V((-.004, -.014 - .05 * (1 - chin), -.006 + .004 * math.sin(f * .9)))), chin, (.35, .25, .9), (-1, -.2, -.6), palm=(.5, .8, -.2))
        elif h is dad and n == "breath":
            shrug = ease(f, POINT + 4, POINT + 12)
            a = around(dad, f, a, r, "R")
            hands.shape(dad, "L", open=shrug)
            a = motion.touch(dad, f, around(dad, f, a, r, "L"), r, "L", (.30, -.42, 1.02 + r.z * 0), shrug, (.4, -1, .5), (1, .3, -.8), palm=(0, -.3, 1))
        else:
            a = around(h, f, a, r)
        act[h] = a, r
    return act


def phone(f):
    act = {}
    spot, turn = V((-.93, 1.70, 0)), R(-14)
    Wd = where(spot, turn)
    aim = between(f, [(1, PHONE), (20, V((-1.1, -.6, 1.2))), (HELLO + 40, V((-1.4, -.4, 1.05))), (HELLO + 100, V((1.6, -1.2, 1.1)))], 10)
    a, r = motion.idle(dad, f, f / 24), V((0, 0, 0))
    a["chest"] = X(.02 + .012 * math.sin(f * .08))
    a = look(dad, a, r, Wd, aim, .9, 1.0, .25, tilt=-.06 * ease(f, LIFT + 6, EAR))
    a["chest"] = a["chest"] @ X(.03)
    head = Wd @ (dad.pose(f, a, r)["head"] @ dad.rest["head"].inverted())
    # The handset: on the cradle, then at his right ear, speaking end before the mouth.
    k = ease(f, LIFT + 2, EAR)
    x, z = (head.to_3x3() @ V((.10, .50, 1))).normalized(), head.to_3x3() @ V((-1, -.22, 0))
    z = (z - x * z.dot(x)).normalized()
    turned = Matrix((x, z.cross(x), z)).transposed()
    ring = f < LIFT and math.sin(f * 2 * math.pi / 48) > -.35
    q0, q1 = Quaternion((0, 1, 0), .10 * ring * (-1) ** f), turned.to_quaternion()
    q = q0.slerp(q1, k)
    ear_at = head @ V((-.118, -.035, 1.625))
    p = PHONE.lerp(ear_at - turned @ V((0, -.05, .098)), k) + V((0, -.16, .02)) * math.sin(math.pi * k)
    key(ear, f, location=p, rotation_euler=q.to_euler())
    end = p + q.to_matrix() @ V((-.10, -.05, .085))
    hook = PHONE + V((-.05, -.03, -.12))
    d = end - hook                                                         # the cord hangs in the plane through both ends
    side_ = V((0, 0, 1)).cross(d).normalized()
    turn_ = Matrix((d.normalized(), side_, d.cross(side_).normalized())).transposed().to_euler()
    key(cord, f, location=hook, rotation_euler=turn_, scale=(d.length, 1, .35), hide_render=k < .02)
    grip = p + q.to_matrix() @ V((0, -.05, .135))
    go = ease(f, 1, LIFT)
    hands.shape(dad, "R", fist=.55 * go, hold=.45 * go)
    outer = q.to_matrix() @ V((0, 0, 1))
    way = V((-.55, .75, .35)).lerp(head.to_3x3() @ V((.25, .55, .75)), k)
    a = reach(dad, f, a, r, Wd, "R", grip.lerp(grip + V((.05, -.10, -.05)), 1 - go) + outer * .015 + way.normalized() * .055, 1, way, V((0, .8, -.6)).lerp(head.to_3x3() @ V((1, .15, 0)), k), pole=(-1, .1, -.7))
    hands.shape(dad, "L", fist=.4 * ease(f, HELLO + 44, HELLO + 56))
    act[dad] = a, r, spot, turn
    g_spot, g_turn = V((-1.52, 1.45, 0)), R(28)
    Wg = where(g_spot, g_turn)
    b, q_ = motion.idle(girl, f, f / 24 + 2), V((.010 * math.sin(f * .05), 0, 0))
    b.update(motion.planted(girl, q_))
    b = look(girl, b, q_, Wg, between(f, [(1, PHONE), (18, head @ V((0, -.1, 1.60))), (HELLO + 104, V((1.4, -1.4, 1.1)))], 10), .95, 1.2, .25)
    hold = ease(f, HELLO + 44, HELLO + 58)                                 # she takes his sleeve when it says "afraid"
    hands.shape(girl, "L", hold=.8 * hold)
    sleeve = Wd @ V((-.27, -.08, .98))
    act[girl] = b, q_, g_spot, g_turn
    return act


def tv_part(f):
    act = {}
    for h in ORDER:
        i, n = ALL.index(h), now(f)
        a, r = sit(h, f, eyes(h, f), {dad: .30, girl: .18, wind: .10, lad: .26, pho: .16}[h], tilt=0)
        if h is wind:                                                     # turns his ear to it, a hand behind it
            a["neck"], a["head"] = Zt(.30), Zt(.62) @ X(.05) @ Yt(-.06)
            a = around(h, f, a, r, "L")
            head = h.pose(f, a, r)["head"] @ h.rest["head"].inverted()
            hands.shape(h, "R", open=.2)
            a = motion.touch(h, f, a, r, "R", head @ V((-.185, -.02, 1.72)), 1, (.10, .10, 1), (-1, .1, -.6), palm=(.25, -1, 0))
        elif h is girl and n != "five" and f > 126:
            a = around(h, f, a, r)
        else:
            a = around(h, f, a, r)
        act[h] = a, r
    return act


WALKS = {}


def hum(f):
    n, act = now(f), {}
    for h in ORDER:
        i = ALL.index(h)
        if n == "door":
            if h is girl:                                                 # she stays, and waves
                a, r = sit(h, f, V((.9, -3.6, 1.5)), 0)
                a = around(h, f, a, r, "R")
                hands.shape(h, "L", open=1)
                a = motion.touch(h, f, a, r, "L", (.24 + .05 * math.sin(f * .55), -.18, 1.16), 1, (.25 * math.sin(f * .55), -.1, 1), (1, .2, -.6), palm=(0, -1, 0))
                act[h] = a, r
                continue
            st = WALKS[h]
            a, r, spot, turn = st.at(f)
            if h is wind:
                a = windman.carry(wind, a, .9)
            a = dict(a)
            act[h] = a, r, spot, turn
            continue
        wait = ease(f, STOP + 6 + 4 * i, STOP + 20 + 4 * i) * (1 - ease(f, KNOW + 34, KNOW + 48)) if h not in (dad, wind) else 0
        a, r = sit(h, f, eyes(h, f), .04 + .34 * wait, tilt=.08 * math.sin(f * .26) * (HUM < f < STOP) if h is dad else 0)
        if h is dad:
            a = around(dad, f, a, r, "L")
            up = 1 - ease(f, KNOW + 4, KNOW + 18)
            beat = .03 * math.sin((f - HUM) * 2 * math.pi / 8.7) * (HUM < f < STOP)
            hands.shape(dad, "R", point=up, hold=.7 * (1 - up))
            a = around(dad, f, a, r, "R", 1 - up)
            a = motion.touch(dad, f, a, r, "R", (-.44, -.22, 1.44 + beat), up, (-.05, -.05, 1), (-1, .2, -.8), palm=(.5, -1, 0))
            if f < STOP:
                a["head"] = a["head"] @ X(-.10)
        elif h is wind:
            rise = ease(f, UP, UP + 20)
            bow = math.sin(math.pi * ease(f, UP - 6, UP + 20))
            b, q = motion.idle(h, f, f / 24), V()
            b["spine"], b["chest"] = X(-.02), X(-.03 + .012 * math.sin(f * .08))
            b = look(h, b, q, where((-.40, .98 - .06 * rise, 0), 0), eyes(h, f), .9, 1.0, .35)
            a, r = motion.mix(h, (a, r), (b, q), rise)
            a["spine"] = X(.30 * bow) @ a["spine"]
            a = around(h, f, a, r, "L", 1 - ease(f, UP, UP + 10))
            if n == "rise":
                fist = ease(f, NEED + 36, NEED + 46)                      # "I": the fist on the chest
                hands.shape(h, "L", fist=.9 * fist, hold=.5 * (1 - fist))
                a = motion.touch(h, f, a, r, "L", (.02, -.27, 1.36), fist, (-1, .25, .15), (1, -.1, -.7), palm=(0, 1, 0))
            spot = V((-.40, .98 - .06 * rise, 0))
            key(place["chairs"][2], f, location=(-.40, .98 + .16 * rise, 0))
            act[h] = windman.carry(wind, a, .95), r, spot, 0
            continue
        else:
            a = around(h, f, a, r)
        act[h] = a, r
    return act


# ---------- what is added to the heroes ----------
if part == "dumpling":
    lips = [V(v.co) for v in dad.face.parts["mouth"].data.vertices]
    CHIN = sum(lips, V()) / len(lips) + V((.020, .004, -.028))
    curls = {h: fx.Breath(shaky=h is dad, size=1.0 if h is not dad else 1.1, seed=i, name=f"breath{i}") for i, h in enumerate(ORDER)}
    dusk = clear("s201.dusk", "#0b1238", 0)                                # when he listens the room behind them goes dark
    for q in ([(-2.1, 1.47, 0), (2.75, 1.47, 0), (2.75, 1.47, 2.28), (-2.1, 1.47, 2.28)], [(-1.72, -2.5, 0), (-1.72, 1.47, 0), (-1.72, 1.47, 2.28), (-1.72, -2.5, 2.28)]):
        home.patches("s201.dusk", [q], dusk)
    dim = next(n for n in dusk.node_tree.nodes if n.type == "MIX_SHADER").inputs[0]
    ASIDE = {dad: 1.25, girl: 1.2, wind: 1.25, lad: 1.2, pho: -1.0}          # which way the curls blow, whatever the heads do
if part == "hum":
    A = C["door"]
    WALKS = {wind: Stroll(wind, (.88, -1.55, 0), (.98, -4.6, 0), A - 14, 1.05, go=False, stop=False, quiet=.5), dad: Stroll(dad, (.20, -.75, 0), (.60, -4.0, 0), A - 4, 1.0, go=False, stop=False, quiet=.4),
             lad: Stroll(lad, (1.46, -.55, 0), (1.22, -4.0, 0), A - 6, 1.0, go=False, stop=False, quiet=.4), pho: Stroll(pho, (.44, -.42, 0), (.95, -4.0, 0), A - 2, .95, go=False, stop=False, quiet=.4)}
    for o in [o for o in bpy.data.objects if o.name.startswith(("home.front wall", "home.door frame", "home.dado", "home.rail", "home.grooves"))]:
        c = [o.matrix_world @ V(v.co) for v in o.data.vertices]
        if o.name.startswith(("home.front wall", "home.door frame")) or max(p.y for p in c) < -3.3:      # the wall behind the camera: a new one with a doorway
            for f, off in ((1, True),):
                key(o, f, hide_render=off)
    night = T("s201.outside", "#4a3a5c", "#33284a")
    walls = [kit.box("outer wall", x, (-3.6, -3.4), z, night, .012) for x, z in (((-2.1, .22), (0, 2.28)), ((1.50, 2.75), (0, 2.28)), ((.22, 1.50), (2.06, 2.28)))]
    for w in walls:
        w.visible_shadow = False
        for f, off in ((1, True), (A - 1, True), (A, False)):
            key(w, f, hide_render=off)
    show(place["door"], False, 1)                                         # wide open, out of sight
    for o in [o for o in bpy.data.objects if o.name.startswith("home.grooves")]:      # one mesh for all walls: only the lines at the door go
        for v in o.data.vertices:
            if (o.matrix_world @ v.co).y < -3.3:
                v.co.z = -9
    snow = fx.Snow((.9, -4.2, 1.2), (2.4, 1.0, 2.6))
primm.clean_shadows() if lad else None

# ---------- the loop ----------
for f in frames:
    n, u, M = now(f), far(f), {}
    got = dumpling(f, M) if part == "dumpling" else phone(f) if part == "phone" else tv_part(f) if part == "tv" else hum(f)
    for h, g in got.items():
        girl.floor = 0.0 if part == "phone" else None
        a, r, spot, turn = g if len(g) == 4 else (*g, W[h].translation, R(SEAT[h][1]))
        M[h], world = put(h, f, a, r, spot, turn)
        if SIT:
            FACE[h] = world @ (M[h]["head"] @ V((0, .25 if h is pho else .10, 0)))
        if part == "dumpling":
            on = 0
            if n == "breath":                                             # one after the other, as he listens
                on = ease(f, CURL + 4 * ORDER.index(h), CURL + 4 * ORDER.index(h) + 12) * (1 if h is dad else 1 - ease(f, POINT + 24, POINT + 36))
            elif n == "crumb":
                on = (h is dad) * (1 - ease(f, WIPE + 4, WIPE + 14))
            if h is pho:
                face = world @ (M[h]["head"] @ h.rest["head"].inverted()).to_4x4()
                way = face.to_3x3() @ V((0, -1, 0))
                place_ = world @ M[h]["head"].to_translation() + way.normalized() * .36 + V((0, 0, .12))
            else:
                place_ = fx.mouth(h, M[h], world)[0]
            if n == "crumb" and h is dad:                                 # beside the cheek: the chin must be seen
                place_ = place_ + V((.13, 0, .03))
            curls[h].at(f, on * (.8 if n == "crumb" else 1), place_, ASIDE[h])
            if h is dad:
                key(crumb, f, location=world @ (M[h]["head"] @ h.rest["head"].inverted() @ CHIN), rotation_euler=(0, 0, turn))
                show(crumb, f < WIPE + 8, f)
    if part == "dumpling":
        out_ = V((0, 0, -9)) if n == "elbow" else V()                      # the cook would stand before the two
        for o in (pho.rig, place["chairs"][4]):
            key(o, f, location=V((*SEAT[pho][0], STOOL if o is pho.rig else 0)) + out_)
        dim.default_value = .72 * ease(f, C["breath"] + 1, CURL + 6) * (1 - ease(f, WIPE + 6, WIPE + 18))
        dim.keyframe_insert("default_value", frame=f)
        key(place["handset"], f, rotation_euler=(0, .10 * (f >= RING) * (-1) ** f, 0))
    for h in ORDER:
        p, tip = cup_at(h, f)
        if h is pho and n == "elbow":
            p = p + V((0, 0, -9))
        key(cups[h], f, location=p, rotation_euler=(-tip, 0, 0))
    if part == "hum":
        snow.at(f, 1 if n == "door" else 0)
    if part == "tv":
        show(tv, n == "five", f)                                          # near shots: the camera stands where it is
        lamp = bpy.data.objects["screen light"].data
        key(lamp, f, energy=260 * (1 + .10 * (math.sin(f * .9) > .55) - .08 * (math.sin(f * .37) > .7)))
    eye, aim, lens = {
        "elbow": lambda: (lerp((-.02, -1.28, 1.32), (-.06, -1.18, 1.31), u), (-.07, .80, 1.10), 37),
        "plate": lambda: (lerp((-.34, -2.45, 1.62), (-.34, -2.30, 1.58), u), (-.34, .30, 1.00), 35),
        "breath": lambda: (lerp((-.32, -2.55, 1.30), (-.32, -2.35, 1.28), u), (-.32, .30, 1.10), 34),
        "crumb": lambda: (lerp((-.42, -1.25, 1.26), (-.46, -1.15, 1.26), u), lerp((-1.02, .16, 1.17), (-1.04, .16, 1.17), u), 46),
        "phone": lambda: (lerp((-1.22, -.62, 1.36), (-1.18, -.40, 1.36), u), (-1.14, 1.8, 1.33), 39),
        "five": lambda: (lerp((-.42, -3.15, 1.50), (-.40, -3.0, 1.48), u), (-.33, .2, .98), 34),
        "near": lambda: (lerp((-.15, -1.35, 1.32), (-.25, -1.12, 1.30), u), (-.92, .50, 1.08), 36),
        "ear": lambda: (lerp((-.14, -1.85, 1.36), (-.10, -1.70, 1.35), u), (.06, .70, 1.10), 34),
        "hum": lambda: (lerp((-.30, -2.35, 1.36), (-.32, -2.20, 1.34), u), (-.34, .30, 1.06), 33),
        "never": lambda: (lerp((-.40, -1.55, 1.28), (-.42, -1.45, 1.28), u), (-.98, .35, 1.12), 38),
        "rise": lambda: (lerp((-.30, -2.30, 1.10), (-.28, -2.15, 1.14), u), lerp((-.32, .60, 1.12), (-.32, .60, 1.30), ease(f, UP - 4, UP + 20)), 31),
        "door": lambda: (lerp((.94, -5.0, 1.42), (.94, -5.25, 1.42), u), (.86, -2.0, 1.15), 34)}[n]()
    shot(cam, f, eye, aim, lens)

# ---------- cloth, faces, voices ----------
if lad:
    if want and "-" not in want[0]:
        for f in frames:
            primm.coat(lad, f, f)
    else:
        cuts = [*C.values()]
        for a, b in zip(cuts, cuts[1:]):
            a, b = max(a, frames[0]), min(b - 1, frames[-1])
            if a <= b:
                primm.coat(lad, a, b)
for h in (dad, lad, wind):
    if h:
        h.face.set(1, laugh=0, smile=0, sad=0, a=0, e=0, o=0)
if pho:
    pho.face.set(1, calm=1)


def mood(h, name, *keys):
    for f, v in keys:
        h.face.set(f, **{name: v})


if part == "dumpling":
    motion.speak(wind.face, talk("201a_0"), SEE), motion.speak(pho.face, talk("201b_0"), WHO), motion.speak(wind.face, talk("201c_0"), POINT + 6)
    mood(wind, "smile", (1, 0), (SEE + 24, 0), (SEE + 32, .8), (96, .8), (97, 0), (POINT + 58, 0), (POINT + 64, .8))
    mood(lad, "smile", (1, .7), (AWAY, .7), (AWAY + 8, 0)), mood(lad, "up", (AWAY, 0), (AWAY + 8, .8), (96, .5), (97, 0))
    mood(dad, "up", (WHO + 24, 0), (WHO + 32, .9), (POINT, .9), (POINT + 6, 0)), mood(dad, "smile", (WHO + 24, 0), (WHO + 32, .8), (POINT, .8), (POINT + 6, 0), (WIPE + 14, 0), (WIPE + 24, 1), (RING, 1), (RING + 5, 0))
    mood(dad, "scared", (POINT + 1, 0), (POINT + 7, .9), (WIPE + 6, .9), (WIPE + 16, 0))
    mood(girl, "happy", (1, 1), (C["breath"], 1), (C["breath"] + 8, 0), (C["crumb"], .0), (C["crumb"] + 1, 1), (RING, 1), (RING + 5, 0)), mood(girl, "amazed", (RING, 0), (RING + 6, .8))
    blinks = {dad: (20, 70, 128, 170, 212, 330, 372), lad: (12, 60, 88, 140, 180, 220, 270), girl: (30, 80, 132, 176, 222, 268, 320, 366), pho: (24, 66, 150, 184, 226, 274)}
    sounds = [("board/music/two_home", 1, .30), ("board/fx/tap", 9, .12), ("board/201a_0", SEE, 1.0), ("fx/sniff", TAKE + 26, .25), ("board/201b_0", WHO, 1.0), ("fx/hall", 1, .25), ("fx/hall", 241, .25), ("board/fx/bubble", C["breath"], .18), ("board/201c_0", POINT + 6, 1.0), ("board/201c_1", TELL, 1.0), ("board/fx/phone", RING, .5)]
elif part == "phone":
    mood(dad, "down", (1, 0), (HELLO + 40, 0), (HELLO + 52, 1)), mood(dad, "up", (HELLO - 6, 0), (HELLO + 4, .7), (HELLO + 40, .7), (HELLO + 50, 0)), mood(dad, "sad", (HELLO + 42, 0), (HELLO + 56, .5))
    mood(girl, "happy", (1, 0), (HELLO + 18, 0), (HELLO + 30, 1), (HELLO + 46, 1), (HELLO + 56, 0)), mood(girl, "worried", (HELLO + 46, 0), (HELLO + 58, 1))      # no school: glad at first
    blinks = {dad: (22, 58, 96, 130), girl: (14, 50, 88, 128, 148)}
    sounds = [("board/music/two_news", 1, .28), ("board/fx/phone", 1, .5, LIFT + 1), ("board/fx/tap", LIFT, .5), ("board/201d_0", HELLO, 1.0), ("fx/hall", 1, .25)]
elif part == "tv":
    HARD, THOUSANDS = 12, C["near"] + 2
    motion.speak(lad.face, talk("202c_0"), HARD)
    dad.face.set(1, scared=.6), girl.face.set(1, amazed=1), pho.face.set(1, surprised=1), lad.face.set(1, up=.8), wind.face.set(1, down=.8)
    mood(girl, "amazed", (118, 1), (128, 0)), mood(girl, "worried", (118, 0), (128, 1)), mood(dad, "scared", (122, .6), (134, 0)), mood(dad, "down", (122, 0), (134, .8))
    blinks = {dad: (30, 84, 140), girl: (18, 74, 120, 146), lad: (44, 170, 206), pho: (24, 162, 200)}
    sounds = [("board/music/two_news", 1, .28), ("board/fx/sea", 1, .12), ("board/fx/sea", 120, .08), ("board/202c_0", HARD, 1.0), ("board/202c_1", THOUSANDS, 1.0), ("fx/hall", 1, .25)]
else:
    motion.speak(lad.face, talk("203c_0"), THEN), motion.speak(dad.face, talk("203c_1"), KNOW), motion.speak(wind.face, talk("203d_0"), NEED)
    mood(dad, "blink", (1, 1), (STOP + 2, 1), (STOP + 6, 0)), mood(dad, "smile", (1, 0), (2, .6), (STOP, .6), (STOP + 4, 0)), mood(dad, "up", (STOP + 2, 0), (STOP + 8, .9), (KNOW + 40, .9), (KNOW + 50, 0)), mood(dad, "sad", (KNOW + 74, 0), (KNOW + 76, .6), (C["rise"], .4), (C["rise"] + 20, 0))
    girl.face.set(1, happy=0), mood(girl, "amazed", (STOP, 0), (STOP + 14, .8), (KNOW + 40, .8), (KNOW + 50, 0)), mood(lad, "up", (STOP, 0), (STOP + 12, .8), (KNOW + 40, .8), (KNOW + 50, 0))
    mood(pho, "surprised", (STOP, 0), (STOP + 14, 1), (KNOW + 40, 1), (KNOW + 50, 0)), mood(girl, "happy", (C["door"] - 1, 0), (C["door"], 1))
    blinks = {dad: (90, 130, 168, 214, 246), girl: (26, 92, 140, 196, 230), lad: (34, 70, 120, 200, 250), pho: (44, 96, 150, 210)}
    A = C["rise"]
    sounds = [("fx/hall", 1, .3), ("fx/hall", 200, .2), ("board/fx/tune_hum", HUM, .8), ("board/203c_0", THEN, 1.0), ("board/203c_1", KNOW, 1.0), ("board/music/two_road", A, .30), ("fx/creak", UP, .4), ("board/203d_0", NEED, 1.0),
              ("board/fx/wind", C["door"], .3), *[("fx/step", C["door"] + 3 + 9 * i, .6) for i in range(6)]]
for h, at in blinks.items():
    for f in at:
        if not (part == "hum" and h is dad and f < STOP + 8):
            motion.blink(h.face, f)
jumps(cam, cam.data, *(h.rig for h in ORDER), *cups.values(), *(place["chairs"] if part == "dumpling" else ()))
render(out, C["stop"] - 1, sounds, want)
