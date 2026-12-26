"""Between him and the pedal. Pho checks the tray and signals Windman."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *

take=Take('410b')
p,w,h,m=take.actors('PWFM')
spin=windman.hold(w)
kitchen()
sill()
tin=tray()
glove=mitt()
gust_fx=fx.Wind(fx.stream([(.59,-.60,1.56),(.31,-.78,1.21),(.02,-.88,.75),(.34,-2.36,.74)],spread=.11),.014,1.27)
kit.clean_light()
for f in take.frames:
    take.cut(f,(0,0,0),'PWFM')
    u=take.b.along(f)
    move=ease(f,8,47)
    gust=ease(f,68,85)
    fly=ease(f,81,99)
    release=ease(f,78,89)
    aim=V((1,-5,-.4))
    fan_at(w,spin,f,(.95,.046,0),-.27,aim,gust,f*.017+gust*13)
    # Primm checks the line past the left corner, then pulls back.
    x=V((-1.03,-.12,0))
    point=ease(f,6,23)-ease(f,46,74)
    pose(p,f,x,.26,aim,{'L':((-.51,-.648,1.25),(0,-1,0),(-1,0,0),0,point)},lean=.32*point)
    hands.shape(p,'L',point=point)
    center=V((-.015,-.54-.105*move,.643+.023*math.sin(f*.14)))
    change=Matrix.Rotation(-.31+.46*move,3,'Z') @ Matrix.Rotation(.44-.44*move,3,'X')
    goal=center+V((.47*fly,-2*fly,.18*fly-.44*fly*fly))
    key(tin,f,location=goal,rotation_euler=change.to_euler())
    place=V((0,-.188,0))
    touch={}
    for s,k in ((1,'L'),(-1,'R')):
        pos=center+change @ V((s*.301,.024,-.008))
        pos+=V((s*.064*release,-.06*release,.037*release))
        touch[k]=(pos,(-s*.5,-1,.03),(-s*.15,0,1),.16)
    pose(h,f,place,.05,aim.lerp(V((.95,0,1.59)),.64*(ease(f,35,51)-ease(f,55,68))),touch,lean=.075*move)
    h.face.set(f,angry=.34,swell=.25*math.sin(.055*f))
    key(glove,f,location=(-.125,-.49,.692))
    pose(m,f,(-.125,-.50,.646),.12,aim,size=.118)
    gust_fx.at(f,ease(f,75,85))
    take.shot((.64-1.10*u,-5.35+.73*u,1.81-.44*u),(-.08,-.27,1.16),47)
take.finish()
