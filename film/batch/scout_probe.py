"""Geometry and camera inspection at local frame numbers."""
import sys,os,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'scenes'),str(root/'batch')]
os.environ['CK_SCOUT']='1'
import six_common as c
from scout_run import script,PROD
from draft_review import review
k,*numbers=sys.argv[sys.argv.index('--')+1:]
out=PROD/'probes'/k
out.mkdir(exist_ok=True,parents=True)
sys.argv=['blender','--',str(out),k,*numbers]
old=c.finish
def finish(env,people):
    folder,k,n,frames,want,cam=env
    old(env,people)
    review(folder,k,frames,people,cam)
c.finish=finish
runpy.run_path(str(root/'scenes'/(script(k)+'.py')))
