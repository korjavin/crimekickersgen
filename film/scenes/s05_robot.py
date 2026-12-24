"""Scene 5, the end: blender -b --python scenes/s05_robot.py -- <out dir> [half] [first-last | frame frame ...]
The same corner a moment later, same camera: they have gone, the robot stands where Marcel stood, finds nobody and walks on after them."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import fx, kit, mocap
from heroes import rtv02
from mathutils import Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import lab, street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#101018", night=street.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
street.build("night")
robot = rtv02.build()
WALK = mocap.Move("104_19")
GAIT = rtv02.Gait(robot, WALK)
cam = kit.camera((-7.25, -6.75, 1.52), (-7, 0, 1.4))
lab.light("glow", (-6.2, -8.2, 2.9), (-7.4, -4.4, 1.3), 620, 60)
flakes = fx.Snow((-6.5, 2, 3), (9, 14, 6), 260, .018)
STOP, FROM, RATE = 96, 1.7, .62
end = GAIT.at(FROM + STOP / 24 * RATE)[1].y
Zt = lambda a: Quaternion((0, 0, 1), a)
for f in range(1, STOP + 1):
    a, r = GAIT.at(FROM + f / 24 * RATE)
    a["head"] = Zt(.55 * math.sin(f * .07 + .4)) @ a["head"] if isinstance(a.get("head"), Quaternion) else Zt(.55 * math.sin(f * .07 + .4))
    robot.pose(f, a, r)
    key(robot.rig, f, location=(-7.25, -3.9 - end, street.PAVE), rotation_euler=(0, 0, .10))
    shot(cam, f, lerp((-7.25, -6.9, 1.35), (-7.18, -6.8, 1.35), f / STOP), (-6.95, -3.6, 1.55), 33)
    rtv02.scan(robot, f, glow=1, spot=.8 * math.sin(f * .16))
    flakes.at(f)
sounds = [("board/music/lonely", 1, .30), ("fx/beep", 60, .3)]
steps(sounds, WALK, 1, STOP, FROM, RATE, "fx/heavy", 1.5)
jumps(cam, cam.data, robot.rig)
render(out, STOP, sounds, want)
