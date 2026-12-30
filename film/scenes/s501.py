"""Part Five, school lobby, parked car and greeting. One shot per invocation."""
import math
from math import sin, cos, pi
from pathlib import Path
import sys
film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film),str(film/'scenes'),str(film/'board')]
from five_common import begin, speak
from five_magic import magician, hat, envelope, turned
from five_audience import parent, orb, SKIN
from five_car import getaway, driver, drive
from four_kitchen import box, egg, letters, group, kit, mat, pose, moods, motion, key, shot, jumps, render, ease, Stroll, V, seated
from heroes import daughter, lunchlady, tiebi

if sys.argv[sys.argv.index("--")+2].startswith("p5"):
    sys.argv[sys.argv.index("--")+2] = sys.argv[sys.argv.index("--")+2][1:]
out,name,stop,frames,want,cam = begin(sys.argv)
cream, gold, dark, ruby = '*#fff0c1','#ffbc39','#29243f','#b62a40'
wood = '#b46642'
e = ease


def label(txt,p,w,c=cream):
    o=letters('sign',txt,w,c,depth=.001,slant=0)
    o.location=p
    return o


def foyer():
    box(0,1.96,1.71,12,.12,3.8,'#f2ba7c')
    box(0,1.83,.56,12,.1,1.13,'#295361')
    box(0,1.75,1.14,12,.06,.044,'#f9b53a')
    for j in range(-10,11):
        box(j*.265,1.767,.55,.014,.025,1.1,'#213e4d',0)
    for i in range(-9,6):
        box(0,.35*i,-.041,12,.348,.082,('#b66941','#c7824d','#cb854d')[i%3],.001)
    for x in (-1.9,1.9):
        box(x,1.7,1.91,.73,.11,1.36,dark)
        box(x,1.634,1.91,.64,.04,1.25,'*#b4e8ff')
        box(x,1.6,1.91,.039,.03,1.27,dark)
        box(x,1.6,1.91,.65,.03,.046,dark)
    if name.startswith('501'):
        box(0,1.57,2.1,2.8,.12,.43,ruby)
        label('HOT SCHOOL LUNCHES',(0,1.5,2.1),2.52)
    else:
        for i in range(-10,11):
            egg((i*.13,1.51,1.53),(.09,.083,2.12),('#0c454f','#18776f')[i%2],0)
        box(0,1.34,2.29,2.67,.1,.4,dark)
        label('TALENT SHOW',(0,1.275,2.29),2.1)


def tabletop():
    box(0,-.015,.38,1.93,.55,.76,ruby)
    box(0,-.014,.77,2,.61,.038,'#fabe90')
    for i in range(-9,10):
        box(.1*i,-.294,.381,.037,.006,.764,'#cf4858',0)
    box(0,-.298,.693,1.93,.006,.032,gold,0)


def amount(v):
    def make():
        box(0,0,0,.795,.04,.235,dark,.006)
        box(0,-.025,0,.76,.019,.196,'*#fff1c8',.002)
        label(v,(0,-.039,0),.67,'*#263a52')
    return group('sum',make,(.55,-.164,.918))


def note(printed=True):
    def make():
        box(0,0,0,.163,.002,.081,'#a4d5a5',.001)
        box(0,-.0017,0,.153,.001,.071,'#456761',0)
        box(0,-.0025,0,.148,.0005,.064,'*#bde6aa',0)
        if printed:
            label('20 000',(0,-.004,0),.12,'*#173c3d')
    return group('banknote',make)


def cashbox():
    for x in (-.66,-.32):
        for y in (-.164,.086):
            box(x,y,.919,.015,.015,.26,dark,.001)
    for y in (-.134,.056):
        box(-.49,y,1.06,.36,.076,.021,'#358373',.002)
    for x in (-.644,-.336):
        box(x,-.039,1.06,.05,.12,.021,'#358373',.002)
    box(-.49,-.039,.818,.36,.26,.045,dark,.002)
    for i in range(7):
        o=note(False)
        o.location=(-.575+.078*(i%3),-.032+.019*cos(i),.847+.012*i)
        o.rotation_euler=(-pi/2,.016*i,.25*sin(i))


