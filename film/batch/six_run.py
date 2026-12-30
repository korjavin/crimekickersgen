"""One background queue from film: taskpolicy -b nice -n 19 python3 batch/six_run.py [--test] [IDs]."""
from pathlib import Path
import json,sys,subprocess,shutil,os,fcntl,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from six_timing import ROOT,PROD,SHOTS,OUT,RETAKES,MEMORIES

def script(k):
    if k in ('601a','601b'): return 'six_open'
    return 'six_action'

def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','1',*args],check=True)
def count(path):
    if not path.exists(): return 0
    q=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,nb_frames','-of','csv=p=0',path],text=True,capture_output=True)
    s=q.stdout.strip().split(',')
    return int(s[2]) if s[:2]==['1920','1080'] and s[2].isdigit() else 0
def run(k,test):
    start,n=SHOTS[k]
    dest=PROD/k
    dest.mkdir(exist_ok=True,parents=True)
    clip=dest/'picture.mp4'
    if count(clip)==n and not test:
        report=dest/'review.json'
        if report.exists() and json.loads(report.read_text()).get('version',0)>=2: return
        print('Rechecking',k,flush=True)
        with (dest/'check.log').open('w') as log:
            subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python','scenes/'+script(k)+'.py','--',dest,k],
                           cwd=ROOT,env=dict(os.environ,CK_REVIEW_ONLY='1'),stdout=log,stderr=subprocess.STDOUT,check=True)
        return
    if shutil.disk_usage(PROD).free<1024**3: raise RuntimeError('Less than 1 GiB free')
    print(time.strftime('%H:%M:%S'),k,n,flush=True)
    if k=='600a':
        ff('-ss',str(5660/24),'-i',OUT.parent/'film5/Crime-Kickers-Part-Five-Encore-v5.mp4','-frames:v','432','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p',clip)
    elif k=='601c':
        shutil.copyfile(OUT/'pilot/picture.mp4',clip)
    else:
        job=script(k)
        if test:
            marks={1,n//2,n}
            if k in ('601f','602e','608b','614c','608g','611b'): marks.add(46)
            if k in ('605b','605c','615b','615c','607d','607f','614e'): marks.update([n//4,n*3//4])
            args=['scenes/'+job+'.py','--',dest,k,*map(str,sorted(marks))]
        else:
            args=['batch/four_stream.py','--',dest,job,k]
        with (dest/('still.log' if test else 'render.log')).open('w') as log:
            subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python',*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        if test: return
    assert count(clip)==n,k
    ff('-i',clip,'-vf',f'select=not(mod(n\\,9)),scale=200:112,tile=5x{(n+44)//45}','-frames:v','1',dest/'sheet.jpg')

if __name__=='__main__':
    PROD.mkdir(exist_ok=True,parents=True)
    lock=(PROD/'lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX)
    assert os.getpriority(os.PRIO_PROCESS,0)>=15
    keys=[a for a in sys.argv[1:] if not a.startswith('--')]
    failures=[]
    for k in keys or [s for s in SHOTS if s in RETAKES]:
        if k not in RETAKES: raise ValueError('Use the existing footage for '+k)
        try: run(k,'--test' in sys.argv)
        except subprocess.CalledProcessError:
            print('failed',k,flush=True)
            failures.append(k)
    if failures: sys.exit(str(failures))
    if '--finish' in sys.argv:
        for k in SHOTS:
            if k in RETAKES | MEMORIES | {'600a','601c'}: continue
            dest=PROD/k
            dest.mkdir(exist_ok=True)
            if (dest/'review.json').exists(): continue
            print('Source pose review',k,flush=True)
            with (dest/'check.log').open('w') as log:
                subprocess.run(['blender','-b','-t','2','--python-exit-code','1','--python','scenes/'+script(k)+'.py','--',dest,k],
                               cwd=ROOT,env=dict(os.environ,CK_REVIEW_ONLY='1'),stdout=log,stderr=subprocess.STDOUT,check=True)
        subprocess.run([sys.executable,'batch/six_finish.py'],cwd=ROOT,check=True)
