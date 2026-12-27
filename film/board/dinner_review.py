"""Audit the assembled Dinner animatic against its edit and audio. Run with Blender's Python."""
import json,subprocess as sp
from dinner import name, out, np, read, cut, unit, audio
from tempfile import TemporaryDirectory

pictures=json.loads((out/(name+'-edit.json')).read_text())
movie=out/(name+'.mp4')
mix=audio(movie).mean(axis=1)
i=0
scores=[]
for pics,line,*_ in cut:
    start=pictures[i][1]
    if line:
        a,_=read(line)
        x=a.mean(axis=1)
        at=(start+7)*unit
        y=mix[at:at+len(x)]
        score=np.dot(x,y)/(np.linalg.norm(x)*np.linalg.norm(y)+1e-10)
        scores.append(score)
        if score<.42:print('Check voice',line,round(float(score),3))
    i+=len(pics.split())
print('Voice segments',len(scores),'min correlation',round(float(min(scores)),3))
assert i==len(pictures)
# Verify a sample from every cut against the actual source frame, including the last shot.
with TemporaryDirectory(dir=out) as d:
    times=[start+n//2 for _,start,n in pictures]
    base=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']
    raw=sp.check_output(base+['-i',movie,'-vf','scale=48:27,format=gray','-fps_mode','passthrough',
                             '-threads','1','-f','rawvideo','-'])
    frames=np.frombuffer(raw,'u1').reshape(-1,27,48)[times].astype(float)
    assert len(frames)==len(pictures)
    deviations=[]
    for j,(p,at,n) in enumerate(pictures):
        file=out/p
        result=sp.check_output(base+['-i',file,'-vf','scale=48:27,format=gray','-threads','1','-f','rawvideo','-'])
        source=np.frombuffer(result,'u1').reshape(27,48)
        diff=abs(frames[j]-source).mean()
        if diff>11:print('Check picture',p,round(diff,2))
        deviations.append(diff)
    print('Picture samples',len(frames),'max mean pixel error',round(max(deviations),2))
    # Render the frames and matching dialogue as unlabelled pages for a reader with no context.
    rows=[]
    for j in range(0,len(pictures),12):
        paths=[]
        for k,(p,at,n) in enumerate(pictures[j:j+12]):
            paths.append(out/p)
        sp.run(['magick','montage','-limit','thread','1',*paths,'-tile','3x','-background','#17171c',
                '-geometry','352x198+2+2',out/f'{name}-page{j//12+1}.jpg'],check=True)
    for pics,line,*_ in cut:
        spoken=read(line)[1] if line else ''
        start=len(rows)+1
        rows.extend(['']*len(pics.split()))
        rows[start-1]=f'{start}–{len(rows)}  {spoken}'
    (out/(name+'-reading.txt')).write_text('\n'.join(x for x in rows if x))
