"""Decode the master against source frames, make review pages and a speaker list.
Use Blender's bundled Python after encore_finish.py join.
"""
from pathlib import Path
import subprocess
import sys
import numpy as np
from encore_finish import OUT,START,timing,MOVIE,SHOTS,BOARD,run,total,SRT
from shots import N,M,D,W,P
from dinner_lines import lines
from tag4_cues import beats
from shots_five import I

QC=OUT/'qc'
SPEAKER={N:'Рассказчик',M:'Тайби',D:'Дочка',W:'Виндман',P:'Примм',I:'Иллюзионист','Charlie':'Водитель'}


def thumbnails(path):
    pixels=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-an','-vf','scale=96:54:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-'])
    return np.frombuffer(pixels,dtype=np.uint8).reshape((-1,54,96))


def audit():
    QC.mkdir(exist_ok=True)
    master=thumbnails(MOVIE)
    assert len(master)==total
    sources=[OUT/line.split("'")[1] for line in (OUT/'sequence.txt').read_text().splitlines()]
    assert len(sources)==len(START)
    for (name,start),path in zip(START.items(),sources):
        frames=thumbnails(path)
        assert len(frames)==timing(name)[0]
        np.testing.assert_array_equal(frames,master[start:start+len(frames)],err_msg=name)
    print(total,'decoded frames match in order')
    run('-i',MOVIE,'-vf',"select='not(mod(n,36))',scale=340:-2,tile=4x5:padding=2",'-fps_mode','vfr',QC/'view-%02d.jpg')
    run('-i',MOVIE,'-vf','fps=1/6,scale=320:180,tile=7x7','-frames:v',1,QC/'series.jpg')
    srt=[' '.join(b.splitlines()[2:]) for b in SRT.read_text().strip().split('\n\n')]
    dialogue=[('500a',*lines[t]) for t,n,_ in beats if t]
    dialogue.extend((k,v,text) for k,_,_,speech,_ in SHOTS for v,text in speech)
    expected=[]
    for k,_,text in dialogue:
        if k=='501d':
            question,answer=text.split('? ',1)
            expected.extend((question+'?',answer))
        else:
            expected.append(text)
    assert [s for s in srt if not s.startswith('[')]==expected
    rows=['---','tags: [film, series, dialogue]','canon: film','---','','# Часть 5 — реплики','',
          'Английские реплики по субтитрам. Номера планов и голоса по звуковой дорожке. Начало повторяет приглашение из четвёртой серии.','']
    rows.extend(f'- {k} **{SPEAKER[v]}** {text}' for k,v,text in dialogue)
    (QC/'lines.md').write_text('\n'.join(rows)+'\n')
    print(len(dialogue),'spoken lines match subtitles')


if __name__=='__main__': audit()
