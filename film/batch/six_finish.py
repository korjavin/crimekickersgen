"""Conform only checked 1080p takes. Copy the approved AAC, no second mix."""
import subprocess,sys,textwrap
from six_run import PROD,OUT,SHOTS,count,ff
from six_timing import lines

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
    (OUT/'One-More-Time-en.srt').write_text(''.join(body))
    print(len(cues),'captions')

if __name__=='__main__':
    captions()
    if '--captions' in sys.argv: sys.exit()
    bad=[k for k,(_,n) in SHOTS.items() if count(PROD/k/'picture.mp4')!=n]
    if bad: sys.exit('Incomplete: '+' '.join(bad))
    sequence=PROD/'sequence.txt'
    sequence.write_text(''.join(f"file '{k}/picture.mp4'\n" for k in SHOTS))
    dest=OUT/'Crime-Kickers-Part-Six-One-More-Time.mp4'
    if dest.exists(): sys.exit('Master exists. Preserve it and choose a new version.')
    temp=PROD/'joined.tmp.mp4'
    ff('-f','concat','-safe','1','-i',sequence,'-i',OUT/'return/review.mp4','-map','0:v','-map','1:a',
       '-c','copy','-movflags','+faststart',temp)
    assert count(temp)==11280
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',temp,'-f','null','-'],check=True)
    temp.rename(dest)
