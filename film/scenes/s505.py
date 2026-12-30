"""Encore. School magic act, disappearing fund, first and last audience handoff.
Run with -- OUT 505a [half] [frames].
"""
from pathlib import Path
import math
from math import pi, sin, cos
import sys
film=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(film),str(film/'scenes'),str(film/'board')]
from five_common import begin,speak
from five_magic import pinch, hanging_key, magician, chest, hat, envelope, GOLD, BLACK
from four_kitchen import box, egg, group, shot, pose, key, ease, motion, kit, V, render, Stroll, put, mat
from heroes import lunchlady, primm, daughter, windman
from five_audience import audience,parent
from s07_people import tips


args = list(sys.argv)
i = args.index('--')+2
if args[i]=='half':
    args[i:i+2]=args[i:i+2][::-1]
if args[i].startswith('s50'):
    args[i]=args[i][1:]
out,name,stop,frames,want,cam=begin(args)


def stage():
    box(0,.1,-.03,12,8,.06,'#ba6e43',0)
    box(0,1.35,1.7,12,.1,3.8,'*#0e1028',0)
    for i in range(50):
        egg((1.45*sin(i*8.13),1.27,1.18+1.15*cos(i*3.13)),(.011,.005,.011),'*#ffeeac',0)
    for s in (-1,1):
        for i in range(12):
            egg((s*(1.46+i*.19),.95,1.6),(.129,.128,2.4),('#aa2037','#841334')[i%2],0)


def hold(p,way=(0,-1,.1),palm=(0,0,1),curl=.45,t=1):
    return p,way,palm,curl,t


def ready(h,voice=True):
    if voice: speak(h,name)
    for a in (21,81,132): motion.blink(h.face,a)
    return h


def prop(o,f,p,angles=(0,0,0)):
    key(o,f,location=p,rotation_euler=angles)


def grip_point(hero,matrices,side):
    bones,world=matrices
    return tips(hero,world,bones,side)


def hat_centre(hero,matrices):
    return (grip_point(hero,matrices,'L')+grip_point(hero,matrices,'R'))*.5


def lock_key():
    def make():
        box(0,-.055,0,.014,.115,.014,GOLD,.001)
        box(.03,-.12,0,.062,.015,.013,GOLD,.001)
        egg((0,-.119,0),(.04,.009,.038),GOLD,.001)
        egg((0,-.127,0),(.018,.004,.018),BLACK,.001)
    return group('brass key',make)


if name=='505j':
    stage()
    m=ready(magician())
    for f in frames:
        up=ease(f,12,38)-ease(f,98,135)
        turn=.32*sin(f*.046)
        grips={k:hold((s*(.46-.18*up),-.32,1.17+.59*up+.047*sin(.15*f+s)),(s*.34,-.08,1),(0,-1,0),0) for k,s in [('L',1),('R',-1)]}
        pose(m,f,(0,0,0),turn*.45,(turn*3,-3,1.39),grips,tilt=.08*sin(.09*f))
        shot(cam,f,(.15,-3+.39*up,1.55),(0,0,1.59),60)


def wings(opened=False):
    from five_audience import rear
    leaves=rear(opened)
    box(0,2.1,-.05,9,8.2,.10,'#c27c46',0)
    for sign in (-1,1):
        box(sign*3.84,1.9,1.92,.1,8.65,4,'#e9b879',0)
        box(sign*3.78,1.9,.5,.05,8.65,1,'#184059',0)
        box(sign*3.74,1.9,1,.04,8.65,.035,GOLD,.001)
    if opened:
        from five_car import waiting_car
        waiting_car()
        box(0,11,-.06,50,12,.10,'#e1e9fa',0)
        box(0,15,2,50,.12,7,'#5e7497',0)
        for i in range(-9,10):
            box(i*1.3,14.9,1.7,.76,.14,1.53,'*#fbd298',0)
    return leaves

