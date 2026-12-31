"""Scene setup, take-relative speech and transforms for One More Time."""
from four_kitchen import *
from heroes import daughter,lunchlady
from four_common import dialogue
import os
if os.getenv("CK_SCOUT"):
    from scout_timing import SHOTS,lines
else:
    from six_timing import SHOTS,lines
from shots import W,P,M,F,D,L
from s07_people import tips
from s09_common import WALK
import random

def begin():
    out,k,*want=sys.argv[sys.argv.index('--')+1:]
    stop=SHOTS[k][1]
    sc=kit.stage(bg='#251735')
    sc.render.threads_mode='FIXED'
    sc.render.threads=2
    sc.eevee.taa_render_samples=3
    sc.render.resolution_percentage=33 if want else 100
    kit.sun((.45,.54,-.74),2.6)
    return out,k,stop,span(want,stop),want,kit.camera((0,-5,1),(0,0,1))

def cast(k,ids):
    modules=dict(W=windman,P=primm,M=tiebi,F=phoboman,D=daughter,L=lunchlady,R=rtv02)
    people={i:modules[i].build() for i in ids}
    for i,actor in people.items():
        if i=='R':
            rtv02.crisp(actor)
            continue
        if i=='P': moods(actor.face,3)
        for start,v,_,letters in lines(k):
            if v==globals()[i]: dialogue(actor.face,letters,start)
        if i in 'MDL':
            motion.blink(actor.face,28+ids.index(i)*13)
    return people

def finish(env,people):
    out,k,stop,frames,want,cam=env
    jumps(cam,cam.data)
    if 'P' in people:
        top=.524 if os.getenv('CK_SCOUT') and (SHOTS['chair'][0]<=SHOTS[k][0]<=SHOTS['rise'][0] or k in ('spectators','twoagain','relief')) else None
        if top:
            from scout_props import fold_hem
            fold_hem(people['P'])
        if want:
            for f in frames: primm.coat(people['P'],f,f,seat_top=top)
        else: primm.coat(people['P'],1,stop,seat_top=top)
    if not want:
        from draft_review import review
        review(out,k,frames,people,cam)
        if os.getenv('CK_REVIEW_ONLY'): return
    render(out,stop,[],want)

def floor():
    for j in range(-23,17):
        box(0,.21*j,-.041,14,.208,.08,('#ad6343','#ca7a49','#bc704d')[j%3],.001)

def wall(y=2.86):
    box(0,y,2,16,.12,4,'#814251')
    for j in range(-7,8):
        box(j,y-.09,1.9,.064,.1,3.8,'#5d3131')
    for z in (.12,1.13,3.15):
        box(0,y-.16,z,16,.12,.06,'#e19c56')
    for x in (-3,-1,1,3):
        box(x,y-.23,2.4,.22,.21,.38,'*#ffe697')
        for z in (2.19,2.61): box(x,y-.23,z,.29,.26,.055,'#412643')

def drape(x,y):
    for j in range(10):
        egg((x+.167*j,y,1.8),(.13,.135,2.92),('#9f1737','#76132d','#b02240')[j%3],0)
        box(x+.167*j,y-.115,.125,.18,.018,.033,'*#fdb44a',0)

def disc():
    egg((0,0,0),(.227,.026,.227),'*#efa542')
    egg((0,-.013,.003),(.216,.027,.216),'*#fff1a0')
    for x,z,r in ((-.095,.103,.043),(-.142,.035,.019),(.086,-.11,.031)):
        egg((x,-.039,z),(r,.004,r),'*#fbd374')

