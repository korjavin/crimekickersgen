"""Part Six. The dragon lock, the audience and the second lift."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *
from scout_props import lap,disk,sticker,paper_sky,count_robot

env=begin()
out,k,n,frames,want,cam=env
people={}
def take(ids):
    people.update(cast(k,ids))
    return [people[i] for i in ids]

def ticks():
    for frame in frames:
        yield frame,ease(frame,1,n)

def carry(f,r,pho,spot,lift,grip,turn,nod,gait=None,clapping=0,run=0):
    """Lower on both knees and catch the sleeve from the back.
    The same two poses on both pickups let the audience recognise the order."""
    down=(1-lift)*grip
    root=V((0,.038*down,-.398*down))
    a={**r.hang,**motion.planted(r,root)}
    if gait:
        walk,step=gait
        walking,offset=walk.at(1+step)
        for side in 'LR':
            for joint in ('thigh.','shin.','foot.'):
                a[joint+side]=walking[joint+side]
        root+=V((offset.x,0,offset.z))
    a['chest']=X(.16*down)
    a['head']=Zt(turn)@X(nod+.018*math.sin(f*.14))
    place=V(spot)+V((-.975,-.40,.53*lift))
    if gait: place+=root
    clutch=place+V((.312,.077,.636))
    if grip:
        a=reach(r,f,a,root,where(spot,0),'R',clutch,grip,(-.34,-.6,-1),pole=(-.12,.8,-.4))
    if clapping:
        for side,(p,d) in palms(spot[0],spot[1]-.59,1.42,clap(f,(47,64,81))).items():
            a=reach(r,f,a,root,where(spot,0),side,p,clapping,d,pole=(1 if side=='L' else -1,.3,-.6))
    put(r,f,a,root,spot,0)
    rtv02.scan(r,f,glow=1,spot=math.sin(.055*f),point=.94)
    pho.face.set(f,surprised=.56*grip,slosh=.17*math.sin(f*.23)*lift,swell=.29*lift)
    if run:
        step=run*2.9
        arms,q=motion.walk(pho,f,step/.44,.22,.07,.29,.008)
        idle=motion.idle(pho,f,f/24)
        b=min(1,run*13)
        arms,q=motion.mix(pho,(idle,V((0,0,0))),(arms,q),b)
        put(pho,f,arms,q,place+V((-.65*run,-step,0)),-.22*b)
    else:
        arms=motion.idle(pho,f,f/24)
        for sd,side in ((1,'L'),(-1,'R')):
            arms['arm.'+side]=(sd*.54,0,-1)
            arms['fore.'+side]=(sd*.26,-.59,-1)
            arms['thigh.'+side]=(sd*.09,-.32+sd*.34*math.sin(f*.27)*lift,-1)
            arms['shin.'+side]=(sd*.09,.24+sd*.22*math.sin(f*.27)*lift,-1)
        if not lift: arms.update(motion.planted(pho,(0,0,0)))
        arms['head']=Zt(.16+.27*lift)@X(-.07-.15*lift+.04*math.sin(f*.17))
        put(pho,f,arms,(0,0,0),place,0)

def side_exit():
    floor()
    wall(5.1)
    box(0,4.2,-.051,14,1.8,.1,"#ad6343")
    for s in (-1,1):
        for j in range(6): chair(-.5+2.34*s,.9*j-.92)
        if k in ("grab","caught","food"): continue
        box(-.5+s*1.45,-1.62,1.42,.14,.26,2.84,'#70263e')
        box(-.5+s*2.72,-1.62,1.42,2.4,.15,2.84,'#c57244')
    if k in ("halt","free"): box(-.5,-1.62,2.82,3,.32,.13,'#602034')

if k in ('grab','caught','food','halt','free','againheld','stage'):
    second=k in ('againheld','stage')
    if second:
        floor()
        paper_sky(hole=True).location.z=-.64
        chair(1.38,.35)
        w,p,d=take('WPD')
        fan=windman.hold(w)
        moon,star=disk(),sticker()
        beam=group('spotlight',lambda:egg((0,0,0),(.77,.64,.003),'#ffd575',0))
    else: side_exit()
    r,pho=take('RF')
    gait=rtv02.Gait(r,WALK) if k in ('grab','caught','food') else None
    for f,u in ticks():
        q=V((0,-.44 if second else 0,0))
        if gait: q.y=gait.at(1)[1].y-gait.at(1+129*.44/24)[1].y
        if second:
            t=f+(72 if k=='stage' else 0)
            relax=ease(t,91,131)
            size=.001+ease(t,62,88)
            key(beam,f,location=(-.975,-.84,.006),scale=(size,)*3)
            center=V((1.1,-1.19,.84))
            key(moon,f,location=center)
            key(star,f,location=center+V((0,-.035,0)))
            grips={sd:(center+V((dx,-.026,.006)),(-dx,-.063,.013),(0,1,0),.52)
                   for sd,dx in [('R',-.222),('L',.222)]}
            human(d,f,(1.1,-.9,0),0,(0,-.44,1.67),arms=grips)
            human(p,f,(2,.45,0),-.83,(-.98,-.84,1.59-.44*relax),
                  {'R':target((1.52,-.1,1.42),(-1,-.5,.7),amt=.82*(1-relax))},
                  lean=.15*(1-relax))
            a,b=stand(w,f,where((-2,.45,0),.51),(-.98,-.84,1.59-.44*relax),.11*(1-relax))
            put(w,f,windman.carry(w,a,1-.75*relax),b,(-2,.45,0),.51)
            key(fan,f,rotation_euler=(0,.37*min(t+60,157),0))
        if k in ('grab','againheld'):
            dip=ease(f,1,23)
            lift=ease(f,25,n-3)
            carry(f,r,pho,q,lift,dip,-.56,.31-.21*lift)
            if second:
                shot(cam,f,(-.56,-6.8+.55*u,1.28),(-.13,-.34,1.06),42)
            else:
                shot(cam,f,q+V((-.98,-5.7+.3*u,1.31)),q+V((-.49,0,1.06)),42)
        elif k in ('caught','food'):
            step=(f-1+(72 if k=='food' else 0))*.44/24
            q.y+=gait.at(step+1)[1].y-gait.at(1)[1].y
            carry(f,r,pho,q,1,1,-.12-.43*u,.01+.22*u,(gait,step))
            if k=='food':
                shot(cam,f,q+V((-1.87,-3.48,1.5)),q+V((-.96,-.4,1.47)),57)
            else: shot(cam,f,q+V((-1.44,-5.69,1.19)),q+V((-.44,0,1.13)),42)
        elif k=='halt':
            back=ease(f,13,39)
            carry(f,r,pho,q,1,1,-.52+1.79*back,.24-.34*back)
            shot(cam,f,(-.52,-5.4+1.05*u,1.31),(-.5+.27*u,0,1.11+.25*u),39)
        else:
            lift=1-ease(f,1,23)
            grip=1-ease(f,23,39)
            carry(f,r,pho,q,lift,grip,1.27-.42*u if not second else -.57,
                  -.09 if not second else .24,clapping=0 if second else ease(f,35,47),
                  run=0 if second else ease(f,39,96))
            if second:
                shot(cam,f,(-.26,-6.25-.52*u,1.28+.52*u),(-.13,-.34,1.06),42)
            else:
                shot(cam,f,(-1.18-.48*u,-6.56,1.65),(-.56-.39*u,0,1.04),40)


elif k=='watch':
    # Over the scout's shoulder through a slit in the wing.
    from five_audience import audience
    floor()
    wall(4.23)
    audience(skip=[(4,i) for i in (-3,-2,-1,1,2,3)])
    drape(-3.55,-1.23)
    drape(.92,-1.23)
    r,pho=take('RF')
    for f,u in ticks():
        robot(r,f,(-1,-1.98,0),2.88,-.5+.45*u,.2+.12*u)
        human(pho,f,(.03,.89,0),-.08,(-1.6,-2,1.43),tilt=-.12*u)
        shot(cam,f,(.28,-4.75+1.12*u,2.38),(-.28+.21*u,.21,1.29),46)

elif k in ('target','lock'):
    if k=='target':
        from five_audience import audience
        floor()
        wall(4.23)
        audience(skip=[(4,i) for i in (-3,-2,-1,1,2,3)])
    else:
        floor()
        paper_sky().location.z=-.64
    pho,=take('F')
    origin=V((.03,.89,0) if k=='target' else (-.98,-.84,0))
    def brackets():
        for a in (-1,1):
            for b in (-1,1):
                box(a*.252,0,b*.25,.11,.008,.018,'*#ffc322',0)
                box(a*.3,0,b*.21,.014,.008,.098,'*#ffc322',0)
    reticle=group('scanner',brackets)
    for f,u in ticks():
        center=ease(f,2,29 if k=='target' else 12)
        scale=1.47-.47*center+.023*math.sin(f*.39)
        key(reticle,f,location=origin+V((.12*(1-center),-.44,.60+.33*(1-center))),scale=(scale,)*3)
        pho.face.set(f,afraid=.91*center if k=='lock' else 0,blink=pulse(f,26,3))
        look_up=.16 if k=='target' else .17+.31*u
        human(pho,f,origin,0,origin+V((.22,-1.81,1+look_up)),tilt=.1*u)
        shot(cam,f,origin+V((.16-.16*u,-3.65+.74*u,1.24)),origin+V((0,0,.81-.09*u)),42)

elif k in ('alone','boots','clap','bow','again','chair','switch','wish'):
    floor()
    paper_sky(False)
    sticker().location=(.89,1.545,2.1)
    r,=take('R')
    if k not in ('alone',):
        p,w=take('PW')
    seat=chair(1.38,.86)
    flap=group('curtain',lambda:drape(-.82,0))
    for f,u in ticks():
        t=SHOTS[k][0]+f-SHOTS['boots'][0]
        open=ease(t,11,69)
        key(flap,f,location=(-.78*(1-open)-2.94*open,-1.11+.12*open,0))
        slide=ease(t,322,377)
        key(seat,f,location=(1.38,.86-.51*slide,0))
        if k!='alone':
            human(w,f,(-1.29,-.16,0),.37,(0,.55,1.94),lean=.1*pulse(t,98,36))
            bow=.63*(pulse(t,206,31)+pulse(t,275,32))+.36*pulse(t,335,23)
            sit=ease(t,372,403)
            watch=ease(t,413,452)
            ap=applause(1.38,-.4,1.15,clap(t,(479,504,529,555,581,605)))
            arms={side:(*goal[:-1],watch) for side,goal in ap.items()}
            if sit:
                h0=motion.idle(p,f,t/24)
                h1=seated(p,lap(dict(h0)),.52)
                pose_args=motion.mix(p,(h0,V((0,0,0))),h1,sit)
                pose(p,f,(1.38,.042+.076*sit,0),0,(0,.55,1.87),arms,base=pose_args)
            else:
                human(p,f,(1.38,.042,0),0,(.72,-1.15,1.21-.96*bow),lean=bow)
        c=clap(t,(-67,-44,-20,17,45,78,107,132,161,188,213,239,264,289))
        reach_seat=ease(t,292,322)-ease(t,377,400)
        hands_up=1-ease(t,281,307)
        if reach_seat:
            arms={'L':((1.097,1.042-.51*slide,.847),(.72,.42-.52*slide,-.67),reach_seat)}
        elif t>413:
            arms={'L':((.41,-.04,1.72),(-.51,-.24,.68),ease(t,413,458))}
        else:
            arms={side:(pnt,d,hands_up) for side,(pnt,d) in palms(0,-.04,1.4,c).items()}
        drop=.28*reach_seat
        bow=.44*pulse(t,474,36)+.28*pulse(t,572,32)
        h=V((.065*reach_seat,0,-drop))
        a={**r.hang,**motion.planted(r,h),'head':Zt(.52-.52*bow)@X(.14+.24*reach_seat+bow),'chest':X(bow)}
        for side,(point,d,amt) in arms.items():
            a=reach(r,f,a,h,where((0,.55,0),0),side,point,amt,d,pole=(1 if side=='L' else -1,.3,-.6))
        put(r,f,a,h,(0,.55,0),0)
        rtv02.scan(r,f,glow=1,spot=math.sin(.063*f),point=.94)
        if k=='alone':
            shot(cam,f,(1.48-.76*u,-4.89+1.12*u,1.85),(.093,.53,1.57),45)
        elif k=='boots':
            shot(cam,f,(.15,-4.85-.92*u,.31+.82*u),(.18,.37,.53+.62*u),38)
        elif k in ('clap','bow','again'):
            shot(cam,f,(.3+.36*u,-4.4+.12*u,1.46),(.73+.32*(k=='again'),.37,1.34),39 if k!='again' else 48)
        elif k=="chair":
            shot(cam,f,(-2.67+.55*u,-4.43+.06*u,1.63),(.91,.40,1.07),45)
        else:
            shot(cam,f,(1.15-.87*u,-5.54+.35*u,1.24),(.08,.35,1.09),42)



elif k in ('spark','order'):
    floor()
    paper_sky().location.z=-.64
    r,=take('R')
    # A compact white-hot nucleus followed by a trail of fading amber crumbs.
    embers=[group('signal',lambda:egg((0,0,0),(.059,.046,.059),'*#ffb60c',0)) for _ in range(13)]
    def rays():
        for j in range(4):
            q=box(0,0,0,.033,.031,.45 if not j%2 else .27,'*#fff79a',0)
            q.rotation_euler.y=j*pi/4
        egg((0,-.015,0),(.059,.062,.059),'*#fffdec',0)
    flare=group('contact',rays)
    for f,u in ticks():
        t=f+(72 if k=='order' else 0)
        look=ease(t,11,45)-ease(t,75,97)
        aim=ease(t,87,123)
        robot(r,f,(0,0,0),-.55+.55*aim,head=-.06+1.36*look-.57*aim,nod=.16-.33*look+.19*aim)
        rtv02.scan(r,f,glow=1,spot=1-2*aim,point=1+1.4*pulse(t,76))
        for j,o in enumerate([flare,*embers]):
            a=ease(t-j,1,73)
            scale=(1 if j==0 else (1-j/15))*(1-ease(t,78,91))
            if not j: scale*=.55+1.08*pulse(t,75,10)
            key(o,f,location=(2.7*(1-a),-.21,2.22+.71*(1-a)+.19*math.sin(5.8*a)),rotation_euler=(0,t*.053,0),scale=(scale,)*3)
        if k=='spark':
            shot(cam,f,(.19,-4.75+1.63*u,2.08),(.98*(1-u),0,2.26-.26*u),48)
        else:
            shot(cam,f,(-.61+.28*u,-1.85-.44*u,1.93),(0,0,2.01-.08*u),64)

elif k=='defend':
    floor()
    paper_sky().location.z=-.64
    w,=take('W')
    fan=windman.hold(w)
    for f,u in ticks():
        a,b=stand(w,f,where((-2,.45,0),.51),(-.38,-.58,1.63),.12*pulse(f,26,22))
        put(w,f,windman.carry(w,a,.28+.72*ease(f,2,21)),b,(-2,.45,0),.51)
        key(fan,f,rotation_euler=(0,.37*f,0))
        shot(cam,f,(-1.13,-3.18+.42*u,1.43),(-2.06,.45,1.32),49)

elif k in ('hand','gift'):
    floor()
    paper_sky().location.z=-.64
    moon,star=disk(),sticker()
    chair(1.38,.35)
    egg((-.975,-.84,.006),(.77,.64,.003),'#ffd575',0)
    r,d,pho=take('RDF')
    if k=='gift':
        w,p=take('WP')
        fan=windman.hold(w)
    # Each grip overlaps the next one before releasing. The robot's palms
    # carry the disk from the child's right hand to Pho-boman's left.
    for f,u in ticks():
        t=f+(72 if k=='gift' else 0)
        enter=ease(t,1,29)
        transfer=ease(t,35,102)
        give=ease(t,111,144)
        center=along((1.1,-1.19,.84),(.56,-1.01,1.04),enter)
        center+=V((-1.12*transfer,-.18*transfer,.18*math.sin(transfer*pi)-.19*transfer))
        center+=V((-.415*give,-.005*give,-.22*give))
        key(moon,f,location=center)
        key(star,f,location=center+V((0,-.035,0)))
        amount=ease(t,6,26)-ease(t,106,129)
        root=V((0,0,-.35*amount))
        a={**r.hang,**motion.planted(r,root),'head':Zt(.52-transfer)@X(.31)}
        base=(0,-.44,0)
        for side,sign,touch in (('L',1,ease(t,6,26)-ease(t,66,79)),('R',-1,ease(t,44,67)-ease(t,107,126))):
            if touch:
                a=reach(r,f,a,root,where(base,0),side,center+V((.15*sign,.056,-.125)),touch,
                        (-.47*sign,-1,.16),pole=(sign,.3,-.6))
        put(r,f,a,root,base,0)
        rtv02.scan(r,f,glow=1,spot=.67-1.34*transfer,point=.94)
        girls={sd:(center+V((dx,-.026,.006)),(-dx,-.063,.013),(0,1,0),.52,1-ease(t,*end))
               for sd,dx,end in [('R',-.222,(8,18)),('L',.222,(32,47))]}
        human(d,f,(1.1,-.9,0),-.92*enter,(0,-.44,1.67),arms=girls)
        his={sd:target(center+V((dx*1.12,-.044-.065*give,.046)),(-dx,-.11,.04),(0,1,0),ease(t,*start))
             for sd,dx,start in [('L',.19,(95,109)),('R',-.19,(120,144))]}
        human(pho,f,(-.975,-.84,0),.24*(1-give),(0,-1.43,1.53),arms=his)
        pho.face.set(f,surprised=.77*pulse(t,98,19),happy=.87*give)
        if k=='hand':
            shot(cam,f,(.48,-3.51,1.21),center,55)
        else:
            human(p,f,(2,.45,0),-.83,(-.98,-.84,1.16),lean=.06*u)
            a,b=stand(w,f,where((-2,.45,0),.51),(-.98,-.84,1.16),.06*u)
            put(w,f,windman.carry(w,a,.25),b,(-2,.45,0),.51)
            key(fan,f,rotation_euler=(0,.37*157,0))
            shot(cam,f,(-.36,-6.31-.38*u,1.37),(-.12+.09*u,-.65,1.16),42)

elif k in ('spectators','twoagain','relief'):
    floor()
    wall()
    # Reverse angle looking away from the stage. World (-x,-2.34-y)
    # puts the front row back where it was during the moon trick.
    chair(-.77,.56)
    for x in (-2.71,-1.99,1.99,2.71):
        for y in (.84,1.8): chair(x,y)
    p,r,w=take('PRW')
    if k=='spectators':
        pho,=take('F')
        moon,star=disk(),sticker()
    for f,u in ticks():
        t=f+dict(spectators=0,twoagain=127,relief=369)[k]
        move=ease(t,1,51)
        if k=='spectators':
            # Downstage foreground anchors the reverse angle until the push-in.
            m=V((.975,-1.145,.63))
            key(moon,f,location=m,rotation_euler=(0,0,pi))
            key(star,f,location=m+V((0,.035,0)),rotation_euler=(0,0,pi))
            grips={side:target(m+V((sd*.21,.014,0)),(-sd,.4,0),(0,-1,0))
                   for side,sd in [('L',-1),('R',1)]}
            human(pho,f,(.975,-1.50,0),pi,(-.2,.27,1.3),grips)
        turn=ease(t,43,69)
        lower=ease(t,69,92)
        clap_at=clap(t,(99,118,382,402,422,439))
        clapping=ease(t,91,99)
        point=ease(t,128,150)-ease(t,177,200)
        a,b=seated(r,r.hang,.14,.43)
        for sd,side in ((1,'L'),(-1,'R')):
            a['shin.'+side]=(sd*.3,-1,-.05)
            a['foot.'+side]=(sd*.08,-.3,1)
        a,b=motion.mix(r,(r.hang,V((0,0,0))),(a,b),lower)
        a['head']=Zt(-.29)@X(-.07-.08*clap_at)
        if k=='twoagain': count_robot(r,'R',2)
        base=V((-.22+.7*ease(t,25,51),-1.9+1.9*move,0))
        heading=(pi-.25)*(1-turn)
        if t<58:
            walk,root=motion.walk(r,f,move*2,.49,.103,.19,.016)
            moving=ease(t,1,6)-ease(t,46,57)
            legs={j:v for j,v in walk.items() if j.startswith(('thigh','shin','foot'))}
            a,b=motion.mix(r,(a,b),({**r.hang,**legs},root),moving)
        for side,(pos,d) in palms(.48,-.59,.66,clap_at).items():
            if side=='R':
                pos=along(pos,(.06,-.56,1.27),point)
                d=along(d,(0,0,1),point)
            if clapping:
                a=reach(r,f,a,b,where(base,0),side,pos,clapping,d,pole=(1 if side=='L' else -1,.3,-.6))
        put(r,f,a,b,base,heading)
        rtv02.scan(r,f,glow=1,spot=.5*math.sin(.076*f),point=.94)
        neutral=motion.idle(p,f,t/24)
        stride=motion.mix(p,motion.walk(p,f,move*2,.62,.11,.25,.016),
                          (neutral,V((0,0,0))),ease(t,45,57))
        pose(p,f,along((-2,-1.93,0),(-.77,-.15+.48*lower,0),move),(pi-.51)*(1-turn),(.94,-2.1,1.43),
             {side:(*goal[:-1],clapping) for side,goal in applause(-.77,-.21,1.12,clap_at).items()},
             base=motion.mix(p,stride,seated(p,lap(dict(neutral)),.52),lower))
        if t<63:
            pose(w,f,V((2-.46*ease(t,33,51),-2.79+2.67*move,0)),-pi+.17+(pi-.44)*turn,
                 (.96,-2.2,1.43),base=motion.mix(w,motion.walk(w,f,move*2,.68,.11,.23,.016),
                 (motion.idle(w,f,t/24),V((0,0,0))),ease(t,44,55)))
        else:
            human(w,f,(1.54,-.12,0),-.27,(.96,-2.2,1.43),lean=.16*clap_at,tilt=.1*u)
        if k=='twoagain':
            shot(cam,f,(-.43,-2.88+.18*u,1.08),(.30,-.38,1.12),53)
        elif k=='relief':
            shot(cam,f,(.2,-6.43+.23*u,1.63),(-.19,0,.91),38)
        else:
            shot(cam,f,(.04,-8.6+3.12*move,2.57-.67*move),(.01+.26*move,-1.81*(1-move),1.12-.17*lower),41)



elif k in ('soup','cloud','leave'):
    floor()
    paper_sky().location.z=-.64
    moon,star=disk(),sticker()
    pho,=take('F')
    if k=='leave':
        d,=take('D')
    chair(1.38,.35)
    egg((-.975,-.84,.006),(.77,.64,.003),'#ffd575',0)
    # His arms cannot reach above his dome. The same plume which launches
    # the light paper disk also swallows it. It settles back in his palms.
    steam=fx.Steam(.28,.65,21,13,.29,seed=66)
    fog=fx.Cloud((-.975,-1.49,1.69),(.46,.19,.25),.56,24,seed=61)
    for f,u in ticks():
        t=f+dict(soup=0,cloud=72,leave=180)[k]
        low=pulse(t,24,15)
        toss=ease(t,27,42)-ease(t,158,177)
        rise=ease(t,36,68)-ease(t,140,172)
        offer=ease(t,184,211)
        depart=ease(t,216,264)
        puff=ease(t,64,88)-ease(t,132,161)
        spot=V((-.975,-.84,0))
        receive=ease(t,209,232)
        center=spot+V((.575*offer+.10*receive+1.21*depart,-.355-.04*rise-.013*offer-.28*depart,
                       .63-.09*low+.2*toss+.91*rise+.16*offer-.073*receive))
        center.z+=rise*.043*math.sin(t*.15)
        key(moon,f,location=center)
        key(star,f,location=center+V((0,-.035,0)))
        alpha=1-ease(t,209,219)
        his={sd:target(spot+V((dx*(1+.65*toss)+.26*offer,-.342-.09*toss,.68-.09*low+.20*toss)),(-dx,-.43,.14*toss),(0,1,0),alpha)
             for sd,dx in [('L',.21),('R',-.21)]}
        if k=='leave':
            # The near hand releases first, before the disk crosses the body.
            his['R']=target(spot+V((-.21,-.37,.68)),(.21,-.43,0),(0,1,0),1-ease(t,184,194))
        human(pho,f,spot,.41*offer,(-.98+1.42*offer,-2.07,1.16+.56*rise),his,lean=.1*low,tilt=.09*math.sin(t*.1))
        pho.face.set(f,happy=.84*(1-puff),surprised=.8*puff,slosh=.19*math.sin(t*.23),swell=.47*rise)
        steam.at(f,ease(t,31,42)-ease(t,129,160),spot+V((0,-.035,1.48)),(0,-1,.74))
        fog.at(f,puff)
        if k=='leave':
            step=1.21*depart
            a,q=motion.walk(d,f,step/.64,.32,.067,.25,.009)
            base=motion.mix(d,(motion.idle(d,f,t/24),V((0,0,0))),(a,q),pulse(t,241,26))
            pos=V((.16-.46*offer+step,-.90-.28*depart,0))
            grips={sd:(center+V((dx,-.036,.072)),(-dx,-.29,.016),(0,1,0),.27,ease(t,*start))
                   for sd,dx,start in [('L',.193,(188,209)),('R',-.193,(210,232))]}
            pose(d,f,pos,-.43+.43*receive+.12*depart,(-.975+2*depart,-1.98,1.17),grips,base=base)
            shot(cam,f,(-.47+1.13*u,-5.1,1.24),(-.56+.83*u,-.81,.85),47)
        else:
            shot(cam,f,(-1.32+.19*rise,-5.58-.36*rise,1.13),(-.975,-.93,.84+.26*rise),42)
else:
    raise ValueError(k)
finish(env,people)
