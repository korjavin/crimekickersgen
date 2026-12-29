"""Small review copy with the clarification from the last blind reading.
There is no music or other dialogue from 145 to 151. Preserve the editable first mix.
"""
import json
from pathlib import Path
import subprocess
import sys
from return_story import out,root,sound,N

line="Windman and Primm used to be one robot. A different one. An accident split them apart."
take=sound/'return_other.mp3'
subprocess.run([sys.executable,root/'voice.py',N,line,take],check=True)
length=json.loads(take.with_suffix('.json').read_text())['letters'][-1][-1]
assert length<5.85,length
if '--voice' in sys.argv:
    sys.exit(0)
plan=json.loads((out/'return.json').read_text())
assert sum(n for _,_,n in plan['picture'])==470*24
assert [Path(f).stem for t in plan['sound'].values() for f,a,n in t['clips']
        if 145*24<=a<151*24]==['return_612a_7']
target=out/'review.mp4'
if target.exists():
    sys.exit('Existing review preserved')
subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_complex_threads','1',
                '-i',out/'return.mp4','-i',take,'-filter_complex',
                "[0:a]volume=0:enable='between(t,144.90,150.90)'[base];"
                "[1:a]loudnorm=I=-21:TP=-3:LRA=8,aresample=48000,adelay=145000:all=1[clarify];"
                "[base][clarify]amix=inputs=2:duration=first:normalize=0[a]",
                '-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-threads','2',
                '-crf','21','-maxrate','3600k','-bufsize','7200k','-c:a','aac','-b:a','192k',target],check=True)
