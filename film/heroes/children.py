"""Six schoolchildren for the bus windows, the advert and the hall (01a, 06c, 14h, 14i) and two state inspectors in dark coats (13-16).
Simple people from shared parts, as the guests in sets/hall.py, but with a skeleton: they stand, walk, sit and wave like every hero.

    kid = children.build(n)                 n 0..5, 1.2 m: red hoodie, girl with a yellow band, curls, blue cap, blond ponytail, two buns
    kid = children.build(n, uniform=True)   the same child in the red school sweater with a white collar of the advert
    woman, man = children.inspectors()      1.7 m; each holds a folder under the left arm (h.folder: hide it, or move it to another hand with things.give)

    h.pose(frame, children.cheer(h, seconds, up="R" / "L" / "LR" / "", lean=0..1), Vector())   lean: out of the bus window
    h.pose(frame, children.carry(h, seconds), Vector())                                  inspector with the folder; carry(h, t, aims) keeps a walk's legs
    h.face.set(frame, unsure=1)             children: at rest a happy open mouth; unsure, blink, laugh (eyes shut)
    h.face.set(frame, shocked=1)            inspectors: at rest stern; shocked, blink
Hands are those of hands.py: hands.shape(h, "R", open=1). All of motion.py and mocap.Move work."""
import math

import bpy
import hands
import kit
import motion
from heroes.windman import clean_shadow
from kit import ball, hexc, oval, stroke, tube
from mathutils import Quaternion, Vector

CHILD = dict(hips=.56, waist=.64, ribs=.73, throat=.878, chin=.918, top=1.175, shoulder=(.096, .846), elbow=(.166, .706), wrist=(.226, .574), tip=(.262, .478),
             thigh=(.050, .575), knee=(.057, .320), ankle=(.061, .062), toe=.11, head=(1.040, 1.0), hand=.60,
             trunk=[(.515, .114, .092), (.60, .108, .086), (.72, .102, .078), (.81, .102, .072), (.855, .086, .058), (.885, .046, .044)],
             sleeve=.039, cuff=.031, leg=(.052, .043, .036))
ADULT = dict(hips=.90, waist=.98, ribs=1.10, throat=1.385, chin=1.465, top=1.735, shoulder=(.158, 1.355), elbow=(.226, 1.100), wrist=(.272, .862), tip=(.298, .690),
             thigh=(.080, .915), knee=(.090, .500), ankle=(.096, .085), toe=.17, head=(1.600, .97), hand=.92,
             trunk=[(.56, .182, .138), (.80, .164, .124), (1.00, .148, .110), (1.16, .160, .116), (1.31, .164, .104), (1.362, .130, .082), (1.405, .056, .054)],
             sleeve=.057, cuff=.044, leg=(.076, .060, .048))
#        skin       hair       top        second     trousers   hair shape, top shape
KIDS = [("#f0a868", "#54301f", "#d23c32", "#f3eee6", "#3f5078", "messy", "hoodie"), ("#f3b07a", "#7a4524", "#f0b92c", "#f3eee6", "#4a4668", "long", "tee"),
        ("#a8693f", "#2a201e", "#767883", "#dfe0e4", "#54433c", "curly", "hoodie"), ("#d98e4e", "#231f22", "#7a5aa0", "#e8e0f0", "#3b3b46", "cap", "tee"),
        ("#f5b98a", "#edb944", "#3f9a86", "#f3eee6", "#8f4a5a", "tail", "stripes"), ("#7d4a2e", "#231a1a", "#e2688c", "#ffe3ec", "#4a5a80", "buns", "tee")]


