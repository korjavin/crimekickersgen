"""Encore. Door, hat, missing watch and the lunch fund. Render 508a through 509e separately."""
import sys
import math
from math import sin, cos, pi
from pathlib import Path
film=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(film),str(film/'scenes'),str(film/'board')]
from five_common import begin,speak
from five_audience import audience,parent,rear,orb
from five_magic import pinch, hanging_key, magician, chest, hat, envelope, GOLD, BLACK
from four_kitchen import box, egg, group, shot, pose, key, ease, motion, kit, V, render, Stroll, put, mat, fan_at, moods
from heroes import lunchlady, primm, daughter, windman
from five_car import waiting_car
import fx
from s07_people import tips

if sys.argv[sys.argv.index('--')+2]=='half':
    i=sys.argv.index('--')+2
    sys.argv[i:i+2]=sys.argv[i:i+2][::-1]
out,name,stop,frames,want,cam=begin(sys.argv)


def prop(o,f,p,angles=(0,0,0)):
    key(o,f,location=p,rotation_euler=angles)


def grip(p,way=(0,-1,0),palm=(0,0,1),curl=.45,t=1):
    return p,way,palm,curl,t


def room(opened=False):
    for i in range(-4,19):
        box(0,.35*i,-.041,8,.35,.08,('#b36b41','#ba754d')[i%2],.001)
    for s in (-1,1):
        box(s*3.22,2.4,1.9,.12,8,3.8,'#edc586',0)
        box(s*3.14,2.4,.51,.04,8,1.02,'#234463',0)
    return rear(opened)


def ready(h,offset=0):
    for a in (21,81,132): motion.blink(h.face,a+offset)
    return h


if name in ('509c','509d'):
    room()
    if name=='509c':
        audience(skip={(0,1),(0,2)},reverse=True)
    for ax in (1.05,1.71):
        egg((ax,.19,.68),(.29,.089,.42),'#971f3c')
    dad=parent(0,at=(1.05,0,0),turn=-.22)
    mum=parent(1,at=(1.71,0,0),turn=-.26)
    tan=orb(dad.root,(0,0,0),(.038,.037,.026),'#ffe3ad')
    for f in frames:
        last=name=='509d'
        concern=1 if last else ease(f,17,38)
        realise=ease(f,2,43) if last else 0
        clap=.032+.108*abs(cos(f*.215)) if not last else .094
        key(dad.head,f,rotation_euler=(.5*realise-.05,-.03,-.20+.12*realise))
        key(mum.head,f,rotation_euler=(.15*concern,.04,-.24-.49*concern))
        key(dad.mouth,f,scale=(.035-.016*realise,.007,.024-.013*realise))
        key(mum.mouth,f,scale=(.025,.007,.018-.012*concern))
        for s in (-1,1):
            e=V((s*.213,-.123,.762))
            w=V((s*clap,-.325,.904))
            t=V((s*(clap-.01),-.374,1.05))
            if last:
                w=w.lerp(V((.014,-.33,1.00) if s==-1 else (-.107,-.362,.965)),realise)
                t=t.lerp(V((.146,-.346,1.09) if s==-1 else (-.077,-.288,.88)),realise)
            dad.arm(f,s,e,w,t)
            if s==-1:
                key(tan,f,location=w.lerp(e,.123),rotation_euler=(w-e).to_track_quat('Z','Y').to_euler())
            k=concern if s==-1 else 0
            mum.arm(f,s,(s*.221,-.13,.731),V((s*.119,-.24,.63)).lerp(V((-.334,-.323,.98)),k),V((s*.03,-.306,.607)).lerp(V((-.441,-.416,1.026)),k))
        if last:
            shot(cam,f,(.64,-1.28+.18*realise,1.31),( .942,-.313,.963),73)
        else:
            shot(cam,f,(.47,-2.14+.15*concern,1.18),(1.32,-.048,1.016),56)

def hold_hat(m,f,pos,turn,h,at,aim,lean=0,base=None):
    axis=V((cos(turn),sin(turn),0))
    targets={k:grip(V(at)+s*.125*axis,(-s*cos(turn),-s*sin(turn),0),(0,0,1),.57)
             for s,k in ((1,'L'),(-1,'R'))}
    M,W=pose(m,f,pos,turn,aim,targets,lean=lean,base=base)
    center=tips(m,W,M,'L').lerp(tips(m,W,M,'R'),.5)
    prop(h,f,center,(pi,0,turn))
    return center