if name in ('505a','505i','505h'):
    stage()
    lady=ready(lunchlady.build(),False)
    m=ready(magician()) if name!='505h' else None
    trunk=chest(opened=name=='505a')
    coin=lock_key() if name=='505h' else hanging_key()
    env=envelope()
    if name=='505h':
        trunk.location=(0,.6,0)
        lid=next(x for x in trunk.children if x.name.startswith('chest lid'))
        for f in frames:
            key(lid,f,rotation_euler=(-1.72*(1-ease(f,1,16)),0,0))
            a=ease(f,17,38)
            b=ease(f,43,65)
            angle=1.57*sin(pi*b)
            p=(0,.20+.14*a,.645)
            prop(coin,f,p,(0,angle,0))
            prop(env,f,(.54,.12,1.08))
            glove=pose(lady,f,(.51,.3,-.48),-1.42,p,{'L':hold((-.018,p[1]-.10,.65),(-1,.03,-.12),(-.32*sin(angle),-.22,-1),.68)},lean=.24)
            # Macro insert. Track the rotating grip tab of the key exactly.
            tab=V((.028*cos(angle),p[1]-.129,p[2]+.025-.023*sin(angle)))
            key(lady.rig,f,location=V((.51,.3,-.48))+tab-grip_point(lady,glove,'L'))
            shot(cam,f,(-.48+.12*a,-.43,.85),(0,.265,.65),64)
    else:
        if name=='505a':
            next(x for x in trunk.children if x.name.startswith('chest lid')).rotation_euler.x=-2.46
        if name=='505i':
            leave=Stroll(lady,(-.51,.02,0),(-.51,-1.7,0),83,speed=.76)
        for f in frames:
            first=name=='505a'
            t=ease(f,12,56)
            release=ease(f,56,80)
            show=ease(f,1,24)
            spot=V((-.51,.02,0))
            base=None
            drift=ease(f,75,90) if not first else 0
            if not first and f>=83:
                a,r,spot,turn=leave.at(f)
                base=(a,r)
            prop(trunk,f,(-.22*drift,spot.y-(1.01 if first else .54),0))
            p=(.16-.245*t,-.34,1.37-.085*t) if first else (-.72,spot.y-.33,1.07)
            e=(-.58,-.34,1.15) if first else (-.24+.32*t+.025*release,-.32-.19*release,1.2+.22*release)
            ml=hold((.94,-.32,.95+.5*show),(1,0,.2),(0,0,1),0)
            mr=pinch((p[0]+.03-.068*t,p[1]-.027,p[2]-.054*t),(-1,0,-.15),.6,1-release) if first else pinch((e[0]+.012,e[1],e[2]-.04),(-1,0,.1),.55,t)
            # Stand close enough for both pairs of fingers to meet. Keep
            # the magician's feet behind the open lid during the key pass.
            step=V((-.085,.126,0)) if first else V((-.068,0,0))
            mr=(V(mr[0])+step,*mr[1:])
            mg=pose(m,f,V((.385,.045,0))+step,-.77 if first else -.09,(0,-3,1.12),{'L':ml,'R':mr},lean=.14*sin(t*pi),tilt=.085*sin(f*.096))
            targets={'L':pinch((p[0]+.022,p[1],p[2]),(1,0,.1),.57,t) if first else pinch((e[0]-.047,e[1],e[2]),(1,0,.1),.55,1-release),
                     'R':hold((e[0],e[1],e[2]-.04),(0,0,1),(0,1,0),.32) if first else pinch(p,(-1,0,0))}
            if drift:
                targets['L']=hold((-.30,spot.y-.32,.82),(0,-1,-1),(0,0,-1),.31,drift)
            cg=pose(lady,f,spot,.46*(1-drift),(.37,-.31-2*drift,1.2),targets,lean=.09*t,base=base)
            # Drive the little props with the posed fingertips, crossing over
            # while both hands have reached the same object.
            take=ease(f,55,58)
            if first:
                key_grip=grip_point(m,mg,'R').lerp(grip_point(lady,cg,'L'),take)
                prop(coin,f,key_grip)
                prop(env,f,grip_point(lady,cg,'R')+V((0,-.013,.028)))
            else:
                hand_a=grip_point(lady,cg,'L')+V((.056,-.014,-.033))
                hand_b=grip_point(m,mg,'R')-V((.056,.014,.033))
                prop(env,f,hand_a.lerp(hand_b,take))
                prop(coin,f,grip_point(lady,cg,'R'))
            if first: shot(cam,f,(0,-4.96+.20*t,2.46),(0,-.48,1.04),42)
            else: shot(cam,f,(.9*drift,-3.18+.36*t-2*drift,1.49+.54*drift),(0,-.24-.83*drift,1.39-.47*drift),42-10*drift)


