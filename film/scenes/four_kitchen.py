"""Part Four interiors. Ground level zero, looking towards +Y from the open wall.
All loose props have their origin at the centre, except the tray (underneath).
"""
import math
import sys
from pathlib import Path
from functools import lru_cache

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / 'scenes')]
import bpy
import fx, kit, hands, motion, things
from heroes import children, phoboman, tiebi, windman, primm, rtv02
from mathutils import Vector as V, Matrix, Quaternion
from scene import shot, key, ease, jumps, render
from s07_people import X, Yt, Zt, seated, moods, look, where
from two_common import reach, stand, span, put, parse, Stroll
from sets.home import group
from sets.vehicles import letters
from four_common import Board

pi = math.pi
off = V((0,0,-18))
up = V((0,0,1))
cream, wine, brass = '#ffe4ba', '#9d3636', '#e79935'
mint, ivory, green = '#98d7bc', '#fcf2d9', '#245b57'


@lru_cache(None)
def mat(c):
    return kit.toon('k.'+c,kit.hexc(c)) if not c.startswith('*') else kit.flat('k.'+c,kit.hexc(c[1:]), True)


def box(x,y,z,w,d,h,c,ink=.004):
    return kit.box('k.tile',(x-w*.5,x+w*.5),(y-d*.5,y+d*.5),(z-h*.5,z+h*.5),mat(c),ink)


def egg(pos,dims,c,edge=.002):
    o=kit.mesh('k.oval',kit.ball(pos,dims),mat(c))
    if edge: kit.ink_outline(o,edge)
    return o


def tray():
    """Dark tin, .72 by .42, underside at zero."""
    def build():
        box(0,0,.009,.72,.42,.018,'#414767',.003)
        for s in (-1,1):
            box(s*.352,0,.025,.016,.42,.04,'#242745',.002)
            box(0,s*.202,.025,.69,.016,.04,'#242745',.002)
            box(s*.352,0,.045,.02,.425,.006,'#bcd6e2',.001)
            box(0,s*.202,.045,.72,.02,.006,'#bcd6e2',.001)
    return group('bakingTray',build)


def potato():
    def bake():
        egg((0,0,0),(.085,.069,.069),'#d18330',.003)
        for x,y,z in [(0,-.061,.026),(.034,-.06,-.008),(-.052,-.05,-.012),(-.035,-.028,.054),(.057,.03,.039),(.04,.04,-.045)]:
            egg((x,y,z),(.009,.007,.006),'#834427',0)
        egg((-.009,-.043,.051),(.024,.005,.006),'#ffd786',0)
    return things.make('jacket',bake)


def mitt():
    def make():
        egg((0,0,0),(.094,.074,.127),'#9bdcf2',.003)
        egg((.08,-.013,.003),(.052,.053,.077),'#9bdcf2',.002)
        egg((0,0,-.09),(.092,.066,.037),'#4188ac',.003)
        for x in (-.03,.01,.05):
            egg((x,-.072*(1-(x/.1)**2)**.5,.008),(.004,.003,.038),'#6090b9',0)
    return things.make('ovenMitt',make)


