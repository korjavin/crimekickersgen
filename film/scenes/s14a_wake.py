"""Scene 14b: blender -b --python scenes/s14a_wake.py -- <out dir> [half] [first-last | frame frame ...]
The wall behind the stage slides open: a hundred robots under tablecloths. The cloths fall, the amber stripes light up, the audience jumps up."""
import math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from s12a_extras import R, SEAT, STAGE, Quaternion, Vector, X, Yt, Zt, between, facing, look, pick, put, sit, stance, where
from s14a_army import FIRST, Army, Back, begin
import hands, kit, motion
from heroes import daughter, rtv02
from scene import ease, jumps, key, lerp, render, shot

out, want, place = begin(sys.argv, ("lady", "suit", "jumper", "grey", "beige", "purple"))
STOP, OPEN, WAKE, STEP = 132, 6, 34, 96
frames = pick(want, STOP)
back, army, people = Back(), Army(6), place["people"]
girl, robot = daughter.build(), rtv02.build()
for r, _ in back.pairs:                                                   # the front row moves, so the army stands under its cloths
    r.hide_render = True
cam, sun = kit.camera((0, -5, 1.5), (0, 0, 1.4)), kit.sun((-.42, .72, -.75), 3)
rtv02.crisp(robot, sun)
back.wake(WAKE)
crowd = [(o, o.location.copy(), o.rotation_euler.z) for o in bpy.data.objects if o.instance_type == "COLLECTION"]
for o, at, _ in crowd:
    o.hide_render = at.y < -2.8                                            # the camera stands there
for f in frames:
    back.slide(f, ease(f, OPEN, OPEN + 34))
    for i, (r, _) in enumerate(back.pairs):
        start = Vector(r.location)
        t = (f - STEP - 3 * abs(i - 2)) / 24 if abs(r.location.x) < 3.5 else 0      # the outer ones stand behind the wall
        on = WAKE + 10 + abs(2 * i - 5)
        def much(a, r, f=f, i=i):
            up = ease(f, on, on + 6)                                      # the head comes up when the stripe lights
            a["head"] = X(.38 * (1 - up) - .05 * up)
            return a
        a, r = much(dict(army.master.hang), None), Vector()
        army.pose(i, f, a, r, start, 0) if t <= 0 else army.walk(i, f, start, 0, t, much)
        army.men[i]["head"]["glow"] = 1.0 if f >= on + 2 else 0.0
        army.men[i]["head"].keyframe_insert('["glow"]', frame=f)
    for i, (name, h) in enumerate(people.items()):
        x, y = SEAT[name]
        t0 = WAKE + 22 + 4 * (i * 3 % 5)
        a, r = sit(h, f, i * 1.7)
        up = ease(f, t0, t0 + 9)
        if up:
            hop = .10 * math.sin(math.pi * ease(f, t0 + 3, t0 + 14))
            r = r * (1 - up) + Vector((0, -.34 * up, hop))
            a = stance(h, a, r, {k: (0, -.42 + .16 * up * (k == "L"), hop) for k in "LR"})
            for s, k in ((1, "L"), (-1, "R")):
                hands.shape(h, k, open=up)
                a = motion.touch(h, f, a, r, k, (s * (.36 + .03 * math.sin(f * .9 + i)), r.y - .20, 1.55 + .06 * math.sin(f * .8 + s + i)), up, (s * .25, -.1, 1), (s, .1, -.7), palm=(0, -1, 0))
            a["chest"] = X(-.14 * up) @ a["chest"]
        a = look(h, a, r, where((x, y, 0), facing(x, y)), (.3 * i, 9, 1.7), 1, 1.1, .25)
        h.pose(f, a, r)
        put(h, f, (x, y, 0), facing(x, y))
    a = motion.idle(girl, f, f / 24)
    shy = ease(f, WAKE + 20, WAKE + 32)
    step = lambda k: .07 * math.sin(math.pi * ease(f, WAKE + (20 if k == "L" else 27), WAKE + (28 if k == "L" else 36)))
    r = Vector((0, .26 * shy, -.01))
    a = stance(girl, a, r, {"L": (0, .26 * ease(f, WAKE + 20, WAKE + 28), step("L")), "R": (0, .26 * ease(f, WAKE + 27, WAKE + 36), step("R"))})
    for s, k in ((1, "L"), (-1, "R")):
        a = motion.touch(girl, f, a, r, k, (s * .06, r.y - .15, .90), shy, (-s * .4, -.1, 1), (s, .1, -.8), palm=(0, 1, 0))
    a = look(girl, a, r, where((-.62, 1.60, 0), R(178)), (.3, 9, 1.8), 1, 1, .2)
    girl.pose(f, a, r)
    put(girl, f, (-.62, 1.60, 0), R(178))
    b, r = dict(robot.hang), Vector((0, 0, .006 * math.sin(f * .12)))
    b = look(robot, b, r, where((1.35, 7.02, STAGE), 0), between(f, [(1, (1.7, 5.3, 1.2)), (OPEN + 16, (-6, 8.4, 2.0)), (WAKE + 40, (0, -3, 1.6))], 16), 1, 1.35, 0)
    robot.pose(f, b, r)
    put(robot, f, (1.35, 7.02, STAGE), 0)
    for i, (o, at, z) in enumerate(crowd):                                # those far off start in their chairs
        t = f - WAKE - 24 - i % 7
        w = ease(t, 0, 4)
        key(o, f, location=at + Vector((0, 0, .09 * abs(math.sin(t * .55 + i)) * math.exp(-t * .02) if t > 0 else 0)), rotation_euler=(-.09 * w, .05 * math.sin(f * .7 + i) * w, z))
    rumble = .012 * math.sin(f * 2.1) * (OPEN < f < OPEN + 36)
    e = ease(f, 1, STOP - 20)
    shot(cam, f, lerp((-.15, -4.9, 2.10), (.05, -3.9, 2.02), e), lerp((0, 6.5, 1.22 + rumble), (0, 7.5, 1.36), e), 30)
    key(sun, f, rotation_euler=Vector((-.42, .72, -.75)).to_track_quat("-Z", "Y").to_euler())
for f, v in ((1, dict(amazed=.6)), (WAKE + 20, dict(amazed=1))):
    girl.face.set(f, **v)
rtv02.scan(robot, 1, glow=1)
jumps(cam, cam.data, sun)
render(out, STOP, [("board/music/fight", 1, .30), ("board/fx/grind", OPEN, .7, OPEN + 40), ("board/fx/army", WAKE + 6, .65), ("board/fx/panic", WAKE + 26, .35, STOP), *[("fx/heavy", STEP + 6 + 14 * i, .45) for i in range(3)]], want)
