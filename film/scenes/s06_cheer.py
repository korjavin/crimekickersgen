"""Scene 6, the children cheer (06c): blender -b --python scenes/s06_cheer.py -- <out dir> [half] [first-last | frame frame ...]
The four, dirty and out of breath, find out that the noise is for them; Pho-boman waves; Marcel smiles for the first time."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s06_extras as x6
from s06_extras import Vector, X, Yt, Zt, R
import bpy
import hands, kit, mocap, motion
from heroes import children, phoboman, primm, tiebi, windman
from scene import ease, jumps, key, lerp, render, shot

out, want, place = x6.begin(sys.argv)
C = dict(cheer=1, smile=150, stop=252)
frames = x6.pick(want, C["stop"])
STAND = mocap.Move("19_08")
bus = x6.Bus()
knight, dad, wind, blob = primm.build(), tiebi.build(), windman.build(), phoboman.build()
x6.badge_on(dad)
spin = windman.hold(wind)
cam, sun = kit.camera((0, -12, 4), (0, 0, 2)), place["sun"]
CORE, LEG = ["hips", "spine", "chest"], lambda k: ["thigh." + k, "shin." + k]
x6.dirt(dad, [(-.13, 1.20, .035, CORE), (.05, 1.08, .045, CORE), (-.06, 1.34, .022, CORE), (.10, .70, .045, LEG("L")), (-.10, .55, .055, LEG("R")), (.12, .34, .05, LEG("L")), (.050, 1.668, .010, ["head"])])
x6.dirt(wind, [(-.15, 1.22, .040, CORE), (.17, 1.05, .055, CORE), (.02, .98, .035, CORE), (-.15, .62, .05, LEG("R")), (.14, .66, .035, LEG("L"))])
x6.dirt(knight, [(.10, .62, .040, LEG("L")), (-.10, .48, .050, LEG("R")), (.09, .38, .035, LEG("L")), (-.05, 1.22, .022, CORE)])
x6.dirt(blob, [(-.19, .62, .040, CORE), (.20, .50, .045, CORE), (.12, .20, .035, LEG("L")), (-.13, .22, .04, LEG("R"))])

EYE = Vector((4.3, 5.0, 1.85))
MID, SIDE, FACE = Vector((.95, 1.75, 0)), Vector((-.67, .75, 0)), R(132)      # the row stands square to the camera
# who, metres to the right in the picture, metres nearer, body turn, seconds into the recording, frame he hears it, to whom he turns afterwards
ROW = ((dad, -1.55, .10, .10, 1.0, 16, .45), (wind, -.50, -.10, .05, 3.0, 9, .50), (knight, .55, -.05, -.10, 5.5, 13, -.55), (blob, 1.55, .15, -.30, 8.0, 20, -.15))


def one(f, h, right, near, extra, t0, hear, mate):
    """Out of breath, looks round to the bus, then to the man beside him."""
    n = f - C["cheer"]
    a, r = STAND.at(h, t0 + f / 24 * .8, .04)
    a, r = motion.calm(h, a, .85), Vector((r.x * .3, r.y * .3, r.z))
    puff = math.sin(f * .42 + t0) * (1 - ease(n, 50, 110)) * .055
    bent = 1 - ease(n, hear - 4, hear + 8)
    a["spine"], a["chest"] = X(.16 * bent) @ a["spine"], X(.16 * bent + puff) @ a["chest"]
    # The children are behind them: each looks over the shoulder that is nearer to the middle.
    round_ = ease(n, hear, hear + 9) * (1 - ease(n, 58 + hear * .5, 70 + hear * .5))
    pal = ease(n, 60 + hear * .5, 72 + hear * .5) * (1 - ease(n, 104, 116))
    way = 1 if h in (dad, wind) else -1
    a["chest"] = Zt(way * .45 * round_ + .16 * mate * pal) @ a["chest"]
    a["head"] = Zt(way * 1.15 * round_ + mate * 1.5 * pal) @ X(.20 * bent - .06 * round_ - .04) @ a["head"]
    if h is wind:
        a = windman.carry(h, a)
        up = ease(n, hear, hear + 9)
        hands.shape(h, "L", open=.8 * up)
        a = motion.touch(h, f, a, r, "L", (.42, -.36, 1.12 + puff), up * (1 - ease(n, 96, 112)), (.4, -.7, .5), (.9, .3, -.6))
    elif h is knight:
        up = ease(n, 66, 78) * (1 - ease(n, 112, 126))                  # "us?"
        a = primm.clear(h, a)
        for s, k in ((1, "L"), (-1, "R")):
            hands.shape(h, k, open=.8 * up)
            a = motion.touch(h, f, a, r, k, (s * .42, -.34, 1.02), up, (s * .6, -.8, .1), (s * .7, .4, -.8), palm=(0, -.2, 1))
    elif h is blob:                                                      # a small, shy wave
        up = ease(n, 78, 92)
        hands.shape(h, "R", open=up)
        q = .16 * math.sin((f - 80) * .55) * up
        a = motion.touch(h, f, a, r, "R", (-.46 + q * .5, -.30, 1.10), up, (-.10 + q * 1.4, -.15, 1), (-1, .2, -.6), palm=(0, -1, 0))
    else:
        up = ease(n, 26, 42)                                             # hands on his hips, as after a day's work
        for s, k in ((1, "L"), (-1, "R")):
            a = motion.touch(h, f, a, r, k, (s * .150, -.105, .98), up, (-s * .55, -.55, -.35), (s * 1, .55, -.1), palm=(-s * .5, .8, 0))
    return a, r


def smiling(f):
    """Tired; the shouting reaches him; he turns to the children, and back to us with a smile."""
    t = f - C["smile"]
    a, r = STAND.at(dad, 4 + t / 24 * .7, .02)
    a, r = motion.calm(dad, a, 1), Vector((r.x * .3, r.y * .3, r.z))
    down = 1 - ease(t, 8, 20)
    see = ease(t, 10, 22) * (1 - ease(t, 44, 58))
    glad = ease(t, 52, 70)
    breath = .03 * math.sin(t * .2)
    a["chest"] = Zt(.40 * see) @ X(.10 * down + breath - .05 * glad) @ a["chest"]
    a["head"] = Zt(.95 * see + .10 * glad) @ X(.34 * down - .10 * see + .05 * glad + .02 * math.sin(t * .5) * glad) @ Yt(.07 * glad)
    return a, r


for f in frames:
    now = "smile" if f >= C["smile"] else "cheer"
    t = f - C[now]
    for h, right, near, extra, *rest in ROW:
        spot = MID + SIDE * right + Vector((.75, .67, 0)) * near
        if now == "smile" and h is dad:
            a, r = smiling(f)
        elif now == "smile":
            x6.away(h, f)
            continue
        else:
            a, r = one(f, h, right, near, extra, *rest)
        h.pose(f, a, r)
        x6.put(h, f, spot, FACE + extra + (.12 if now == "smile" else 0))
    key(spin, f, rotation_euler=(0, R(11 * f), 0))
    for i, h in enumerate(bus.kids):
        s = f / 24 + i * .37
        lean = .55 + .35 * ease(f, 1 + 4 * i, 14 + 4 * i)
        hop = .05 * abs(math.sin(s * 5.2))
        a = children.cheer(h, s, ("R", "LR", "L", "R", "LR", "L")[i], lean)
        for k in "LR":                                                    # they kneel on the seats, the legs stay inside
            a["thigh." + k] = a["shin." + k] = Vector((0, 1, -.12))
            a["foot." + k] = Vector((0, .6, -.8))
        bus.kid(f, i, i + 1, a, True, (0, -.15 * lean / .9, .16 + hop), -.30 + .20 * math.sin(s * .9))
    if now == "cheer":
        u = f / C["smile"]
        shot(cam, f, EYE + Vector((-.25, -.22, 0)) * u, (-.75, .15, 1.28), 26.5)
    else:
        u = t / (C["stop"] - C["smile"])
        face = MID + SIDE * ROW[0][1]
        shot(cam, f, face + Vector(lerp((.95, 1.95, 1.62), (.72, 1.50, 1.64), ease(u, 0, 1))), face + Vector((-.36, -.2, 1.60)), 36)
    way = (-.62, -.62, -.50) if now == "cheer" else (-.75, -.50, -.50)
    key(sun, f, rotation_euler=Vector(way).to_track_quat("-Z", "Y").to_euler())

for i, h in enumerate(bus.kids):
    for f in range(1, C["stop"], 26):
        h.face.set(f + 5 * i, laugh=(f // 26 + i) % 2)
for f, v in ((1, dict(scared=0, down=.4, tender=0, a=0)), (20, dict(scared=.0, down=.4)), (28, dict(scared=.5, down=0)), (74, dict(scared=.5)), (86, dict(scared=0, tender=0)), (100, dict(tender=.35)), (C["smile"] - 1, dict(tender=.35)),
             (C["smile"], dict(tender=0, scared=0, a=0)), (C["smile"] + 48, dict(tender=0, a=0)), (C["smile"] + 66, dict(tender=1, a=0)), (C["smile"] + 78, dict(tender=1, a=.25)), (C["stop"], dict(tender=1, a=.25))):
    dad.face.set(f, **v)
for f, v in ((1, dict(o=.4, up=0)), (12, dict(o=.4)), (18, dict(o=.8, up=1)), (70, dict(o=.7)), (84, dict(o=0, e=.4)), (C["smile"], dict(e=.4, up=1))):
    wind.face.set(f, **v)
for f, v in ((1, dict(o=.3, up=0)), (18, dict(o=.3)), (26, dict(o=.7, up=1)), (100, dict(o=.7)), (112, dict(o=0, e=.35))):
    knight.face.set(f, **v)
for f, v in ((1, dict(surprised=0, happy=0)), (18, dict(surprised=0)), (26, dict(surprised=1)), (72, dict(surprised=1, happy=0)), (84, dict(surprised=0, happy=1))):
    blob.face.set(f, **v)
for h, f in ((dad, 34), (knight, 44), (blob, 40), (knight, 92), (blob, 104), (dad, 66), (dad, C["smile"] + 16), (dad, C["smile"] + 50)):
    motion.blink(h.face, f)
if frames[0] < C["smile"]:
    primm.coat(knight, frames[0], min(frames[-1], C["smile"] - 1))
sounds = [("board/music/truck_long", 1, .30), ("board/fx/cheer", 1, .38), ("board/fx/cheer", 80, .30), ("board/fx/cheer", 158, .22), ("board/06c_0", 40, 1.0)]
jumps(cam, cam.data, sun, *(h.rig for h in (knight, dad, wind, blob, *bus.kids)))
render(out, C["stop"], sounds, want)
