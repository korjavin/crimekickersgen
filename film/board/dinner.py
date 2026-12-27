"""Add --escape for the dock ending. Render extra scenes with bash batch/dinner_escape.sh bolts route hoist picnic.
From film/ use Python with numpy. The 3D stills come from batch/dinner.sh and batch/dinner_new.sh.
--audio builds the exact timing, stereo mix and captions alone. No API calls.
"""
from pathlib import Path
import json,sys,subprocess as sp,struct
import numpy as np
from functools import lru_cache

film=Path(__file__).resolve().parents[1]
out=film.parent/'out/film4/dinner'
sound=film/'sound/board'
rate=24000
fps=24
unit=rate//fps
# Each line runs through all the camera cuts on its row. Numbers are frames in the scene source.
# Leave room for reactions. The same word takes resume after the two freezes.
cut=[
('title48','',3.3,'','four_open'),
('hall36','401a_0',2.4,'tap'),
('hall117','401b_0',2.4,'lock'),
('river46 river109','city',4.9,'sea'),
('crate1 crate2','box',4.2,'army'),
('patrol26 patrol70','hunt',6.2,''),
('dinner4 dinner1','cook',5.7,'bubble','four_walk'),
('dinner2 dinner3','invite',6.1,''),
('cold1','bread<',1.8,'wind'),
('cold2 cold3','window',5.2,'freeze','-'),
('cold4','bread>',1.5,'melt'),
('dinner3','window2',3.5,'','four_walk'),
('cold5','heard',3.1,'lock'),
('hide30 hide88','402f_0',2.5,'army','four_paws'),
('wall28 wall70','primm',3.1,'phase'),
('wall106','key',2.9,'tap'),
('wall164 wall195','apology',2.6,''),
('escape44','',1.45,'doors'),
('cold6 cold7 cold8','orders',7.4,'wind','four_ice'),
('cold9 alarm23 alarm62','spread',5.0,'spark'),
('clock8 alarm91','heat',5.7,'wind'),
('run30 run87','run',4.0,'../../fx/step'),
('run107','legs',2.1,''),
('run197 run230 catch36','small',6.2,'shrink'),
('catch73 catch123 catch161','caught',5.1,'fansnap'),
('cold15 warm86','potato',5.2,'melt','four_mitts'),
('warm136','hot',2.3,''),
('warm193','hands',3.5,''),
('dinner13','outside',4.3,''),
('cold10 cold13 cold14 cold11','girl',7.2,'wind'),
('dinner14 dinner15','why',3.9,''),
('dinner16','plan',3.4,''),
('crate3','',2.7,'../../fx/step','-'),
('crate4','farewell<',2.1,''),
('dinner5','',1.6,''),
('crate5','found',2.0,'freeze'),
('crate6 clock34 clock80 cold12','quiet',8.4,'doors','four_open'),
('crate7','lift',3.4,'../../fx/creak'),
('crate8','',2.0,'../../fx/heavy'),
('crate9 crate10','lift2',4.3,'army'),
('crate11 crate12','',4.4,'sea','-'),
('dinner6 dinner7','',3.4,'melt'),
('dinner8','farewell>',1.7,''),
('dinner9','',2.1,'pour','four_walk'),
('dinner10','answer',2.2,''),
('dinner11','bread2',3.6,''),
('dinner12','',4.0,'bubble'),
('end56','',4.5,''),
]
extended='--escape' in sys.argv
name='Dinner-escape' if extended else 'Dinner'
if extended:
    cut=cut[:4]+[
        ('hoist1 crate1 crate2','box',4.4,'army'),
        ('bolts20 bolts1 bolts2 bolts3','bolts',4.5,'../../fx/creak'),
    ]+cut[5:next(i for i,row in enumerate(cut) if row[0]=='crate3')]+[
        ('route1','found',2.45,'../../fx/heavy','-'),
        ('route2','farewell<',2.1,''),
        ('clock34 clock80 cold12 dinner5','quiet',7.0,'doors','four_open'),
        ('route3','escort',4.1,'army'),
        ('route4','door',3.3,''),
        ('route5 route6 route7','early',4.45,'../../fx/step'),
        ('route8 route9 route10','',4.3,''),
        ('crate7','lift',3.4,'../../fx/creak'),
        ('crate8','',1.45,'../../fx/heavy'),
        ('crate9 hoist2','load',3.6,'machine','-'),
        ('crate12 dinner6 dinner7','',3.5,'melt'),
        ('dinner8','farewell>',1.5,''),
        ('dinner9','',2.25,'pour','four_walk'),
        ('dinner10','answer',2.15,''),
        ('dinner11 bolts4','butter',2.65,''),
        ('dinner12','slice',2.7,''),
        ('dinner10','lube',2.0,''),
        ('bolts5 bolts6 bolts7 bolts8','',1.75,'','four_range'),
        ('hoist3 hoist4','',3,'../../fx/creak'),
        ('bolts9 bolts11 dinner8','job',4.6,''),
        ('dinner11','ready',1.6,''),
        ('bolts12 hoist4','one',2.4,''),
        ('dinner12','three',1.25,'','-'),
        ('bolts14 bolts15 bolts16 bolts17','',1.0,''),
        ('hoist5 picnic1 picnic2 picnic3','',1.8,'roll','four_slide'),
        ('hoist6 hoist7 hoist8','',2.15,''),
        ('hoist9 hoist10','',2.3,'hatch'),
        ('hoist11 hoist12','',2.85,'sea'),
        ('picnic4','',2.5,'bubble','four_walk'),
        ('picnic5','last',3.2,''),
        ('picnic6 picnic7 picnic8','',5,''),
        ('end56','',4,''),
    ]

