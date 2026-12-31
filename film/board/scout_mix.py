"""One More Time, the scout board. Run after scout.py --art, --voices and --fx."""
from scout import *
from tries_mix import ff,stamp
import math,textwrap

# Keep the previous projects and picture masters read-only.
refs={'switch':'chairbow','wish':'chairwatch','star':'patchstar','sit':'seats','food':'caught','reply':'report','refuse':'report',
      'back':'office','back2':'office','still':'office','last':'office'}
archive={'cup':(3,294*24+5),'wrong':(3,298*24+20),'find':(3,300*24+15),'encore':(5,5300)}
gray=set('watch target grab caught food halt free'.split())
def clip(k,n):
    src=refs.get(k,k)
    if k=='leave':
        dest=out/f'home-{n}.mp4'
        ff('-i',old.out/'home-120.mp4','-frames:v',str(n),'-an','-c:v','libx264','-threads','2','-crf','18',dest)
        return dest
    if src in old.art and k not in art:
        return old.out/f'{src}-{n}.mp4'
    dest=out/f'{k}-{src}-{n}.mp4' if k in ('switch','wish','star','sit','hand','returns') else out/f'{k}-{n}.mp4'
    if k=='credits':
        subprocess.run(['magick','-size','1280x720','xc:#170f2f','-font','/System/Library/Fonts/Supplemental/Arial Bold.ttf','-gravity','center','-fill','#ffcc57','-pointsize','56','-annotate','+0-47','CRIME KICKERS','-fill','white','-pointsize','37','-annotate','+0+39','END OF PART SIX',out/'credits.png'],check=True)
    still=out/(src+'.png')
    if dest.exists() and dest.stat().st_mtime>(still.stat().st_mtime if still.exists() else 0): return dest
    if k in archive:
        ep,f=archive[k]
        if k=='cup': f=archive['wrong'][1]-n
        source=out.parent/'v2/pier1.mp4' if ep==3 else out.parents[1]/'film5/Crime-Kickers-Part-Five-Encore-v5.mp4'
        args=['-ss',str(f/24),'-i',source]
        vf='scale=1280:720,setsar=1'
    else:
        args=['-i',still]
        zoom={'returns':1.94,'food':1.62,'back':1.32,'back2':1.4,'reply':1.25,'refuse':1.34,'still':1.46,'last':1.56}.get(k,1)
        focus={'returns':.26,'food':.42,'reply':.3,'refuse':.7}.get(k,.5)
        push=.09 if k in ('last','order','grid','target','refuse') else .035
        if k=='credits': push=0
        vf=(f'scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,'
            f'zoompan=z={zoom}+{push}*on/{n}:x=iw*{focus}-iw/zoom/2:y=ih*{.33 if k=='food' else .5}-ih/zoom/2:d={n}:s=1280x720:fps=24')
    if k in gray or k in archive: vf+=',hue=s=0.16,eq=contrast=0.88:brightness=0.04'
    if k=='last': vf+=f',fade=out:s={n-10}:n=9'
    tmp=dest.with_suffix('.tmp.mp4')
    ff(*args,'-an','-vf',vf+',format=yuv420p','-frames:v',str(n),'-threads','2','-preset','veryfast','-crf','18',tmp)
    tmp.replace(dest)
    return dest