def bell():
    def make():
        turned('brass',[(0,-.152),(.067,-.152),(.069,-.143),(.045,-.125),(.035,-.086),(.014,-.073),(0,-.073)],gold)
        egg((0,0,-.018),(.016,.016,.063),wood)
        egg((0,0,-.154),(.016,.016,.015),dark)
    return group('bell',make)


def lobby():
    foyer()
    tabletop()
    if name=='501d':
        def flags():
            for i in range(-9,10):
                x=i*.194
                z=.036*abs(i)
                box(x,0,z,.199,.009,.009,gold,0)
                kit.slab('flag',[(x-.085,z),(x,z-.14),(x+.085,z)],(-.01,.002),mat((ruby, gold, '#288882')[i%3]),.001)
        garland=group('bunting',flags)
        dad=tiebi.build()
        moods(dad.face)
        motion.blink(dad.face,26)
        kit.clean_light()
        for f in frames:
            rise=e(f,12,53)
            size=1+.48*rise
            key(garland,f,location=(-.99,-.358,max(2.093,1.779*size)),
                rotation_euler=(0,.06*sin(f*.38)*e(f,19,40),0))
            pose(dad,f,(-1.061,-.19,0),1.07,(.05,-.51,1.18+1.57*e(f,29,44)),size=size,tilt=-.1)
            dad.face.set(f,smile=1-.71*rise,laugh=.6*rise)
            shot(cam,f,(-.48,-2.17-.53*f/stop,1.34),(-1.06,-.18,1.578*size),42)
        return
    if name=='501e':
        draw_sun(daughter.build())
        return
    b=bell()
    cashbox()
    old=amount('980 000 Ft')
    new=amount('1 000 000 Ft')
    cash=note()
    kid=daughter.build()
    girl=(.027,.399,0)
    lad = name in ('501b','501c')
    if lad:
        dad=tiebi.build()
        moods(dad.face)
        motion.blink(dad.face,22)
    else:
        dad=parent(6,standing=True,at=(-.99,-.151,0),turn=pi/2)
        for i in range(3):
            parent(7+i,standing=True,at=(-1.51-.43*i,.16+.15*i,0),turn=1.1)
    if name in ('501b','501c'):
        speak(kid,name)
    wallet=group('wallet',lambda:box(0,0,0,.205,.037,.105,'#563339',.004))
    cook=lunchlady.build() if name!='501b' else None
    motion.blink(kid.face,53)
    if cook:
        motion.blink(cook.face,32)
    kit.clean_light()
    for f in frames:
        u=f/stop
        start = name=='501a'
        paid=(e(f,34,44) if name=='501c' else 0)
        top=1.25+.038*sin(.18*f)
        ring=sin(f*.58)*(e(f,34,41)-e(f,70,80)) if name!='501b' else .14
        grip=(.185,.146,top-.12+.038*ring)
        key(b,f,location=grip,rotation_euler=(0,.63*ring,0))
        key(old,f,location=(.55,-.164,.918 if paid<.5 else -2))
        key(new,f,location=(.55,-.164,.918 if paid>=.5 else -2))
        pose(kid,f,girl,-.43,(-.98,-.3,1.52+.47*paid),
             {'L':(grip,(0,-1,.29),(-1,0,0),.92)},tilt=.12*sin(5*u))
        kid.face.set(f,happy=.58+.38*paid,amazed=.08*(1-paid))
        if cook:
            pose(cook,f,(.66,.57,0),-.35,(-.43,0,1.1+.49*e(f,37,63)),
            {'R':((.53,.031,.995+.048*paid),(0,-1,-.2),(1,0,0),.28)},lean=.11)
        pull=e(f,29,79) if name=='501b' else 1
        drop=e(f,13,35) if not name=='501b' else 0
        fall=e(f,33,45) if not name=='501b' else 0
        x=-.735+.245*pull
        z=1.206+.159*pull-.211*drop-.176*fall
        paper=(x,-.039-.236*(1-pull),z)
        key(cash,f,location=paper,rotation_euler=(-1.54*fall,0,0))
        if not lad:
            dad.arm(f,-1,(.032,-.232,1.24),(.108,-.318,z+.05+.217*fall),(.111,-.477,z+.028+.22*fall))
            key(dad.head,f,rotation_euler=(.29-.14*drop,0,-.39))
        else:
            happy=e(f,42,70) if name=='501c' else 0
            spot=(-1.061,-.19,0)
            key(wallet,f,location=(-.735,-.313,1.165) if name=='501b' else (0,0,-2))
            target=(x-.024,paper[1]-.006,z+.016+.28*fall)
            targets={'L':(target,(1,0,-.2),(0,-1,0),.48,1-e(f,35,62) if name=='501c' else 1)}
            if name=='501b':
                targets['R']=((-.688,-.345,1.16),(1,0,.2),(0,1,0),.43)
            pose(dad,f,spot,1.07,(-.46 if happy<.5 else 0,.01,1.18),targets,lean=.122*(1-happy),tilt=-.1*happy)
            dad.face.set(f,smile=happy,sad=.56*(1-happy))
        if start:
            key(wallet,f,location=(0,0,-2))
            shot(cam,f,(0,-4.32+.25*u,1.70),(-.18,.06,1.33),39)
        elif name=='501b':
            shot(cam,f,(-.58,-2.36+.095*u,1.58),(-.55,0,1.37),48)
        elif name=='501c':
            shot(cam,f,(-.04,-3.04-.64*paid,1.41),(-.22+.12*paid,0,1.145),46)