def pedestal():
    box(0,-.47,.45,.32,.28,.90,'#57203f')
    box(0,-.47,.91,.66,.5,.035,GOLD,.002)
    box(0,-.47,.935,.66,.5,.015,'#9b2856',.001)

def scarf():
    # Narrow gold selvedge and folds cut across the light as the silk lifts.
    vertices, faces = [], []
    w,h=43,23
    for j in range(h):
        v=j/(h-1)
        for i in range(w):
            u=i/(w-1)
            y=(.009+.028*v)*sin(9*pi*u+v)+.013*sin(5*pi*u-2*v)
            z=.208-.414*v-.014*sin(3*pi*u)-.015*u*v
            vertices.append((.64*(u-.5)+.018*v*sin(4*pi*u),y,z))
            if i and j:
                a=j*w+i
                faces.append((a-1,a,a-w,a-w-1))
    o=kit.mesh('Silk', (vertices,faces),mat('#fff9dc'))
    o.data.materials.append(mat(GOLD))
    for poly in o.data.polygons:
        row,col=divmod(poly.index,w-1)
        if row in (1,h-3) or col in (1,w-3):
            poly.material_index=1
    o.shape_key_add(name='rest')
    wave=o.shape_key_add(name='lift')
    for idx,pt in enumerate(wave.data):
        v,u=divmod(idx,w)
        pt.co.y+=.043*(v/(h-1))**2*sin(.29*u+.31*v)
        pt.co.z+=.021*(v/(h-1))*sin(.26*u)
    return o,wave


if name in ('505c','505g','505d'):
    stage()
    m=ready(magician(),name!='505d')
    h=hat()
    pedestal()
    silk,wave=scarf()
    if name!='505g': red=envelope()
    if name=='505d':
        boy=ready(primm.build(),False)
        box(-.99,-.27,1.22,.04,1.44,2.44,BLACK)
    for f in frames:
        t=ease(f,4,50)
        reveal=name=='505g'
        key(wave,f,value=.5+.5*sin(.16*f))
        if reveal:
            loc=(0,-.47,1.175+.31*t)
            prop(silk,f,(-.01-.75*t,-.73+.25*t,1.31-.45*t+.48*sin(t*pi)),(.7*t,-.63*t,.18*t))
            targets={'L':hold((.172,-.47,loc[2]),(-1,0,0),(0,-sin(t*1.53),cos(t*1.53)),.23),'R':hold((-.29-.38*t,-.59+.27*t,1.50-.41*t),(-.32,0,-1),(0,-1,0),.7)}
        else:
            t=ease(f,12,76) if name=='505c' else 1
            env=(.26-.26*t,-.48,1.62-.32*t)
            prop(h,f,(0,-.47,1.175),(pi,0,0))
            targets={'L':hold((env[0]+.056,env[1],env[2]+.01),(-1,0,.3),(0,-1,0),.55),'R':hold((-.27,-.67,.982+.51*t),(0,-1,-.28),(0,0,-1),.56)}
        grips=pose(m,f,(0,0,0),0,(0,-2,1.39-.47*t+.5*reveal),targets,lean=.21*t*(not reveal))
        if reveal:
            # Keep all four finger pads on the crown side of the brim
            # while the audience looks into the tilted opening.
            bones,world=grips
            pads=[tips(m,world,bones,'L',n+'2.',n+'2.')
                  for n in ('index','middle','ring','pinky')]
            normal=V((0,-sin(t*1.53),cos(t*1.53)))
            edge=pads[1]+normal*(max((p-pads[1]).dot(normal) for p in pads)+.017)
            prop(h,f,edge-V((.132,0,0)),(pi+t*1.53,0,0))
        else:
            prop(red,f,grip_point(m,grips,'L')-V((.056,0,.01)))
            corner=grip_point(m,grips,'R')
            prop(silk,f,(corner.x+.27,-.744,corner.z-.19))
        if name=='505d':
            pose(boy,f,(-1.27+.26*ease(f,5,45),.60,0),1.01,(0,-.53,1.12),lean=.13)
            shot(cam,f,(.48,-1.02,1.67),(-1.08,.46,1.51),42+14*ease(f,2,65))
        else:
            shot(cam,f,(.17,-3.22+.33*t,1.48),(0,-.29,1.42),48)

