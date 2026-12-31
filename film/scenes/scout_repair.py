"""One more try. The audience, the repair and the second moon."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *
from scout_props import paper_sky,disk,sticker,forehead

env=begin()
out,k,n,frames,want,cam=env
people={}
def actors(ids):
    people.update(cast(k,ids))
    return [people[i] for i in ids]

def beat():
    global f,u
    for f in frames:
        u=ease(f,1,n)
        yield f

def view(eye,focus,lens=45,travel=.10):
    shot(cam,f,(eye[0]+.047*(u-.5),eye[1]+u*travel,eye[2]),focus,lens)

def stick(bones,world):
    p,a=forehead(bones,world)
    key(star,f,location=p,rotation_euler=a)

def rows_aisle():
    wall(-9.45)
    group('exit',doors,(0,-7.42,0),pi)
    for s in (-1,1):
        box(.525*s,-9.17,1.34,1.02,.08,2.68,'#6a3841')
        box(.525*s,-9.12,1.81,.61,.04,.74,'*#fbd381')
        egg((.17*s,-9.06,1.2),(.07,.08,.07),'#ffbc5c')
    for s in (-1,1):
        for j in range(5):
            for i in range(3):
                chair(s*(1.99+.72*i),-3.18-.96*j,turn=pi)
    box(0,-6,-.042,14,6,.08,'#7f2342')
    for s in (-1,1): box(s*1.23,-6,.002,.03,6,.003,'#deb270')

def carry(p,spot,turn,h,aim,walk=None):
    """The back is on Primm's left, the seat faces away from his legs."""
    m=where(spot,turn)
    seat=m@V((.62,.025,h))
    grip=seat+m.to_3x3()@V((-.20,-.04,.834))
    human(p,f,spot,turn,aim,{'L':(grip,m.to_3x3()@V((0,-1,-.38)),m.to_3x3()@V((1,0,0)),.78)},walk=walk)
    key(red,f,location=seat,rotation_euler=(0,0,turn+pi/2))

def count(h,side,two=True):
    # Re-key the finger chains after IK has selected the wrist angle.
    hands.shape(h,side,point=1)
    if two:
        for i,q in enumerate(hands._turns(h.grids[side],1,(-2,3,2,-12))):
            h.bend[f'middle{i}.{side}']=q
    for bone in ('index','middle','ring','pinky','thumb'):
        for i in range(3):
            name=f'{bone}{i}.{side}'
            b=h.rig.pose.bones[name]
            m=h.rest[name].to_3x3()
            b.rotation_quaternion=(m.inverted()@h.bend[name].to_matrix()@m).to_quaternion()
            b.keyframe_insert('rotation_quaternion',frame=f)

def hold(center,s,weight=1):
    return (V(center)+V((s*.163,-.038,0)),(-s,-.19,0),(0,1,0),.18,weight)

def girl(d,spot,aim,center,weight=1):
    human(d,f,spot,0,aim,{s:hold(center,j,weight) for s,j in [('L',1),('R',-1)]})

def half(z=1.19):
    return V((-.31,-1.04,z))

floor()
if k in ('fist','exit','carry','turn','audience','returning','peel'):
    star=sticker()
if k=='fist':
    paper_sky()
    r,=actors('R')
    for f in beat():
        a=ease(f,8,66)
        b=ease(f,65,112)
        rtv02.grip(r,'R',-.85+1.85*a)
        stick(*robot(r,f,(0,.55,0),head=-.38+.32*b,nod=.06+.46*a,
                     arms={'R':((-.32,-.05,1.83-.17*a-.68*b),(.24,-.23,1),1-b)}))
        view((-.83,-2.36,1.86),(-.15,.42,1.87-.13*a),57,.38)

elif k=='exit':
    paper_sky()
    rows_aisle()
    w,p,r,d=actors('WPRD')
    chair(1.38,.35)
    chair(.77,-2.90,turn=pi)
    left,right=disk(-1),disk(1)
    gait=rtv02.Gait(r,WALK)
    walk=Stroll(d,(.77,-2.34,0),(1.39,-1.64,0),12,.62)
    for f in beat():
        apart=ease(f,1,29)
        give=ease(f,35,78)
        release=ease(f,76,108)
        leftpos=half(1.19-.24*apart)-V((.43*apart,0,0))
        rightpos=V((.31+.46*apart+.39*give,-1.04-.30*give,1.19-.23*give))
        key(left,f,location=leftpos)
        key(right,f,location=rightpos)
        b,m=robot(r,f,(0,.55,0),nod=.4,walk=(gait,(0,.55,0),22,.70))
        stick(b,m)
        aim=m.translation+V((0,0,1.68))
        human(w,f,(-.83-.43*apart,-.64,0),.74-.74*apart,aim,{'L':hold(leftpos,-1)})
        human(p,f,(.83+.46*apart,-.64,0),-.74+.58*apart,along(rightpos,aim,release),
              {'R':hold(rightpos,1,1-release)},lean=.22*give)
        human(d,f,(0,0,0),aim=rightpos,arms={'L':target(rightpos+V((.07,0,-.13)),(0,1,.28),amt=give)},walk=walk)
        view((-.08,1.37,3.54-1.42*u),(.18*give,-1.35-.74*u,1.08),26,-.04)