def follow(h,f,spot,yaw,z):
    return V(spot)+V((.47*sin(yaw),-.47*cos(yaw),z))


if name=='508a':
    from s09_common import RUN
    room(True)
    box(0,11,-.06,50,12,.10,'#e1e9fa',0)
    box(0,15,2,50,.12,7,'#5e7497',0)
    for i in range(-9,10):
        box(i*1.3,14.9,1.7,.76,.14,1.53,'*#fbd298',0)
    waiting_car()
    w=ready(windman.build())
    spin=windman.hold(w)
    m=ready(magician())
    speak(m,name)
    cook=ready(lunchlady.build(),6)
    h=hat()
    cart=chest()
    cart.location=(-1.5,4.96,0)
    audience(skip={(r,s) for r in range(2) for s in (-3,-2,-1,1,2,3)},reverse=True)
    coin=hanging_key()
    circle=egg((0,0,0),(.68,.57,.002),'*#ffe998',0)
    # A step towards the house for his bow, then a dash with both hands on the prize.
    bow=Stroll(m,(0,5.08,0),(0,4.24,0),6,speed=.95)
    bolt=Stroll(m,(0,4.24,0),(.36,6.20,0),50,speed=.46,move=RUN,t0=.3,stop=False)
    for f in frames:
        p=ease(f,29,53)
        q=ease(f,19,30)-ease(f,30,44)
        a,r,pos,_=bow.at(f) if f<44 else bolt.at(f)
        fan_at(w,spin,f,(.47,8.48,0),-.20,(pos.x,pos.y,1.34),0,0)
        turn=.26+(bolt.turn-.26)*p
        if q:
            a['spine']=(0,-.28*q,1)
            a['chest']=(0,-.42*q,1)
        at=follow(m,f,pos,turn,1.22+r.z-.09*q-.07*p)
        prop(circle,f,(-2.2*(1-ease(f,1,16)),pos.y,.006))
        m.face.set(f,scared=ease(f,23,37))
        hold_hat(m,f,pos,turn,h,at,(2.3*sin(p*pi),-2+10*p,1.5),base=(a,r))
        cm,cw=pose(cook,f,(-1.3,5.53,0),.7,at,{'L':pinch((-.82,5.32,1.23),(1,-.38,.16))})
        prop(coin,f,tips(cook,cw,cm,'L'))
        if f<35:
            shot(cam,f,(.22,1.28,1.81),(-.21,pos.y,1.26),40)
        else:
            shot(cam,f,(2.84,4.99,1.10),(.1,4.91+.48*ease(f,46,72),1.06),24)
    from scene import jumps
    jumps(cam,cam.data)

if name=='508b':
    doors=rear(True)
    box(0,8,-.055,24,16,.10,'#c7e0f9',0)
    box(0,13,2,24,.15,5,'#476693',0)
    for i in range(-9,10):
        box(i*1.3,12.88,1.9,.72,.07,1.43,'*#ffe6ad',0)
    waiting_car()
    w=ready(windman.build())
    spin=windman.hold(w)
    wind=fx.Wind(fx.storm((-.3,7.88,1.49),(0,6.52,1.25),1.08,14),speed=1.5)
    for f in frames:
        gale=ease(f,10,26)-ease(f,54,71)
        fan_at(w,spin,f,(0,8.48,0),0,(0,6.2,1.34),gale,.25*f+.012*f*f)
        wind.at(f,gale)
        for side,door in zip((-1,1),doors):
            key(door,f,rotation_euler=(0,0,-side*1.41*(1-.45*ease(f,33,72))))
        shot(cam,f,(-2.72,7.36,1.52),(0,8.08,1.27),35)

if name=='508b2':
    doors=rear(True)
    box(0,9,1,7,.1,6,'*#b4d9ec',0)
    m=ready(magician(),5)
    h=hat()
    for f in frames:
        slam=ease(f,2,18)
        shock=ease(f,14,21)
        turn=pi-.24
        pos=V((.30,5.70+.14*slam-.23*shock,0))
        m.face.set(f,scared=shock,shout=.9*shock)
        hold_hat(m,f,pos,turn,h,follow(m,f,pos,turn,.99),(0,8,1.72),.24-.21*shock)
        for s,door in zip((-1,1),doors):
            key(door,f,rotation_euler=(0,0,-s*.7755*(1-slam)))
        shot(cam,f,(1.83,5.58,1.82),(.31,5.93,1.76),62)

