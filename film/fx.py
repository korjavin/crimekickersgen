"""Effects. Every effect is an object with at(frame, number, ...): call it for each frame, it sets the keys. At 0 nothing is seen and heroes look as built.
Make effects after everything they touch is built (primm.coat, windman.hold, the place), Sight last of all. fx/clips.py shows each one at work.

    Phase(hero, wall=(point, normal))      .at(f, amount, tips=0, near=0)     see-through and glowing blue: all of him, only the fingertips, only near the wall.
                                                                               stutter(f, start, length) gives the numbers of a try that fails.
    Frost(hero, hand="L", frame=1)         .at(f, amount)                     white crust runs from that hand over the body; icicles hang down as he stands on `frame`
    Steam(size, reach)                     .at(f, strength, point, way)       comic puffs from a point: bowl, manhole, hot hero. The point may move.
    Cloud(centre, size)                    .at(f, amount)                     a big cloud that hides somebody
    Wind(paths, width)                     .at(f, amount)                     pale lines that flow along paths: around(...) things, storm(...) from the fan. wind.root moves them
    Sight(keep=[heroes])                   .at(f, amount, reach, centre, wipe, steam)  the place in black with glowing lines, seen within `reach` metres of centre, wiped within `wipe` metres of steam
    Twin(a, b, light=False)                .at(f, one, camera)                1: one huge shape, 0: two heroes, threads between them. light: shape of light instead of black
    Pour(start, end)                       .at(f, head, tail)                 a stream of soup with noodles; head and tail 0..1 say how far it has come, and where it ends
    Flood(point, way, wide, long)          .at(f, front, level)               a wave of soup over the floor: front 0..1 of its way, level in metres
    Burst(point, kind)                     .at(f, age, camera)                "soup", "snow", "dust" or "stars" fly off, age 0..1
    Snow(centre, size)                     .at(f, amount)                     falling snow

Set the render size before making Phase or Sight: their glow is sized to it. Phase draws the scene twice (once without the hero), so its shots take about twice as long. Phase and Sight add a soft glow in the compositor."""
import math
import random
from types import SimpleNamespace

import bpy
import kit
import numpy as np
from kit import ball, hexc, smoothstep
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree
from spark import clear

GHOST, LINE, WINDY, SOUP, SOUP_D = "#1f8fe8", "#7fe0ff", "#c9efff", "#f08a24", "#b9500f"


def _key(o, f, **fields):
    for k, v in fields.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


def _still(o):
    o.visible_shadow = False
    return o


def _join(geos):
    v, f = [], []
    for pv, pf in geos:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += [tuple(p) for p in pv]
    return v, f


def _ink(o, width):
    kit.ink_outline(o, width)
    c = bpy.data.objects[o.name + ".ink"]
    c.parent, c.matrix_parent_inverse, c.matrix_basis = o, Matrix(), Matrix()
    return o


def _once(name, make):
    return bpy.data.materials.get(name) or make(name)


# ---------- changing the look of what is already there ----------

class _Wash:
    """A colour change spliced into materials. rule(tools, colour, ink, dial) returns (colour, see-through 0..1 or None, glow colour or None);
    dial(name) is a number that key() sets for all materials at once."""

    def __init__(self, name, rule):
        self.tree = g = bpy.data.node_groups.new(name, "ShaderNodeTree")
        for n, way, kind in (("Color", "INPUT", "Color"), ("Ink", "INPUT", "Float"), ("Color", "OUTPUT", "Color"), ("See", "OUTPUT", "Float"), ("Glow", "OUTPUT", "Color")):
            g.interface.new_socket(n, in_out=way, socket_type="NodeSocket" + kind)
        a, b = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
        self.dials = {}

        def dial(n):
            if n not in self.dials:
                self.dials[n] = g.nodes.new("ShaderNodeValue")
                self.dials[n].outputs[0].default_value = 0
            return self.dials[n].outputs[0]
        out = rule(kit._tools(SimpleNamespace(node_tree=g)), a.outputs[0], a.outputs[1], dial)
        self.sees = out[1] is not None or out[2] is not None
        for i, s in enumerate(out):
            if s is not None:
                g.links.new(s, b.inputs[i])

    def key(self, f, **numbers):
        for k, v in numbers.items():
            s = self.dials[k].outputs[0]
            s.default_value = v
            s.keyframe_insert("default_value", frame=f)

    def splice(self, m):
        N, L = m.node_tree.nodes, m.node_tree.links
        ink = m.name.split(".fx")[0].split(".0")[0] in ("ink", "edge")
        node = lines = None
        for x in [n for n in N if n.type == "MIX" and n.inputs[0].is_linked and not n.inputs[7].is_linked]:      # lines that kit.toon draws on the surface
            if all(abs(a - b) < 1e-4 for a, b in zip(x.inputs[7].default_value, kit.INK)):
                here = x.inputs[0].links[0].from_socket
                lines = kit._tools(m)[1]("MAXIMUM", lines, here) if lines else here
        for e in [n for n in N if n.type == "EMISSION"]:
            node = N.new("ShaderNodeGroup")
            node.node_tree = self.tree
            s = e.inputs[0]
            if s.is_linked:
                L.new(s.links[0].from_socket, node.inputs[0])
            else:
                node.inputs[0].default_value = s.default_value
            node.inputs[1].default_value = float(ink)
            if lines:
                L.new(lines, node.inputs[1])
            L.new(node.outputs[0], s)
        if node and self.sees and m.surface_render_method != "BLENDED":
            for aov, i, into in (("fx_see", 1, "Value"), ("fx_glow", 2, "Color")):
                n = N.new("ShaderNodeOutputAOV")
                n.aov_name = aov
                L.new(node.outputs[i], n.inputs[into])
        return m


def _family(hero):
    return [o for o in hero.rig.children_recursive if o.type == "MESH"]


def _own(objects, tag):
    """Materials of their own for these objects, so that a change does not reach anybody else."""
    new = {}
    for o in objects:
        for s in o.material_slots:
            if s.material:
                m = new.get(s.material)
                if not m:
                    m = new[s.material] = s.material.copy()
                    m.name = f"{s.material.name}.fx.{tag}"
                s.link, s.material = "OBJECT", m
    return list(new.values())


def _attribute(o, name, values):
    if name not in o.data.attributes:
        o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.asarray(values, np.float32))


