"""403. One paw, two switches and a very conspicuous green twenty-four."""
import sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
from math import sin,cos,pi
from mathutils import Vector as V, Quaternion
import kit,motion,fx
from heroes import rtv02,phoboman,children
from sets.home import group
from s305_four import measured_walk
from four_common import Board
from four_street import dog,owner,column,flat,coat,ell,slab
from four_chase import cube,gallery,panel,pedal
from four_quay import quay,sign
from scene import shot,key,ease,jumps,render
from two_common import parse,span,X,Yt,Zt,where,put,stand,reach,WALK
from spark import Spark

from sets import harbour

parts={'paw':('403a','403d'),'gate':('403e','403g'),'river':('403h',)}
out,part,half,want=parse(sys.argv,tuple(parts))
b=Board(*parts[part])
s=kit.stage(night=harbour.LOOK['sunrise']) if part=='river' else kit.stage(bg='#ffebcc')
if half: s.render.resolution_percentage=50
cam=kit.camera((0,-4,1.2),(0,0,1.2),42)
cam.data.clip_end=1600
if part=='river':
    quay()
    city=sign()
else:
    kit.sun((.16,.82,-.63),3)
# Side gallery and gate are across the courtyard, away from the quay.
A=49
B=-50
if part=='paw':
    gallery(A-6.2,3,y=.71,rail=None)
    for i in (-1,1):
        panel(A-.28+4*i,.658)
    door=panel(A-.28,.658)
    plate,shoe=pedal(8)
# The larger button is reached by the short stair at the foot of the arch.
if part=='gate':
    cube((B+1,1,-.11),(25,20,.22),'#fff9f1')
    for i in range(7):
        cube((B-5.7+i*.64,.22,.07*(7-i)),(.64,2.4,.14*(7-i)),'#efcca9')
        cube((B-5.7+i*.64,.22,.14*(7-i)),(.64,2.4,.028),'#fff8f1')
    for i in range(2):
        rail=-1+2.27*i
        for j in range(10):
            x=B-5.75+.48*j
            cube((x,rail,1.48-.107*j),(.04,.04,.96),'#962d32',.002)
        tube=[(B-5.75+.48*j,rail,1.98-.107*j,.034,.034) for j in range(10)]
        kit.mesh('handrail',kit.tube(tube,20,10,(0,1,0)),coat('#962d32'))
    for mid,w in ((-3.85,10.5),(7.65,5.5)):
        cube((B+mid,2,2),(w,2,4),'#ffd9a3')
        for z in (.25,3.8):
            cube((B+mid,.95,z),(w,.18,.16),'#e0aa71')
    cube((B+1,2,5.9),(21,2,4),'#ffd9a3')
    # Round arch over the two marching files.
    for side in (-1,1):
        xx=B+3.15
        a=[(xx+side*1.75*cos(j*pi/30),2.63+1.75*sin(j*pi/30)) for j in range(16)]
        kit.slab('arch',a+[(xx,5.01),(xx+side*1.75,5.01)],(1.0,2.9),coat('#ffd9a3'),.002)
        cube((xx+side*1.85,.94,1.32),(.19,.21,2.64),'#fff7dd')
        for j in range(12):
            t=(j+.5)*pi/24
            at=(xx+side*1.83*cos(t),.947,2.63+1.83*sin(t))
            block=kit.box('voussoir',(-.115,.115),(-.079,.079),(-.09,.09),coat('#fff7dd'),.003)
            block.location=at
            block.rotation_euler.y=side*(pi/2-t)
    for i in range(-3,4):
        x=B+1+2.78*i
        cube((x,.92,6.03),(1.54,.21,1.94),'#813a32')
        for side in (-1,1):
            cube((x+side*.328,.801,6.035),(.58,.04,1.77),'#6ea5bd')
        cube((x,.84,5.09),(1.76,.39,.14),'#fff4dd')
        cube((x,.84,7.04),(1.83,.4,.14),'#ffedcd')
    cube((B+1,.63,7.67),(21,1.2,.23),'#fffdf9')
    cube((B+3.15,10,3),(10,.6,6),'#ffcc9a')
    neighbour=children._figure('neighbour',children.ADULT,'#e4aa86','#513638','#71aada','#ffe69a','#344566','bald','coat',adult=True)
    cube((B+3.78,.74,6.03),(1.36,.14,1.77),'#523844')
    cube((B+3.78,.4,4.59),(1.47,.45,1.04),'#ffd9a3')
    cube((B+3.78,.33,5.09),(1.77,.61,.12),'#fff4dd')
    def laundry():
        # One caught sheet, its trailing corners uneven.
        for i in range(-4,5):
            z=.061*cos(i*2)
            cube((i*.113,.029*cos(i*2),z),(.119,.041,.86-.055*i),'#fff6d5',.001)
            for j in (-1,1):
                ell('rose',(i*.113,.029*cos(i*2)-.024,z+.197*j),(.042,.013,.046),'#e3656b',.001)
                ell('bud',(i*.113,.029*cos(i*2)-.037,z+.197*j),(.016,.006,.02),'#ffc650',0)
    sheet=group('sheet',laundry)
    big,step=pedal(24)
    big.scale=(2.65,)*3
    step.scale=(2.16,)*3
