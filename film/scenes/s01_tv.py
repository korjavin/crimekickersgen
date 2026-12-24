"""Scene 1, the television (01a, 01b): blender -b --python scenes/s01_tv.py -- <out dir> <advert frames dir> [half] [frame frame ...]
Shows the frames of s01_advert.py on the set in the kitchen: first the cook, then, after a jump in the picture, the robot."""
import math, random, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import bpy
import kit
from mathutils import Vector
from scene import ease, key, lerp, render, shot
from sets import home

args = sys.argv[sys.argv.index("--") + 1:]
out, advert, half, want = args[0], Path(args[1]).resolve(), "half" in args, [a for a in args[2:] if a != "half"]
s = kit.stage(bg="#dba876")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
COOK, ROBOT = 60, 98
STOP = COOK + ROBOT
place = home.build(tv=(advert / "cook_0001.png", advert / "robot_0001.png"))
kit.sun(home.SUN, 3)
cam = kit.camera((0, 0, 1), (1, 0, 1), 40)
bpy.context.view_layer.update()
tv = place["tv"]
for screen, (first, long) in zip(place["screens"], ((1, COOK), (COOK + 1, ROBOT))):      # each picture becomes a film
    tex = next(n for n in screen.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
    tex.image.source = "SEQUENCE"
    u = tex.image_user
    u.frame_start, u.frame_duration, u.frame_offset, u.use_auto_refresh = first, long, 0, True
W = tv.matrix_world
spot = lambda x, y, z: W @ Vector((x, y, z))
bars = [kit.mesh("snowline", ([(-.335, -.2005, z), (.155, -.2005, z), (.155, -.2005, z + h), (-.335, -.2005, z + h)], [(0, 1, 2, 3)]), kit.flat("snowline", c, glow=True), False)
        for z, h, c in ((.14, .05, (1, 1, 1)), (.27, .02, (.1, .1, .12)), (.33, .06, (.9, .92, 1)), (.45, .03, (.1, .1, .12)))]
for b in bars:
    b.parent, b.visible_shadow = tv, False
rnd = random.Random(2)
for f in (map(int, want) if want else range(1, STOP + 1)):
    robot = f > COOK
    jump = COOK - 3 < f <= COOK + 4                                                     # the picture tears for a moment
    for screen, on in zip(place["screens"], (not robot, robot)):
        key(screen, f, hide_render=not on)
    for b in bars:
        key(b, f, hide_render=not jump or rnd.random() < .35, location=(0, 0, rnd.uniform(-.02, .05)))
    v = ease(f, 1, STOP)
    shot(cam, f, spot(*lerp((-.10, -1.30, .36), (-.08, -1.02, .34), v)), spot(*lerp((-.02, 0, .315), (-.045, 0, .315), v)), 42)
render(out, STOP, [("board/01a_0", 6, 1.0), ("fx/blip", COOK - 2, .5), ("board/01b_0", COOK + 6, 1.0)], want)
