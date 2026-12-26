"""Pass It On, 308. Parts in order: box, memory, lunch, apart."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import fx, hands, kit, motion
from heroes import lunchlady, phoboman, primm, rtv02, tiebi, windman
from mathutils import Matrix, Quaternion, Vector as V
from s07_people import X, Yt, Zt, look, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour, lab
from two_common import WALK, Stroll, brace, parse, put, reach, show, span, stand
from s304_merge import metal, cyan
from three_common import Board, carton, flaps, mug, pier

O = V((6, 0, 0))
UP = V((0, 0, 1))
ORANGE = "#ffa530"
BLUE = "#54efff"


def scene(half, old=False):
    s = kit.stage(bg="#ac9180") if old else kit.stage(night=harbour.LOOK["sunrise"])
    s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
    if not old:
        pier()
    cam = kit.camera((6, -4, 1), (6, 0, 1))
    cam.data.clip_end = 1600
    return s, cam


def light(name, colour):
    return kit.flat(name, kit.hexc(colour), glow=True)


def spark(name, colour):
    o = kit.mesh(name, kit.ball((0, 0, 0), (1, 1, 1)), light(name, colour))
    o.visible_shadow = False
    return o


def beam(o, f, a, b, radius):
    d = V(b) - V(a)
    key(o, f, location=(V(a) + V(b)) / 2, scale=(radius, radius, .54 * d.length),
        rotation_euler=UP.rotation_difference(d if d.length else UP).to_euler(), hide_render=radius < .0001)


def lid(h, f, lift):
    # All parts of the dome, including the scanner and the little vent, ride on one bone.
    p = h.rig.pose.bones["head"]
    p.location += h.rest["head"].to_quaternion().inverted() @ V(lift)
    p.keyframe_insert("location", frame=f)


def squat(h, f, drop, back=0, lean=0):
    r = V((0, back, -drop))
    a = brace(h, {**h.hang, "spine": X(lean), "chest": X(lean), "head": X(lean)},
              r, {k: (s * .39, 0, 0) for k, s in zip("LR", (1, -1))}, 1.2)
    for k in "LR":
        a["foot." + k] = Quaternion()
    return a, r


def sepia(s, cam):
    # Same colour curve as 203, with a white print border.
    g = s.compositing_node_group = bpy.data.node_groups.new("memory", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    grey, warm, mix = (g.nodes.new("ShaderNodeVectorMath") for _ in range(3))
    grey.operation, warm.operation, mix.operation = "DOT_PRODUCT", "MULTIPLY_ADD", "MULTIPLY_ADD"
    layer = g.nodes.new("CompositorNodeRLayers").outputs["Image"]
    for source, dest in ((layer, grey.inputs[0]), (grey.outputs["Value"], warm.inputs[0]),
                         (layer, mix.inputs[0]), (warm.outputs[0], mix.inputs[2]),
                         (mix.outputs[0], g.nodes.new("NodeGroupOutput").inputs[0])):
        g.links.new(source, dest)
    grey.inputs[1].default_value = (.34, .52, .14)
    warm.inputs[1].default_value, warm.inputs[2].default_value = (1.12, .80, .47), (.035, .022, .010)
    mix.inputs[1].default_value = (.19, .16, .15)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o = kit.box("edge", (.097*x-.10*(not x)-.002, .097*x+.10*(not x)+.002),
                    (.054*y-.06*(not y)-.001, .054*y+.06*(not y)+.001), (-.201, -.2), light("edge", "#ffffff"), 0)
        o.parent, o.visible_shadow = cam, False


def split(h, f, u, side, centre, gaze):
    # Bend the legs before landing, then settle on the snow with heels in front.
    air = math.sin(math.pi*u)
    r = V((0, 0, .145-h.joints["thigh.L"][0][2] + .66*(1-u) + .36*air))
    spot = centre + V((side*(.29+.76*u), 0, 0))
    turn = -side * (.35*u-.18*air)
    a = motion.idle(h, f, f/24)
    a["chest"] = Yt(side*.47*air) @ X(-.32*air + .04*math.sin(f*.1))
    for k, d in zip("LR", (1, -1)):
        a["thigh."+k] = (d*.39, -1, .52 + .38*air*d*side)
        a["shin."+k] = (-d*.16, -1, -.54)
        a["foot."+k] = (d*.1, -.2, 1)
        a["arm."+k] = (d, -.3, .3*air)
        a["fore."+k] = (d, -.5, .2*air)
        a["hand."+k] = (d, -.2, .4)
    a = look(h, a, r, where(spot, turn), gaze, .86, 1.1, .10, -side*.29*air)
    return a, r, spot, turn


def memory(b, frames, half):
    s, cam = scene(half, True)
    room = lab.build()
    for o in (room["robot"], room["helmet"], room["trolley"], *room["tables"],
              *[x for x in bpy.data.objects if "stand" in x.name or "cable" in x.name]):
        show(o, False, 1)
    kit.sun((.35, .8, -.55), 3)
    sepia(s, cam)
    bot, cook = rtv02.build(), lunchlady.build()
    spoon = lunchlady.hold(cook)
    p, w = primm.build(), windman.build()
    middle = V((0, .70, .18))
    tip = V((.12, .55, 1.79))
    soup = fx.Pour(tip+V((.098, 0, -.024)), middle + UP*1.28, .031)
    flash = spark("glare", "#fffde6")
    threads = [spark("thread", "#fff5a2") for _ in range(8)]
    kit.clean_light()
    spot = V((.81, .10, .18))
    W = where(spot, -1.25)
    for f in frames:
        second = f >= b.C["308bb"]
        n = f-b.C["308bb"]
        u = ease(n, 2, 79)
        for h, side in ((p, 1), (w, -1)):
            a, r, pos, turn = split(h, f, u, side, middle, (0, -.2, 1.8))
            put(h, f, a, r, pos if second else pos-UP*20, turn)
        a, r = squat(bot, f, .63)
        put(bot, f, a, r, middle-UP*(20*second), 0)
        lid(bot, f, (-.41, 0, .46))
        a, r = motion.idle(cook, f, f/24), V()
        a["head"], a["chest"] = Zt(.15) @ X(.1-.3*ease(f, 56, 70)), X(.1)
        goal = W.inverted() @ (tip + V((.08, -.22, -.12))*(1-ease(f, 1, 18)))
        aim = goal
        for _ in range(4):
            q = motion.touch(cook, f, a, r, "R", aim, 1, (0, -.55, -.8), (-1, .1, .35), palm=(1, 0, 0))
            M = cook.pose(f, q, r)
            bone = M["hand.R"] @ Matrix.Translation((0, cook.rig.data.bones["hand.R"].length, 0))
            aim = aim + goal - bone @ spoon.matrix_basis @ V((0, -.055, .394))
        put(cook, f, q, r, spot-UP*(20*second), -1.25)
        soup.at(f, ease(f, 18, 27), ease(f, 52, 62))
        size = .12*ease(f, 25, 50)+1.43*ease(n, -23, 0)*(1-ease(n, 0, 26)) if n < 26 else 0
        key(flash, f, location=middle+UP*1.22, scale=(size,)*3)
        for i, t in enumerate(threads):
            beam(t, f, middle + V((0, -.36, 1.2)), middle + V(((-1)**i*(.25+u), -.45, .5+i*.18)),
                 .025*ease(n, -44, -30)*(1-ease(n, 18, 48)))
        if second:
            shot(cam, f, (0, -3.2-.84*u, 1.27), (0, .6, 1.3-.45*u), 37)
        else:
            shot(cam, f, (-.5+.52*b.along(f), -2, 2.26), (.32, .5, 1.54), 37)
    motion.blink(cook.face, 42)
    return cam


def main():
    parts = dict(box=("308a", "308b"), memory=("308ba", "308bb"), lunch=("308c", "308ea"), apart=("308eb", "308h"))
    out, part, half, want = parse(sys.argv, parts)
    b = Board(*parts[part])
    cam = globals()[part](b, span(want, b.stop), half)
    jumps(cam, cam.data)
    render(out, b.stop, b.sounds, want)


BOX = V((6, -.70, .004))
PHO = V((5.10, -1.12, 0))


def label():
    # The same small white tab wraps a finger and then lies flat on the mug.
    root = bpy.data.objects.new("ITEM", None)
    bpy.context.collection.objects.link(root)
    o = kit.box("paper", (-.029, .029), (-.001, .001), (-.012, .012), light("white", "#ffffff"), 0)
    o.parent = root
    curve = bpy.data.curves.new("ITEM", "FONT")
    curve.body, curve.align_x, curve.align_y, curve.size = "ITEM", "CENTER", "CENTER", .022
    curve.offset = .00055
    curve.materials.append(light("print", "#18101a"))
    text = bpy.data.objects.new("print", curve)
    bpy.context.collection.objects.link(text)
    text.parent, text.location, text.rotation_euler.x = root, (0, -.0015, 0), math.pi/2
    o.visible_shadow = text.visible_shadow = False
    return root


def band(size):
    return kit.mesh("wrap", kit.rings([[ (size*math.cos(j*.1), size*math.sin(j*.1), z)
                                       for j in range(63)] for z in (-size, size)]), light("wrap", "#fffdf3"))


def marked(h, M, W, f, tag, strip):
    a = W @ M["grip1.L"]
    d = a.to_quaternion() @ V((0, 1, 0))
    p = a.translation + d*.014
    # Contact point of the outer steel digit.
    p += (W @ M["hand.L"] @ h.rest["hand.L"].inverted()).to_quaternion() @ (
        h.hang["hand.L"].inverted() @ V((0, -.068, 0)))
    key(strip, f, location=p, rotation_euler=UP.rotation_difference(d).to_euler())
    key(tag, f, location=p+V((0, -.048, 0)), scale=(1.74,)*3)


def ladle_at(spoon, h, M, W, f, target, roll=0, k="L"):
    # Pivot about the actual fist. Vary how much handle sticks out below it.
    o, w, m, d, z, e = h.grids[k]
    grip = W @ M["hand."+k] @ h.rest["hand."+k].inverted() @ (o + w*.074*z + d*.032*z*e)
    delta = V(target)-grip
    direction = delta.normalized()
    side = V((0, 1, 0)).cross(direction).normalized()
    front = Quaternion(direction, roll) @ side
    turn = Matrix(((-front).cross(direction), -front, direction)).transposed()
    size = 1.65
    shaft = math.sqrt(max(.01, delta.length**2-(.055*size)**2))
    turn = (turn @ V((0, -.055*size, shaft))).rotation_difference(delta).to_matrix() @ turn
    # The long steel shank slides through the fist. Extend the straight segment,
    # leaving the hook and the bowl at their original sizes.
    if not hasattr(ladle_at, "stems"):
        ladle_at.stems = {}
    if spoon not in ladle_at.stems:
        handle = next(o for o in spoon.children if "handle" in o.name)
        handle.shape_key_add(name="Basis")
        ext = handle.shape_key_add(name="extended")
        for v in ext.data:
            v.co.z -= .45*(1-ease(v.co.z, .04, .20))
        ladle_at.stems[spoon] = ext
    ext = ladle_at.stems[spoon]
    ext.value = min(1, max(0, (shaft/size-.32)/.45))
    ext.keyframe_insert("value", frame=f)
    key(spoon, f, location=V(target)-turn @ V((0, -.055*size, .394*size)),
        rotation_euler=turn.to_euler(), scale=(size,)*3)


def lifeline(bot, f, a, r, at, release=0):
    # A flat row of fingertips for Tiebi to hang from. The palm magnet
    # sits higher than the ends of the extended fingers.
    return metal(bot, f, a, r, "R", V(at)+V((0,.086,.512+.31*release)),
                 (0,-.17,-1), (0,1,-.17), -1, 1-release)


def fingertip(M, W):
    return W @ M["grip2.R"] @ V((0,.036,0))


def hanging(t, f, a, r, W, tip, hold, swing):
    for k, side in zip("LR",(1,-1)):
        point = tip + V((.03*side,-.012,.013))
        a = reach(t, f, a, r, W, k, point, hold, (0,.4,1), (-side,0,0))
        hands.shape(t,k,hold=.92*hold,open=.75*(1-hold))
        if swing:
            a["thigh."+k] = (side*.135, swing*(.25*side+.26), -1)
            a["shin."+k] = (side*.12, swing*(.16*side+.49), -1)
    return a


def box(b, frames, half):
    _, cam = scene(half)
    bot, t, pho = rtv02.build(), tiebi.build(), phoboman.build()
    moods(t.face)
    case, cup, spoon, tag, strip = carton(), mug(), lunchlady.ladle(), label(), band(.046)
    case.location = BOX
    walk = Stroll(pho, (3.53, -.69, 0), PHO, 157, speed=1.47)
    kit.clean_light()
    for f in frames:
        flaps(case, f, 1)
        down = ease(f, 1, 33)
        sit = ease(f, 172, 201)
        size = .14+.28*ease(f, 52, 112)
        arrival = ease(f, 78, 161)
        location = O + V((0, -1.02*arrival, 0))
        drop = (.48+.26*down)*(1-ease(f, 38, 77))+.58*sit
        a, r = squat(bot, f, drop, .32*sit, .47*(1-ease(f, 35, 70)))
        for k, start in zip("LR", (83, 115)):
            step = ease(f, start, start+32)
            feet = {k: ((1 if k=="L" else -1)*.39, -1.02*step + 1.02*arrival, .12*math.sin(step*math.pi))}
            for n, val in brace(bot, {}, r, dict.fromkeys("LR", feet[k]), 1.15).items():
                if n.endswith(k) and not n.startswith("foot"):
                    a[n] = val
        target = V((5.17, -.72, .55*(1-down)))
        free = ease(f,51,74)
        a = lifeline(bot, f, a, r, target-location+UP*(.32*ease(f,36,51)), free)
        a = metal(bot, f, a, r, "L", (.64, -.56, 1.15-.33*sit), (-.2, -.8, .55-.85*sit), (-1, 0, -.05))
        a["head"] = Zt(.54-.96*ease(f, 13, 30)-.49*sit) @ X(.42-.24*sit)
        M, W = put(bot, f, a, r, location, 0)
        marked(bot, M, W, f, tag, strip)
        p = target + V((-.83, -.73, 0))*ease(f, 112, 175)
        tip = fingertip(M,W)
        p = p.lerp(tip - V((0,.025,.285)),1-ease(f,21,32))
        p.z=max(0,p.z)
        yaw = .64*ease(f,33,49)-1.42*ease(f, 108, 146)+1.88*ease(f, 216, 242)
        gaze = (5.9, -.6, 1.8) if f < 130 or f > 234 else (3.4, -.6, 1.06)
        a, r = stand(t, f, where(p, yaw, size), gaze, .03)
        for k, side in zip("LR", (1, -1)):
            a = motion.touch(t, f, a, r, k, (side*.63, -.3, 1.69+.14*math.sin(f*.19)), ease(f, 36, 58)*(1-.7*ease(f, 81, 103)),
                             (side, -.5, .53), (side, 0, -1))
            hands.shape(t, k, open=.8)
            step = ease(f, 112, 175)
            a["thigh."+k] = (side*.07, .35*side*math.sin(step*math.tau*2), -1)
        if f<=48:
            a=hanging(t,f,a,r,where(p,yaw,size),tip,1-ease(f,31,42),1-down)
        put(t, f, a, r, p, yaw, size)
        t.face.set(f, smile=ease(f, 26, 45)*(1-ease(f, 126, 150)))
        a, r, spot, turn = walk.at(f)
        turn -= .95*ease(f, walk.b-4, walk.b+14)
        W = where(spot, turn)
        a = look(pho, a, r, W, (6, -.7, 1.35))
        for k, side in zip("LR", (1, -1)):
            hands.shape(pho, k, fist=.88)
            a = motion.touch(pho, f, a, r, k, (side*.34, -.33, .71), 1, (0, -.9, .18), (side, .6, -.5), palm=(-side, 0, 0))
        M, W = put(pho, f, a, r, spot, turn)
        ladle_at(spoon, pho, M, W, f, W @ V((.35, -.48, 1.14)))
        key(cup, f, location=W @ V((-.42, -.28, .63)), rotation_euler=(0, 0, turn))
        if f < 49:
            shot(cam, f, (4.86, -2.54-.68*down, .60), (5.35, -.68, .69-.38*down), 45)
        elif f < 173:
            shot(cam, f, (p.x+.30, p.y-1.11-1.18*b.along(f), .18), p+UP*size, 36)
        else:
            shot(cam, f, (8.71, -4.95, 1.20), (5.24, -.91, .97-.21*sit), 38+5*b.along(f))
    b.speak({"M": t})
    motion.blink(t.face, 112)
    motion.blink(pho.face, 276)
    return cam

def seated_bot(h, f):
    a, r = squat(h, f, .58, .32)
    for k, s in zip("LR", (1, -1)):
        a = metal(h, f, a, r, k, (s*.69, (.77 if s<0 else -.38), .67), (.14*s, (.65 if s<0 else -.91), -.7), (-s, 0, 0))
    return a, r


def lunch(b, frames, half):
    _, cam = scene(half)
    bot, pho = rtv02.build(), phoboman.build()
    case, cup, spoon, tag, strip = carton(), mug(), lunchlady.ladle(), label(), band(.046)
    case.location, cup.location = BOX, (4.72, -1.02, .002)
    centre = BOX+UP*1.35
    tip = centre+V((-.11, -.03, .31))
    stream = fx.Pour(tip+V((0, 0, -.048)), centre-UP*.03, .028)
    gold = spark("broth", ORANGE)
    flash = spark("light", "#f0ffff")
    opening = spark("mouth", "#202336")
    opening.location, opening.scale = centre-UP*.003, (.243, .243, .022)
    threads = [spark("split", colour) for colour in (BLUE, "#ffffff") for _ in range(14)]
    drops = [spark("soup", ORANGE) for _ in range(17)]
    wind = fx.Wind([[centre+V((.28*math.cos(i+t), .28*math.sin(i+t), t*.052))
                     for t in (j*.16 for j in range(102))] for i in (0, 2, 4)], speed=1.3, width=.026)
    # Displace both engraved halves in register with the growing luminous seam.
    for o in bot.rig.children:
        if o.type != "MESH" or not o.vertex_groups.get("chest"):
            continue
        if not o.data.shape_keys:
            o.shape_key_add(name="Basis")
        opening_key = o.shape_key_add(name="apart")
        for vertex in opening_key.data:
            vertex.co.x += math.copysign(.126, vertex.co.x)
        for frame, value in ((394, 0), (432, 1)):
            opening_key.value = value
            opening_key.keyframe_insert("value", frame=frame)
    cap = [o for o in pho.rig.children if "vent.top" in o.name]
    kit.clean_light()
    for f in frames:
        flaps(case, f, 1)
        n = b.cut(f)
        u = b.along(f)
        tap = math.sin(math.pi*ease(f, 1, 21))
        listen = ease(f, 86, 126)*(1-ease(f, 179, 212))
        gust = ease(f, 197, 230)
        dip = ease(f, 197, 233)
        pour = ease(f, 248, 288)
        crack = ease(f, 361, 414)
        away = ease(f, 330, 370)
        a, r = seated_bot(bot, f)
        a["head"] = Zt(-.39+.34*gust)
        M, W = put(bot, f, a, r, (6, -1.02, 0), 0)
        marked(bot, M, W, f, tag, strip)
        lid(bot, f, (.37*gust, 0, .66*gust+.52*crack))
        cyan(bot, f, .1+.9*gust)
        wind.at(f, .28*listen+gust*(1-ease(f, 258, 296)))
        spot = PHO
        turn = .38
        W = where(spot, turn)
        a, r = stand(pho, f, W, centre, .05)
        a["spine"] = Yt(.43*listen)
        a["chest"] = Yt(.55*listen)
        a["head"] = Yt(.62*listen) @ Zt(.58-.78*listen) @ X(-.21+.25*listen)
        target = centre+V((-.235, -.10, .36-.176*tap))
        target = target.lerp(PHO+V((.43, -.35, .59)), ease(f, 48, 101))
        target = target.lerp(PHO+V((.38, -.23, 1.56)), ease(f, 181, 218))
        target = target.lerp(PHO+V((.095, -.04, 1.41)), ease(f, 218, 234))
        target = target.lerp(tip, pour)+UP*(.26*math.sin(math.pi*pour))
        target += V((-.42, -.14, -.54))*away
        hands.shape(pho, "L", fist=.91)
        reach_to = V((.39, -.22, .76)).lerp(V((.49, -.21, 1.08)), 1-listen)
        reach_to.x -= .13*dip*(1-pour)
        a = motion.touch(pho, f, a, r, "L", reach_to, 1, (.42, -.42, .61), (1, .2, -.4), palm=(-1, 0, .5))
        M, W = put(pho, f, a, r, spot, turn)
        ladle_at(spoon, pho, M, W, f, target, -1.8*ease(f, 287, 312))
        for o in cap:
            key(o, f, hide_render=210 < f < 275)
        key(gold, f, location=target, scale=(.078, .073, .027), hide_render=not 232 < f < 310)
        stream.at(f, ease(f, 296, 304), ease(f, 323, 334))
        pho.face.set(f, surprised=.75*gust, slosh=.6*listen, right=.65*(1-listen))
        size = .19*ease(f, 304, 332)+.053*math.sin(f*.45)**2*away+1.18*ease(f, 420, 435)
        key(flash, f, location=centre, scale=(size,)*3)
        for i, t in enumerate(threads):
            j = i%14
            def point(l):
                return centre+V((.044*math.sin(l*2.7), -.43, .09-.103*l))
            radius = (.032 if i < 14 else .016)*ease(f, 358+3*j, 370+3*j)+(.15 if i < 14 else .105)*ease(f, 394, 432)
            beam(t, f, point(j), point(j+1), radius)
        for i, o in enumerate(drops):
            stage = ease(f, 309+i, 423)
            pos = centre+V((math.sin(4*i)*stage, math.cos(4*i)*stage, (.41+i*.017)*math.sin(stage*math.pi)-.4*stage**2))
            key(o, f, location=pos, hide_render=stage in (0, 1), scale=(.016, .018, .033))
        if n == "308c":
            shot(cam, f, (5.18, -4.18+.28*u, 1.40), (5.5, -.93, 1.13), 44)
        elif n == "308ca":
            shot(cam, f, (5.44, -3.16, 1.67), (5.57, -.94, 1.14), 47+3*u)
        elif n == "308d":
            shot(cam, f, (5.69, -4.23, 1.5+1.0*u), (5.61, -.69, 1.35+.14*gust), 36)
        elif n == "308e":
            shot(cam, f, (6.14, -2.98+.32*u, 2.26), (5.63, -.93, 1.35), 44)
        else:
            shot(cam, f, (6.03, -3.26-1.42*u, 1.43), (6, -.7, 1.2-.34*crack), 38)
    b.speak({"F": pho})
    for f in (53, 168, 212, 348):
        motion.blink(pho.face, f)
    return cam


def index(M, W):
    a = W @ M["index1.R"]
    d = a.to_quaternion() @ V((0, 1, 0))
    return a.translation+d*.005, UP.rotation_difference(d).to_euler()


def march(h):
    from two_army import A0, LOOP, March
    walk = March(h, 1)
    walk.speed = (walk.y0-walk.gait.at(A0+LOOP)[1].y)/LOOP
    return walk


def apart(b, frames, half):
    _, cam = scene(half)
    p, w, bot = primm.build(), windman.build(), rtv02.build()
    moods(p.face)
    moods(w.face, 5)
    case, tag, strip = carton(), label(), band(.014)
    case.location = BOX
    threads = [spark("static", c) for c in (BLUE, "#ffffff", BLUE)]
    glare = spark("flash", "#efffff")
    carrier = march(bot)
    kit.clean_light()
    for f in frames:
        flaps(case, f, 1)
        u = ease(f, 1, 78)
        wake = ease(f, 313, 357)
        up = ease(f, 105, 161)
        pos = V((7.97+(1-ease(f, 313, 432))*3.5, -.25, 0))
        motion_time = min(max(f-313, 0), 119)*3.5/(119*carrier.speed)
        a, r, length = carrier.at(motion_time)
        pos.x = 11.47-length
        pos.z = -.4*max(0, pos.x-8)
        for k, s in zip("LR", (1, -1)):
            a = metal(bot, f, a, r, k, (.37*s, -.77, 1.15), (-s*.25, -1, .2), (-s*.45, 0, 1), -.73)
        put(bot, f, a, r, pos, -1.38)
        ends = []
        for h, side in ((w, -1), (p, 1)):
            gaze = V((6-side, -1.7, .93)).lerp(pos+UP*2, wake)
            if h is p:
                gaze = gaze.lerp(V((6.74, -1.13, .92)), up*(1-wake))
            a, r, spot, turn = split(h, f, u, side, BOX, gaze)
            W = where(spot, turn)
            for k, d in zip("LR", (1, -1)):
                point = up if h is p and k == "R" else 0
                hands.shape(h, k, point=point, open=(1-point)*(1-u*.68))
                goal = spot+V((d*.3, -.47, .32))
                goal = goal.lerp(spot+V((-.406, -.46, 1.01)), point)
                a = reach(h, f, a, r, W, k, goal, ease(f, 38, 89), (d*.2*(1-point), -1+.95*point, -.53+1.53*point),
                          (0, -1 if point else 0, 1-point), (d, .17, -.85))
            M, W = put(h, f, a, r, spot, turn)
            ends.append(W @ M["index1."+("L" if h is w else "R")].translation)
            if h is p:
                finger, orient = index(M, W)
                key(strip, f, location=finger, rotation_euler=orient)
                key(tag, f, location=finger+V((0, -.014, 0)))
            h.face.set(f, sad=.34*wake)
        for i, t in enumerate(threads):
            beam(t, f, ends[0]+UP*(i-1)*.056, ends[1]+UP*(1-i)*.067, .009*(1-ease(f, 39, 67)))
        key(glare, f, location=BOX+UP*.88, scale=(1.34*(1-ease(f, 1, 38)),)*3)
        if f < 97:
            shot(cam, f, (6, -4.75-1.11*u, 1.16), (6, -.73, 1.24-.6*u), 37)
        elif f < 217:
            shot(cam, f, (5.74+.37*b.along(f), -5.05, .74), (6, -.91, .55), 42)
        elif f < 313:
            shot(cam, f, (6.91, -2.6+.26*b.along(f), 1.01), finger.lerp(V((7.05, -.74, .91)), .51), 62)
        else:
            shot(cam, f, (4.71, -6.31, 1.46), (7.55-.61*b.along(f), -.51, .87), 33+5*b.along(f))
    b.speak({"W": w, "P": p})
    motion.blink(p.face, 108)
    motion.blink(w.face, 297)
    return cam


if __name__ == "__main__":
    main()
