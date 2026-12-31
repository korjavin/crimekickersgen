"""After the credits. The listener stays entirely behind the chair."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *

env=begin()
out,k,n,frames,want,cam=env
people={}
steel='#233147'
red='*#ff3725'
amber='*#ffae43'
for j in range(13):
    box(0,j-6,-.055,12,.986,.1,'#182136',0)
for i in range(-5,6):
    box(i,4,2.8,.96,.2,5.6,steel)
    box(i,3.88,3.95,.72,.05,.035,red)
for s in (-1,1):
    for j in range(-3,4):
        box(s*3.4,j,2.5,.18,.98,5,'#13203a')
        box(s*3.27,j,1.9,.05,.052,3.75,red)
    box(s*2.7,-1,.012,.044,10,.015,red)
if k=='grid':
    box(0,3.6,2.5,5,.25,3.24,'#090d1d')
    for i in range(-5,6):
        for j in range(-3,4):
            x,z=.41*i,2.5+j*.408
            box(x,3.44,z,.32,.08,.28,steel)
            if (i,j)!=(0,0):
                box(x,3.38,z,.23,.04,.063,amber)
    alert=group('lost signal',lambda:[box(0,0,0,.33,.06,.053,red),box(0,0,0,.053,.06,.33,red)])
    for f in frames:
        u=ease(f,1,n)
        a=.03 if f<58 and f%14<6 else 1
        key(alert,f,location=(0,3.36,2.5),scale=(a,a,a),rotation_euler=(0,pi/4,0))
        shot(cam,f,(0,-2+3.99*u,2.43),(0,3.4,2.5),41)
else:
    for s in (-1,1):
        box(s*.97,3.68,1.84,1.91,.24,3.68,'#12162c')
        box(s*1.94,3.53,1.84,.045,.04,3.68,amber)
    people={'A':rtv02.build(),'B':rtv02.build()}
    for h in people.values(): rtv02.crisp(h)
    gait={i:rtv02.Gait(h,WALK) for i,h in people.items()}
    wide=k not in ('report','reply','refuse','hall')
    if k!='hall':
        def seat():
            box(0,-2.87,1.18,1.85,.43,2.36,'#060611')
            for s in (-1,1):
                box(s*.92,-2.81,1.19,.06,.46,2.38,'#461724')
                box(s*1.01,-2.22,1,.28,1.51,.39,'#100d20')
            box(0,-2.31,.66,1.9,1.23,.37,'#080818')
        chairback=group('support',seat)
        box(0,-1.23,.95,4.7,.73,.19,'#101023')
        box(0,-1.61,.94,4.58,.02,.031,red)
    for f in frames:
        u=ease(f,1,n)
        for i,s in [('A',-1),('B',1)]:
            walk=(gait[i],(s*.83,2.97,0),0,.76) if k=='hall' else None
            talk=i==('A' if k=='office' else 'B') and k in ('office','report','reply','refuse')
            robot(people[i],f,(s*.83,.68,0),-.18*s if not walk else 0,
                  nod=.13*math.sin(pi*u) if talk else 0,walk=walk)
        if k!='hall':
            key(chairback,f,location=(0,.06*u if k=='last' else 0,0))
        if wide:
            shot(cam,f,(0,-8+.35*u,4.89),(0,-.7,1.72),39 if k!='last' else 45)
        elif k=='hall':
            shot(cam,f,(.19,-2.2-u,.61),(0,1.6,1.07),32)
        else:
            shot(cam,f,(0,-1.69,1.97),(.25,.62,1.66),27)
finish(env,people)
