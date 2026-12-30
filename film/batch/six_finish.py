"""Conform only checked 1080p takes. Copy the approved AAC, no second mix."""
import subprocess,sys,textwrap
from six_run import PROD,OUT,SHOTS,count,ff
from six_timing import lines,RETAKES,MEMORIES,location
from review_cuts import check
import json

def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def captions():
    cues=[(4.85,7.95,'[three slow claps]'),(9.42,10.52,'Everybody out?'),
          (13.42,15.25,'Nobody in there is breathing.')]
    for k,(start,n) in SHOTS.items():
        for at,who,words,letters in lines(k):
            t=(start+at-1)/24
            i=0
            while len(words)-i>76:
                end=max((a for a in range(i+25,i+75) if words[a] in '.?!'),default=-1)
                j=end+1 if end>0 else words.rfind(' ',i+20,i+72)
                assert i<j<len(letters),words
                cues.append((t+letters[i][1],t+letters[j][1]-.02,words[i:j].strip()))
                i=j+1
            cues.append((t+letters[i][1],t+letters[-1][-1]+.17,words[i:].strip()))
    for t,text in [(43.5,'three slow claps'),(84.4,'clapping outside'),(280.4,'three slow claps'),
                   (360.8,'three knocks'),(419.4,'three slow claps')]:
        cues.append((t,t+3.1,f'[{text}]'))
    cues.sort()
    body=[]
    for i,(a,b,words) in enumerate(cues):
        b=min(max(b,a+1),cues[i+1][0]-.03 if i+1<len(cues) else 470)
        assert a<b and words
        body.append(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{textwrap.fill(words,40)}\n\n')
    (OUT/'One-More-Time-v2-en.srt').write_text(''.join(body))
    print(len(cues),'captions')

if __name__=='__main__':
    captions()
    if '--captions' in sys.argv: sys.exit()
    manifest=[[k,a,n,str(PROD/k/'review.json'),location(k)] for k,(a,n) in SHOTS.items() if k not in MEMORIES | {'600a','601c'}]
    (PROD/'manifest.json').write_text(json.dumps(manifest))
    findings=check(manifest)
    (PROD/'findings.json').write_text(json.dumps(findings,indent=2))
    print(len(findings),'items for review')
    if '--audit' in sys.argv: sys.exit(bool(findings))
    if any(x['kind'].endswith('report') for x in findings): sys.exit('Incomplete animation checks')
    sequence=OUT/'sequence-v2.txt'
    entries=[]
    for k,(_,n) in SHOTS.items():
        folder=(PROD if k in RETAKES or k in MEMORIES else OUT/'master')/k
        clip=folder/('memory.mp4' if k in MEMORIES else 'picture.mp4')
        if count(clip)!=n: sys.exit('Check '+k)
        if k=='603d':
            memory=folder/'memory.mp4'
            assert count(memory)==48
            clip=folder/'insert.mp4'
            ff('-i',memory,'-i',folder/'picture.mp4','-filter_complex',
               '[1:v]trim=start_frame=48,setpts=PTS-STARTPTS[back];[0:v][back]concat=n=2:v=1:a=0[v]',
               '-map','[v]','-threads','2','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',clip)
            assert count(clip)==n
        entries.append(f"file '{clip.relative_to(OUT)}'\n")
    sequence.write_text(''.join(entries))
    dest=OUT/'Crime-Kickers-Part-Six-One-More-Time-v2.mp4'
    if dest.exists(): sys.exit('Master exists. Preserve it and choose a new version.')
    temp=PROD/'joined.tmp.mp4'
    ff('-f','concat','-safe','1','-i',sequence,'-i',OUT/'return/review.mp4','-map','0:v','-map','1:a',
       '-c','copy','-movflags','+faststart',temp)
    assert count(temp)==11280
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',temp,'-f','null','-'],check=True)
    temp.rename(dest)
    # Pairs of frames before and after each cut, including archive inserts.
    cuts=sorted({a for a,_ in SHOTS.values() if a} | {134*24,155*24,170*24})
    selector='+'.join(f'between(n,{a-2},{a+1})' for a in cuts)
    ff('-i',dest,'-vf',f"select='{selector}',scale=300:168,tile=4x8:padding=2",'-fps_mode','vfr',PROD/'cuts-%02d.jpg')
    print('Internal draft. Resolve findings.json and inspect cut sheets before author review.')
