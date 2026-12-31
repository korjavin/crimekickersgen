"""The visitor, the two promises and the torn moon. CK_SCOUT=1."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *
from scout_props import lap, paper_sky, disk, sticker, forehead, count_robot
from s09_common import show,brace

env=begin()
out,k,n,frames,want,cam=env
people={}
R0=(0,.55,0)
P0=(1.38,.118,0)
W0=(-1.29,-.16,0)
W1=(-.83,-.64,0)
P1=(.83,-.64,0)
W2=(-.62,-.75,0)
P2=(.62,-.75,0)
MID=(0,-1.04,1.19)
HOME=(0,-.076,1.30)
COUNT=(-.42,-.01,2.1)

def take(ids):
    people.update(cast(k,ids))
    return [people[i] for i in ids]

def beat():
    global f,u
    for f in frames:
        u=ease(f,1,n)
        yield f

def view(eye,focus,lens=45,travel=.16):
    shot(cam,f,(eye[0]+.06*(u-.5),eye[1]+u*travel,eye[2]),focus,lens)

def stage(hole=False):
    floor()
    paper_sky(hole)
    if not hole:
        sticker().location=(.89,1.545,2.1)
    chair(1.38,.35)

def prop(m,p):
    key(m,f,location=p)

def sign(h,side,count):
    hands.shape(h,side,point=1)
    if count==2:
        for i,q in enumerate(hands._turns(h.grids[side],1,(-2,3,2,-12))):
            h.bend[f'middle{i}.{side}']=q

def digit(h,side,count):
    # Re-key the small joints after IK has selected a palm orientation.
    sign(h,side,count)
    for bone in ('index','middle','ring','pinky','thumb'):
        for i in range(3):
            name=f'{bone}{i}.{side}'
            a=h.rig.pose.bones[name]
            R=h.rest[name].to_3x3()
            a.rotation_quaternion=(R.inverted()@h.bend[name].to_matrix()@R).to_quaternion()
            a.keyframe_insert('rotation_quaternion',frame=f)

def pho_point(h,spot,q,up):
    # The helmet is wider than his shoulders. Keep the elbow and index
    # outside the silhouette in both the accusation and the offer.
    a,b=stand(h,f,where(spot,0),V(spot)+V((1,-1.7,1.56)))
    raised=dict(a)
    raised['arm.L']=(.94,-.32,-.06)
    raised['fore.L']=(.33,-.19,.95) if up else (.72,-.34,.62)
    raised['hand.L']=(.09,-.09,1) if up else (.91,-.06,.59)
    raised=motion.wrist(h,raised,'L',V(raised['hand.L']).normalized(),V((0,-1,0)))
    hands.shape(h,'L',point=q)
    a,b=motion.mix(h,(a,b),(raised,b),q)
    put(h,f,a,b,spot,0)

def student(p,aim,arms=None,lean=0,tilt=0):
    a,r=seated(p,lap(motion.idle(p,f,f/24)),.52)
    a['chest']=X(lean)
    return pose(p,f,P0,0,aim,arms,tilt=tilt,base=(a,r))

def edge(m,sd,amount=1,height=0):
    return (V(m)+V((sd*.19,-.026,height)),(-sd,-.15,.06),(0,1,0),.19,amount)

def pull_edge(m,sd,amount=1):
    return (V(m)+V((sd*.159,-.048,0)),(-sd,-.53,.04),(0,1,0),.34,amount)

def wind_grip(h,at,focus,center,lean,tilt=0):
    # Keep his boxy shoulder open while he looks across at Primm. A forward
    # elbow pole would hide the hand on the back of the cardboard.
    turn=.12
    world=where(at,turn)
    a,b=stand(h,f,world,focus,lean)
    a['chest']=X(lean)
    a['spine']=X(.75*lean)
    a['head']=a['head']@Yt(tilt)
    a=reach(h,f,a,b,world,'L',V(center)+V((-.236,-.108,0)),
            1,(1,.03,.05),(0,1,0),pole=(-1,-.35,-.3))
    hands.shape(h,'L',hold=.32,open=.68)
    put(h,f,a,b,at,turn)

def metal(m,amount=1):
    return {side:(V(m)+V((s*.19,-.038,0)),(-s,-.29,.19),amount) for side,s in [('R',-1),('L',1)]}

def labelled(h,arms=None,head=0,nod=0):
    b,w=robot(h,f,R0,head=head,nod=nod,arms=arms)
    loc,angles=forehead(b,w)
    key(star,f,location=loc,rotation_euler=angles)

def wings():
    floor()
    wall()
    doors()

if k=='returns':
    wings()
    h,=take('F')
    box(.57,1.53,1.33,1.09,.08,2.66,'#613038')
    box(.15,1.43,1.26,.064,.14,.26,'#fed35e')
    for f in beat():
        t=ease(f,4,43)
        human(h,f,(.19-.62*t,2.04,0),.1,(-.7+1.6*u,-2,2),tilt=-.25*t)
        view((-.32,-.86,1.27),(-.19,1.99,1.1),54,.38)
elif k=='accuse':
    stage()
    h,w=take('FW')
    for f in beat():
        point=ease(f,2,14)-ease(f,58,75)
        pho_point(h,(-2.2,-.46,0),point,False)
        human(w,f,W0,-.26+.84*ease(f,39,71),along((-2.2,-.48,1.19),(0,.55,2),ease(f,31,58)))
        view((-1.56,-4.38,1.25),(-1.78,-.36,1.14),52)
elif k=='fan':
    stage()
    w,r,p,pho=take('WRPF')
    back=Stroll(pho,(-2.2,-.46,0),(-2.15,.61,0),14,.88)
    spin=windman.hold(w)
    for f in beat():
        up=ease(f,2,21)-ease(f,99,141)
        a,b,at,turn=back.at(f)
        turn=turn*(ease(f,3,18)-ease(f,back.b-2,back.b+16))
        pose(pho,f,at,turn,(0,.55,2),base=(a,b))
        a,b=stand(w,f,where(W0,.54),(0,.55,1.9),.09*up)
        put(w,f,windman.carry(w,a,.28+.72*up),b,W0,.54)
        key(spin,f,rotation_euler=(0,.31*min(f,105),0))
        q=ease(f,56,83)-ease(f,120,143)
        robot(r,f,R0,head=-.68+1.35*ease(f,67,108),nod=.19+.21*q,
              arms={'R':((-.61,-.06,1.86),(0,-.06,1),.6*up)})
        student(p,(-1.3,-.17,1.52),{'R':target((.73,-.37,1.34),(-.6,-.2,1),(0,-1,0),q)},.27*q)
        view((-.18,-6.78,1.61),(-.37+.20*ease(f,39,72),.04,1.17),42,.21)
elif k=='door':
    wings()
    d,=take('D')
    moon=disk()
    walk=Stroll(d,(0,2.03,0),(0,.66,0),4,1.12)
    def stand_for_moon():
        box(0,.31,.19,.41,.19,.38,'#753840')
        box(0,.31,.392,.53,.2,.024,'#f2bb5a')
        box(0,.35,.52,.11,.025,.25,'#753840')
    group('support',stand_for_moon)
    for f in beat():
        a,b,pt,turn=walk.at(f)
        reach=ease(f,69,87)
        pos=V((0,.31-.048*ease(f,88,103),.645+.18*ease(f,89,110)))
        pose(d,f,pt,turn,along(pos,(-.7,-3,1.72),ease(f,97,118)),
             {'L':edge(pos,1,reach),'R':edge(pos,-1,reach)},base=(a,b))
        prop(moon,pos)
        view((.41,-3.39-u*1.6,1.16),pt+V((0,0,.81)),45)
elif k=='promise':
    stage()
    d,w=take('DW')
    moon=disk()
    for f in beat():
        lift=ease(f,57,99)
        receive=ease(f,105,143)
        pos=along((-2.05,-.9,.78),(-1.84,-.74,1.02),lift)
        pos=along(pos,(-1.66,-.61,1.12),receive)
        human(d,f,(-2.17,-.55,0),.61,(-1.3,-.16,1.67),
              {'R':edge(pos,-1,1-ease(f,98,116)),'L':edge(pos,1,1-ease(f,62,85))},lean=.07*lift)
        human(w,f,W0,-.51,(-2.17,-.55,1.19),
              {'R':edge(pos,1,ease(f,70,94),-.1),'L':target((-1.25,-.53,1.39),(-.62,.12,.43),amt=ease(f,96,118))},
              lean=.18*lift-.14*receive,tilt=.1*pulse(f,122))
        prop(moon,pos)
        view((-1.52,-4.38,1.26),(-1.73,-.52,1.13),48,.35)
elif k in ('point','doubt'):
    stage()
    ids='WRPD' if k=='point' else 'W'
    w=take(ids)[0]
    if k=='point':
        depart=Stroll(people['D'],(-2.17,-.55,0),(-2.67,-2.62,0),4,1.04)
    moon=disk()
    for f in beat():
        t=ease(f,2,53) if k=='point' else 1
        pos=along((-1.66,-.61,1.12),(-1.03,-.57,1.18),t)
        prop(moon,pos)
        # He steadies the other edge before sliding the supporting hand under it.
        handoff=ease(f,23,51) if k=='point' else 1
        support=along((.19,-.026,-.10),(-.165,-.04,0),handoff)
        support.z-=.16*math.sin(pi*handoff)
        grip={'R':(pos+support,(1,-.35,.06),(0,1,0),.19,1),
              'L':edge(pos,1,ease(f,3,23) if k=='point' else 1)}
        human(w,f,W0,-.51+1.02*t,(.94,-.83,1.91) if k=='doubt' else (0,.55,1.95),grip,tilt=-.11*u)
        if k=='point':
            r,p=people['R'],people['P']
            human(people['D'],f,(0,0,0),aim=(0,.55,1.89),walk=depart)
            q=ease(f,16,42)-ease(f,78,95)
            count_robot(r,'R',1)
            robot(r,f,R0,head=-.57,nod=.17+.29*q,arms={'R':((-.91,-.24,1.44),(-.43,-1,-.28),q)})
            student(p,(0,.55,1.97),lean=.13*q,tilt=-.23*u)
            view((.06,-6.08,1.42),(.04,.04,1.17),44,.35)
        else:
            view((.67,-2.62,1.46),(-1.22,-.27,1.48),58,.25)
elif k=='offer':
    stage()
    h,=take('F')
    for f in beat():
        q=ease(f,31,60)
        pho_point(h,(-2.15,.61,0),q,True)
        view((-1.89,-2.36,1.02),(-2.01,.61,.99),55,.27)
elif k=='two':
    stage()
    p,=take('P')
    for f in beat():
        q=ease(f,4,25)
        student(p,(0,.54,1.96),{'R':target((.95,-.40,1.43),(0,0,1),(0,-1,0),q)},.08*q,-.13*q)
        digit(p,'R',2)
        view((.36,-2.61,1.31),(1.22,-.11,1.13),57)
elif k=='copy':
    stage()
    r,=take('R')
    for f in beat():
        count_robot(r,'R',ease(f,13,21)+ease(f,37,45))
        robot(r,f,R0,head=-.32,nod=.17-.18*ease(f,32,63),arms={'R':(COUNT,(0,0,1),ease(f,1,16))})
        view((-.03,-2.64,2.12),(-.19,.25,1.94),58,.29)
elif k=='give':
    stage()
    w,r=take('WR')
    moon=disk()
    for f in beat():
        a=ease(f,7,43)
        b=ease(f,59,94)
        pos=along((-1.03,-.57,1.18),(-.46,-.20,1.34),a)
        pos=along(pos,HOME,b)
        prop(moon,pos)
        human(w,f,along(W0,(-1.12,-.36,0),a),.51+.91*a,pos,
              {'R':edge(pos,-1,1-ease(f,42,60),-.09),'L':edge(pos,1,1-ease(f,10,30))},lean=.21*(a-b))
        arms=metal(pos)
        arms['R']=(V(pos)+V((-.18,-.034,.052)),(1,-.32,.06),ease(f,21,42))
        arms['L']=(V(pos)+V((.18,-.034,0)),(-1,-.27,.12),ease(f,46,74))
        robot(r,f,R0,head=-.42*(1-b),nod=.35,arms=arms)
        view((-.42,-4.34,1.42),(-.75+.35*b,.05,1.48),54,.37)
elif k=='sit':
    floor()
    kit.sun((-.33,-.77,-.35),1.75)
    wall(-5.4)
    for x in (-2.25,-1.51,1.51,2.25):
        for y in (-2.9,-3.93): chair(x,y,turn=pi)
    h,d=take('FD')
    chair(.77,-2.9,turn=pi)
    for f in beat():
        t=ease(f,6,46)
        a=motion.idle(h,f,f/24)
        sitting,root=seated(h,a,.01)
        for side,sd in [('L',1),('R',-1)]:
            sitting['shin.'+side]=(sd*.31,-1,-.1)
            sitting['foot.'+side]=(sd*.22,-.27,1)
        pose(h,f,(-.77,-2.61,0),pi-.15,(0,.55,1.93),base=motion.mix(h,(a,V()),(sitting,root),t))
        human(d,f,(.77,-2.34,0),pi,aim=(0,.55,1.9),lean=.09*u)
        view((.07,1.91,1.33),(.03,-2.56,.78),43,-.18)
elif k=='ready':
    stage()
    wall(-5.4)
    fill=kit.sun((-.33,-.77,-.35),1.75)
    chair(.77,-2.9,turn=pi)
    for x in (1.51,2.25): chair(x,-2.9,turn=pi)
    w,r,p,d=take('WRPD')
    moon=disk()
    for f in beat():
        t=ease(f,72,112)
        pos=V(HOME)-V((0,0,.11*t))
        prop(moon,pos)
        human(w,f,(-1.12,-.36,0),1.42-.72*ease(f,1,39),pos,tilt=.12*u)
        student(p,(0,-3,1.3),{'R':target((.73,-.31,1.09),(-1,0,.19),amt=ease(f,6,36)*(1-ease(f,84,120)))},.13*u)
        robot(r,f,R0,head=.62*(1-ease(f,36,66)),nod=.06+.36*t,arms=metal(pos))
        human(d,f,(.77,-2.34,0),pi,(0,.2,1.86),lean=.13*pulse(f,119,21),tilt=-.12*pulse(f,124,20))
        key(fill,f,hide_render=f<98)
        if f<98:
            view((-.32,-3.39,1.32),(.03,.02,1.17),26,.12)
        else:
            view((.43,-.41,1.37),(.77,-2.34,1.07),44,-.13)
elif k=='launch':
    stage(True)
    plug=group('night',lambda:kit.slab('plug',kit.oval(0,0,.272,.272,96),(-.012,.012),mat('*#10122f'),0))
    pieces=[group('fallen stars',lambda:kit.slab('shred',[(0,0),(.08,.02),(.028,.073)],(-.003,.003),mat('#6a609e'),0)) for _ in range(10)]
    r,p,w=take('RPW')
    moon,star=disk(),sticker()
    for f in beat():
        lift=ease(f,4,19)
        rebound=ease(f,26,47)
        pos=along((0,-.076,1.19),(.44,-.01,2.52),lift)
        pos=along(pos,(.48,1.58,2.24),ease(f,19,26))
        # Rebound back over the lid before falling into his hands.
        pos=along(pos,(.45,-.04,2.55),ease(f,26,34))
        pos=along(pos,HOME,ease(f,34,47))
        prop(moon,pos)
        student(p,pos,lean=-.11*pulse(f,26,12),tilt=-.12*rebound)
        human(w,f,(-1.12,-.36,0),.7,pos,lean=-.12*pulse(f,26,12))
        # A loose patch drops from the paper onto his left gauntlet.
        prop(star,along((.89,1.545,2.1),(.48,-.152,1.32),ease(f,26,47)))
        prop(plug,(.48,1.58+1.6*rebound,2.24-.81*rebound))
        show(plug,f<26,f)
        key(bpy.data.objects['paper tear'],f,hide_render=f<26)
        for j,o in enumerate(pieces):
            angle=2*pi*j/10
            dist=.24+(.31+.07*(j%3))*rebound
            key(o,f,location=(.48+dist*math.cos(angle),1.53-rebound,2.24+dist*math.sin(angle)-.67*rebound**2),
                rotation_euler=(j*rebound,4*angle+5*rebound,2*rebound))
            show(o,f>=26,f)
        held=along((0,-.076,1.19),(.05,-.03,2.03),ease(f,4,14))
        arms=metal(along(held,HOME,ease(f,34,47)))
        for side,s in [('R',-1),('L',1)]:
            reach_up=ease(f,11,20)*(1-ease(f,34,46))
            arms[side]=(along(arms[side][0],(.82 if s>0 else -.54,.13,2.38),reach_up),along(arms[side][1],(0,0,1),reach_up))
        robot(r,f,R0,head=.37*lift*(1-rebound),nod=.42-.91*lift+.84*rebound,arms=arms)
        view((-.24,-5.1,1.71),(.07+.12*lift,.3,1.41+.48*lift-.29*rebound),43,.28)
elif k=='hole':
    stage(True)
    r,p,w=take('RPW')
    moon,star=disk(),sticker()
    for f in beat():
        up=ease(f,27,64)
        pos=V(HOME)+V((0,0,.13*pulse(f,24,21)))
        prop(moon,pos)
        focus=along(pos,(.48,1.58,2.24),up)
        student(p,focus,lean=.12*up,tilt=-.12)
        human(w,f,(-1.12,-.36,0),.7,focus,tilt=.21*up)
        prop(star,pos+V((.48,-.076,.02)))
        robot(r,f,R0,head=.77*up,nod=.45-.95*up,arms=metal(pos))
        view((-.21,-4.78,1.84),(.08+.27*up,.3,1.66+.29*up),48,.74)
elif k in ('patch','star'):
    stage(True)
    ids='RP' if k=='patch' else 'R'
    r=take(ids)[0]
    moon,star=disk(),sticker()
    for f in beat():
        t=f if k=='patch' else f+96
        q=ease(t,13,44)
        high=ease(t,45,103)
        touch=ease(t,103,124)
        release=ease(t,126,150)
        pos=along(HOME,(-.58,.05,1.21),q)
        prop(moon,pos)
        hands_r=metal(pos)
        hands_r['R']=(V(pos)+along((-.19,-.038,0),(-.08,-.034,.095),q),along((1,-.29,.19),(.41,-.35,-1),q),1)
        tip=along((.75,-.01,1.33),(.37,.13,2.36),high)
        tip=along(tip,(.04,.245,2.16),touch)
        hands_r['L']=(along((.19,-.114,1.30),tip,q),along((-1,-.29,.19),along((-.28,-.43,.91),(-.9,.26,.23),touch),q),1-release)
        b,w=robot(r,f,R0,head=.48*high*(1-touch),nod=.19-.52*high+.53*release,arms=hands_r)
        loc,angles=forehead(b,w)
        key(star,f,location=along(along((.48,-.152,1.32),tip+V((.02,-.04,.025)),q),loc,touch),
            rotation_euler=tuple(a*touch for a in angles))
        if k=='patch':
            student(people['P'],(.75,0,1.4),{'R':target((.82,-.23,1.29),(-1,.3,.2),amt=ease(f,5,23)-ease(f,55,85))},lean=.21*q)
            view((.81,-4.84,1.48),(.56,.18,1.53+.15*high),46,.24)
        else:
            view((-.15,-2.62,2.21),(.13,.25,2.04),56,.38)
elif k=='stop':
    stage(True)
    r,w,p=take('RWP')
    moon,star=disk(),sticker()
    for f in beat():
        reach_out=ease(f,13,43)
        release=ease(f,44,58)
        draw=ease(f,57,94)
        pos=along((-.58,.05,1.21),(-.53,-.22,1.24),reach_out)
        pos=along(pos,(-.35,-.93,1.19),draw)
        prop(moon,pos)
        student(p,pos,lean=.09+.14*draw,tilt=-.13*release)
        labelled(r,{'R':(V(pos)+V((-.08,-.034,.095)),(.41,-.35,-1),1-release)},-.47*reach_out,.2+.17*draw)
        human(w,f,along((-1.12,-.36,0),W1,draw),1.46-1.34*draw,pos,{'L':edge(pos,-1,reach_out)},lean=.16*(reach_out-draw))
        view((-.32,-5.84,1.6),(-.09,-.13,1.32),44,.27)
elif k=='one':
    stage(True)
    r,=take('R')
    star=sticker()
    for f in beat():
        count_robot(r,'R',ease(f,32,41))
        labelled(r,{'R':(COUNT,(0,0,1),ease(f,4,32))},-.46+.22*u,.22-.27*ease(f,32,63))
        view((-.13,-2.69,2.11),(-.19,.25,1.94),58,.25)
elif k=='rise':
    stage(True)
    w,r,p=take('WRP')
    moon,star=disk(),sticker()
    feet=(1.38,-.4,0)
    walk=Stroll(p,feet,P2,32,.92)
    for f in beat():
        rise=ease(f,4,31)
        step=ease(f,32,62)
        grab=ease(f,41,68)
        pos=along((-.35,-.93,1.19),MID,step)
        prop(moon,pos)
        wind_grip(w,along(W1,W2,step),(1.13,-.39,1.56),pos,.08)
        count_robot(r,'R',1)
        labelled(r,{'R':(COUNT,(0,0,1),1-ease(f,33,66))},-.25+.51*step,.23)
        if f<=31:
            # Load both feet before moving forward out of the seat.
            idle=motion.idle(p,f,f/24)
            sit=seated(p,lap(dict(idle)),.52)
            offset=sit[1]*(1-rise)
            spot=along(P0,feet,rise)
            anchors={side:(sd*.14,-.38-spot.y,0) for side,sd in [('L',1),('R',-1)]}
            planted=brace(p,idle,offset,anchors)
            planted['chest']=X(.36*pulse(f,15,16))
            base=motion.mix(p,sit,(planted,offset),ease(f,1,8))
            turn=0
        else:
            a,b,spot,yaw=walk.at(f)
            turn=yaw*ease(f,32,43)+(-.74-yaw)*ease(f,50,68)
            base=a,b
        pose(p,f,spot,turn,(-.83,-.64,1.64),{'R':pull_edge(pos,1,grab)},base=base)
        view((.16,-6.44,1.51),(.24-.24*step,-.13,1.18),44,.64)
elif k in ('tug','pull','rip'):
    stage(True)
    w,r,p=take('WRP')
    star=sticker()
    ripping=k=='rip'
    moons=[disk(-1),disk(1)] if ripping else [disk()]
    for f in beat():
        if ripping:
            jolt=ease(f,3,13)
            strain=.058*pulse(f,16,12)
            drift=0
        else:
            jolt=0
            drift=.031*(pulse(f,24,22)-pulse(f,58,21))*(1 if k=='pull' else -1)
            strain=abs(drift)
        center=V(MID)+V((drift,0,strain))
        left,right=[center+V((sd*.31*jolt,0,0)) for sd in (-1,1)]
        for obj,point in zip(moons,(left,right)): prop(obj,point)
        wind_grip(w,along(W2,(-.925,-.73,0),jolt),along((.83,-.64,1.57),left,jolt),left,.08+drift-.12*jolt,.14*jolt)
        human(p,f,along(P2,P1,jolt),-.74,along((-.83,-.64,1.61),right,jolt),{'R':pull_edge(right,1)},lean=.08-drift-.12*jolt,tilt=-.22*jolt)
        labelled(r,head=2*drift,nod=.39-.33*pulse(f,12,10) if ripping else .39)
        if k=='pull':
            view((0,-2.79,1.34),center,58,.28)
        else:
            view((0,-5.58,1.52),(0,-.51,1.38),46,-.39 if ripping else .28)
else:
    raise ValueError(k)
finish(env,people)
