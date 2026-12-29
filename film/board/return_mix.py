"""Revised trial, preserving earlier projects. Run after return_story.py --voices."""
import json
from pathlib import Path
import subprocess
import sys
from return_story import root,out,sound,blocks,N

def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1',*args],check=True)

def clip(k,d):
    src=root/'board/pics'/f'{k}.png'
    dest=out/f'{k}-{d}.mp4'
    if not dest.exists() or dest.stat().st_mtime<src.stat().st_mtime:
        temp=dest.with_suffix('.tmp.mp4')
        ff('-i',src,'-vf',f'scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z=1+0.035*on/{24*d}:x=iw/2-iw/zoom/2:y=ih/2-ih/zoom/2:d={24*d}:s=1280x720:fps=24,format=yuv420p',
           '-frames:v',str(d*24),'-c:v','libx264','-preset','veryfast','-threads','2','-crf','19',temp)
        temp.replace(dest)
    return str(dest)

def mix():
    plan=json.loads((out.parent/'story-2.json').read_text())
    plan['name']='One More Time · The empty seat'
    plan['picture']=[x for x in plan['picture'] if x[1]<75*24]
    tracks=plan['sound']
    for tr in tracks.values():
        tr['clips']=[x for x in tr['clips'] if x[1]<75*24]
    tracks['Music']['clips'][0][2]=57*24
    pos=75
    starts={}
    lines=[]
    for pics,cues in blocks:
        for i,(at,v,words) in enumerate(cues):
            path=sound/f'return_{pics[0][0]}_{i}.mp3'
            meta=json.loads(path.with_suffix('.json').read_text())
            assert meta['said']==[v,words],path
            start=round((pos+at)*24)
            if lines and start/24-lines[-1][1]<.2:
                raise ValueError(f'Overlap at {words}')
            lines.append((start/24,start/24+meta['letters'][-1][-1],words))
            tracks['Narrator' if v==N else 'Voices']['clips'].append([str(path),start,None])
        for k,d in pics:
            starts.setdefault(k,pos)
            plan['picture'].append([clip(k,d),pos*24,d*24])
            pos+=d
    for key,at,name in [('611a',1,'five_steps'),('611b',.25,'five_three'),('611e',.25,'five_three'),
                        ('612g',.6,'five_silk'),('613c',2,'five_rattle'),('613e',.3,'five_lid'),
                        ('614b',.2,'five_steps'),('614c',.4,'five_three'),('605b',2,'crack'),
                        ('605g',.15,'five_ovation'),('606a',0,'crack'),('606e',0,'six_squeak'),
                        ('606e',1.4,'six_three'),('607c',.1,'grow'),('608b',.25,'five_three'),
                        ('608e',0,'five_ovation'),('608g',.25,'five_three')]:
        tracks['Effects 1']['clips'].append([str(sound/'fx'/f'{name}.mp3'),round((starts[key]+at)*24),None])
    # Original series cues. Leave the first reply from outdoors, the box and
    # the three knocks exposed. Reprise the hand theme from Part Two.
    for key,name,seconds in [('603a','two_home',8),('611c','three_left',21),
        ('611g','three_relay',24),('304b','three_finger',9),('306cb','two_beach',10),('612c','two_dark',12),
        ('612e','alone',26),('613c','two_box',13),('613e','three_home',19),
        ('614a','dad',15),('614d','four_home',15),('605a','five_moon_show',25),
        ('605f','two_choice',22),('615b','two_hand',22),('607e','three_tea',16),
        ('608c','four_walk',24),('616a','ending',17)]:
        start=starts[key]
        path=out/f'{name}-{seconds}.wav'
        if not path.exists():
            ff('-i',sound/'music'/f'{name}.mp3','-af',f'afade=t=in:d=0.6,afade=t=out:st={seconds-1.25}:d=1.2','-t',str(seconds),'-ar','48000',path)
        tracks['Music']['clips'].append([str(path),start*24,seconds*24])
    for tr in tracks.values():
        tr['clips'].sort(key=lambda x:x[1])
        for (_,a,n),(_,b,_) in zip(tr['clips'],tr['clips'][1:]):
            if n: assert a+n<=b,(a,n,b)
    (out/'lines.txt').write_text('\n'.join(f'{a:.2f} {text}' for a,_,text in lines))
    name='return'
    n=1
    while any((out/f'{name}.{ext}').exists() for ext in ('json','fcproj','mp4')):
        n+=1
        name=f'return-{n}'
    timeline=out/f'{name}.json'
    timeline.write_text(json.dumps(plan))
    subprocess.run([sys.executable,root/'cut.py',timeline,out/f'{name}.mp4'],check=True)

if __name__=='__main__':
    if '--prepare' in sys.argv:
        for pics,_ in blocks:
            for k,d in pics:
                if (root/'board/pics'/f'{k}.png').exists(): clip(k,d)
    else:
        mix()
