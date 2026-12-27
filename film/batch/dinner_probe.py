"""Blender entry point for sparse checks of the new animation, no movie output."""
from pathlib import Path
import bpy
import sys
import runpy

film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film),str(film/'scenes'),str(film/'batch')]
from dinner_night import ROOT,JOBS
import scene

samples = {
    'setup':[3,47,83,115,146],
    'hoist':[1,40,101,140,172,212,222,230,241,263,280,304,340,390],
    'picnic':[1,12,23,32,36,64,90],
    'cold':[12,70,164,203,246,325,387,401,407,414,446,483,544,601,661,700,745,780],
    'dinner':[84,163,313,514,627,699,766,797,845,911,963,1059,1171,1210,1248],
    'route':[38,81,153,269,313,340,368,389,412,440,454,476],
    'alarm':[52,145,153,181],
}
which=sys.argv.index('--')+1
name=sys.argv[which]
count,script,*args=JOBS[name]
dest=ROOT/'probes'/name
dest.mkdir(parents=True,exist_ok=True)
if name=='cold' and 'release' in sys.argv:
    samples[name]=[401,410,414,417,422,427]
    dest=ROOT/'probes'/'release'
    dest.mkdir(exist_ok=True)
poses=set(samples[name])
if name=='route':
    poses.update(range(323,463))
if name=='cold':
    poses.update(range(291,436))
    poses.update(range(672,718))
sys.argv[which:]=[str(dest),*args,'half',*map(str,sorted(poses))]
original=scene.render

def probe(out,stop,sounds,want):
    assert count==stop,(stop,count)
    s=bpy.context.scene
    s.eevee.taa_render_samples=2
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=480,270,100
    original(out,stop,sounds,list(map(str,samples[name])))

scene.render=probe
runpy.run_path(str(film/'scenes'/f'{script}.py'),run_name='__main__')
