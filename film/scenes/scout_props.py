"""One paper sky, one moon, one sticker. Shared across the scout's tries."""
from six_common import *


def paper_sky(hole=True):
    def make():
        x,z,r=.48,2.24,.27
        # The two pieces meet above and below the round opening.
        for sign in (-1,1):
            points=[(x,0),(2.18*sign,0),(2.18*sign,2.68),(x,2.68)]
            points.extend((x+sign*r*math.sin(j*pi/48),z+r*math.cos(j*pi/48)) for j in range(49))
            kit.slab('paper',points[::sign],(-.012,.012),mat('*#10122f'),0)
        if not hole:
            kit.slab('plug',kit.oval(x,z,r+.002,r+.002,96),(-.012,.012),mat('*#10122f'),0)
        else:
            # Exposed fibres make the opening legible against a dark auditorium.
            vs=[]
            for j in range(96):
                a=j*pi/48
                for radius in (r,r+.011+.013*((j*17)%11)/10):
                    vs.append((x+radius*math.sin(a),-.014,z+radius*math.cos(a)))
            faces=[(i,i+1,(i+3)%192,(i+2)%192) for i in range(0,192,2)]
            kit.mesh('paper tear',(vs,faces),mat('*#c9acf1'),False)
        rng=random.Random(67)
        for i in range(68):
            a,b=rng.uniform(-2.1,2.1),rng.uniform(.05,2.64)
            if math.hypot(a-x,b-z)<r+.06: continue
            egg((a,-.018,b),(.014,.007,.014),'*#ffea9a',0)
            if not i%7:
                box(a,-.018,b,.01,.01,.1,'*#ffe6b4',0)
                box(a,-.018,b,.065,.01,.01,'*#ffe6b4',0)
    drape(-3.48,1.42)
    drape(1.97,1.42)
    return group('night',make,(0,1.58,0))


def disk(side=0):
    def make():
        if side:
            seam=[(0,-.24),(-.03,-.15),(.022,-.09),(-.019,-.02),(.02,.035),(-.029,.11),(.019,.17),(0,.24)]
            edge=[(side*.24*math.sin(j*pi/48),.24*math.cos(j*pi/48)) for j in range(1,48)]
            outline=(seam+edge)[::-side]
        else:
            outline=kit.oval(0,0,.24,.24,96)
        kit.slab('cardboard',outline,(-.009,.009),mat('*#ffe386'),.003)
        for x,z,r in ((-.095,.103,.043),(-.142,.035,.019),(.086,-.11,.031)):
            if not side or x*side>0:
                egg((x,-.01,z),(r,.002,r),'*#fac555',0)
    return group('moon',make)


def sticker():
    def make():
        for r,y,c in ((.13,0,'*#ffe875'),(.113,-.004,'*#ff7b12')):
            outline=[(r*(.5 if j%2 else 1)*math.sin(j*pi/5),r*(.5 if j%2 else 1)*math.cos(j*pi/5)) for j in range(10)]
            kit.slab('gold star',outline[::-1],(y-.002,y+.002),mat(c),0)
    return group('fallen stars',make)


def forehead(bones,world):
    # The head bone extends straight up in rest space. Sit tangent to the lid.
    face=world@bones['head']@X(-pi/2).to_matrix().to_4x4()
    return face@V((0,-.186,.18)), (face.to_quaternion()@X(-.78)).to_euler()


def count_robot(h,side,count):
    """Split the first two mechanical digits from the common flexion bars."""
    if 'grip.index0.'+side not in h.joints:
        arm=h.rig.data
        bpy.context.view_layer.objects.active=h.rig
        bpy.ops.object.mode_set(mode='EDIT')
        for d in ('index','middle'):
            parent='hand.'+side
            for i in range(3):
                name=f'grip.{d}{i}.{side}'
                a,b,_=h.joints[f'grip{i}.{side}']
                h.joints[name]=(a,b,parent)
                e=arm.edit_bones.new(name)
                e.head,e.tail,e.parent=a,b,arm.edit_bones[parent]
                parent=name
        bpy.ops.object.mode_set(mode='OBJECT')
        for bone in arm.bones:
            h.rest[bone.name]=bone.matrix_local.copy()
        for idx,(o,b) in enumerate(h.parts):
            if not b.startswith('grip') or not b.endswith('.'+side): continue
            for d,label in enumerate(('index','middle')):
                if o.name.split(':')[-1].startswith('finger'+str(d)+'.'):
                    name='grip.'+label+b[4:]
                    for j in (idx,idx+1):
                        part,old=h.parts[j]
                        assert old==b
                        part.vertex_groups[b].name=name
                        h.parts[j]=(part,name)
        bpy.context.view_layer.update()
    rtv02.grip(h,side,.9)
    for d,label in enumerate(('index','middle')):
        for i,angle in enumerate((-.1,-.55-.05*d,-.62-.05*d)):
            folded=h.bend[f'grip{i}.{side}']
            flat=Quaternion(h.grip[side],angle)
            h.bend[f'grip.{label}{i}.{side}']=folded.slerp(flat,max(0,min(1,count-d)))

def fold_hem(actor):
    """Stop the evaluated hem on the cushion after skeletal skinning."""
    import bpy
    tree=bpy.data.node_groups.new('Cushion contact','GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    node=tree.nodes.new
    wire=tree.links.new
    src=node('NodeGroupInput')
    dest=node('NodeGroupOutput')
    setpos=node('GeometryNodeSetPosition')
    pos=node('GeometryNodeInputPosition')
    clamp=node('ShaderNodeVectorMath')
    clamp.operation='MAXIMUM'
    clamp.inputs[1].default_value=(-10,-10,.511)
    wire(pos.outputs[0],clamp.inputs[0])
    back=node('ShaderNodeVectorMath')
    back.operation='MINIMUM'
    back.inputs[1].default_value=(10,.365,10)
    wire(clamp.outputs[0],back.inputs[0])
    wire(back.outputs[0],setpos.inputs['Position'])
    wire(src.outputs[0],setpos.inputs['Geometry'])
    wire(setpos.outputs[0],dest.inputs[0])
    for obj in actor.rig.children:
        if 'coat.skirt' in obj.name and obj.type=='MESH':
            obj.modifiers.new('Rest hem on seat','NODES').node_group=tree


def lap(a,q=1):
    """Keep the relaxed hands in front of the cushion through the sit and rise."""
    for side,sd in [('L',1),('R',-1)]:
        for part,goal in [('arm',(.31*sd,-.16,-1)),('fore',(.02*sd,-.88,-.45)),('hand',(-.13*sd,-.76,-.55))]:
            key=part+'.'+side
            if q>=1: a[key]=goal
            elif q>0:
                v=a.get(key,(0,0,-1))
                if len(v)==4: v=v@V((0,1,0))
                a[key]=V(v).lerp(V(goal),q)
    return a