elif k=='carry':
    rows_aisle()
    p,r=actors('PR')
    gait=rtv02.Gait(r,WALK)
    red=chair(0,0)
    # Back view down the aisle. Preserve the chair's inner rail through the lift.
    walk=Stroll(p,(.76,.325,0),(.76,-7,0),26,.88)
    for f in beat():
        stick(*robot(r,f,(0,0,0),nod=.37,walk=(gait,(-.28,-3.84,0),1,.59)))
        pos=walk.at(f)[2]
        h=ease(f,3,26)*(.26+.025*math.sin(f*.215))
        grip=pos+V((.42,.02,.834+h))
        human(p,f,pos,aim=(-.28,-7,1.65),arms={'L':(grip,(0,-1,-.45),(1,0,0),.85)},walk=walk)
        key(red,f,location=pos+V((.62,.025,h)),rotation_euler=(0,0,pi/2))
        view((-.26,pos.y+3.46,1.37),(.49,pos.y-1.6,.96),33,0)

elif k in ('turn','audience','returning'):
    rows_aisle()
    if k=='turn':
        r,=actors('R')
        for f in beat():
            a=ease(f,11,67)
            stick(*robot(r,f,(-.35,-8.19,0),-.18+3.25*a,head=1.15*(ease(f,2,27)-ease(f,34,68)),
                         nod=.37-.32*a,arms={'L':((.17,-8.96,1.2),(0,-1,0),1-ease(f,6,25))}))
            view((.43,-5.47,1.79),(-.26,-8.18,1.77),47,-.28)
    elif k=='audience':
        p,=actors('P')
        red=chair(0,0)
        for f in beat():
            a=ease(f,1,42)
            carry(p,(1.09,-6.84,0),1.69+1.45*a,.25+.07*pulse(f,38,19),(0,-1,1.5))
            view((.17,-4.18,1.57),(.93,-6.84,1.43),51,-.14)
    else:
        p,r=actors('PR')
        red=chair(0,0)
        gait=rtv02.Gait(r,WALK)
        walk=Stroll(p,(1.09,-6.84,0),(1.09,0,0),1,.91)
        for f in beat():
            stick(*robot(r,f,(0,0,0),pi,head=-.19*math.sin(pi*u),walk=(gait,(-.57,-8.19,0),1,.97)))
            pos=walk.at(f)[2]
            carry(p,pos,pi,.24+.025*math.sin(f*.23),(0,0,1.21),walk)
            view((.02,-1.62+2.9*u,1.35),(.21,-6.92+3.15*u,1.16),41,0)

elif k in ('where','tomorrow','realise','answer','ask'):
    paper_sky()
    w,d=actors('WD')
    left,right=disk(-1),disk(1)
    for f in beat():
        at=(-.77,-.73,0)
        child=(-.15,-.66,0)
        seam=V((-.15,-.95,.85))
        handover=ease(f,137,182) if k=='realise' else int(k in ('answer','ask'))
        close=ease(f,13,74) if k=='tomorrow' else int(k!='where')
        trace=ease(f,10,75) if k=='realise' else 0
        reach=1-ease(f,86,111) if k=='realise' else 0
        if k=='realise': close=1-.48*(ease(f,2,18)-ease(f,69,90))
        a=along((-.49,-1.03,1.12),(-.32,-1.02,.94),close)
        b=along(seam,(-.32,-1.02,.94),close)
        a,b=along(a,seam,handover),along(b,seam,handover)
        # The torn edges stay apart until the apology.
        a.x-=.056*close
        b.x+=.056*close
        key(left,f,location=a)
        key(right,f,location=b)
        if k=='where':
            q=ease(f,3,26)
            arms={'L':hold(a,-1),'R':target((-1.15,-1.24,1.53),(-.27,-.8,.34),amt=q)}
            human(w,f,at,.08,(0,-7,1.5),arms,lean=.09*q)
        elif k in ('tomorrow','realise'):
            # His spare hand traces the edge. The girl takes its weight before he lets go.
            q=ease(f,82,152) if k=='realise' else 0
            point=a+V((.015,-.068,.15-.27*trace))
            human(w,f,at,.48,along(a,(0,-6,1.53),q),
                  {'R':hold(a+V((.014,0,.094)),-1,1-handover),'L':target(point,(.88,-.2,-.26),(0,1,0),reach)},
                  lean=.24-.14*q,tilt=-.08+.11*q)
        else:
            c=clap(f,(10,40,74))
            arms=applause(-.77,-1.23,1.26,c) if k=='answer' else {'L':target((-.42,-1.09,1.62),(.4,-.17,.92),amt=ease(f,3,31)-ease(f,70,94))}
            human(w,f,at,.05,(0,-8,2),arms,lean=.085*c,tilt=-.13*u)
        if k=='ask': count(w,'L')
        if k=='realise' and f<=85: count(w,'L',False)
        aim=(-.82,-.77,1.58) if k in ('tomorrow','realise') else (0,-6,1.62)
        human(d,f,child,0,aim,{'L':hold(b,1),'R':hold(a,-1,handover)},tilt=.16*math.sin(pi*u))
        if k=='realise' and f<=85:
            view((-.55,-2.72,1.19),(-.36,-1,.985),50,.065)
        elif k=='ask':
            view((-.27,-2.69,1.58),(-.77,-.7,1.51),54,.21)
        else:
            view((-.23,-3.91,1.39),(-.52,-.75,1.23),44,.14)

