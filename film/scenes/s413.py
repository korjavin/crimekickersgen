"""The first unscheduled kick. A dripping messenger in the silent hall."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
from math import sin, cos, pi
import kit, things, motion
from mathutils import Vector as V
from scene import shot, key, ease, jumps, render
from two_common import parse, span, put, X, Yt, Zt
from four_common import Board
from four_street import folded,carry,slab,flat,coat,ell
from four_quay import potato
from heroes import rtv02
from s305_four import measured_walk

out,_,half,want=parse(sys.argv)
b=Board('413')
s=kit.stage(bg='#191a29')
if half: s.render.resolution_percentage=50
cam=kit.camera((0,-5,2),(0,0,1))
cam.data.clip_end=1600
kit.sun((.45,.3,-.88))
slab('floor',(-30,30),(-24,120),(-.25,0),flat('#303244'),0)
for i in range(-5,25):
    y=i*4
    for side in (-1,1):
        x=side*3.4
        slab('column',(x-.29,x+.29),(y-.38,y+.38),(0,7),coat('#515670','#222335'),.018)
        slab('strip',(x-.2,x+.2),(y-.4,y-.39),(2.8,2.85),flat('#ffba69'),0)
        slab('foot lamp',(x-.22,x+.22),(y-.402,y-.392),(.22,.255),flat('#ffba69'),0)
    slab('ceiling light',(-1,1),(y-.25,y+.25),(5.8,5.9),flat('#b6c4df'),0)
    slab('tile',(-24,24),(y-.018,y+.018),(0,.002),flat('#1d1c2a'),0)
for i in range(12):
    ell('wet boot',((-.25 if i%2 else .25),.57*i+.43,.005),(.17,.24,.003),flat('#151827'),0)
for i in range(7):
    ell('pool',(-.87+.28*cos(i),-.23+.11*sin(i),.004),(.31,.17,.002),flat('#1a1b29'),0)
h=rtv02.build()
rtv02.crisp(h)
bag=folded()
spud=potato()
shadow=ell('spud shadow',(0,0,0),(.098,.081,.002),flat('#151623'),0)
drops=[ell('drop',(0,0,0),(.014,.014,.025),flat('#74bbd9'),0) for i in range(4)]
kit.clean_light()

for f in span(want,b.stop):
    n,u=b.cut(f),b.along(f)
    lower=ease(f,8,43)
    release=ease(f,44,63)
    centre=V((-.99,-.29,.005+.29*(1-lower)))
    key(bag,f,location=centre)
    for i,drop in enumerate(drops):
        age=((f+7*i)%22)/22
        key(drop,f,location=(-.61-.23*i, -.43, max(.005,centre.z+.7*(1-age*age))),
            scale=(sin(pi*age),)*3)
    # The loose potato slips out of the side as the folded sign touches the floor.
    t=max(0,min((f-43)/65,1))
    roll=t*(1.55-.55*t)
    bounce=max(0,1-(max(0,f-43)/7)**2)*.22
    for start,length,height in ((50,8,.098),(58,6,.037),(64,4,.012)):
        if start<=f<start+length:
            bounce+=height*4*(f-start)*(start+length-f)/(length*length)
    kick=max(0,min((f-199)/86,1))
    travel=3.15*kick*(1.6-.6*kick)
    pos=V((-.60+.866*roll,.0-.375-.025*sin(pi*t)-travel,.09+bounce+.13*max(0,1-((f-203.5)/4.5)**2)))
    if f<43:
        pos=centre+V((.39,-.177,.30))
    else:
        pos.y-=.092*(1-ease(f,43,78))
    key(spud,f,location=pos,rotation_euler=(travel/.085,roll*10.4,.13*sin(15*roll)))
    key(shadow,f,location=(pos.x,pos.y,.007),scale=(max(.26,1-bounce*3),)*3)

    a,r,dist=measured_walk(h,f,[(215,228),(229,242),(243,256),(257,270),(271,284)],stride=.46)
    if f<215:
        crouch=lower*(1-ease(f,51,81))
        prep=ease(f,171,192)
        strike=ease(f,192,207)
        settle=ease(f,207,215)
        swing=prep-settle
        r=V((-.052*crouch-.086*swing,0,-.066-.205*crouch))
        a={**h.hang,**motion.planted(h,r)}
        a['chest']=X(.16*crouch+.035*swing)
        a=carry(h,f,a,r,centre,1-release)
        a['arm.L']=Yt(-.22*crouch-.2*swing) @ h.hang['arm.L']
        # A small deliberate backswing, then the toe goes through the contact point.
        forward=-.145*prep+.38*strike-.235*settle
        lift=.060*swing+.14*sin(pi*strike)*strike
        hip,knee,foot=(V(h.joints[k+'.L'][0]) for k in ('thigh','shin','foot'))
        target=foot+V((0,-forward,lift))
        a['thigh.L'],a['shin.L']=kit.reach(hip+r,target,(hip-knee).length,(knee-foot).length,(.1,-1,0))
        a['foot.L']=X(-.07*swing)
    look=ease(f,43,98)
    check=ease(f,119,135)-2*ease(f,139,155)+ease(f,156,169)
    a['head']=Zt(-.32+.41*look+.82*check) @ X(.25+.26*look-.32*abs(check)-.23*ease(f,210,270))
    put(h,f,a,r,(0,-dist,0),0)
    rtv02.scan(h,f,point=1,spot=-.81+1.12*look+.63*check,glow=.85+.15*sin(.085*f))
    if n=='413a':
        shot(cam,f,(1.8-1.25*u,-5.7+.7*u,1.52-.76*u),(-.34,-.13,1.05-.075*u),42)
    elif n=='413b' and f<119:
        shot(cam,f,(1.22,-1.23,.235),(.25,-.28,.136),54)
    elif n=='413b':
        shot(cam,f,(.48,-2.36,1.91),(.01,0,1.94-.12*u),52+8*u)
    else:
        shot(cam,f,(2.96,-3.65-2.52*u,1.17+.28*u),(.02,-.45-dist,1.03),31)
b.sounds += [('fx/hall',1,.15),('board/fx/tap',200,.36)]
jumps(cam,cam.data,h.rig,bag,spud)
render(out,b.stop,b.sounds,want)