if name=='508c':
    room()
    people=audience(reverse=True)
    m=ready(magician())
    h=hat()
    p=ready(primm.build(),9)
    walk=Stroll(p,(0,.24,0),(-.41,5.22,0),1,speed=1.13)
    for f in frames:
        a,r,spot,turn=walk.at(f)
        put(p,f,a,r,spot,turn)
        t=ease(f,9,38)
        m.face.set(f,scared=.8)
        target=V((.77,5.17+.59*t,1.03))
        M,W=pose(m,f,(.43,5.58,0),-.4,spot+V((0,0,1.52)),{'L':grip(target+V((-.11,0,0)),(1,0,0))})
        prop(h,f,tips(m,W,M,'L')+V((.119,0,0)),(pi,0,0))
        shot(cam,f,(-.10,spot.y-1.42,1.67),(.03,5.54,1.34),35)


if name in ('508d','508e','509a','509b'):
    room()
    m=ready(magician())
    h=hat(lined=False)
    at=V((.098,5.04,1.195))
    p=ready(primm.build(),9) if name!='509b' else None
    if p: moods(p.face,3)
    if name in ('508d','508e'):
        env=envelope()
        phase=fx.Phase(p,wall=((0,5.04,1.11),(0,0,-1)),fade=.13) if name=='508d' else None
        lining=egg((0,0,0),(.098,.097,.022),'#a5213f',.001)
        for f in frames:
            first=name=='508d'
            reach=ease(f,12,49) if first else 1
            pull=ease(f,2,63) if not first else 0
            rise=ease(f,46,87) if not first else 0
            at=hold_hat(m,f,(.43,5.45,0),-.59,h,(.098,5.04,1.195),(0,5.05,1.15),.13)
            m.face.set(f,scared=.81)
            prop(lining,f,at+V((0,0,-.139+.178*pull)))
            center=at+V((-.134*rise,-.04*rise,-.160+.403*pull))
            turn_over=ease(f,30,58) if not first else 0
            hand=center+V((-.05-.12*(1-reach),-.015,-.26*(1-reach)))
            target=grip(hand+V((0,0,.065*turn_over)),(.45,0,1-.94*pull),(0,1-turn_over,-turn_over),.38+.19*turn_over)
            pm,pw=pose(p,f,(-.415,5.41,0),.12,at,{'L':target},lean=.235*(1-rise))
            edge=tips(p,pw,pm,'L')+V((.053,-.013,-.035))
            prop(env,f,center.lerp(edge,turn_over),(pi*.5*(1-pull),0,0))
            if first:
                phase.at(f,.69*(ease(f,5,21)-ease(f,60,91)),tips=.9*reach,near=.8*reach)
                shot(cam,f,(.085,4.14-.13*(1-reach),.83+.24*reach),(.078,5.04,1.11),61)
            else:
                shot(cam,f,(.008,4.09-1.42*pull,1.56),(.041-.12*rise,5.04,1.175+.24*pull),56)
    if name=='509a':
        d=ready(daughter.build(),6)
        retrieve=Stroll(d,(-.08,3.54,0),(.041,4.84,0),5,speed=.98)
        env=envelope()
        speak(m,name)
        chain=[egg((0,0,0),(.008,.009,.011),GOLD,0) for i in range(10)]
        for f in frames:
            show=ease(f,10,31)
            bow=ease(f,42,61)-ease(f,71,91)
            hand=V((.79,5.09,1.16-.17*bow))
            M,W=pose(m,f,(.39,5.48,0),-.25,(0,2.1,1.03),{
                'R':grip((-.178,5.26,1.176-.16*bow),(-1,0,.09),(0,0,1),.59,show),
                'L':grip(hand+V((-.10,0,0)),(1,0,.18))},lean=.38*bow)
            hand=tips(m,W,M,'L')+V((.158,0,.012))
            prop(h,f,hand,(pi*(1-show),0,0))
            for i,link in enumerate(chain):
                prop(link,f,hand+V((.05+.021*sin(.22*f)*i/10,-.06,-.017*i*show)))
            # Start on the same hand as the extraction. Bring the other
            # glove to the opposite corner before moving the envelope left.
            switch=ease(f,17,35)
            q=V((-.15-.19*ease(f,1,14)-.32*switch,4.99,1.43-.13*switch-.185*bow))
            pm,pw=pose(p,f,(-.365,5.48,0),.08,(.39,5.48,1.63),{
                'R':pinch(q+V((-.052,0,.03)),(.26,-1,.12),weight=ease(f,1,13)),
                'L':pinch(q+V((.052,0,.03)),(-.26,-1,.12),weight=1-switch)},lean=.22*bow)
            give=tips(p,pw,pm,'L')+V((-.05,-.017,-.034))
            take=tips(p,pw,pm,'R')+V((.05,-.017,-.034))
            prop(env,f,give.lerp(take,ease(f,13,17)))
            a,r,spot,turn=retrieve.at(f)
            put(d,f,a,r,spot,turn)
            shot(cam,f,(.48,1.95,1.48),(.123,5.31,1.30),48)
    if name=='509b':
        d=ready(daughter.build())
        links=[egg((0,0,0),(.009,.009,.012),GOLD,0) for i in range(15)]
        watch=group('gold watch',lambda: (
            egg((0,0,0),(.048,.014,.048),GOLD),
            egg((0,-.011,0),(.038,.007,.038),'*#fff4cd',0),
            box(0,-.02,.011,.003,.003,.026,BLACK,0),
            box(.009,-.02,0,.02,.003,.003,BLACK,0),
            [box(0,0,k*(.05+.008*j),.037,.011,.011,GOLD,.0007) for k in (-1,1) for j in range(5)]))
        wallets=[group('wallet',lambda: (
            box(0,0,0,.135,.036,.091,tint,.002),
            box(.043,-.021,0,.042,.016,.034,'#bd8051',0))) for tint in ('#632438','#68412c')]
        for f in frames:
            reach=ease(f,2,24)
            tug=ease(f,25,42)
            at=V((.74-.09*tug,5.04,1.185-.11*tug))
            M,W=pose(m,f,(.39,5.48,0),.11,at,{'L':grip(at+V((-.102,0,0)),(1,0,0))},lean=.23*tug)
            at=tips(m,W,M,'L')+V((.158,0,.012))
            # Stack flat inside the 100 mm bore. Let each item clear the
            # lip along the local axis before it starts spinning sideways.
            tilt=.12*tug
            axis=V((sin(tilt),0,cos(tilt)))
            prop(h,f,at,(0,tilt,0))
            end=at+V((.035-.153*tug,-.05,-.155-.081*tug))
            dm,dw=pose(d,f,(.383,4.834,0),1.37,at,{'L':grip(end,(1,0,0),(0,0,1),.48,reach)},lean=.16*reach)
            contact=ease(f,14,23)-ease(f,30,38)
            palm=tips(d,dw,dm,'L')
            palm.z=min(palm.z,at.z-.075)
            end=end.lerp(palm,contact)
            for i,o in enumerate(links):
                prop(o,f,(at+V((.035,-.05,0))).lerp(end,(i+1)/15))
            for i,o in enumerate([watch]+wallets):
                time=max(0,(f-27-4*i)/24)
                depth=(.042,.108,.174)[i]-4.9*time*time
                spin=min(1,max(0,(-depth-.105)/.55))
                floor=(.018,.021,.021)[i]
                pos=at+axis*max(depth,(floor-at.z)/axis.z)
                pos.x+=(-.092,.133,.336)[i]*spin
                pos.y-=.088*i*spin
                pitch=-pi*.5+sin(pi*spin)*(1.2,-1.3,1.8)[i]
                prop(o,f,pos,(pitch,tilt*(1-spin),spin*(.38,-.58,.2)[i]))
            follow_drop=ease(f,31,50)
            shot(cam,f,(.45,3.54+.29*follow_drop,1.23-.44*follow_drop),
                 (.74+.028*follow_drop,5.04-.077*follow_drop,1.214-.158*tug-1.024*follow_drop),44+6*follow_drop)


