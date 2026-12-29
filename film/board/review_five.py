"""Build blind review sheets, dialogue and an agterm spec from an exported board."""
import json
import subprocess
from pathlib import Path
from shots_five import SHOTS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out/film5'


def prepare():
    plan = json.loads((OUT/'board/timeline.json').read_text())
    rows = plan['picture']
    assert len(rows) == len(SHOTS)
    lines = []
    for (name, _, _, speech, _), (clip, start, frames) in zip(SHOTS, rows):
        assert Path(clip).stem == name
        words = ' / '.join(t for _, t in speech)
        if name == '500a':
            words = 'Primm? Will you go on stage with me? / Of course. How many are we up against? / Thirty. / Robots? / Parents.'
        if name == '511b':
            words = '[Three slow claps]'
        lines.append(f'{name} {start/24:.2f} {words}')
    (OUT/'dialogue.txt').write_text('\n'.join(lines)+'\n')
    for i in range(0,len(rows),9):
        files = [Path(__file__).parent/'pics'/f'{s[0]}.png' for s in SHOTS[i:i+9]]
        subprocess.run(['magick','montage',*files,'-tile','3x','-geometry','384x216+2+2',OUT/f'page{i//9+1}.jpg'],check=True)

    starts = [a for f,a,_ in rows if Path(f).stem in ('500a','505a','508a')]
    ends = starts[1:]+[rows[-1][1]+rows[-1][2]]
    parts = []
    for n,(a,b) in enumerate(zip(starts,ends),1):
        path = OUT/f'review{n}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a/24),'-i',OUT/'board.mp4',
                        '-t',str((b-a)/24),'-vf','scale=854:480','-c:v','libx264','-crf','24',
                        '-c:a','aac','-b:a','112k','-movflags','+faststart',path],check=True)
        parts.append(f'[[film:{path}]]')
    labels = ['1. Миллион и школьный номер','2. Секрет цилиндра','3. Разоблачение, бис и сцена после титров']
    intro = 'Черновые рисунки и голоса. Проверяем историю и ритм.\n'+'\n'.join(a+'\n'+b for a,b in zip(labels,parts))
    spec = dict(lang='ru',title='На бис! · Раскадровка',intro=intro,questions=[
        dict(id='board',title='Как поступим с раскадровкой?',options=[
            dict(id='yes',label='Утверждаю, дальше к голосам'),
            dict(id='edit',label='Сначала внесём правки')])])
    (OUT/'review.json').write_text(json.dumps(spec,ensure_ascii=False))


if __name__ == '__main__':
    prepare()
