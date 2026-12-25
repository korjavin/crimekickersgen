"""Film two, scene 15, last shot (215a): blender -b --python scenes/s215_last.py -- <out dir> [half] [first-last | frame frame ...]
The endless hall of film one, empty: rows of prints of steel feet in the dust, one robot left, its stripe burns. Slow push in; somebody whistles."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import kit
from kit import hexc
from s09_common import parse, span
from scene import ease, lerp, render, shot
from sets import rooftop

out, _, half, want = parse(sys.argv)
STOP, ROW = 217, 7
s = kit.stage(bg="#08080c", night=tuple(tuple(c * .55 for c in t) for t in rooftop.DARK))
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = rooftop.endless(rows=60)                                           # shortcut: builds the whole army and drops it, endless() has no switch
rows = place["rows"]
last = min(rows[ROW], key=lambda o: abs(o.location.x))
spots = [(o.location.x, o.location.y) for row in rows[:12] for o in row] + [(x * 2.0, j * 3.0) for j in range(12, 60) for x in range(-40, 41)]
for o in [o for row in rows for o in row if o is not last]:
    bpy.data.objects.remove(o)
sole = lambda x, y, r, w: [(x + w * math.cos(t), y + r * math.sin(t), .006) for t in (math.tau * i / 12 for i in range(12))]
rooftop.patches("prints", [p for x, y in spots for sd in (-1, 1) for p in (sole(x + sd * .21, y - .11, .19, .135), sole(x + sd * .21, y + .17, .11, .105))], kit.flat("print", hexc("#23232b")))
rooftop.wake([last], -5)
cam = kit.camera((0, -7, 2.6), (0, 15, 1), 38)
cam.data.clip_end = 700
for f in span(want, STOP):
    u = (f - 1) / STOP
    shot(cam, f, lerp((.9, -6.0, 3.0), (.35, 6.5, 2.2), u), lerp((0, 21, .9), (0, 21, 1.25), u), 38)
render(out, STOP - 1, [("fx/hall", 1, .22), ("board/215a_0", 16, 1.0), ("board/fx/tune_ninth", 62, .5)], want)