if name in ('509f','509e'):
    room()
    cook=ready(lunchlady.build())
    trunk=chest(opened=True)
    trunk.location=(-1.5,4.96,0)
    lid=next(x for x in trunk.children if x.name.startswith('chest lid'))
    coin=group('brass key',lambda:(
        box(0,-.055,0,.014,.115,.014,GOLD,.001),
        egg((0,-.119,0),(.04,.009,.038),GOLD,.001),
        egg((0,-.127,0),(.018,.004,.018),BLACK,0)))
    if name=='509f':
        for f in frames:
            twist=ease(f,8,26)
            rise=ease(f,31,67)
            prop(coin,f,(-1.5,4.699,.645),(0,1.57*sin(pi*twist),0))
            key(lid,f,rotation_euler=(-1.73*rise,0,0))
            palm=(-1.50,4.583,.625)
            handle=V((-1.5,5.2,.723))+V((0,-.49*cos(1.73*rise),.49*sin(1.73*rise)))
            cm,cw=pose(cook,f,(-1.966,4.59,0),1.81,(-1.5,4.96,.6),{
                'R':pinch(palm,(.85,.35,-.2),.7,1-rise),
                'L':grip(handle,(1,0,0),(0,0,1),.56,ease(f,12,27))},lean=.79-.46*rise)
            # Follow the top of the bow in the macro, then withdraw before
            # the camera widens to show the lid opening.
            offset=V((0,0,0))
            if f<31:
                offset=V((-1.521+.032*sin(pi*twist),4.576,.694-.021*sin(pi*twist)))-tips(cook,cw,cm,'R')
            key(cook.rig,f,location=V((-1.966,4.59,0))+offset*(1-ease(f,26,31)))
            shot(cam,f,(-1.20+.13*rise,3.98,1.03+1.23*rise),(-1.5,4.716+.239*rise,.644),58-5*rise)
    else:
        p=ready(primm.build(),9)
        env=envelope()
        m=ready(magician())
        adults=[parent(i+4,standing=True,at=(.715+i*.83,5.11,0),turn=2.53+i*1.12) for i in range(2)]
        h=hat()
        for f in frames:
            move=ease(f,7,43)
            release=ease(f,48,69)
            drop=ease(f,68,103)
            fall=min(1,max(0,(f-94)/9))**2
            at=V((-1.22-.433*move+.047*drop,4.897,1.31-.171*move-.257*drop-.592*fall))
            prop(coin,f,(-1.5,4.699,.645))
            pm,pw=pose(p,f,(-.976,5.025,0),-1.11,at,{'R':pinch(at+V((.012,0,.061*move)),(-1,0,0),.55,1-release)},lean=.34*move*(1-release))
            cm,cw=pose(cook,f,(-2.213,4.87,0),1.368,at,{'L':pinch(at+V((-.024,0,.58*fall)),(1,0,0),.55,move)},lean=.135*move+.095*drop)
            give=tips(p,pw,pm,'R')+V((-.057,-.018,-.033))
            take=tips(cook,cw,cm,'L')+V((.056,-.014,-.033))
            held=give.lerp(take,ease(f,43,47))
            prop(env,f,held.lerp(at,fall),(-pi*.5*drop,0,.05))
            hpos=V((1.13,5.14,1.14))
            m.face.set(f,scared=.8)
            hold_hat(m,f,(1.13,5.6,0),0,h,hpos,(.715,5.11,1.56),.08)
            for i,person in enumerate(adults):
                sign=1 if i else -1
                person.arm(f,sign,(sign*.24,-.14,1.13),(sign*.22,-.38,1.29),(sign*.18,-.52,1.3+.04*sin(.121*f)))
                key(person.head,f,rotation_euler=(.06*sin(f*.27),.02,.08))
            pan=ease(f,4,43)
            shot(cam,f,(-.68-.91*pan,1.64+.91*release,1.73+.39*release),(-.27-1.41*pan,5.13,1.11-.20*release),38+11*release)

if name in ('508c','509a','509e'):
    if len(frames)==frames[-1]-frames[0]+1:
        primm.coat(p,frames[0],frames[-1])
    else:
        for i in frames: primm.coat(p,i,i)
kit.clean_light()
render(out,stop,[],want)
