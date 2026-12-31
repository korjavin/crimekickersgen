"""Orthogonal witness camera on both sides of a flagged local frame."""
import sys,os,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'scenes'),str(root/'batch')]
os.environ['CK_SCOUT']='1'
import six_common as c
from scout_run import script,PROD
k,actor,num=sys.argv[sys.argv.index('--')+1:]
out=PROD/'witness'/k
out.mkdir(exist_ok=True,parents=True)
frames=[int(num)+d for d in (-1,0,1)]
sys.argv=['blender','--',str(out),k,*map(str,frames)]
old=c.finish
def finish(env,people):
    import bpy
    folder,k,n,frames,want,cam=env
    for f in frames:
        bpy.context.scene.frame_set(f)
        rig=people[actor].rig
        focus=rig.matrix_world@rig.pose.bones['chest'].head
        eye=focus+c.V((-3.7 if k=='audience' else 3.7,-.55,.1))
        c.shot(cam,f,eye,focus,47)
    old(env,people)
c.finish=finish
runpy.run_path(str(root/'scenes'/(script(k)+'.py')))
