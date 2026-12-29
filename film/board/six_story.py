"""Build the narrated review. Pass --pilot to replace 601c-e with the curtain reveal."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from shots import N

root = Path(__file__).resolve().parents[1]
out = root.parent/'out/film6'
version = 'story'
revision = 1
while any((out/f'{version}.{ext}').exists() for ext in ('fcproj','mp4','json')):
    revision += 1
    version = f'story-{revision}'
sounds = root/'sound/board'
plan = json.loads((out/'board/timeline.json').read_text())
assert sum(n for _,_,n in plan['picture']) == 320*24
tracks = plan['sound']
pilot = '--pilot' in sys.argv
if pilot:
    scene = out/'pilot/picture.mp4'
    assert scene.is_file()
    shots = plan['picture']
    first = next(i for i, shot in enumerate(shots) if Path(shot[0]).stem == '601c')
    assert [Path(f).stem for f,_,_ in shots[first:first+3]] == ['601c','601d','601e']
    assert shots[first][1] == 28*24 and shots[first+3][1] == 43*24
    shots[first:first+3] = [[str(scene),28*24,360]]
    for track in tracks.values():
        track['clips'] = [c for c in track['clips']
                          if not (28*24 <= c[1] < 43*24 and Path(c[0]).stem == 'crack')]
    tracks['Effects 2']['clips'].append([str(sounds/'fx/five_silk.mp3'),28*24+5,None])
# Each take has its own window, independent of picture cuts.
bridges = [
    (20.2,27.7,"Windman sent a little breeze down every row. It found two feet where no feet ought to be."),
    (30,37.7,"By the time we found our last guest behind the curtain, he’d already broken three chairs."
     if pilot else "There was one last customer. By the time we found him a seat, we'd lost two chairs."),
    (40.3,47.8,"We thought he wanted a better view. Then Primm put the moon down."),
    (50,60.0,"He'd been watching the parents all evening. Every time they clapped, Primm brought the moon back. So when the lights went out, he tried it himself."),
    (66.8,74.9,"Now, most of us would have stopped clapping. Our friend went looking for something softer."),
    (88.6,102.8,"A robot once packed Windman in a box. He could hear his friends outside, trying to get him out. And now there was one of those hands reaching for his friend."),
    (110.1,117.8,"Funny thing about that hand. It was shaking. A little piece of bent metal had caught in the wool."),
    (120.1,127.5,"Primm had two perfectly good swords. This was the first time anybody had asked to borrow a handle."),
    (128.2,136.8,"He picked up the thumbs-up pretty quickly. Then he got a little ambitious."),
    (151.4,159.7,"Windman and Primm used to be one robot. An accident split them apart. Somebody had given them a chance, too."),
    (168,175.5,"Primm had a theory. If the audience was onstage, maybe he'd finally get to sit down."),
    (185.1,195.6,"This time, the robot took Primm at his word. We had plenty of time to get comfortable. It took the moon eleven minutes to rise."),
    (209.2,221.7,"The robot could have stepped aside. But that would have left his new friend right under the beam. By the time Primm pulled him clear, the robot's foot was stuck."),
    (232.7,237.8,"Windman knew those three beats. This time they meant, help me."),
    (243,253.4,"Now, Dad had a superpower. The angrier he got, the bigger he grew. And that beam was really starting to annoy him."),
    (254.3,261.7,"That gave Primm just enough room to free the foot. Windman took care of the rest."),
    (265.2,273.9,"It took about two seconds to pull him out. It took Windman a little longer to let go."),
    (283.4,291.7,"All evening, Primm had been trying to get one man to stay for the show. There he was. Front row."),
    (300,307.6,"By sunrise, Windman had discovered what the mittens were for."),
]
def record(row):
    start, stop, words = row
    path = sounds/('6story_chairs.mp3' if pilot and start == 30 else f'6story_{int(start):03}.mp3')
    subprocess.run([sys.executable,root/'voice.py',N,words,path],check=True)
    length = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path]))
    if start + length > stop:
        raise ValueError(f'{path.name} exceeds its narration window by {start + length - stop:.2f}s')
    print(start,round(length,2),round(stop-start-length,2),flush=True)
    return [str(path),round(start*24),None]

with ThreadPoolExecutor(4) as pool:
    takes = list(pool.map(record,bridges))
keep = {'605c_0','609a_0'}
old = [x for x in tracks['Narrator']['clips'] if Path(x[0]).stem in keep]
tracks['Narrator']['clips'] = sorted(old+takes,key=lambda x:x[1])
# Keep the boxed memory and the three knocks audible. The last cue falls
# away completely for Windman's first applause, returning at the invitation.
music = []
for key, start, duration in [('a',18,124),('b',152,74),('c',238,82)]:
    path = sounds/'music'/f'six_{key}.mp3'
    source = out/f'score-{key}.wav'
    filters = 'loudnorm=I=-23:TP=-3:LRA=9,afade=t=in:d=0.7,afade=t=out:st=%s:d=1.5' % (duration-1.5)
    if key=='c':
        filters += ',volume=clip((35-t)/2\\,0\\,1)+clip((t-43)/2\\,0\\,1):eval=frame'
    if not path.exists():
        subprocess.run(['ffmpeg','-v','error','-i',source,'-af',filters,'-ar','48000','-b:a','256k',path],check=True)
    music.append([str(path),start*24,duration*24])
tracks['Music'] = {'type':'music','db':-5,'clips':music}
plan['name'] = 'One More Time · Story mix'
timeline = out/f'{version}.json'
timeline.write_text(json.dumps(plan))
subprocess.run([sys.executable,root/'cut.py',timeline,out/f'{version}.mp4'],check=True)
