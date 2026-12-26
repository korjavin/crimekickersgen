"""405. The machine notices the effect of a bag of peas and spreads the news."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import bpy,fx,hands,kit,motion
from heroes import children,phoboman,primm,rtv02,tiebi
from four_common import Board
from four_chase import cube,cuckoo,dot,finish,fridge,group,line,start_scene,tiled_floor,stride,V
from scene import ease,key,lerp,shot,steps,jumps,render
from sets.vehicles import letters
from sets import harbour
from spark import Spark
from s304_merge import metal
from two_common import parse,put,reach,span,stand,Stroll,where,WALK,RUN,look,X,Zt


def shutters():
    for k in (-1,1):
        cube((k*.408,0,0),(.058,.041,1.565),'#af6542')
        cube((0,0,k*.759),(.86,.041,.046),'#af6542')
    cube((0,.012,0),(.795,.018,1.48),'#9bd4ee')
    cube((0,-.013,.16),(.793,.035,.038),'#fbefe0')


def apartment():
    tiled_floor(0,0,11,6)
    cube((0,2.185,1.65),(10,.13,3.3),'#98d7bc')
    cube((.262,2.06,1.735),(1.834,.084,1.73),'#e2f5ff')
    cube((.262,1.961,.875),(2.03,.313,.104),'#fef5e6')
    sash=[group('chase.sash',shutters,(.26+i*.436,1.969,1.739)) for i in (-1,1)]
    for x in (-4.2,-3.61,-1.23,-.637,-.04,.55,1.14,1.73,2.32,2.91,3.5,4.09):
        cube((x,1.765,.432),(.584,.62,.856),'#31745b')
        cube((x,1.442,.434),(.529,.028,.75),'#71c6a9')
        cube((x,1.413,.31),(.455,.027,.421),'#95d4b8')
        dot((x,1.381,.694),(.032,.026,.031),'#eba23c')
        cube((x,1.719,.871),(.587,.75,.062),'#c88655')
        if x>1.3 or x< -1.2:
            cube((x,1.864,2.07),(.58,.47,1.09),'#387552')
            cube((x,1.621,2.07),(.528,.029,.98),'#79c8a9')
            dot((x+.164,1.58,1.746),(.034,.033,.031),'#f5c46a')
            for j in range(3):
                cube((x,2.09,1.013+j*.19),(.581,.05,.183),'#fff4d8')
    for x in (1.21,1.46,1.71):
        dot((x,1.702,1.009),(.094,.09,.097),'#fff1c8')
        cube((x,1.715,1.11),(.133,.14,.037),'#cc3728')
    # Tall oven with a top-hinged hatch. The robot can lean in at standing height.
    cube((-2.35,1.686,1.18),(1.68,.78,2.36),'#e6e2d6')
    cube((-2.35,1.284,1.61),(1.41,.054,1.09),'#242339')
    cube((-2.35,1.224,1.56),(1.274,.036,.876),'#4a2d32')
    for x in (-2.96,-2.61,-2.26,-1.91):
        dot((x,1.249,.91),(.089,.061,.089),'#3a3541')
    cube((-2.35,.93,2.138),(1.422,.73,.079),'#495266')
    cube((-2.35,.558,2.176),(1.326,.054,.053),'#d0e0df')
    cube((-2.35,1.285,.446),(1.39,.037,.58),'#bdb7ad')
    door=group('chase.freezer',lambda: (cube((0,-.399,0),(.064,.808,.56),'#ffffee'),
                    cube((-.067,-.707,-.184),(.045,.15,.056),'#515567')),(2.07,.407,1.647))
    root=fridge()
    root.location=(2.51,0,0)
    root.rotation_euler.z=-math.pi/2
    cube((2.06,0,.733),(.065,.818,1.3),'#f0ece1')
    for j in range(4):
        dot((2.02,.16-.06*j,1.073+.124*math.sin(4*j)),(.014,.042,.041),('#ae4e38','#5069c3','#8dce44','#e1b543')[j])
    return sash,door


def packets():
    def pack():
        cube((0,0,0),(.262,.069,.286),'#119c49',.006)
        for z in (-.148,.148):
            cube((0,0,z),(.273,.056,.03),'#c6eb4b')
        letters('chase.peas','PEAS',.228,'*#fff9ce',.004,slant=0).location=(0,-.039,.061)
        for i in range(-1,2):
            dot((i*.069,-.041,-.053+.008*i*i),(.034,.018,.034),'#b4e45a')
    return group('chase.packet',pack)


def facades(robot):
    # Three corresponding windows and three white freezers, unfolding in sequence.
    cube((15,1.828,1.6),(14,.1,3.6),'#ffcf91')
    cube((15,.714,-.072),(14,2.64,.144),'#dfd7c6')
    copy=harbour.still(robot,'chase.searcher',.07,robot.hang)
    result=[]
    for i in range(3):
        x=11+i*4
        cube((x,1.704,1.4),(3.64,.128,2.767),'#98d7bc')
        cube((x,-.273,.426),(4,.17,.851),'#f6ba80')
        cube((x,-.369,.866),(4,.286,.07),'#fffae7')
        for side in (-1,1):
            cube((x+1.9*side,.0,1.42),(.234,.603,2.911),'#ffd9a3')
        cube((x,-.12,2.774),(4,.388,.152),'#fbe3c2')
        cube((x+.93,.9,1.046),(.764,.578,2.091),'#fdfbef')
        cube((x+.93,.594,1.394),(.635,.056,.796),'#83abc2')
        door=group('chase.white',lambda:cube((.37,0,0),(.748,.092,.89),'#fffcec'),(x+.556,.55,1.405))
        o=copy if not i else copy.copy()
        if i: bpy.context.collection.objects.link(o)
        o.location=(x-.323,.601,.0)
        sash=[group('chase.panel',shutters,(x+j*.92,-.247,1.786)) for j in (-1,1)]
        for s in sash:
            s.scale=(2.07,1.1,1.168)
        result.append((o,door,sash))
    return result


def peas(out,half,want):
    b=Board('405a','405d')
    frames=span(want,b.stop)
    cam=start_scene(half)
    sashes,door=apartment()
    packet=packets()
    trails=[dot((0,0,0),(.108,.077,.003),'#94cae9',0) for _ in range(10)]
    loose=[dot((0,0,0),(.021,)*3,'#8ad240',.001) for _ in range(12)]
    p,t,h,bot=primm.build(),tiebi.build(),phoboman.build(),rtv02.build()
    resident=children._figure('resident',children.ADULT,'#eeb78a','#4b303a','#ffd934','#e77339','#4e3443','bob','coat',adult=True)
    frost=fx.Frost(h,icicles=20)
    wind=fx.Wind(fx.stream([(-.14,1.8,1.46),(.26,1.07,1.2),(1.15,.22,1.08),(1.61,-.68,1.21)],count=3,spread=.14),.012,1.31)
    snow=fx.Snow((.433,.2,0),(2.6,2.4,2.4),172,.012,wind=(.79,-.56))
    spark=Spark([(-2.35+4.1*u,.375+.65*u,2.24+.54*math.sin(math.pi*u)) for u in [i/48 for i in range(49)]],.018)
    kit.clean_light()
    crossing=stride(h,(-3.87,-.66,0),(1.51,-.47,0),3,127)
    lead=stride(t,(-2.93,-1.15,0),(4,-1.15,0),1,111)
    back=stride(t,(4,-1.15,0),(1.97,-1.229,0),252,295,True)
    onward=stride(t,(1.97,-1.229,0),(5,-1.23,0),323,373,True)
    release=stride(p,(-3.35,.312,0),(-3.14,-.96,0),61,103)
    assist=stride(p,(-3.14,-.96,0),(.865,-.55,0),108,221)
    carry=stride(p,(.865,-.55,0),(1.19,-3.98,0),324,390,True)
    for f in frames:
        n=b.cut(f)[-1]
        u=b.along(f)
        open_win=ease(f,115,143)
        gust=ease(f,128,143)
        pull=ease(f,164,188)
        cold=ease(f,201,246)
        for i,sash in enumerate(sashes):
            key(sash,f,location=(.26+(2*i-1)*(.436+.78*open_win),1.969,1.739))
        key(door,f,rotation_euler=(0,0,-1.49*pull))
        aim=V((.28-1.11*ease(f,89,116)+2.21*ease(f,142,172),1.44,.2+1.43*ease(f,97,125)))
        pos=(-.708,1.009,0)
        wd=where(pos,2.51)
        a,r=stand(resident,f,wd,aim,.16)
        a=reach(resident,f,a,r,wd,'R',(-.136-.75*open_win,1.93,1.47),ease(f,90,116)-ease(f,132,147),way=(0,1,.2))
        put(resident,f,a,r,pos,2.51)
        motion_pose=1-ease(f,93,123)
        rotation=math.pi*motion_pose+1.09*(1-motion_pose)
        pos=(-2.35,.322,0)
        r=V((0,.135*motion_pose,-.214*motion_pose))
        a=dict(bot.hang,**motion.planted(bot,r))
        a['spine']=X(.45*motion_pose)
        a['chest']=X(.78*motion_pose)
        a['head']=Zt(-.61*ease(f,340,364)+1.2*ease(f,364,378))@X(.47+.57*motion_pose-.45*ease(f,249,289))
        put(bot,f,a,r,pos,rotation)
        rtv02.scan(bot,f,glow=1,spot=math.sin(.114*f),point=ease(f,328,374))
        for i,step in enumerate(trails):
            x=-3.27+i*.468
            key(step,f,location=(x,-.61+.083*(-1)**i,.005),scale=(ease(f,15+i*10,20+i*10),)*3)
        # A corner catches on the edge of the shelf, then the bag drops under gravity.
        drop=max(0,min(1,(f-185)/18))
        bag=V((2.232-.623*drop,-.213-.63*drop,1.593+.021*drop-.743*drop**2))
        if f>=203:
            bag.z+=.049*math.sin(math.pi*ease(f,203,214))
        remove=ease(f,298,317)
        bag+=V((.33,-.46,.149))*remove
        key(packet,f,location=bag,rotation_euler=(.11,.63*math.sin(drop*math.pi)+.21*remove,-1.47*(1-drop)))
        for i,pea in enumerate(loose):
            age=min(1,max(0,(f-203-i%3)/30))
            alpha=math.tau*i/len(loose)
            key(pea,f,location=(1.61+1.086*age*math.cos(alpha),-.85+.98*age*math.sin(alpha),
                                .98-.951*age+.48*math.sin(math.pi*age)),scale=(ease(f,202,206),)*3)
        sneeze=ease(f,143,156)-ease(f,156,163)
        draw=ease(f,121,152)
        lift=ease(f,312,331)
        carry_a,carry_r,pp,pturn=carry.at(f)
        a,r,pos,turn=crossing.at(f)
        turn*=1-.975*draw
        if f>=127:
            a,r=stand(h,f,where(pos,turn),(1.801,-.91,1.502),.021+.17*sneeze)
            a['head']=X(.49*sneeze-.248*ease(f,171,192)+.39*ease(f,193,213))
            knob=V(door.location)+Zt(-1.49*pull)@V((-.067,-.707,-.184))
            a=reach(h,f,a,r,where(pos,turn),'L',knob,ease(f,143,165)-ease(f,169,179),way=(1,.2,1))
            for k,side in (('L',1),('R',-1)):
                a=motion.touch(h,f,a,r,k,(side*.51,-.224,1.047),ease(f,179,198)-.67*ease(f,203,249),(side*.2,-.25,1))
                hands.shape(h,k,open=.95)
        pos=V(pos)+pp-V((.865,-.55,0))
        pos.z+=lift*(.385+.024*math.sin(.39*f))
        put(h,f,a,r,pos,turn)
        h.face.set(f,afraid=draw*.78*(1-cold),surprised=.86*cold,slosh=-sneeze)
        frost.at(f,.72*cold-.29*lift)
        # The packet follows Tiebi's palm once it clears the helmet.
        a,r,tp,tt=(lead if f<252 else back if f<323 else onward).at(f)
        if 288<=f<325:
            tt=-1.24
            a,r=stand(t,f,where(tp,tt),bag,.323)
        if f>=280:
            grip=ease(f,282,296)
            tip=bag+V((.09,0,0))
            if f>=323:
                tip=V(tp)+V((.079,-.282,1.05))
            a=reach(t,f,a,r,where(tp,tt),'R',tip,grip,way=(-1,.15,-.15))
            hands.shape(t,'R',hold=grip)
        m,wd=put(t,f,a,r,tp,tt)
        if f>=316:
            hand=wd@(m['hand.R']@V((0,.088,0)))
            key(packet,f,location=bag.lerp(hand+V((-.07,-.009,-.058)),ease(f,316,324)))
        if f<108:
            a,r,at,ang=release.at(f)
            ang=1.647*(1-ease(f,54,76))+ang*ease(f,54,76)
            a=reach(p,f,a,r,where(at,ang),'R',(-2.971,.549,2.119),1-ease(f,45,65),way=(.36,.1,1))
        else:
            a,r,at,ang=assist.at(f) if f<324 else (carry_a,carry_r,pp,pturn)
            ang=ang*(1-ease(f,212,231))+.621*(ease(f,212,231)-ease(f,308,329)) if f<324 else pturn
            grip=ease(f,281,308)
            target=pos+V((-.26,0,.625))
            if 231<=f<324:
                a,r=stand(p,f,where(at,ang),target,.12+.38*grip-.29*lift)
                r.z-=.23*grip*(1-lift)
                a.update(motion.planted(p,r))
            a=reach(p,f,a,r,where(at,ang),'L',target,grip,way=(.72,.38,.1),palm=(0,0,1))
            hands.shape(p,'L',hold=.67*grip)
        put(p,f,a,r,at,ang)
        snow.at(f,.92*gust)
        wind.at(f,1.0*gust*(1-ease(f,237,251)))
        if n=='a':
            shot(cam,f,(-4.42+4.83*u,-5.43,1.614),(-2.5+2.55*u,-.095,1.12),35)
        elif n=='b':
            if f<124:
                shot(cam,f,(-1.33,-3.61,1.085),(-2.05,.26,1.54-.57*ease(f,100,124)),41)
            else:
                shot(cam,f,(-.113+1.334*ease(f,126,189),-4.483,1.497),(.766+.905*ease(f,125,190),.123,1.245),34+19*ease(f,144,192))
        elif n=='c':
            shot(cam,f,(1.071-.43*u,-2.841-.36*u,1.34),(1.53,-.42,1.201-.188*drop),49)
        elif f<354:
            shot(cam,f,(.66,-4.24,1.36),(.94+.677*u,-.637,1.087),39)
        else:
            shot(cam,f,(-.36,-4.48,2.126),(-2.21+1.398*ease(f,369,396),.323,1.661+.554*ease(f,373,396)),48)
        spark.at(f,ease(f,372,403),cam,ease(f,380,412),ease(f,369,373))
    steps(b.sounds,WALK,7,93,1,1.12,loud=.17)
    b.sounds.extend([('board/fx/slap',203,.29),('board/fx/spark',374,.26)])
    finish(b,dict(P=p,F=h,M=t),frames,cam,out,want,bot.rig,door,packet,resident.rig)


def alarm(out,half,want):
    b=Board('405e','405f')
    frames=span(want,b.stop)
    cam=start_scene(half)
    bot=rtv02.build()
    windows=facades(bot)
    # A distant spark lands, then shutters and freezer doors open from left to right.
    spark=Spark([(5.248+5.429*i/42,.283,2.189+1.48*math.sin((42-i)/27)) for i in range(43)],.039)
    snow=fx.Snow((15,-.87,0),(13,1.134,4.2),330,.014,wind=(.597,.146))
    case,bird,hatch=cuckoo()
    case.location=(24,.72,1.72)
    cube((24,.784,1.46),(3.812,.134,3.126),'#98d7bc')
    cube((23.127,.615,2.35),(.471,.142,.625),'#588477')
    cube((23.127,.526,2.35),(.406,.041,.556),'#ffecc5')
    cube((24,.706,1.068),(2,.052,.082),'#fff4d6')
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f)[-1],b.along(f)
        for i,(o,door,sash) in enumerate(windows):
            at=26+17*i
            open_win=ease(f,at,at+16)
            x=11+i*4
            key(o,f,rotation_euler=(0,0,.965*ease(f,at+15,at+27)))
            for side,pane in zip((-1,1),sash):
                key(pane,f,location=(x+side*(.91+.91*open_win),-.247,1.786),
                    rotation_euler=(0,0,-side*1.537*open_win))
            key(door,f,rotation_euler=(0,0,-1.308*ease(f,at+24,at+42)))
        pop=ease(f,131,150)
        attack=max(0,math.sin((f-145)*math.pi/14)) if 145<=f<=187 else 0
        key(hatch,f,rotation_euler=(0,0,1.83*ease(f,122,136)))
        key(bird,f,location=(0,.042-.31*pop-.115*attack,.24),rotation_euler=(.28*attack,0,0))
        # Near the clock, the robot presents its visor to the inquisitive bird.
        loc=V((24,-.161-.132*attack,0))
        a=dict(bot.hang,head=X(.231*attack),chest=X(.11-.14*attack))
        W=where(loc,math.pi)
        target=V(hatch.location)+V(case.location)+Zt(hatch.rotation_euler.z)@V((-.131,-.016,0))
        a=metal(bot,f,a,V(),'R',W.inverted()@target,(.81,-.42,.3),(-.21,-.61,-1),index=True,much=1-ease(f,134,148))
        put(bot,f,a,V(),loc,math.pi)
        rtv02.scan(bot,f,glow=1-.612*attack,spot=.554*math.sin(.162*f))
        if n=='e':
            x=ease(f,8,90)
            shot(cam,f,(9.41+4.4*x,-5.36-6.57*x,1.754+1.413*x),(9.312+5.622*x,.14,2.243-.77*x),36)
        else:
            shot(cam,f,(22.071+.471*u,-.556,1.986),(24,.26,1.932),54)
        spark.at(f,ease(f,1,29),cam,ease(f,9,38),1-ease(f,26,32))
        snow.at(f,ease(f,19,88))
    jumps(cam,cam.data,bot.rig,hatch,bird)
    render(out,b.stop,b.sounds,want)


if __name__=='__main__':
    out,part,half,want=parse(sys.argv,('peas','alarm'))
    (peas if part=='peas' else alarm)(out,half,want)
