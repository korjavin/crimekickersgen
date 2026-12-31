"""FilmCraft board, English subtitle cues and a compact viewing copy. Run from film."""
from two_tries import *
import math,textwrap

def ff(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','1',*args],check=True)

def stamp(f):
    m=round(f*1000/24)
    return f'00:{m//60000:02d}:{m//1000%60:02d},{m%1000:03d}'

def picture(k,n):
    src=out/(k+'.png')
    dest=out/f'{k}-{n}.mp4'
    if not dest.exists() or dest.stat().st_mtime<src.stat().st_mtime:
        rate=.065 if k in ('one','fist','audience','pull','realise','twice') else .026
        z=f'1+{rate}*on/{n}'
        if k in ('switch','hole','ovation','sun'): z=f'1+{rate}*(1-on/{n})'
        # Keep the robot screen right when the chair rolls in.
        orient='hflip,' if k=='chair' else ''
        temp=dest.with_suffix('.tmp.mp4')
        ff('-i',src,'-vf',f'{orient}scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z={z}:x=iw/2-iw/zoom/2:y=ih/2-ih/zoom/2:d={n}:s=1280x720:fps=24,format=yuv420p',
           '-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-threads','2','-crf','19',temp)
        temp.replace(dest)
    return str(dest)

def mix():
    plan=json.loads((out.parent/'story-2.json').read_text())
    plan['name']='One More Time · Two tries'
    plan['picture']=plan['picture'][:1]
    tracks=plan['sound']
    for tr in tracks.values(): tr['clips']=[c for c in tr['clips'] if c[1]==0]
    start=432
    cuts={}
    subs=[(116,188,'[three slow claps]'),(226,253,'Everybody out?'),(322,366,'Nobody in there is breathing.')]
    for i,(k,d,v,words) in enumerate(rows):
        cuts.setdefault(k,[start,0])
        n=round(d*24)
        if v:
            data=json.loads(path(i).with_suffix('.json').read_text())
            assert data['said']==[v,words]
            length=math.ceil(data['letters'][-1][-1]*24)
            n=max(n,length+14)
            at=start+5
            tracks['Narrator' if v==N else 'Voices']['clips'].append([str(path(i)),at,None])
            subs.append((at,at+max(24,length+4),words.replace("Tybee","Tiebi")))
        cuts[k][1]+=n
        start+=n
    print('Duration',start/24,flush=True)
    for k,label in [('rip','cardboard tears'),('answer','three slow claps')]:
        at,n=cuts[k]
        subs.append((at,at+n-2,'['+label+']'))
    subs.sort()
    assert all(a<b and b<=c for (a,b,_),(c,_,_) in zip(subs,subs[1:]))
    (out/'times.json').write_text(json.dumps(cuts))
    (out/'Two-tries-en.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{textwrap.fill(t,42)}\n\n' for j,(a,b,t) in enumerate(subs,1)))
    if '--times' in sys.argv: return
    for k,(a,n) in cuts.items():
        if '--sound' in sys.argv: break
        if '--prepare' in sys.argv and not (out/(k+'.png')).exists(): continue
        plan['picture'].append([picture(k,n),a,n])
    if '--prepare' in sys.argv: return
    def mark(k): return cuts[k][0]
    for k,offset,name in [('boots',0,'five_silk'),('clap',0,'five_claps'),('again',0,'five_claps'),
        ('chair',.4,'tries_seat'),('switch',.2,'six_squeak'),('door',0,'five_steps'),
        ('copy',.3,'tries_clunk'),('ready',3,'tries_drum'),('launch',0,'tries_burst'),('patch',1.8,'tries_flutter'),
        ('star',0,'five_glint'),('one',0,'tries_clunk'),('rise',0,'tries_seat'),
        ('pull',0,'tries_strain'),('rip',0,'tries_tear'),('fist',.2,'six_squeak'),
        ('exit',.6,'five_steps'),('carry',0,'tries_seat'),('answer',0,'five_three'),
        ('tape',.5,'tries_tape'),('mend',1,'five_glint'),('slow',0,'tries_drum'),
        ('moon',.7,'five_glint'),('cheer',0,'five_ovation'),('laugh',.9,'tries_child'),
        ('ovation',0,'five_ovation'),('home',1,'five_steps'),('sun',0,'tries_sun'),
        ('twice',1.8,'six_squeak')]:
        at=mark(k)+round(offset*24)
        for track in ('Effects 1','Effects 2'):
            fx=tracks[track]['clips']
            if not fx or fx[-1][1]+fx[-1][2]<=at: break
        else: raise ValueError(k)
        src=sound/'fx'/(name+'.mp3')
        duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
        gain={'tries_clunk':8,'tries_seat':5,'tries_drum':-5,'tries_sun':-5}.get(name)
        if gain:
            dest=out/(name+'.wav')
            ff('-i',src,'-af',f'volume={gain}dB,alimiter=limit=0.93:level=false','-ar','48000',dest)
            src=dest
        fx.append([str(src),at,min(start-at,int(duration*24))])
    tracks['Music']['db']=-3
    for name,a,b in [('six_a',432,mark('give')),('five_moon_show',mark('give'),mark('stop')),('three_relay',mark('stop'),mark('rip')),('six_b',mark('fist'),mark('answer')),('six_c',mark('turn'),mark('slow')),('three_home',mark('slow'),mark('ovation')),('ending',mark('ovation'),start)]:
        n=b-a
        dest=out/(name+'.wav')
        fade=.15 if name=='three_relay' else 1.1
        ff('-i',sound/'music'/(name+'.mp3'),'-af',f'afade=t=in:d=0.5,afade=t=out:st={n/24-fade}:d={fade}','-t',str(n/24),'-ar','48000',dest)
        tracks['Music']['clips'].append([str(dest),a,n])
    if '--sound' in sys.argv:
        # Temporary listening pass, never replace the picture project.
        ff('-f','lavfi','-i','color=black:s=320x180:r=24','-frames:v',str(start),'-threads','2','-preset','ultrafast',out/'listen-bed.mp4')
        plan['size']=[320,180]
        plan['picture']=[[str(out/'listen-bed.mp4'),0,start]]
        temp=out/'listen.json'
        temp.write_text(json.dumps(plan))
        subprocess.run([sys.executable,root/'cut.py',temp,out/'listen.mp4'],check=True)
        return
    assert sum(c[2] for c in plan['picture'])==start
    timeline=out/'two-tries.json'
    timeline.write_text(json.dumps(plan))
    subprocess.run([sys.executable,root/'cut.py',timeline,out/'two-tries.mp4'],check=True)
    ff('-i',out/'two-tries.mp4','-c:v','libx264','-threads','2','-preset','veryfast','-crf','22','-maxrate','3400k','-bufsize','6800k','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'One-More-Time-storyboard.mp4')
    verify()

def verify():
    dest=out/'One-More-Time-storyboard.mp4'
    plan=json.loads((out/'two-tries.json').read_text())
    total=0
    for src,a,n in plan['picture']:
        assert total==a,src
        total+=n
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))
    streams={s['codec_type']:s for s in info['streams']}
    assert int(streams['video']['nb_frames'])==total
    assert abs(float(streams['audio']['duration'])-total/24)<.1
    ff('-xerror','-i',dest,'-f','null','-')
    print(total,'frames decoded')

if __name__=='__main__':
    if '--verify' in sys.argv: verify()
    else: mix()
