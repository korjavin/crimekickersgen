"""Film two, scene 5, first shot (205a): blender -b --python scenes/s204_tunnel.py -- <out dir> [half] [first-last | frame frame ...]
From inside the low belt tunnel: the steaming bowl rides ahead, three crawl after it, Pho-boman fits upright and just walks; behind him the hatch falls and the moonlight goes.
They go to -Y, towards the camera; the hatch is at +Y."""
import math, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import fx, kit, motion, things
from heroes import phoboman, primm, tiebi, windman
from mathutils import Vector
from s07_people import X, look, moods, where
from scene import ease, key, lerp, render, shot
from sets import harbour, street
from sets.street import cube
from two_common import Stroll, parse, put, reach, span

out, _, half, want = parse(sys.argv)
STOP, SHUT = 102, 66
s = kit.stage(bg="#0a1030", night=harbour.LOOK["night"])
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
WIDE, HIGH, NEAR, DOOR = .92, 1.42, -11.0, 4.0
street.pour("tunnel", {"#4a5268": [cube((-WIDE - .1, -WIDE), (NEAR, DOOR), (-.1, HIGH)), cube((WIDE, WIDE + .1), (NEAR, DOOR), (-.1, HIGH)), cube((-WIDE - .1, WIDE + .1), (NEAR, DOOR), (HIGH, HIGH + .1)), cube((-WIDE, WIDE), (NEAR, DOOR), (-.2, -.06))],
                       "#69728a": [g for y in range(-10, 4) for g in (cube((-WIDE, -WIDE + .05), (y, y + .08), (-.06, HIGH)), cube((WIDE - .05, WIDE), (y, y + .08), (-.06, HIGH)), cube((-WIDE, WIDE), (y, y + .08), (HIGH - .05, HIGH)))]}, .008)
street.pour("tunnel.belt", {"#33363f": [cube((-.78, .78), (NEAR, DOOR + 2), (-.05, -.008))]}, .008)
slats = street.empty("tunnel.slats")
street.pour("tunnel.slat", {"#5a5f70": [cube((-.76, .76), (NEAR + .25 * i, NEAR + .25 * i + .035), (-.008, .001)) for i in range(60)]}, 0, slats, shadow=False)
street.pour("tunnel.night", {"*#c4d2ff": [cube((-3, 3), (DOOR + 2.2, DOOR + 2.3), (-1, 3))]}, 0, shadow=False)
hatch = street.empty("tunnel.hatch", (0, DOOR + .06, HIGH))
street.pour("tunnel.leaf", {"#4a5268": [cube((-WIDE - .05, WIDE + .05), (0, .06), (-HIGH - .06, 0))], "#69728a": [cube((-WIDE + .1, WIDE - .1), (-.03, 0), (z, z + .06)) for z in (-1.1, -.7, -.3)]}, .008, hatch)
moon = street.light("tunnel.moon", (.3, DOOR + 2.0, 1.3), 1100, (0, 0, .2), 80)
lamp = street.light("tunnel.lamp", (.45, -5.6, 1.25), 700, (0, 0, .35), 120)
lad = primm.build()
dad, wind, pho = tiebi.build(), windman.build(), phoboman.build()
for h in (dad, lad, wind):
    moods(h.face, 5 if h is wind else 3)
cup, steam = things.bowl(), fx.Steam(.08, .40, life=26, seed=2, count=10)
for o in steam.puffs:                                                      # it travels with the bowl, otherwise the wind of the ride hides it
    o.parent = cup
kit.clean_light()
cam = kit.camera((0, -5, 1), (0, 0, .5), 28)
RIDE, OWN = .020, .010                                                     # metres a frame: the belt, and what they crawl on it
CYCLE = 30
START = {dad: (.46, -.35), wind: (-.46, .15), lad: (.12, 1.15)}
PHO = (-.20, 2.45)
walk = Stroll(pho, (*PHO, 0), (PHO[0], PHO[1] - 6, 0), 1, 1.0, t0=1.2, go=False, stop=False)