def draw_sun(kid):
    env=envelope()
    env.location=(0,.067,.799)
    env.rotation_euler.x=-pi/2
    env.scale=(1.74,)*3
    cash=note()
    cash.location=(-.144,.063,.796)
    cash.rotation_euler.x=-pi/2
    dots=[o for o in env.children if 'oval' in o.name and 'ink' not in o.name]
    def marker():
        turned('nib',[(0,0),(.004,.001),(.009,.017),(0,.017)],gold)
        turned('grip',[(0,.017),(.012,.017),(.012,.16),(0,.16)],'#fda718')
        turned('cap',[(0,.15),(.013,.15),(.013,.17),(0,.17)],'#48375d')
    pen=group('gold marker',marker)
    kit.clean_light()
    for f in frames:
        u=e(f,1,84)
        a=2*pi*u
        p=(.057*cos(a),.067+.057*sin(a),.812)

        for o in dots:
            x,y,z=o.data.vertices[0].co
            show=math.hypot(x,z)<.03 or (math.atan2(z,x)%(2*pi))<=a
            key(o,f,scale=(1 if show else .0001,)*3)
        bones,world=pose(kid,f,(.122,.41,0),-.27,p,
            {'R':((p[0],p[1],.855),(0,-1,-.28),(1,0,0),.99)},lean=.32)
        thumb=world @ bones['thumb2.R'].translation
        index=world @ bones['index2.R'].translation
        axis=thumb.lerp(index,.5)-V(p)
        key(pen,f,location=p,rotation_euler=axis.to_track_quat('Z','Y').to_euler())
        shot(cam,f,(0,-.61,.80+.74+.25*u),(0,.068,.8),68)



def street():
    box(0,0,-.085,20,19,.17,'#e1e9fa')
    box(0,4.4,1.8,20,.75,4.9,'#b67253')
    for s in range(-5,6):
        x=s*1.445
        box(x,3.966,1.74,.94,.13,1.49,dark)
        box(x,3.89,1.74,.86,.05,1.41,'*#fff1c8')
        box(x,3.84,1.74,.048,.03,1.44,dark)
        box(x,3.84,1.74,.91,.03,.048,dark)
        box(x,3.82,1.01,1.09,.21,.091,'#e5e9f4')
        egg((x,3.84,.076),(1.2,.51,.21),'#f4f4ff',0)
    egg((0,.15,.003),(1.46,2.52,.008),'#7483a8',0)


