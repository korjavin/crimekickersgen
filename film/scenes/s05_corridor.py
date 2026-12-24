"""Scene 5, the dark cellar (05e): blender -b --python scenes/s05_corridor.py -- <out dir> [half] [first-last | frame frame ...]
Only the blind man sees here. Windman leads with his fan, a hand on every shoulder; Pho-boman is warm again and glows like a lantern."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import fx, hands, kit, mocap, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import coldstore

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#030408", night=coldstore.DARK)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = coldstore.corridor()
knight, blob, dad, wind = primm.build(), phoboman.build(), tiebi.build(), windman.build()
things.wear(dad, things.badge(), .085, 1.36)
spin = windman.hold(wind)
cam = kit.camera((.5, -4, 1.2), (0, 1, 1.3))
WALK = mocap.Move("02_01")
A, B = CYCLE = WALK.cycle()
WALK.cycle = lambda start=0.0: CYCLE                                     # found once is enough
gone = lambda h, t: WALK.on(h, A, 0)[1].y - WALK.on(h, A + t, 0)[1].y


def when(h, way):
    """Seconds after which this hero has walked `way` metres: short legs step faster, so the row neither spreads nor slides."""
    lo, hi = 0.0, 9.0
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gone(h, mid) < way else (lo, mid)
    return lo


STOP, RATE = 126, .66
first, last = map(int, want[0].split("-")) if want and "-" in want[0] else (1, STOP)
frames = sorted(map(int, want)) if want and "-" not in want[0] else range(max(1, first - 12), last + 1)
Zt = lambda a: Quaternion((0, 0, 1), a)
X = lambda a: Quaternion((1, 0, 0), a)
TURN = math.radians(40)                                                  # they come slantwise towards us, Windman first
AHEAD = Vector((math.sin(TURN), -math.cos(TURN), 0))
HEAD = Vector((-.10, 1.55, 0))                                           # where Windman starts
ROW = ((wind, 0, 0.0), (dad, .74, .22), (knight, 1.45, .06), (blob, 1.88, .14))          # metres behind him, metres out of step
at = lambda spot: Matrix.Translation(spot) @ Matrix.Rotation(TURN, 4, "Z")
steam = fx.Steam(.18, .6, life=20, count=9, seed=3, name="soup steam")
trail = fx.Wind(fx.storm((0, 0, 0), (2.4, -2.6, -.1), .8, 9, 5), .010, .50, .55)
last_shoulder = None
for f in frames:
    for h, back, off in ROW:
        spot = HEAD - AHEAD * back + (Vector((AHEAD.y, -AHEAD.x, 0)) * .38 if h is blob else Vector())       # he walks a little to the side, or his helmet would be in the coat
        far = gone(wind, .2 + f / 24 * RATE)
        a, r = WALK.on(h, A + when(h, far + off), 0, .14)
        r = Vector((r.x - WALK.on(h, A)[1].x, -far, r.z))
        W = at(spot)
        if h is wind:
            a = windman.carry(h, a)
            a["head"] = Zt(.10 * math.sin(f * .09)) @ a["head"]
        else:
            if h is knight:
                a = primm.clear(h, a)
            a["head"] = Zt({dad: .34, knight: -.05, blob: .1}[h] * math.sin(f * .06 + back)) @ a["head"]
            side = "L" if h is blob else "R"
            hands.shape(h, side, open=.6, hold=.4)
            goal = W.inverted() @ last_shoulder
            top = {dad: (.0, .02, .035), knight: (.0, .02, .03), blob: (.0, .0, .0)}[h]
            a = motion.touch(h, f, a, r, side, goal + Vector(top), 1, (.15, -.9, -.12 if h is not blob else .5), (.8 if h is blob else -.8, .2, -.9), palm=(0, 0, -1) if h is not blob else (-.6, -.6, 0))
        M = h.pose(f, a, r)
        key(h.rig, f, location=spot, rotation_euler=(0, 0, TURN))
        last_shoulder = W @ M["arm.R"].to_translation()
        if h is knight:                                                  # Pho-boman is too short for a shoulder: he holds on to the coat
            last_shoulder = W @ (M["hips"] @ h.rest["hips"].inverted()) @ Vector((-.23, .16, .86))
        if h is wind:
            nose = W @ M["hand.R"] @ Vector((0, .1, 0))
            lead = W @ Vector((r.x, r.y, 0))
        if h is blob:
            top = W @ (M["head"] @ h.rest["head"].inverted()) @ Vector((0, 0, 1.40))
            key(place["lantern"], f, location=top + Vector((.30, -.50, -.10)))
            steam.at(f, .6, top)
    spin.rotation_euler.y = math.radians(23 * f)
    spin.keyframe_insert("rotation_euler", frame=f)
    key(trail.root, f, location=nose + Vector((0, 0, .22)))
    trail.at(f, 1)
    wl = lead + Vector((1.2, -2.6, 2.3))
    key(place["wind"], f, location=wl, rotation_euler=(lead + Vector((-.5, .8, 1.1)) - wl).to_track_quat("-Z", "Y").to_euler())
    u = f / STOP
    go = AHEAD * far
    shot(cam, f, Vector((-1.75, -2.0, 1.25)) + go * .92, Vector((-.72, 2.4, 1.08)) + go, 28)
primm.coat(knight, frames[0], frames[-1])
blob.face.set(1, happy=1)
for f in (30, 88):
    motion.blink(dad.face, f)
dad.face.set(1, scared=.35)
dad.face.set(70, scared=.35, tender=0)
dad.face.set(90, scared=0, tender=.6)
wind.face.set(1, a=.2, e=.35, up=.6)
sounds = [("board/music/team", 1, .30), ("board/fx/wind", 1, .6), ("board/fx/wind", 80, .45), ("board/05e_0", 20, 1.0)]
half_cycle = (B - A) / 2 / RATE * 24
sounds += [("fx/step", round(3 + n * half_cycle + late), .5) for n in range(int(STOP / half_cycle)) for late in (0, 5)]
jumps(cam, cam.data, spin, place["lantern"], place["wind"], trail.root, *(h.rig for h, _, _ in ROW))
render(out, STOP, sounds, want)
