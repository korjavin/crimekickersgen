"""Both hands. Includes the steel palm IK and two-colour visor used on the pier."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import hands, kit, motion
from heroes import primm, windman, rtv02
from mathutils import Matrix, Vector, Quaternion
from two_common import X, Yt, Zt, WALK, moods, parse, put, reach, span, stand, where
from scene import ease, jumps, key, lerp, render, shot
from sets import harbour


def metal(h, f, a, r, k, at, way, palm, grip=-1, much=1, pole=None, index=False):
    """Touch 'at' with the magnet (or straight index tip), all in local space.
    way points from wrist to fingertips. grip -1 flat, 0 curved, 1 fist.
    """
    s, bone = (1 if k == "L" else -1), "hand." + k
    d = (Vector(h.joints[bone][1]) - Vector(h.joints[bone][0])).normalized()
    p = Quaternion(d, -s * .38) @ (d * (s * d.x) - Vector((s, 0, 0))).normalized()
    w = Vector(way).normalized()
    n = (Vector(palm) - w * w.dot(Vector(palm))).normalized()
    rot = Matrix((w, n, w.cross(n))).transposed() @ Matrix((d, p, d.cross(p)))
    offset = (163 * w - 37 * s * w.cross(n) - 3 * n if index else 44 * w + 30 * n) / rtv02.PX
    rtv02.grip(h, k, grip)
    if much <= 0:
        return a
    target = Vector(at) - offset + w * (Vector(h.joints[bone][1]) - Vector(h.joints[bone][0])).length
    new = motion.touch(h, f, a, r, k, target, 1, w, pole or (s, .3, -.65))
    new[bone] = rot.to_quaternion() @ h.hang[bone]
    return new if much >= 1 else motion.mix(h, (a, r), (new, r), much)[0]


def cyan(h, f, amount=1):
    """Fraction of the scanner still held by the friends, from screen left."""
    if not hasattr(h, "blue_edge"):
        tree = h.scan.material_slots[0].material.node_tree
        nodes, links = tree.nodes, tree.links
        em = next(n for n in nodes if n.type == 'EMISSION')
        mix = nodes.new("ShaderNodeMixRGB")
        links.new(em.inputs[0].links[0].from_socket, mix.inputs[1])
        mix.inputs[2].default_value = (.005, .94, 1.6, 1)
        test = nodes.new("ShaderNodeMath")
        test.operation = "LESS_THAN"
        attr = nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "along"
        links.new(attr.outputs["Fac"], test.inputs[0])
        h.blue_edge = test.inputs[1]
        links.new(test.outputs[0], mix.inputs[0])
        links.new(mix.outputs[0], em.inputs[0])
    h.blue_edge.default_value = (amount * 2 - 1) * 1.01
    h.blue_edge.keyframe_insert("default_value", frame=f)


def dissolve(h, side, start):
    """The two halves meet on x=0 while a cyan wave replaces them from the feet up."""
    cache = {}
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            mat = slot.material
            if not mat or not mat.node_tree:
                continue
            if mat not in cache:
                m = cache[mat] = mat.copy()
                nodes, links = m.node_tree.nodes, m.node_tree.links
                output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
                xyz = nodes.new("ShaderNodeSeparateXYZ")
                links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], xyz.inputs[0])
                def op(kind, a, b):
                    n = nodes.new("ShaderNodeMath")
                    n.operation = kind
                    links.new(a, n.inputs[0])
                    if isinstance(b, list):
                        for t, v in b:
                            n.inputs[1].default_value = v
                            n.inputs[1].keyframe_insert("default_value", frame=start + t)
                    elif isinstance(b, (int, float)):
                        n.inputs[1].default_value = b
                    else:
                        links.new(b, n.inputs[1])
                    return n.outputs[0]
                z = op("SUBTRACT", xyz.outputs["Z"], [(15,-.3),(43,1.3),(60,1.85),(72,1.87),(91,2.52)])
                if side:
                    x = op("ADD", op("MULTIPLY", xyz.outputs["X"], side), [(21,1),(40,.13),(51,0),(91,0)])
                    z = op("MINIMUM", z, x)
                else:
                    z = op("MULTIPLY", z, -1)
                def switch(w, a, b):
                    n = nodes.new("ShaderNodeMixShader")
                    for i, v in enumerate((w,a,b)):
                        links.new(v, n.inputs[i])
                    return n.outputs[0]
                light = nodes.new("ShaderNodeEmission")
                light.inputs[0].default_value = (.08,1.9,2,1)
                rim = switch(op("LESS_THAN", z, .009 if side else .026),
                             output.inputs[0].links[0].from_socket, light.outputs[0])
                links.new(switch(op("LESS_THAN", z, 0), rim,
                                 nodes.new("ShaderNodeBsdfTransparent").outputs[0]), output.inputs[0])
            slot.link = "OBJECT"
            slot.material = cache[mat]


def cargo(h, f, a, r, k, box, much=1):
    """Support the short ends of a closed carton. box is its base in local space."""
    s = 1 if k == 'L' else -1
    return metal(h, f, a, r, k, Vector(box) + Vector((s*.25,.02,.14)),
                 (0,-1,-.28), (-s,0,0), -.6, much)


def main():
    from three_common import Board, pier, carton
    out, _, half, want = parse(sys.argv)
    b = Board("304")
    s = kit.stage(night=harbour.LOOK["sunrise"])
    if half:
        s.render.resolution_percentage = 50
    pier()
    cam = kit.camera((0,-4,1.5),(0,0,1.3))
    cam.data.clip_end = 1600
    p, w = primm.build(), windman.build()
    moods(p.face), moods(w.face, 5)
    robot, runner = rtv02.build(), rtv02.build()
    steel = [o for h in (robot,runner) for o in h.rig.children if o.type == "MESH"]
    kit.clean_light("steel",steel,steel)
    gait, box = rtv02.Gait(runner, WALK), carton()
    for side in (-1,1):
        harbour.footprints((side*3,-.74), (side*.2,0))
    c, d, e = (b.C["304"+i] for i in "cde")
    blue = kit.flat("first light", (.02,1.8,2.5), glow=True)
    stars = [kit.mesh("touch",kit.ball((0,0,0),(1,1,1)),blue) for i in range(6)]
    for h, side in ((p,-1),(w,1),(robot,0)):
        dissolve(h,side,c)
    kit.clean_light()
    frames = span(want, b.stop)
    for f in frames:
        u, n = b.along(f), f-c
        fuse, rise = ease(n,13,57), ease(n,20,58)
        height = 1.25 + .09*ease(f,117,148) + .05*math.sin(f*.07)
        for h, side in ((p,-1),(w,1)):
            if f >= d:
                key(h.rig,f,location=(0,0,-12))
                continue
            spot = (side*.53*(1-fuse),-.14*rise,.32*rise)
            turn = -side*(.95+.58*ease(f,33,66))*(1-fuse)
            space = where(spot,turn)
            glance = ease(f,30,50)*(1-ease(f,137,156))
            a,r = stand(h,f,space,(-side*.53,-.11,1.65-.45*glance),.065,side,1-fuse)
            if h is p:
                a = primm.clear(h,a)
            for i, k in enumerate("RL" if side<0 else "LR"):
                start = (5 if side<0 else 28) if not i else (99 if side<0 else 129)
                hold = ease(f,start,start+31)
                palm = (0,0,-side) if not i else (0,0,side)
                contact = (.107*-side, (.23 if i else -.23),height + (.138 if i else 0)+palm[2]*-.018)
                hands.shape(h,k,open=hold*.83,hold=.14)
                a = reach(h,f,a,r,space,k,contact,hold,(-side,0,.03),palm,
                          pole=((1 if k=="L" else -1),.3,-1))
            put(h,f,a,r,spot,turn)
        for j,o in enumerate(stars):
            i = j//3
            rad = (.023+.004*math.sin(.3*f))*ease(f,150 if i else 50,162 if i else 60)*(1-ease(n,30,44))
            scale = ((1,1,1),(5,.33,.32),(.32,.33,4))[j%3]
            key(o,f,location=(0,.23 if i else -.23,height+(.138 if i else 0)),scale=tuple(rad*v for v in scale))
        if n < 12:
            key(robot.rig,f,location=(0,0,-12))
        else:
            hug = ease(f,e-10,e+22)
            peer = ease(f,d+7,d+29)
            see = ease(f,e+75,e+101)
            t = (f-d)*.055
            a,r = dict(robot.hang),Vector((0,0,.004*math.sin(t)))
            a["head"] = Zt(.35*math.sin(t)*peer*(1-hug)+.98*see) @ X(.38*peer-.32*see) @ Yt(.18*hug)
            a["chest"] = X(.075*hug)
            for sd,k in ((1,"L"),(-1,"R")):
                at = (sd*(.36+.10*peer),-.65,1.24+.32*peer+sd*.11*math.sin(t))
                a = metal(robot,f,a,r,k,at,(-sd*.23,-1,.3),(0,0,1),-.91+.23*math.sin(t+sd))
                a = metal(robot,f,a,r,k,(-sd*.19,-.411,1.45+sd*.16),
                          (-sd,.16,.15),(0,1,0),-.68+.58*hug,hug,(sd*.22,.15,-1))
            put(robot,f,a,r,(0,0,0),0)
            cyan(robot,f)
        if f < e:
            key(runner.rig,f,location=(0,0,-12))
            key(box,f,location=(0,0,-12))
        else:
            a,r = gait.at(1.05+(f-e)*.95/24)
            spot = (-r.y - 3.14,1.35,0)
            r.y = 0
            base = r+Vector((0,-.63,1.18))
            for k in "LR":
                a = cargo(runner,f,a,r,k,base)
            _, W = put(runner,f,a,r,spot,math.pi/2)
            key(box,f,location=W@base,rotation_euler=(0,0,math.pi/2))
        if f < 63:
            shot(cam,f,(0,-3.3+.6*ease(f,1,63),1.57),(0,0,1.4),47)
        elif f < 97:
            shot(cam,f,(.22,-1.2,1.5),(0,-.23,height),57)
        elif f < c:
            shot(cam,f,(-.63+.8*u,-2.62,2.30-.83*u),(0,0,1.45),49)
        elif f < d:
            zoom = ease(n,33,60)
            shot(cam,f,(0,-4.32+2.91*zoom,1.48+.55*zoom),(0,0,1.12+.80*zoom),34+9*zoom)
        elif f < e:
            shot(cam,f,(.27,-5.65+2.7*u,1.67),(0,0,1.12+.56*u),44)
        else:
            shot(cam,f,(-.82+.8*u,-3.48-.94*u,1.62),(.83*u,0,1.59-.23*u),46)
    if want and "-" not in want[0]:
        for f in frames:
            if f < d:
                primm.coat(p,f,f)
    elif frames[0] < d:
        primm.coat(p,frames[0],min(d-1,frames[-1]))
    for h in (p,w):
        h.face.set(1,sad=.18)
        h.face.set(132,sad=.65)
        h.face.set(c+24,sad=.1)
    b.speak({"P":p,"W":w})
    jumps(cam,cam.data)
    render(out,b.stop,b.sounds,want)


if __name__ == "__main__":
    main()
