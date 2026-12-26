"""Pass It On, 309. The marked item changes once more. One part."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import hands, kit, motion
from heroes import phoboman, primm, rtv02
from mathutils import Vector as V
from scene import ease, jumps, key, render, shot
from three_common import Board, carton, flaps, mug
from two_common import parse, put, span, stand, where
from s304_merge import cargo, metal
from s308_soup import BOX, UP, band, index, label, march, scene, squat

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
    if f < 97:
        shot(cam, f, (5.78, -3.76+.31*offer, 1.38), (6.18, -.07, 1.02), 32)
    elif f < 169:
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
row = [rtv02.build() for _ in range(4)]
bot = row[0]
gait = march(bot)
case, cup, tag, strip = carton(), mug(), label(), band(.014)
kit.clean_light()
frames = span(want, b.stop)
for f in frames:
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