def mix():
    prev=json.loads((old.out/'two-tries.json').read_text())
    plan=dict(name='One More Time · The Scout',size=[1280,720],picture=prev['picture'][:1],sound={})
    tracks=plan['sound']
    for name,tr in prev['sound'].items(): tracks[name]={**tr,'clips':[]}
    tracks['Invitation']=prev['sound']['Invitation']
    cuts={}
    subs=[(116,188,'[three slow claps]'),(226,253,'Everybody out?'),(322,366,'Nobody in there is breathing.')]
    t=432
    for k,d,v,words,p in rows:
        cuts.setdefault(k,[t,0])
        n=round(d*24)
        if v:
            data=json.loads(p.with_suffix('.json').read_text())
            assert data['said']==[v,words]
            length=math.ceil(24*data['letters'][-1][-1])
            n=max(n,length+14)
            if v==listener:
                low=out/(k+'-low.wav')
                ff('-i',p,'-af','apad=pad_dur=0.12,aresample=48000,asetrate=40320,aresample=48000,atempo=1.190476',low)
                p=low
            tracks['Narrator' if v==N else 'Voices']['clips'].append([str(p),t+5,None])
            subs.append((t+5,t+5+max(24,length+4),words.replace('Tybee','Tiebi')))
        cuts[k][1]+=n
        t+=n
    print('Duration',t/24,flush=True)
    def mark(k): return cuts[k][0]
    for k,label in [('rip','cardboard tears'),('answer','three slow claps'),('grid','alarm beeps'),('hall','heavy footsteps')]:
        a,n=cuts[k]
        subs.append((a,a+n-2,'['+label+']'))
    subs.sort()
    assert all(a<b and b<=c for (a,b,_),(c,_,_) in zip(subs,subs[1:]))
    (out/'times.json').write_text(json.dumps(cuts))
    (out/'One-More-Time-Scout-en.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{textwrap.fill(w,42)}\n\n' for j,(a,b,w) in enumerate(subs,1)))
    if '--times' in sys.argv: return
    for k,(a,n) in cuts.items():
        if '--prepare' in sys.argv and k not in archive and k not in old.art and k not in ('credits','leave') and not (out/(refs.get(k,k)+'.png')).exists(): continue
        src=clip(k,n)
        frames=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',src]))
        assert frames==n,(src,frames,n)
        plan['picture'].append([str(src),a,n])
    if '--prepare' in sys.argv: return
    # Carry the old sound design by action, independent of changed edit points.
    original=json.loads((old.out/'times.json').read_text())
    fx=[]
    for track in ('Effects 1','Effects 2'):
        for file,a,n in prev['sound'][track]['clips']:
            k=next(k for k,(s,d) in original.items() if s<=a<s+d)
            if k in cuts: fx.append((file,mark(k)+a-original[k][0],n))
    for k,off,name in [('grab',0,'six_squeak'),('free',.3,'five_claps'),('returns',0,'five_steps'),('fan',0,'fansnap'),('spark',0,'spark'),
                       ('defend',0,'fansnap'),('stage',0,'tries_clunk'),('spectators',.5,'five_claps'),
                       ('cloud',0,'steam'),('relief',0,'tries_child'),('grid',.45,'scout_alarm'),('hall',0,'scout_stride'),('last',0,'scout_chair')]:
        file=sound/'fx'/(name+'.mp3')
        duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',file]))
        fx.append((str(file),mark(k)+round(off*24),int(duration*24)))
    for file,a,n in sorted(fx,key=lambda r:r[1]):
        for key in ('Effects 1','Effects 2'):
            dest=tracks[key]['clips']
            if not dest or dest[-1][1]+dest[-1][2]<=a: break
        else: raise ValueError(file)
        dest.append([file,a,n])
    music=[('cup','three_cold'),('encore','five_bow'),('boots','six_a'),('sit','five_moon_show'),
           ('stop','three_relay'),('rip',None),('fist','six_b'),('answer',None),('turn','six_c'),
           ('slow','three_home'),('ovation','ending'),('spark','two_beach'),('stage','three_tea'),
           ('soup','five_encore_show'),('grid',None),('hall','hook'),('last',None)]
    for (key,name),(nextkey,_) in zip(music,music[1:]):
        if not name: continue
        n=mark(nextkey)-mark(key)
        file=out/(name+'.wav')
        fade=.15 if key in ('stop','spark','hall') else .7
        ff('-i',sound/'music'/(name+'.mp3'),'-af',f'afade=t=in:d=0.35,afade=t=out:st={n/24-fade}:d={fade}','-t',str(n/24),'-ar','48000',file)
        length=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',file]))
        assert length+0.001>=n/24,(name,length,n)
        tracks['Music']['clips'].append([str(file),mark(key),n])
    assert sum(c[2] for c in plan['picture'])==t
    timeline=out/'scout-final.json'
    timeline.write_text(json.dumps(plan))
    if '--plan' in sys.argv: return
    # All panels are already 720p24. Export the sound once from FilmCraft
    # and keep the cut timings without a second full-size intermediate movie.
    master=out/'scout-final.wav'
    subprocess.run([sys.executable,root/'cut.py',timeline,master],check=True)
    sequence=out/'shots.ffconcat'
    sequence.write_text('ffconcat version 1.0\n'+''.join(
        f"file '{src}'\nduration {n/24:.9f}\n" for src,a,n in plan['picture']))
    target=out/'The-Scout.mp4'
    temp=target.with_suffix('.tmp.mp4')
    if '--remix' in sys.argv:
        assert json.loads((out/'scout-cut.json').read_text())['picture']==plan['picture']
        ff('-i',out/'Scout-storyboard.mp4','-i',master,'-map','0:v','-map','1:a',
           '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',temp)
        temp.replace(target)
        return
    ff('-f','concat','-safe','0','-i',sequence,'-i',master,'-map','0:v','-map','1:a',
       '-vf','setpts=N/(24*TB),setsar=1','-r','24','-pix_fmt','yuv420p',
       '-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-maxrate','3500k','-bufsize','7200k',
       '-c:a','aac','-b:a','192k','-movflags','+faststart',temp)
    temp.replace(target)
if __name__=='__main__': mix()