def _hair(cut, c, k):
    """Balls and tufts to melt together, round the head's middle c, sized by k; and pieces in another colour: (name, shape, colour)."""
    B = lambda x, y, z, *r: ball((x * k, c.y + y * k, c.z + z * k), tuple(q * k for q in (r if len(r) == 3 else r * 3)))
    tuft = lambda a, b, r: tube([(a[0] * k, c.y + a[1] * k, c.z + a[2] * k, r * k, r * k), (*((p + q) / 2 * k + o for p, q, o in zip(a, b, (0, c.y, c.z + .012 * k))), r * .75 * k, r * .75 * k), (b[0] * k, c.y + b[1] * k, c.z + b[2] * k, .004 * k, .004 * k)], 10, 10, (.3, .5, .8))
    cap, extra = [B(0, .026, .036, .122, .114, .108)], []
    nape = [B(0, .060, -.030, .098, .066, .080)]
    fringe = [tuft((x, -.070, .102), (x * 1.5 + dx, -.124, .050 + dz), .030) for x, dx, dz in ((-.062, -.004, .000), (-.022, -.014, .012), (.020, .016, .006), (.062, .006, .004))]
    if cut == "messy":
        spikes = [((-.06, .02, .11), (-.12, .00, .178)), ((.00, .02, .12), (.015, -.02, .192)), ((.05, .02, .11), (.115, .02, .172)), ((.09, .03, .06), (.166, .03, .098)), ((-.09, .03, .06), (-.166, .04, .088)),
                  ((.02, .09, .09), (.06, .16, .145)), ((-.04, .09, .08), (-.08, .165, .120)), ((.08, .06, .00), (.142, .09, .000)), ((-.08, .06, .00), (-.142, .09, .000)), ((0, .10, .0), (.01, .175, .02))]
        return cap + nape + fringe + [tuft(a, b, .042) for a, b in spikes], extra
    if cut == "long":
        a = [(math.cos(t) * .122 * k, c.y + .020 * k, c.z + (.030 + math.sin(t) * .117) * k, .008 * k, .017 * k) for t in [math.pi * i / 16 for i in range(17)]]
        extra = [("band", tube(a, 40, 10, (.2, 0, 1)), "#ffd23c")]
        return cap + nape + fringe + [tube([(s * .100 * k, c.y + .035 * k, c.z + .04 * k, .040 * k, .062 * k), (s * .112 * k, c.y + .045 * k, c.z - .07 * k, .040 * k, .062 * k), (s * .118 * k, c.y + .040 * k, c.z - .185 * k, .018 * k, .030 * k)], 16, 14) for s in (1, -1)] + [B(0, .085, -.085, .100, .052, .105)], extra
    if cut == "curly":
        spots = [(math.cos(a) * r, .035 + math.sin(a) * r * .9, z) for r, z, n in ((.112, .040, 11), (.086, .100, 8), (.035, .128, 4)) for a in [2 * math.pi * i / n + z * 9 for i in range(n)]]
        return cap + nape + [B(x, y, z, .043) for x, y, z in spots if z > .05 or y > -.04] + [B(x, -.098, .090, .036) for x in (-.058, 0, .058)], extra
    if cut == "cap":
        crown = kit.rings([[(q * k * math.cos(a), c.y + (.012 + q * math.sin(a)) * k, c.z + (.040 + z) * k) for a in (2 * math.pi * i / 40 for i in range(40))] for z, q in ((0, .127), (.004, .131), (.040, .130), (.072, .114), (.095, .084), (.106, .044), (.109, .006))])
        peak = kit.rings([[(x * w * k, c.y + y * k, c.z + (z + h - .020 * x * x) * k) for x, h in [(q / 8 - 1, 0) for q in range(17)] + [(1 - q / 8, .012) for q in range(17)]] for y, z, w in ((-.060, .062, .112), (-.120, .062, .104), (-.158, .056, .084), (-.180, .050, .054), (-.186, .048, .026))])
        extra = [("crown", crown, "#2f5fb4"), ("peak", peak, "#2f5fb4")]
        return [B(0, .026, .020, .118, .110, .090)] + nape + [B(s * .100, -.012, .012, .017, .030, .045) for s in (1, -1)], extra
    if cut == "tail":
        extra = [("ribbon", B(0, .148, .060, .036, .020, .036), "#d2333a")]
        return cap + nape + fringe + [tube([(0, c.y + .130 * k, c.z + .060 * k, .026 * k, .026 * k), (.02 * k, c.y + .195 * k, c.z + .050 * k, .046 * k, .042 * k), (.03 * k, c.y + .215 * k, c.z - .050 * k, .044 * k, .040 * k), (.02 * k, c.y + .190 * k, c.z - .150 * k, .008 * k, .008 * k)], 20, 14)], extra
    if cut == "buns":
        extra = [("bobble", tube([(s * .088 * k + math.cos(a) * .001, c.y + .035 * k, c.z + .122 * k, .036 * k, .036 * k), (s * .098 * k, c.y + .035 * k, c.z + .134 * k, .036 * k, .036 * k)], 6, 16), "#ffd23c") for s, a in ((1, 0), (-1, 0))]
        return cap + nape + [B(s * .118, .038, .160, .055) for s in (1, -1)] + [B(x, -.084, .078, .040, .030, .036) for x in (-.050, 0, .050)], extra
    if cut == "bob":
        return cap + nape + [tuft((-.03, -.075, .100), (-.112, -.095, .010), .034), tuft((-.02, -.075, .102), (.105, -.098, .022), .040)] + [B(s * .100, .026, -.030, .034, .072, .092) for s in (1, -1)] + [B(0, .078, -.040, .096, .050, .082)], extra
    return [B(s * .100, .040, -.018, .018, .050, .042) for s in (1, -1)] + [B(0, .092, -.030, .084, .032, .046)], extra              # bald