# Balcony looking across the street at the river.
if part=='river':
    cube((1.5,-8,4.14),(8,3,.18),'#fff6f5')
    for i in range(-12,13):
        cube((1.2+i*.32,-6.59,4.65),(.022,.028,.91),'#962d32',.002)
    for z in (4.39,5.06):
        cube((1.4,-6.59,z),(8,.066,.056),'#962d32')
    cube((1.4,-6.59,5.11),(8,.075,.05),'#fff8f5')
    hero=phoboman.build()
else:
    dach=dog()
    lady=owner()
    bot=rtv02.build()
    rtv02.crisp(bot)
    gait=rtv02.Gait(bot,WALK)
if part=='gate':
    crowd=column(bot,[(1.61*i,1.59*j) for i in range(2) for j in range(7) if i+j])
    light=Spark([(B+.93*i/28,.25,1.72+3.6*i/28) for i in range(29)],.018)
if part=='paw':
    snow=fx.Snow((A,-.4,0),(6,2.6,4),74,.008)
kit.clean_light()


def press8(f,when):
    # The boot crosses the button, the knee stays outside the pressure plate.
    aim=dict(bot.hang)
    a=ease(f,when-20,when)
    c=ease(f,when+8,when+28)
    stride=a-c
    high=.2*sin(pi*stride)+stride*(.115-.061*ease(f,when,when+4))
    r=V((.015*stride,-.17*stride,-.103+.047*stride))
    aim.update(motion.planted(bot,r))
    hip,knee,foot=(V(bot.joints[n+'.L'][0]) for n in ('thigh','shin','foot'))
    target=foot+V((0,-.455*stride,high))
    aim['thigh.L'],aim['shin.L']=kit.reach(hip+r,target,(hip-knee).length,(knee-foot).length,(.14,-1,0))
    aim['foot.L']=Quaternion()
    aim['head']=X(.33+.19*stride)
    return aim,r


def walkbot(f,t,start,yaw):
    a,r=gait.at(1.3+t)
    distance=gait.at(1.3)[1].y-r.y
    spot=V(start)+V((sin(yaw),-cos(yaw),0))*distance
    put(bot,f,a,(r.x,0,r.z),spot,yaw)
    return spot


