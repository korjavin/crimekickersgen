"""Insert Pho-boman's decision into the verified 24 fps Dinner cut.

From film/ with Blender's bundled Python, use --render for missing inserts,
--prepare for audio and subtitles only, or no arguments to assemble.
The original Full HD cut and its timeline remain available.
"""
import json
import re
import subprocess as sp
import sys
import numpy as np
import dinner_finish as edit
import dinner_night as night

ROOT, OUT = edit.ROOT, edit.OUT
NAME = 'Dinner-choice'
TARGET = OUT/'Crime-Kickers-Part-Four-Choice.mp4'
CUT = 3378
RATE = 48000
UNIT = RATE // edit.FPS
NEW = {'decision': (56,'s4meal'), 'approach': (66,'s4shortcut')}
# The close-up of the child interrupts his look, before the turn.
STEPS = [('decision',0,22),('window',0,22),('decision',22,56),('approach',0,66)]
EXTRA = sum(b-a for _,a,b in STEPS)
TOTAL = edit.TOTAL + EXTRA


def revised():
    rows=[]
    for t,n,name,a,b in edit.plan():
        if t==CUT:
            at=t
            for source,lo,hi in STEPS:
                rows.append((at,hi-lo,source,lo,hi))
                at+=hi-lo
        rows.append((t+(EXTRA if t>=CUT else 0),n,name,a,b))
    pos=0
    for t,n,*_ in rows:
        assert t==pos
        pos+=n
    assert pos==TOTAL and rows[-1][:3]==(5575+EXTRA,332,'tag')
    return rows


def pcm(path):
    data=sp.check_output(edit.FF+['-i',path,'-map','0:a','-ar',str(RATE),
                                 '-ac','2','-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4').reshape(-1,2)


def prepare():
    # Keep every voice take intact. The pilot score already fades at CUT.
    before=pcm(OUT/(edit.PILOT+'-mix.m4a'))[:edit.TOTAL*UNIT]
    mid=np.zeros((EXTRA*UNIT,2),'f')
    def effect(wave,frame,peak,duration):
        i=frame*UNIT
        clip=wave[:min(len(mid)-i,int(duration*RATE))].copy()
        fade=min(len(clip)//3,2400)
        clip[:fade]*=np.linspace(0,1,fade)[:,None]
        clip[-fade:]*=np.linspace(1,0,fade)[:,None]
        mid[i:i+len(clip)]+=clip*(peak/np.max(np.abs(clip)))
    air=pcm(night.FILM/'sound/board/fx/wind.mp3')
    step=pcm(night.FILM/'sound/fx/step.mp3')
    effect(air,12,.085,1.58)
    effect(air,69,.105,3.8)
    for i,f in enumerate((59,70,78,84,91,97,103,110,116,122,129,137)):
        effect(step,f,.11 if i%2 else .077,.34)
    # End the wind before the first scanner pulse.
    i=CUT*UNIT
    out=np.concatenate([before[:i],mid,before[i:]])
    assert len(out)==TOTAL*UNIT and np.max(np.abs(mid))<1
    sp.run(edit.FF+['-y','-f','f32le','-ar',str(RATE),'-ac','2','-i','-',
                    '-c:a','aac','-b:a','192k',OUT/(NAME+'-mix.m4a')],
           input=out.tobytes(),check=True)
    def shift(match):
        h,m,s,ms=map(int,match.groups())
        stamp=((h*60+m)*60+s)*1000+ms
        if stamp>=CUT*1000/edit.FPS:
            stamp+=round(EXTRA*1000/edit.FPS)
        minutes,rem=divmod(stamp,60000)
        return f'{minutes//60:02}:{minutes%60:02}:{rem//1000:02},{rem%1000:03}'
    raw=(OUT/(edit.PILOT+'-en.srt')).read_text()
    (OUT/(NAME+'-en.srt')).write_text(re.sub(r'(\d\d):(\d\d):(\d\d),(\d{3})',shift,raw))
    (OUT/(NAME+'-edit.json')).write_text(json.dumps(revised(),indent=1))


def main():
    if '--render' in sys.argv:
        night.JOBS.update(NEW)
        for k in NEW:
            if not night.run(k):
                sys.exit(1)
        return
    prepare()
    if '--prepare' in sys.argv:
        return
    rows=revised()
    # A closer return to the child, using the same frames before the thaw.
    window=ROOT/'choice-window.mp4'
    sp.run(edit.FF+['-y','-ss',str(733/24),'-i',ROOT/'cold/picture.mp4',
                    '-vf','crop=1280:720:354:264,scale=1920:1080:flags=lanczos',
                    '-frames:v','22','-an','-c:v','libx264','-threads','2',
                    '-crf','12','-preset','veryfast',window],check=True)
    files={name:ROOT/name/'picture.mp4' for name in {*night.JOBS,*NEW}}
    for k,path in files.items():
        v=edit.probe(path)[0]
        assert int(v['nb_frames'])==(NEW if k in NEW else night.JOBS)[k][0]
        assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'24/1')
    files['window']=window
    tmp=ROOT/'choice-building.mp4'
    report=edit.assemble(files,rows,1920,1080,tmp,mix_name=NAME,total=TOTAL)
    tmp.replace(TARGET)
    (ROOT/'choice-verification.json').write_text(json.dumps(report,indent=2))
    print(report,flush=True)


if __name__=='__main__':
    main()
