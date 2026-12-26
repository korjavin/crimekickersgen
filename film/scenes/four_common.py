"""Film four staging. python3 scenes/four_common.py 401 prints the shot boundaries."""
import json
import math
import sys
if __name__ == "__main__":
    sys.path.pop(0)
import subprocess
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FILM / 'board'))
from shots_four import SHOTS, G, M, W, P, F, X, N
from audio_four import AT, MUSIC

def shot_frames(name):
    _,_,_,lines,minimum=next(s for s in SHOTS if s[0]==name)
    t=.4
    for j in range(len(lines)):
        path=FILM/'sound'/'board'/f'{name}_{j}.mp3'
        t+=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))+.35
    return round(max(minimum,t+.25 if lines else 0)*24)


class Board:
    """The same 24-fps timing as the animatic, including pauses between speakers."""
    def __init__(self, first, last=None):
        self.C, self.lines, self.sounds = {}, {}, []
        selected = [s for s in SHOTS if (first <= s[0] <= last if last else s[0].startswith(first))]
        assert selected, first
        f = 1
        for name, _, _, lines, minimum in selected:
            self.C[name] = f
            t = .4
            for j,(v, text) in enumerate(lines):
                sound = f'board/{name}_{j}'
                path = FILM / 'sound' / (sound+'.mp3')
                duration = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
                at = f+round(t*24)
                self.lines[name,j] = (v,at,path.with_suffix('.json'))
                self.sounds.append((sound,at,1.0))
                t += duration+.35
            self.sounds.extend(('board/fx/'+fx,f+round(offset*24),{'skid': .14, 'army': .10}.get(fx, .48)) for fx,offset in AT.get(name,()))
            f += round(max(minimum,t+.25 if lines else 0)*24)
        self.stop = f-1
        self.C['stop'] = f
        self.names = list(self.C)[:-1]

    def line(self,name,j=0):
        return self.lines[name,j][1]

    def cut(self,f):
        return next(n for n in reversed(self.names) if self.C[n]<=f)

    def along(self,f):
        n = self.cut(f)
        end = list(self.C.values())[self.names.index(n)+1]
        return (f-self.C[n])/max(1,end-self.C[n]-1)

    def speak(self,cast):
        import motion
        voices = {M:'M',W:'W',P:'P',F:'F',X:'X',N:'N',G:'G'}
        for v,at,path in self.lines.values():
            h = cast.get(voices[v])
            if h is not None:
                motion.speak(h.face,json.loads(path.read_text())['letters'],at)

if __name__ == '__main__':
    print(Board(*sys.argv[1:]).C)
    sys.exit()
