"""Extras of scene 3: passers-by in winter clothes, people without coats, a small dog, sitting."""
import math

import bpy
import kit
from heroes import children
from kit import ball, hexc, tube
from mathutils import Quaternion, Vector

#          skin       hair       coat       tie        trousers   hair    hat        scarf
COATS = [("#f3b07a", "#6b3a20", "#a92f3b", "#a92f3b", "#4a4668", "bob", "#f3eee6", "#f7e9cf"), ("#d98e4e", "#231f22", "#c98a22", "#c98a22", "#3f4660", "bald", "#2f3f66", "#2f7f86"),
         ("#a8693f", "#2a201e", "#3f5f8c", "#3f5f8c", "#3a3440", "bob", "#8a4f9c", "#f0b92c"), ("#f5b98a", "#6b6462", "#4d7a5c", "#4d7a5c", "#54433c", "bald", "#8f3b3b", "#d2432f")]


def walker(n):
    """A grown-up in a long coat with a woollen hat and a scarf."""
    skin, hair, coat, tie, legs, cut, hat, scarf = COATS[n]
    h = children._figure(f"walker{n}", children.ADULT, skin, hair, coat, tie, legs, cut, "coat", adult=True)
    loop = lambda z, r: [(r * math.cos(a), .008 + r * 1.02 * math.sin(a), z) for a in (math.tau * i / 36 for i in range(36))]
    parts = [("hat", kit.rings([loop(z, r) for z, r in ((1.628, .110), (1.625, .134), (1.672, .136), (1.676, .128), (1.720, .124), (1.755, .100), (1.778, .060), (1.786, .010))]), hat, "head"),
             ("bobble", ball((0, .008, 1.800), (.034, .034, .032)), scarf, "head"),
             ("scarf", tube([(.082 * math.sin(a), .004 - .078 * math.cos(a), 1.425 + .012 * math.sin(a * 2), .040, .030) for a in (math.tau * i / 24 for i in range(25))], 60, 14, (0, 0, 1)), scarf, "chest"),
             ("scarf end", tube([(.045, -.088, 1.41, .034, .014), (.055, -.130, 1.30, .036, .012), (.060, -.128, 1.14, .038, .010)], 16, 14), scarf, "chest")]
    for name, geo, colour, bone in parts:
        o = kit.mesh(name, geo, kit.toon(f"walker{n}.{name}", hexc(colour)))
        h.skin(o, [bone])
        kit.ink_outline(o, .004)
        o.visible_shadow = False
    return h


def adult(name, skin, hair, top, legs, cut):
    """The same people at home, in a plain jumper."""
    return children._figure(name, children.ADULT, skin, hair, top, top, legs, cut, "tee", adult=True)


def seated(h, aims, seat=.46):
    """Turns standing aims into sitting on a chair. Returns (aims, root)."""
    J = h.joints
    drop = J["thigh.L"][0][2] - seat - (.075 if J["hips"][0][2] > .8 else .05)
    a = dict(aims)
    for s, k in ((1, "L"), (-1, "R")):
        a["thigh." + k], a["shin." + k], a["foot." + k] = (s * .10, -1, -.03), (s * .02, -.10, -1), (s * .1, -1, -.15)
    return a, Vector((0, 0, -drop))


class Dog:
    """A small white terrier with brown patches, .34 m high at the back; faces -Y like everybody."""

    def __init__(self):
        white, brown, black, red = (kit.toon("dog." + n, hexc(c), hexc(d)) for n, c, d in (("white", "#fbf3e6", "#b9b4cc"), ("brown", "#b5652c", "#74391d"), ("black", "#2a2024", "#17111a"), ("red", "#d2432f", "#8f2a26")))
        e = lambda name, at, up=None: self._empty(name, at, up)
        self.root = e("dog", (0, 0, 0))
        self.body = e("dog.body", (0, 0, .26), self.root)
        self.head = e("dog.head", (0, -.17, .10), self.body)
        self.tail = e("dog.tail", (0, .175, .05), self.body)
        self.legs = [e(f"dog.leg{i}", (x, y, -.03), self.body) for i, (x, y) in enumerate(((.048, -.12), (-.048, -.12), (.048, .13), (-.048, .13)))]

        def add(up, geo, mat, ink=.0035, parts=False):
            o = kit.blob("dog.part", geo, mat, .006, 5) if parts else kit.mesh("dog.part", geo, mat)
            o.parent = up
            kit.ink_outline(o, ink)
        add(self.body, [ball((0, -.09, .01), (.078, .11, .088)), ball((0, .08, .015), (.070, .12, .076)), tube([(0, -.13, .04, .05, .05), (0, -.185, .11, .044, .044)], 10, 16)], white, parts=True)
        add(self.body, ball((.012, .085, .040), (.068, .085, .062)), brown, .003)
        add(self.body, tube([(.050 * math.cos(a), -.160 + .034 * math.sin(a), .078 + .030 * math.sin(a), .013, .013) for a in (math.tau * i / 20 for i in range(21))], 40, 10, (0, .7, .7)), red, .0025)
        add(self.head, [ball((0, -.02, .05), (.068, .070, .064)), ball((0, -.095, .030), (.034, .058, .030))], white, parts=True)
        add(self.head, ball((.034, -.026, .068), (.040, .052, .046)), brown, .0025)
        add(self.head, ball((0, -.153, .042), (.015, .012, .012)), black, .002)
        for s in (1, -1):
            add(self.head, tube([(s * .045, .00, .100, .024, .010), (s * .078, -.012, .100, .026, .010), (s * .092, -.030, .050, .006, .006)], 12, 12, (0, 1, 0)), brown, .003)
            add(self.head, ball((s * .030, -.082, .070), (.010, .008, .013)), black, 0.0005)
        add(self.tail, tube([(0, 0, 0, .018, .018), (0, .055, .05, .015, .015), (0, .06, .12, .006, .006)], 12, 12), white)
        for i, l in enumerate(self.legs):
            add(l, [tube([(0, 0, .02, .034, .040), (0, .012 if i > 1 else 0, -.09, .021, .023), (0, 0, -.19, .018, .018)], 14, 14), ball((0, -.014, -.208), (.024, .032, .020))], white, .003, parts=True)

    def _empty(self, name, at, up=None):
        o = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(o)
        o.location, o.parent = at, up
        return o

    def at(self, f, place, turn, step=0.0, stride=0.0, nose=0.0, look=0.0, wag=1.0, crouch=0.0):
        """step: metres walked, stride 0..1 how much the legs swing, nose: radians the head goes down, crouch 0..1: play bow."""
        def key(o, **k):
            for n, v in k.items():
                setattr(o, n, v)
                o.keyframe_insert(n, frame=f)
        key(self.root, location=place, rotation_euler=(0, 0, turn))
        p = step / .34 * math.tau
        key(self.body, location=(0, 0, .245 + .010 * stride * abs(math.sin(p)) - .05 * crouch), rotation_euler=(.30 * crouch, 0, 0))
        key(self.head, rotation_euler=(nose, .18 * math.sin(f * .13), look))
        key(self.tail, rotation_euler=(0, .55 * wag * math.sin(f * .95), 0))
        for i, l in enumerate(self.legs):
            key(l, rotation_euler=(.55 * stride * math.sin(p + (0, math.pi, math.pi, 0)[i]) - (.75 * crouch if i < 2 else .30 * crouch), 0, 0))