@lru_cache(maxsize=12)
def audio(path):
    raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',path,'-ar',str(rate),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)

def scaled(x,db,fade=.01):
    # Stable gain for an entire line, including breaths.
    a=x.astype('f')
    a*=10**(db/20)/max(.0001,np.sqrt(np.mean(a*a)))
    n=min(len(a)//2,round(rate*fade))
    if n:
        ramp=np.linspace(0,1,n)[:,None]
        a[:n]*=ramp
        a[-n:]*=ramp[::-1]
    return a

def read(name):
    key=name.rstrip('<>')
    p=(sound if key[0].isdigit() else sound/'dinner')/key
    meta=json.loads(p.with_suffix('.json').read_text())
    text=meta['said'][1]
    a=scaled(audio(p.with_suffix('.mp3')),-17.8)
    if name[-1] in '<>':
        idx=text.rindex(' ')
        _,lo,hi=meta['letters'][idx]
        point=round((lo+hi)*rate/2)
        n=round(.005*rate)
        if name[-1]=='<':
            a=a[:point]
            a[-n:]*=np.linspace(1,0,n)[:,None]
            text=text[:idx]+'…'
        else:
            a=a[point:]
            a[:n]*=np.linspace(0,1,n)[:,None]
            text='…'+text[idx+1:]
    return a,text

def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def mix():
    pictures=[]; subs=[]; score=[]; cues=[]; speech=[]
    start=0
    for pics,line,length,fx,*theme in cut:
        if theme: score.append((start,theme[0]))
        if fx:cues.append((start,fx))
        if pics=='crate3':
            for at in (18,39,58):cues.append((start+at,'../../fx/step'))
        if line=='quiet' and not extended:cues.append((start+60,'lid'))
        if line=='bolts':cues.append((start+round(length*fps*.76),'../../fx/key'))
        if line=='early':
            for at in (8,15,22,29):cues.append((start+at,'../../fx/step'))
        if pics.startswith('route8'):cues.append((start+70,'lid'))
        if pics.startswith('bolts14'):
            for at in (0,6,12,18):cues.append((start+at,'../../fx/key'))
        if pics.startswith('hoist6'):cues.append((start+18,'clang'))
        if line=='orders':cues.append((start+111,'freeze'))
        if line=='run':
            for at in range(7,86,9):cues.append((start+at,'../../fx/step'))
        if line=='girl':cues.append((start+85,'wind'))
        frames=round(length*fps)
        if line:
            a,text=read(line)
            frames=max(frames,round(len(a)/unit)+19)
            speech.append(((start+7)*unit,a))
            t=(start+7)/fps
            end=min((start+frames-1)/fps,t+max(1.05,len(a)/rate+.14))
            groups=[text]
            split=[t,end]
            if len(text)>73:
                mid=min((i for i,c in enumerate(text) if c==" " and 20<i<len(text)-20),
                        key=lambda i:abs(len(text)/2-i)-(15 if text[i-1] in '.,' else 0))
                groups=[text[:mid],text[mid+1:]]
                letters=json.loads((sound/'dinner'/(line+'.json')).read_text())['letters']
                split.insert(1,t+letters[mid][2])
            for j,g in enumerate(groups):
                if len(g)>41:
                    mid=min((i for i,c in enumerate(g) if c==' '),key=lambda i:abs(len(g)/2-i))
                    g=g[:mid]+'\n'+g[mid+1:]
                subs.append(f'{len(subs)+1}\n{stamp(split[j])} --> {stamp(split[j+1])}\n{g}\n')
        shots=pics.split()
        for i,k in enumerate(shots):
            scene=k.rstrip('0123456789')
            f=int(k[len(scene):])
            img=f'{scene}/still_{f:04}.png'
            pictures.append((img,start+round(i*frames/len(shots)),round((i+1)*frames/len(shots))-round(i*frames/len(shots))))
        start+=frames
    (out/(name+'-en.srt')).write_text('\n'.join(subs))
    (out/(name+'-edit.json')).write_text(json.dumps(pictures,indent=1))
    print(len(pictures),'shots,',start,'frames,',start/fps,'seconds',flush=True)
    master=np.zeros((start*unit,2),'f')
    def place(i,a):
        n=min(len(a),len(master)-i)
        master[i:i+n]+=a[:n]
    for i,a in speech:place(i,a)
    for f,k in cues:
        a=audio(sound/'fx'/(k+'.mp3'))
        place(f*unit,scaled(a[:int(rate*2.7)],-30 if k in ('army','wind') else -28,.07))
    for (f,k),(end,_) in zip(score,score[1:]+[(start,None)]):
        if k=='-':continue
        samples=(end-f)*unit
        src=audio(sound/'music'/(k+'.mp3'))
        if len(src)<samples-rate*2:
            print('repeat',k,(samples-len(src))/rate)
            src=np.concatenate([scaled(src,-20,.32)]*2)
        db=-22 if f==score[-1][0] else -24
        a=scaled(src[:samples],db,.45)
        if end==start:a[-2*rate:]*=np.linspace(1,0,rate*2)[:,None]
        place(f*unit,a)
    # Soft limiter, with headroom for AAC.
    master=.84*np.tanh(master/.84)
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-ar','48000',
            '-c:a','aac','-b:a','192k',out/(name+'-mix.m4a')],input=master.tobytes(),check=True)
    return pictures