if name in ('505e','505f'):
    # Look into the cylinder. The flap is hinged at its rear edge.
    stage()
    pedestal()
    h=hat(lined=False)
    h.location=(0,-.47,1.175)
    h.rotation_euler.x=pi
    red=envelope()
    disk=group('false bottom',lambda:egg((0,-.101,0),(.101,.101,.006),'#2d2941',0))
    m=ready(magician(),False)
    for f in frames:
        loading=name=='505e'
        drop=ease(f,7,67) if loading else 1
        close=0 if loading else ease(f,6,56)
        p=(0,-.47,1.30-.295*drop)
        prop(red,f,p,(-pi/2,0,0))
        prop(disk,f,(0,-.37,1.035),(-1.36*(1-close),0,0))
        press=(.04,-.37-.14*cos(1.36*(1-close)),1.045+.14*sin(1.36*(1-close)))
        target=(.03,-.456,p[2]+.009) if loading else press
        targets={'L':hold(target,(-.22,-.28,-1),(-1,0,0),.2,1-ease(f,64,92) if loading else 1),
                 'R':hold((-.15,-.49,1.177),(.5,-1,0),(0,0,-1),.61)}
        pose(m,f,(0,0,0),0,p,targets,lean=.51)
        shot(cam,f,(-.08,-.78+.18*drop,1.84),(0,-.47,1.08),69+10*close)

if name=='506c':
    stage()
    box(-1,.37,1.3,1.76,.05,2.6,'*#0e1028',0)
    box(-.12,.347,1.3,.018,.02,2.6,'#58477b',0)
    for i in range(24):
        egg((-.6+.38*sin(i*1.72),.329,1.19+.57*cos(i*2.7)),(.008,.003,.008),'*#ffeeab',0)
    boy=ready(primm.build(),False)
    girl=ready(daughter.build(),False)
    speak(boy,name)
    speak(girl,name,1)
    for f in frames:
        lift=ease(f,7,21)-ease(f,29,44)
        point=ease(f,31,44)
        pose(boy,f,(-.182,.51,0),.72,(.33,-.27,1.15),{
            'L':hold((.13,-.055,1.26+.26*lift),(.68,-.71,.12),(0,0,1),.12),
            'R':hold((-.17,-.05,1.11),(.9,-.25,0),(0,0,1),.08)},lean=.32)
        pose(girl,f,(.47,-.15,0),-.65+.65*point,(-.39,-.08-3*point,1.59),{
            'L':hold((.72,-.49,1.4),(.42,-.49,1),(0,-1,0),0,point)},lean=.14*point)
        girl.face.set(f,worried=.8)
        shot(cam,f,(.07,-2.62+.21*point,1.3),(.11,0,1.3),46)


def crowd(rows):
    return audience(skip={(r,s) for r in range(5) if r not in rows for s in (-3,-2,-1,1,2,3)})

if name=='505b':
    wings()
    trunk=chest()
    trunk.location=(-1.5,4.96,0)
    lady=ready(lunchlady.build(),False)
    wind=ready(windman.build(),False)
    coin=hanging_key()
    for f in frames:
        p=(-.82,5.32,1.08+.24*ease(f,5,50))
        cg=pose(lady,f,(-1.3,5.53,0),.7,(0,-2,1.5),{'L':pinch(p,(1,-.38,.16))})
        prop(coin,f,grip_point(lady,cg,'L'))
        pose(wind,f,(.95,5.15,0),-.27,(0,-2,1.6),tilt=.12*sin(f*.037))
        shot(cam,f,(0,2.1,1.42),(-.18-.26*ease(f,7,90),5.08,1.05),27)

