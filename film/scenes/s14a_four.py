"""Scene 14d: blender -b --python scenes/s14a_four.py -- <out dir> [half] [first-last | frame frame ...]
The four line up on the stage, the lit army behind them. "Together." """
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s12a_extras import R, STAGE, Quaternion, Vector, X, Yt, Zt, away, between, look, pick, put, stance, talk_time, where
from s14a_army import Back, begin
from s06_extras import blade
import fx, hands, kit, motion
from heroes import phoboman, primm, tiebi, windman
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv, ())
STOP, GROW, BERET, SAY = 124, 26, 46, 76
frames = pick(want, STOP)
back = Back()
back.slide(1, 1)
back.awake()
knight, dad, wind, blob = primm.build(), tiebi.build(), windman.build(), phoboman.build()
spin = windman.hold(wind)
steam = fx.Steam(.42, 1.2, life=30, count=14, spread=.35, seed=3, name="ready")
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
SPOT = dict(wind=(-2.25, 5.62), dad=(-1.30, 5.42), knight=(-.42, 5.55), blob=(.50, 5.62))
LAND = dict(wind=8, knight=13, blob=17)


def jump(f, land):
    """(height, crouch) of a leap that ends at `land`."""
    t = (land - f) / 11
    return max(0, 1.1 * t * (1.9 - t)) if t > 0 else 0, .16 * math.sin(math.pi * min(1, max(0, (f - land) / 12))) if f >= land else .05


def feet(h, a, r, wide, high, lunge=0.0):
    tuck = min(high, .25)
    return stance(h, a, r, {"L": (wide, -lunge, high + tuck * .4), "R": (-wide, lunge, high)}, (0, -1, .1))


def wind_at(f):
    high, crouch = jump(f, LAND["wind"])
    a, r = motion.idle(wind, f, f / 24), Vector((0, 0, high - .06 - crouch))
    a["spine"], a["chest"] = X(.05 + crouch), Zt(.12) @ X(.03 + .015 * math.sin(f * .2))
    a = windman.carry(wind, a)
    a = feet(wind, a, r, .16, high, .12)
    a["arm.R"], a["fore.R"] = (-.80, -.30, .30), (-.22, -.75, .75)          # the fan high beside his head
    a["hand.R"] = Vector((-.05, -1, .08))
    hands.shape(wind, "L", fist=1)
    a = motion.touch(wind, f, a, r, "L", (.36, -.40, 1.16 + r.z), 1, (.05, -.6, .8), (1, .2, -.5))
    return look(wind, a, r, W, (.2, 0, 1.4), 1, .6, 0), r


def dad_at(f):
    a, r = motion.idle(dad, f, f / 24), Vector((0, 0, -.015))
    lift = ease(f, BERET - 10, BERET) * (1 - ease(f, BERET + 16, BERET + 28))
    proud = ease(f, GROW + 6, GROW + 18)
    a["spine"], a["chest"] = X(.10 * (1 - proud)), X(-.07 * proud - .012 * math.sin(f * .2))
    a = stance(dad, a, r, {"L": (.10, -.04, 0), "R": (-.10, .04, 0)})
    tug = .012 * math.sin((f - BERET) * .9) * (BERET < f < BERET + 14)
    dad.bend["beret"] = Quaternion((0, 1, 0), .16 * (1 - ease(f, BERET + 2, BERET + 12)) + tug * 2)
    a["head"] = X(.16 * (1 - proud) + .12 * lift)
    J = dad.joints["head"][0]
    hands.shape(dad, "R", hold=.7 * lift, fist=.75 * (1 - lift))
    hands.shape(dad, "L", fist=.75 * proud)
    a = motion.touch(dad, f, a, r, "R", (-.115 + tug, r.y - .10, J[2] + .235 + r.z), lift, (.55, -.12, .75), (-1, -.1, .0), palm=(1, .1, 0))
    a = motion.touch(dad, f, a, r, "L", (.30, -.10, .92), proud, (-.1, -.35, -1), (1, .4, -.2))
    return a, r


