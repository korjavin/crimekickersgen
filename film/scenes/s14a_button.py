"""Scene 14a: blender -b --python scenes/s14a_button.py -- <out dir> [half] [first-last | frame frame ...]
The box is shut. The lid lifts a little, a long arm creeps out, feels for the button and hits ALL."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from s12a_extras import R, STAGE, Vector, between, look, pick, put, stance, where
from s14a_army import BOX, DESK, begin
import hands, kit, motion
from heroes import boss, rtv02
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv, ())
STOP = 92
frames = pick(want, STOP)
chief, robot = boss.build(), rtv02.build()
kit.box("dark", (.83, 1.87), (5.68, 6.32), (STAGE + .30, STAGE + .47), kit.flat("dark", kit.hexc("#2b1c1c")), 0)      # the box is full of dark
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
ARM = ("arm.L", "fore.L", "hand.L")                                      # with fingers: everything that ends in .L and hangs on the arm
mine = {b.name for b in chief.rig.data.bones if b.name in ARM or any(p.name in ARM for p in b.parent_recursive)}
for o in list(chief.rig.children_recursive):                              # only the arm comes out: the rest of him is masked away
    if o.type != "MESH" or o.parent_type == "BONE":
        o.hide_render = o.type == "MESH" and o.parent_bone not in mine
        continue
    keep = [v.index for v in o.data.vertices if v.groups and o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name in mine]
    if not keep:
        o.hide_render = True
        continue
    o.vertex_groups.new(name="only arm").add(keep, 1, "REPLACE")
    m = o.modifiers.new("only arm", "MASK")
    m.vertex_group = "only arm"

PEEP, OUT, FEEL, HIT = 10, 18, 40, 66
TOP = DESK + Vector((-.01, -.01, .34 + .118))
TURN = R(24)
SHOULDER = BOX + Vector((.33, -.14, .50))
s0 = Vector(chief.joints["arm.L"][0])
SPOT = SHOULDER - where((0, 0, 0), TURN) @ s0                             # the rig is put so that its left shoulder is in the box

for f in frames:
    a = motion.idle(chief, f, f / 24)
    spot = SPOT - Vector((.24, 0, .28)) * (1 - ease(f, OUT - 2, OUT + 12))      # from the bottom of the box, so that nothing sticks through lid or wall
    W = where(spot, TURN)
    press = .030 * ease(f, HIT - 1, HIT) * (1 - .4 * ease(f, HIT + 5, HIT + 9))
    grope = Vector((.05 * math.sin(f * .32), .05 * math.cos(f * .41), .03 * abs(math.sin(f * .5)))) * (ease(f, OUT + 8, FEEL) * (1 - ease(f, HIT - 16, HIT - 9)))
    inside = SHOULDER + Vector((.05, .10, -.10))
    goal = between(f, [(1, inside), (OUT - 4, BOX + Vector((.46, -.42, .72))), (OUT + 8, DESK + Vector((-.26, .02, .62))), (FEEL + 2, DESK + Vector((.10, -.10, .60)))], 12) + grope
    goal = goal.lerp(TOP + Vector((.0, .06, .42)), ease(f, HIT - 15, HIT - 6)).lerp(TOP + Vector((0, 0, .004 - press)), ease(f, HIT - 4, HIT))
    flat = ease(f, HIT - 15, HIT - 6)
    way = Vector((.35, -.75, -.25)).lerp(Vector((.25, -1, .22)), flat).lerp(Vector((.20, -1, -.10)), ease(f, HIT - 4, HIT))
    hands.shape(chief, "L", open=.35 + .65 * flat)
    a = motion.touch(chief, f, a, Vector(), "L", W.inverted() @ (goal + (W.to_3x3() @ way.normalized()) * .06 * flat), 1, way, (.6, 0, .6), palm=(0, 0, -1))
    chief.pose(f, a, Vector())
    put(chief, f, spot if f >= OUT else (0, 0, -60), TURN)
    lift = R(23) * ease(f, OUT - 8, OUT + 4) + R(2.5) * math.sin(f * .7) * ease(f, OUT, OUT + 6) * (1 - ease(f, HIT, HIT + 12)) + R(3) * math.exp(-(f - PEEP) ** 2 / 6)
    key(place["lid"], f, rotation_euler=(-lift, 0, 0))
    key(place["button"]["cap"], f, location=(0, 0, -press))
    # the robot has finished his work; then he hears something
    b, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    b = stance(robot, b, r, {"L": (0, 0, 0), "R": (0, 0, 0)})
    b = look(robot, b, r, where((1.35, 7.02, STAGE), 0), between(f, [(1, (0, -3, 1.6)), (FEEL - 4, DESK + Vector((0, 0, .6)))], 14), 1, 1.0, 0)
    robot.pose(f, b, r)
    put(robot, f, (1.35, 7.02, STAGE), 0)
    knock = .02 * math.sin(f * 2.6) * math.exp(-(f - HIT) * .3) * (f >= HIT)
    e = ease(f, 6, HIT - 6)
    shot(cam, f, lerp((3.05, 4.10, 1.86), (3.0, 4.25, 1.80), e), lerp((1.55, 5.85, 1.12), (1.80, 5.45, 1.16 + knock), e), 38)
    key(sun, f, rotation_euler=Vector((-.42, .72, -.75)).to_track_quat("-Z", "Y").to_euler())
for f, g, x in ((1, .6, 0), (FEEL, .6, 0), (FEEL + 8, .8, .6)):
    rtv02.scan(robot, f, glow=g, spot=x)
jumps(cam, cam.data, sun, chief.rig)
render(out, STOP, [("board/music/fight", 1, .30), ("fx/hall", 1, .4), ("fx/creak", OUT - 8, .7), ("board/fx/tap", FEEL - 4, .4), ("board/fx/tap", FEEL + 5, .4), ("board/fx/button", HIT - 1, 1.0), ("fx/buzz", HIT + 8, .5)], want)