def _compositor():
    """Finished picture = scene + see-through * (scene without ghosts) + soft glow. Returns the collection that the second drawing leaves out."""
    s = bpy.context.scene
    if s.compositing_node_group:
        return
    for name, kind in (("fx_see", "VALUE"), ("fx_glow", "COLOR")):
        a = s.view_layers[0].aovs.add()
        a.name, a.type = name, kind
    g = s.compositing_node_group = bpy.data.node_groups.new("fx", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = g.nodes, g.links
    front, out, blur, add = N.new("CompositorNodeRLayers"), N.new("NodeGroupOutput"), N.new("CompositorNodeBlur"), N.new("ShaderNodeVectorMath")
    front.name, add.name = "front", "add"
    front.layer = s.view_layers[0].name
    size = s.render.resolution_x / 1280 * 9
    blur.inputs["Size"].default_value = (size, size)
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = (1.4, 1.4, 1.4)
    L.new(front.outputs["fx_glow"], blur.inputs["Image"])
    L.new(blur.outputs[0], add.inputs[0])
    L.new(front.outputs["Image"], add.inputs[2])
    L.new(add.outputs[0], out.inputs[0])


def _ghosts(objects):
    """These may be seen through: the scene is also drawn without them."""
    s = bpy.context.scene
    _compositor()
    c = bpy.data.collections.get("fx.ghosts")
    if not c:
        c = bpy.data.collections.new("fx.ghosts")
        s.collection.children.link(c)
        back = s.view_layers.new("fx.behind")
        back.layer_collection.children["fx.ghosts"].exclude = True
        N, L = s.compositing_node_group.nodes, s.compositing_node_group.links
        behind, more = N.new("CompositorNodeRLayers"), N.new("ShaderNodeVectorMath")
        behind.layer, more.operation = back.name, "MULTIPLY_ADD"
        L.new(N["front"].outputs["fx_see"], more.inputs[0])
        L.new(behind.outputs["Image"], more.inputs[1])
        L.new(N["front"].outputs["Image"], more.inputs[2])
        L.new(more.outputs[0], N["add"].inputs[2])
    for o in objects:
        for old in list(o.users_collection):
            if not old.name.startswith("light."):               # those only say which lamp lights what
                old.objects.unlink(o)
        if o.name not in c.objects:
            c.objects.link(o)


# ---------- 1. phasing ----------

class Phase:
    """wall: (point, normal) of the face he comes out of, normal toward him. fade: metres in front of it over which `near` wears off."""

    def __init__(self, hero, wall=None, fade=.45):
        J = hero.joints
        ends = [Vector(J[b][1]) for b in J if b[:-3] in ("index", "middle", "ring", "pinky", "thumb") and b[-3] == "2"]
        parts = _family(hero)
        for o in parts:
            finger = any(g.name[:-3] in ("index", "middle", "ring", "pinky", "thumb") for g in o.vertex_groups)
            _attribute(o, "fx.tip", [min((v.co - e).length for e in ends) if finger and ends else 9 for v in o.data.vertices])

        def rule(tools, colour, ink, dial):
            node, op, mix, attr = tools
            soft = lambda x, a, b: node("ShaderNodeMapRange", x, a, b, 0, 1, interpolation_type="SMOOTHSTEP")
            tip = op("MULTIPLY", op("MINIMUM", op("MULTIPLY", dial("tips"), 4), 1), op("SUBTRACT", 1, soft(op("SUBTRACT", attr("fx.tip"), op("MULTIPLY", dial("tips"), .045)), 0, .02)))
            see, cut = dial("amount"), 0
            if wall:
                n = Vector(wall[1]).normalized()
                far = op("SUBTRACT", node("ShaderNodeVectorMath", node("ShaderNodeNewGeometry", all_outputs=True)["Position"], tuple(n), operation="DOT_PRODUCT", all_outputs=True)["Value"], Vector(wall[0]).dot(n))
                see = op("MAXIMUM", see, op("MULTIPLY", dial("near"), op("SUBTRACT", 1, soft(far, .03, fade))))
                flat = node("ShaderNodeVectorMath", node("ShaderNodeNewGeometry", all_outputs=True)["Normal"], tuple(n), operation="DOT_PRODUCT", all_outputs=True)["Value"]
                cut = op("MULTIPLY", op("MULTIPLY", op("LESS_THAN", op("ABSOLUTE", far), .016), op("LESS_THAN", op("ABSOLUTE", flat), .8)), op("GREATER_THAN", see, .02))
            glass = op("MULTIPLY", see, .42)                                       # how much of the place shows through
            rim = op("GREATER_THAN", node("ShaderNodeLayerWeight", .5, all_outputs=True)["Facing"], .72)
            blue = mix(op("MULTIPLY", rim, .55), hexc(GHOST), hexc(LINE))
            body = mix(op("MULTIPLY", see, .58), colour, blue)
            body = mix(op("MULTIPLY", tip, .9), body, hexc("#36b6ff"))
            some = op("MAXIMUM", see, tip)
            line = op("MAXIMUM", ink, cut)
            clear_ = op("MULTIPLY", glass, op("SUBTRACT", 1, line))
            body = mix(clear_, body, (0, 0, 0))
            shown = mix(op("MULTIPLY", line, some), body, hexc(LINE))
            shown = mix(cut, shown, hexc("#d8f7ff")) if wall else shown
            return shown, clear_, mix(op("MULTIPLY", op("MAXIMUM", line, op("MULTIPLY", tip, .6)), some), (0, 0, 0), hexc("#2a9cff"))
        self.wash = _Wash("fx.phase", rule)
        for m in _own(parts, "phase"):
            self.wash.splice(m)
        _ghosts(parts)
        self.wall = wall

    def at(self, frame, amount, tips=0.0, near=0.0):
        self.wash.key(frame, amount=amount, tips=tips, **({"near": near} if self.wall else {}))


def stutter(f, start, length):
    """0..1 for a try that fails: three flashes, each weaker and shorter, then nothing."""
    u = (f - start) / length
    for a, b, high in ((0, .34, 1), (.42, .66, .62), (.74, .90, .32)):
        if a < u < b:
            v = (u - a) / (b - a)
            return high * smoothstep(v * 5) * (1 - smoothstep((v - .45) / .55)) * (.86 + .14 * math.sin(f * 2.6))
    return 0.0


# ---------- 2. frost ----------

class Frost:
    def __init__(self, hero, hand="L", frame=1, icicles=70, seed=2):
        J, k = hero.joints, hand
        shoulder, elbow, wrist, tip = (Vector(p) for p in (J["arm." + k][0], J["fore." + k][0], J["hand." + k][0], J["hand." + k][1]))
        chain = [(tip, wrist), (wrist, elbow), (elbow, shoulder)]
        gone = [0]
        for a, b in chain:
            gone.append(gone[-1] + (b - a).length)
        limb = {n for n in J if n.endswith("." + k) and n.split(".")[0].rstrip("012") in ("arm", "fore", "hand", "index", "middle", "ring", "pinky", "thumb")}

        def way(p, on):
            """How far the frost has to creep to p: along the arm, then out from the shoulder. on: how much p belongs to the arm."""
            best = min(((p - a.lerp(b, t)).length, g + t * (b - a).length) for (a, b), g in zip(chain, gone) for t in [min(1, max(0, (p - a).dot(b - a) / (b - a).length_squared))])[1]
            return on * best + (1 - on) * (gone[-1] + (p - shoulder).length)
        parts = _family(hero)
        paths = {}
        for o in parts:
            if o.data in paths:
                continue
            mine = {g.index for g in o.vertex_groups if g.name in limb}
            skip = {g.index for g in o.vertex_groups if g.name == "ink"}
            rows = []
            for v in o.data.vertices:
                w = sum(g.weight for g in v.groups if g.group not in skip)
                rows.append(way(v.co, sum(g.weight for g in v.groups if g.group in mine) / w if w else 0))
            paths[o.data] = rows
        far = max(max(r) for r in paths.values() if r)
        for me, rows in paths.items():
            jag = [.055 * abs(noise.noise(v.co * 14)) + .02 * noise.noise(v.co * 45) for v in me.vertices]
            holder = SimpleNamespace(data=me)
            _attribute(holder, "fx.frost", [.05 + .87 * r / far + j for r, j in zip(rows, jag)])
            _attribute(holder, "fx.rime", [noise.noise(v.co * 17 + Vector((3, 1, 7))) + .5 * noise.noise(v.co * 40) for v in me.vertices])
        dark = "#93a9dc"

        def rule(tools, colour, ink, dial):
            node, op, mix, attr = tools
            on = op("SUBTRACT", dial("amount"), attr("fx.frost"))
            lit = mix(op("GREATER_THAN", attr("fx.rime"), .20), hexc("#f6f9ff"), hexc("#d3e0fa"))
            lit = mix(op("GREATER_THAN", attr("fx.rime"), .52), lit, hexc("#a3baea"))
            if kit.NIGHT:
                white = kit._night(node, op, mix, lit)
            else:
                level = node("ShaderNodeRGBToBW", node("ShaderNodeShaderToRGB", node("ShaderNodeBsdfDiffuse", (1, 1, 1, 1))))
                white = mix(op("GREATER_THAN", level, .30), hexc(dark), lit)
            white = mix(.12, white, colour)                                       # a print still shows a little
            white = mix(op("LESS_THAN", on, .012), white, hexc("#4b69b8"))         # the hard edge of the crust
            white = mix(ink, white, hexc("#2c3d74"))
            return mix(op("GREATER_THAN", on, 0), colour, white), None, None
        self.wash = _Wash("fx.frost", rule)
        # Outline shells must not measure light: where they touch the skin (roots of fingers) EEVEE would then draw them black.
        self.shell = _Wash("fx.frost.ink", lambda tools, colour, ink, dial: (tools[2](tools[1]("GREATER_THAN", tools[1]("SUBTRACT", dial("amount"), tools[3]("fx.frost")), 0), colour, hexc("#2c3d74")), None, None))
        for m in _own(parts, "frost"):
            (self.shell if m.name.startswith("ink") else self.wash).splice(m)
            if m.surface_render_method == "BLENDED":                               # glass turns white, the face behind it is just seen
                node, op, mix, attr = kit._tools(m)
                out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
                g = node("ShaderNodeGroup", all_outputs=True, node_tree=self.wash.tree)
                g[0].node.inputs[0].default_value = (*hexc("#dfe9fb"), 1)
                dial = node("ShaderNodeGroup", all_outputs=True, node_tree=self._dial())
                white = op("MULTIPLY", op("GREATER_THAN", op("SUBTRACT", dial[0], attr("fx.frost")), 0), .74)
                old = out.inputs[0].links[0].from_socket
                m.node_tree.links.new(node("ShaderNodeMixShader", white, old, node("ShaderNodeEmission", g[0])), out.inputs[0])
        self.keys = self._icicles(hero, frame, icicles, random.Random(seed)) if icicles else []

    def _dial(self):
        """The same number for use outside the wash."""
        self.level = g = bpy.data.node_groups.new("fx.frost.level", "ShaderNodeTree")
        g.interface.new_socket("Level", in_out="OUTPUT", socket_type="NodeSocketFloat")
        self.value = g.nodes.new("ShaderNodeValue")
        self.value.outputs[0].default_value = 0
        g.links.new(self.value.outputs[0], g.nodes.new("NodeGroupOutput").inputs[0])
        return g

    def _icicles(self, hero, frame, count, rnd):
        """Cones that hang straight down from the undersides of the pose, then follow the bones."""
        s = bpy.context.scene
        now = s.frame_current
        s.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        spots, solid, home = [], [], hero.rig.matrix_world.inverted()
        for o in _family(hero):
            if o.name.endswith(".ink") or len(o.data.vertices) < 150 or o.hide_render:
                continue
            me = o.evaluated_get(dg).data
            T = home @ o.matrix_world
            if len(me.vertices) != len(o.data.vertices):
                continue
            solid.append(([T @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
            if o.data.materials[0].surface_render_method == "BLENDED":
                continue
            names = [g.name for g in o.vertex_groups]
            order = o.data.attributes["fx.frost"].data
            for v in me.vertices:
                p, n = T @ v.co, (T.to_3x3() @ v.normal).normalized()
                if n.z < -.35 and p.z > .16 and rnd.random() < .5:
                    best = max((g for g in o.data.vertices[v.index].groups if names[g.group] in hero.rest), key=lambda g: g.weight, default=None)
                    if best:
                        spots.append((p, n, names[best.group], order[v.index].value))
        tree = BVHTree.FromPolygons(*_join(solid))
        rnd.shuffle(spots)
        taken = []
        for p, n, bone, order in spots:
            if len(taken) >= count:
                break
            if all((p - q[0]).length > .052 for q in taken) and not tree.ray_cast(p + Vector((0, 0, -.006)), Vector((0, 0, -1)), .13)[0]:
                taken.append((p, n, bone, order, rnd.uniform(.035, .06) if rnd.random() < .6 else rnd.uniform(.07, .115)))
        hold = {b.name: hero.rig.pose.bones[b.name].matrix.copy() for b in hero.rig.data.bones}
        long, small, faces, groups, late = [], [], [], [], []
        for p, n, bone, order, size in taken:
            back = hero.rest[bone] @ hold[bone].inverted()
            i, r, root = len(long), .006 + size * .085, p - n * .004
            for z, k_ in ((.006, 1), (-size * .45, .62), (-size, .04)):
                for a in range(7):
                    long.append(back @ (root + Vector((r * k_ * math.cos(a * math.tau / 7), r * k_ * math.sin(a * math.tau / 7), z))))
                    small.append(back @ (p - n * .012))
                    groups.append(bone)
                    late.append(order)
            faces += [(i + q * 7 + a, i + q * 7 + (a + 1) % 7, i + q * 7 + 7 + (a + 1) % 7, i + q * 7 + 7 + a) for q in (0, 1) for a in range(7)]
            faces += [tuple(range(i, i + 7))[::-1], tuple(range(i + 14, i + 21))]
        s.frame_set(now)
        if not long:
            return []
        o = _still(kit.mesh("fx.icicles", (long, faces), kit.toon("fx.icicle", hexc("#eef5ff"), hexc("#a9bfeb"))))
        for bone in set(groups):
            o.vertex_groups.new(name=bone).add([i for i, g in enumerate(groups) if g == bone], 1, "REPLACE")
        o.parent = hero.rig
        o.shape_key_add(name="none").data.foreach_set("co", [c for p in small for c in p])
        keys = []
        for i in range(8):
            pick = [min(7, max(0, int(x * 8))) == i for x in late]
            if any(pick):
                k = o.shape_key_add(name=f"grow{i}")
                k.data.foreach_set("co", [c for a, b, w in zip(long, small, pick) for c in (a if w else b)])
                keys.append((k, (i + 1) / 8))
        o.modifiers.new("rig", "ARMATURE").object = hero.rig
        kit.ink_outline(o, .0035)
        self.ice = [o, bpy.data.objects[o.name + ".ink"]]
        return keys

    def at(self, frame, amount):
        for w in (self.wash, self.shell):
            w.key(frame, amount=amount * 1.06)
        if hasattr(self, "value"):
            self.value.outputs[0].default_value = amount * 1.06
            self.value.outputs[0].keyframe_insert("default_value", frame=frame)
        for k, start in self.keys:
            _key(k, frame, value=smoothstep((amount * 1.12 - start) / .12))
        for o in self.ice if self.keys else ():
            _key(o, frame, hide_render=amount <= 0)


# ---------- 3. steam ----------

def _puffs(name, count, seed, white="#ffffff", shade="#b7c9ee"):
    """Lobed comic puffs about 1 m across, three shapes that are used again and again."""
    m = _once("fx.puff." + white, lambda n: kit.toon(n, hexc(white), hexc(shade)))
    shapes = []
    for i in range(3):
        key = f"fx.puff{i}{white}"
        if key not in bpy.data.objects:
            rnd = random.Random(i + 5)
            lobes = [ball((0, 0, 0), (.33, .33, .30))]
            for j in range(9):
                a, up = j * 2.4 + rnd.random() * .5, rnd.uniform(-.55, .85)
                d, r = .27 * math.sqrt(1 - up * up * .8), rnd.uniform(.15, .23)
                lobes.append(ball((d * math.cos(a), d * math.sin(a), .27 * up), (r, r, r)))
            o = kit.blob(key, lobes, m, .035, 2)
            kit.calm_light(o, 5)
            _still(o).hide_render = True
        shapes.append(bpy.data.objects[key])
    out = []
    for i in range(count):
        o = shapes[(i + seed) % 3].copy()
        o.name, o.hide_render, o.rotation_mode = f"fx.{name}.{i}", False, "XYZ"
        bpy.context.collection.objects.link(o)
        out.append(_ink(o, .016))
    return out


def _hide(o, f, size):
    """Scale with keys; nothing at all when it is tiny."""
    size = size if size > .004 else 0
    _key(o, f, scale=(size,) * 3)
    for x in (o, *o.children):
        _key(x, f, hide_render=size == 0)


class Steam:
    """size: metres across a grown puff, reach: metres it travels, life: frames it lives."""

    def __init__(self, size=.3, reach=1.2, life=40, count=14, spread=.22, seed=0, name="steam"):
        self.size, self.reach, self.life, self.spread, self.past = size, reach, life, spread, {}
        self.puffs = _puffs(name, count, seed)
        self.seed = seed

    def at(self, frame, strength, point, way=(0, 0, 1)):
        self.past[frame] = (strength, Vector(point), Vector(way).normalized())
        for i, o in enumerate(self.puffs):
            turn, age = divmod(frame / self.life + i / len(self.puffs), 1)
            born = frame - age * self.life                                        # a puff keeps the place and force of its birth
            power, p, w = self.past[max((f for f in self.past if f <= born), default=min(self.past))]
            rnd = random.Random(f"{self.seed} {i} {turn}")
            side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            side -= side.dot(w) * w
            curl = side.cross(w) * math.sin(age * 5 + i) * .25
            gone = 1 - (1 - age) ** 1.7
            o.location = p + (w * gone + (side + curl) * self.spread * age) * self.reach * (.45 + .55 * power) + Vector((0, 0, .12 * age * age * self.reach))
            o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6) + age * rnd.choice((-1, 1)))
            for k in ("location", "rotation_euler"):
                o.keyframe_insert(k, frame=frame)
            _hide(o, frame, self.size * min(1, power * 1.5) * (.3 + .85 * math.sqrt(age)) * smoothstep(age / .1) * smoothstep((1 - age) / .4) * rnd.uniform(.75, 1.15) if power > 0 else 0)


class Cloud:
    """centre: middle of the cloud, size: its half widths (x, y, z), puff: metres across one puff."""

    def __init__(self, centre, size=(.9, .7, 1.0), puff=.75, count=46, seed=1, name="cloud"):
        rnd, self.puffs, self.spots = random.Random(seed), _puffs(name, count, seed), []
        self.centre, self.puff = Vector(centre), puff
        for i, o in enumerate(self.puffs):
            z = 1 - 2 * (i + .5) / count                                          # evenly over a ball, most of them near its skin
            a, r = i * 2.39996, rnd.uniform(.62, 1)
            d = math.sqrt(1 - z * z)
            self.spots.append((Vector((d * math.cos(a) * size[0], d * math.sin(a) * size[1], z * size[2])) * r, rnd.uniform(.75, 1.25), rnd.uniform(0, 6)))
            o.rotation_euler = [rnd.uniform(0, 6) for _ in range(3)]

    def at(self, frame, amount, centre=None):
        c = Vector(centre) if centre else self.centre
        for o, (p, big, phase) in zip(self.puffs, self.spots):
            t = frame / 24
            drift = Vector((math.sin(t * .8 + phase), math.cos(t * .7 + phase), .6 * math.sin(t * 1.1 + 2 * phase))) * .07 * self.puff
            _key(o, frame, location=c + p * (.8 + .2 * amount) + drift)
            _hide(o, frame, self.puff * big * smoothstep(amount * 1.6 - .6 * phase / 6) * (1 + .07 * math.sin(t * 2.2 + phase)))


# ---------- 4. wind ----------

def around(centre, radius=.9, low=.2, high=1.9, count=5, turns=.8, seed=0, flat=1.0):
    """Paths that sweep round something standing at `centre`."""
    rnd, c, out = random.Random(seed), Vector(centre), []
    for i in range(count):
        a, r, z, s = rnd.uniform(0, 6.3), radius * rnd.uniform(.85, 1.35), low + (high - low) * (i + .5) / count, rnd.choice((1, 1, -1))
        n, rise = 40, rnd.uniform(-.2, .3)
        out.append([c + Vector((r * (1 + .5 * u * u) * math.cos(a + s * turns * math.tau * u), flat * r * (1 + .5 * u * u) * math.sin(a + s * turns * math.tau * u), z + rise * u + .07 * math.sin(u * 7 + i))) for u in np.linspace(0, 1, n)])
    return out


def stream(points, count=4, spread=.3, seed=0):
    """Paths beside each other through `points`: wind along a street, over a car, along a wall."""
    rnd, p = random.Random(seed), kit.smooth([tuple(q) for q in points], 50)
    out = []
    for i in range(count):
        o, ph = Vector([rnd.uniform(-spread, spread) for _ in range(3)]), rnd.uniform(0, 6)
        out.append([Vector(q) + o + Vector((0, 0, .25 * spread * math.sin(u * .22 + ph))) for u, q in enumerate(p)])
    return out


def storm(start, end, spread=.9, count=22, seed=0):
    """Paths of a gale from the fan at `start` that widens toward `end`; some lines end in a curl."""
    rnd, a, b = random.Random(seed), Vector(start), Vector(end)
    d = b - a
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    out = []
    for i in range(count):
        t, r, ph = i * 2.39996, math.sqrt((i + .5) / count), rnd.uniform(0, 6)
        off = side * math.cos(t) * r + up * math.sin(t) * r * .8
        n = 56
        pts = [a + d * u + off * (.2 + (spread - .2) * u ** .8) + (side * math.sin(u * 9 + ph) + up * math.cos(u * 8 + ph)) * .09 * u * spread for u in np.linspace(0, 1, n)]
        if i % 3 == 0:
            q, w = rnd.uniform(.16, .3) * spread, d.normalized()
            lift = up * (1 if math.sin(t) >= 0 else -1)
            pts += [pts[-1] + w * q * math.sin(v) * (1 - v / 9) + lift * q * (1 - math.cos(v) * (1 - v / 9)) for v in np.linspace(.2, 5.2, 26)]
        out.append(pts)
    return out


class Wind:
    """width: metres of the thickest place of a line, speed: ways per second, long: part of the way that is lit at once."""

    def __init__(self, paths, width=.022, speed=.55, long=.55, seed=0, color=WINDY, halo="#6cc8f5", name="wind"):
        rnd = random.Random(seed)
        self.speed, self.root = speed, bpy.data.objects.new(f"fx.{name}", None)
        bpy.context.collection.objects.link(self.root)
        taper = bpy.data.curves.new("fx.taper", "CURVE")
        t = taper.splines.new("POLY")
        t.points.add(20)
        for i, p in enumerate(t.points):
            u = i / 20
            p.co = (u, math.sin(math.pi * u ** .75) ** .8 + .002, 0, 1)
        self.taper = bpy.data.objects.new("fx.taper", taper)
        bpy.context.collection.objects.link(self.taper)
        looks = ((1, _once("fx.wind." + color, lambda n: kit.flat(n, hexc(color), glow=True))), (2.6, _once("fx.halo." + halo, lambda n: clear(n, halo, .28))))
        self.lines = []
        for i, path in enumerate(paths):
            phase, thick, part = rnd.random(), width / 2 * rnd.uniform(.6, 1.2), long * rnd.uniform(.7, 1.2)
            for k, m in looks:
                c = bpy.data.curves.new(f"fx.{name}.{i}", "CURVE")
                c.dimensions, c.bevel_resolution, c.bevel_factor_mapping_start, c.bevel_factor_mapping_end = "3D", 2, "SPLINE", "SPLINE"
                c.taper_object, c.use_map_taper = self.taper, True
                s = c.splines.new("POLY")
                s.points.add(len(path) - 1)
                for p, q in zip(s.points, path):
                    p.co = (*q, 1)
                c.materials.append(m)
                o = _still(bpy.data.objects.new(f"fx.{name}.{i}", c))
                o.parent = self.root
                bpy.context.collection.objects.link(o)
                self.lines.append((o, phase, thick * k, part))

    def at(self, frame, amount):
        for o, phase, thick, part in self.lines:
            u = (frame / 24 * self.speed + phase) % 1
            head = u * (1 + part)
            a, b = min(max(head - part, 0), 1), min(max(head, 0), 1)
            show = amount > 0 and b - a > .01
            _key(o.data, frame, bevel_factor_start=a, bevel_factor_end=max(b, a + .001), bevel_depth=thick * min(1, amount) * smoothstep((b - a) / part * 2.5))
            _key(o, frame, hide_render=not show)


class Breath(Wind):
    """A curl of air at a mouth, about .3 long; shaky=True: jagged, that person lies. at(frame, amount, *mouth(hero, M, W)) on every frame."""

    def __init__(self, shaky=False, size=1.0, seed=0, name="breath"):
        def calm(i):                                                       # out, up, and round like a fern
            line = [Vector((0, -.17 * v, .03 * v * v + .012 * i * v)) for v in (x / 9 for x in range(10))]
            turn = [(1.45 * math.pi * x / 14, .055 * (1 - .55 * x / 14)) for x in range(1, 15)]
            return [p * size for p in line + [Vector((0, -.17 - r * math.sin(t), .03 + .055 + .012 * i - r * math.cos(t))) for t, r in turn]]
        jag = lambda i: [Vector((0, -.34 * v, .06 * v + .045 * i * v + (.034 if j % 2 else -.034) * min(1, 5 * v))) * size for j, v in enumerate(x / 16 for x in range(17))]
        super().__init__([(jag if shaky else calm)(i) for i in (-1, 0, 1)], .012 * size, .8 if shaky else .45, .8, seed, name=name)

    def at(self, frame, amount, point=None, turn=0.0):
        super().at(frame, amount)
        if point is not None:
            _key(self.root, frame, location=point, rotation_euler=(0, 0, turn))


def mouth(hero, M, W, off=.05, aside=1.1):
    """aside: the curl blows that much to the side, so that a camera in front of the face sees its shape and not its end (- : other side).
    Returns (place just before the lips, turn about z) in the room, from the bones M and the hero's space W that s09_common.put returns."""
    head = W @ M["head"] @ hero.rig.data.bones["head"].matrix_local.inverted()
    way = head.to_3x3() @ Vector((0, -1, 0))
    o = hero.face.parts["mouth"]
    corners = [Vector(v.co) for v in o.data.vertices]
    return head @ (sum(corners, Vector()) / len(corners)) + way.normalized() * off, math.atan2(way.x, -way.y) + aside


class Thread(Wind):
    """One thin thread of air along points in the room. at(frame, head, tail=0): the part of the way (0..1) that is there; it trembles a little."""

    def __init__(self, points, width=.016, name="thread"):
        super().__init__([[Vector(p) for p in points]], width, name=name)

    def at(self, frame, head, tail=0.0):
        for i, (o, _, thick, _) in enumerate(self.lines):
            _key(o.data, frame, bevel_factor_start=min(tail, .999), bevel_factor_end=max(head, tail + .001), bevel_depth=thick * (1 + .18 * math.sin(frame * .9)))
            _key(o, frame, hide_render=head - tail < .002)


# ---------- 5. what Windman sees ----------

class Sight:
    """keep: heroes (or objects) that stay as they are. Everything named fx.* stays too: steam is white, wind is blue."""

    def __init__(self, keep=(), dim=26):
        mine = [o for h in keep for o in ([h, *h.children_recursive] if isinstance(h, bpy.types.Object) else _family(h)) if o.type == "MESH"]
        own = set(_own(mine, "keep"))

        def rule(tools, colour, ink, dial):
            node, op, mix, attr = tools
            at = node("ShaderNodeNewGeometry", all_outputs=True)["Position"]
            gap = lambda n: node("ShaderNodeVectorMath", at, node("ShaderNodeCombineXYZ", dial(n + "x"), dial(n + "y"), dial(n + "z")), operation="DISTANCE", all_outputs=True)["Value"]
            soft = lambda x, a, b: node("ShaderNodeMapRange", x, a, b, 0, 1, interpolation_type="SMOOTHSTEP")
            near = op("SUBTRACT", 1, soft(op("SUBTRACT", gap("a"), dial("reach")), -1.2, 0))
            kept = soft(op("SUBTRACT", gap("w"), dial("wipe")), 0, .9)
            eye = node("ShaderNodeCameraData", all_outputs=True)["View Distance"]
            deep = op("POWER", .5, op("DIVIDE", eye, dim))                         # far lines are dimmer, or the end of a street is one bright knot
            line = op("MULTIPLY", op("MULTIPLY", ink, near), op("MULTIPLY", kept, deep))
            return mix(dial("amount"), colour, mix(line, (0, 0, 0), hexc("#6fd2ff"))), None, mix(op("MULTIPLY", line, dial("amount")), (0, 0, 0), hexc("#1d86e8"))
        self.wash = _Wash("fx.sight", rule)
        for m in bpy.data.materials:
            if m.use_nodes and m not in own and not m.name.startswith("fx."):
                self.wash.splice(m)
        w = bpy.context.scene.world.node_tree
        self.dark = w.nodes.new("ShaderNodeValue")
        self.dark.outputs[0].default_value = 0
        for b in [n for n in w.nodes if n.type == "BACKGROUND"]:
            m = w.nodes.new("ShaderNodeMix")
            m.data_type = "RGBA"
            m.inputs[6].default_value, m.inputs[7].default_value = b.inputs[0].default_value, (0, 0, 0, 1)
            if b.inputs[0].is_linked:
                w.links.new(b.inputs[0].links[0].from_socket, m.inputs[6])
            w.links.new(self.dark.outputs[0], m.inputs[0])
            w.links.new(m.outputs[2], b.inputs[0])
        _compositor()

    def at(self, frame, amount, reach=999, centre=(0, 0, 0), wipe=0.0, steam=(0, 0, 0)):
        """reach: lines are seen up to so many metres from `centre`. wipe: none are seen within so many metres of `steam`."""
        self.wash.key(frame, amount=amount, reach=reach, wipe=wipe if wipe > 0 else -9, **dict(zip(("ax", "ay", "az"), centre)), **dict(zip(("wx", "wy", "wz"), steam)))
        self.dark.outputs[0].default_value = amount
        self.dark.outputs[0].keyframe_insert("default_value", frame=frame)


# ---------- 6. one becomes two ----------

HALF = [(0, 3.30), (.20, 3.28), (.33, 3.16), (.37, 2.98), (.30, 2.78), (.42, 2.70), (.74, 2.78), (1.10, 2.72), (1.36, 2.50), (1.44, 2.20), (1.34, 2.02), (1.50, 1.72), (1.56, 1.40), (1.50, 1.12),
        (1.36, .98), (1.18, 1.00), (1.08, 1.16), (1.12, 1.42), (1.02, 1.74), (.92, 1.86), (.82, 1.50), (.74, 1.32), (.86, 1.06), (.92, .62), (.90, .30), (1.02, .06), (1.00, 0), (.18, 0), (.16, .12), (.12, .52), (.06, .76), (0, .84)]
CRACK = [(0, .84), (-.10, 1.20), (.09, 1.55), (-.07, 1.80), (.11, 2.06), (-.08, 2.34), (.07, 2.62), (-.06, 2.90), (.05, 3.10), (0, 3.30)]


class Twin:
    """a, b: two heroes. The scene moves them; at one = 1 they should stand close together, so that the huge shape covers them."""

    def __init__(self, a, b, light=False, height=3.3, threads=9, seed=3):
        self.pair, self.light = (a, b), light
        tint = hexc("#ffd99a") if light else (.004, .004, .006)

        def rule(tools, colour, ink, dial):
            node, op, mix, attr = tools
            if light:
                return mix(op("MAXIMUM", op("MULTIPLY", dial("amount"), .55), op("MULTIPLY", ink, dial("amount"))), colour, mix(ink, tint, hexc("#fff3d0"))), None, mix(op("MULTIPLY", ink, dial("amount")), (0, 0, 0), hexc("#ff9a2a"))
            return mix(dial("amount"), colour, tint), None, None
        self.wash = _Wash("fx.twin", rule)
        for m in _own(_family(a) + _family(b), "twin"):
            self.wash.splice(m)
        if light:
            _compositor()
        k = height / 3.3
        shape = clear("fx.twin.shape", "#ffb84a", .26) if light else kit.flat("fx.twin.shape", tint, glow=True)
        hot, warm = kit.flat("fx.twin.hot", hexc("#fff6d8"), glow=True), clear("fx.twin.warm", "#ffb52e", .5)
        self.halves = []
        for s in (-1, 1):
            rim = [(s * x * k, z * k) for x, z in HALF] + [(x * k, z * k) for x, z in CRACK[1:-1]]
            o = _still(kit.mesh("fx.twin.half", ([(x, 0, z) for x, z in rim], [tuple(range(len(rim)))]), shape, False))
            for pts, m, r in (([*rim, rim[0]] if light else [(x * k, z * k) for x, z in CRACK], hot, .016 if light else .022), ([*rim, rim[0]] if light else [(x * k, z * k) for x, z in CRACK], warm, .05)):
                e = self._line("fx.twin.edge", [(x, -.02, z) for x, z in pts], r, m)
                e.parent = o
            self.halves.append(o)
        self.rims = {e.data: e.data.bevel_depth for o in self.halves for e in o.children}
        self.veil = next((n.inputs[0] for n in shape.node_tree.nodes if n.type == "MIX_SHADER"), None)
        rnd = random.Random(seed)
        self.threads = []
        for i in range(threads):
            n, amp, ph = 40, rnd.uniform(.05, .17), rnd.uniform(0, 6)
            pts = [(u, amp * math.sin(math.pi * u) * math.sin(u * 6 + ph), amp * math.sin(math.pi * u) * math.cos(u * 8 + ph)) for u in np.linspace(0, 1, n)]
            pair = [self._line("fx.twin.thread", pts, r, m) for r, m in ((.006, hot), (.018, warm))]
            self.threads.append((pair, rnd.uniform(.35, 1.0), rnd.uniform(.35, 1.0), rnd.uniform(.5, 1.6) * rnd.choice((-1, 1)), ph))
        self.depth = {t.data: t.data.bevel_depth for pair, *_ in self.threads for t in pair}

    @staticmethod
    def _line(name, pts, r, m):
        c = bpy.data.curves.new(name, "CURVE")
        c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 2
        s = c.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (*q, 1)
        c.materials.append(m)
        o = _still(bpy.data.objects.new(name, c))
        bpy.context.collection.objects.link(o)
        return o

    def at(self, frame, one, camera, tall=1.75):
        """Call it after the rigs of both heroes and the camera are set for this frame."""
        A, B = (h.rig.location.copy() for h in self.pair)
        mid = (A + B) / 2
        ahead = (mid - camera.location) * Vector((1, 1, 0))
        ahead.normalize()
        right = Vector((ahead.y, -ahead.x, 0))
        if (B - A).dot(right) < 0:
            A, B = B, A
        turn = math.atan2(right.y, right.x)
        go = 1 - smoothstep((one - .12) / .80)                                    # 0: whole, 1: gone into the two
        self.wash.key(frame, amount=smoothstep((one - .10) / .45) if not self.light else smoothstep(one * 1.3))
        if self.light:                                                            # light fades in at almost full size, a black shape shrinks into the heroes
            self.veil.default_value = .30 * (1 - go)
            self.veil.keyframe_insert("default_value", frame=frame)
            for c, r in self.rims.items():
                _key(c, frame, bevel_depth=r * (1 - go))
        for o, s, hero in zip(self.halves, (-1, 1), (A, B)):
            size = 1 - (.18 if self.light else .72) * go ** 1.6
            spot = mid.lerp(hero, go) + ahead * .45 + Vector((0, 0, 0 if self.light else .55 * go ** 2))
            _key(o, frame, location=spot + right * s * .02 * (one < 1), rotation_euler=(0, s * .10 * math.sin(math.pi * go), turn), scale=(size,) * 3)
            for x in (o, *o.children):
                _key(x, frame, hide_render=one <= .12 or (x != o and one >= 1 and not self.light))
        pull = smoothstep(one * 5) * (1 if self.light else smoothstep((1 - one) * 8))
        for pair, za, zb, speed, ph in self.threads:
            p, q = A + Vector((0, 0, za * tall * .85)) - ahead * .16, B + Vector((0, 0, zb * tall * .85)) - ahead * .16
            d = q - p
            face = Vector((1, 0, 0)).rotation_difference(d) @ Quaternion((1, 0, 0), frame / 24 * speed + ph)
            for t in pair:
                t.rotation_mode = "QUATERNION"
                _key(t, frame, location=p, rotation_quaternion=face, scale=(max(d.length, .01), 1, 1), hide_render=pull <= 0)
                _key(t.data, frame, bevel_depth=self.depth[t.data] * pull)


# ---------- 7. soup, snow, dust, stars ----------

class Pour:
    """A stream that leaves `start` along `way` and falls to `end`."""

    def __init__(self, start, end, thick=.022, way=(0, 0, 0), noodles=4, seed=0):
        a, b, w, rnd = Vector(start), Vector(end), Vector(way), random.Random(seed)
        path = [a + (b - a) * u * Vector((1, 1, 0)) + Vector((0, 0, (b.z - a.z) * u * u)) + w * u * (1 - u) for u in np.linspace(0, 1, 40)]
        soup = _once("fx.soup", lambda n: kit.toon(n, hexc(SOUP), hexc(SOUP_D)))
        dough = _once("fx.noodle", lambda n: kit.toon(n, hexc("#ffdc7a"), hexc("#e2a03a")))
        if not bpy.data.materials.get("ink"):                                      # made by the first outline
            _ink(_still(kit.mesh("fx.none", ball((0, 0, -90), (.01,) * 3), soup)), .001)
        ink = bpy.data.materials["ink"]
        self.lines = []
        for r, m in ((thick, soup), (thick + .006, ink)):
            self.lines.append(Twin._line("fx.pour", path, r, m))
        for i in range(noodles):
            ph, out = rnd.uniform(0, 6), thick * .85
            wavy = [p + Vector((out * math.cos(ph + u * .33), out * math.sin(ph + u * .33), 0)) for u, p in enumerate(path)]
            for r, m in ((thick * .24, dough), (thick * .24 + .004, ink)):
                self.lines.append(Twin._line("fx.pour.noodle", wavy, r, m))
        for o in self.lines:
            o.data.bevel_factor_mapping_start = o.data.bevel_factor_mapping_end = "SPLINE"
            o.data.use_fill_caps = True

    def at(self, frame, head, tail=0.0):
        for o in self.lines:
            a, b = min(max(tail, 0), 1), min(max(head, 0), 1)
            _key(o.data, frame, bevel_factor_start=a, bevel_factor_end=max(b, a + .001))
            _key(o, frame, hide_render=b - a < .004)


class Flood:
    """The wave starts at `point` on the floor and runs along `way`; wide and long in metres."""

    def __init__(self, point, way=(0, -1, 0), wide=4.0, long=5.0, noodles=16, seed=0):
        rnd, nu, nv = random.Random(seed), 90, 80
        self.long = long
        lobe = lambda v: 1 - .07 * abs(math.sin(v * 9.5 + 1)) - .05 * math.sin(v * 4.2) - .22 * v ** 4

        def lay(u, v, up=0.0):
            """u 0..1 along the way, v -1..1 across: a point on the flat soup, height 0..1."""
            edge = max(0, 1 - max(u, 0) ** 5) ** .6 * max(0, 1 - abs(v) ** 6) ** .6
            return Vector((u * lobe(v), v * wide / 2 * (1 - .05 * math.sin(u * 11) ** 2), edge * (1 + .45 * math.exp(-((u - .84) / .10) ** 2)) + .02 + up))
        grid = [lay(u, v) for u in np.linspace(0, 1, nu) ** .8 for v in np.linspace(-1, 1, nv)]
        quads = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
        soup = kit.toon("fx.flood", hexc(SOUP), hexc(SOUP_D), zone=hexc("#ffc76a"), zone_shade=hexc("#e58a35"))
        dough = _once("fx.noodle", lambda n: kit.toon(n, hexc("#ffdc7a"), hexc("#e2a03a")))
        body = kit.mesh("fx.flood", (grid, quads), soup)
        kit.attribute(body, "zone", lambda x, y, z: .055 - abs(noise.noise(Vector((x * 3.4 + .5 * math.sin(y * 2), y * 1.5, seed))) - .12))
        food = []
        for _ in range(noodles):
            u, v, a = rnd.uniform(.08, .86), rnd.uniform(-.86, .86), rnd.uniform(0, 3)
            path = [lay(u + .5 * t * math.cos(a) * .3, v + .3 * t * math.sin(a) + .03 * math.sin(t * 9 + a)) for t in np.linspace(-.5, .5, 16)]
            food.append((path, .02))
        self.food = []
        for path, r in food:                                                      # as thick as `long` and `level` make it, so x and z are undone here
            food_v, food_f = kit.tube([(p.x * long, p.y, 0, r, r) for p in path], 24, 8, (0, 0, 1))
            self.food.append(([(x / long, y, max(path, key=lambda p: p.z).z + z / .3) for x, y, z in food_v], food_f))
        strands = kit.mesh("fx.flood.noodles", _join(self.food), dough)
        self.root = bpy.data.objects.new("fx.flood.root", None)
        bpy.context.collection.objects.link(self.root)
        w = Vector(way)
        self.root.location, self.root.rotation_euler.z = point, math.atan2(w.y, w.x)
        self.keys = []
        for o in (body, strands):
            _still(o).parent = self.root
            o.shape_key_add(name="still")
            for name, fn in (("cos", math.cos), ("sin", math.sin)):               # two standing waves make a running one
                k = o.shape_key_add(name=name)
                k.slider_min = -1
                k.data.foreach_set("co", [c for v in o.data.vertices for c in (v.co.x, v.co.y, v.co.z + .16 * min(1, max(0, v.co.z * 1.5)) * fn(v.co.x * 17 + .9 * math.sin(v.co.y * 2.1)))])
                self.keys.append((k, fn))
            _ink(o, .007)

    def at(self, frame, front, level=.3):
        t = frame / 24 * 5.5
        for k, fn in self.keys:
            _key(k, frame, value=fn(t))
        _key(self.root, frame, scale=(max(front, .001) * self.long, 1, max(level, .001)))
        for o in self.root.children_recursive:
            _key(o, frame, hide_render=front <= 0 or level <= 0)


class Burst:
    """way: main direction, speed: metres per second at the start, seconds: how long the whole flight takes."""

    def __init__(self, point, kind="stars", way=(0, 0, 1), count=None, size=None, speed=None, seconds=None, seed=0):
        self.kind, self.point = kind, Vector(point)
        count, self.size, speed, self.seconds = (x if x is not None else y for x, y in zip((count, size, speed, seconds), {"soup": (22, .035, 2.4, .8), "snow": (26, .05, 2.2, .75), "dust": (12, .34, .9, .9), "stars": (7, .11, 1.3, .9)}[kind]))
        rnd, w = random.Random(seed), Vector(way).normalized()
        if kind == "dust":
            self.bits = _puffs("dust", count, seed, "#ece6da", "#b9b0a6")
        else:
            self.bits = []
            for i in range(count):
                if kind == "stars":
                    m = _once("fx.star", lambda n: kit.flat(n, hexc("#ffd42e"), glow=True))
                    rim = [((1 if j % 2 == 0 else .45) * math.sin(math.pi * j / 5), (1 if j % 2 == 0 else .45) * math.cos(math.pi * j / 5)) for j in range(10)]
                    o = kit.mesh(f"fx.star{i}", ([(x, y, z) for y in (-.12, .12) for x, z in rim], [tuple(range(10)), tuple(range(19, 9, -1))] + [(j, (j + 1) % 10, 10 + (j + 1) % 10, 10 + j) for j in range(10)]), m, False)
                    ink = _still(kit.mesh(f"fx.star{i}.rim", ([(x * 1.28, .0, z * 1.28) for x, z in rim], [tuple(range(10))]), _once("fx.star.ink", lambda n: kit.flat(n, kit.INK, glow=True)), False))
                    ink.parent = o
                else:
                    m = _once("fx.soup", lambda n: kit.toon(n, hexc(SOUP), hexc(SOUP_D))) if kind == "soup" else _once("fx.snowball", lambda n: kit.toon(n, hexc("#ffffff"), hexc("#b3c3ea")))
                    o = _ink(kit.mesh(f"fx.{kind}{i}", ball((0, 0, 0), (.75, .75, 1.35) if kind == "soup" else (.9, .75, .6)), m), .14)
                self.bits.append(_still(o))
        self.fly = []
        for i in range(count):
            a, up = i * 2.39996, rnd.uniform(.15, 1)
            side = Vector((math.cos(a), math.sin(a), rnd.uniform(-.2, .5)))
            side = (side - side.dot(w) * w * .8).normalized()
            self.fly.append(((side * (1.1 - .6 * up) + w * up) * speed * rnd.uniform(.6, 1.15), rnd.uniform(.6, 1.2), rnd.uniform(0, 6)))

    def at(self, frame, age, camera=None, point=None):
        age = min(max(age, 0), 1)
        t, p0 = age * self.seconds, Vector(point) if point else self.point
        fall = {"soup": 9.8, "snow": 7.5, "dust": -.25, "stars": 1.2}[self.kind]
        for o, (v, big, ph) in zip(self.bits, self.fly):
            slow = t if self.kind in ("soup", "snow") else self.seconds * (1 - (1 - age) ** 2.4) / 2
            o.location = p0 + v * slow - Vector((0, 0, fall * t * t / 2))
            o.rotation_mode = "QUATERNION"
            if self.kind == "stars" and camera:
                o.rotation_quaternion = (camera.location - o.location).to_track_quat("-Y", "Z") @ Quaternion((0, 1, 0), ph + 2.5 * age)
            elif self.kind == "soup":
                o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v - Vector((0, 0, fall * t)))
            else:
                o.rotation_quaternion = Quaternion((math.cos(ph), math.sin(ph), .4), ph + age)
            for k in ("location", "rotation_quaternion"):
                o.keyframe_insert(k, frame=frame)
            grow = (.35 + .8 * math.sqrt(max(age, 0))) if self.kind == "dust" else 1
            _hide(o, frame, self.size * big * grow * smoothstep(age / .12) * smoothstep((1 - age) / .35) if 0 < age < 1 else 0)


class Snow:
    """Fills a box: centre of its floor, size (x, y, z). Keep the camera inside or beside it."""

    def __init__(self, centre, size=(14, 14, 7), count=900, flake=.022, color="#ffffff", wind=(.25, 0), seed=0):
        rnd, self.wind, self.high, self.layers, self.centre = random.Random(seed), wind, size[2], [], Vector(centre)
        m = kit.flat("fx.snow", hexc(color), glow=True)
        for i in range(6):
            geos, mids = [], []
            for _ in range(count // 6):
                p, r = Vector((rnd.uniform(-.5, .5) * size[0], rnd.uniform(-.5, .5) * size[1], rnd.uniform(0, self.high))), flake * rnd.uniform(.5, 1.1)
                for up in (0, self.high):                                         # the box is stacked twice: when it has fallen by its height it starts again unseen
                    q = p + Vector((-wind[0] * up, -wind[1] * up, up))
                    geos.append(([q + Vector(d) * r for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(a, b, c) for a in (0, 1) for b in (2, 3) for c in (4, 5)]))
                    mids += [q] * 6
            o = _still(kit.mesh("fx.snow", _join(geos), m, False))
            o.modifiers.new("round", "SUBSURF").render_levels = 1
            o.shape_key_add(name="full")
            k = o.shape_key_add(name="none")
            k.data.foreach_set("co", [c for q in mids for c in q])
            self.layers.append((o, k, rnd.uniform(.75, 1.25), rnd.uniform(0, 6)))

    def at(self, frame, amount=1.0):
        t, wind = frame / 24, self.wind
        for i, (o, k, v, ph) in enumerate(self.layers):
            on = min(1, max(0, amount * 6 - i))
            sway = .22 * math.sin(t * .9 * v + ph)
            fallen = (t * v + ph) % self.high
            _key(o, frame, location=self.centre + Vector((wind[0] * (fallen - self.high / 2) + sway, wind[1] * (fallen - self.high / 2) + .6 * sway, -fallen)), hide_render=on <= 0)
            _key(k, frame, value=1 - on)
