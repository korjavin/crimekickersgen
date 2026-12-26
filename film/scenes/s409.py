"""Small change. The last volunteer is heavier than he looks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *
import four_quay as q
from heroes import lunchlady
from s308_soup import squat
from s304_merge import cargo, metal

t=Take('409',{'throw':'a','aim':'bcd','volley':'e','theft':'f','mitt':'ghij'},quay=('aim','theft'))
if t.part in ('aim','theft'):
    q.quay()
    r,=t.actors('R')
    rtv02.crisp(r)
    board=q.sign()
    if t.part=='aim':
        food=[q.potato() for i in range(3)]
        puff=fx.Burst((.83,-.63,.023),'snow',(0,-.4,1),size=.025,speed=1.35)
        crater=egg((.83,-.63,.001),(.171,.121,.011),'#b2a7b9',0)
    else:
        food=[q.potato() for i in range(7)]
        seats=[V((2+.228*(i%3-1),-.119+.208*(i//3),.182)) for i in range(6)]+[V((1.91,-.017,.312))]
else:
    kitchen()
    sill()
    spoon=lunchlady.ladle()
    if t.part=='mitt':
        h,m=t.actors('FM')
        tin=tray()
        tin.location=(-.273,-.754,.552)
        for i in range(9):
            egg((-.57+i*.073,-.764+.116*math.sin(5*i),.578),(.009,.013,.008),'#d58932',0)
        glove=mitt()
    else:
        first=t.part=='throw'
        if first: p,w,h=t.actors('PWF')
        else: w,h,m=t.actors('WFM')
        spin=windman.hold(w)
        tin,food=loaded(8 if first else 3)
        tin.location=(.065,-.76,.553)
        gust=fx.Wind(fx.stream([(-1.23,-.52,1.56),(-.39,-.605,1.101),(.46,-.89,1.25),(2.44,-2.66,1.65)],spread=.105),.012,1.07)

kit.clean_light()
for f in t.frames:
    n,u=t.b.cut(f)[-1],t.b.along(f)
    if n in 'ae':
        t.cut(f,V(),'PWF' if first else 'WFM')
        tick=f-41 if first else f-15
        cycle=tick if first else min(48,tick%38) if 0<=tick<114 else tick if tick<0 else 48
        power=ease(cycle,6,16)-ease(cycle,20,33)
        scoop=ease(cycle,0,14)-ease(cycle,20,34)
        at=V((.28,-.716,.613)).lerp(V((.308,-.747,1.114)),scoop)
        aim=V((2.61,-4.31,-.34))
        fan_at(w,spin,f,(-.88,-.012,0),.48,aim,power,.076*f+sum(11*ease(tick,i*38+5,i*38+18) for i in range(1 if first else 3)))
        gust.at(f,power)
        M,W=pose(h,f,(.005,-.186,0),.127,aim,{'L':((.317,-.474,.682+.215*scoop),(.11,-1,.37),(0,0,1),1)},lean=.142-.212*scoop)
        ladle(spoon,h,M,W,f,at)
        h.face.set(f,angry=.49,swell=.29*scoop)
        for i,o in enumerate(reversed(food)):
            if first and i: break
            c=tick-i*38
            pos=V(((1.5-i)*.17,.083 if first else -.08,.088)) if first else V(((.5-i)*.17,-.083,.088))
            pos=pos.lerp(at-V(tin.location)+up*.021,ease(c,-8,0))
            if c>=14:
                d=(c-14)/15
                pos=V((.308,-.747,1.135))-V(tin.location)+V((1.973*d,-1.509*d,.902*d-.38*d*d))
            key(o,f,location=pos if c<37 else off,rotation_euler=(0,max(c-14,0)*.33,.23*i))
        if first:
            pose(p,f,(.985,-.091,0),.19,aim,{'R':((.872,-.79,1.208),(.21,-1,-.28),(0,0,1),.43)},lean=.28+.114*u)
            hands.shape(p,'R',point=1)
            t.shot((-1.805+.97*u,-4.52,1.791),(.013+.39*u,-.418,1.255),42)
        else:
            stamp=abs(math.sin(.218*f))
            pose(m,f,(.618,-.802,.552+.086*stamp),.625,aim,size=.131,tilt=.17*math.sin(.218*f))
            t.shot((.907,-2.871+.362*u,1.052),(.212,-.679,.926-.099*u),45)
    elif n in 'bcd':
        t.cut(f,V(),'R' if n!='d' else '')
        board.at(f)
        if n!='d':
            put(r,f,dict(r.hang),V(),(-1,0,0),-1.24)
            rtv02.scan(r,f,spot=.19*math.sin(f*.046),glow=1)
        short=min(0,(f-23)/24)
        long=(f-48)/24
        hit=min(0,(f-138)/17)
        key(food[0],f,location=(.83+2.81*short,-.63+2*short,.067-2*short+.092*math.sin(pi*ease(f,23,31))),rotation_euler=(0,8*short,0))
        key(food[1],f,location=(.13+1.89*long,-1.773+3.097*long,2.447+2.961*long-2.27*long**2) if 0<long<2 else off,rotation_euler=(0,7*long,0))
        key(food[2],f,location=(2+1.17*hit,-.031+.74*hit,.18-1.57*hit+.079*math.sin(pi*ease(f,138,149))),rotation_euler=(0,7*hit,0))
        key(crater,f,hide_render=f<23)
        puff.at(f,(f-23)/24,t.cam,(.83,-.63,.023))
        if n=='b': t.shot((-.98,-4.48+.85*u,3.994-u),(.94,-.165,.767-.39*u),38)
        elif n=='c': t.shot((-.811+u,-5.238,1.472),(.99+1.79*u,.466,1.724+1.03*math.sin(pi*u)),33)
        else: t.shot((1.69+.55*u,-1.951+.677*u,.581),(2,0,.219),46)
    elif n=='f':
        t.cut(f,V(),'R')
        beat=(f-7)/22
        push=(1-ease(f,8,90))*.59
        board.at(f,0,push)
        bend=.5+.5*math.cos(beat*2*pi)
        yaw=1.23
        pos=V((.937,-.204,0))
        W=where(pos,yaw)
        a,root=squat(r,f,.36+.185*bend,.102,.127+.17*bend)
        a=cargo(r,f,a,root,'R',V((0,-.565,1.027))+root)
        target=V()
        for j,i in enumerate((6,0,3,1,4,2,5)):
            pad=seats[i]-up*.08*push
            take=ease(beat-j,0,.508)
            dest=W @ (root+V((-.192+.186*(j%3),-.597,1.203+.147*(j//3))))
            pt=pad.lerp(dest,take)+up*.18*math.sin(take*pi)
            if j==min(6,max(0,int(beat+.5))): target=pt
            key(food[i],f,location=pt,rotation_euler=(take*1.36,j*.219,0))
        a=metal(r,f,a,root,'L',W.inverted() @ target+up*.092,(0,-1,-.351),(0,.22,-1),.12)
        put(r,f,a,root,pos,yaw)
        rtv02.scan(r,f,glow=1,spot=.62*math.sin(.23*f))
        t.shot((2.678-.946*u,-3.369+.404*u,1.853-.56*u),(1.519,0,.827-.324*u),44)
    else:
        t.cut(f,V(),'FM')
        step=ease(f,17,46)
        lift=ease(f,50,91)
        notice=ease(f,48,74)
        beret=ease(f,91,117)-ease(f,136,155)
        down=ease(f,149,186)
        fold=ease(f,182,214)
        heart=ease(f,222,266)
        tip=ease(f,272,312)
        bowl=V((.255,-.714,.656+.401*lift-.401*down))
        boy=V((.55,-.757,.552)).lerp(bowl-up*.053,step)+up*.124*math.sin(step*pi)
        boy=boy.lerp(V((.49,-.715,.551)),ease(f,164,188))
        boy=boy.lerp(V((-.125,-.50,.646)),heart)+up*.125*math.sin(pi*heart)
        coat=boy+V((.262*(1-fold),-.022,.049))
        key(glove,f,location=coat if f>=169 else off,rotation_euler=(0,.88*(1-fold),0))
        at=V((-.145+.145*heart,-.18,0))
        sight=V((1.67,-4,-1)).lerp(boy+up*.173,notice)
        arm=V((.143,-.488,.682+.228*lift-.235*down)).lerp(coat+V((.094,-.054,-.02)),ease(f,178,204))
        palm=coat+V((-.033,-.092,-.041))
        M,W=pose(h,f,at,.122,sight,{'L':(arm,(.4,-1,.09),(-1,.03,.35),1-.76*fold),
          'R':(palm,(1,-.119,.041),(0,1,0),.24,ease(f,228,274))},lean=.055+.116*down-.118*heart,tilt=-.092*notice+.218*tip)
        h.face.set(f,sad=.84*notice-.72*tip,happy=.58*tip,swell=.18*math.sin(f*.072))
        if f<=179: ladle(spoon,h,M,W,f,bowl)
        else:
            key(spoon,f,location=(-.33,-.727,.589),rotation_euler=(-pi/2,0,-pi/2),scale=(1.34,)*3)
        turn=-1.24+.986*heart
        aims={}
        for k,s in [('L',1),('R',-1)]:
            W=where(boy,turn,.131)
            aims[k]=(W @ V((s*.139,-.04,1.782)),(0,0,1),(-s,0,0),.71,beret)
        pose(m,f,boy,turn,at+V((.012,-.048,1.139)),aims,size=.131-.013*heart,lean=.133*beret)
        m.face.set(f,sad=.46*fold,smile=.71*beret)
        if n=='g': t.shot((.578,-2.295+.299*u,.92),(.192,-.664,.766+.321*lift),48)
        elif n=='h': t.shot((.511-.539*u,-2.071+.18*u,1.28),(.064,-.467,1.117-.232*down),55)
        elif n=='i': t.shot((.657,-1.703,.913),boy+up*.127,45)
        else: t.shot((-.211,-1.751-.411*u,1.082),(-.068,-.427,.891+.064*u),52)
t.finish()
