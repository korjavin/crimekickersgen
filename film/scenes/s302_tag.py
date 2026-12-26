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
from three_common import Board, carton, mug, pier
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
    dive = Stroll(dad, (4.9, .87, 0), (4.85, 2.78, 0), B - 3, 1.65)
    lad = Stroll(pr, (4.25, .27, 0), (4.39, 2.26, 0), C - 13, 1.35)
    # The insert starts at floor level on the last dry step. In the next
    # angle the open box is waiting on the same ledge.
    pickup = D + 60
    step = kit.box("low step", (3.995, 4.753), (2.245, 2.94), (-.93, -.34), things.T("snow ledge", "#eee9f2"), 0)
    carton_floor = kit.box("box step", (4.1, 5.95), (2.04, 2.86), (-.91, -.075), step.data.materials[0], 0)
    paper_centre = label.data.vertices[len(label.data.vertices) // 2].co.copy()
    for f in frames:
        u, now = b.along(f), b.cut(f)[3:]
        shove = ease(f, B + 28, B + 58)
        shrink = ease(f, D, D + 33)
        lift = ease(f, D + 97, E + 4)
        # Set him down feet first. Release just below the rim so that the
        # articulated fingers never have to fit in the carton themselves.
        insert = ease(f, E + 6, E + 31)
        off = ease(f, E + 30, E + 46)
        fall = min(1, max(0, (f - E - 32) / 5)) ** 2
        lower = .56 * insert + .44 * fall
        carry = ease(f, E + 77, E + 95)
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

        box_at = V((5.19, 2.55, -.075 + .35 * carry))
        key(step, f, hide_render=not D <= f < E)
        key(carton_floor, f, hide_render=f < E)
        key(box, f, location=box_at if f >= E else (0, 0, -12))
        # Fold the end flaps first, then the two long ones, never through the hands.
        for i in range(4):
            t = E + 53 + (0 if i % 2 else 11)
            start_angle = 1.77 if i == 2 else .88
            angle = start_angle - (start_angle + math.pi / 2) * ease(f, t, t + 11)
            key(box["flap" + str(i)], f, rotation_euler=(angle, 0, i * math.pi / 2))

        pos = V((4.45 + .40 * (1 - shove) - .097 * math.sin(math.pi * shove), 2.78, -.34 if f >= D else -.57))
        turn = -math.pi / 2
        if f >= pickup:
            pos = V((4.45, 2.65, -.34 + .715 * lift))
            turn = -math.pi / 2 * (1 + ease(f, D + 62, D + 91))
        if f >= E:
            pos = box_at + V((0, 0, .45 - .418 * lower))
            turn = -math.pi
        if f < dive.b:
            a, r, pos, turn = dive.at(f)
            pos.z -= .57 * ease(f, B + 9, dive.b)
            turn -= (turn + math.pi / 2) * ease(f, dive.b - 12, dive.b)
        else:
            W = where(pos, turn, size)
            push = ease(f, B + 17, B + 32) - ease(f, A - 15, A + 3)
            a, r = stand(dad, f, W, (4, 2.1, .41 + .81 * ease(f, A, C)), .04 + .38 * push)
            if D <= f < pickup:
                # The upper body stays at the same height over the cut, while
                # his knees bend to plant both boots on the snowy step.
                r.z -= .23 * (1 - shrink) / size
                a.update(motion.planted(dad, r))
            if f >= pickup:
                a, r = motion.idle(dad, f, f / 24), V()
                a["head"] = X(-.25 + .39 * lower)
            for k, side in (("L", 1), ("R", -1)):
                a = reach(dad, f, a, r, W, k, who + V((.18, -.14 * side, .63)), push, (-1, 0, .25), (-1, 0, 0))
                a = motion.touch(dad, f, a, r, k, (.35 * side, -.34, 1.67), ease(f, C, C + 13) * (1 - ease(f, C + 14, C + 33)), (0, -.2, 1))
                hands.shape(dad, k, open=.9)
        M, W = put(dad, f, a, r, pos if f >= B else (0, 0, -9), turn, size)
        shirt = W @ M["chest"] @ dad.rest["chest"].inverted()
        back = shirt @ paper_centre
        key(label, f, hide_render=f < A)
        key(tag, f, hide_render=f >= A)
        # First he aims at the corner. Then his fingers close on empty air.
        arm = ease(f, C + 27, D + 2) - ease(f, D + 31, D + 55)
        if f < lad.b:
            a, r, pp, pt = lad.at(f)
            pp.z -= .21 * ease(f, C, lad.b)
            pt += (2.91 - pt) * ease(f, lad.b - 11, lad.b)
        else:
            pp, pt = V((4.39, 2.26, -.21)), 2.91
            P = where(pp, pt)
            a, r = stand(pr, f, P, back, .09 + .24 * arm)
            # Approach from the camera side of the shirt. Do not follow
            # Tiebi down with the hand after he has shrunk out of reach.
            curl = ease(f, D + 3, D + 14)
            end = V((4.677 - .055 * curl, 2.727 + .025 * curl, .793))
            a = reach(pr, f, a, r, P, "R", end, arm, (-.26, .9, -.35), (-1, 0, -.2), (-.95, .15, -.4))
        hands.shape(pr, "R", fist=ease(f, D + 6, D + 16) - ease(f, D + 44, D + 62))
        put(pr, f, a, r, pp if C <= f < pickup else (0, 0, -9), pt)

        if f < pickup:
            # At the slap the magnet faces the tangent plane of the shirt.
            # The printed patch stays on the magnet even if the arm hits its limit.
            base = V((5.15, 3.42, -.71))
            root = V()
            a = dict(bot.hang, head=X(.25))
            approach = ease(f, 8, 76)
            press = ease(f, A - 15, A + 2)
            peel = ease(f, A + 8, A + 35)
            align = ease(f, A - 23, A - 3) - peel
            palm = V((4.72, 2.93, .97)).lerp(V((4.45, 2.76, .77)), approach)
            palm = palm.lerp(V((5.07, 3.08, 1.35)), ease(f, B - 9, B + 15))
            palm = palm.lerp(back + V((.013, -.026, 0)), press).lerp(V((5.04, 2.88, 1.01)), peel)
            face = V((0, -1, 0)).lerp(shirt.to_3x3() @ V((0, -1, 0)), align).normalized()
            way = V((0, 0, -1)).lerp(shirt.to_3x3() @ V((0, 0, -1)), align).normalized()
            q = ease(f, A + 31, C - 2)
            a = metal(bot, f, a, root, "R", palm - base, way, face, much=1 - q)
            M, _ = put(bot, f, a, root, base, 0)
            magnet = base + M["hand.R"].translation + (44 * way + 33 * face) / rtv02.PX
            key(tag, f, location=magnet, rotation_euler=(0, 0, math.atan2(face.x, -face.y)))
        else:
            # Hold the shirt at the outer edges of the two shoulders. The
            # index tips stay below the cap and the other fingers behind it.
            key(tag, f, location=(0, 0, -12))
            carrying = f >= E + 75
            reach_y = .675 if carrying else .82
            base = V((pos.x, pos.y + reach_y, -.86))
            dip = (1 - lift) if f < E else .52 * insert * (1 - off)
            if carrying:
                dip = 1 - .5 * carry
            root = V((0, -.062 if carrying else -.018, -.54 * dip))
            a = dict(bot.hang, head=X(.35), chest=X(.043 * dip), spine=X(.074 * dip))
            a.update(motion.planted(bot, root))
            descend = ease(f, pickup, D + 95)
            for k, side in (("R", -1), ("L", 1)):
                if f < E + 75:
                    gap = .034 + .081 * (1 - descend) + .049 * off
                    tip = pos + V((side * gap, 0, .202 + .29 * (1 - descend) + .184 * fall + .31 * off))
                    a = metal(bot, f, a, root, k, tip - base, (-side * .4, -1.19, -1), (-side, 0, .32), index=True, pole=(side, .12, .23))
                else:
                    hold = box_at + V((.253 * side, 0, .168))
                    a = metal(bot, f, a, root, k, hold - base, (0, -1, -.14), (-side, 0, 0), grip=-.84)
            put(bot, f, a, root, base, 0)
        rtv02.scan(bot, f, glow=1, spot=-.64 + lift * .7)
        if now == 'a':
            shot(cam, f, (4.67, .33, .85), (4.85, 2.83, .38), 36 + u * 5)
        elif now == 'b':
            shot(cam, f, (3.69, .01, 1.17), (4.48 - .21 * shove, 2.71, .47), 36)
        elif now == 'ba':
            shot(cam, f, (5.63 - .35 * u, 2.45, .91), (4.55, 2.78, .78), 52)
        elif now == 'c':
            shot(cam, f, (6.35, 2.15, 1.14), (4.44, 2.54, 1.04), 38 + u * 2)
        elif now == 'd' and f >= pickup:
            shot(cam, f, (4.26, 1.69, .37 + .31 * lift), (4.45, 2.65, -.15 + .715 * lift), 47)
        elif now == 'd':
            shot(cam, f, (6.68 + .48 * u, 1.09, 1.39), (4.45, 2.69, .66 - .64 * shrink), 29 + 11 * shrink)
        else:
            if f < E + 75:
                shot(cam, f, (5.14, 1.79 - .16 * lower, .80 + .16 * ease(f, E + 7, E + 40)), (5.19, 2.55, .535 - .397 * ease(f, E + 5, E + 40)), 63 - 10 * ease(f, E + 6, E + 40))
            else:
                shot(cam, f, (5.16, 1.12, .66), (5.19, 2.55, .11 + .35 * carry), 48)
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