def assemble(pictures):
    entries=[]
    for path,at,n in pictures:
        if not (out/path).exists():raise FileNotFoundError(path)
        source=out/path
        with source.open('rb') as img:
            size=struct.unpack('>II',img.read(24)[16:])
        if size!=(960,540):
            path='scaled/'+path.replace('/','_')
            (out/path).parent.mkdir(exist_ok=True)
            if not (out/path).exists() or (out/path).stat().st_mtime<source.stat().st_mtime:
                sp.run(['magick','-limit','thread','1',source,'-resize','960x540','-depth','8',
                        'PNG32:'+str(out/path)],check=True)
        entries.append(f"file '{path}'\noption framerate 24\nduration {n/24:.9f}\n")
    entries.append(f"file '{path}'\noption framerate 24\n")
    listing=out/'shots.ffconcat'
    listing.write_text('ffconcat version 1.0\n'+''.join(entries))
    length=sum(n for _,_,n in pictures)
    target=out/'assembling.mp4'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-safe','0','-f','concat','-i',listing,
            '-i',out/(name+'-mix.m4a'),'-i',out/(name+'-en.srt'),'-map','0:v','-map','1:a','-map','2:s',
            '-filter_threads','1','-vf','fps=24,scale='+('768:432' if extended else '960:540')+':out_color_matrix=bt709,format=yuv420p',
            '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-c:v','libx264','-preset','veryfast','-crf','18' if extended else '15','-threads','2','-c:a','copy','-c:s','mov_text',
            '-metadata:s:s:0','language=eng','-t',str(length/fps),'-movflags','+faststart',target],check=True)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))
    v,a,s=data['streams']
    assert int(v['nb_frames'])==length and abs(float(v['duration'])-float(a['duration']))<.03
    target.replace(out/(name+'.mp4'))
    print(out/(name+'.mp4'))

if __name__=='__main__':
    pictures=mix() if '--join' not in sys.argv else json.loads((out/(name+'-edit.json')).read_text())
    if '--audio' not in sys.argv:assemble(pictures)
