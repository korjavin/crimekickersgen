"""Low-priority part-four queue. Run from film/ with python3 batch/four.py.

--check verifies the 24 fps edit. --join attaches the reviewed FilmCraft mix and captions.
With no options render all missing parts. Arguments select specific parts. Use --redo to replace
already finished parts. Stop after the current part by creating out/film4/render/PAUSE.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time

FILM=Path(__file__).resolve().parents[1]
OUT=FILM.parent/'out/film4'
ROOT=OUT/'render'
# The letters give the range of shots within one scene, in edit order.
PARTS={
    '17_card_title4':'400a',
    '401_hall':'401ab', '401_arrival':'401cdef',
    '402_kitchen':'402ab','402_walk':'402cd','402_patrol':'402e','402_hide':'402f','402_point':'402g',
    '403_paw':'403abcd','403_gate':'403efg','403_river':'403h',
    '404_wall':'404abc','404_escape':'404de',
    '405_peas':'405abcd','405_alarm':'405ef',
    '406_run':'406abc','406_catch':'406de','406_fridge':'406fghi',
    '407_cold':'407ab','407_ask':'407c','407_gutter':'407d','407_warm':'407ef',
    '408_pedal':'408abc','408_leave':'408de','408_family':'408f','408_more':'408g',
    '409_throw':'409a','409_aim':'409bcd','409_volley':'409e','409_theft':'409f','409_mitt':'409ghij',
    '410_toe':'410a','410b':'410b','410_ride':'410cdefg',
    '411_city':'411a','411_clock':'411bc','411_river':'411de',
    '412_quay':'412a','412_oven':'412bc','412_floor':'412d','17_card_end4':'412z',
    '413':'413abc',
}


def plan():
    timeline=json.loads((OUT/'board/timeline.json').read_text())
    lengths={Path(p).stem:n for p,_,n in timeline['picture']}
    order=[s[:3]+k for s in PARTS.values() for k in s[3:]]
    if order!=list(lengths):
        raise ValueError('Part order differs from board')
    return {p:sum(lengths[s[:3]+k] for k in s[3:]) for p,s in PARTS.items()}


def complete(part,length):
    clip=ROOT/part/'picture.mp4'
    if not clip.exists(): return False
    info=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries',
        'stream=width,height,nb_frames,r_frame_rate','-of','json',clip])
    v=json.loads(info)['streams'][0]
    return (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'24/1',length)


def join(parts):
    # All parts use identical picture settings. Keep the 24 fps edit and the reviewed audio.
    listing=ROOT/'film.ffconcat'
    listing.write_text('ffconcat version 1.0\n'+''.join(f"file '{p}/picture.mp4'\n" for p in parts))
    tmp=OUT/'film-building.mp4'
    mix=OUT/'mix.m4a'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-i',listing,
            '-i',mix if mix.exists() else OUT/'board.mp4','-i',OUT/'board.srt',
            '-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-c:a','copy',
            '-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart',tmp],check=True)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',tmp]))
    video,audio,subs=data['streams']
    assert int(video['nb_frames'])==sum(parts.values())
    assert abs(float(video['duration'])-float(audio['duration']))<.03
    tmp.replace(OUT/'film.mp4')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parts',nargs='*')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--after',type=int,help='Wait for an earlier local batch process before starting Blender')
    parser.add_argument('--join',action='store_true')
    parser.add_argument('--redo',action='store_true')
    opts=parser.parse_args()
    parts=plan()
    targets=opts.parts or list(parts)
    if not set(targets)<=set(parts): parser.error('unknown part')
    ROOT.mkdir(exist_ok=True)
    if opts.check:
        done=[p for p in targets if complete(p,parts[p])]
        print(len(done),'parts,',sum(parts[p] for p in done),'of',sum(parts[p] for p in targets),'frames')
        return
    if not os.environ.get('FOUR_BACKGROUND'):
        env=dict(os.environ,FOUR_BACKGROUND='yes')
        os.execve('/usr/bin/nice',['nice','-n','15','/usr/sbin/taskpolicy','-b','-d','throttle','-g','throttle',
                                   sys.executable,*sys.argv],env)
    with (ROOT/'queue.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        lock.write(str(os.getpid()))
        lock.flush()
        if opts.after:
            while not (ROOT/'PAUSE').exists():
                try:
                    os.kill(opts.after,0)
                except ProcessLookupError:
                    break
                time.sleep(5)
        if not opts.join:
            for p in targets:
                if (ROOT/'PAUSE').exists(): return
                if not opts.redo and complete(p,parts[p]): continue
                if shutil.disk_usage(ROOT).free<3_000_000_000:
                    sys.exit('Paused for disk space')
                res=sp.run(['bash','batch/four_run.sh',p],cwd=FILM)
                if res.returncode in (130,137,143): return
                if res.returncode or not complete(p,parts[p]):
                    print('Failed',p,flush=True)
                elif complete(p,parts[p]):
                    sp.run([sys.executable,'batch/four_check.py',p],cwd=FILM)
                time.sleep(2)
        missing=[p for p,n in parts.items() if not complete(p,n)]
        if missing:
            print('Pending:',*missing)
            if opts.join or set(targets).intersection(missing): sys.exit(1)
        else:
            join(parts)


if __name__=='__main__':
    main()
