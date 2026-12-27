"""Motion inserts for Dinner-escape. Run after dinner.py --escape and
bash batch/dinner_motion.sh delivery carry bolts pass tag. --audio checks timing first.
"""
import json
import subprocess as sp
import sys
import numpy as np

if '--escape' not in sys.argv:
    sys.argv.append('--escape')
import dinner as d
from tag4_cues import beats,stop

base = 'Dinner-escape'
d.name = 'Dinner-pilot'
out = d.out
source = json.loads((out/(base+'-edit.json')).read_text())
# Keep the existing voice entrances. Cut directly from the laugh to the end card.
for i,row in enumerate(d.cut):
    if row[0]=='picnic6 picnic7 picnic8':
        d.cut[i] = (row[0], '', 67/24, '')
for i,(line,length,fx) in enumerate(beats):
    d.cut.append((f'tag{i+1}',line,length/24,fx) + (('-',) if i==0 else ()))
edit = json.loads((out/(d.name+'-edit.json')).read_text()) if '--join' in sys.argv else d.mix()

def at(rows,scene,k):
    return next(t for path,t,n in rows if path==f'{scene}/still_{k:04}.png')

tag = at(edit,'tag',1)
card = at(edit,'end',56)
ask = at(edit,'picnic',5)
total = edit[-1][1]+edit[-1][2]
assert tag-card==96 and card-ask==144 and total-tag==stop
assert [r for r in source if r[1]<ask] == [list(r) for r in edit if r[1]<ask]
if '--audio' in sys.argv:
    sys.exit(0)

# (target start, target frames, clip, source frame, moving frames)
# Hold only on a settled pose, e.g. while the first porter looks for help.
ops = []
def replace(scene,k,n,clip,offset=0,moving=None):
    ops.append((at(edit,scene,k),n,clip,offset,moving or n))

replace('crate',1,71,'delivery')
replace('crate',7,82,'carry',0,54)
replace('crate',8,78,'carry',54,66)
replace('bolts',5,42,'bolts')
replace('bolts',9,37,'bolts',40,1)
replace('bolts',11,36,'bolts',42,1)
replace('bolts',12,29,'bolts',42,1)
replace('bolts',14,24,'bolts',42)
replace('picnic',5,144,'pass')
ops += [(card,96,base,at(source,'end',56),96),(tag,stop,'tag',0,stop)]
clips = []
cursor = 0
for t,n,clip,offset,moving in ops:
    assert t>=cursor and n>=moving>0
    if t>cursor:
        clips.append((cursor,t-cursor,base,cursor,t-cursor))
    clips.append((t,n,clip,offset,moving))
    cursor = t+n
assert cursor==total
(out/(d.name+'-clips.json')).write_text(json.dumps(clips,indent=1))

def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']

inputs = {base:out/(base+'.mp4')}
for _,_,clip,_,_ in clips:
    if clip!=base:
        inputs[clip] = out/(clip+'-motion/picture.mp4')
cmd = ['ffmpeg','-nostdin','-v','error','-y']
lengths = {}
for k,file in inputs.items():
    v = probe(file)[0]
    assert (v['width'],v['height'],v['r_frame_rate'])==(768,432,'24/1')
    lengths[k] = int(v['nb_frames'])
    cmd.extend(['-threads','1','-i',file])
audio = len(inputs)
cmd.extend(['-i',out/(d.name+'-mix.m4a'),'-i',out/(d.name+'-en.srt')])
filters = []
for i,(t,n,clip,offset,moving) in enumerate(clips):
    assert offset+moving<=lengths[clip]
    src = list(inputs).index(clip)
    pad = f',tpad=stop_mode=clone:stop={n-moving}' if n>moving else ''
    filters.append(f'[{src}:v]trim=start_frame={offset}:end_frame={offset+moving},setpts=PTS-STARTPTS,setsar=1{pad}[v{i}]')
filters.append(''.join(f'[v{i}]' for i in range(len(clips)))+f'concat=n={len(clips)}:v=1:a=0[v]')
target = out/(d.name+'.tmp.mp4')
sp.run(cmd+['-filter_complex_threads','1','-filter_complex',';'.join(filters),
    '-map','[v]','-map',f'{audio}:a','-map',f'{audio+1}:s',
    '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-c:a','copy','-c:s','mov_text',
    '-metadata:s:s:0','language=eng','-movflags','+faststart',target],check=True)
v,a,s = probe(target)
assert int(v['nb_frames'])==total and abs(float(v['duration'])-float(a['duration']))<.03
assert s['tags']['language']=='eng'

# Compare every frame of the recut to its intended source, including all holds.
def tiny(path):
    buf = sp.check_output(['ffmpeg','-v','error','-threads','1','-i',path,'-filter_threads','1',
                           '-vf','scale=64:36','-pix_fmt','gray','-threads','1','-f','rawvideo','-'])
    return np.frombuffer(buf,np.uint8).reshape((-1,64*36))
refs = {k:tiny(path) for k,path in inputs.items()}
actual = tiny(target)
for t,n,clip,offset,moving in clips:
    expected = refs[clip][offset+np.minimum(np.arange(n),moving-1)]
    delta = np.abs(actual[t:t+n].astype('i2')-expected).mean(axis=1)
    assert delta.max()<2.5,(clip,t,int(delta.argmax()),delta.max())
# Check that the take at each cue survived the mix, including the two split words.
mix = d.audio(target).mean(axis=1)
i = 0
scores = {}
for pics,line,*_ in d.cut:
    if line:
        x = d.read(line)[0].mean(axis=1)
        at_sample = (edit[i][1]+7)*d.unit
        y = mix[at_sample:at_sample+len(x)]
        scores[line] = float(np.dot(x,y)/(np.linalg.norm(x)*np.linalg.norm(y)+1e-10))
    i += len(pics.split())
assert i==len(edit)
weak = {k:v for k,v in scores.items() if v<.42}
assert not weak,weak
print('Verified',total,'frames and',len(scores),'voice segments, tag at',tag/24)
print('Minimum voice correlation',min(scores.values()))
target.replace(out/(d.name+'.mp4'))

# Convenient jumping-off points for review. Keep the end card ahead of the tag.
def excerpt(label, ranges):
    chain = []
    for i,(start,end) in enumerate(ranges):
        chain.append(f'[0:v]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS[v{i}]')
        duration = (end-start)/24
        chain.append(f'[0:a]atrim=start={start/24}:end={end/24},asetpts=PTS-STARTPTS,'
                     f'afade=t=in:d=0.07,afade=t=out:st={duration-.1}:d=0.09[a{i}]')
    chain.append(''.join(f'[v{i}][a{i}]' for i in range(len(ranges)))+
                 f'concat=n={len(ranges)}:v=1:a=1[v][a]')
    path = out/(d.name+'-'+label+'.mp4')
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-i',out/(d.name+'.mp4'),
            '-filter_complex_threads','1','-filter_complex',';'.join(chain),
            '-map','[v]','-map','[a]','-threads','2','-preset','veryfast','-crf','16',
            '-c:v','libx264','-c:a','aac','-b:a','192k','-movflags','+faststart',path],check=True)
    assert int(probe(path)[0]['nb_frames'])==sum(end-start for start,end in ranges)

excerpt('tag',[(tag-24,total)])
excerpt('hands',[(at(edit,'hoist',1),at(edit,'bolts',20)),
                 (at(edit,'crate',7),at(edit,'crate',12)),
                 (at(edit,'bolts',5),at(edit,'hoist',3)),
                 (at(edit,'bolts',14)-36,at(edit,'hoist',6)),
                 (ask,card)])