def _mouth(w, h, z, sag=.006, x=0):
    """Open mouth: nearly straight on top, round below."""
    top = [(x - w + 2 * w * i / 9, z - sag * math.sin(math.pi * i / 9)) for i in range(10)]
    return top + [(x + w * math.cos(math.pi * i / 19) , z - h * math.sin(math.pi * i / 19) ** .8) for i in range(1, 19)]


def _face(head, c, k, child):
    f = kit.Face(head)
    at = lambda pts: [(x * k, c.z + z * k) for x, z in pts]
    line = lambda pts, w, blunt=1.8: at(stroke(pts, w, blunt=blunt))
    ink, white = kit.INK, hexc("#fffaf0")
    for s, n in ((1, "L"), (-1, "R")):
        shut = line([(s * .021, -.002), (s * .042, .010), (s * .063, -.003)], .008)
        low = line([(s * .021, -.004), (s * .042, -.012), (s * .063, -.002)], .007)
        spot = at(oval(s * .042, -.006, .0004, .0004))
        if child:
            f.part("eye." + n, ink, 1, rest=at(oval(s * .042, .001, .0145, .0230)), blink=low, laugh=shut, unsure=at(oval(s * .042, .000, .0125, .0190)))
            f.part("glint." + n, white, 5, rest=at(oval(s * .042 + .005, .011, .0050, .0070)), blink=spot, laugh=spot, unsure=at(oval(s * .042 + .007, .007, .0042, .0055)))
            f.part("brow." + n, ink, 1, rest=line([(s * .022, .044), (s * .044, .053), (s * .066, .043)], .009), unsure=line([(s * .020, .054), (s * .044, .046), (s * .064, .032)], .009))
        else:
            f.part("white." + n, white, 1, rest=at(oval(s * .040, .003, .0165, .0085)), blink=low, shocked=at(oval(s * .040, .004, .0195, .0195)))
            f.part("eye." + n, ink, 5, rest=at(oval(s * .040, .003, .0088, .0085)), blink=low, shocked=at(oval(s * .040, .004, .0070, .0080)))
            f.part("lid." + n, ink, 7, rest=line([(s * .020, .008), (s * .040, .014), (s * .062, .009)], .006), blink=low, shocked=line([(s * .020, .017), (s * .040, .027), (s * .062, .017)], .005))
            f.part("brow." + n, ink, 1, rest=line([(s * .016, .028), (s * .040, .037), (s * .066, .034)], .010), shocked=line([(s * .018, .054), (s * .042, .060), (s * .066, .046)], .009))
    if child:
        small = line([(-.022, -.066), (-.006, -.058), (.010, -.064), (.024, -.059)], .008)
        point = at(oval(0, -.062, .0003, .0003))
        f.part("mouth", hexc("#6a1c22"), 1, rest=at(_mouth(.040, .046, -.034)), laugh=at(_mouth(.045, .056, -.030)), unsure=small)
        f.part("teeth", white, 5, rest=at(_mouth(.034, .010, -.0355, .004)), laugh=at(_mouth(.038, .011, -.0315, .004)), unsure=point)
        f.part("tongue", hexc("#e0705e"), 5, rest=at(oval(0, -.068, .0200, .0085)), laugh=at(oval(0, -.074, .0225, .0095)), unsure=point)
    else:
        f.part("mouth", hexc("#4c1a1c"), 1, rest=line([(-.026, -.061), (0, -.058), (.026, -.062)], .006), shocked=at(oval(0, -.064, .017, .020)))
    return f


