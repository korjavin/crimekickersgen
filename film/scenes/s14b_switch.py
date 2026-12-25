"""Scene 14g: blender -b --python scenes/s14b_switch.py -- <out dir> [half] [first-last | frame frame ...]
The dark electric room behind the wall: Primm comes out of the wall, blue, and pulls the main switch. All lights go out."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(Path(__file__).resolve().parent)]
import fx, hands, kit, mocap, motion
from heroes import primm
from kit import hexc
from mathutils import Vector
from s12a_extras import R, X, Yt, Zt, look, pick, put, stance, where
from scene import ease, jumps, key, lerp, render, shot
from sets import basement, switchroom

args = sys.argv[sys.argv.index("--") + 1:]
out, want = args[0], [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#1d1b2a", night=basement.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if "half" in args else (1920, 1080)
place = switchroom.build()
STOP, GRAB, PULL, DARK, SAY = 128, 35, 41, 60, 66
frames = pick(want, STOP)
knight = primm.build()
RUN = mocap.Move("16_35")
TURN, SPOT = R(90), Vector((1.72, 1.16, 0))
cam = kit.camera(*switchroom.EYE)
glow = switchroom.light("his glow", (0, 0, 1), (1, 0, 1), 0, 160, (0, 0, 1))
sparks = [fx.Burst((0, 0, 0), "stars", (-.35, -1, .4), count=11, size=.045, speed=2.8, seconds=.6, seed=i) for i in range(5)]
crumbs = fx.Burst((0, 0, 0), "stars", (1, -.4, .2), count=9, size=.035, speed=1.8, seconds=.6, seed=9)
base = RUN.on(knight, .3, .3, .1)[1].y


def lunge(f):
    """One long step to the board, the left hand on the lever, the right arm thrown back."""
    pull = ease(f, PULL, PULL + 7)
    grin = ease(f, DARK + 4, DARK + 16)
    a, r = motion.idle(knight, f, f / 24), Vector((0, -.14 * pull + .10 * grin, -.16 - .07 * pull + .10 * grin + .004 * math.sin(f * .2)))
    a["hips"] = Zt(.25)
    a["spine"], a["chest"] = X(.20 + .10 * pull - .16 * grin), Zt(-.30 - .25 * grin) @ X(.14 + .12 * pull - .14 * grin)
    a = stance(knight, a, r, {"L": (.06, -.42, 0, 0, .2), "R": (-.08, .46, .05, .55, -.3)})
    W = where(SPOT, TURN)
    bar = place["grip"](switchroom.DOWN * pull)
    hands.shape(knight, "L", fist=.9 * ease(f, GRAB - 2, GRAB + 1), open=.6 * (1 - ease(f, GRAB - 2, GRAB + 1)))
    way = (W.inverted().to_3x3() @ Vector((.85, .40, .10 - .45 * pull))).normalized()
    a = motion.touch(knight, f, a, r, "L", W.inverted() @ (bar + Vector((-.012, -.035, .0))) + way * .085, 1, way, (1, .4, -.4), palm=W.inverted().to_3x3() @ Vector((0, .9, -.4)))
    hands.shape(knight, "R", open=.7 * (1 - grin), fist=.9 * grin)
    a = motion.touch(knight, f, a, r, "R", Vector((-.52, .42, 1.25)).lerp(Vector((-.33, -.10, 1.0)), grin), 1, Vector((-.6, .7, .2)).lerp(Vector((.3, -.6, -.4)), grin), (-1, .4, -.2))
    a = look(knight, a, r, W, Vector(lerp(tuple(bar), (1.95, -2.2, 1.55), grin)), 1, 1.35, .15, -.12 * grin)
    return a, r


for f in frames:
    t = min((f - 7) / 24, (GRAB + 2 - 7) / 24)
    a, r = RUN.on(knight, .3 + max(t, 0), .3, .1)
    end = RUN.on(knight, .3 + (GRAB - 4 - 7) / 24, .3, .1)[1].y
    dive = primm.clear(knight, a), Vector((r.x, r.y - end, r.z))
    reach_ = motion.touch(knight, f, dive[0], dive[1], "L", (.18, dive[1].y - .72, 1.42), ease(f, 8, 14), (0, -1, .15), (1, .3, -.4), palm=(0, 0, -1))
    to = ease(f, GRAB - 13, GRAB)
    a, r = motion.mix(knight, (reach_, dive[1]), lunge(f), to)
    knight.pose(f, a, r)
    put(knight, f, SPOT, TURN)
    key(place["handle"], f, rotation_euler=(switchroom.DOWN * ease(f, PULL, PULL + 7), 0, 0))
    for i, b in enumerate(sparks):
        b.at(f, (f - PULL - 4 - 5 * i) / 15, cam, place["grip"](switchroom.DOWN) + Vector((.05 * (i % 3) - .05, .04, .03)))
    crumbs.at(f, (f - 10) / 15, cam, Vector((.02, 1.0, 1.35)))
    for i, o in enumerate(place["rows"]):
        dead = PULL + 7 + (i * 7) % 13
        key(o, f, hide_render=f >= dead or (PULL + 3 <= f and (f + i) % 3 == 0))
    flick = 1 if f < PULL + 6 else 0 if f >= DARK else (.25 if (f // 2) % 2 else .85)
    key(place["lamp"].data, f, energy=switchroom.LAMP * flick), key(place["bulb"], f, hide_render=flick == 0)
    for n in place["needles"]:
        key(n, f, rotation_euler=(0, .8 + .04 * math.sin(f * 1.3) - 2.6 * ease(f, PULL + 5, PULL + 16), 0))
    x = SPOT.x + r.y * -1
    key(glow, f, location=(x + .1, -.35, 1.5), rotation_euler=(Vector((x + .5, 1.9, 1.2)) - Vector((x + .1, -.35, 1.5))).to_track_quat("-Z", "Y").to_euler())
    key(glow.data, f, energy=95 * ease(f, 7, 18))
    key(place["fill"].data, f, energy=60 - 25 * ease(f, DARK - 6, DARK + 2))
    shake = .012 * math.sin(f * 2.5) * math.exp(-max(f - PULL - 6, 0) * .25) * (f >= PULL + 6)
    e = ease(f, GRAB, STOP)
    shot(cam, f, lerp((1.62, -1.55, 1.42 + shake), (2.05, -.42, 1.52 + shake), e), lerp((1.55, 1.5, 1.34), (1.86, 1.4, 1.47), e), 27)
primm.coat(knight, frames[0], frames[-1])
ghost = fx.Phase(knight, wall=((0, 0, 0), (1, 0, 0)))
for f in frames:
    ghost.at(f, 1 - .55 * ease(f, DARK + 2, DARK + 24), near=1)
for f, v in ((1, dict(down=.6, e=0)), (PULL, dict(down=.8, e=.3)), (DARK + 2, dict(down=.6, e=.1)), (DARK + 12, dict(down=0, up=.6, e=.45)), (STOP, dict(up=.6, e=.45))):
    knight.face.set(f, **v)
motion.blink(knight.face, DARK + 6), motion.blink(knight.face, DARK + 42)
jumps(cam, cam.data, knight.rig, glow, place["handle"])
sounds = [("board/music/fight", 1, .30), ("fx/buzz", 1, .30, PULL + 8), ("board/fx/phase", 5, .8), ("board/fx/clang", PULL + 6, .45, PULL + 40), ("board/fx/sparks", PULL + 4, .6), ("board/fx/off", PULL + 9, .9), ("board/14g_0", SAY, 1.1)]
render(out, STOP, sounds, want)
