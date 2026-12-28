"""Join the full Part Four camera takes against the approved Dinner-pilot mix.
Run with Blender's Python. --plan checks every interval without starting ffmpeg.
--test checks the complete edit pipeline using a small synthetic ramp.
"""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

import numpy as np
from dinner_night import ROOT, OUT, JOBS, ready

FPS = 24
PILOT = 'Dinner-pilot'
FINAL = OUT/'Crime-Kickers-Part-Four.mp4'
timeline=json.loads((OUT/(PILOT+'-edit.json')).read_text())
TOTAL=sum(n for _,_,n in timeline)

def plan():
    # Zero-based, half-open source windows. Cuts sit on the same frames as
    # the dialogue even where the old chase had different pauses or lines.
    rows=[]
    used={k:0 for k in JOBS}
    clock=0
    def take(name,end,lo=None,hi=None):
        nonlocal clock
        if lo is None:
            lo=used[name]
            hi=lo+end-clock
        assert 0<=lo<hi<=JOBS[name][0] and clock<end,(name,lo,hi,clock,end)
        rows.append((clock,end-clock,name,lo,hi))
        used[name]=hi
        clock=end
    take('title',79)
    take('hall',137,6,64)
    take('hall',195,72,130)
    take('river',314)
    take('hoist',349)
    take('delivery',420)
    take('setup',528,0,72)
    take('patrol',677,0,96)
    take('dinner',1038)
    take('cold',1254)
    take('dinner',1338)
    take('cold',1412)
    take('hide',1482)
    take('wall',1556,0,72)
    take('wall',1626,72,144)
    take('wall',1688,144,204)
    take('escape',1723,26,61)
    take('cold',1941)
    take('alarm',2021,0,96)
    take('clock',2105,0,60)
    take('alarm',2188,110,192)
    take('run',2334,0,168)
    take('run',2439,168,264)
    take('catch',2613,0,180)
    take('cold',2685)
    take('warm',2898,0,216)
    take('dinner',3001)
    take('cold',3183)
    take('dinner',3378)
    take('route',3487)
    take('clock',3529,60,96)
    take('clock',3571,96,168)
    take('cold',3613)
    take('dinner',3655)
    take('route',4042)
    take('carry',4124,0,54)
    take('carry',4202,54,120)
    take('hoist',4273)
    take('dinner',4509)
    take('setup',4547,72,92)
    take('dinner',4674)
    take('bolts',4716)
    take('hoist',4788)
    take('setup',4825,92,116)
    take('setup',4861,116,146)
    take('dinner',4939)
    take('setup',4968,138,146)
    take('hoist',4997)
    take('dinner',5033)
    take('bolts',5057)
    take('hoist',5068)
    take('picnic',5100)
    take('hoist',5275)
    take('picnic',5335)
    take('pass',5479)
    take('end',5575)
    take('tag',5907)
    assert clock==TOTAL
    boundaries={a for p,a,n in timeline}
    assert all(t in boundaries for t,*_ in rows)
    for k in ('cold','dinner','route','hoist','picnic','tag','pass','setup','bolts','carry'):
        assert used[k]==JOBS[k][0],(k,used[k])
    assert all(used.values())
    return rows

def probe(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))['streams']