def _figure(name, D, skin, hair, top, second, legs, cut, kind, adult=False):
    s2 = ((1, "L"), (-1, "R"))
    J = {"hips": ((0, 0, D["hips"]), (0, 0, D["waist"]), None), "spine": ((0, 0, D["waist"]), (0, 0, D["ribs"]), "hips"), "chest": ((0, 0, D["ribs"]), (0, .004, D["throat"]), "spine"),
         "neck": ((0, .004, D["throat"]), (0, 0, D["chin"]), "chest"), "head": ((0, 0, D["chin"]), (0, 0, D["top"]), "neck")}
    for s, k in s2:
        p = lambda n, y=0: (s * D[n][0], y, D[n][1])
        J["arm." + k], J["fore." + k], J["hand." + k] = (p("shoulder"), p("elbow"), "chest"), (p("elbow"), p("wrist", -.010), "arm." + k), (p("wrist", -.010), p("tip", -.020), "fore." + k)
        J["thigh." + k], J["shin." + k], J["foot." + k] = (p("thigh"), p("knee"), "hips"), (p("knee"), p("ankle", .012), "thigh." + k), (p("ankle", .012), (s * (D["ankle"][0] + .014), -D["toe"], .022), "shin." + k)
    grids = {k: hands.frame(J, k, (-s * .2, -1, 0), D["hand"], 1.12 if not adult else 1) for s, k in s2}
    for k, g in grids.items():
        hands.bones(J, k, g)
    h = kit.Hero(name, J)
    T = lambda n, c, **o: kit.toon(f"{name}.{n}", hexc(c), **o)
    inks, sl, cu = [], D["sleeve"], D["cuff"]

    def add(o, bones, sharp=.016, width=.0032 if not adult else .004, thick={}):
        h.skin(o, bones, sharp, thick)
        inks.append((o, width))
        return o
    flesh, vox = T("skin", skin), .005 if not adult else .007

    # Head.
    z, k = D["head"]
    c = Vector((0, -.004, z))
    B = lambda x, y, dz, *r: ball((x * k, c.y + y * k, c.z + dz * k), tuple(q * k for q in r))
    jaw = [B(0, -.026, -.056, .080, .082, .056)] if not adult else [B(0, -.026, -.070, .070, .078, .056), B(0, -.050, -.104, .038, .040, .026)]
    head = kit.blob("head", [B(0, 0, 0, .112, .116, .122), *jaw, B(0, -.118, -.022, .012, .014, .011) if not adult else B(0, -.116, -.022, .013, .022, .022), *[B(s * .112, .008, -.018, .016, .024, .032) for s in (1, -1)]], flesh, .0045, 4)
    kit.calm_light(head, 40, .25)
    add(head, ["head"], width=.0034 if not adult else .004)
    add(kit.mesh("neck", tube([(0, .008, D["throat"] - .05, .040 * k, .040 * k), (0, .004, c.z - .07 * k, .038 * k, .038 * k)], 10, 20), flesh), ["chest", "neck", "head"], .02, .003)
    locks, extra = _hair(cut, c, k)
    add(kit.blob("hair", locks, T("hair", hair), .0055, 2), ["head"])
    for n, g, col in extra:
        add(kit.mesh(n, g, T(n, col)), ["head"], width=.003)

    # Clothes.
    trunk = tube([(0, .004, a, rx, ry) for a, rx, ry in D["trunk"]], 40, 36)
    TH = {"hips": .085, "spine": .085, "chest": .085} if not adult else {"hips": .13, "spine": .13, "chest": .13}
    sleeves = [tube([(s * D["shoulder"][0] * .50, .003, D["shoulder"][1] - .020, sl * .72, sl * .72), (*(Vector(J["arm." + q][0]) + Vector((s * .004, 0, -.020))), sl, sl), (*J["fore." + q][0], sl * .90, sl * .90), (*Vector(J["fore." + q][0]).lerp(Vector(J["hand." + q][0]), .86), cu, cu)], 30, 20) for s, q in s2]
    if not adult and kind in ("tee", "stripes"):                                   # short sleeves
        sleeves = [tube([(s * D["shoulder"][0] * .50, .003, D["shoulder"][1] - .020, sl * .72, sl * .72), (*(Vector(J["arm." + q][0]) + Vector((s * .004, 0, -.020))), sl, sl), (*Vector(J["arm." + q][0]).lerp(Vector(J["arm." + q][1]), .72), sl * 1.02, sl * 1.02)], 20, 20) for s, q in s2]
    cloth = kit.toon(f"{name}.cloth", hexc(top), zone=hexc(second)) if kind == "stripes" else T("cloth", top)
    shirt = kit.blob("cloth", [trunk, *sleeves], cloth, vox, 5)
    kit.calm_light(shirt, 40)
    if kind == "stripes":
        kit.attribute(shirt, "zone", lambda x, y, z: math.sin(z * 2 * math.pi / .062) - .25 if abs(x) < .112 else -1)
    limb = [b + q for b in ("arm.", "fore.") for q in "LR"]
    add(shirt, ["hips", "spine", "chest", *limb] + (["thigh.L", "thigh.R"] if adult else []), .018, thick={**TH, **({"thigh.L": .05, "thigh.R": .05} if adult else {})})
    on = kit.Face(shirt)
    on.skin.parent = h.rig
    draw = []
    if kind == "uniform":
        zc = D["throat"]
        draw = [on.part(f"collar{s}", hexc("#fbf7ef"), 4 + 2 * (s > 0), rest=dense([(s * .002, zc - .034), (s * .030, zc - .078), (s * .062, zc - .030), (s * .040, zc - .002)])) for s in (1, -1)]
    if kind == "hoodie":
        ring = [(math.sin(a) * .070, .012 - math.cos(a) * .060 + .016, D["throat"] - .020 + .022 * (1 - math.cos(a)) / 2, .022 + .012 * (1 - math.cos(a)) / 2, .020) for a in [2 * math.pi * i / 24 for i in range(25)]]
        add(kit.mesh("hood", tube(ring, 60, 14, (0, .3, 1)), T("hood", top)), ["chest"], width=.003)
        draw = [on.part(f"string{s}", hexc(second), 1, rest=stroke([(s * .022, D["throat"] - .045), (s * .026, D["throat"] - .080), (s * .024, D["throat"] - .115)], .008)) for s in (1, -1)]
    if kind == "coat":
        zc = D["throat"]
        draw = [on.part("shirt", hexc("#f3eee6"), 2, rest=dense([(-.046, zc - .004), (.046, zc - .004), (.004, zc - .190), (-.004, zc - .190)]))]
        draw.append(on.part("tie", hexc(second), 5, rest=dense([(-.013, zc - .012), (.013, zc - .012), (.015, zc - .120), (0, zc - .165), (-.015, zc - .120)])))
        draw += [on.part(f"lapel{s}", hexc("#33353f"), 8, rest=dense([(s * .046, zc - .006), (s * .078, zc - .040), (s * .066, zc - .080), (s * .078, zc - .090), (s * .010, zc - .215), (s * .002, zc - .200)])) for s in (1, -1)]
        draw.append(on.part("front", kit.INK, 1, rest=stroke([(.004, zc - .205), (.006, .95), (.008, .680)], .006, blunt=4)))
        draw += [on.part(f"button{i}", kit.INK, 2, rest=oval(.030, zc - .240 - i * .105, .0085, .0085)) for i in range(3)]
        draw += [on.part(f"flap{s}", kit.INK, 1, rest=stroke([(s * .060, .905), (s * .125, .915)], .007, blunt=4)) for s in (1, -1)]
    for o in draw:
        h.skin(o, ["hips", "spine", "chest"], .018, TH)
    if adult:
        collar = [(math.sin(a) * .066, .010 - math.cos(a) * .058, D["throat"] - .012 + .022 * (1 - math.cos(a)) / 2, .024, .012) for a in [math.pi * (.22 + 1.56 * i / 24) for i in range(25)]]
        add(kit.mesh("collar", tube(collar, 50, 12, (0, 0, 1)), T("collar", top)), ["chest"], width=.0035)

    # Legs, shoes, arms and hands.
    a, b, e = D["leg"]
    pants = kit.blob("legs", [tube([(s * D["thigh"][0], .002, D["hips"] + (.02 if not adult else -.02), a, a * 1.05), (*J["shin." + q][0], b, b), (*(Vector(J["foot." + q][0]) + Vector((0, 0, .015))), e, e)], 30, 20) for s, q in s2]
                     + [ball((0, .003, D["hips"] + .005), (D["trunk"][0][1] * .94, D["trunk"][0][2] * .95, .05) if not adult else (.13, .09, .08))], T("legs", legs), vox, 5)
    kit.calm_light(pants, 30)
    add(pants, ["hips"] + [n + q for n in ("thigh.", "shin.") for q in "LR"], .02, thick={"hips": .03})
    for s, q in s2:
        x, t = J["foot." + q][1][0], D["toe"]
        add(kit.blob("shoe." + q, [ball((x - s * .008, -t * .34, .036 if not adult else .042), (.036 + .010 * adult, t * .80, .036 if not adult else .040)), ball((x - s * .010, .012, .045), (.034 + .006 * adult, .042, .042))], T("shoe" + q, "#c94a3a" if not adult and kind != "uniform" else "#262227"), vox, 3), ["foot." + q], width=.003)
        g = Vector(J["fore." + q][0])
        w = Vector(J["hand." + q][0])
        start = g.lerp(w, .60) if len(sleeves) and (adult or kind not in ("tee", "stripes")) else Vector(J["arm." + q][0]).lerp(g, .45)
        r = .0265 * (1 if not adult else 1.35)
        fore = tube([(*start, r * 1.02, r * 1.02), *([(*g, r * 1.04, r * 1.04)] if (start - g).length > .06 and start.z > g.z else []), (*g.lerp(w, .75), r * .88, r * .84), (*w, r * .80, r * .70)], 24, 18)
        add(kit.blob("forearm." + q, [fore, *hands.palm(grids[q])], flesh, .0042 if not adult else .005, 4), ["arm." + q, "fore." + q, "hand." + q], .014, .003)
        hands.build(h, lambda o, bones, sharp=.004, width=.0022: add(o, bones, sharp, width), q, grids[q], flesh, .0022)

    h.face = _face(head, c, k, not adult)
    for o in h.face.parts.values():
        h.skin(o, ["head"])
    for o, w in inks:
        kit.ink_outline(o, w)
        n = o.name.split(".")[0]
        if n in ("cloth", "legs", "head"):
            clean_shadow(o, .010)
        elif n != "hair":
            o.visible_shadow = False
    return h


