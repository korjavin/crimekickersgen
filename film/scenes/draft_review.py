"""Blender preflight. Distances in metres. A hit is a review request."""
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

def review(out, shot, frames, actors, camera):
    scene=bpy.context.scene
    report=dict(version=2,shot=shot,frames=0,ends=[],hits={},coverage={})
    props=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or not o.parent: continue
        if o.parent.name.split('.')[0] in ('flap','red seat','fallen stars','falling night','night','support','flowers','rolling moon','moon','driver','tape','exit','curtain','lid'):
            props.append(o)
    report['props']=sorted({o.parent.name for o in props})
    torsos={}
    surfaces={}
    for i,h in actors.items():
        candidates=[o for o in h.rig.children if o.type=='MESH' and not o.hide_render
                    and {'hips','chest','spine'}.intersection(o.vertex_groups.keys())
                    and not any(x in o.name.lower() for x in ('head','caster','.ink','neck','studs','fold','trousers','leg','hair'))]
        preferred=[o for o in candidates if any(x in o.name.lower() for x in ('shirt','coat.top','barrel','jacket','sweater'))]
        surfaces[i]=[o for o in h.rig.children if o.type=='MESH' and not o.hide_render and '.ink' not in o.name and 'caster' not in o.name
                     and any(v.name.startswith(('head','arm.','hand.','fore.','chest','hips','spine','grip','thigh','shin','foot')) for v in o.vertex_groups)]
        torsos[i]=sorted(preferred or candidates,key=lambda o:len(o.data.vertices),reverse=True)[:1]
        report['coverage'][i]=[o.name for o in torsos[i]]
    def flag(label,depth):
        hit=report['hits'].setdefault(label,dict(first=f,last=f,peak=f,mm=0))
        hit['last']=f
        if depth*1000>hit['mm']: hit.update(peak=f,mm=round(depth*1000,1))
    for f in frames:
        scene.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        report['frames']+=1
        bounds=[]
        for o in props:
            a,b=Vector(o.bound_box[0]),Vector(o.bound_box[6])
            if max(b-a)<.1: continue
            bounds.append((o.parent.name,o.matrix_world.inverted_safe(),a,b))
        end={}
        # Use the actual posed skeleton to prune distant rows of chairs.
        # Radius includes all limb endpoints and a margin for costume volume.
        all_bounds=bounds
        for i,h in actors.items():
            rig=h.rig.evaluated_get(deps)
            mat=rig.matrix_world
            bones=rig.pose.bones
            center=mat@bones['hips'].head
            radius=max((mat@b.tail-center).length for b in bones)+.75
            bounds=[]
            for name,inv,lo,hi in all_bounds:
                rel=inv@center
                if all(lo[j]-radius*Vector(inv[j][:3]).length<=rel[j]<=hi[j]+radius*Vector(inv[j][:3]).length for j in range(3)):
                    bounds.append((name,inv,lo,hi))
            head=mat@bones['head'].head
            screen=world_to_camera_view(scene,camera,head)
            end[i]=dict(xyz=list(mat@bones['hips'].head),screen=list(screen))
            # Broad phase in rig space, then test evaluated surface vertices in prop space.
            boxes=[(name,inv@mat,lo,hi) for name,inv,lo,hi in bounds]
            for obj in surfaces[i] if boxes else ():
                mesh=obj.evaluated_get(deps)
                if not mesh.data.vertices: continue
                vertices=None
                local=mat.inverted_safe()@mesh.matrix_world
                for name,transform,lo,hi in boxes:
                    m=transform@local
                    corners=[m@Vector(x) for x in mesh.bound_box]
                    if any(max(x[j] for x in corners)<lo[j] or min(x[j] for x in corners)>hi[j] for j in range(3)): continue
                    if vertices is None:
                        vertices=np.empty(len(mesh.data.vertices)*3,dtype=np.float32)
                        mesh.data.vertices.foreach_get('co',vertices)
                        vertices=vertices.reshape(-1,3)
                    v=vertices@np.asarray(m.to_3x3()).T+np.asarray(m.translation)
                    depth=float(np.minimum(v-np.asarray(lo),np.asarray(hi)-v).min(axis=1).max())
                    if depth>.006: flag('surface/'+i+'/'+obj.name+'/'+name,depth)
            trees=[BVHTree.FromObject(o,deps) for o in torsos[i]]
            for bone in bones:
                name=bone.name
                arm=name.startswith(('fore.','hand.','grip','thumb','finger','index','pinky','middle','ring'))
                if not arm and not name.startswith(('head','hips','spine','chest','thigh','shin','foot','arm.')): continue
                for j in range(5):
                    p=bone.head.lerp(bone.tail,j/4)
                    if arm and not (name.startswith('fore.') and j<2):
                        for tree in trees:
                            q,n,_,d=tree.find_nearest(p)
                            if q is not None and (p-q).dot(n)<-.008 and d<.29:
                                flag('body/'+i+'/'+name,d)
                    for obj,inv,lo,hi in bounds:
                        v=inv@(mat@p)
                        depth=min(*list(v-lo),*list(hi-v))
                        if depth>.002: flag('prop/'+i+'/'+name+'/'+obj,depth)
        if f in (frames[0],frames[-1]): report['ends'].append(end)
    Path(out,'review.json').write_text(json.dumps(report,indent=2))
