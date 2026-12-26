"""One more batch. End on the four shoulders touching, in the same kitchen."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *
import four_quay as q
import four_chase as chase

t=Take('412',{'quay':'a','oven':'bc','floor':'d'},quay=('quay',))
if t.part=='quay':
    p,h,m,w=t.actors('PFMW')
    q.quay()
    tin=q.tray()
    drawer=chase.drawer()
    strolls=[Stroll(who,(x,y,0),(x+3.46,y-.945,0),start,.72) for who,x,y,start in [(p,-2.16,.65,1),(w,-1.23,.306,7),(m,-.369,-.088,16),(h,.67,-.29,53)]]
elif t.part=='oven':
    h,g=t.actors('FG')
    kitchen()
    empty=tray()
    full,_=loaded()
    gloves=[mitt(),mitt()]
    steam=fx.Steam(.147,.56,22,6)
    box(1.98,.11,1.52,.109,.385,3.04,'#a35433')
    box(2.58,.11,1.52,1.08,.24,3.04,cream)
else:
    p,h,m,w=t.actors('PFMW')
    kitchen(night=True)
    # Snow on the outside of the shut window. Warm reflections on the near pane.
    box(-1.88,1.158,1.647,1.67,.065,1.332,'#8a493b')
    box(-1.88,1.112,1.647,1.58,.034,1.247,'*#242e59')
    for i in range(27):
        egg((-2.632+(i*.2681)%1.48,1.079,1.053+(i*.317)%1.163),(.009,.004,.009),'*#aaddff',0)
    box(-1.88,1.082,1.646,.057,.086,1.247,ivory)
    box(-1.88,1.082,1.705,1.58,.086,.055,ivory)
    box(-1.88,1.041,.992,1.85,.252,.077,cream)
    food=[potato() for _ in range(4)]
    steam=[fx.Steam(.065,.364,14,7+i) for i in range(4)]
    empty=tray()
    empty.location=(.22,-.984,.004)
    glove=mitt()
    glove.location=(-.598,-.914,.087)
    glove.rotation_euler=(pi/2,0,.718)
    for i in range(6):
        egg((.023+i*.087,-1+.109*math.sin(5*i),.029),(.009,.01,.006),'#d58932',0)

kit.clean_light()
for f in t.frames:
    n,u=t.b.cut(f)[-1],t.b.along(f)
    if n=='a':
        t.cut(f,V(),'PFMW')
        upturn=ease(f,10,46)
        for who,walk in zip((p,w,m,h),strolls):
            a,root,pos,turn=walk.at(f)
            target=pos+V((3,-1,1.32))
            if who==h:
                turn=.214+1.093*ease(f,36,55)
                at=where(pos,turn)
                base=V((0,-.418,.018+.653*upturn))
                if f<51:
                    a,root=seated(h,motion.idle(h,f,f/24,.15),.066+.215*upturn)
                    a['spine']=X(.72*(1-upturn))
                traypos=at @ base
                key(tin,f,location=traypos,rotation_euler=(0,.053*math.sin(pi*upturn),turn))
                target=traypos.lerp(pos+V((-2,-1,1.24)),ease(f,25,48))
            elif who==m:
                at=where(pos,turn)
                base=V((0,-.399,.923+.022*math.sin(f*.238)))
                key(drawer,f,location=at @ base,rotation_euler=(0,0,turn))
                target=pos+V((1,-1.78,1.22))
            hands_at={}
            if who in (h,m):
                for s,k in ((1,'L'),(-1,'R')):
                    offset=V((.311*s,-.033,0)) if who==h else V((.341*s,-.054,.098))
                    hands_at[k]=local_hand(at,base+offset,k,.35)
            pose(who,f,pos,turn,target,hands_at,base=(a,root))
        t.shot((.81+2.629*u,-5.22-.61*u,1.284),(-.324+2.108*u,0,1.007),37)
    elif n in 'bc':
        t.cut(f,V(),'FG')
        offer=ease(f,11,45)
        below=ease(f,68,99)
        draw=ease(f,101,135)
        rise=ease(f,118,167)
        aim=V((-.54,.32,1.588)).lerp(V((.381,-.511,.827)),ease(f,19,29)-ease(f,70,94))
        hold_tray(h,f,(.946,-.158,0),-.792,aim,empty,1-offer+.59*draw)
        h.face.set(f,sad=.84*(1-draw),happy=.927*rise,swell=.29*rise)
        tin=V((0,1.093-.622*draw,.346+.69*rise)).lerp(V((-.11,-.059,1.067)),rise)
        key(full,f,location=tin if f>=100 else off,rotation_euler=(0,0,-.31*rise))
        steam.at(f,.819*draw,tin+up*.112)
        at=V((-.49,.452,0))
        turn=1.033+1.423*below-1.727*rise
        goals={}
        for s,k,glove in zip((1,-1),'LR',gloves):
            pt=tin+V((s*.342,-.072-s*.097*rise,.014))
            rest=where(at,turn) @ V((s*.228,-.159,.914))
            dest=rest.lerp(pt,ease(f,85,106))
            goals[k]=(dest,(1,.198,-.16),(-.21,0,1),.31)
            key(glove,f,location=dest,rotation_euler=(0,1.209,turn))
        aim=V((.936,-.354,1.221)).lerp(V((.328,-.414,.587)),ease(f,5,39)-ease(f,50,73))
        aim=aim.lerp(tin,below-rise)
        down=below-rise
        pose(g,f,at,turn,aim,goals,base=seated(g,motion.idle(g,f,f/24,.146),.729-.478*down))
        g.face.set(f,smile=.83*ease(f,42,67))
        if n=='b': t.shot((-.486+.61*u,-3.479+.394*u,1.283),(.265,.101,1.029+.037*u),43)
        else: t.shot((1.14-1.39*u,-1.529-2.003*u,1.148),(.013+.16*u,.489-.576*u,.528+.612*rise),44)
    else:
        t.cut(f,V(),'PFMW')
        relax=ease(f,53,102)
        for i,(who,x,y,turn) in enumerate(((p,-1.096,.113,.434),(m,-.348,.042,.127),(h,.307,.014,-.058),(w,1.129,.149,-.53))):
            seat=.107
            at=V((x,y,0))
            W=where(at,turn)
            y0=-.398 if who==h else -.336
            z=.397+.016*math.sin(f*.084+i*2)
            if who==h: z+=.085-.068*relax
            aim=V((1.52,-2.13,1.687)).lerp(V((.052,-.631,.574)),relax)
            if who==m: aim=V((.37,-.21,.956))
            base=sitting(who,f,seat)
            tilt=0
            if who==h:
                base[0]['spine']=Yt(-.137*relax)
                tilt=-.276*relax
                who.face.set(f,happy=.826*relax,sad=.397*(1-relax),swell=.09*math.sin(.088*f))
            else:
                who.face.set(f,smile=.47+.392*relax)
                if who==m: tilt=.17*ease(f,83,120)
            pt=V((0,y0,z))
            goals={k:local_hand(W,pt+V((s*.068,-.024,-.032)),k,.33) for k,s in [('L',1),('R',-1)]}
            pose(who,f,at,turn,aim,goals,base=base,tilt=tilt)
            key(food[i],f,location=W @ pt,rotation_euler=(.39,.18,i*.55))
            steam[i].at(f,.426,W @ pt+up*.035)
        t.shot((.523-.89*u,-4.891-.56*u,1.217-.296*u),(-.041,.127,.657),48)
t.finish()
