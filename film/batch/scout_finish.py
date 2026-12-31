"""Conform the approved soundtrack to the full-frame animation and audit the result."""
from scout_run import *
from review_cuts import check
import re
master=PROD/'Crime-Kickers-Part-Six-The-Scout.mp4'
sub=master.with_suffix('.en.srt')
def place(k):
    t=SHOTS[k][0]
    return 'base' if t>=7679 else 'alarm' if t>=7595 else 'flashback' if t<1330 else 'theatre'
def audit():
    manifest=[]
    for k,(a,n) in SHOTS.items():
        if k not in archive:
            manifest.append([k,a,n,str(PROD/k/'review.json'),place(k)])
    (PROD/'manifest.json').write_text(json.dumps(manifest))
    issues=check(manifest)
    (PROD/'issues.json').write_text(json.dumps(issues,indent=2))
    print(len(issues),'findings including missing reports')
def join():
    parts=[]
    for k,(a,n) in SHOTS.items():
        d=PROD/k
        src=d/'picture.mp4'
        assert count(src)==n,k
        if k not in archive:
            assert json.loads((d/'review.json').read_text())['frames']==n,k
        if k not in archive and (a<1330 or k=='last'):
            treatment=gray if a<1330 else 'fade=out:s=62:n=9'
            ff('-i',src,'-vf',treatment,'-an','-c:v','libx264','-threads','2','-crf','15',d/'graded.mp4')
            src=d/'graded.mp4'
        parts.append(f"file '{src}'\nduration {n/24:.9f}\n")
    seq=PROD/'edit.ffconcat'
    seq.write_text('ffconcat version 1.0\n'+''.join(parts))
    tmp=master.with_suffix('.tmp.mp4')
    ff('-xerror','-f','concat','-safe','0','-i',seq,'-i',BOARD/'scout-final.wav','-map','0:v','-map','1:a',
       '-vf','setpts=N/(24*TB),setsar=1','-r','24','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',
       '-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart',tmp)
    assert count(tmp)==8211
    tmp.replace(master)
    shutil.copyfile(BOARD/'One-More-Time-Scout-en.srt',sub)
    audit()
    ff('-xerror','-i',master,'-vf','select=not(mod(n\\,36)),scale=320:180,tile=4x5:padding=2','-fps_mode','vfr',PROD/'joined-%02d.jpg')
def audio(movie):
    import numpy as np
    def load(p):
        return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-vn','-ar','8000','-ac','1','-f','f32le','-']),dtype='float32')
    mix=load(movie)
    assert abs(len(mix)/8000-8211/24)<.1
    results=[]
    for track,item in PLAN['sound'].items():
        for path,pos,duration in item['clips']:
            src=load(path)
            a=round(pos*8000/24)
            ref=src[:min(len(mix)-a,round(duration*8000/24) if duration else len(src))]
            part=mix[a:a+len(ref)]
            quality=float(part@ref/max(1e-10,np.linalg.norm(part)*np.linalg.norm(ref)))
            results.append([track,pos,Path(path).name,round(quality,3)])
    (PROD/(movie.stem+'-sync.json')).write_text(json.dumps(results,indent=2))
    print(len(results),'clips. Weak dialogue matches:',[x for x in results if x[0] in ('Voices','Narrator','Invitation') and x[-1]<.3])
if __name__=='__main__':
    if 'join' in sys.argv: join()
    if 'audit' in sys.argv: audit()
    if 'audio' in sys.argv: audio(master if master.exists() else BOARD/'scout-final.wav')
