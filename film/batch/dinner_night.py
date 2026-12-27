"""Run from film/ with Blender's Python. Render the approved 24 fps cut, one shot group at a time."""
from pathlib import Path
import fcntl
import json
import os
import shutil
import subprocess as sp
import sys
import time
import traceback

FILM = Path(__file__).resolve().parents[1]
OUT = FILM.parent/'out/film4/dinner'
ROOT = OUT/'full'
ROOT.mkdir(parents=True,exist_ok=True)
os.chdir(FILM)
# Each row gives the source frame count, scene script and its arguments.
JOBS = {
    'title': (96,'s17_card','title4'),
    'delivery': (72,'s4carry','delivery'),
    'carry': (120,'s4carry'),
    'pass': (144,'s4pass'),
    'tag': (332,'s4tag'),
    'bolts': (66,'s4bolts','action'),
    'end': (120,'s17_card','end4'),
    'hall': (144,'s401','hall'),
    'river': (119,'s401','arrival'),
    'patrol': (96,'s402','patrol'),
    'hide': (70,'s402','hide'),
    'wall': (204,'s404','wall'),
    'escape': (61,'s404','escape'),
    'alarm': (192,'s405','alarm'),
    'clock': (168,'s411','clock'),
    'run': (264,'s406','run'),
    'catch': (180,'s406','catch'),
    'warm': (216,'s407','warm'),
    'dinner': (1262,'s4meal'),
    'cold': (804,'s4freeze'),
    'route': (496,'s4shortcut'),
    'hoist': (393,'s4hoist','action'),
    'picnic': (92,'s4picnic','action'),
    'setup': (146,'s4bolts','setup'),
}

def note(*msg):
    print(time.strftime('%F %T'),*msg,flush=True)

def ready(name):
    file=ROOT/name/'picture.mp4'
    if not file.exists():
        return False
    try:
        v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_streams',
                                      '-of','json',file]))['streams'][0]
        return (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'24/1',JOBS[name][0])
    except (ValueError, KeyError, IndexError, sp.CalledProcessError):
        return False

def run(name):
    dest=ROOT/name
    dest.mkdir(exist_ok=True)
    count,*args=JOBS[name]
    if ready(name):
        return True
    note('Rendering',name,count)
    log=dest/'render.log'
    with log.open('wb') as stream:
        env=dict(os.environ,FOUR_NIGHT=name,FOUR_PREVIEW='0')
        if name in ('river','hide','escape'):
            env['FOUR_LAST_FRAME']=str(count)
        job=sp.run(['blender','-b','-t','3','--python-exit-code','1','--python','batch/four_stream.py',
                    '--',dest,*args],stdout=stream,stderr=sp.STDOUT,env=env)
    if job.returncode or not ready(name):
        note('FAILED',name,log.read_text(errors='replace')[-1000:])
        return False
    note('Complete',name)
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-i',dest/'picture.mp4',
            '-filter_threads','1','-vf',"select='not(mod(n,9))',scale=216:122,tile=6x6:padding=1",
            '-threads','1','-q:v','3',dest/'sheet-%02d.jpg'])
    return True

def main():
    with (ROOT/'queue.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        lock.write(str(os.getpid()))
        lock.flush()
        note('Queue started',os.getpid())
        missing=list(JOBS)
        for attempt in range(3):
            for name in missing:
                while (ROOT/'PAUSE').exists() or (OUT/'PAUSE').exists() or shutil.disk_usage(ROOT).free<4*1024**3:
                    note('Paused. Waiting for space or resume.')
                    time.sleep(30)
                try:
                    run(name)
                except Exception:
                    traceback.print_exc()
            missing=[name for name in JOBS if not ready(name)]
            if not missing:
                break
            note('Retry needed',missing)
            time.sleep(15)
        if missing:
            sys.exit('Incomplete: '+str(missing))
        for attempt in range(2):
            note('Joining')
            if sp.call([sys.executable,'batch/dinner_finish.py'])==0:
                note('Verified movie ready')
                return
        sys.exit('Join failed. See log.')

if __name__=='__main__':
    if '--check' in sys.argv:
        print([k for k in JOBS if ready(k)])
    else:
        main()
