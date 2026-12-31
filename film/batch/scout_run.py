"""One worker per invocation, stream 1080p directly into H264."""
import sys,os,subprocess,json,shutil,fcntl
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scout_timing import *
from six_run import count,ff
five=OUT.parent/'film5/Crime-Kickers-Part-Five-Encore-v6.mp4'
three=OUT/'v2/pier1.mp4'
archive={'opening':(five,6201),'cup':(three,7059),'wrong':(three,7172),'find':(three,7215),'encore':(five,5841)}
archive['credits']=(Path(PLAN['picture'][list(SHOTS).index('credits')][0]),0)
gray='hue=s=0.16,eq=contrast=0.88:brightness=0.04'
def script(k):
    t=SHOTS[k][0]
    return 'scout_'+('base' if t>=7595 else 'capture' if t<2048 or t>=6467 else 'lesson' if t<4153 else 'repair')
def build(k,mode):
    dest=PROD/k
    dest.mkdir(exist_ok=True,parents=True)
    guard=(dest/'lock').open('a')
    fcntl.flock(guard,fcntl.LOCK_EX)
    start,n=SHOTS[k]
    pic=dest/'picture.mp4'
    if shutil.disk_usage(PROD).free<1024**3: raise RuntimeError('Less than 1 GiB free')
    if mode=='redo':
        backup=dest/'previous'
        backup.mkdir(exist_ok=True)
        for file in ('picture.mp4','sheet.jpg','review.json','render.log'):
            if (dest/file).exists(): (dest/file).replace(backup/file)
        mode='render'
    if mode=='render' and k not in archive and count(pic)==n and (dest/'review.json').exists():
        if not (dest/'sheet.jpg').exists(): sheet(pic,n,dest)
        return
    print(k,n,flush=True)
    if k in archive:
        src,f=archive[k]
        vf='scale=1920:1080,setsar=1'+('' if k in ('opening','credits') else ','+gray)
        ff('-ss',str(f/24),'-i',src,'-vf',vf,'-frames:v',str(n),'-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p',pic)
        (dest/'sources.json').write_text(json.dumps([str(src.relative_to(OUT.parent)),f,n,vf]))
    else:
        job=script(k)
        env=dict(os.environ,CK_SCOUT='1')
        args=['scenes/'+job+'.py','--',dest,k]
        if mode=='test': args.extend(map(str,[1,n//2,n]))
        elif mode=='check': env['CK_REVIEW_ONLY']='1'
        else: args=['batch/four_stream.py','--',dest,job,k]
        with (dest/(mode+'.log')).open('w') as log:
            subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python',*args],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        if mode!='render': return
    assert count(pic)==n
    sheet(pic,n,dest)
def sheet(pic,n,dest):
    ff('-i',pic,'-vf',f'select=not(mod(n\\,9)),scale=200:112,tile=5x{(n+44)//45}','-frames:v','1',dest/'sheet.jpg')
if __name__=='__main__':
    mode=sys.argv[1]
    assert mode in ('test','check','render','redo')
    bad=[]
    for k in sys.argv[2:] or SHOTS:
        try: build(k,mode)
        except subprocess.CalledProcessError: bad.append(k)
    if bad: sys.exit(str(bad))