def chair(x,y,z=0,turn=0,legs=4,hole=False):
    def make():
        for i in range(legs):
            box(-.22+.44*(i//2)/max(1,legs//2-1),.2*(-1)**i,.22,.052,.054,.44,'#4e3041')
        for a in (-1,1):
            box(a*.22,.20,.63,.048,.052,.52,'#613c47')
            box(a*.22,0,.43,.06,.47,.06,'#a42532')
            box(0,a*.2,.43,.47,.06,.06,'#a42532')
        if not hole: box(0,0,.465,.52,.49,.078,'#dc3442')
        box(0,.20,.77,.53,.08,.28,'#bf2938')
        for a in (-1,1): egg((a*.19,.156,.79),(.012,.009,.012),'*#ffd684',0)
    return group('red seat',make,(x,y,z),turn)

def pulse(f,at,w=8):
    return ease(f,at-w,at)*(1-ease(f,at,at+w))
def clap(f,at=(17,46,80)):
    return max(pulse(f,j,7) for j in at)
def along(a,b,t):
    return V(a).lerp(V(b),t)
def target(p,way=(0,-1,0),palm=(0,0,1),amt=1):
    return (p,way,palm,.18,amt)
def human(h,f,x,turn=0,aim=None,arms=None,seat=None,lean=0,tilt=0,size=1,walk=None):
    base=None
    if walk:
        a,r,x,turn=walk.at(f)
        base=a,r
    elif seat is not None:
        a,r=seated(h,motion.idle(h,f,f/24),seat)
        if seat<.25:
            for sd,side in [(1,'L'),(-1,'R')]:
                a['shin.'+side]=(sd*.23,-1,-.06)
                a['foot.'+side]=(sd*.13,-.25,1)
        a['chest']=X(lean)
        base=a,r
    if aim is None: aim=(x[0]+math.sin(turn)*4,x[1]-math.cos(turn)*4,1.42)
    return pose(h,f,x,turn,aim,arms,size,lean,tilt+.026*math.sin(.055*f),base)
def robot(h,f,x,turn=0,head=0,nod=0,arms=None,seat=None,walk=None,blue=False):
    a,r=dict(h.hang),V((0,0,0))
    if walk:
        gait,origin,delay,speed=walk
        t=1+max(0,f-delay)*speed/24
        a,r=gait.at(t)
        x=V(origin)+V((math.sin(turn),-math.cos(turn),0))*(gait.at(1)[1].y-r.y)
        r=V((r.x,0,r.z))
    if seat is not None:
        a,r=seated(h,a,seat,.43)
        for sd,side in [(1,'L'),(-1,'R')]:
            a['shin.'+side]=(sd*.3,-1,-.05)
            a['foot.'+side]=(sd*.08,-.3,1)
    a['head']=Zt(head) @ X(nod+.026*math.sin(f*.078))
    for side,(p,d,*args) in (arms or {}).items():
        a=reach(h,f,a,r,where(x,turn),side,p,args[0] if args else 1,d,pole=(1 if side=='L' else -1,.3,-.6))
    rtv02.scan(h,f,glow=1,spot=math.sin(.063*f),point=.94)
    return put(h,f,a,r,x,turn)

def mitten():
    egg((0,0,0),(.085,.069,.113),'#e85688',.003)
    egg((.073,0,-.013),(.04,.053,.064),'#ec5d83',.002)
    egg((0,0,-.092),(.087,.077,.034),'#ffbcca')
    for a in range(3):
        o=box(0,-.068,.01,.085,.008,.01,'*#fff4cd',0)
        if a: # The knitted white star
            egg((0,-.068,.01),(.009,.005,.056),'*#fff4cd',0)
def mitts():
    return [group('pink wool',mitten) for _ in range(2)]
def glove_at(pair,f,h,bones,world):
    for obj,side in zip(pair,'LR'):
        m=world@bones['hand.'+side]
        length=(V(h.joints['hand.'+side][1])-V(h.joints['hand.'+side][0])).length
        p=m@V((0,length*.92,0))
        key(obj,f,location=p,rotation_euler=(m.to_quaternion()@X(-pi/2)).to_euler())
def palms(x,y,z,c):
    return {side:((x+sd*(.055+.29*(1-c)),y,z),(sd*-.36,-.6,.65)) for sd,side in [(1,'L'),(-1,'R')]}
def applause(x,y,z,c):
    return {side:target((x+sd*(.034+.31*(1-c)),y,z),(-.28*sd,-.52,.83),(-sd,0,0)) for sd,side in [(1,'L'),(-1,'R')]}
def backdrop():
    box(0,1.6,1.34,4.35,.07,2.68,'*#10122f')
    rnd=random.Random(67)
    for i in range(68):
        x,z=rnd.uniform(-2.1,2.1),rnd.uniform(.05,2.64)
        egg((x,1.54,z),(.014,.007,.014),'*#ffea9a',0)
        if i%7==0:
            box(x,1.53,z,.01,.01,.1,'*#ffe6b4',0)
            box(x,1.53,z,.065,.01,.01,'*#ffe6b4',0)
    drape(-3.48,1.42)
    drape(1.97,1.42)
def rows():
    for x in (-2.32,-1.62,-.92,.92,1.62,2.32):
        for y in (.93,1.96): chair(x,y)
def doors():
    for sd in (-1,1):
        box(sd*2.85,1.64,1.85,3.55,.14,3.75,'#bd7350')
        box(sd*1.1,1.54,1.39,.12,.19,2.78,'#5e3032')
        for z in (.2,1.25,2.6): box(sd*2.85,1.53,z,3.4,.11,.08,'#ebaa59')
    box(0,1.55,2.81,2.36,.21,.17,'#5e3032')
def snowfield():
    box(0,0,-.067,26,23,.126,'#d7eaff',0)
    rng=random.Random(62)
    for i in range(17):
        x=i-8
        h=rng.uniform(3.2,6)
        box(x,7,h/2,.99,.8,h,['#324369','#433852','#293557'][i%3])
        for z in range(1,int(h*1.3)):
            box(x,6.56,z*.69,.28,.05,.33,rng.choice(['*#ffe794','#293556','*#ffaa5a']),0)
    for i in range(44):
        egg((rng.uniform(-7,7),rng.uniform(3,5),0),(.47,.37,rng.uniform(.09,.28)),'#eff8ff',0)
    return fx.Snow((0,0,0),(7,6,3.8))

def carton(x=0,y=0):
    tan,edge='#bb7441','#843b2c'
    for s in (-1,1):
        box(x+s*.88,y,.61,.038,1.52,1.22,tan)
        box(x,y+s*.75,.61,1.78,.036,1.22,tan)
        box(x+s*.73,y-.78,.61,.067,.017,1.22,edge)
    shape=[]
    for j in range(10):
        r=.29 if j%2==0 else .13
        shape.append((x+r*math.sin(j*pi/5),.67+r*math.cos(j*pi/5)))
    kit.slab('prop star',shape,(y-.8,y-.78),mat('*#ffde60'),.008)
    return [group('flap',lambda:box(0,-s*.372,0,1.76,.74,.032,'#d99a60'),(x,y+s*.75,1.22)) for s in (-1,1)]
def close_lid(flaps,f,amt):
    for sd,lid in zip((-1,1),flaps):
        key(lid,f,rotation_euler=(-sd*(1-amt)*1.98,0,0))
def corridor():
    floor()
    wall()
    doors()
    for sd in (-1,1):
        box(sd*.524,1.78,1.34,1.02,.08,2.68,'#6a3841')
        box(sd*.524,1.73,1.81,.61,.04,.74,'*#fbd381')
        box(sd*.15,1.65,1.18,.06,.12,.24,'#edb75c')
def house():
    for s in (-1,1):
        box(s*3.4,1.95,2,4.6,.37,4,'#a94e37')
        for x in (1.55,3.35):
            box(s*x,1.74,2,.61,.05,1.23,'*#ffd578')
            box(s*x,1.7,2,.036,.05,1.29,'#602733')
            box(s*x,1.69,2,.62,.06,.035,'#602733')
        box(s*3.4,1.52,3.1,4.6,.58,.14,'#eff7ff')
    doors()
    box(0,2.9,1.6,2.9,.05,3.3,'*#ffd792')
    box(0,1.66,3.44,11,.43,1.17,'#7d3440')
    box(0,1.14,3,3.01,1.3,.16,'#f1f8fe')
def star_flat():
    box(0,0,0,4,.09,2.45,'#131739')
    rng=random.Random(501)
    for _ in range(38):
        x,z=rng.uniform(-1.85,1.85),rng.uniform(-1.13,1.13)
        box(x,-.056,z,.066,.01,.018,'*#ffda67',0)
        box(x,-.057,z,.012,.01,.09,'*#fff9c9',0)
    for s in (-1,1):
        box(0,0,1.21*s,4.12,.15,.13,'#b0693e')
        box(s*1.98,0,0,.14,.15,2.45,'#854434')
