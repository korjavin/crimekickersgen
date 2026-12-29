"""At the auditorium door, then the breeze reaches the curtain."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *
env=begin()
out,k,n,frames,want,cam=env
floor()
if k=='601a':
    wall()
    for x in (-1.35,1.35): box(x,2,1.4,.12,.4,2.8,'#54273c')
    box(0,2,2.76,2.8,.4,.12,'#54273c')
    people=cast(k,'W')
    h=people['W']
    spin=windman.hold(h)
    flow=fx.Wind(fx.stream([(-.6,.55,1.4),(-.75,-.3,1.25),(-1,-1.3,1.4),(-1.6,-2,.75)],count=7,spread=.28),.018)
    for f in frames:
        u=ease(f,1,n)
        a,r=stand(h,f,where((0,1,0),0),(.85-1.6*u,-3,.72),.08*u)
        put(h,f,windman.carry(h,a,.71+.29*ease(f,10,38)),r,(0,1,0),0)
        key(spin,f,rotation_euler=(0,f*.35,0))
        flow.at(f,ease(f,14,42))
        shot(cam,f,(.3-.71*u,-2.14-.52*u,1.49),(-.21,1,1.44),48)
else:
    people={}
    wall(3)
    for j in range(-2,2): drape(j*1.67,1.5)
    for a in (-1,1):
        for x in (.96,1.65,2.34):
            for y in (-2.8,-1.8,-.8): chair(a*x,y,turn=pi)
        egg((a*.23,1.34,.10),(.17,.30,.112),'#637080')
        box(a*.23,1.30,.034,.32,.50,.055,'#384256')
        egg((a*.23,1.39,.19),(.12,.145,.12),'#434651')
    flow=fx.Wind(fx.stream([(0,-4,.71),(.28,-1.7,.55),(-.18,-.34,.4),(0,1,.17)],count=6,spread=.17),.012)
    sight=fx.Sight()
    for f in frames:
        u=ease(f,1,n)
        flow.at(f,1)
        sight.at(f,1,reach=2.3+4*u,centre=(0,-3,.3))
        shot(cam,f,(.04,-4.58+4.1*u,1.17-.84*u),(0,1.32,.39-.23*u),32)
finish(env,people)
