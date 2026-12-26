"""301. A tea break on the seawall. The spark finds the lid over the lost cup."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]

import bpy
import fx, hands, kit, motion, things
from heroes import lunchlady, phoboman, primm, rtv02, tiebi, windman
from mathutils import Vector as V
from s07_people import X, Yt, moods, where
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour
from spark import Spark
from three_common import Board, mug, pier
from two_common import parse, put, reach, span, stand


def thermos():
    def build():
        steel = things.T("steel", "#f7e9cc", "#898691")
        red = things.T("flask", "#e03126", "#961334")
        for a, b, w, mat in ((-.17, -.14, .072, steel), (-.145, .105, .07, red),
                             (.105, .14, .069, steel), (.14, .176, .038, red)):
            geo = kit.stack([(z, 0, w, -w, w) for z in (a, b)], n=3, power=2)
            kit.ink_outline(kit.mesh("flask", geo, mat), .002)
    return things.make("flask", build)


def coat(pr, frames, want, b):
    if want and "-" not in want[0]:
        for f in frames:
            primm.coat(pr, f, f)
    else:
        for i, j in zip(b.C.values(), list(b.C.values())[1:]):
            if i <= frames[-1] and j > frames[0]:
                primm.coat(pr, max(i, frames[0]), min(j - 1, frames[-1]))


def sleepers(bot):
    model = harbour.still(bot, "out.at.sea", .06, bot.hang)
    for row in range(6):
        for col in range(-7, 9):
            o = model.copy()
            bpy.context.collection.objects.link(o)
            o.location = (5.5 + col * 1.94 + .82 * (row % 2), 6 + row * 2.4, -.83 - .09 * row)
            o.visible_shadow = False
    model.location = (6.6, 4.7, -.78)
    bird = harbour.gull()
    bird.location = model.location + V((0, 0, max(v.co.z for v in model.data.vertices) - .01))
    return bird


def main():
    out, _, half, want = parse(sys.argv)
    b = Board("301")
    frames = span(want, b.stop)
    s = kit.stage(night=harbour.LOOK["sunrise"])
    if half:
        s.render.resolution_x, s.render.resolution_y = 1280, 720
    pier()
    floor = [o for o in bpy.data.objects if o.name.startswith(('pier.base', 'pier.snow', 'pier.cap'))]
    cam = kit.camera((0, -5, 1), (0, 0, 1))
    cam.data.clip_end = 1600
    bot = rtv02.build()
    bird = sleepers(bot)
    pr, dad, wind, pho = primm.build(), tiebi.build(), windman.build(), phoboman.build()
    moods(pr.face), moods(dad.face), moods(wind.face, 5)
    windman.hold(wind)
    stone = things.T("wall", "#a99c9a", "#686279")
    snow = things.T("icing", "#fff6f0", "#acc7e6")
    for i in range(6):
        x = -.7 + i * .89
        kit.box("wall", (x, x + .883), (-.36, -.04), (-.05, .86), stone)
        kit.box("cap", (x - .01, x + .89), (-.38, -.02), (.85, .91), snow, .005)
    flask, cup, spoon = thermos(), mug(), lunchlady.ladle()
    for i in range(3):
        mug(False).location = (3.03 + .221 * i, -.2, .91)
    pour = fx.Pour((3.03, -.2, 1.186), (3.03, -.2, .991), .008, noodles=0)
    steam = fx.Steam(.084, .31, 24, 8)
    air = fx.Wind(fx.stream([(2.6, -.35, 1.15), (3.6, -.31, 1.01), (4.4, .11, 1.19), (5.7, .83, .4)], spread=.14), .008, 1.1)
    B, C, D, E = [b.C["301" + c] for c in "bcde"]
    lid = (5.54, 2.96, 1.55)
    signal = Spark(kit.smooth([(11, 12, 3.6), (8, 6, 3.15), (6.3, 3.4, 2.46), lid], 80), .022)
    hit = fx.Burst(lid, count=18, size=.067, speed=2.3)
    splash = fx.Burst((5.52, 2.6, -.44), "snow", size=.023)
    kit.clean_light()
    for f in frames:
        u, now = b.along(f), b.cut(f)[-1]
        early = f < C
        for o in floor:
            key(o, f, hide_render=not early)
        up = ease(f, 12, 38) - ease(f, 91, 124)
        rot = Yt(1.86 * up)
        grip = V((2.86, -.02 - .18 * up, 1.12 + .116 * up))
        key(flask, f, location=grip, rotation_euler=rot.to_euler())
        pour.at(f, ease(f, 38, 44), ease(f, 90, 96))
        steam.at(f, ease(f, 40, 70), (3.03, -.2, 1.03))
        air.at(f, ease(f, B, B + 6) - ease(f, B + 17, B + 22))
        fly = ease(f, B - 1, B + 25)
        catch = ease(f, C + 28, C + 71)
        if early:
            pt = V((3.73 + 1.77 * fly, -.2 + 2.8 * fly ** 4, .91 + 1.00 * fly - 2.33 * fly ** 4))
        else:
            pt = V((5.54 - .44 * catch, 2.6 - .03 * catch, -.48 + .54 * catch + .012 * math.sin(.18 * f)))
        key(cup, f, location=pt, rotation_euler=(0, math.tau * fly, -.44 * fly))
        splash.at(f, ease(f, C, C + 17), cam)
        a, r = stand(dad, f, where((2.72, .29, 0), .32), pt, .11)
        a = reach(dad, f, a, r, where((2.72, .29, 0), .32), "L", grip + V((-.025, -.075, 0)), way=(-.42, -1, 0), palm=(-1, .2, .2))
        hands.shape(dad, "L", hold=.72)
        put(dad, f, a, r, (2.72, .29, 0), .32)
        accuse = ease(f, B + 13, B + 31)
        for h, x, turn in ((pr, .19, .84), (wind, 1.05, .47)):
            W = where((x, .36, 0), turn)
            aim = pt.lerp(V((1.05, .26, 1.66)), accuse) if h == pr else V((4, -1, 1.35))
            a, r = stand(h, f, W, aim, .11 * accuse, x)
            if h == wind:
                a = motion.touch(h, f, a, r, "R", (-.41, .32, .94), 1, (0, .45, -1))
                a = motion.touch(h, f, a, r, "L", (.49, -.41, 1.41), ease(f, B + 11, B + 22), (.6, -.2, 1), palm=(0, -1, 0))
            put(h, f, a, r, (x, .36, 0), turn)
        pos = (1.95, .4, 0) if early else (4.76, 2.86, -.72)
        W = where(pos, .68)
        a, r = stand(pho, f, W, pt, .05 if early else .32 - .26 * catch)
        tip = pt + V((.066 - .24 * (1 - ease(f, C, C + 26)), 0, .063))
        direction = V((.91, .21, -.47 + .77 * catch)).normalized()
        q = direction.to_track_quat("Z", "Y")
        hand = tip - direction * .54
        a = reach(pho, f, a, r, W, "R", hand + V((.01, -.04, 0)), 0 if early else 1, (.5, -.8, -.3), (1, 0, 0))
        hands.shape(pho, "R", hold=.96)
        M, _ = put(pho, f, a, r, pos, .68)
        mid = W @ (M['hand.R'] @ V((0, .084, 0)))
        shaft = tip - mid
        q = shaft.to_track_quat('Z', 'Y')
        key(spoon, f, location=mid - shaft * .23, rotation_euler=q.to_euler(), scale=(1.34, 1.34, shaft.length * 3.12) if not early else (0,) * 3)
        wake = ease(f, E, E + 23)
        put(bot, f, dict(bot.hang, head=X(.36 * wake)), V(), (5.54, 2.96, -.71), -.39 * wake)
        rtv02.scan(bot, f, glow=ease(f, E - 2, E + 3), spot=-.61 * wake)
        key(bird, f, rotation_euler=(0, 0, -.7 + .28 * math.sin(.061 * f)), scale=((1 if early else 0),) * 3)
        if now == "a":
            if u < .38 or u > .82:
                shot(cam, f, (5.14 - .75 * u, -4.57, 1.91), (2.15, .55, 1.29), 38)
            else:
                shot(cam, f, (3.98, -1.84, 1.54), (3.26, -.17, 1.12), 46)
        elif now == "b":
            if f < B + 18:
                shot(cam, f, (3.2, -2.05, 1.45), (3.91 + 1.58 * fly, .05, 1.02 - .33 * fly), 46)
            else:
                shot(cam, f, (2.23, -2.72, 1.52), (.78, .35, 1.36), 54)
        elif now == "c":
            shot(cam, f, (5.05, .68, .18), (5.18, 2.78, -.02 + .13 * catch), 32)
        elif now == "d":
            shot(cam, f, (4.46, -.58 + .53 * u, 1.64), (6.32 - .67 * u, 3, 2.05 - .35 * u), 36 + 9 * u)
        else:
            shot(cam, f, (4.91, -.03 + u * .34, .94 + .18 * u), (5.18, 2.86, .49 + .19 * u), 29 + u * 4)
        signal.at(f, ease(f, D, E - 13), cam, ease(f, D + 16, E - 5), ease(f, D, D + 4) - ease(f, E - 12, E - 5))
        hit.at(f, ease(f, E - 14, E + 10), cam)
    coat(pr, frames, want, b)
    b.speak({"W": wind, "M": dad})
    motion.blink(dad.face, 72)
    motion.blink(pr.face, B + 19)
    pr.face.set(B, sad=0)
    pr.face.set(B + 32, sad=1)
    jumps(cam, cam.data)
    render(out, b.stop, b.sounds, want)


if __name__ == "__main__":
    main()
