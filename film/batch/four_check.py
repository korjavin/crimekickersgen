"""Generate small inspection sheets from finished Part Four clips, optionally verify the final film."""
import json
import subprocess as sp
import sys
from pathlib import Path
from four import OUT, ROOT, PARTS, plan, complete


def sheets(parts):
    lengths=plan()
    for part in parts:
        if not complete(part,lengths[part]):
            continue
        folder=ROOT/part
        video=folder/'picture.mp4'
        for page,start in enumerate(range(0,lengths[part],9*25)):
            sheet=folder/f'check{page}.jpg'
            if sheet.exists() and sheet.stat().st_mtime>video.stat().st_mtime:
                continue
            sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-ss',str(start/24),'-i',video,
                    '-vf','select=not(mod(n\\,9)),scale=320:180,tile=5x5:padding=2',
                    '-threads','1','-frames:v','1','-q:v','3',sheet],check=True)
        print(part,lengths[part],flush=True)


def check():
    sys.path.insert(0,str(ROOT.parents[2]/'film'))
    from subtitles import load,find
    timeline=json.loads((OUT/'board/timeline.json').read_text())
    film=OUT/'film.mp4'
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',film]))
    video,audio,subs=data['streams']
    assert int(video['nb_frames'])==sum(plan().values())
    assert abs(float(video['duration'])-float(audio['duration']))<.03
    print(video['nb_frames'],video['duration'],audio['duration'])
    mix=load(film)
    matched=0
    for track in ('Narrator','Voices'):
        for file,start,_ in timeline['sound'][track]['clips']:
            voice=load(ROOT.parents[2]/'film/sound/board'/Path(file).name)
            center=round(start/24*16000)
            left=max(0,center-8000)
            t,score=find(mix[left:center+len(voice)+8000],voice,1)[0]
            offset=t+(left-center)/16000
            if abs(offset)>.08 or score<.3:
                print('Check',Path(file).stem,round(offset,3),round(score,3))
            else:
                matched+=1
    print('Matched lines',matched)
    report=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-i',film,
                   '-vf','blackdetect=d=0.25:pix_th=0.02','-af','ebur128=peak=true:framelog=verbose',
                   '-f','null','-'],capture_output=True,check=True,text=True).stderr
    (ROOT/'check.log').write_text(report)
    print(*(row for row in report.splitlines() if 'black_start' in row),sep='\n')
    print(report.split('Summary:')[-1])


if __name__=='__main__':
    if sys.argv[1:]==['--film']:
        check()
    else:
        sheets(sys.argv[1:] or list(PARTS))
