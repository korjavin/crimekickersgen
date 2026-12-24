"""Scene 3, Pho-boman (03f, 03g): blender -b --python scenes/s03_phoboman.py -- <out dir> [half] [first-last | frame frame ...]
He melts the snow he walks on; ice cream freezes him; the sun comes round and thaws him."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, mocap, motion
import s03_extras as extras
from heroes import phoboman
from kit import hexc
from mathutils import Matrix, Quaternion, Vector
from scene import ease, jumps, key, lerp, render, shot
from sets import street

args = sys.argv[sys.argv.index("--") + 1:]
out, half, want = args[0], "half" in args, [a for a in args[1:] if a != "half"]
s = kit.stage(bg="#9fc4ea")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
place = street.build("day")
h, walkers, dog = phoboman.build(), [extras.walker(i) for i in (0, 1)], extras.Dog()
cam = kit.camera((0, -5, 1.5), (0, 0, 1))
WALK, STAND, STROLL = (mocap.Move(n) for n in ("104_19", "19_08", "02_01"))
C = dict(feet=1, ice=71, stop=330)
DIP, COLD, STIFF = C["ice"] + 50, C["ice"] + 66, C["ice"] + 124           # hand in the ice, frost begins, all of him frozen
SNIFF, SUN, WARM = STIFF + 16, STIFF + 62, STIFF + 76
frames = range(1, C["stop"] + 1)
cut = lambda f: max((k for k in C if C[k] <= f and k != "stop"), key=lambda k: C[k])
X = lambda a: Quaternion((1, 0, 0), a)
Yt = lambda a: Quaternion((0, 1, 0), a)
Zt = lambda a: Quaternion((0, 0, 1), a)
sounds = [("board/music/powers", 1, .30), ("board/fx/bubble", 1, .6), ("board/03f_0", 14, 1.0), ("board/fx/bubble", C["ice"] + 2, .5, COLD), ("board/fx/freeze", COLD, 1.0), ("board/03g_0", STIFF + 4, 1.0), ("fx/sniff", SNIFF + 22, .9), ("fx/thaw", WARM, .8), ("board/fx/bubble", WARM + 34, .6)]

for k, z in (("lamp", -20), ("lamp_bent", street.PAVE)):                  # Windman was here
    place[k].location.z = z
place["lamp_bent"].rotation_euler.z = math.radians(31)
bpy.context.view_layer.update()
tray = place["stall_mint"].matrix_world.translation                         # he stands at the end of the counter, the mint before his left hand
TURN, AT = math.radians(20), tray - place["stall"].matrix_world.to_3x3() @ Vector((.66, .20, 0))
AT.z = street.PAVE
MINT = Matrix.Rotation(-TURN, 3, "Z") @ (tray - AT)
MINT.z = .87
FROM = Vector((-7.55, 11.3, street.PAVE))
SPEED = 1.55
walk0 = WALK.on(h, 1.2, 1.2)[1].y


def ho_at(f):
    if cut(f) == "feet":
        a, r = WALK.on(h, 1.2 + (f - 1) / 24 * SPEED, 1.2, .05)
        a["head"] = Yt(.07 * math.sin(f * .32)) @ Zt(.25 * math.sin(f * .07)) @ a["head"]
        return a, Vector((r.x, r.y - walk0, r.z)), FROM, 0
    g = min(f, STIFF) if f < WARM + 18 else f                             # frozen: not even a breath
    t = g - C["ice"]
    a = motion.idle(h, g, g / 24)
    dip, pull = ease(g, DIP - 16, DIP), ease(f, WARM + 26, WARM + 42)
    look = ease(t, 2, 12)
    peek = ease(t, 16, 22) * (1 - ease(t, 32, 38))                        # is anybody looking?
    fear = ease(g, COLD + 12, COLD + 24)
    a["spine"], a["chest"] = X(.03), Zt(.24 * dip * (1 - pull)) @ X(.10 * dip * (1 - pull))
    a["head"] = Zt((.62 - 1.15 * peek) * look * (1 - .55 * pull)) @ X(.16 * look * (1 - peek) - .12 * fear) @ Yt(.10 * look - .16 * fear)
    r = Vector((.09, -.07, -.01)) * dip * (1 - pull) + Vector((0, 0, .008 * math.sin(g * .2)))
    a.update(motion.planted(h, r))
    run = ease(g, COLD + 30, COLD + 44) * (1 - ease(f, WARM + 20, WARM + 32))        # he wants to get away: one foot leaves the ground
    if run:
        for b, d in (("thigh.R", (-.18, -1, -.05)), ("shin.R", (-.10, -.30, -1)), ("foot.R", (-.12, -1, .40))):
            rest = Vector(h.joints[b][1]) - Vector(h.joints[b][0])
            a[b] = (a[b] if isinstance(a[b], Quaternion) else rest.rotation_difference(Vector(a[b]))).slerp(rest.rotation_difference(Vector(d)), run)
        a["spine"] = Yt(.10 * run) @ a["spine"]
    hands.shape(h, "L", open=.7 * dip * (1 - pull))
    hands.shape(h, "R", open=max(fear, .6 * pull))
    goal = MINT + Vector((0, 0, .24 * (1 - ease(g, DIP - 6, DIP + 3))))
    a = motion.touch(h, f, a, r, "L", goal, dip * (1 - pull), (.8, .1, -.55), (.2, .6, .2), palm=(0, 0, -1))
    out_ = Vector((-.50, -.30, .72 + .02 * math.sin(g * .5)))
    a = motion.touch(h, f, a, r, "R", out_, fear * (1 - pull), (-.5, -.4, .7), (-1, .3, -.4), palm=(0, -1, .2))
    if pull:                                                             # he looks at his hand: worth it
        a = motion.touch(h, f, a, r, "L", (.34, -.50, 1.0), pull, (.05, -.35, 1), (1, .2, -.6), palm=(-.6, .8, .2))
    return a, r, AT, TURN


# ---------- first the walk alone: where do his boots come down? ----------
prints, was = [], {}
for f in range(1, C["ice"]):
    a, r, spot, turn = ho_at(f)
    M = h.pose(f, a, r)
    for k in "LR":
        p = spot + M["foot." + k].translation
        old = was.get(k)
        if old and (p - old[0]).length < .012 and not old[1]:
            prints.append((f, Vector((p.x, p.y - .065, street.PAVE)), k))
        was[k] = (p, bool(old) and (p - old[0]).length < .012)
trail = [(1, Vector((FROM.x + (.12 if i % 2 else -.12), FROM.y + .22 + .27 * i, street.PAVE)), "LR"[i % 2]) for i in range(9)]
beside = [Vector((-7.55, 9.4, 0)), Vector((-7.5, 8.4, 0)), Vector((-7.35, 7.3, 0)), Vector((-7.1, 6.3, 0)), Vector((AT.x, AT.y, 0))]
road = kit.smooth([(p.x, p.y, 0) for p in beside], 15)
later = [(1, Vector((x, y, street.PAVE)) + (Vector((x2 - x, y2 - y, 0)).normalized().cross(Vector((0, 0, 1))) * (.12 if i % 2 else -.12)), "LR"[i % 2]) for i, ((x, y, _), (x2, y2, _)) in enumerate(zip(road, road[1:]))]
rim, wet, shine = kit.toon("print rim", hexc("#c6d4f2"), hexc("#93a9dc")), kit.flat("print wet", hexc("#7d6248")), kit.flat("print shine", hexc("#f0a94a"))
pools, mist = [], []
for i, (f0, p, k) in enumerate(prints + trail + later):
    root = street.empty("print", p)
    for name, m, size, up in (("rim", rim, 1.35, .003), ("wet", wet, 1.0, .006), ("shine", shine, .55, .009)):
        g = street.patch(0, 0 if name != "shine" else .02, .085 * size, .135 * size, 0, i + 7 * (name == "rim"), .001)
        o = kit.mesh("print." + name, g, m, False)
        o.parent, o.location.z, o.visible_shadow = root, up, False
    pools.append((root, f0, i >= len(prints) + len(trail), i < len(prints) + len(trail)))
for i, (f0, p, k) in enumerate(prints + trail[:2]):
    mist.append((fx.Steam(size=.13, reach=.42, life=26, count=5, seed=i, name=f"mist{i}"), f0, p, "feet"))
for i, (f0, p, k) in enumerate(later[-5:]):
    mist.append((fx.Steam(size=.10, reach=.36, life=30, count=4, seed=40 + i, name=f"late{i}"), 1, p, "ice"))
hot = fx.Steam(size=.20, reach=.62, life=24, count=11, seed=2)
drops = [fx.Burst((0, 0, 0), "snow", (.3 * i - .3, -.5, .6), count=16, size=.035, speed=1.2, seconds=.8, seed=i) for i in range(3)]
puff = fx.Steam(size=.42, reach=1.1, life=26, count=16, seed=9, spread=.5, name="thaw")
AWAY = Matrix.Rotation(TURN, 3, "Z")
BOOT = AT + AWAY @ Vector((-.16, -.42, 0))                                # below the boot that hangs in the air
SPOT = BOOT + Vector((-.36, -.10, 0))
light0, light1 = Vector((.52, .62, -.80)), Vector((-.35, .85, -.72))

for f in frames:
    now = cut(f)
    a, r, spot, turn = ho_at(f)
    M = h.pose(f, a, r)
    key(h.rig, f, location=spot, rotation_euler=(0, 0, turn))
    him = spot + Matrix.Rotation(turn, 3, "Z") @ Vector((r.x, r.y, 0))
    head = spot + Matrix.Rotation(turn, 3, "Z") @ (M["head"].translation + M["head"].to_3x3() @ Vector((0, .60, 0)))
    warm = 1 if f < COLD else (1 - ease(f, COLD, COLD + 26)) if f < WARM else ease(f, WARM + 22, WARM + 40)
    hot.at(f, warm, head)
    for root, f0, in_ice, in_feet in pools:
        on = in_feet if now == "feet" else in_ice
        key(root, f, scale=(max(.001, ease(f, f0 - 1, f0 + 9) if now == "feet" and f0 > 1 else 1) if on else .001,) * 3)
    for m, f0, p, when in mist:
        m.at(f, 0 if when != now or f < f0 else max(0, 1 - (f - f0) / 46) if when == "feet" else .8 * (1 - ease(f, COLD, COLD + 20)), p)
    puff.at(f, ease(f, WARM + 4, WARM + 12) * (1 - ease(f, WARM + 26, WARM + 44)), AT + Vector((0, 0, .5)))
    for i, d in enumerate(drops):
        d.at(f, (f - WARM - 6 - 6 * i) / 19, cam, AT + Vector((0, 0, 1.2 - .35 * i)))
    # People and the dog.
    for i, w in enumerate(walkers):
        x, y, way = ((-6.5, 14.6, -1), (-7.0, 17, 1))[i] if now == "feet" else ((-8.1, 11.0, -1), (-6.95, 9.5, 1))[i]
        t = (f - C[now]) / 24
        halt = ease(f, COLD + 24, COLD + 36) if now == "ice" and not i else 0      # one of them stays and stares
        t = min(t, (COLD + 34 - C["ice"]) / 24) if halt else t
        a, r = STROLL.on(w, 1 + .4 * i + t * .95, 1.0)
        r = Vector((r.x, r.y - STROLL.on(w, 1 + .4 * i, 1.0)[1].y, r.z))
        a, r = motion.mix(w, (a, r), (motion.idle(w, f, f / 24), Vector((r.x, r.y, 0))), halt)
        turn = 0 if way < 0 else math.pi
        d = Matrix.Rotation(-turn, 3, "Z") @ (him - Vector((x, y, 0)) - Matrix.Rotation(turn, 3, "Z") @ Vector((0, r.y, 0)))
        side = math.atan2(d.x, -d.y)
        a["head"] = Zt(max(-1.0, min(1.0, side)) * (abs(side) < 2)) @ X(.10)
        w.pose(f, a, r)
        key(w.rig, f, location=(x, y, street.PAVE), rotation_euler=(0, 0, turn))
    come, back = ease(f, SNIFF - 14, SNIFF + 16), ease(f, WARM + 6, WARM + 14)
    p = Vector(lerp(SPOT + Vector((-1.9, -.75, 0)), SPOT, come)) + Vector((-.34, -.16, 0)) * back
    p.z = street.PAVE + .10 * math.sin(math.pi * back) * (back < 1)
    face = BOOT - p
    turn = math.atan2(face.x, -face.y)
    gone = (SPOT - p).length + .4 * back
    sniff = ease(f, SNIFF + 16, SNIFF + 24) * (1 - ease(f, WARM + 2, WARM + 6))
    dog.at(f, p if now == "ice" else (0, 0, -9), turn, step=gone, stride=(come > 0) * (1 - ease(f, SNIFF + 10, SNIFF + 16)) + .6 * (0 < back < 1),
           nose=(.18 * math.sin(f * 1.3) - .28) * sniff - .30 * ease(f, WARM + 12, WARM + 20), look=.25 * sniff * math.sin(f * .16), wag=1 if f > WARM + 16 or sniff < .5 else .25, crouch=.0)
    if now == "feet":
        v = ease(f, 10, 66)                                              # his boots and the trail they burn, then all of him
        shot(cam, f, him + Vector(lerp((1.70, -1.50, 1.05), (2.05, -2.05, 1.45), v)), him + Vector(lerp((.15, .45, .40), (.10, .35, .68), v)), 26)
    elif DIP - 13 <= f < COLD + 15:                                      # the hand, the mint, the first frost
        v = ease(f, DIP - 13, COLD + 15)
        shot(cam, f, tray + Vector(lerp((.10, -1.55, .72), (.02, -1.30, .62), v)), tray + Vector((-.14, 0, .10)), 34)
    else:
        v = ease(f, C["ice"], STIFF)
        shot(cam, f, lerp((-7.75, 2.05, 1.50), (-7.95, 2.05, 1.32), v), lerp((-6.60, 5.4, .96), (-6.80, 5.4, .84), v), 32)
    way = light0.lerp(light1, ease(f, SUN - 8, WARM + 8)) if now == "ice" else light0      # the day goes on, the sun comes round the awning
    key(place["sun"], f, rotation_euler=way.to_track_quat("-Z", "Y").to_euler())

ice = fx.Frost(h, "L", frame=STIFF)
# The dragon stays red under the frost, as on the storyboard: his shirt must be known.
for o in h.rig.children_recursive:
    for slot in o.material_slots if o.type == "MESH" else ():
        m = slot.material
        pic = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and "dragon_lit" in n.image.filepath), None)
        if pic:
            N, L = m.node_tree.nodes, m.node_tree.links
            for e in [n for n in N if n.type == "EMISSION"]:
                mix, some = N.new("ShaderNodeMix"), N.new("ShaderNodeMath")
                mix.data_type, some.operation = "RGBA", "MULTIPLY"
                some.inputs[1].default_value = .8
                L.new(pic.outputs["Alpha"], some.inputs[0])
                L.new(some.outputs[0], mix.inputs[0])
                L.new(e.inputs[0].links[0].from_socket, mix.inputs[6])
                L.new(pic.outputs["Color"], mix.inputs[7])
                L.new(mix.outputs[2], e.inputs[0])
for f in frames:
    ice.at(f, ease(f, COLD, STIFF - 4) * (1 - ease(f, WARM, WARM + 30)))
for w in walkers:
    w.face.set(COLD + 20, shocked=0), w.face.set(COLD + 30, shocked=1)
F = h.face
for f, k in ((1, dict(happy=.6, surprised=0, afraid=0)), (C["ice"] + 6, dict(happy=.6, surprised=0)), (C["ice"] + 12, dict(happy=0, surprised=.6)), (DIP - 6, dict(surprised=.6, happy=0)), (DIP + 6, dict(surprised=0, happy=1)),
             (COLD + 6, dict(happy=1, surprised=0)), (COLD + 14, dict(happy=0, surprised=1)), (COLD + 34, dict(surprised=1, afraid=0)), (COLD + 42, dict(surprised=.2, afraid=.8)), (WARM + 16, dict(surprised=.2, afraid=.8, happy=0)), (WARM + 34, dict(surprised=0, afraid=0, happy=1))):
    F.set(f, **k)
for f in range(1, C["stop"] + 1, 4):                                       # the soup swings, except when it is ice
    F.set(f, slosh=(.5 if f < COLD else .5 * (1 - ease(f, COLD, COLD + 30)) if f < WARM else .5 * ease(f, WARM + 18, WARM + 30)) * math.sin(f * .33))
for f in (24, 58, C["ice"] + 28, DIP + 10, WARM + 24, WARM + 50):
    for d, v in ((-2, 0), (0, 1), (1, 1), (4, 0)):
        F.set(f + d, blink=v)
jumps(cam, cam.data, h.rig, *[w.rig for w in walkers], dog.root, *[p[0] for p in pools])
render(out, C["stop"], sounds, want)
