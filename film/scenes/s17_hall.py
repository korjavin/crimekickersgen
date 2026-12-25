"""17e: blender -b --python scenes/s17_hall.py -- <out dir> [half] [first-last | frame frame ...]
The spark falls into the first robot of an endless dark hall. One stripe lights up, then ten, then thousands: "Found them.\""""
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import kit
from mathutils import Vector
from s09_common import parse, span
from scene import ease, jumps, lerp, render, shot
from sets import rooftop
from spark import Spark

out, _, half, want = parse(sys.argv)
s = kit.stage(bg="#08080c", night=rooftop.DARK)
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = rooftop.endless()
eye, aim, lens = rooftop.SHOTS["17e"]
cam = kit.camera(eye, aim, lens)
cam.data.clip_end = 700
STOP, HIT, SAY = 156, 22, 104
line = Spark(kit.smooth([(2.9, -1.2, 3.7), (1.5, -.6, 3.05), (.4, -.15, 2.7), (0, 0, 2.12)], 50), .011)
rooftop.wake(place["rows"][0], HIT)
rooftop.wake(place["rows"][1] + place["rows"][2], HIT + 26)
for j, row in enumerate(place["rows"][3:]):
    rooftop.wake(row, HIT + 40 + round(38 * (j / 97) ** .6), jump=False)
for f in span(want, STOP):
    d = (f - 2) / (HIT - 2)
    line.at(f, min(max(d, 0), 1), cam, tail=min(max(0, (f - HIT + 6) / 12), .999), head=1 if f <= HIT else 0)
    v = ease(f, HIT + 20, STOP)
    shot(cam, f, lerp((0, -4.1, 2.25), eye, v), lerp((0, 0, 1.80), aim, v), lens)
jumps(cam, cam.data, *line.head, *(l.data for l in line.lines))
render(out, STOP, [("board/music/hook", 1, .30), ("board/fx/spark", 1, .6), ("board/fx/lock", HIT, .8), ("board/fx/lock", HIT + 26, .8), ("board/fx/lock", HIT + 40, .6), ("board/17e_0", SAY, 1.0), ("board/fx/army", SAY + 24, .7)], want)
