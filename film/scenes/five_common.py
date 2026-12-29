"""One shot at a time, matching board/make.py. All starts are one-based."""
from pathlib import Path
import json
import subprocess
import sys
from functools import lru_cache

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM/'board'), str(FILM)]
from shots_five import SHOTS, SPEECH_DELAY


@lru_cache(None)
def timing(name):
    _, _, _, lines, minimum = next(s for s in SHOTS if s[0] == name)
    t = SPEECH_DELAY.get(name, .4)
    cues = []
    for i, (v, text) in enumerate(lines):
        path = FILM/'sound/board'/f'{name}_{i}.mp3'
        cues.append((1+round(t*24),path,text))
        t += float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))+.35
    return round(max(minimum,t+.25 if lines else 0)*24), cues


def speak(hero,name,line=0):
    from four_common import dialogue
    start,path,_ = timing(name)[1][line]
    dialogue(hero.face,json.loads(path.with_suffix('.json').read_text())['letters'],start)


def begin(argv):
    import kit
    from two_common import span
    out,name,*args = argv[argv.index('--')+1:]
    if name=="half": name,args=args[0],["half",*args[1:]]
    want = [a for a in args if a!='half']
    stop = timing(name)[0]
    stage = kit.stage(bg='#34304c')
    stage.render.resolution_percentage = 50 if 'half' in args else 100
    stage.eevee.taa_render_samples = 4
    stage.eevee.shadow_pool_size = "256" if "half" in args else "512"
    kit.sun((.45,.54,-.74),2.6)
    cam = kit.camera((0,-4,1),(0,0,1))
    return out,name,stop,span(want,stop),want,cam
