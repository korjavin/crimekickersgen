"""406. One foot off the ground. A lucky catch and an extraordinarily short search."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
from mathutils import Matrix,Vector as V
import kit,fx,hands,motion
from heroes import phoboman,primm,tiebi,windman,rtv02,lunchlady
from four_common import Board
from four_chase import cube,dot,finish,gallery,group,panel,start_scene,drawer,fridge,stride,line
from four_kitchen import kitchen
from scene import ease,key,shot,steps
from s07_people import seated
from s304_merge import metal
from two_common import parse,put,reach,span,stand,where,WALK,RUN,look,X,Zt
from four_chase import pedal
from sets import harbour
pi=math.pi
off=V((0,0,-12))


def beret(t,f,a,r,amount=1):
    for k,s in [('R',-1),('L',1)]:
        a=motion.touch(t,f,a,r,k,V(r)+V((s*.186,-.094,1.818)),amount,(-.32*s,.05,1))
    return a


def run(out,half,want):
    b=Board('406a','406c')
    frames=span(want,b.stop)
    cam=start_scene(half)
    gallery(-4,5,rail=-2.13)
    for i in range(-1,4):
        panel(4*i+1.92,1.96).rotation_euler.z=1.39 if i==3 else 0
    for i in range(3):
        tray=drawer()
        tray.location=(.69+1.47*i,(-.79,.874,-.86)[i],.01)
        tray.rotation_euler.z=.53*i
    spoon=group('floor.spoon',lambda: (dot((0,0,0),(.049,.029,.008),'#9dabbf'),
                                     cube((.115,0,0),(.186,.017,.012),'#a6b0bd')))
    spoon.location=(13.232,-.146,.014)
    spoon.rotation_euler.z=-.31
    p,t,w,h=primm.build(),tiebi.build(),windman.build(),phoboman.build()
    windman.hold(w)
    ladle=lunchlady.ladle()
    bot=rtv02.build()
    frost=fx.Frost(h,icicles=14)
    snow=fx.Snow((6,-1.23,0),(20,2.4,3.8),244,.01)
    gust=fx.Wind(fx.stream([(12.07,.05,.106),(13,.11,.08),(13.51,.7,.41),(13.35,2.7,.91)],count=3,spread=.065),.007,1.77)
    first={actor:stride(actor,(x,y,0),(end,y,0),1,73,True) for actor,x,y,end in
           ((h,-.4,.04,4.81),(t,.75,-.473,6.69),(p,1.48,.693,7.53),(w,2.54,.051,8.55))}
    second={actor:stride(actor,(5.2,y,0),(13.04,y,0),73,168,True)
            for actor,y in ((t,-.622),(p,.782),(h,.08))}
    for walk in [*first.values(),*second.values()]:
        walk.go=False
        walk.stop=False
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f)[-1],b.along(f)
        small=ease(f,178,205)
        blown=ease(f,242,264)
        frost.at(f,.3+.44*ease(f,65,161))
        snow.at(f,.61-.58*small)
        gust.at(f,ease(f,231,249))
        pos=V((13.713,.207,.788*(1-ease(f,171,192))))
        put(bot,f,bot.hang,V(),pos if n=='c' else off,-1.13)
        rtv02.scan(bot,f,glow=1,spot=math.sin(.1*f))
        center=second[t].at(f)[2].x
        lift=ease(f,75,95)-ease(f,153,170)
        for actor in (w,p,t,h):
            size=1
            if n=='a':
                a,r,at,ang=first[actor].at(f)
                if actor in (p,t):
                    a=look(actor,a,r,where(at,ang),first[h].at(f)[2]+V((0,0,1.1)),ease(f,33,65),1.44)
                if actor==h:
                    at.y+=.331*math.sin(.128*f)
            elif n=='b' and actor!=w:
                # The legs keep sprinting after both helpers lift him clear.
                a,r,at,ang=second[actor].at(f)
                at.x=center
                if actor!=h:
                    s=1 if actor==p else -1
                    target=(center+.062,.08+s*.225,.633+.411*lift)
                    a=reach(actor,f,a,r,where(at,ang),'R' if s>0 else 'L',target,way=(.35,-s,.12))
                    a=look(actor,a,r,where(at,ang),(center+.16,.08,1.35),.71,1.14)
                else:
                    at.z=lift*(.402+.032*math.sin(f*.45))
                    a,r=motion.mix(h,(a,r),(motion.idle(h,f,f/24),V()),ease(f,136,157))
                    a=motion.touch(h,f,a,r,'L',(.438,-.134,.93),.94,(.9,-.08,.3))
            elif n=='c' and actor==t:
                size=1-.93*small
                at=(13.061+.36*blown,.032+1.36*blown,.641*blown)
                ang=.52-.86*small+5*blown
                a,r=stand(t,f,where(at,ang,size),(13.75,.12,1.86),-.19)
                a=beret(t,f,a,r,ease(f,178,200))
            else:
                at,ang,a,r=off,0,motion.idle(actor,f,f/24),V()
            if actor==w:
                a=windman.carry(w,a,.86,.22)
            if actor==h:
                a=motion.touch(h,f,a,r,'R',(-.34,-.468,.828),.89,(0,-1,.21))
                hands.shape(h,'R',hold=.98)
            m,wd=put(actor,f,a,r,at,ang,size)
            if actor==h:
                mid=wd@(m['hand.R']@V((0,.079,0)))
                tilt=.16+.96*lift
                key(ladle,f,location=mid-Zt(ang)@V((0,-.094*math.sin(tilt),.094*math.cos(tilt))),rotation_euler=(tilt,0,ang))
        if n=='a':
            x=first[h].at(f)[2].x
            shot(cam,f,(x+2.93,-6.27,2.57),(x+1.61,.14,1.032),35)
        elif n=='b':
            shot(cam,f,(center+4.12,-.294,1.08-.69*u),(center,.08,1.027-.17*u),36+3*u)
        else:
            d=ease(f,177,212)
            shot(cam,f,(13.15,-3.84+3.209*d,.91-.848*d),(13.19,.023,.97-.862*d+.143*blown),37+7*d)
    steps(b.sounds,RUN,1,160,.3,.76,loud=.23)
    h.face.set(1,afraid=.75)
    h.face.set(91,surprised=.85)
    finish(b,dict(P=p,F=h,W=w,M=t),frames,cam,out,want,bot.rig,ladle)


def catch(out,half,want):
    b=Board('406d','406e')
    frames=span(want,b.stop)
    cam=start_scene(half)
    kitchen()
    h,w,t=phoboman.build(),windman.build(),tiebi.build()
    rotor=windman.hold(w)
    ladle=lunchlady.ladle()
    frost=fx.Frost(h,icicles=18)
    gust=fx.Wind(fx.stream([(-1.36,-.38,1.05),(-.86,-.56,.84),(-.52,-.65,1.24),(.2,-.63,1.01),(1.72,-.871,1.61)],count=4,spread=.104),.009,1.92)
    kit.clean_light()
    for f in frames:
        sweep=ease(f,8,34)
        flight=ease(f,15,66)
        tuck=ease(f,70,111)
        absorb=math.sin(pi*ease(f,65,79))
        gust.at(f,sweep-ease(f,46,74))
        frost.at(f,.69)
        wp=(-1.321,.122,0)
        wt=.52+.84*sweep
        a,r=stand(w,f,where(wp,wt),(.35,-.65,.913),.074+.15*sweep)
        a=windman.carry(w,a,1,.05)
        put(w,f,a,r,wp,wt)
        key(rotor,f,rotation_euler=(0,29*sweep,0))
        hp=(.624,0,0)
        ht=-.21
        wd=where(hp,ht)
        a,r=stand(h,f,wd,(-.78+.823*flight,-.65,.912-.21*tuck),.155-.144*tuck)
        a=motion.touch(h,f,a,r,'R',(-.558+.129*tuck,-.462+.263*tuck,.72-.068*absorb-.068*tuck),1,(.4,-.92,.1))
        hands.shape(h,'R',hold=.98)
        a=motion.touch(h,f,a,r,'L',(.112,-.397,.776),tuck,(-.91,.16,.37))
        hands.shape(h,'L',hold=.3*tuck)
        m,wd=put(h,f,a,r,hp,ht)
        grip=wd@(m['hand.R']@V((0,.079,0)))
        along=V((.874,-.485+.012*tuck,.186-.184*tuck)).normalized()
        side=along.cross(V((0,0,1))).normalized()
        rot=Matrix((side,along.cross(side),along)).transposed()
        origin=grip-rot@V((0,0,.146))
        bowl=origin+rot@V((0,-.055*1.6,.394*1.6))
        key(ladle,f,location=origin,rotation_euler=rot.to_euler(),scale=(1.6,)*3)
        tiny=bowl+V((-1.625*(1-flight),0,-.044+.542*math.sin(pi*flight)))
        a,r=seated(t,motion.idle(t,f,f/24),seat=0)
        a=beret(t,f,a,r,1-.64*ease(f,119,145))
        a=look(t,a,r,where(tiny,.32,.073),(.66,0,1.142),ease(f,104,144),1.04)
        put(t,f,a,r,tiny,.32+(1-flight)*2*pi,.073)
        if f<=84:
            d=ease(f,22,82)
            shot(cam,f,(-.197,-4.143+2.036*d,1.398),V((-.232,-.24,1.019)).lerp(bowl,d),36+7*d)
        else:
            shot(cam,f,bowl+V((.102,-.628+.111*ease(f,121,160),.158)),bowl+V((0,0,.011)),54)
    h.face.set(1,surprised=1)
    h.face.set(82,surprised=0,calm=.86)
    t.face.set(121,smile=0)
    t.face.set(154,smile=1)
    finish(b,dict(F=h,M=t,W=w),frames,cam,out,want,rotor,ladle)


def search(out,half,want):
    b=Board('406f','406i')
    frames=span(want,b.stop)
    cam=start_scene(half)
    # Leave an uninterrupted patch of wall for the double take.
    cube((0,0,-.076),(12,8,.15),'#eedeca')
    cube((0,1.56,2),(12,.12,4),'#98d7bc')
    cube((0,1.44,.09),(12,.083,.18),'#f8f6df')
    for i in range(-9,10):
        cube((i*.6,0,-.001),(.009,8,.003),'#c1aa91',0)
    cube((2.46,1.424,1.223),(1.593,.126,2.447),'#ae6038')
    cube((2.46,1.312,1.172),(1.384,.119,2.344),'#ffdfae')
    panel(3.12,1.187).rotation_euler.z=1.35
    plaque,button=pedal()
    plaque.location=(1.433,1.393,1.38)
    button.location=(1.433,1.225,.083)
    cube((.25,1.466,1.38),(.142,.075,.142),'#fffbdd')
    line([(.25,1.41,1.38),(.223,1.255,1.153),(.296,1.246,.837),(.206,1.247,.58)],.016,'#3b3e50')
    cube((.206,1.247,.54),(.092,.066,.094),'#3b3e50')
    for dx in (-.023,.023):
        cube((.206+dx,1.247,.475),(.011,.013,.055),'#a2bddc')
    ice=fridge()
    tray=drawer()
    def vegetable():
        dot((0,0,0),(.054,.178,.048),'#ff7719')
        for s in (-1,1):
            line([(0,.143,0),(.023*s,.19,.018),(.055*s,.218,.048)],.018,'#58ae45')
    carrot=group('chase.carrot',vegetable)
    noodle=line([(-.61,-.226,1.193),(-.555,-.23,1.159),(-.521,-.24,1.092),
                 (-.454,-.239,1.02),(-.389,-.228,1.021),(-.384,-.215,1.062),
                 (-.444,-.21,1.077),(-.451,-.211,1.039)],.013,'#ffbe36')
    # Coil around the horizontal rail z=1.04, pivot at the cheek.
    for vertex in noodle.data.vertices:
        vertex.co-=V((-.61,-.226,1.193))
    p,w,h=primm.build(),windman.build(),phoboman.build()
    windman.hold(w)
    bot=rtv02.build()
    gait=rtv02.Gait(bot,WALK)
    frost=fx.Frost(h,icicles=18)
    walkers={who:stride(who,(-.16,y,0),(-3.85,y,0),124,196) for who,y in ((p,-.869),(w,.817))}
    # Same hinges and pedals as in 408.
    gallery(15.74,3,y=1,rail=None)
    for x in (17.66,21.66,25.66):
        panel(x,.966).rotation_euler.z=-1.29
    green,shoe=pedal(11)
    green.location=(17.96,.779,1.38)
    white,foot=pedal()
    white.location=(21.96,.779,1.38)
    foot.location=(21.96,.77,.0925)
    for x in (17.96,21.96):
        cube((x,.963,1.38),(.165,.08,.428),'#588477')
        cube((x,.77,.017),(.409,.353,.034),'#3b3043')
    other=harbour.still(bot,'chase.second',.07,bot.hang)
    snow=fx.Snow((20,-1.23,0),(12,2.4,3.8),174,.01)
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f)[-1],b.along(f)
        roll=walkers[p].at(f)[2].x+.16
        press=ease(f,267,278)
        key(green,f,rotation_euler=(0,0,pi*ease(f,271,286)))
        key(shoe,f,location=(17.96,.77,.0925-.06*press))
        key(other,f,location=(26.067-2.59*ease(f,282,353),-.25,.031*abs(math.sin(.19*f))),rotation_euler=(0,0,-1.57))
        snow.at(f,.52)
        key(ice,f,location=(roll,0,0),rotation_euler=(0,0,pi/2))
        warm=ease(f,29,79)
        key(noodle,f,location=(roll-.61,-.226,1.193),scale=(.14+.86*warm,)*3)
        frost.at(f,.76-.31*warm)
        ht=.971
        hp=(roll-.744-.076*(1-ease(f,1,25)),-.021,.014*math.sin(.31*f)*ease(f,123,136))
        a,r=stand(h,f,where(hp,ht),(roll-.401,-.251,.89),.103)
        for k,s in [('L',1),('R',-1)]:
            a=motion.touch(h,f,a,r,k,(s*.063,-.342,.635),1,(-s,-.06,.023))
            hands.shape(h,k,hold=.66)
        put(h,f,a,r,hp,ht)
        h.face.set(f,sad=.84-.49*warm,blink=.841*warm)
        for actor,s in ((p,-1),(w,1)):
            a,r,at,ang=walkers[actor].at(f)
            ang=-pi/2-s*.599
            wd=where(at,ang)
            a=look(actor,a,r,wd,(1.28,-.091,1.132),.68,1.22)
            if actor==w:
                a=windman.carry(w,a,.95,.1)
            for k,dx in (('L',-.183),('R',.183)):
                if actor==w and k=='R':
                    continue
                a=reach(actor,f,a,r,wd,k,(roll+dx,.404*s,1.173),way=(-.088,-s,.106))
            put(actor,f,a,r,off if n=='f' else at,ang)
        pull=ease(f,82,117)
        push=ease(f,199,223)+.39*ease(f,236,249)
        inspect=ease(f,118,143)-ease(f,162,183)
        traypos=V((.129+.591*pull-.384*push,0,.159+.291*pull-.174*push))
        key(tray,f,location=traypos,rotation_euler=(0,0,pi/2))
        cp=traypos+V((.107,0,.236+.361*inspect))
        key(carrot,f,location=cp,rotation_euler=(.63*inspect,0,.172*inspect))
        if n=='i':
            a,r=gait.at(.935+max(0,f-280)/31)
            turn=-pi+.97*ease(f,274,295)
            pos=(17.907-2.201*ease(f,277,348),.221-.833*ease(f,274,300),0)
            put(bot,f,a,(r.x,0,r.z),pos,turn)
        else:
            bp=(1.467,0,0)
            turn=-pi/2
            wd=where(bp,turn)
            blink=ease(f,241,261)
            r=V((0,.121,-.343+.182*blink))
            a=dict(bot.hang,spine=X(.51-.33*blink),chest=X(.979-.59*blink),
                   head=X(.29-.46*blink),**motion.planted(bot,r))
            for k,s in [('L',-1),('R',1)]:
                goal=traypos+V((.264,s*.266,.187))
                if k=='R':
                    goal=goal.lerp(cp,ease(f,104,121)-ease(f,181,193))
                a=metal(bot,f,a,r,k,wd.inverted()@goal,(.13*s,-1,-.38),(.79*s,0,-.54),grip=.33)
            put(bot,f,a,r,bp,turn)
        rtv02.scan(bot,f,glow=1,spot=.82*math.sin(.137*f))
        if n=='f':
            d=ease(f,19,78)
            shot(cam,f,(-1.61+.82*d,-1.582+.679*d,1.194),(-.694+.206*d,-.177,1.074),46+25*d)
        elif n=='g':
            d=ease(f,106,191)
            shot(cam,f,(-.29-1.11*d,-4.01-2.042*d,1.842),(-.063-1.136*d,.09,1.002),37)
        elif n=='h':
            d=ease(f,220,257)
            shot(cam,f,(.441-.94*d,-2.16-2.88*d,.649+.963*d),(.654,.017,.508+.585*d),46-9*d)
        else:
            d=ease(f,278,338)
            shot(cam,f,(19.15+.66*d,-3.69-3.49*d,1.61),(17.629+2.35*d,.44,1.156),46-12*d)
    steps(b.sounds,WALK,281,344,.93,.75,loud=.37)
    finish(b,dict(P=p,F=h,W=w),frames,cam,out,want,ice,carrot,tray,bot.rig,noodle,other,green,shoe)


if __name__=='__main__':
    out,part,half,want=parse(sys.argv,('run','catch','fridge'))
    {'run':run,'catch':catch,'fridge':search}[part](out,half,want)