def crooked():
    street()
    getaway(driver=False)
    guy=driver()
    motion.blink(guy.face,49)
    man=magician(street=name!='501h',worn=name=='501h')
    motion.blink(man.face,33)
    if name=='501f':
        for i in range(6):
            speak(man if i%2 else guy,name,i)
        def poster():
            box(0,0,0,.316,.012,.191,'*#fff6ca',.003)
            label('SCHOOL LUNCHES',(0,-.012,.052),.28,dark)
            label('1 000 000 Ft',(0,-.012,-.025),.286,ruby)
        ad=group('poster',poster)
    elif name=='501h':
        speak(man,name)
        steps=Stroll(man,(-1.22,-.13,0),(-1.48,-1.69,0),38,speed=.77)
    else:
        def costume():
            box(0,0,-.044,.57,.399,.085,'#2c1930')
            box(0,0,.006,.541,.387,.019,'#6524ac')
            h=hat()
            h.location=(-.097,0,.015)
            for s in (-1,1):
                x=.162+s*.041
                egg((x,.016,.034),(.036,.054,.019),'#ffefe7',.001)
                for j in range(4):
                    egg((x+.015*(j-1.5),-.052,.033),(.008,.04,.011),'#ffefe7',.001)
                egg((x+s*.031,.014,.038),(.018,.021,.017),'#ffefe7',.001)
            for i in range(4):
                egg((.039+i*.054,.155,.026),(.019,.019,.005),gold,.001)
        group('wardrobe',costume,(-.393,-.392,.685))
        for x in (-.672,-.114):
            box(x,-.392,.808,.013,.401,.271,'#38243a')
        for y in (-.586,-.19):
            box(-.393,y,.808,.57,.013,.271,'#38243a')
        lid=group('case lid',lambda:box(0,-.2,.013,.57,.401,.034,'#38243a'),(-.393,-.192,.947))
    kit.clean_light()
    for f in frames:
        u=f/stop
        laugh=e(f,stop-19,stop-4) if name=='501f' else 1-e(f,11,45)
        drive(guy,f,(-.415,-.33,1.22) if name!='501h' else (-1.6,-.46,1.51),laugh)
        if name=='501h':
            a,r,p,t=steps.at(f)
            pose(man,f,p,t,(.42,-.49,1.32) if f<32 else (-1.88,-4,1.55),base=(a,r))
            follow=e(f,35,90)
            shot(cam,f,(-1.61-.36*follow,-5.47-.43*follow,1.14),
                 (-.58-.23*follow,-.37-.47*follow,1.09+.13*follow),40)
            continue
        base=seated(man,motion.idle(man,f,f/24),.423)
        base[1].z+=.021*math.sin(f*.58)*laugh
        look=e(f,14,39)
        if name=='501f':
            paper=(-.396,-.547,1.011+.062*look)
            key(ad,f,location=paper,rotation_euler=(-.09,.074*sin(.11*f),0))
            pose(man,f,(-.421,-.106,0),0,(-.35+.81*look,-.33,1.04+.29*look),
                 {q:((paper[0]+s*.138,paper[1],paper[2]),(0,-1,.3),(-s,0,0),.66)
                  for s,q in ((1,'L'),(-1,'R'))},base=base)
            shot(cam,f,(-.095,-2.36+.19*u,1.251),(-.06,-.13,1.257),48)
        else:
            lift=e(f,21,54)
            key(lid,f,rotation_euler=(-1.51*lift,0,0))
            pose(man,f,(-.421,-.106,0),0,(-.413,-.43,.93),
                 {'L':((-.19,-.192-.39*cos(1.51*lift),.95+.39*sin(1.51*lift)),(0,-1,-.28),(0,0,-1),.63)},base=base)
            if f<22:
                shot(cam,f,(-.095,-2.17,1.251),(-.06,-.13,1.257),48)
            else:
                shot(cam,f,(-.39,-.638,1.379),(-.39,-.382,.793),27+3*lift)