if name in ('506a','506b','507e'):
    leaves=wings(name!='506a')
    last=name=='507e'
    first=name=='506a'
    m=ready(magician())
    if not first: lady=ready(lunchlady.build(),False)
    guests=crowd((4,) if last else (0,1,2,3,4))
    h=hat()
    if not first:
        trunk=chest()
        trunk.location=(-1.5,4.96,0)
        coin=hanging_key()
    if last:
        from four_kitchen import fan_at
        wind=ready(windman.build(),False)
        spin=windman.hold(wind)
        # The last parent pivots to meet the magician.
        actor=guests[4,1]
        actor.root.rotation_euler.z=-1.98
        actor.root.location.y=4.2
    elif first:
        actor=guests[0,1]
    else:
        ushers=[parent(12+i,standing=True,at=(x,5.84,0),turn=-1.24) for i,x in enumerate((1.32,1.95))]
        walk=Stroll(m,(0,-.57,0),(0,4.89,0),1,speed=1.07)
    for f in frames:
        t=ease(f,9,47)
        let=ease(f,48,70)
        if first:
            p=V((.38+.25*t+.27*let,-.44-.13*t+.18*let,1.36-.4*t+.1*let))
            # Support opposite edges from below. Withdraw outwards before
            # lowering the arms, once the parent has both hands on the rim.
            turn=1.83
            across=V((cos(turn),sin(turn),0))
            release=ease(f,56,74)
            held=pose(m,f,(-.047+.135*t,-.62,0),turn,(1.1,0,1.16),{
                k:hold(p+across*(s*(.154+.12*let))-V((0,0,.024+.08*let)),
                       -s*across,(0,0,1),.19,1-release)
                for k,s in [('L',1),('R',-1)]},lean=.52*t*(1-release))
            p=p.lerp(hat_centre(m,held)+V((0,0,.024)),1-ease(f,45,52))
            prop(h,f,p,(pi,0,0))
            for s in (-1,1):
                rim=p+V((.108*s,.093,0))
                local=actor.root.rotation_euler.to_matrix().inverted()@(rim-actor.root.location)
                tip=V((-.08+s*.07,-.29,.82)).lerp(local,t)
                actor.arm(f,s,(s*.237,-.13,.728),tip+V((.05,.095,-.055)),tip)
            shot(cam,f,(1.31,-3.12+.32*t,1.53),(.48,-.41,1.39-.23*t),34+9*t)
        elif last:
            fan_at(wind,spin,f,(.47,8.48,0),-.20,(0,5.08,1.34),0,0)
            cg=pose(lady,f,(-1.3,5.53,0),.7,(0,4.4,1.38),{'L':pinch((-.82,5.32,1.23),(1,-.38,.16))})
            prop(coin,f,grip_point(lady,cg,'L'))
            p=V((.84-.35*t-.36*let,4.54+.05*let,1.0+.082*t+.138*let))
            turn=.72-.46*let
            across=V((cos(turn),sin(turn),0))
            held=pose(m,f,(0,5.08,0),turn,(p.x,4.07,1.2),{
                k:hold(p+across*(s*.157)-V((0,0,.024)),-s*across,(0,0,1),.19,t)
                for k,s in [('L',1),('R',-1)]},lean=.25*t*(1-let))
            p=p.lerp(hat_centre(m,held)+V((0,0,.024)),ease(f,42,49))
            prop(h,f,p,(pi,0,turn))
            for s in (-1,1):
                delta=p+V((s*.083,-.12,0))-actor.root.location
                tip=(actor.root.rotation_euler.to_matrix().inverted() @ delta).lerp(V((.09*s,-.2,.62)),let)
                actor.arm(f,s,(s*.25,-.11,.79),tip+V((.02,.08,-.09)),tip)
            shot(cam,f,(-1.22,3.23,1.64),(.4,4.71,1.38),33)
        else:
            opening=ease(f,45,91)
            for s,leaf in zip((-1,1),leaves):
                key(leaf,f,rotation_euler=(0,0,-s*1.45*opening))
            for i,usher in enumerate(ushers):
                indicate=ease(f,20+9*i,51+9*i)
                usher.arm(f,-1,(-.23,-.16,1.1),(-.32,-.33,1.02+.32*indicate),(-.41,-.46,.98+.4*indicate))
                key(usher.head,f,rotation_euler=(.13*sin(f*.14),0,.68*(1-indicate)))
            cg=pose(lady,f,(-1.3,5.53,0),.7,(0,4.4,1.38),{'L':pinch((-.82,5.32,1.23),(1,-.38,.16))})
            prop(coin,f,grip_point(lady,cg,'L'))
            a,r,at,turn=walk.at(f)
            put(m,f,a,r,at,turn)
            y=4*(f-1)/(stop-1)
            p=V((.70+.18*math.exp(-y*6),y-.16,1.04+.095*sin(y*pi)**2))
            prop(h,f,p,(pi,.1*sin(y*pi),0))
            for i in range(5):
                actor=guests[i,1]
                dist=y-i
                weight=1-ease(abs(dist),.56,.94)
                turn=-.14-weight*(.78+.49*dist)
                key(actor.root,f,rotation_euler=(0,0,turn))
                key(actor.head,f,rotation_euler=(.26*weight,0,-.13*weight))
                for side in (-1,1):
                    rim=p+V((.092,-.10*side,.0))
                    local=actor.root.rotation_euler.to_matrix().inverted()@(rim-actor.root.location)
                    touch=weight*(1-ease(side*dist,.05,.46))
                    tip=V((.12*side,-.28,.6)).lerp(local,touch)
                    elbow=(.25*side,-.11,.75+.08*touch)
                    wrist=tip+(V(elbow)-tip).normalized()*.124
                    actor.arm(f,side,elbow,wrist,tip)
            shot(cam,f,(2.3,-1.7,3.4),(.19,.62+2.42*ease(f,2,stop),.91),29)