elif k in ('sorry','tape'):
    paper_sky()
    w,p=actors('WP')
    chair(1.38,.35)
    left,right=disk(-1),disk(1)
    if k=='sorry':
        child,=actors('D')
        retreat=Stroll(child,(0,-.75,0),(0,.64,0),45,1.05)
        sidestep=Stroll(child,(0,.64,0),(-1.64,.64,0),retreat.b+2,1.24)
    strip=group('tape',lambda:box(0,0,-.209,.078,.007,.418,'#c7dee5',.002))
    for f in beat():
        together=ease(f,66,133) if k=='sorry' else 1
        fix=ease(f,19,91) if k=='tape' else 0
        center=V((0,-1.02,1.1))
        a=center+V((-.16*(1-together),0,0))
        b=center+V((.16*(1-together),0,0))
        key(left,f,location=a)
        key(right,f,location=b)
        if k=='sorry':
            take=ease(f,10,49)
            a=along((-.056,-1.05,.85),a,take)
            b=along((.056,-1.05,.85),b,take)
            key(left,f,location=a)
            key(right,f,location=b)
            release=1-ease(f,14,34)
            walk=retreat if f<sidestep.a else sidestep
            stride,root,spot,yaw=walk.at(f)
            turn=-pi*ease(f,32,49)+.5*pi*ease(f,retreat.b-6,retreat.b+9)
            pose(child,f,spot,turn,(0,-1.05,1.07),
                 {'R':hold(a,-1,release),'L':hold(b,1,release)},base=(stride,root))
        key(strip,f,location=center+V((0,.016,.209)),scale=(1,1,max(.001,fix)))
        wp,pp=(-.66,-.63,0),(.66,-.63,0)
        eye=ease(f,90,144) if k=='sorry' else 1
        human(w,f,wp,.87,along((.65,-.63,1.64),center,eye),
              {'L':hold(a,-1)},lean=.13+.08*eye,tilt=-.12*pulse(f,32,28))
        hands_p={'R':hold(b,1)}
        if k=='tape':
            hands_p['L']=target(center+V((.008,.06,.20-.4*fix)),(-.84,.14,-.28),(0,-1,0),ease(f,1,18)-ease(f,92,118))
        human(p,f,pp,-.87,along((-.65,-.63,1.64),center,eye),hands_p,
              lean=.11+.09*eye,tilt=.15*pulse(f,95,24))
        if k=='sorry':
            view((-.34+.72*u,-4.32,1.47),(0,-.77,1.21),45,.08)
        else:
            view((.04,.63,1.63),(0,-1.02,1.15-.12*fix),58,.06)

elif k=='peel':
    paper_sky()
    r,=actors('R')
    for f in beat():
        a=ease(f,5,39)
        peel=ease(f,39,70)
        pt=V((.07,-.32-.33*peel,2.14-.54*peel))
        b,m=robot(r,f,(0,.02,0),nod=.19+.13*peel,
                  arms={'L':(pt,(-1,.03,.19),a)})
        pos,angle=forehead(b,m)
        key(star,f,location=along(pos,pt+V((-.04,-.05,0)),peel),rotation_euler=V(angle)*(1-peel))
        view((-.65,-2.63,1.98),(0,-.22,2.01-.18*peel),58,.22)

elif k=='mend':
    paper_sky()
    r,d=actors('RD')
    left,right=disk(-1),disk(1)
    star=sticker()
    for f in beat():
        a=ease(f,2,59)
        letgo=ease(f,67,92)
        center=V((.60,-.68,.884))
        pos=along((.03,-.69,1.55),center+V((0,-.026,0)),a)
        key(left,f,location=center)
        key(right,f,location=center)
        key(star,f,location=pos)
        robot(r,f,(-.20,-.20,0),head=.49,nod=.46,
              arms={'L':(pos+V((.048,-.058,-.025)),(.42,-.48,-.86),1-letgo)})
        girl(d,(.72,-.41,0),(-.21,-.18,1.86),center)
        view((-.02,-3.35,1.20),(.44,-.62,1.18-.14*a),48,.14)

