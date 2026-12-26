"""Pass It On, 309. The marked item changes once more. One part."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import hands, kit, motion
from heroes import phoboman, primm, rtv02, windman
from mathutils import Vector as V
from scene import ease, jumps, key, render, shot
from three_common import Board, carton, flaps, mug
from two_common import RUN, X, brace, look, reach, parse, put, span, stand, where
from s304_merge import cargo, metal
from s308_soup import BOX, UP, band, index, label, march, scene, squat, split

P = V((5.69, -.145, 0))
F = V((6.55, -.296, 0))
CUP = V((6.104, -.52, .78))
TAB = V((.016, -.056, .092))


def pin(h, f, a, r, W, k, goal, way, palm, kind):
    """Solve for the finger pad or the centre of a cupped hand, with a fixed palm normal."""
    local = W.inverted()
    d = local.to_3x3() @ V(way)
    a = motion.wrist(h, a, k, d, local.to_3x3() @ V(palm))
    M = h.pose(f, a, r)
    wrist = M["hand."+k].translation
    if kind == "grip":
        o, w, m, n, z, e = h.grids[k]
        contact = M["hand."+k] @ h.rest["hand."+k].inverted() @ (o+w*.074*z+n*.032*z*e)
    elif kind == "tab":
        contact = M["index1."+k] @ V((0, .005, 0))
    else:
        contact = M["index2."+k] @ V((0, .016, 0))
    wrist += local @ goal - contact
    s = 1 if k == "L" else -1
    def length(b):
        x, y, _ = h.joints[b+k]
        return (V(x)-V(y)).length
    a["arm."+k], a["fore."+k] = kit.reach(M["arm."+k].translation, wrist, length("arm."), length("fore."), (s, .12, -.77))
    return motion.wrist(h, a, k, d, local.to_3x3() @ V(palm))


def arrive(f):
    """Continue the last pose of 308h. The carrier crowds Primm back past the carton.
    Pho-boman comes up the shore side, passing behind the seated friends."""
    rise = ease(f, 9, 36)
    back = ease(f, 34, 79)
    offer = ease(f, 68, 94)
    follow = ease(f, 2, 94)
    # The same footfall as the cut. Follow the marked hand around the box.
    a, r, _ = gait.at((3.5 + .0294*(f-1))/gait.speed)
    move = ease(f, 38, 96)
    robot = V((7.97-.17*ease(f, 1, 23)-1.17*move, -.25+1.54*ease(f, 1, 49)-.62*ease(f, 71, 96), 0))
    turn = -1.38+.89*ease(f, 7, 60)
    for k, side in zip("LR", (1, -1)):
        a = metal(bot, f, a, r, k, (.37*side, -.77, 1.15), (-side*.25, -1, .2), (-side*.45, 0, 1), -.73)
    stop, root = squat(bot, f, .16, 0, .38)
    stop = metal(bot, f, stop, root, "R", (-.39, -.86, 1.23), (0, -1, -.2), (.65, -.05, -1), -.86)
    stop = metal(bot, f, stop, root, "L", (.49, -.64, 1.09), (0, -1, -.33), (-1, 0, 0))
    a, r = motion.mix(bot, (a, r), (stop, root), ease(f, 75, 96))
    put(bot, f, a, r, robot, turn)

    # Round the back of the open carton. His short stride comes from the run.
    run, step = RUN.on(pho, .5+f/24, .5, .15)
    a, r = run, V((step.x*.45, 0, step.z))
    bend = ease(f, 62, 89)
    spot = V((3.19+3.36*min(1, (f-1)/72), .494-.79*bend, 0))
    turn = math.pi*.5*(1-bend)-.23*bend
    W = where(spot, turn)
    aim = V((7.05, -.70, .96)).lerp(V((5.66, -.2, 1.24)), back)
    aim = aim.lerp(V((6.3, -2, 1.3)), .75*math.sin(math.pi*ease(f, 22, 65)))
    a = look(pho, a, r, W, aim)
    a, r = motion.mix(pho, (a, r), stand(pho, f, W, aim, .08), offer)
    hands.shape(pho, "R", fist=.84)
    handle = (W @ V((-.34, -.25, .65))).lerp(CUP+V((.083, 0, .064)), offer)
    direction = (W.to_3x3() @ V((0, -1, .25))).lerp(V((-.45, -.85, .3)), offer)
    palm = (W.to_3x3() @ V((1, 0, 0))).lerp(V((1, -.4, 0)), offer)
    a = pin(pho, f, a, r, W, "R", handle, direction, palm, "grip")
    M, W = put(pho, f, a, r, spot, turn)
    o, w, m, n, z, e = pho.grids["R"]
    grip = W @ M["hand.R"] @ pho.rest["hand.R"].inverted() @ (o+w*.074*z+n*.032*z*e)
    key(cup, f, location=grip - V((.083, 0, .064)))
    pho.face.set(f, surprised=.6*ease(f, 25, 45))

    for hero, side in ((wind, -1), (p, 1)):
        gaze = (robot+UP*2).lerp(spot+UP, ease(f, 2, 15))
        a, r, seat, yaw = split(hero, 431+f, 1, side, BOX, gaze)
        W = where(seat, yaw)
        for k, d in zip("LR", (1, -1)):
            point = hero is p and k == "R"
            hands.shape(hero, k, point=float(point), open=.32*(not point))
            goal = seat+V((-.406, -.46, 1.01) if point else (d*.3, -.47, .32))
            a = reach(hero, f, a, r, W, k, goal, 1, (0, -.05, 1) if point else (d*.2, -1, -.53),
                      (0, -1, 0) if point else (0, 0, 1), (d, .17, -.85))
        if hero is wind:
            put(hero, f, a, r, seat, yaw)
            continue
        # Tuck heels under the knees before rising. Keep ITEM in sight.
        pos = seat.lerp(P, back)
        pos.y += .26*math.sin(math.pi*back)
        yaw += .64*back
        W = where(pos, yaw)
        goal = pos+V((-.31+.42*back, -.345, 1.35))
        standing, root = stand(p, f, W, gaze.lerp(goal, ease(f, 52, 86)), .09)
        tuck = ease(f, 2, 16)
        r.z += .11*tuck
        folded = {**a, **motion.planted(p, r, apart=.07)}
        folded["chest"] = X(.51)
        a, r = motion.mix(p, (a, r), (folded, r), tuck)
        a, r = motion.mix(p, (a, r), (standing, root), rise)
        if 34 <= f < 79:
            # Alternate the planted foot around the open box.
            feet = {}
            for k, first in zip("RL", (34, 43)):
                q = ease(f, first, first+11)
                t = ease(f, first+17, first+31)
                foot = V(p.joints["foot."+k][0])
                foot.z = 0
                start = where(seat, -.35) @ foot
                middle = where((6.65, -.36, 0) if k == "R" else (6.14, -.08, 0), -.13) @ foot
                finish = where(P, .29) @ foot
                heel = start.lerp(middle, q).lerp(finish, t)
                heel.z = .13*abs(math.sin(math.pi*(q+t)))
                feet[k] = W.inverted() @ heel
            root.z -= .145*math.sin(math.pi*back)
            a = brace(p, a, root, feet)
            r = root
        target = goal-UP*(.38*(1-rise))
        bent = pin(p, f, a, r, W, "R", target, (0, -.2, 1), (0, -1, -.2), "tab")
        a, r = motion.mix(p, (a, r), (bent, r), ease(f, 1, 14))
        finger, orient = index(p.pose(f, a, r), W)
        hands.shape(p, "L", point=.96*offer)
        offset = V((.019, -.009, 0))+V((.22, .02, -.14))*(1-ease(f, 90, 119))
        bent = pin(p, f, a, r, W, "L", finger+V((0, -.014, 0))+offset, (-.95, -.34, -.1), (0, 1, -.4), "tip")
        a, r = motion.mix(p, (a, r), (bent, r), offer)
        put(p, f, a, r, pos, yaw)
        key(strip, f, location=finger, rotation_euler=orient, hide_render=False)
        key(tag, f, location=finger+V((0, -.014, 0)))
    shot(cam, f, (4.71+1.75*follow, -6.31+3.45*follow, 1.46),
         (6.94-.79*follow, -.51+.34*follow, .87+.35*follow), 38)


def friends(f):
    offer = ease(f, 24, 93)
    peel = ease(f, 126, 160)
    press = ease(f, 158, 177)
    release = ease(f, 193, 230)
    spot = F+V((.365*(1-offer), 0, 0))
    cup_at = CUP+V((.42, .08, -.22))*(1-offer)
    W = where(spot, -.23)
    a, r = stand(pho, f, W, (5.66, -.2, 1.24), .08)
    hands.shape(pho, "R", fist=.84*(1-release), open=release)
    a = pin(pho, f, a, r, W, "R", cup_at+V((.083+.26*release, .02*release, .064-.16*release)),
            (-.45, -.85, .3), (1, -.4, 0), "grip")
    M, W = put(pho, f, a, r, spot, -.23)
    o, w, m, n, z, e = pho.grids["R"]
    grip = W @ M["hand.R"] @ pho.rest["hand.R"].inverted() @ (o+w*.074*z+n*.032*z*e)
    cup_at = (grip - V((.083, 0, .064))).lerp(CUP+V((.183, .073, -.089)), release)
    pho.face.set(f, surprised=.6*offer)
    W = where(P, .29)
    goal = V((5.57, -.52, 1.39)).lerp(V((5.80, -.49, 1.35)), ease(f, 55, 96))
    a, r = stand(p, f, W, goal.lerp(cup_at, peel), .09+.29*press)
    r += W.inverted().to_3x3() @ V((.162, -.138, -.35))*ease(f, 122, 171)
    a.update(motion.planted(p, r))
    hands.shape(p, "R", point=1)
    a = pin(p, f, a, r, W, "R", goal+V((-.22, .08, -.26))*peel,
            (0, -.2, 1), (0, -1, -.2), "tab")
    finger, orient = index(p.pose(f, a, r), W)
    tag_at = (finger+V((0, -.014, 0))).lerp(V((5.964, -.54, 1.13)), peel).lerp(cup_at+TAB, press)
    hands.shape(p, "L", point=.96)
    offset = V((.019, -.009, 0))+V((.22, .02, -.14))*(1-ease(f, 90, 119))+V((-.19, -.04, .13))*release
    a = pin(p, f, a, r, W, "L", tag_at+offset, V((-.95, -.34, -.1)).lerp(V((.81, .02, -.68)), ease(f, 122, 173)), (0, 1, -.4), "tip")
    M, W = put(p, f, a, r, P, .29)
    pad = W @ M["index2.L"] @ V((0, .016, 0))
    tag_at = tag_at.lerp(pad-offset, ease(f,122,134)*(1-ease(f,168,177)))
    key(strip, f, location=finger, rotation_euler=orient, hide_render=peel>.045)
    key(tag, f, location=tag_at)
    key(cup, f, location=cup_at)
    a, r = squat(bot, f, .16*offer, 0, .38*offer)
    a = metal(bot, f, a, r, "R", (-.39, -.86, 1.23), (0, -1, -.2), (.65, -.05, -1), -.86, .51+.49*offer)
    a = metal(bot, f, a, r, "L", (.49, -.64, 1.09), (0, -1, -.33), (-1, 0, 0))
    accept = ease(f, 174, 207)
    spot = V((6.63, .67, 0)).lerp(V((6.37, .30, 0)), accept)
    turn = -.49*(1-accept)
    if accept:
        lean, r = squat(bot, f, .16+.42*accept, 0, .38+.24*accept)
        a.update(lean)
        a = metal(bot, f, a, r, "R", cup_at-spot+V((-.058, .018, .054)), (0, -.77, -.43), (1, 0, 0), -.82, accept)
    put(bot, f, a, r, spot, turn)
    if f < 169:
        shot(cam, f, tag_at+V((-.35, -.48, .17)), tag_at-UP*.024, 62)
    else:
        shot(cam, f, (6.022, -1.21-.13*release, .979), cup_at+UP*.077, 68)


def pack(f):
    lower = ease(f, 241, 283)
    withdraw = ease(f, 281, 296)
    close = ease(f, 289, 304)
    lift = ease(f, 311, 336)
    a, r = squat(bot, f, .68-.58*lift, 0, .82-.74*lift)
    base = BOX+UP*(1.09*lift)
    cup_at = base + V((.018, 0, .78-.756*lower))
    key(case, f, location=base, rotation_euler=(0, 0, 0))
    flaps(case, f, 1-close)
    key(cup, f, location=cup_at)
    key(tag, f, location=cup_at+TAB)
    spot = V((6, .11, 0))
    for k, s in zip("LR", (1, -1)):
        target = cup_at+V((s*(.057+.30*withdraw), 0, .09+.42*withdraw))
        target = target.lerp(base+V((s*.25, 0, .16)), ease(f, 298, 312))
        a = metal(bot, f, a, r, k, target-spot, (0, -.5-.5*withdraw, -.85+.64*withdraw), (-s, 0, 0), -.91+.41*withdraw)
    put(bot, f, a, r, spot, 0)
    shot(cam, f, (5.73, -2.02-2.37*lift, 1.44+.22*lift), base+UP*(.67-.47*lower+.08*lift), 41)


def depart(f):
    end = f >= 457
    for i, h in enumerate(row):
        # The carrier leads. Its followers start on the pier, clear of the cargo lane.
        start = 7.72-1.72*i
        time = (f-337)*.85/24
        a, r, distance = gait.at(time)
        x = start+distance
        spot = V((x, .36*i-.5, -.4*max(0, x-8)))
        if not i:
            base = r+V((0, -.66, 1.09))
            for k in "LR":
                a = cargo(h, f, a, r, k, base)
            key(case, f, location=where(spot, math.pi/2) @ base, rotation_euler=(0, 0, math.pi/2))
            flaps(case, f, 0)
        put(h, f, a, r, spot, math.pi/2)
    if not end:
        shot(cam, f, (7.64-.94*b.along(f), -5.60, 1.48), (7.60+3.46*b.along(f), 0, .91), 38)
    else:
        spot = V((7.10, -1.28, 0))
        a, r = stand(pho, f, where(spot, 1.88), (14, 0, .12), .05+.14*ease(f, 490, 562))
        put(pho, f, a, r, spot, 1.88)
        shot(cam, f, (4.41, -3.76, 1.42), (9.6, -1.42, .75-.31*b.along(f)), 37+5*b.along(f))


out, _, half, want = parse(sys.argv)
b = Board("309")
_, cam = scene(half)
p, pho = primm.build(), phoboman.build()
frames = span(want, b.stop)
wind = windman.build() if frames[0] < 97 else None
row = [rtv02.build() for _ in range(4 if frames[-1] >= 337 else 1)]
bot = row[0]
gait = march(bot)
case, cup, tag, strip = carton(), mug(), label(), band(.014)
kit.clean_light()
for f in frames:
    if wind and f >= 97:
        key(wind.rig, f, location=(0, 0, -20))
    if f < 337:
        for i, h in enumerate(row[1:]):
            key(h.rig, f, location=(0, 0, -12-i))
    if f >= 241:
        key(p.rig, f, location=(0, 0, -14))
        key(pho.rig, f, location=(0, 0, -14))
        key(strip, f, hide_render=True)
    if f < 241:
        key(case, f, location=BOX, rotation_euler=(0, 0, 0))
        flaps(case, f, 1)
        if f < 97:
            arrive(f)
        else:
            friends(f)
    elif f < 337:
        pack(f)
    else:
        key(cup, f, location=(0, 0, -18))
        key(tag, f, location=(0, 0, -18))
        depart(f)
b.speak({"P": p, "F": pho})
motion.blink(p.face, 50)
motion.blink(pho.face, 79)
jumps(cam, cam.data)
render(out, b.stop, b.sounds, want)