if name in ('506d','506e'):
    from five_audience import rear
    from five_car import waiting_car,driver,drive
    rear(opened=True)
    box(0,2,-.05,9,9,.10,'#c27c46',0)
    box(0,11,-.06,50,12,.10,'#e1e9fa',0)
    box(0,15,2,50,.12,7,'#5e7497',0)
    for i in range(-9,10):
        box(i*1.3,14.9,1.7,.76,.14,1.53,'*#fbd298',0)
    wind=ready(windman.build(),False)
    car=waiting_car(driver=False)
    guy=ready(driver(),False)
    guy.rig.parent=car
    if name=='506d': speak(guy,name)
    else:
        walk=Stroll(wind,(.51,5.26,0),(0,8.48,0),4)
        windman.hold(wind)
    for f in frames:
        drive(guy,f,aim=(-3.6,-4,1.6))
        if name=='506d':
            listen=ease(f,23,56)
            pose(wind,f,(.68,5.53,0),-1.72,(.64-.5*listen,5.31+2.8*listen,1.54),tilt=-.2*listen)
            if f<45:
                shot(cam,f,(-.63,3.54+.43*listen,1.61),(.25,6.11,1.48),39)
            else:
                shot(cam,f,(-.22,6.47+.45*ease(f,45,96),1.69),(-.14,10.68,.87),34)
        else:
            a,r,at,turn=walk.at(f)
            put(wind,f,windman.carry(wind,a,1,0),r,at,turn-3.1*ease(f,walk.b-7,walk.b+7))
            shot(cam,f,(-.22,3.18+1.95*ease(f,6,69),1.31),(.08,7,1.2),30)

if name=='506d':
    from scene import jumps
    jumps(cam,cam.data)
kit.clean_light()
render(out,stop,[],want)
