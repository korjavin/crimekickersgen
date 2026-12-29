"""One More Time, second story trial. Reuse story-2 up to the mittens.
From film: python3 board/return_art.py then python3 board/return_story.py.
Use --voices to check dialogue without exporting. Keep the approved opening and all prior projects.
"""
from pathlib import Path
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from shots import D,F,M,N,P,W,L

root=Path(__file__).resolve().parents[1]
out=root.parent/'out/film6/return'
out.mkdir(parents=True,exist_ok=True)
sound=root/'sound/board'
# Each block has a run of images. Spoken cues are timed independently across cuts.
blocks=[]
def block(images,*lines):
    blocks.append(([(x.split(':')[0],int(x.split(':')[1])) for x in images.split()],lines))

block('603a:4 611a:5 611b:6 611c:6',
      (0.4,D,'Those are mine!'),(3,N,"Dad had locked up the school a hundred times. This was his first standing ovation."),
      (15.5,P,"Home. That way."))
block('611d:5 611e:6 611f:5 611g:7',
      (.3,N,"We tried the side door. So did he."),(10,F,'Where do you live?'),(14.5,F,'Before that?'),
      (17.2,N,'It was one of the boxes the scenery came in.'))
block('612a:7 612b:6 603d:5 604h:4 604i:4 604j:6',
      (.4,P,"Come with us."),(2.3,W,"He can't come home with us."),(5.4,P,"Why?"),
      (7.7,W,"A robot locked me in a box. You came back for me."),(13.2,P,"So how can I leave him?"),
      (18.2,W,"He's still a robot."),(22.8,F,"So were you."),
      (26,N,"Windman and Primm used to be one robot. An accident split them apart."))
block('304b:5 304d:5',
      (.6,N,"On the pier, Dad needed help. So the two friends took each other's hands. And there he was again."))
block('612b:5 306cb:5 306d:5 612c:7 612d:7',
      (.3,W,'I remember what we did, too.'),(4.5,N,"They tried to pull Dad out. But the robot took control of their hands and put him right back inside."),
      (15.8,M,"Primm, what if that was my little girl in the box?"),
      (23,F,"He can sleep by me."),(26,W,"And if he changes?"))
block('612e:8 612f:7 612g:6',
      (.3,P,"Fine. I'll stay with him."),(4,W,"Primm?"),
      (7.5,N,"Primm was always the first to leave. Windman knew just how long it took him to come back."),(16.4,N,"He waited twice that long."))
block('613a:8 613b:6 613c:6 613d:8',
      (.5,P,"Want the moon?"),(5.2,N,"The moon went up. For the first time all night, you could hear a pin drop."),
      (14.2,N,"He'd broken three chairs. He had twelve legs to put back. His arithmetic was excellent."),
      (23.3,N,"His carpentry needed work."))
block('613e:7 613f:6 613g:6 613h:4',
      (1,P,'What are you doing?'),(8,P,"You want me to go after them?"),(14,P,"I'm staying."))
block('614a:8 612g:5 614b:5',
      (.3,F,"He thinks we'd all be friends again if he went away."),
      (6.2,W,"Is Primm still in there?"),(9.4,F,"They're both in there."),
      (12.6,W,"I shouldn’t have made him choose."))
block('614c:6 614d:4 614c:6 614e:6',
      (6.4,W,"Worst seat in the house."),(11,W,"Where's the moon?"),
      (16,N,"Getting out of the front row took a little help."))
block('605a:6 605b:5 605c:4 605d:5 605e:5 605f:6 605g:5',
      (.5,P,"Your turn."),(3.1,N,"Primm showed him how to raise the moon. He forgot to mention where to stop."),
      (15.5,P,'Slowly.'),(21,N,"The second time, the moon took eleven minutes to rise. Dad missed ten of them."))
block('606a:4 606b:6 606c:6 606d:5 606e:6 606f:5',
      (.5,D,"Look out!"),(4.5,N,"The brace had finally snapped. The robot caught it just in time. But his foot was pinned underneath."),
      (16.3,W,"Everybody out?"),(18.2,M,"Yes."),(27.2,W,"No. We're one short."))
block('615a:5 603d:3 615b:6 615c:5 607b:4 607c:5 607d:4 607e:5 607f:7',
      (.3,N,"There was just enough room to crawl in. Windman knew exactly how small that felt."),
      (10,W,"Take my hand."),(18.7,N,"Now, getting angry made Dad grow. And that beam was really starting to annoy him."),
      (28.3,P,"He's free!"),(35,N,"It took two seconds to pull him out. It took Windman a little longer to let go."))
block('608a:5 608b:6 608c:4 608d:5 608e:5 608f:4 608g:7',
      (1,W,'Wait.'),(11.3,P,"One more time."),(26.2,W,'Oh, no.'),
      (30,N,"By sunrise, Windman had discovered what the mittens were for."))
block('616a:8 609a:5 609b:7',
      (1.1,P,"Which way?"),(4,W,"With us."),(8.2,N,"Word had spread about the moon."),(16.4,L,"Sufficient."))

def read_line(item):
    name,voice,words=item
    path=sound/f'return_{name}.mp3'
    subprocess.run([sys.executable,root/'voice.py',voice,words,path],check=True)
    length=json.loads(path.with_suffix('.json').read_text())['letters'][-1][-1]
    return str(path),length

def record():
    jobs=[(f'{pics[0][0]}_{i}',v,t) for pics,lines in blocks for i,(_,v,t) in enumerate(lines)]
    with ThreadPoolExecutor(3) as pool:
        return dict(zip([j[0] for j in jobs],pool.map(read_line,jobs)))

if __name__=='__main__':
    takes=record()
    pos=75
    for pics,lines in blocks:
        duration=sum(n for _,n in pics)
        print(pics[0][0],pos,duration)
        for i,(start,v,t) in enumerate(lines):
            length=takes[f'{pics[0][0]}_{i}'][1]
            margin=(lines[i+1][0] if i+1<len(lines) else duration)-start-length
            if margin<.38: print('tight',i,round(margin,2),t)
        pos+=duration
    print('total',pos)