def dense(corners, m=28):
    """m points along a polygon, so that it bends with the cloth."""
    n = len(corners)
    return [tuple(a + (b - a) * (t % 1) for a, b in zip(corners[int(t) % n], corners[(int(t) + 1) % n])) for t in (i * n / m for i in range(m))]


def build(n=0, uniform=False):
    skin, hair, top, second, legs, cut, kind = KIDS[n]
    if uniform:
        top, legs, kind = "#a92c33", "#3b3b46", "uniform"
    return _figure(f"child{n}", CHILD, skin, hair, top, second, legs, cut, kind)


def inspectors():
    """Woman and man, in this order."""
    import things
    out = []
    for name, *look in (("inspector0", "#e2a06a", "#2c2224", "#4b4d5c", "#7a3038", "#33333d", "bob"), ("inspector1", "#f0a868", "#6b6462", "#454754", "#35549a", "#2f2f39", "bald")):
        h = _figure(name, ADULT, *look, "coat", adult=True)
        h.folder = things.folder(name + ".folder")
        things.give(h, h.folder, "L", "under")
        out.append(h)
    return out


def cheer(h, t, up="R", lean=0.0):
    """Aims for one moment: standing, breathing, with one arm or both waving over the head. lean 0..1 bends out of a window."""
    a = motion.idle(h, 1, t)
    bob = math.sin(t * 7)
    a["spine"], a["chest"], a["neck"] = Quaternion((1, 0, 0), .30 * lean), Quaternion((1, 0, 0), .55 * lean + .03 * bob), Quaternion((1, 0, 0), .40 * lean)
    a["head"] = Quaternion((0, 1, 0), .10 * math.sin(t * 3.5)) @ Quaternion((1, 0, 0), .10 * lean)
    for s, k in ((1, "L"), (-1, "R")):
        if k in up:
            swing = .42 * math.sin(t * 9 + (k == "L"))
            a["arm." + k], a["fore." + k] = Vector((s * .75, -.25, .85)), Vector((s * (.12 + swing), -.22, 1))
            hands.shape(h, k, open=1)
            a = motion.wrist(h, a, k, Vector((s * (.10 + swing * 1.5), -.16, 1)), (0, -1, 0))
        elif lean:                                                                 # the other hand rests on the sill
            a["arm." + k], a["fore." + k] = Vector((s * .45, -.55, -1)), Vector((-s * .20, -1, .22))
            a = motion.wrist(h, a, k, Vector((-s * .3, -1, -.05)), (0, 0, -1))
    return a


def carry(h, t, aims=None):
    """The left arm holds the folder against the side; everything else comes from `aims` or stands still."""
    a = dict(aims or motion.idle(h, 1, t))
    body = a["chest"] if isinstance(a["chest"], Quaternion) else Quaternion()
    a["arm.L"], a["fore.L"] = body @ Vector((.24, .10, -1)), body @ Vector((-.05, -.60, -.80))
    hands.shape(h, "L", hold=1)
    return motion.wrist(h, a, "L", body @ Vector((-.12, -.55, -.85)), body @ Vector((-1, 0, .1)))
