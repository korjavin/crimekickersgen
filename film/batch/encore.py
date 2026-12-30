"""One worker per invocation. Use --resume to reuse completed, frame-checked shots.
Run from film as python3 batch/encore.py [--resume] [shot ids or three-digit prefixes].
Two workers can process disjoint shot lists. Uses the same streaming encoder as Four.
"""
from pathlib import Path
from contextlib import contextmanager
import json
import shutil
import subprocess
import sys
import time

FILM=Path(__file__).resolve().parents[1]
sys.path.append(str(FILM/'scenes'))
from five_common import SHOTS,timing
OUT=FILM.parent/'out/film5'
PROD=OUT/'render'


def script(k):
    if k in ('504p','504q','504r','504s'): return 's5pocket'
    if k=='510z': return 's17_card'
    if k.startswith(('501','502')): return 's501'
    if k.startswith(('505','506')) or k=='507e': return 's505'
    if k.startswith(('508','509')): return 's508'
    return 's503'


def length(path):
    if not path.is_file(): return 0
    data=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height','-of','json',path],capture_output=True)
    if data.returncode: return 0
    v=json.loads(data.stdout)['streams'][0]
    return int(v['nb_frames']) if (v['width'],v['height'])==(1920,1080) else 0


@contextmanager
def slot():
    slots=OUT/'slots'
    slots.mkdir(exist_ok=True,parents=True)
    while True:
        for i in ('1','2'):
            lock=slots/i
            try:
                lock.mkdir()
            except FileExistsError:
                continue
            try:
                yield
            finally:
                lock.rmdir()
            return
        time.sleep(1)


def make(k,resume):
    dest=PROD/k
    dest.mkdir(exist_ok=True,parents=True)
    clip=dest/'picture.mp4'
    n=timing(k)[0]
    if resume and length(clip)==n: return
    if shutil.disk_usage(OUT).free < 2*1024**3: raise RuntimeError('Less than 2 GiB free')
    start=time.monotonic()
    print('start',k,n,flush=True)
    with slot(), (dest/'render.log').open('w') as log:
        proc=subprocess.run(['blender','-b','--python-exit-code','1','--python','batch/four_stream.py','--',dest,script(k),k],cwd=FILM,stdout=log,stderr=subprocess.STDOUT)
    if proc.returncode or length(clip)!=n:
        raise RuntimeError(f'{k} failed, see {dest}/render.log')
    subprocess.run(['ffmpeg','-v','error','-y','-i',clip,'-vf',f"select='not(mod(n,9))+eq(n,{n-1})',scale=320:180,tile=4x{((n+8)//9+4)//4}",'-frames:v','1',dest/'sheet.jpg'],check=True)
    print('done',k,round(time.monotonic()-start),flush=True)


if __name__=='__main__':
    args=[a for a in sys.argv[1:] if a!='--resume']
    names=[k for k,*_ in SHOTS if k!='500a' and (not args or k.startswith(tuple(args)))]
    assert names
    failed=[]
    for k in names:
        if shutil.disk_usage(OUT).free < 2*1024**3:
            sys.exit('Paused before '+k+': less than 2 GiB free')
        try: make(k,'--resume' in sys.argv)
        except Exception as e:
            print(e,flush=True)
            failed.append(k)
    if failed: sys.exit(str(failed))