def crawl(h, f):
    """Diagonal pairs; a hand or knee lies still on the belt for half the cycle."""
    x, y = START[h]
    i, J = list(START).index(h), h.joints
    spot = Vector((x, y - (RIDE + OWN) * f, 0))
    Wd = where(spot, 0)
    thigh = (Vector(J["shin.L"][0]) - Vector(J["thigh.L"][0])).length
    step = OWN * CYCLE
    phase = lambda k: (f / CYCLE + .31 * i + (0 if k == "L" else .5)) % 1
    def swing(p):                                                          # way ahead of the middle, height
        return (step / 2 * (1 - 4 * p), 0) if p < .5 else (step / 2 * (-1 + 2 * (p - .5) * 2), .06 * math.sin(2 * math.pi * (p - .5)))
    a, r = motion.idle(h, f, f / 24), Vector((.02 * math.sin(2 * math.pi * (f / CYCLE + .31 * i)), .35, -(J["thigh.L"][0][2] - thigh * .97 - .08)))
    a["hips"], a["spine"], a["chest"] = X(1.15), X(.86), X(.58)                 # turns count from standing, not from the bone before
    for sd, k in ((1, "L"), (-1, "R")):
        go, up = swing(phase("R" if k == "L" else "L"))
        a["thigh." + k], a["shin." + k], a["foot." + k] = (sd * .12, -go / thigh, -1), (sd * .05, 1, -.02 + up * 2), (sd * .05, .7, -1)
    a = look(h, a, r, Wd, Vector((.1, spot.y - 3.0, .75)), 1, 1.3, 0)
    front = Vector(h.pose(f, a, r)["arm.L"].translation).y
    for sd, k in ((1, "L"), (-1, "R")):
        go, up = swing(phase(k))
        a = reach(h, f, a, r, Wd, k, spot + Vector((sd * .21, front - .14 - go, .025 + up)), 1, (0, -1, -.12), (0, 0, -1), pole=(sd, .6, 0))
    return a, r, spot, 0


for f in span(want, STOP):
    for h in START:
        put(h, f, *crawl(h, f))
    a, r, spot, turn = walk.at(f)
    spot = Vector((PHO[0], PHO[1] - (RIDE + OWN) * f, 0))                 # shortcut: his soles slide a little, the others hide them
    a = look(pho, a, r, where(spot, turn), Vector((-.1, spot.y - 3, .7)), .7, .6, 0)
    put(pho, f, a, r, spot, turn)
    bowl = Vector((-.10, -1.55 - (RIDE + OWN) * f, .002))
    key(cup, f, location=bowl)
    steam.at(f, .8, (0, 0, .10), (0, .35, 1))
    key(slats, f, location=(0, -(RIDE * f % .25), 0))
    fall = min(max((f - SHUT + 9) / 9, 0), 1) ** 2
    key(hatch, f, rotation_euler=(math.radians(82) * (1 - fall), 0, 0))
    dark = ease(f, SHUT - 2, SHUT + 1)
    key(moon.data, f, energy=1100 * (1 - dark))
    key(lamp.data, f, energy=700 * (1 - .9 * ease(f, SHUT + 8, STOP - 4)))
    u = (f - 1) / STOP
    key(lamp, f, location=(.35, -4.2 - 2.85 * u, 1.30))
    shot(cam, f, (.05, -3.75 - 2.85 * u, 1.10), (0, -.6 - 2.85 * u, .54), 28)
primm.coat(lad, *((1, STOP - 1) if not want or "-" in want[0] else (int(want[0]), int(want[0]))))
pho.face.set(1, calm=0, happy=1)
for h, f in ((dad, 30), (lad, 44), (dad, 84)):
    motion.blink(h.face, f)
render(out, STOP - 1, [("board/music/two_dark", 1, .30), ("board/fx/belt", 1, .55), ("fx/hall", 1, .10), ("board/fx/wind", 1, .15, SHUT), ("board/fx/hatch", SHUT - 4, .9)], want)
