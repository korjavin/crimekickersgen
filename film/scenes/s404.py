"""404. Primm forgets the others can't follow. The last unlocked door."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import kit,fx,hands,motion,things
from heroes import phoboman,primm,tiebi,windman,rtv02,lunchlady
from four_common import Board
from four_chase import cube,dot,finish,gallery,group,panel,start_scene,tiled_floor,V
from scene import ease,key,lerp,shot,steps
from two_common import parse,put,reach,span,stand,Stroll,where,WALK,RUN,look,X,Zt


def bathroom():
    tiled_floor(24,0,4,5)
    cube((24,1.005,1.47),(3.1,.1,2.95),'#a2ced4')
    for s in (-1,1):
        cube((24+s*1.41,.03,1.5),(.1,2.1,3),'#aedfd8')
    for i in range(-4,5):
        for j in range(4):
            cube((24+.31*i,.941,.16+.31*j),(.303,.02,.303),'#f4fcff',0)
    cube((23.42,.801,.86),(.52,.198,.42),'#fffcea')
    dot((23.42,.462,.282),(.302,.411,.212),'#fffcea')
    dot((23.42,.46,.44),(.265,.33,.109),'#dae1ec')
    dot((23.42,.46,.47),(.19,.254,.103),'#8094b6')
    cube((23.42,.489,.141),(.35,.326,.28),'#fffcea')
    cube((22.71,.19,.84),(.167,.276,.23),'#fffcea')
    cube((22.82,.19,.68),(.009,.17,.27),'#fffcea',.002)
    cube((24,.875,2.23),(1.54,.21,.076),'#a06b49')
    for i,c in enumerate(('#de5560','#92cfc9','#ffd878')):
        cube((23.48+.165*i,.844,2.36),(.123,.101,.21),c)
        cube((23.48+.165*i,.844,2.482),(.055,.058,.045),'#f4ffff')
    # The wall beside the lens shows the lock in profile.
    cube((25.27,-.67,1.178),(.102,1.54,2.32),'#8f4a31')
    cube((25.204,-.593,1.18),(.036,.349,.144),'#4d3c3b')
    cube((25.206,-.845,1.18),(.038,.081,.099),'#42322a')
    bolt=group('chase.bolt',lambda: (cube((0,0,0),(.03,.24,.048),'#ffc650'),
                                      dot((-.039,.062,0),(.046,.025,.026),'#ffe197')))
    return bolt


out,part,half,want=parse(sys.argv,('wall','escape'))
wall=part=='wall'
b=Board('404a','404c') if wall else Board('404d','404e')
frames=span(want,b.stop)
cam=start_scene(half)
if wall:
    gallery(-4,2,rail=-2.03)
    door=panel(1.92,1.96)
    panel(-2.08,1.96)
else:
    gallery(4,3,rail=-2.03)
    for j in (5.92,9.92):
        panel(j,1.96).rotation_euler.z=1.36
    last=panel(13.92,1.96)
    bolt=bathroom()
p,t,w,h=primm.build(),tiebi.build(),windman.build(),phoboman.build()
windman.hold(w)
ladle=lunchlady.ladle()
if wall:
    phase=fx.Phase(p)
    pr_walk=Stroll(p,(.118,-.12,0),(.118,2.845,0),5,.94)
    nose=Stroll(t,(-.63,.18,0),(-.082,1.78,0),67,.94)
    extras=(door,)
else:
    bot=rtv02.build()
    runners={x:Stroll(x,(7.24-.859*j,.14-.19*(j%2),0),(12.79-.81*j,1.55-.42*j,0),1,.75,RUN,t0=.3) for j,x in enumerate((h,t,w,p))}
    for walker in runners.values():
        walker.speed*=(walker.b-walker.a)/60
        walker.b=61
    gait=rtv02.Gait(bot,WALK)
    extras=(last,bolt,bot.rig)
snow=fx.Snow((0 if wall else 10,-1.25,0),(14,3,4),150,.009)
kit.clean_light()
for f in frames:
    n,u=b.cut(f)[-1],b.along(f)
    if wall:
        swing=-1.42*ease(f,149,186)
        key(door,f,rotation_euler=(0,0,swing))
        phase.at(f,ease(f,8,24)-ease(f,56,71))
    else:
        key(last,f,rotation_euler=(0,0,-1.4*ease(f,64,83)))
        lock=ease(f,93,111)
        key(bolt,f,location=(25.166,-.53-.199*lock,1.18))
        if n=='d':
            aa,rr=gait.at(.85+(f-1)/36)
            pos=(4.97-rr.y,-.92,.0)
            put(bot,f,aa,(rr.x,0,rr.z),pos,1.57)
        else:
            put(bot,f,bot.hang,V(),(0,0,-9),0)
        rtv02.scan(bot,f,glow=.96,spot=math.sin(.127*f))
    snow.at(f,.8)
    for hero in (t,w,p,h):
        if n in 'abc':
            if hero==p:
                if n!='c':
                    a,r,pos,turn=pr_walk.at(f)
                else:
                    pos=(.95+ease(f,145,185)*.12,2.7,.0)
                    turn=-.4+ease(f,145,182)*.15
                    wd=where(pos,turn)
                    a,r=stand(p,f,wd,(-.07,1.56,1.66),.133+.14*ease(f,173,186))
                    pt=where((1.92,1.96,0),swing)@V((-1.169,.126,1.16))
                    a=reach(p,f,a,r,wd,'R',pt,1-ease(f,172,184),way=(.42,-.8,-.25),palm=(-1,.18,0))
                    hands.shape(p,'R',hold=.79*(1-ease(f,172,184)))
            elif hero==t:
                a,r,pos,turn=nose.at(f)
                pos=V(pos)
                knock=ease(f,97,102)-ease(f,102,109)
                pos.y+=.078*knock-.22*ease(f,117,129)
                turn+=.326*ease(f,68,99)-1.12*ease(f,120,150)
                wd=where(pos,turn)
                a=look(t,a,r,wd,(.12+ease(f,119,150),2.52,1.66),.96)
                if f>=100:
                    a=reach(t,f,a,r,wd,'R',(.118,1.96,1.49),ease(f,104,121)-ease(f,132,147),way=(0,1,.21))
            else:
                pos,turn=((-2.01,.18,0),2.06) if hero==w else ((-1.11,-.72,0),2.44)
                wd=where(pos,turn)
                a,r=stand(hero,f,wd,(.1+.9*ease(f,140,165),1.81,1.54),.05+.14*ease(f,10,75))
        elif n=='d':
            a,r,pos,turn=runners[hero].at(f)
            turn+=1.18*ease(f,48,67)
            wd=where(pos,turn)
            if hero==h:
                handle=where((13.92,1.96,0),-1.4*ease(f,64,83))@V((-1.169,-.125,1.16))
                a=reach(h,f,a,r,wd,'L',handle,ease(f,49,63)-ease(f,68,79),way=(.23,1,.2))
            if hero==w:
                a=look(w,a,r,wd,(5,-.88,1.78),.7,1.33)
        else:
            pos,turn={t:((24.68,-.404,0),.56),h:((23.93,-.553,0),-.27),
                      w:((24.52,.411,0),-.4),p:((23.11,-.277,0),.298)}[hero]
            wd=where(pos,turn)
            focused=(25.14,-.663,1.18)
            aim=V(focused).lerp(V((24.32,-3,1.68)),ease(f,111,140))
            a,r=stand(hero,f,wd,aim,.038+.06*math.cos(.084*f),seed=turn)
            if hero==t:
                a=reach(t,f,a,r,wd,'L',V(bolt.location)+V((-.068,.051,0)),1-ease(f,125,149),way=(1,.07,-.12))
                hands.shape(t,'L',point=.87)
        if hero==w:
            a=windman.carry(w,a,.86,.22)
        if hero==h:
            a=motion.touch(h,f,a,r,'R',(-.496,-.31,.815),.83,(0,-1,.21))
            hands.shape(h,'R',hold=.98)
        m,wd=put(hero,f,a,r,pos,turn)
        if hero==h:
            mid=wd@(m['hand.R']@V((0,.079,0)))
            key(ladle,f,location=mid-V((0,0,.101)),rotation_euler=(.21,.038*math.sin(.113*f),turn))
    if n=='a':
        shot(cam,f,(3.12-2*u,-4.43,2.13),(-.38,.88,1.11),38+6*u)
    elif n=='b':
        shot(cam,f,(2.21,-.91+1.24*u,1.79),(-.17,1.228+.56*ease(f,82,103),1.51),36+22*u)
    elif n=='c':
        shot(cam,f,(-.13,-1.05+.36*u,1.61),(.93,2.34,1.52),50+6*u)
    elif n=='d':
        lead=runners[h].at(f)[2]
        shot(cam,f,(lead.x+1.92,-4.93,2.12),(lead.x-1.21+.99*ease(f,43,75),.527,1.21),33+5*u)
    else:
        if f<=112:
            shot(cam,f,(24.15,-1.98,1.43),(25.17,-.59-.15*lock,1.18),67)
        else:
            shot(cam,f,(23.96,-3.45-.49*u,1.61),(23.95,-.16,1.19),36+3*u)

if wall:
    steps(b.sounds,WALK,9,65,1,.94,loud=.22)
    b.sounds.extend([('board/fx/tap',103,.33),('board/fx/doors',154,.14)])
    h.face.set(1,calm=1)
    h.face.set(71,surprised=.8)
    h.face.set(170,calm=1)
else:
    steps(b.sounds,RUN,3,64,.3,.68,loud=.21)
    b.sounds.append(('board/fx/lock',103,.3))
    h.face.set(1,afraid=.89)
    h.face.set(85,surprised=.86,afraid=0)
finish(b,dict(P=p,M=t,F=h,W=w),frames,cam,out,want,ladle,*extras)
