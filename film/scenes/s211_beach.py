"""Film two, scene 11, the beach (211a): blender -b --python scenes/s211_beach.py -- <out dir> [half] [first-last | frame frame ...]
Night. Robots walk out of the surf, the first with seaweed and a crab. They look along the beach, to us; then all heads turn to the warehouse at once: "Found them." """
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import kit
from heroes import rtv02
from mathutils import Vector
from s07_people import Zt
from s09_common import parse, put, span
from scene import ease, jumps, lerp, render, shot
from sets import harbour
from two_army import Heads, March, without

out, _, half, want = parse(sys.argv)
TURNS, FOUND, NARR, STOP = 46, 56, 92, 129
ASIDE, HOME = -.80, .75                                                    # heads: to us, to the gate
s = kit.stage(night=harbour.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = harbour.build("night")
army, turn = place["army"], place["turn"]
way = Vector((math.sin(turn), -math.cos(turn), 0))
START = place["first"] - way * 2.8                                         # one row behind the first: at second 0 he stands at the water line
EYE = Vector((14.0, -13.9, -.72))


def in_the_way(x, y):
    p = Vector((x, y, 0))
    t = max(0, min(8, (EYE - p).xy.dot(way.xy)))
    return (p - START).xy.length < .3 or (p + way * t - EYE).xy.length < 2.6 or (p - EYE).xy.length < 3


without(army, in_the_way)
robot = rtv02.build()
harbour.dress(robot)
march, heads = March(robot, army.speed), Heads(army, HOME, ASIDE)
rtv02.crisp(robot, place["sun"])
cam = kit.camera(EYE, (8, -13, 0), 21)
cam.data.clip_end = 1500
for f in span(want, STOP - 1):
    sec = .3 + f / 24
    aside = 1 - ease(f, TURNS, TURNS + 6)
    army.at(f, sec, 0, 0, 0, .45)
    heads.at(f, aside)
    a, r, gone = march.at(sec)
    a["head"] = Zt(HOME + (ASIDE - HOME) * aside) @ a["head"]
    spot = START + way * gone
    put(robot, f, a, r, Vector((spot.x, spot.y, harbour.ground(spot.x, spot.y))), turn)
    rtv02.scan(robot, f, glow=1, spot=.8 * math.sin(f * .13) * aside)
    u = f / STOP
    shot(cam, f, EYE + Vector((-.25 * u, 0, .02 * u)), lerp((8, -15.9, -.55), (8, -12.9, -.28), ease(f, TURNS - 6, TURNS + 34)), 21)   # with the heads the camera turns to the gate
jumps(cam, cam.data, robot.rig)
sounds = [("board/music/two_beach", 1, .32), ("board/fx/sea", 1, .55), ("board/fx/wind", 1, .15), *[("fx/heavy", n, .35) for n in (10, 25, 39, 68, 82, 112)], ("fx/beep", TURNS, .5), ("board/fx/tap", TURNS + 5, .4),
          ("board/211a_0", FOUND, 1.0), ("board/211a_1", NARR, 1.0), ("board/fx/army", 100, .2)]
render(out, STOP - 1, sounds, want)
