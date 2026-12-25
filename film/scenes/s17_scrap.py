"""17c: blender -b --python scenes/s17_scrap.py -- <out dir> [half] [first-last | frame frame ...]
Scrapyard on a winter night: the stripe of the dead robot flickers a last time, and its spark flies away."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import fx, kit
from mathutils import Vector
from s09_common import parse, span
from scene import ease, jumps, key, lerp, render, shot
from sets import scrapyard
from spark import Spark

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#111736", night=scrapyard.NIGHT)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = scrapyard.build()
cam = kit.camera((0, -3, .9), (0, 0, 1), 30)
cam.data.clip_end = 400
STOP, LAST, FLY = 124, 30, 54                                              # it flickers from LAST on, the spark leaves at FLY
lamp, p = place["head"]["lamp"], scrapyard.SPARK
path = [Vector(q) for q in kit.smooth([tuple(p), (-.08, .3, 1.75), (-.25, 1, 2.35), (-.8, 3, 3.5), (-2.3, 8, 6.2), (-6, 20, 12.4), (-13, 42, 24)], 110)]
line = Spark(path, .0075)
flakes = fx.Snow((0, 5, 0), (18, 18, 8), 900, .018, wind=(.30, 0), seed=2)
for f in span(want, STOP):
    beat = (.55, .1, 0, .8, .25, 0, 0, 1, .5, .15)[max(f - LAST, 0) // 2 % 10]
    glow = .55 + .1 * math.sin(f * .3) if f < LAST else beat if f < FLY - 6 else ease(f, FLY - 6, FLY - 2) * (1 - ease(f, FLY, FLY + 7))
    lamp["glow"] = glow
    lamp.keyframe_insert('["glow"]', frame=f)
    done = ease(f, FLY, STOP + 10) ** 1.3
    line.at(f, done, cam, tail=min(max(0, done - .45) * 1.7, .999), head=ease(f, FLY - 5, FLY + 2) * max(1, (line.point(done) - cam.location).length / 5))
    for o in line.lines + line.head:
        key(o, f, hide_render=f < FLY - 5)
    key(place["grab"], f, rotation_euler=(.03 * math.sin(f * .06), .07 * math.sin(f * .05), 0))
    flakes.at(f, 1)
    up = ease(f, FLY + 6, STOP)
    shot(cam, f, lerp((-.42, -2.35, .98), (-.30, -2.0, 1.0), ease(f, 1, FLY)), lerp((-.18, 0, 1.22), (-.18, 0, 1.52), up), 27)
jumps(cam, cam.data, lamp, *line.head, *(l.data for l in line.lines))
render(out, STOP, [("board/music/hook", 1, .30), ("board/fx/wind", 1, .4), ("board/fx/wind", 80, .3), ("board/fx/sparks", LAST, .22), ("board/fx/spark", FLY, .9)], want)