offset={'paw':0,'gate':264,'river':575}[part]
for f in span(want,b.stop):
    n,u=b.cut(f)[-1],b.along(f)
    t=f+offset
    if part=='paw':
        snow.at(f,.69)
        flip=ease(t,29,44)-ease(t,105,117)+ease(t,202,215)
        push=sum(ease(t,x,x+4)-ease(t,x+9,x+17) for x in (28,103,201))
        key(plate,f,location=(A,.41,.83),rotation_euler=(0,0,pi*flip))
        key(shoe,f,location=(A,0,.0925-.06*push))
        key(door,f,rotation_euler=(0,0,-1.65*(ease(t,134,157)-ease(t,176,194))))
    if part=='gate':
        key(big,f,location=(B,.43,1.27),rotation_euler=(0,0,pi*ease(t,369,390)))
        depress=ease(t,366,372)
        key(step,f,location=(B,0,.151-.092*depress))
        for clone,dx,dy in crowd:
            key(clone,f,location=(dx,dy,0 if n=='g' else -45))
    if part!='river':
        if n=='g':
            rank=walkbot(f,(t-433)/24,(B+2.32,1,0),0)
            key(sheet,f,location=rank+V((.28,-.45,1.23+.045*sin(t*.4))),rotation_euler=(.13*sin(t*.21),-.12,.04))
            put(neighbour,f,children.cheer(neighbour,f/24,'LR',.62),V(),(B+3.78,.58,4.22),-.21)
            neighbour.face.set(f,shocked=1)
        elif n=='c':
            pivot=ease(t,121,138)
            a,r=gait.at(1.3+max(0,t-134)/24)
            a['head']=Zt(.91*(1-ease(t,127,141)))
            put(bot,f,a,(r.x,0,r.z),(A-.63-.42*pivot,-1.69+gait.at(1.3)[1].y-r.y,0),pi*pivot)
        elif n in 'ad':
            start=28 if n=='a' else 201
            a,r=press8(f,start)
            turn=ease(t,start+22,start+42)
            drift=0
            if t>=start+29:
                a,r,drift=measured_walk(bot,t,[(start+i,start+i+9) for i in (29,39,49,59)])
            put(bot,f,a,r,(A-.45,-.247-drift,0),pi/2-1.58*turn)
        else:
            put(bot,f,bot.hang,V(),(0,0,-40),0)
        rtv02.scan(bot,f,point=1,spot=sin(.092*f),glow=1)
        # Paws, then the whole dog, then the sudden escape.
        near=ease(t,51,86)
        stretch=ease(t,80,97)-ease(t,108,119)
        jump=ease(t,206,222)
        lift=ease(t,216,240)
        leap=ease(t,249,265)
        if t<265:
            x=A+.88-.52*near+.42*ease(t,106,131)+.24*jump+.5*leap
            z=.86*lift+.23*sin(pi*leap)-.44*leap
            y=.018-.17*lift
            yaw=pi+pi*ease(t,222,255)
            dach(f,(x,y,z),yaw,.75*(sin(pi*near)+sin(pi*ease(t,106,131)))+.6*leap,
                 -.35+.6*stretch,.08*sin(.17*f),(.23-.17*ease(t,91,103))*stretch,
                 stretch,.13*lift-.19*leap)
        else:
            x=B-5.82+.0582*min(99,t-265)
            h=.14*sum(1-ease(x,B-5.51+.64*i,B-5.19+.64*i) for i in range(7))
            air=ease(t,345,366)
            z=h+.255*sin(pi*air)+air*(.205-.092*depress)
            dach(f,(x,.04,z),0,1-air,-.12-.47*ease(t,383,419),.12*sin(.08*f),roll=.08*sin(pi*air))
        # Owner squats and cradles the dog, who jumps right out of her hands.
        stoop=ease(t,189,213)-ease(t,218,242)
        behind=V((A+.96,.303,0)) if t<265 else V((B-5.96,.21,1.01))
        W=where(behind,0)
        r=V((0,.102*stoop,-.59*stoop))
        a=motion.idle(lady,f,f/24)
        a.update(motion.planted(lady,r,.03*stoop))
        a['chest']=X(.32*stoop)
        a['head']=Zt(-.65+.98*ease(t,235,265))@X(.37)
        grab=ease(t,190,213)-ease(t,247,261)
        for k,d in [('L',1),('R',-1)]:
            goal=(x+d*.177,y-.05,z+.137) if t<265 else behind+V((.34*d,-.5,1.51))
            a=reach(lady,f,a,r,W,k,goal,grab if t<265 else 1,(0,-1,.16),(-d,0,.7))
        put(lady,f,a,r,behind,0)
        lady.face.set(f,shocked=ease(t,94,114))
    if n=='h':
        at=(1,-7.03,4.23)
        turn=pi-.58*ease(t,625,668)
        a,r=stand(hero,f,where(at,turn),(2,0,.8))
        a['head']=Zt(-.68*ease(t,625,668)) @ X(.27-.35*ease(t,625,670))
        put(hero,f,a,r,at,turn)
    if n=='a':
        shot(cam,f,(A+.31,-4.65+1.31*u,1.24-.4*u),(A,-.1,1.03-.35*u),37)
    elif n=='b':
        shot(cam,f,(A-.42,-1.63,.43),(A+.145,.075,.48-.18*u),30)
    elif n=='c':
        shot(cam,f,(A+1.36,-4.48,1.85),(A-.63,-.31+.64*u,1.08),35)
    elif n=='d':
        shot(cam,f,(A+.15,-3.84,1.01),(A+.52+.37*u,0,.69+.2*u),38)
    elif n=='e':
        shot(cam,f,(x+.72,-4.3,1.1),(x+.27,.1,.56+z),41)
    elif n=='f':
        shot(cam,f,(B+.72,-4.05,.81+.58*u),(B,.05,.79+.31*u),38)
    elif n=='g':
        shot(cam,f,(B-3.52,-11.7-u*1.53,3.56+1.22*u),(B+2.29,-1.48*u,2.95-.85*u),30)
    else:
        shot(cam,f,(1.72+u*.44,-9.27,5.96),(1.76,-.07,1.22),35+u*5)
    if part=='gate':
        light.at(f,ease(t,386,420),cam,ease(t,399,432),ease(t,384,389)-ease(t,411,432))

if part=='river':
    b.speak({'F':hero})
    jumps(cam,cam.data,hero.rig)
else:
    for i in (38,127,245,325,523):
        if offset<i<=offset+b.stop:
            motion.blink(lady.face,i-offset)
    jumps(cam,cam.data,lady.rig,bot.rig)
render(out,b.stop,b.sounds,want)