elif k in ('lower','slow','moon','peek','bis','ovation'):
    sky=paper_sky()
    box(0,2.38,1.56,6,.05,4,'#22163a')
    w,p,r=actors('WPR')
    wand=group('support',lambda:box(0,.026,-.4,.046,.026,.64,'#ac6541',.003))
    moon=disk()
    star=sticker()
    for f in beat():
        descend=ease(f,26,118) if k=='lower' else 1
        rise=ease(f,8,66) if k=='moon' else int(k in ('peek','bis','ovation'))
        peek=ease(f,14,66) if k=='peek' else int(k in ('bis','ovation'))
        nod=pulse(f,88,25) if k=='ovation' else pulse(f,76,15) if k=='peek' else 0
        drop=ease(f,69,117) if k=='ovation' else 0
        # The paper moves on two vertical supports. Its bottom edge travels below stage.
        y=.18
        key(sky,f,location=(0,y,-.64*descend))
        pos=V((-.39,.57,1.54+.81*rise-.76*drop))
        key(moon,f,location=pos)
        key(star,f,location=pos+V((0,-.026,0)))
        key(wand,f,location=pos)
        bot=(.57,.96,-1.03+.60*peek-.075*nod-.46*drop)
        robot(r,f,bot,head=.13*math.sin(f*.068)*peek,nod=.12*nod,
              arms={'R':(pos+V((-.035,.013,-.56)),(-.82,-.38,.29))})
        for actor,sd,side in ((w,-1,'L'),(p,1,'R')):
            target_pt=(sd*2.15,y-.032,1.59-.64*descend)
            human(actor,f,(2.50*sd,.48,0),-.52*sd,(-.32,0,1.56+.75*rise),
                  {side:target(target_pt,(-sd,-.4,0),(0,1,0))},
                  lean=.24*descend+.08*nod,tilt=.09*sd*peek)
        if k=='peek':
            view((.04,-3.97,1.94),(.03,.27,1.98),49,.24)
        elif k=='moon':
            view((-.03,-4.25,1.82),(-.28,.39,1.79+.34*rise),44,.18)
        elif k=='ovation':
            view((.51,-3.12,1.76),(.14,.28,1.91-.28*drop),42,.18)
        else:
            view((-.32,-7.41,1.6),(0,.32,1.35),43,.41)

elif k in ('cheer','laugh'):
    rows_aisle()
    chair(.77,-2.90,turn=pi)
    d,=actors('D')
    for f in beat():
        c=clap(f,(9,27,45,63))
        if k=='cheer':
            a={s:target((.77-j*(.023+.18*(1-c)),-2.03,.96),(.28*j,.62,.75),(j,0,0))
               for s,j in [('L',1),('R',-1)]}
        else:
            a={'L':target((.55,-2.01,1.13),(-.09,.38,.9),amt=ease(f,2,18)),
               'R':target((1.03,-2.06,1.1),(.29,.64,.76),amt=ease(f,23,41))}
        human(d,f,(.77,-2.34,0),pi,(-.49+.96*u,.32,2),a,lean=.09*c,tilt=.19*math.sin(pi*u))
        if k=='laugh': count(d,'L')
        view((.94,-.49,1.34),(.77,-2.31,1.01),48,-.10)

elif k=='congrats':
    sky=paper_sky()
    sky.location.z=-.64
    r,d,pho,w,p=actors('RDFWP')
    moon=disk()
    star=sticker()
    chair(1.38,.35)
    walk=Stroll(pho,(-.77,-2.61,0),(-.98,-.84,0),1,.86)
    for f in beat():
        q=ease(f,2,54)
        nod=pulse(f,49,21)
        pos=V((1.1,-1.19,.84))
        key(moon,f,location=pos)
        key(star,f,location=pos+V((0,-.035,0)))
        girl(d,(1.1,-.9,0),(0,0,1.79),pos)
        spot=walk.at(f)[2]
        human(pho,f,spot,aim=(0,0,1.98),walk=walk,tilt=-.15*u)
        robot(r,f,(0,0,0),-.55*q,head=-.38,nod=.32+.32*nod)
        for h,sd in ((w,-1),(p,1)):
            human(h,f,(sd*2,.45,0),-.83*sd,(0,0,1.95),applause(1.7*sd,.05,1.26,clap(f,(11,31,51,71))))
        view((-.81,-5.56,1.35),(-.19,-.65,1.06),41,.84)

else:
    raise ValueError(k)
finish(env,people)
