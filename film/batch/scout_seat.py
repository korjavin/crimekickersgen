"""Measure the cloth against each individual part of the chair."""
import sys,os,runpy
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'scenes'),str(root/'batch')]
os.environ['CK_SCOUT']='1'
import six_common as c
from scout_run import script,PROD
k=sys.argv[-1]
out=PROD/'seat'/k
out.mkdir(exist_ok=True,parents=True)
frames=[70,71,72,88] if k=='chair' else [34,35,36]
sys.argv=['blender','--',str(out),k,*map(str,frames)]
old=c.finish
def finish(env,people):
    import bpy
    folder,k,n,frames,want,cam=env
    for f in frames:
        c.shot(cam,f,(3.5,-.35,.67),(1.38,.26,.61),58)
    old(env,people)
    for f in frames:
        bpy.context.scene.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        for obj in people['P'].rig.children:
            if obj.type!='MESH' or 'coat.skirt' not in obj.name: continue
            mesh=obj.evaluated_get(deps)
            v=np.array([mesh.matrix_world@p.co for p in mesh.data.vertices])
            for o in bpy.context.scene.objects:
                if not o.parent or o.type!='MESH' or o.parent.name!='red seat': continue
                corners=np.array([o.matrix_world@c.V(p) for p in o.bound_box])
                depth=np.minimum(v-corners.min(axis=0),corners.max(axis=0)-v).min(axis=1)
                if depth.max()>.003: print('HIT',f,depth.max(),v[depth.argmax()],corners.min(axis=0),corners.max(axis=0))
c.finish=finish
runpy.run_path(str(root/'scenes'/(script(k)+'.py')))
