"""Scene 8, outside (08a): blender -b --python scenes/s08_street.py -- <out dir> [half] [first-last | frame frame ...]
Primm steps out of the brick wall and is free. Behind him something breaks. He looks back over his shoulder, and goes back in."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, mocap, motion
from heroes import primm
from mathutils import Vector
from s07_people import X, Zt, look, moods, where
from scene import ease, jumps, key, lerp, render, shot, steps
from sets import home, street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
lamp, sky, dark = street.LOOK["night"]
street.LOOK["night"] = (lamp, tuple(c * k for c, k in zip(sky, (.62, .62, .70, 1, 1, 1))), dark)      # as in 04h: his blue must be the brightest thing
s = kit.stage(night=street.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = street.build("night")
C = dict(out=1, stop=150)
frames = range(1, C["stop"] + 1)                                          # always all: the coat swings
Y, WALL, G = -20.0, -9.05, street.PAVE
BRICK, JOINT = kit.toon("s08.brick", kit.hexc("#a34f3c"), kit.hexc("#6c3230")), kit.flat("s08.joint", kit.hexc("#4a2426"))
kit.box("s08.wall", (WALL - .34, WALL), (Y - 3.6, Y + 4.4), (0, 4.6), BRICK)
face = WALL + .003
home.patches("s08.joints", home.facing([[(face, Y - 3.6, z), (face, Y + 4.4, z), (face, Y + 4.4, z + .012), (face, Y - 3.6, z + .012)] for z in (G + .15 * i for i in range(1, 30))]
             + [[(face, y, z), (face, y + .012, z), (face, y + .012, z + .15), (face, y, z + .15)] for i in range(29) for z in [G + .15 * i] for y in (Y - 3.5 + .36 * j + .18 * (i % 2) for j in range(22))], (1, 0, 0)), JOINT)
SNOW = kit.toon("s08.snow", kit.hexc(street.SNOW), kit.hexc(street.SNOW_D))
kit.blob("s08.drift", [kit.ball((WALL + .02 + .05 * math.sin(i * 1.7), Y - 3.5 + .30 * i, G), (.16 + .05 * math.sin(i * 2.3), .24, .07 + .03 * math.sin(i))) for i in range(27) if not 10 <= i <= 13], SNOW, .03, 2)
p = primm.build()
moods(p.face)
glow = bpy.data.objects.new("s08.lamp", bpy.data.lights.new("s08.lamp", "POINT"))      # one lamp for him alone: when the blue is gone we must see his face
glow.data.color, glow.location = (1, 0, 0), (WALL + 2.6, Y - 3.2, 2.7)
bpy.context.collection.objects.link(glow)
only = glow.light_linking.receiver_collection = bpy.data.collections.new("s08.him")
for o in p.rig.children_recursive:
    only.objects.link(o)
WALK = mocap.Move("104_19")
bpy.context.view_layer.update()
for o in place["lights"]:                                                 # the lamps next to him are out: he is what shines
    o.hide_render = abs(o.matrix_world.translation.y - Y) < 9
cam = kit.camera((0, -5, 1.5), (0, 0, 1))
GO, BACK = 46, 124                                                         # stops; is on his way back in
T0 = 1.0
r0 = WALK.on(p, T0, T0, .1)[1].y
far = lambda f: (r0 - WALK.on(p, T0 + (f - 1) / 24 * 1.05, T0, .1)[1].y)
LEN = far(GO)
for f in frames:
    turn = math.pi / 2                                                      # out of the wall: his -Y is +X of the street
    look_ = ease(f, 74, 88)                                                 # the noise: he looks over his shoulder
    if f < BACK:
        a, r = WALK.on(p, T0 + (min(f, GO + 6) - 1) / 24 * 1.05, T0, .1)
        a = primm.clear(p, a)
        b = motion.idle(p, f, f / 24)
        b["foot.L"], b["foot.R"] = (.2, -1, -.12), (-.2, -1, -.12)
        glad = ease(f, GO + 4, GO + 18) * (1 - ease(f, 68, 76))
        b["spine"], b["chest"] = X(-.04 * glad), X(-.08 * glad + .02 * math.sin(f * .13))
        b["head"] = X(-.16 * glad)
        b = primm.clear(p, b)
        stop = ease(f, GO - 8, GO + 6)
        a, r = motion.mix(p, (a, Vector((r.x, 0, r.z))), (b, Vector()), stop)
        x = WALL - .05 + min(far(min(f, GO + 2)), LEN)
        W = where((x, Y, G), turn)
        if look_:
            a = look(p, a, r, W, (WALL, Y - .9, G + 1.5), much=look_, most=1.35, chest=.55)
    else:                                                                   # decided: turns on his heel, runs
        t = f - BACK
        k = ease(t, 0, 12)
        a, r = mocap.Move("16_35").on(p, .3 + max(t - 4, 0) / 24, .3, .1)
        q = mocap.Move("16_35").on(p, .3, .3, .1)[1].y
        gone = q - r.y
        b = motion.idle(p, f, f / 24)
        b = primm.clear(p, b)
        b["head"] = Zt(-1.1 * (1 - k))
        a, r = motion.mix(p, (b, Vector()), (primm.clear(p, a), Vector((0, 0, r.z))), k)
        x = WALL - .05 + LEN - gone
        turn = math.pi / 2 - math.pi * ease(t, 0, 12)                      # over his right shoulder, towards us
        W = where((x, Y, G), turn)
    hands.shape(p, "L"), hands.shape(p, "R", fist=ease(f, 100, 112))
    p.pose(f, a, r)
    key(p.rig, f, location=W.translation, rotation_euler=(0, 0, turn))
    u = ease(f, 1, 100)
    shot(cam, f, lerp((-6.1, Y - 3.9, 1.40), (-6.35, Y - 3.0, 1.55), u), lerp((-7.65, Y, 1.05), (-7.5, Y, 1.36), u), 32)
primm.coat(p, 1, C["stop"])
ghost = fx.Phase(p, wall=((WALL + .004, 0, 0), (1, 0, 0)))
for f in frames:
    key(glow.data, f, energy=170 * ease(f, 28, 50) * (1 - ease(f, 120, 132)))
    ghost.at(f, max(1 - ease(f, 26, 52), ease(f, 122, 134)), near=1 if f < 60 or f > 120 else 0)
for f, v in ((1, dict(smile=0, sad=0)), (GO, dict(smile=0)), (GO + 14, dict(smile=1)), (70, dict(smile=1, sad=0)), (80, dict(smile=0, sad=.4)), (C["stop"], dict(sad=.4))):
    p.face.set(f, **v)
for f in (40, 66, 98):
    motion.blink(p.face, f)
sounds = [("board/music/betrayal", 1, .34), ("board/fx/wind", 1, .15), ("board/fx/phase", 1, 1.0), ("board/08a_0", 18, 1.0), ("board/fx/crash", 74, .22), ("board/fx/phase", 128, 1.0)]
steps(sounds, WALK, 8, GO, T0, 1.05, "fx/step", .5)
jumps(cam, cam.data, p.rig)
render(out, C["stop"], sounds, want)
