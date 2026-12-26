"""One more passenger. Sentry faces left, then steps onto the tray with the left foot."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
from mathutils import Vector as V, Quaternion
import kit,fx
from heroes import rtv02
from scene import shot, key, ease, jumps, render
from two_common import parse, span, put, where, X, Zt
from s304_merge import cargo
from sets import harbour
from four_common import Board
from four_quay import sign,quay,potato,tray,block
from spark import Spark

out,part,half,want=parse(sys.argv,('toe','ride'))
b=Board('410a') if part=='toe' else Board('410c','410g')
s=kit.stage(night=harbour.LOOK['sunrise'])
if half:s.render.resolution_percentage=50
cam=kit.camera((0,-6,1),(0,0,1))
cam.data.clip_end=1600
quay()
board=sign()
rails=[block('runner',(0,0,0),(.07,.07,1.3),kit.flat('chrome'+str(i),kit.hexc('#6e5561'),True)) for i in (-1,1)]
bot=rtv02.build()
rtv02.crisp(bot)
pan=tray()
spud=potato()
load=[(potato(),V((i*.19+.016*math.sin(j+t),-.641+.144*j,1.21+.139*t))) for t in range(3)
      for j in range(2) for i in range(-1,2) if t==0 or abs(i)+j+t<4]
wind=fx.Wind(fx.stream([(-5,-.35,.27),(-2,-.25,.2),(-1,-.245,.11),(1.6,-.26,.11)],spread=.085),.014,1.1)
powder=fx.Burst((-.47,0,.03),'snow',(-1,0,.6),size=.021,speed=1.4)
signal=Spark(kit.smooth([(2,.62,3.15),(1.9,.61,3.54),(.7,.6,3.95),(-3,.5,4.35)],55),.024)
kit.clean_light()
for f in span(want,b.stop):
    n,u=b.cut(f),b.along(f)
    t=f if part=='toe' else f+192
    # Hold the leading boot still relative to the tray from 388 until the stop.
    pivot=ease(t,319,359)
    yaw=-1.24+(1.24+math.pi/2)*pivot
    step=ease(t,354,388)
    glide=ease(t,387,510)
    press=ease(t,490,505)
    flip=ease(t,499,517)
    ramp=ease(t,463,485)
    height=.1*ramp-.08*press
    hit=math.sin(math.pi*ease(t,488,523))
    board.at(f,flip,press)
    lift=ease(t,485,511)
    key(board.panel,f,location=(0,.62,1.55+1.15*lift))
    for k,i in zip(rails,(-1,1)):
        key(k,f,location=(2+i*1.47,.62,1.02+1.15*lift))
    panx=-.46-5.7*(1-ease(t,191,257))+2.46*glide
    key(pan,f,location=(panx,0,height),rotation_euler=(0,-.12*math.sin(math.pi*ease(t,454,489)),0))
    blow=ease(t,276,345)
    push=ease(t,36,73)
    key(spud,f,location=(-1.43-.29*push+3.1*blow,-.239-.28*ease(t,310,344),.082+.012*math.sin(21*blow)),
        rotation_euler=(0,-3.5*push+36*blow,.3))
    wind.at(f,(ease(t,191,204)-ease(t,240,256))+.69*(ease(t,270,285)-ease(t,311,331)))
    powder.at(f,(t-395)/24,cam,(panx-.24,0,.03))
    spot=V((-1+.225*step+2.46*glide,-.247,0))
    W=where(spot,yaw)
    root=V((.085*glide,-.108*step,-.088-.035*math.sin(step*math.pi)+height-.085*hit))
    a=dict(bot.hang)
    a['head']=X(.42-.31*step+.19*hit-.22*flip) @ Zt(-.29*math.sin(math.pi*blow)+.25*flip)
    a['spine']=X(.055+.08*hit)
    for k in 'LR':
        hip,knee,ankle=(V(bot.joints[p+'.'+k][0]) for p in ('thigh','shin','foot'))
        foot=ankle.copy()
        if k=='L':
            foot.y-=.252*step
            foot.z+=.20*math.sin(math.pi*step)+(.012+height)*step+.12*math.sin(math.pi*ease(t,322,350))
        else:
            trail=ease(t,384,414)
            foot.z+=.30*trail+height+.11*math.sin(math.pi*ease(t,14,55))
            foot.y+=.46*trail-.17*math.sin(math.pi*ease(t,14,55))
        a['thigh.'+k],a['shin.'+k]=kit.reach(hip+root,foot,(knee-hip).length,(ankle-knee).length)
        a['foot.'+k]=X(-.58*ease(t,388,420) if k=='R' else 0)
        a=cargo(bot,f,a,root,k,V((0,-.6,1.06))+root)
    put(bot,f,a,root,spot,yaw)
    rtv02.scan(bot,f,spot=.67*math.sin(t*.055),glow=1)
    for i,(pot,p) in enumerate(load):
        key(pot,f,location=W@(p+root+V((0,0,.024*hit*(i%3)))),rotation_euler=(i*.8,i*.21,yaw))
    if n=='410a':
        shot(cam,f,(-2.8+1.35*u,-5.7,1.4),(-1.05,0,1.09),43)
    elif n=='410c':
        shot(cam,f,(panx+.5,-1.7,.32),(panx,0,.09),41)
    elif n=='410d':
        shot(cam,f,(-2.2+2*u,-3.5,1.15),(-1.10+1.12*u,0,.22),34)
    elif n=='410e':
        shot(cam,f,(-.05,-2.36,.34),(-.6,0,.32),45+9*u)
    elif n=='410f':
        shot(cam,f,(spot.x+1,-6.8,1.2),(spot.x+.45,0,1.07),46)
    else:
        shot(cam,f,(2.75,-7.2-1.6*u,1.17+u),(1.67,.2,1.57+.39*u),39)
    signal.at(f,ease(t,517,577),cam,ease(t,535,584),ease(t,515,521)*(1-ease(t,566,584)))
jumps(cam,cam.data)
render(out,b.stop,b.sounds,want)
