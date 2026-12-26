"""302. The label misses Pho-boman. Primm reaches for a rapidly receding target."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]

import fx, hands, kit, motion, things
from heroes import phoboman, primm, rtv02, tiebi
from mathutils import Vector as V
from s07_people import X, moods, where
from s301_tea import coat, sleepers
from s304_merge import metal
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour
from three_common import Board, carton, flaps, mug, pier
from two_common import Stroll, parse, put, reach, span, stand


def paper(o):
    """Replace the old orange stock by white. Keep the printed letters and border."""
    tree = o.data.materials[0].node_tree
    tex = next(n for n in tree.nodes if n.type == 'TEX_IMAGE')
    em = next(n for n in tree.nodes if n.type == 'EMISSION')
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = .04
    ramp.color_ramp.elements[1].position = .16
    tree.links.new(tex.outputs[0], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], em.inputs[0])
    return o


def main():
    out, _, half, want = parse(sys.argv)
    b = Board("302")
    frames = span(want, b.stop)
    B, A, C, D, E = [b.C["302" + c] for c in ("b", "ba", "c", "d", "e")]
    s = kit.stage(night=harbour.LOOK["sunrise"])
    if half:
        s.render.resolution_x, s.render.resolution_y = 1280, 720
    pier()
    cam = kit.camera((0, -5, 1), (0, 0, 1))
    cam.data.clip_end = 1600
    bot = rtv02.build()
    sleepers(bot)
    pr, dad, pho = primm.build(), tiebi.build(), phoboman.build()
    moods(pr.face), moods(dad.face)
    label = paper(things.stick(dad, "ITEM", .287, z=1.325, back=True))
    tag = paper(kit.picture("palm.ITEM", (-.144, .144), (-.069, .069), 0, things.label("ITEM")))
    cup, box = mug(), carton()
    frost = fx.Frost(pho, icicles=36)
    splash = fx.Burst((4.68, 2.45, -.45), "snow", count=30, speed=2.9)
    kit.clean_light()
    dive = Stroll(dad, (4.39, .87, 0), (4.45, 2.78, 0), B - 3, 1.65)
    lad = Stroll(pr, (3.99, .27, 0), (4.18, 2.3, 0), C - 13, 1.35)
    base = V((5.15, 3.42, -.71))
    for f in frames:
        u, now = b.along(f), b.cut(f)[3:]
        shove = ease(f, B + 28, B + 58)
        shrink = ease(f, D, D + 33)
        lift = ease(f, D + 97, E + 4)
        lower = ease(f, E + 9, E + 45)
        off = ease(f, E + 43, E + 56)
        shut = ease(f, E + 54, E + 74)
        size = 1 - .86 * shrink
        wobble = .014 * math.sin(.89 * f) * (1 - shove)
        who = V(lerp((4.76, 2.86, -.72), (3.62, 2.96, -.42), shove))
        who.x -= .55 * ease(f, B - 6, B + 26) * (1 - shove)
        who.z += .14 * math.sin(math.pi * shove)
        yaw = -.11 - 1.18 * ease(f, B - 11, B + 23)
        W = where(who, yaw)
        target = W @ V((.18, -.35, .59 + wobble))
        key(cup, f, location=target, rotation_euler=(0, wobble, yaw))
        a, r = stand(pho, f, W, V((5.08, 1, .52)), .09 + wobble)
        for k, side in (("L", 1), ("R", -1)):
            a = motion.touch(pho, f, a, r, k, (.16 + .068 * side, -.38, .641 + wobble), 1, (-side, -.5, .2), (side, .5, -.8), palm=(-side, .2, .5))
            hands.shape(pho, k, hold=.75)
        put(pho, f, a, r, who, yaw)
        pho.face.set(f, afraid=ease(f, 1, 23), up=.8)
        frost.at(f, .66 * ease(f, 1, 71))
        splash.at(f, ease(f, B + 15, B + 35), cam)

        box_at = V((5.19, 2.66, -.075 + .35 * shut))
        key(box, f, location=box_at, scale=(ease(f, D + 71, D + 94),) * 3)
        flaps(box, f, 1 - shut)
        # Keep the back towards the lens for the descent.
        pos = V((4.45 + .22 * (1 - shove), 2.78, -.57))
        pos.z += .22 * shrink
        pos = pos.lerp(box_at + V((0, 0, .45)), lift)
        pos.z -= .419 * lower
        turn = -math.pi / 2 - 1.57 * lift
        if f < dive.b:
            a, r, pos, turn = dive.at(f)
            pos.z -= .57 * ease(f, B + 9, dive.b)
            turn -= (turn + math.pi / 2) * ease(f, dive.b - 12, dive.b)
        else:
            W = where(pos, turn, size)
            push = ease(f, B + 17, B + 32) - ease(f, A - 15, A + 3)
            a, r = stand(dad, f, W, (4, 2.1, .41 + .81 * ease(f, A, C)), .04 + .34 * push)
            for k, side in (("L", 1), ("R", -1)):
                a = reach(dad, f, a, r, W, k, who + V((.22, -.15 * side, .67)), push, (-1, 0, .25), (-1, 0, 0))
                a = motion.touch(dad, f, a, r, k, (.35 * side, -.34, 1.67), ease(f, C, C + 18) * (1 - lift), (0, -.2, 1))
                hands.shape(dad, k, open=.9)
        M, W = put(dad, f, a, r, pos if f >= B else (0, 0, -9), turn, size)
        back = W @ (M["chest"] @ dad.rest["chest"].inverted() @ V((0, .145, 1.325)))
        key(label, f, hide_render=f < A + 2)
        key(tag, f, hide_render=f >= A + 2)
        # First he aims at the corner. Then his fingers close on empty air.
        arm = ease(f, C + 19, D + 2) - ease(f, D + 38, D + 76)
        if f < lad.b:
            a, r, pp, pt = lad.at(f)
            pp.z -= .21 * ease(f, C, lad.b)
        else:
            pp, pt = V((4.18, 2.3, -.21)), 2.38
            P = where(pp, pt)
            a, r = stand(pr, f, P, back, .15 + .21 * arm)
            a = reach(pr, f, a, r, P, "R", (4.565, 2.68, .84), arm, (.65, .71, -.28), (-1, .2, -.3))
        hands.shape(pr, "R", fist=ease(f, D + 6, D + 16) - ease(f, D + 44, D + 62))
        put(pr, f, a, r, pp if f >= C else (0, 0, -9), pt)

        take_low = ease(f, D + 37, D + 98)
        crouch = ease(f, D + 39, D + 87) - ease(f, D + 98, E + 6)
        base = V((5.15, 3.42 - .23 * take_low, -.71 - .24 * take_low))
        root = V((-.31 * (1 - lift), -.13, -.53)) * crouch
        a = dict(bot.hang, head=X(.25 + .34 * crouch), chest=X(.45 * crouch), spine=X(.62 * crouch))
        a.update(motion.planted(bot, root))
        approach = ease(f, 8, 76)
        peel = ease(f, A + 8, A + 38)
        palm = V((4.82, 2.94, .94)).lerp(V((4.51, 2.75, .68)), approach)
        if f >= B:
            palm = V((4.63, 2.81, 1.03)).lerp(back, ease(f, A - 19, A + 2))
            palm = palm.lerp(V((4.99, 2.95, 1.04)), peel)
        face = V((0, -1, 0)).lerp(V((-1, 0, 0)), ease(f, B - 13, A - 7)).normalized()
        key(tag, f, location=palm + face * .012, rotation_euler=(0, 0, math.atan2(face.x, -face.y)))
        take = ease(f, D + 39, D + 86)
        for k, side in (("R", -1), ("L", 1)):
            pin = pos + V((side * .033, 0, .19 + .52 * off))
            hold = box_at + V((.25 * side, 0, .155))
            dest = pin.lerp(hold, shut)
            if k == "R":
                dest = palm.lerp(dest, take)
            way = V((0, 0, -1)).lerp(V((0, -1, 0)), shut)
            norm = face.lerp(V((1, 0, 0)), take) if k == "R" else V((-1, 0, 0))
            if norm.length < .1:
                norm = V((0, -1, 0))
            a = metal(bot, f, a, root, k, dest - base, way, norm, much=take if k == "L" else 1, index=take > .5 and shut < .5)
        put(bot, f, a, root, base, 0)
        rtv02.scan(bot, f, glow=1, spot=-.64 + lift * .7)
        if now == 'a':
            shot(cam, f, (4.67, .33, .85), (4.85, 2.83, .38), 36 + u * 5)
        elif now == 'b':
            shot(cam, f, (3.69, .01, 1.17), (4.48 - .21 * shove, 2.71, .47), 36)
        elif now == 'ba':
            shot(cam, f, (5.63 - .35 * u, 2.45, .91), (4.55, 2.78, .78), 52)
        elif now == 'c':
            shot(cam, f, (6.16, 1.86, 1.2), (4.33, 2.54, 1.04), 42 + u * 2)
        elif now == 'd':
            shot(cam, f, (4.91 + 1.47 * u, .44, 1.53), (4.57, 2.76, .62 - .31 * shrink), 26 + 6 * shrink)
        else:
            shot(cam, f, (5.14, 1.82 - .42 * shut, .82), (5.19, 2.66, .52 - .38 * lower + .34 * shut), 63 - 13 * shut)
    coat(pr, frames, want, b)
    b.speak({"P": pr, "M": dad})
    dad.face.set(A - 6, sad=0)
    dad.face.set(A + 6, sad=1)
    motion.blink(dad.face, A + 1)
    motion.blink(pr.face, D + 17)
    jumps(cam, cam.data)
    render(out, b.stop, b.sounds, want)


if __name__ == "__main__":
    main()
