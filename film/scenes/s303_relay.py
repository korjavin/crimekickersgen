"""303. tug (a,b), boat (c,d,e), shore (f,g,h)."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]

import fx, hands, kit, motion, things
from heroes import phoboman, primm, rtv02, windman
from mathutils import Matrix, Vector as V
from s07_people import X, Zt, moods, where
from s09_common import RUN
from s301_tea import coat, thermos
from s304_merge import metal
from scene import ease, jumps, key, render, shot
from sets import harbour
from spark import Spark
from three_common import Board, carton, flaps, mug, pier
from two_army import March
from two_common import Stroll, parse, put, reach, span, stand

HALF = math.pi / 2
out, part, half, want = parse(sys.argv, ("tug", "boat", "shore"))
first, last = {"tug": "ab", "boat": "ce", "shore": "fh"}[part]
b = Board("303" + first, "303" + last)
frames = span(want, b.stop)
s = kit.stage(night=harbour.LOOK["sunrise"])
if half:
    s.render.resolution_x, s.render.resolution_y = 1280, 720
pier()
cam = kit.camera((0, -5, 1), (0, 0, 1))
cam.data.clip_end = 1600
pr, bot = primm.build(), rtv02.build()
moods(pr.face)
if part != "shore":
    other, box = rtv02.build(), carton()
    flaps(box, 1, 0)
if part != "tug":
    wind = windman.build()
    moods(wind.face, 5)


def carrier(h, f, pos, yaw, centre, take=1, bend=0, step=None):
    W = where(pos, yaw)
    if step:
        a, r = step
    else:
        r = V((0, -.12 * bend, -.47 * bend))
        a = {**h.hang, **motion.planted(h, r), "spine": X(.38 * bend), "chest": X(.64 * bend)}
    a["head"] = X(.16 + .53 * bend)
    for k, side in (("L", 1), ("R", -1)):
        at = W.inverted() @ V(centre) + V((side * .25, 0, .14))
        a = metal(h, f, a, r, k, at, (0, -1, -.17), (-side, 0, 0), -.6, take)
    put(h, f, a, r, pos, yaw)
    rtv02.scan(h, f, glow=1, spot=.37 * math.sin(.077 * f))


def tug():
    B = b.C["303b"]
    burst = fx.Burst((-1.12, 0, .055), "snow", count=37)
    path = Spark(kit.smooth([(.8, 0, 2.26), (-.34, .55, 2.89), (-1.18, .86, 2.26)], 48), .014)
    kit.clean_light()
    for f in frames:
        fall = ease(f, 6, 32)
        skid = ease(f, 17, 47)
        down = ease(f, B + 4, B + 32) - ease(f, B + 35, B + 65)
        grab = ease(f, B + 31, B + 62)
        # Pivot around the hips, keeping the carton in his hands as he falls.
        tilt = 1.44 * fall - .1 * math.sin(f * .29) * (fall - ease(f, 32, 50))
        q = Zt(1.38) @ X(-tilt)
        hip = V((-.48 - .36 * skid, 0, .95 - .71 * fall))
        origin = hip - q @ V((0, 0, .95))
        W = Matrix.Translation(origin) @ q.to_matrix().to_4x4()
        centre = W @ V((0, -.48 + .15 * fall, 1.29))
        centre = centre.lerp(V((-1.13, .22, 1.45)), grab)
        key(box, f, location=centre - V((0, 0, .16)), rotation_euler=(0, 0, HALF * (1 - grab)))
        a, r = motion.idle(pr, f, f / 24), V()
        a["head"] = X(.18 + .16 * fall)
        for k, side in (("L", 1), ("R", -1)):
            a["thigh." + k] = (side * .16, -.25 - .45 * fall, -1)
            a["shin." + k] = (side * .17, .18 + .21 * fall, -1)
            hands.shape(pr, k, hold=.65 * (1 - grab), open=grab)
            a = reach(pr, f, a, r, W, k, centre + V((.025, side * .246, .015)), 1, (1 - .86 * fall, -.04 * side, fall), (0, -side, .12))
        pr.pose(f, a, r)
        key(pr.rig, f, location=origin, rotation_euler=q.to_euler())
        carrier(bot, f, (.8, 0, 0), -HALF, (.016, 0, 1.12), 1 - .51 * skid)
        carrier(other, f, (-1.18, .86, 0), 0, centre - V((0, 0, .16)), ease(f, B, B + 27), down)
        rtv02.scan(other, f, glow=ease(f, B + 11, B + 20))
        if f < B:
            shot(cam, f, (-1.04, -3.08, 1.36), (-.29 - .58 * fall, 0, 1.22 - .65 * fall), 35 + 8 * fall)
        else:
            shot(cam, f, (-2.03, -3.82, 1.42), (-.81, .21, 1.23 - .22 * down), 29 + 4 * down)
        path.at(f, ease(f, B - 2, B + 16), cam, ease(f, B + 3, B + 21), ease(f, B, B + 5) - ease(f, B + 15, B + 20))
        burst.at(f, ease(f, 28, 51), cam)
    b.speak({"P": pr})
    motion.blink(pr.face, 32)


def finish():
    coat(pr, frames, want, b)
    jumps(cam, cam.data)
    render(out, b.stop, b.sounds, want)


def trawler():
    navy, blue, bone, glass, red, ice = [things.T("cutter" + c, c) for c in ("#283d65", "#4178ad", "#fff4db", "#1a3457", "#d04131", "#b8ddfc")]
    def rail(a, b, rad, mat):
        kit.ink_outline(kit.mesh("rigging", kit.tube([(*p, rad, rad) for p in (a, b)], 6, 9, wide=(0, 1, 0)), mat), .004)
    def hull(name, rows, mat):
        geo = kit.stack([(z, x, r, 1.15 - w, 1.15 + w) for z, x, r, w in rows], 18, power=2.8)
        kit.ink_outline(kit.mesh(name, geo, mat), .009)
    hull("ice shelf", [(-.1, 0, 2.46, 1.16), (.09, .1, 2.31, .99), (.16, 0, 1.69, .81)], ice)
    hull("keel", [(0, 0, 1.5, .61), (.48, .1, 2, .79), (1.11, .26, 2.44, .87)], navy)
    hull("stripe", [(.42, .08, 2, .82), (.52, .11, 2.1, .83)], red)
    hull("gunwale", [(1.04, .26, 2.46, .885), (1.13, .26, 2.47, .9)], bone)
    kit.box("house", (-1.41, .15), (.48, 1.7), (1.12, 2.04), bone)
    kit.box("roof", (-1.55, .28), (.39, 1.82), (2, 2.12), red)
    for x in (-1.27, -.79, -.31):
        kit.box("window", (x, x + .35), (.44, .48), (1.48, 1.9), glass)
    for x in (-1.29, -.62, .05, .72, 1.39):
        kit.ink_outline(kit.mesh("port", kit.ball((x, .336, .81), (.105, .13, .105)), blue), .009)
    rail((.46, 1, 1.09), (.46, 1, 3.28), .056, blue)
    rail((-.18, 1, 2.8), (1.19, 1, 2.8), .033, bone)
    for x in (-1.95, 2.52):
        rail((.46, 1, 3.21), (x, 1, 1.16), .011, glass)
    kit.slab("pennant", [(.46, 3.24), (-.18, 3.15), (.46, 2.97)], (.97, 1.005), red)
    for x in (.46, .91, 1.36, 1.81):
        rail((x, .64, 1.08), (x, .64, 1.5), .019, bone)
    rail((.46, .64, 1.5), (1.81, .64, 1.5), .022, bone)


def boat():
    D, E = b.C["303d"], b.C["303e"]
    trawler()
    march = March(bot, 1.27)
    trail = harbour.footprints((2.74, -1.23), (.79, -1.23), step=.6)
    for foot in trail:
        centre = sum((v.co for v in foot.data.vertices), V()) / len(foot.data.vertices)
        for v in foot.data.vertices:
            v.co = centre + (v.co - centre) * 1.53
    dash = Stroll(pr, (2.75, -.9, 0), (.97, -.9, 0), D, 1.25, move=RUN, t0=.3)
    route = fx.Wind(fx.stream([(-3.9, .16, .64), (-2.4, -1.15, .31), (0, -1.8, .13), (2.34, -1.28, .32), (3.99, .28, .71)], 3, .11), .017, .51)
    kit.clean_light()
    sight = fx.Sight([wind])
    for f in frames:
        u, now = b.along(f), b.cut(f)[-1]
        sight.at(f, 1 if now == 'e' else 0)
        route.at(f, 1 if now == 'e' else 0)
        for i, foot in enumerate(trail):
            key(foot, f, hide_render=now != 'd' or f < D + 4 + 5 * i)
        if now == 'd':
            a, r, pos, yaw = dash.at(f)
            turn = ease(f, dash.b - 3, dash.b + 13)
            lose = ease(f, D + 28, D + 53)
            yaw += 2.45 * turn
            W = where(pos, yaw)
            centre = W @ V((0, -.49, 1.04 + r.z))
            centre = centre.lerp(V((2.08, -.93, 1.19)), lose)
            for k, side in (("L", 1), ("R", -1)):
                hands.shape(pr, k, hold=.65 * (1 - lose))
                a = motion.touch(pr, f, a, r, k, (.26 * side, -.54 - .19 * lose, 1.14 + r.z), 1 - ease(f, D + 54, D + 79), (0, -1, 0), (side, .3, -.5), palm=(-side, 0, .1))
            a['head'] = Zt(.61 * turn) @ X(.31 * (turn - lose))
            put(pr, f, a, r, pos, yaw)
            key(box, f, location=centre, rotation_euler=(0, 0, yaw * (1 - lose)))
            carrier(bot, f, (1.97, -.27, 0), -.87 * (1 - lose), centre, ease(f, D + 11, D + 26), .24 * (1 - lose))
            key(other.rig, f, location=(0, 0, -12))
            shot(cam, f, (2.03, -4.91, 1.69 + 1.15 * turn - .74 * lose), (1.92 - .41 * turn, -.66, 1.01), 33 + 3 * lose)
        else:
            key(pr.rig, f, location=(0, 0, -12))
            # Follow the bend round the bow. The waiting hands stay open.
            x = -3.08 + 5.94 * u
            y = -.99 + 1.28 * (x / 3.08) ** 4
            yaw = HALF + math.atan(1.66 * (x / 3.08) ** 3)
            pos = V((x, y, 0))
            a, r, _ = march.at(5.52 * u)
            centre = where(pos, yaw) @ V((0, -.665, 1.14 + .58 * r.z))
            key(box, f, location=centre, rotation_euler=(0, 0, yaw))
            carrier(bot, f, pos, yaw, centre, step=(a, r))
            carrier(other, f, (4.11, .61, 0), -1.16, (3.51, .33, 1.18))
            if now == 'c':
                shot(cam, f, (1.95 + 2.81 * u, -8.13, 3.15), (.39 + .58 * x, .18, 1.29), 34)
            else:
                shot(cam, f, (-1.36, -8.3, 3.18), (0, -.28, 1.37), 29)
        if now == 'e':
            pos, yaw = (-3.82, -1.49, 0), 1.06
            a, r = stand(wind, f, where(pos, yaw), centre, .08)
            a = reach(wind, f, a, r, where(pos, yaw), "L", centre, ease(f, E, E + 13), (1, .24, .12), (0, 0, -1))
            hands.shape(wind, "L", point=1)
            put(wind, f, a, r, pos, yaw)
        else:
            key(wind.rig, f, location=(0, 0, -11))
    b.speak({"P": pr, "W": wind})
    motion.blink(pr.face, D + 41)


def shore():
    H = b.C["303h"]
    pho, cup, flask = phoboman.build(), mug(), thermos()
    ice = fx.Frost(pho, icicles=19)
    steam = fx.Steam(.088, .29, 21, 8)
    run = Stroll(wind, (-1.68, .47, 0), (.53, 0, 0), 43, .83, move=RUN, t0=.3)
    cup.location = (-2.77, .73, .001)
    kit.clean_light()
    for f in frames:
        u, now = b.along(f), b.cut(f)[-1]
        hot = ease(f, 9, 28)
        heat = V((-2.045 - .106 * hot, .86, .754 + .156 * hot))
        key(flask, f, location=heat, rotation_euler=(0, -.44 * hot, 0))
        steam.at(f, .45, heat + V((-.03, 0, .173)))
        ice.at(f, .48 * (1 - ease(f, 15, 80)))
        W = where((-2.44, 1.09, 0), .23)
        a, r = stand(pho, f, W, (-1.56, .06, 1.32), .09)
        a = reach(pho, f, a, r, W, "L", heat + V((.03, -.078, -.076)), 1, (-.58, -.35, .63), (-1, 0, 0))
        hands.shape(pho, "L", hold=.74)
        put(pho, f, a, r, (-2.44, 1.09, 0), .23)
        pho.face.set(f, happy=hot, bob=.72 * math.sin(math.pi * hot), slosh=.6 * ease(f, 26, 48))
        tap = ease(f, H + 3, H + 17) - ease(f, H + 37, H + 57)
        pr_turn = 1.18 - .23 * ease(f, H, H + 40)
        a, r = stand(pr, f, where((-.53, 0, 0), pr_turn), (.53, 0, 1.66 - .29 * tap), .065)
        a = motion.touch(pr, f, a, r, "R", (-.014, -.158, 1.37), tap, (.68, .13, 1), (-1, 0, -.7), palm=(0, 1, 0))
        hands.shape(pr, "R", open=.45 * tap)
        put(pr, f, a, r, (-.53, 0, 0), pr_turn)
        if f < 43:
            pos, turn = (-1.68, .47, 0), -1.72 + 2.98 * ease(f, 34, 45)
            W = where(pos, turn)
            a, r = stand(wind, f, W, heat, .23 * (1 - ease(f, 25, 42)))
            a = reach(wind, f, a, r, W, "L", heat + V((.035, -.05, .02)), 1 - ease(f, 11, 24), (-.8, .4, -.55), (-1, 0, 0))
            hands.shape(wind, "L", hold=.66 * (1 - ease(f, 12, 22)))
        elif f < run.b:
            a, r, pos, turn = run.at(f)
            pos.y -= .79 * math.sin(math.pi * (f - 43) / (run.b - 43))
        else:
            pos, turn = (.53, 0, 0), run.turn - (run.turn + .95) * ease(f, run.b, run.b + 13)
            nod = ease(f, H + 39, H + 61) - ease(f, H + 79, H + 96)
            a, r = stand(wind, f, where(pos, turn), (-.53, 0, 1.68 - .53 * nod), .045 + .06 * nod)
        put(wind, f, a, r, pos, turn)
        carrier(bot, f, (9.49, .34, -.585), -1.36, (8.74, .19, .62))
        if now == 'f':
            turn = ease(f, 33, 75)
            shot(cam, f, (-1.76 + .31 * turn, -2.42 - 1.83 * turn, 1.13), (-2.14 + 1.14 * turn, .82, 1.02 - .23 * turn), 35 - 3 * turn)
        elif now == 'g':
            shot(cam, f, (10.03 + u * .8, -4.25, .79), (9.48 + 1.14 * u, .27, .54), 36 - 5 * u)
        else:
            shot(cam, f, (.13 - .19 * u, -2.91 + .34 * u, 1.35), (0, 0, 1.53), 46)
    b.speak({"W": wind, "P": pr})
    motion.blink(pr.face, H + 44)
    pr.face.set(H, sad=.35)
    pr.face.set(H + 81, sad=0)


{"tug": tug, "boat": boat, "shore": shore}[part]()
finish()
