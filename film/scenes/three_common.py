"""Film three staging. python3 scenes/three_common.py 301 prints the shot boundaries."""
import json
import math
import sys
if __name__ == "__main__":
    sys.path.pop(0)
import subprocess
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FILM / 'board'))
from shots_three import SHOTS, M, W, P, F, X, N
from audio_three import AT, MUSIC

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
        # join.py joins parts before mixing. A cue may run past a part,
        # but a new scene needs its own file starting at the right sample.
        ids = [row[0] for row in SHOTS]
        for track,a,b,_ in MUSIC:
            scene = self.names[0][:3]
            span = ids[ids.index(a):ids.index(b)+1]
            local = [name for name in span if name.startswith(scene)]
            if not local or local[0] not in self.names:
                continue
            start = self.C[local[0]]
            end = self.C[list(self.C)[self.names.index(local[-1])+1]] if local[-1] in self.names else f
            if local[-1] not in self.names:
                end += sum(shot_frames(n) for n in local if n > self.names[-1])
            if local[0] != a:
                track += '_' + scene
            self.sounds.append(('board/music/'+track,start,.31,end))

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
        voices = {M:'M',W:'W',P:'P',F:'F',X:'X',N:'N'}
        for v,at,path in self.lines.values():
            h = cast.get(voices[v])
            if h is not None:
                motion.speak(h.face,json.loads(path.read_text())['letters'],at)

if __name__ == '__main__':
    print(Board(*sys.argv[1:]).C)
    sys.exit()

def carton():
    import things
    box=things.carton(.50,.36,.32,False)
    for i in range(4):
        flap=box['flap'+str(i)]
        flap.scale.z=1.255 if not i%2 else 1.15
        flap.rotation_euler.x=-math.pi/2
        if i%2:
            flap.location.z-=.01
    return box

def flaps(box,f,openness):
    for i in range(4):
        o=box['flap'+str(i)]
        o.rotation_euler.x=-math.pi/2+3.77*openness
        o.keyframe_insert('rotation_euler',frame=f)

def mug(dragon=True):
    import kit, things
    from sets.home import solid, inked
    from heroes.phoboman import print_on, ART
    def build():
        china=things.T('china3'+str(dragon),'#fff9ea','#d8cbd0').copy()
        rim=things.T('rim3','#d73525' if dragon else '#5b7f96')
        body=inked('enamel',solid([(0,.048),(.006,.054),(.12,.055)],48),china,.0015)
        if dragon:
            print_on(body,china,ART/'dragon_lit.png',ART/'dragon_shade.png',
                     lambda p:(.5+math.atan2(p.x,-p.y)*.45,(p.z-.016)*10))
        inked('rim',solid([(.119,.056),(.124,.056)],48),rim,.001)
        inked('tea',solid([(.124,.050),(.125,.050)],48),things.T('tea3','#8a4420'),.0005)
        inked('handle',kit.tube([(.047+.046*math.sin(t),0,.062+.041*math.cos(t),.007,.007)
                                 for t in (math.pi*i/16 for i in range(17))],16,8,(0,1,0)),rim,.001)
    return things.make('mug',build)

def pier(deck=True):
    """Sunrise breakwater. Shore -X, ramp from X8, steps from Y2. Water at -.45."""
    import kit, things
    from sets import harbour as h
    sky=h.heaven('sunrise')
    sky.rotation_euler.z=math.radians(198)
    way=h.heading(195)
    water=h.sea_paint('sunrise',way,True)
    extent=h.stretch(-32,32,1,1250)
    sea=h.grid('pier.sea',extent,extent,lambda x,y:-.45,water,
               off=lambda x,y:max(abs(y)-2,x-8,-x-14))
    sea.visible_shadow=False
    sun=h.lamp_sun((-.5,.48,-.68),(1,0,0))
    if deck:
        stone=things.T('pierRock','#82718d','#4b4163')
        snow=things.T('pierIce','#fff4ec','#cfcae2')
        kit.box('pier.base',(-14,8),(-2,2),(-2,-.08),stone,0)
        kit.box('pier.snow',(-14,8),(-2,2),(-.08,0),snow,.008)
        for i in range(-14,8):
            for side in (-1,1):
                y=side*1.93
                kit.box('pier.cap',(i+.003,i+.997),(y-.087,y+.087),(-.27,-.004),stone,.006)
        for i in range(10):
            z=-.105*(i+1)
            kit.box('pier.step',(-4,4),(2+.25*i,2.25+.25*i),(-1.4,z),snow,.007)
        kit.slab('pier.ramp',[(8,0),(14,-2.4),(14,-2.8),(8,-.4)],(-2,2),stone,.01)
    return dict(sky=sky,sea=sea,sun=sun)

def item(width):
    """Flat white label. Origin at its centre, ink faces -Y."""
    import kit, things
    from sets.vehicles import letters
    def build():
        kit.box('item.paper',(-width*.5,width*.5),(-.0006,.0006),(-width*.22,width*.22),kit.flat('paper',(1,.97,.88),True),width*.01)
        letters('item.ink','ITEM',width*.85,'*#1b1524',.001,slant=0).location.y=-.001
    return things.make('item',build)