def knight_at(f):
    high, crouch = jump(f, LAND["knight"])
    a, r = motion.idle(knight, f, f / 24), Vector((0, 0, high - .05 - crouch))
    a["spine"], a["chest"] = X(.04 + crouch), X(.02 + .012 * math.sin(f * .2 + 1))
    a = primm.clear(knight, a)
    a = feet(knight, a, r, .13, high, -.08)
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(knight, k, fist=1)
        a = motion.touch(knight, f, a, r, k, (s * .44, -.30, 1.10 + r.z), 1, (s * .15, -1, .05), (s, .4, -.3), palm=(-s, 0, 0))
    return look(knight, a, r, W, (-.4, 0, 1.4), 1, .6, 0), r


def blob_at(f):
    high, crouch = jump(f, LAND["blob"])
    a, r = motion.idle(blob, f, f / 24), Vector((0, 0, high - .03 - crouch * .6))
    boil = .010 * math.sin(f * 1.9) * (f > LAND["blob"])
    a["spine"], a["chest"] = X(crouch * .6), Yt(boil * 2) @ X(-.03)
    a = feet(blob, a, r, .05, high)
    z = blob.joints["arm.L"][0][2]
    for s, k in ((1, "L"), (-1, "R")):
        hands.shape(blob, k, fist=1)
        a = motion.touch(blob, f, a, r, k, (s * .46, -.34, z + .06 + r.z), 1, (s * .05, -.5, .9), (s, .2, -.6))
    return a, r


for f in frames:
    for name, h, at in (("wind", wind, wind_at), ("dad", dad, dad_at), ("knight", knight, knight_at), ("blob", blob, blob_at)):
        x, y = SPOT[name]
        turn = dict(wind=.16, dad=0, knight=-.08, blob=-.20)[name]
        W = where((x, y, STAGE), turn)
        a, r = at(f)
        M = h.pose(f, a, r)
        k = 1.0
        if h is dad:
            t = f - GROW
            k = .085 + (1 - .085) * (ease(t, 0, 10) + .07 * math.sin(max(t - 7, 0) * .7) * math.exp(-max(t - 7, 0) * .22))
        put(h, f, (x, y, STAGE), turn, k)
        if h is knight:
            for s in "LR":
                sd = 1 if s == "L" else -1
                blade(knight, f, s, M, M["hand." + s] @ Vector((0, .055, 0)), (sd * .50, -.30, 1))
        if h is blob:
            top = W @ M["head"] @ blob.rest["head"].inverted() @ Vector((0, 0, blob.joints["head"][1][2] + .05))
            steam.at(f, .9 * ease(f, LAND["blob"], LAND["blob"] + 14), top)
    key(spin, f, rotation_euler=(0, R(41 * f), 0))
    thump = sum(.02 * math.sin(f * 2.4) * math.exp(-(f - b) * .35) * (f >= b) for b in LAND.values())
    e = ease(f, 1, STOP)
    shot(cam, f, lerp((-.95, 1.75, .98), (-.98, 2.35, 1.0), e), lerp((-.90, 5.6, 1.66 + thump), (-.95, 5.6, 1.74), e), 29)
    key(sun, f, rotation_euler=Vector((-.42, .72, -.75)).to_track_quat("-Z", "Y").to_euler())
primm.coat(knight, frames[0], frames[-1])
motion.speak(dad.face, talk_time("board/14d_0"), SAY)
for f, v in ((1, dict(up=0, down=.3)), (BERET + 20, dict(down=.6))):
    dad.face.set(f, **v)
blob.face.set(1, angry=1), knight.face.set(1, down=.8), wind.face.set(1, down=1)
for f in (GROW + 14, BERET + 30, SAY + 34):
    motion.blink(dad.face, f)
sounds = [("board/music/fight", 1, .30), *[("fx/heavy", b, .45) for b in LAND.values()], ("fx/swords", LAND["knight"] + 4, .6), ("board/fx/steam", LAND["blob"] + 4, .45, 80), ("board/fx/grow", GROW, .6), ("board/14d_0", SAY, 1.1)]
render(out, STOP, sounds, want)