def greeting():
    foyer()
    man=magician(worn=name!='502c')
    motion.blink(man.face,34)
    if name=='502a':
        cook=lunchlady.build()
        kid=daughter.build()
        env=envelope()
        speak(man,name)
        motion.blink(kid.face,14)
        kit.clean_light()
        for f in frames:
            u=e(f,16,73)
            p=(.246,.025,1.08+.085*u)
            key(env,f,location=p,rotation_euler=(0,.137*u,.18))
            pose(cook,f,(.488,.423,0),-.35,(-.31,-.42,1.01+.8*u),
                 {'R':((p[0]+.054,p[1],p[2]),(0,-1,.27),(1,0,0),.61)})
            pose(kid,f,(-.132,-.13,0),.37,(.29,-.39,p[2]),tilt=.071*u)
            pose(man,f,(-.42,.66,0),.50,p,lean=.317*u,tilt=-.075*u)
            shot(cam,f,(.19,-3.62+.31*u,1.42),(.005,.15,1.42),45)
        return
    links=[]
    def watch():
        egg((0,0,0),(.031,.01,.031),gold,.001)
        egg((0,-.011,0),(.024,.002,.024),'*#fff9dc',.001)
        box(0,-.015,.009,.002,.003,.018,dark,0)
        box(.006,-.015,0,.012,.003,.002,dark,0)
        for side in (-1,1):
            for i in range(5):
                link=group('bracelet',lambda:box(0,0,0,.031,.009,.0125,gold,.0006))
                links.append((link,side,.031+.012*i))
    loot=group('gold watch',watch)
    cap=hat(lined=False) if name=='502c' else None
    if name=='502b':
        papa=parent(0,standing=True,at=(.491,-.161,0),turn=-pi/2)
        mama=parent(1,standing=True,at=(.758,.296,0),turn=-1.24)
        wrist=orb(papa.root,(-.172,-.332,1.18),(.036,.039,.037),SKIN[0])
    else:
        wallet=group('wallet',lambda:box(0,0,0,.134,.029,.079,'#994b39',.002))
        wallet.location=(.05,-.247,1.028)
        cap.location=(.05,-.20,1.135)
        box(.05,-.167,1.015,.15,.008,.18,'#543148',.002)
        cap.rotation_euler.x=-pi
    kit.clean_light()
    for f in frames:
        u=f/stop
        # A hinged bracelet hugging the wrist. The links unfurl after release.
        release=e(f,52,66) if name=='502b' else 1
        for link,side,s in links:
            arc=s/.048
            y=(1-release)*.046*(1-cos(arc))
            z=(1-release)*.046*sin(arc)+release*s
            key(link,f,location=(0,y,side*z),rotation_euler=(-side*arc*(1-release),0,0))
        if name=='502b':
            reach=e(f,1,25)
            shake=.039*sin((f-24)*.45)*(e(f,19,25)-e(f,59,68))
            lift=e(f,53,76)
            z=1.13+.055*reach+shake
            key(wrist,f,location=(-.172,-.332,z))
            papa.arm(f,-1,(-.184,-.146,1.079),(-.172,-.332,z),(-.17,-.482,z))
            key(papa.head,f,rotation_euler=(-.09+.056*sin(6*u),0,.29))
            key(mama.head,f,rotation_euler=(.063*sin(5*u),0,-.17))
            gold_at=(.159-.248*lift,-.031-.118*lift,z+.003+.055*lift)
            key(loot,f,location=gold_at,rotation_euler=(0,.65*lift,0))
            pose(man,f,(-.384,.109,0),1.424,(.46,-.21,1.53),{
                'R':((.102,.003,z),(1,.05,0),(0,1,.1),.57,reach),
                'L':((gold_at[0]+.038+.024*lift,gold_at[1]-.024,gold_at[2]+.063),(.76,-.60,-.28),(-.2,.06,-1),.63,e(f,16,46))},lean=.18*reach)
            if f<37:
                shot(cam,f,(.01,-3.16+.38*u,1.449),(0,0,1.42),45)
            else:
                shot(cam,f,(.014,-.922+.203*u,1.49),(.061-.069*lift,-.024,1.182),56)
        else:
            # Let the upper bracelet follow the glove, then release it
            # just inside the hat. Six frames of free fall onto the lining.
            lower=e(f,7,43)
            pull=e(f,47,63)
            tip=(.052,-.217,1.289-.136*lower+.212*pull)
            bones,world=pose(man,f,(-.103,.184,0),.255,(.06,-.31,1.028),{
                'L':(tip,(.045,-.18,-1),(0,-1,.18),.87-.73*pull),
                'R':((-.098,-.191,1.123),(0,-1,.2),(1,0,0),.59)},lean=.172)
            mid=world @ bones['middle2.L'].translation
            angle=.34
            held=mid-V((.066*sin(angle),.004,.066*cos(angle)))
            fall=min(1,max(0,(f-43)/6))**2
            key(loot,f,location=held.lerp(V((.036,-.207,1.011)),fall),rotation_euler=(.12,angle,0))
            shot(cam,f,(.048,-.928,1.82-.053*u),(.05,-.20,1.182-.056*lower),58)

if name.startswith('502'):
    greeting()
elif name in ('501f','501g','501h'):
    crooked()
elif name.startswith('501'):
    lobby()
jumps(cam,cam.data)
render(out,stop,[],want)