def loaded(count=8):
    t=tray()
    food=[potato() for _ in range(count)]
    for i,o in enumerate(food):
        o.parent=t
        o.location=((-1.5+i%4)*.17,(-.5+i//4)*.166,.088)
    return t, food


def people(neighbour=True):
    """The neighbour wears her hair in a grey braid and gold reading glasses."""
    colors=('#eeaf7b','#d8cfd5','#a4324d','#ffc560','#494062','bob') if neighbour else ('#d99056','#583726','#366494','#eca63b','#232d49','cap')
    h=children._figure('neighbour' if neighbour else 'caretaker',children.ADULT,*colors,'cardigan',adult=True)
    moods(h.face,1)
    mouth=h.face.parts['mouth']
    for name,w,d in [('a',.023,.022),('e',.027,.012),('o',.015,.019)]:
        k=mouth.shape_key_add(name=name)
        k.value=0
        points=kit.oval(0,1.54,w,d,(len(k.data)-1)//7)
        k.data.foreach_set('co',[v for p in h.face._lay(points,1) for v in p])
    if neighbour:
        for i in range(10):
            r=.036-.0016*i
            h.skin(egg((-.018*(-1)**i,.127,1.57-.032*i),(r,r,.045),'#d0c6c5'),['head' if i<4 else 'chest'])
        for s in (-1,1):
            knots=[(s*.044+.038*math.cos(a),-.122,1.596+.032*math.sin(a),.004,.004) for a in [i*pi/12 for i in range(25)]]
            h.skin(kit.mesh('spectacles',kit.tube(knots,50,8,(0,1,0)),mat('#763820')),['head'])
            h.skin(egg((s*.115,-.026,1.556),(.012,.012,.014),brass),['head'])
        h.skin(box(0,-.139,1.60,.022,.008,.006,'#843329',0),['head'])
        for i in range(4):
            h.skin(egg((0,-.112,1.28-.094*i),(.012,.011,.012),brass),['chest' if i<2 else 'spine'])
    else:
        for s in (-1,1):
            h.skin(egg((.02*s,-.113,1.559),(.024,.013,.012),'#573021'),['head'])
            h.skin(box(s*.071,-.087,1.205,.036,.048,.314,'#263455'),['chest'])
    return h


def kitchen(origin=(0,0,0),night=False):
    """Mint back wall y=1.75, oven x=0, work surface z=.86. Free floor +-3 x -3..1."""
    def make():
        box(0,0,-.055,11,8,.106,'#eedeca')
        for i in range(-9,10):
            box(i*.58,0,-.001,.008,8,.003,'#b9a499',0)
            box(0,i*.58,-.001,11,.008,.003,'#b9a499',0)
        box(0,1.82,1.92,10,.12,3.84,mint)
        for n in range(-8,9):
            x=n*.57
            for z in (.22,.63,1.9,2.4):
                if z<1 and abs(x)<.7: continue
                box(x,1.50,z,.555,.49,.39 if z<1 else .49,green)
                box(x,1.245,z,.52,.025,.34 if z<1 else .43,'#69c0a3')
                box(x,1.224,z,.445,.023,.255 if z<1 else .35,'#84d5b9',.002)
                egg((x+.167,1.192,z-.06),(.026,.022,.026),brass)
            for i in range(3):
                for j in range(4):
                    box(x+i*.19-.19,1.74,1+j*.19,.185,.05,.183,ivory if (i+j)%3 else '#fff8ef',.0012)
        box(0,1.46,.86,9,.64,.06,'#cf814d')
        box(0,1.43,.414,1.13,.53,.82,'#e3ecec')
        box(0,1.149,.364,1.01,.047,.55,'#263149')
        box(0,1.119,.36,.91,.029,.44,'*#ed7e28')
        for z in (.21,.45): box(0,1.099,z,.9,.018,.018,'#34445c')
        for x in (-.4,-.14,.14,.4): egg((x,1.118,.743),(.052,.044,.052),'#34445c')
        for x in (-1.84,-1.58,-1.31,1.64,1.95):
            egg((x,1.52,1.02),(.099,.099,.149),ivory)
            box(x,1.52,1.156,.136,.128,.045,wine)
            egg((x,1.42,1.025),(.044,.018,.048),wine)
        for x in (-.28,.28):
            egg((x,1.44,.897),(.205,.194,.015),'#36374a')
        for i,c in enumerate(('#de573e','#f7a932','#af3436')):
            x=.86+i*.175
            egg((x,1.41,.972),(.082,.085,.081),c)
            egg((x-.027,1.415,1.046),(.042,.012,.016),green)
        box(0,1.232,1.645,8,.08,.034,'*#ffd392' if night else ivory)
    return group('kitchen',make,at=origin)


def gallery(base,doors=True):
    """Empty gallery along X at y=0. Red balustrade in front. Number 11 left of 12."""
    def make():
        box(0,0,-.074,17,5,.148,'#e6dccd')
        box(0,1.33,2,17,.24,4,cream)
        for z in (.12,2.56,2.73):
            box(0,1.17,z,17,.16,.098,'#da9d74')
        for i in range(-3,4):
            x=2.16*i
            if doors:
                box(x,1.12,1.13,1.42,.16,2.26,'#9b613d')
                box(x,1.016,1.10,1.22,.065,2.2,'#763b2e')
                for z in (.5,1.5):
                    box(x,.98,z,1.043,.05,.8,'#a25538')
                egg((x+.48,.895,.93),(.052,.063,.052),brass)
                box(x,.93,1.88,.34,.044,.207,ivory)
                letters('number',str(11+i),.19,'#412435',.014,slant=0).location=(x,.895,1.88)
            else:
                box(x,1.05,1.52,1.48,.2,1.6,'#664235')
                box(x,.925,1.52,1.35,.105,1.45,'#395e76')
                box(x,.855,1.52,.045,.045,1.47,cream)
                box(x,.855,1.49,1.35,.045,.045,cream)
                box(x,.81,.795,1.61,.37,.11,ivory)
        for i in range(-30,31):
            x=i*.27
            box(x,-1,.437,.028,.034,.89,wine,.003)
            if i%4==0:
                box(x,-1,.455,.072,.077,.93,wine)
                egg((x,-1,.957),(.056,.056,.063),brass)
        for z in (.09,.68,.86):
            box(0,-1,z,17,.075,.047,wine)
        box(0,-1,.898,17,.082,.03,'#fff8ea')
    return group('gallery',make,at=base)


def pose(h,f,at,turn,aim,targets=None,size=1,lean=0,tilt=0,base=None):
    """Targets: {side: (finger position, finger direction, palm, closure[, weight])}."""
    W=where(at,turn,size)
    if base is None:
        a,r=stand(h,f,W,aim,lean)
    else:
        a,r=base
        a=look(h,a,r,W,aim,.87,1.12,.18)
    if tilt:
        a['head']=a['head'] @ Yt(tilt)
    for k,target in (targets or {}).items():
        p,way,palm,close,*weight=target
        amt=weight[0] if weight else 1
        a=reach(h,f,a,r,W,k,p,amt,way,palm)
        if hasattr(h,'grids'):
            hands.shape(h,k,hold=close*amt,open=(1-close)*amt)
    return put(h,f,a,r,at,turn,size)


def local_hand(W,p,k,amount=.5,weight=1):
    side=1 if k=='L' else -1
    return (W @ V(p), W.to_3x3() @ V((-.32*side,-1,-.12)),W.to_3x3() @ V((-side,0,.6)),amount,weight)


def hold_tray(h,f,at,turn,aim,t,lower=0):
    W=where(at,turn)
    z=.695-.17*lower+.012*math.sin(.076*f)
    y=-.356
    a={k:local_hand(W,(s*.286,y-.044,z-.012),k,.18) for k,s in [('L',1),('R',-1)]}
    pose(h,f,at,turn,aim,a,lean=.115)
    p=W @ V((0,y,z))
    key(t,f,location=p,rotation_euler=(0,0,turn))
    return p


class Take:
    def __init__(self,n,parts=None,quay=()):
        self.out,self.part,half,self.want=parse(sys.argv,tuple(parts or ()))
        if parts:
            names=parts[self.part]
            self.b=Board(n+names[0],n+names[-1])
        else:
            self.b=Board(n)
        self.frames=span(self.want,self.b.stop)
        s=kit.stage(bg='#ffd9b2')
        if half: s.render.resolution_percentage=50
        if self.part not in quay: kit.sun((.45,.64,-.83),2.45)
        self.cam=kit.camera((0,-4,1),(0,0,1))
        self.cam.data.clip_end=1600
        self.cast={}
        self.props=[]
        self.primm_frames=[]

    def actors(self,names):
        funcs={'P':primm.build,'F':phoboman.build,'W':windman.build,'M':tiebi.build,'R':rtv02.build,'G':people,'J':lambda:people(False)}
        for k in names:
            h=self.cast[k]=funcs[k]()
            if k in 'MPW': moods(h.face,5 if k=='W' else 3)
        return tuple(self.cast[k] for k in names)

    def cut(self,f,origin,cast,props=()):
        self.f,self.O=f,V(origin)
        for k,h in self.cast.items():
            if k not in cast: key(h.rig,f,location=off)
        for o in self.props:
            if o not in props: key(o,f,location=off)
        if 'P' in cast: self.primm_frames.append(f)

    def shot(self,eye,aim,lens=50):
        shot(self.cam,self.f,self.O+V(eye),self.O+V(aim),lens)

    def finish(self):
        if self.primm_frames:
            h=self.cast['P']
            if self.want and '-' not in self.want[0]:
                for f in self.primm_frames: primm.coat(h,f,f)
            else:
                for a,b in zip(self.b.C.values(),list(self.b.C.values())[1:]):
                    fs=[f for f in self.primm_frames if a<=f<b]
                    if fs: primm.coat(h,fs[0],fs[-1])
        self.b.speak(self.cast)
        for k,h in self.cast.items():
            if k=='R': continue
            for f in range(41+ord(k)%31,self.b.stop,115+ord(k)%19):
                motion.blink(h.face,f)
        jumps(self.cam,self.cam.data)
        render(self.out,self.b.stop,self.b.sounds,self.want)


def sill(origin=(0,0,0)):
    """View from the street into the neighbour's kitchen. Sill at .55."""
    def make():
        box(0,-.726,.225,9,.24,.60,cream)
        box(0,-.771,.515,3.98,.42,.071,'#bb7250')
        box(0,-.852,.457,4.07,.35,.048,ivory)
        for s in (-1,1):
            box(s*3.13,-.73,1.71,2.52,.245,2.9,cream)
            box(s*1.871,-.757,1.61,.12,.27,2.24,'#803735')
            box(s*1.792,-.82,1.61,.048,.155,2.18,'#bc6841')
            box(s*1.90,-.887,1.61,.076,.036,2.24,ivory)
        box(0,-.72,2.86,8,.27,.54,cream)
        box(0,-.727,2.561,3.94,.26,.12,'#803735')
        box(0,-.923,.559,4.06,.144,.024,'#fffdf2')
    return group('streetWindow',make,at=origin)


def fan_at(h,spin,f,spot,turn,aim,power,angle):
    W=where(spot,turn)
    a,r=stand(h,f,W,aim,.06+.18*power)
    a=windman.carry(h,a,1,0)
    a=motion.touch(h,f,a,r,'R',(-.34,-.67,1.55),power,(0,-1,.27))
    put(h,f,a,r,spot,turn)
    key(spin,f,rotation_euler=(0,angle,0))


def ladle(spoon,h,M,W,f,target,k='L'):
    """Keep the bowl open to the sky even when crossing in front of Pho."""
    from s308_soup import ladle_at
    o,w,m,d,z,e=h.grids[k]
    grip=W @ M['hand.'+k] @ h.rest['hand.'+k].inverted() @ (o+w*.074*z+d*.032*z*e)
    axis=(V(target)-grip).normalized()
    side=V((0,1,0)).cross(axis).normalized()
    roll=math.atan2(axis.dot(side.cross(up)),side.dot(up))
    ladle_at(spoon,h,M,W,f,target,roll,k)


def sitting(h,f,seat=.08):
    a,r=seated(h,motion.idle(h,f,f/24,.25),seat,.24)
    for k in 'LR':
        a['shin.'+k]=(0,-1,-.28)
        a['foot.'+k]=(0,-.12,1)
    return a,r
