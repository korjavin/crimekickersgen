"""Three steps home. The caretaker points the patrol along the river instead."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *
from s304_merge import metal

t=Take('402',{'kitchen':'ab','walk':'cd','patrol':'e','hide':'f','point':'g'})
b=t.b
A=B=V()
if t.part=='kitchen':
    h,g=t.actors('FG')
    kitchen()
    tin,food=loaded()
    wrap=[mitt(),mitt()]
    pair=[potato(),potato()]
    # Two loose potatoes are taken from the front row. Their mitts slide underneath.
    for o in food[2:4]: o.location.z=-10
    steam=fx.Steam(.087,.26,16,6)
    t.props=[tin,*pair,*wrap]
elif t.part=='walk':
    h,g=t.actors('FG')
    gallery(A)
    home=Stroll(h,A+V((.18,.49,0)),A+V((2.16,.49,0)),1,.84)
    away=Stroll(h,A+V((2.16,.49,0)),A+V((-3.9,.49,0)),121,1.08)
elif t.part in ('patrol','point'):
    h,j,r=t.actors('FJR')
    gallery(B,False)
    projection=things.make('finder',lambda: {'plate':egg((0,0,.32),(.259,.033,.365),'*#ed8d19')})
    t.props=[projection]
else:
    p,w,h,m=t.actors('PWFM')
    gallery(A)
kit.clean_light()
for f in t.frames:
    n,u=b.cut(f)[-1],b.along(f)
    absolute=f+dict(kitchen=0,walk=192,patrol=408,hide=504,point=638)[t.part]
    if n in 'ab':
        t.cut(f,V(),'FG',[tin,*pair,*wrap])
        p0=V((-.24,.06,0))
        tilt=.3
        W=where(p0,tilt)
        pick=ease(f,78,109)
        tuck=ease(absolute,112,150)
        release=ease(absolute,150,180)
        sink=ease(f,65,112)
        at=hold_tray(h,f,p0,tilt,(.5,-.4,1.42),tin,sink)
        steam.at(f,.52-.24*sink,at+V((0,0,.117)))
        h.face.set(f,happy=.75*ease(f,29,60),slosh=.18*math.sin(f*.06))
        targets={}
        for i,k in enumerate(('R','L')):
            # Viewed from the neighbour's side, R is further from camera.
            initial=at+Zt(tilt) @ V((.085+.17*i,-.083,.089))
            end=W @ V((.156-.176*i,-.332,.68))
            pos=initial.lerp(end,tuck)+V((0,-.068*math.sin(pi*tuck),.17*pick*(1-tuck)))
            key(pair[i],f,location=pos)
            glove=pos+V((.03+.03*i,-.047,-.078))
            glove+=V((.14,0,.195))*(1-pick)
            key(wrap[i],f,location=glove,rotation_euler=(.38,.63*(-1)**i,0))
            targets[k]=(glove+V((-.06+.33*release,0,.026)),(-1,.03,-.33),(0,0,1),.43)
        place=V((.48,-.50,0))
        pose(g,f,place,-1.62,at.lerp(p0+V((0,0,1.05)),1-ease(f,11,58)),targets,lean=.23+.22*tuck-.18*release)
        g.face.set(f,shocked=.76*(1-ease(f,22,57)),smile=.83*ease(f,36,60))
        if n=='a': t.shot((.58-.52*u,-3.93+.63*u,1.4),(.032,-.18,1.00),47)
        else: t.shot((-.46+.22*u,-2.14+.26*u,1.16),(-.072,-.272,.77+.045*u),51)
    elif n in 'cd':
        t.cut(f,A,'FG')
        pose(g,f,A+V((-.44,.56,0)),.72,A+V((2,.55,1.2)),
             {'L':(A+V((.08,.46,1.69+.065*math.sin(f*.31))),(0,0,1),(0,-1,0),0)})
        g.face.set(f,smile=1)
        a,root,spot,turn=(home if absolute<313 else away).at(f)
        knock=ease(absolute,253,276)-ease(absolute,279,290)
        back=ease(absolute,286,315)
        turn=pi*.5+pi*.5*(ease(absolute,246,265)-back)-pi*back
        W=where(spot,turn)
        h.face.set(f,blink=ease(absolute,201,216)-ease(absolute,271,283),surprised=ease(absolute,270,279)-ease(absolute,289,303),happy=.72*back,slosh=.24*math.sin(f*.12))
        a['head']=X(.14*knock)
        a['chest']=X(.19*knock)
        wave=ease(absolute,303,324)-ease(absolute,373,408)
        a=motion.touch(h,f,a,root,'L',(.46,-.085,.955+.072*math.sin(f*.23)),wave,(0,0,1),palm=(0,-1,0))
        hands.shape(h,'L',open=wave)
        put(h,f,a,root,spot,turn)
        if n=='c':
            t.shot((1.2+.65*u,-4.95+.48*u,1.68),(1,.49,1.07),43)
        else:
            x=spot.x-A.x
            t.shot((x-2.33,-4.35-.41*u,1.93),(x+.12,.55,1.06),44)
    elif n in 'eg':
        t.cut(f,B,'JRF',[projection])
        rp=B+V((-.90,.33,0))
        rw=where(rp,.59)
        at=B+V((-.07,-.11,1.13))
        show=ease(absolute,412,441) if n=='e' else 1-ease(absolute,681,728)
        a,root=stand(r,f,rw,B+V((.75,.22,1.5)),.07)
        local=rw.inverted() @ at
        a=metal(r,f,a,root,'L',local,(.4,-1,.21),(0,.1,1),-.88,show)
        put(r,f,a,root,rp,.59)
        rtv02.scan(r,f,glow=.96,point=.3,spot=.4*math.sin(.055*f))
        sc=.001+.999*show
        key(projection,f,location=at+V((0,.06,0)),scale=(sc,)*3)
        pose(h,f,at+V((0,0,.03+.026*math.sin(f*.115))),.43*math.sin(f*.073),B+V((1,-3,1)),size=.41*sc)
        j0=B+V((.61,.3,0))
        point=ease(absolute,644,668)
        direction=V((.44+.26*point,-.11,2.01-.55*point))
        aim=at+V((0,0,.29)) if n=='e' else B+V((-.4,-3.5,4.27)).lerp(B+V((6,-2,1.17)),point)
        pose(j,f,j0,-.69+.99*point,aim,{'L':(j0+direction,(point,-.25,1-point),(-1,0,0),.24,ease(absolute,469,501))},lean=.16*(1-point))
        hands.shape(j,'L',point=ease(absolute,469,501))
        j.face.set(f,shocked=.38 if n=='e' else 0,smile=.68*point)
        if n=='e': t.shot((.52,-3.93+.84*u,1.76),(-.1,0,1.4),44)
        elif u<.3: t.shot((.38,-1.12,1.82),(.61,.26,1.52),50)
        else: t.shot((.04,-3.48-.34*u,1.59),(.2,.08,1.42),44)
    else:
        t.cut(f,A,'PMWF')
        for i,(hero,x) in enumerate(((p,-1.14),(w,-.42),(h,.39),(m,1.07))):
            down=ease(absolute,509+4*i,539+4*i)
            pos=A+V((x,-.31+.054*i,0))
            theta=-.22*x
            a,root=stand(hero,f,where(pos,theta),A+V((-.5,-3,-1)),.25*down)
            a,root=motion.mix(hero,(a,root),seated(hero,a,.14 if hero is h else .36),down)
            if hero is m:
                a=reach(m,f,a,root,where(pos,theta),'R',A+V((.64,-.22,.91-.27*down)),ease(absolute,504,522),(-1,0,-.21),(0,0,-1))
                hands.shape(m,'R',hold=.25)
            put(hero,f,a,root,pos,theta)
        h.face.set(f,afraid=.76,happy=0,slosh=.22*math.sin(.17*f))
        t.shot((-.16,-5.17+.54*u,1.35+.32*u),(0,-.3,1.23-.43*ease(absolute,509,546)),47)
t.finish()