FF=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']
def decode(file,w,h,lo,n):
    cmd=FF+['-i',file,'-an','-sn','-vf',f'trim=start_frame={lo}:end_frame={lo+n}',
            '-fps_mode','passthrough','-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as decoder:
        for i in range(n):
            data=decoder.stdout.read(w*h*3//2)
            if len(data)!=w*h*3//2:
                raise RuntimeError(f'Short read from {file} frame {lo+i}')
            yield data
        assert decoder.wait()==0

def sample(data,w,h):
    # Single-channel contact sheets averaged over blocks for edit verification.
    return np.frombuffer(data,dtype=np.uint8,count=w*h).reshape(
        27,h//27,48,w//48).mean((1,3),dtype=np.float32)

def assemble(files,rows,w,h,path,*,mix_name=PILOT,total=TOTAL):
    mix=OUT/(mix_name+'-mix.m4a')
    captions=OUT/(mix_name+'-en.srt')
    cmd=FF+['-y','-f','rawvideo','-video_size',f'{w}x{h}','-pixel_format','yuv420p','-framerate','24',
            '-colorspace','bt709','-color_trc','iec61966-2-1','-color_primaries','bt709','-color_range','tv',
            '-i','pipe:0','-i',mix,'-i',captions,'-map','0:v','-map','1:a','-map','2:s',
            '-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-pix_fmt','yuv420p',
            '-color_primaries','bt709','-colorspace','bt709','-color_trc','iec61966-2-1',
            '-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng',
            '-metadata','title=Crime Kickers — Part Four','-movflags','+faststart',path]
    reference=[]
    with sp.Popen(cmd,stdin=sp.PIPE) as encoder:
        try:
            for t,n,name,lo,hi in rows:
                assert len(reference)==t
                # Limit memory to a single decoded frame. Never blend across a cut.
                count=0
                for j,data in enumerate(decode(files[name],w,h,lo,hi-lo)):
                    until=round((j+1)*n/(hi-lo))
                    if until>count:
                        small=sample(data,w,h)
                        for _ in range(until-count):
                            encoder.stdin.write(data)
                            reference.append(small)
                        count=until
                print('Joined',name,t,n,flush=True)
        finally:
            encoder.stdin.close()
        assert encoder.wait()==0
    v,a,s=probe(path)
    assert int(v['nb_frames'])==total and v['r_frame_rate']=='24/1'
    assert v['width']==w and v['height']==h and s['tags']['language']=='eng'
    assert abs(float(v['duration'])-float(a['duration']))<.03
    # Check the exact AAC stream against the mix selected for this cut.
    def digest(file):
        return sp.check_output(FF+['-i',file,'-map','0:a:0','-c:a','copy','-f','hash','-'])
    assert digest(path)==digest(mix)
    diff=[]
    black=[]
    for i,buf in enumerate(decode(path,w,h,0,total)):
        y=sample(buf,w,h)
        diff.append(float(abs(y-reference[i]).mean()))
        if y.max()<23:
            black.append(i)
    if max(diff)>=3:
        print('bad samples',sum(d>3 for d in diff),[(j, round(d,2)) for j,d in enumerate(diff) if d>3][:20])
    assert max(diff)<3.0,(max(diff),int(np.argmax(diff)))
    assert not black,black[:20]
    return dict(frames=total,width=w,height=h,fps=FPS,seconds=total/FPS,
                max_luma_difference=max(diff),audio_identical=True,english_captions=True)

def main():
    rows=plan()
    print(len(rows),'intervals,',TOTAL,'frames,',TOTAL/FPS,'seconds')
    if '--plan' in sys.argv:
        return
    if '--test' in sys.argv:
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            source=Path(folder)/'ramp.mp4'
            sp.run(FF+['-f','lavfi','-i','testsrc2=size=192x108:rate=24','-frames:v','1262',
                       '-threads','1','-preset','ultrafast','-c:v','libx264',source],check=True)
            print(assemble(dict.fromkeys(JOBS,source),rows,192,108,Path(folder)/'check.mp4'))
        return
    missing=[k for k in JOBS if not ready(k)]
    if missing:
        sys.exit(f'Incomplete takes {missing}')
    tmp=ROOT/'building.mp4'
    report=assemble({k:ROOT/k/'picture.mp4' for k in JOBS},rows,1920,1080,tmp)
    tmp.replace(FINAL)
    (ROOT/'verification.json').write_text(json.dumps(report,indent=2))
    print(FINAL,report,flush=True)
    # The local pass flags flashes and silent patches for the next viewing.
    # No transcription service or external upload is involved here.
    with (ROOT/'playback.log').open('wb') as log:
        proc=sp.run([sys.executable,'check.py',FINAL,ROOT/'flashes'],
                    stdout=log,stderr=sp.STDOUT)
        if proc.returncode:
            print('Playback check needs review',proc.returncode,flush=True)

if __name__=='__main__':
    main()
