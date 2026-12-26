"""From the dragon mug to the river. Cut from the boot on the pedal to the first step."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import kit,things,motion
from mathutils import Vector as V
from three_common import mug,item
from four_common import Board
from four_quay import sign,quay,block,flat
from four_street import folded,carry
from scene import shot,key,ease,jumps,render
from two_common import parse,span,put,where,stand,X,Zt
from s305_four import measured_walk
from sets import harbour
from heroes import rtv02,phoboman
from spark import Spark

out,part,half,want=parse(sys.argv,('hall','arrival'))
hall=part=='hall'
b=Board('401a','401b') if hall else Board('401c','401f')
s=kit.stage(bg='#191a29',night=None if hall else harbour.LOOK['sunrise'])
if half: s.render.resolution_percentage=50
cam=kit.camera((0,-5,2),(0,0,1))
cam.data.clip_end=1600
frames=span(want,b.stop)

if hall:
    kit.sun((.45,.3,-.88))
    block('floor',(0,40,-.12),(48,120,.24),flat('#303244'))
    for i in range(-4,20):
        y=i*4
        for side in (-1,1):
            x=side*3.4
            block('column',(x,y,3.5),(.58,.76,7),things.T('pillar','#515670','#222335'),.018)
            block('strip',(x,y-.4,2.8),(.4,.02,.05),flat('#ffba69'))
        block('light',(0,y,5.8),(2,.5,.1),flat('#b6c4df'))
        block('grout',(0,y,.001),(40,.027,.002),flat('#1d1c2a'))
    chief=rtv02.build()
    rtv02.crisp(chief)
    h=phoboman.build()
    cup=mug()
    tag=item(.054)
    tag.parent=cup
    tag.location=(-.042,-.041,.092)
    tag.rotation_euler.z=-.66
    base=V((-.46,-.71,1.05))
    block('plinth',(base.x,base.y,.525),(.47,.35,1.05),things.T('podium','#596582','#222337'),.009)
    block('reader',(base.x,base.y,1.051),(.36,.26,.004),flat('#ffab39'))
    laser=block('scan',(0,0,0),(.15,.002,.003),flat('#ffb224'))
    frame=things.make('panel',lambda:None)
    for i in (-1,1):
        block('edge',(i*.52,-.36,.73),(.024,.012,1.59),flat('#ffb336')).parent=frame
        block('edge',(0,-.36,.73+i*.79),(1.05,.012,.024),flat('#ffb336')).parent=frame
    key(cup,1,location=base)
    kit.clean_light()
    for f in frames:
        u=b.along(f)
        key(laser,f,location=base+V((0,-.061,.12-.11*ease(f,5,64))),hide_render=f>=73)
        angle=-.95
        a=dict(chief.hang)
        a['head']=X(.39-.31*ease(f,71,102)) @ Zt(.13*math.sin(math.pi*u))
        put(chief,f,a,V(),(.80,.08,0),angle)
        rtv02.scan(chief,f,point=1,spot=math.sin(.08*f),glow=.85+.15*math.sin(f*.24))
        anchor=V((base.x,base.y,1.22))
        scale=.65*ease(f,73,90)+.0001
        key(frame,f,location=anchor,scale=(scale,)*3)
        pa,pr=stand(h,f,where(anchor,0,scale),(0,-5,1.65))
        put(h,f,pa,pr,anchor,0,scale)
        if f<=72:
            shot(cam,f,base+V((.15*(1-u),-.46+.22*u,.16-.09*u)),base+V((0,0,.068)),54)
        else:
            shot(cam,f,(-.84+.54*u,-3.85-.66*u,1.73),(-.01,-.42,1.62),44)
else:
    quay()
    bed=harbour.grid('bed',[-42,42],[-24,3,5.4,10,30,70],
                     lambda x,y: -min(3,max(0,y-3)*.255),flat('#645469'))
    bed.hide_render=True
    bed['look']='sunrise'
    pts,rows=harbour.field((0,2.35),0.,(-13,14),(0,9),(1.96,2.04),lambda x,y: x<.5 or x>4.5)
    army=harbour.Army(pts,rows,0.,bed)
    guard=rtv02.build()
    rtv02.crisp(guard)
    case=folded()
    city=sign()
    wave=Spark(kit.smooth([(2,.62,2),(2,.6,2.4),(.2,1.4,3.9),(-6,2,4.2)],54),.027)
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f),b.along(f)
        launch=ease(f,297,312)
        army.at(f,seconds=min(f-120,0)/24+max(f-302,0)/24,stand=ease(f,109,120)-launch,weed=0)
        # The carrier puts down the case before the two posts extend.
        walk=f-120
        a,r,travel=measured_walk(guard,walk,[(1,16),(17,32),(33,48),(49,64)],stride=.44)
        p=V((1.14,1.55-travel,0))
        lower=ease(f,185,203)
        unfold=ease(f,204,230)
        tap=ease(f,227,251)
        down=ease(f,250,263)
        lift=math.sin(math.pi*tap)*.23
        if f>=185:
            r=V((.14*tap,.02,-.058-.22*(lower-ease(f,205,222))-.056*down))
            a={**guard.hang,**motion.planted(guard,r)}
            a['chest']=X(.21*(lower-ease(f,205,222)))
            hip,knee,ankle=(V(guard.joints[q+'.L'][0]) for q in ('thigh','shin','foot'))
            target=ankle+V((.407*tap,.087*tap,.10*tap-.08*down+lift))
            a['thigh.L'],a['shin.L']=kit.reach(hip+r,target,(hip-knee).length,(knee-ankle).length)
        a['head']=X(.3*(ease(f,168,190)-ease(f,282,318)))
        centre=V((-.90+.83*lower,-.32-.42*lower,.28*(1-lower)))
        a=carry(guard,f,a,r,centre,1-ease(f,199,211))
        key(case,f,location=(p+centre+V((.93, .73,0))*unfold if f>=121 else V((0,0,-12))),scale=(max(.001,1-unfold),)*3)
        put(guard,f,a,r,p if f>=121 else (0,0,-12),0)
        rtv02.scan(guard,f,point=1,spot=math.sin(f*.09),glow=1)
        key(city.root,f,location=(1.07+.93*unfold,-.74*(1-unfold),0),scale=(.0001+.9999*unfold,)*3)
        city.at(f,1-ease(f,260,280),down)
        if n=='401c':
            shot(cam,f,(-7+3*u,-4.2,2.3+2.9*u),(0,6,.55),29)
        elif n=='401d':
            shot(cam,f,(-1+1.5*u,-6.8,1.28+.57*u),(1.51,.1,1.01),43)
        elif n=='401e' and f<=265:
            shot(cam,f,(2.75,-1.72,.46),(2,0,.14),50)
        elif n=='401e':
            shot(cam,f,(6.7,-4.8,1.98),(2.07,0,1.4),46)
        else:
            shot(cam,f,(6.4+3.1*u,-8,3+3*u),(-1.5,1.8,1.3),32)
        wave.at(f,ease(f,285,354),cam,ease(f,300,370),ease(f,282,292)*(1-ease(f,344,360)))
jumps(cam,cam.data)
render(out,b.stop,b.sounds,want)
