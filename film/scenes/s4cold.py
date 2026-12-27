"""Fifteen storyboard poses. Use the same sash, hand position and framing for the thaw."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_kitchen import (kit, fx, phoboman, tiebi, rtv02, children, V, pose, box,
                          group, egg, kitchen, potato, tray, ivory, brass, pi, math, off,
                          parse, span, put, where, key, shot, jumps, render, X, Zt)
from four_chase import line, fridge
from s304_merge import metal
from spark import Spark

out, _, half, want = parse(sys.argv)
stage = kit.stage(bg='#ffd9b2')
if half:
    stage.render.resolution_percentage = 50
kit.sun((.45,.64,-.83),2.45)
cam = kit.camera((0,-4,1),(0,0,1))
kitchen()
# A casement over the worktop. The blue crosspiece slides to reveal the street.
box(0,1.08,1.76,1.86,.11,1.69,'#7c4132')
box(0,1.01,1.76,1.74,.06,1.56,'*#99c3e4')
for i in range(7):
    x = -.72+.24*i
    z = 1.14+.15*((i*13)%4)
    box(x,.961,z-.27,.24,.02,.58,'#b36a53')
    box(x,.95,z+.02,.24,.024,.036,ivory)
    for k in (-1,1):
        box(x+k*.053,.936,z-.11,.048,.018,.11,brass if (i+k)%3 else '#7c93c2')
for i in range(62):
    egg((-.81+(i*.251)%1.62,.92,1.024+(i*.343)%1.48),(.011,.005,.011),'*#e4faff',0)
box(0,.962,.932,1.99,.39,.083,'#cb743d')
def pane():
    box(0,0,0,.81,.019,1.52,'#94bfdf')
    for s in (-1,1):
        box(.406*s,-.02,0,.061,.084,1.58,ivory)
        box(0,-.02,.755*s,.84,.084,.068,ivory)
        box(.327*s,-.093,-.126,.031,.061,.216,'#64372d')
    box(0,-.018,.203,.81,.064,.043,ivory)
    for x in (-.11,.12):
        line([(x-.12,-.018,.25),(x+.02,-.018,.42),(x+.16,-.018,.59)],.009,'#d7eaff')
panes=[group('cold.sash',pane) for _ in range(2)]
# The inspector watches the little test from behind a jamb.
box(-2.39,.99,1.27,1.93,.16,2.54,'#2c2744')
for s in (-1,1):
    box(-2.39+s*.98,.75,1.27,.12,.66,2.54,'#9b4e33')
box(-2.39,.73,2.54,2.08,.67,.12,'#d6985d')
box(-3.04,.332,1.26,.62,.135,2.51,'#ad5d37')
box(-3.04,.246,1.79,.49,.055,1.11,'#cc7643')
egg((-2.83,.21,1.09),(.062,.069,.061),brass)
ice = fridge()
ice.location=(1.47,.69,0)
def door():
    box(-.405,0,1.005,.81,.068,1.85,'#fcfcf5')
    box(-.705,-.067,1.358,.046,.09,.43,'#46507b')
    box(-.405,-.04,1.393,.805,.014,.025,'#848895')
    box(-.216,-.042,1.663,.133,.018,.157,'#f57c62')
    for z in (.55,.96,1.4):
        box(-.402,.094,z,.68,.131,.078,'#94bcc7')
    for x in (-.581,-.39,-.219):
        egg((x,.093,.704),(.06,.064,.138),'#458959')
        box(x,.093,.834,.061,.063,.078,'#e7cc88')
hinge=V((1.875,.232,0))
leaf=group('cold.door',door,hinge)
# Keep recognisable food at the FRONT of the shelves.
for i in range(4):
    x=1.255+.143*i
    egg((x,.444,.895),(.072,.066,.075),'#ef4531')
    egg((x,.444,.972),(.05,.037,.018),'#4d8c38')
    egg((x,.444,1.157),(.054,.046,.07),'#ffdfb6')
box(1.47,.434,1.106,.586,.133,.049,'#77c3bc')
box(1.33,.47,1.54,.305,.212,.178,'#3f9646')
box(1.33,.35,1.54,.263,.018,.131,'#77b336')
for i in range(3):
    egg((1.254+.076*i,.33,1.54),(.033,.019,.033),'#def76e')
for i in range(2):
    egg((1.589+i*.108,.493,1.535),(.072,.104,.091),'#f8e4ba')
for i in range(6):
    egg((1.233+.091*i,.447,.567),(.051,.049,.051),'#e3842b')
for i in range(12):
    egg((1.187+i*.052,.343,1.825),(.038,.028,.034+.023*(i%3)),'#d7f6ff',.001)
h, m, robot = phoboman.build(), tiebi.build(), rtv02.build()
kid = children.build(1)
mum = children._figure('parent',children.ADULT,'#c6865b','#3e2935','#418888',
                       '#e29a5c','#634c55','long','cardigan',adult=True)
frost=fx.Frost(h,icicles=24)
snow=fx.Snow((.18,.03,.35),(2.88,2.48,2.23),228,.018,wind=(.49,-.41))
draft=fx.Wind(fx.stream([(-.18,.81,1.79),(-.54,.39,1.42),(-.24,-.36,1.17),
                         (.46,-.57,.79),(1.2,-.63,.93)],count=6,spread=.134),.014,.66,.85)
chill=fx.Wind(fx.stream([(1.49,.31,1.63),(1.29,-.21,1.18),(.77,-.32,.82),
                         (.36,-.57,.64)],count=6,spread=.11),.014,.77,.94)
signal=Spark([(-.67+1.86*u/36,.19,2.17+.28*math.sin(pi*u/36)) for u in range(37)],.016)
# A single strand rises from under the helmet rim, then droops when the sash shuts.
stiff=group('cold.noodle',lambda:line([(.161,-.087,1.228),(.247,-.115,1.413),
            (.26,-.125,1.56),(.227,-.122,1.607),(.194,-.127,1.573)],.017,'#ffcb51'))
limp=group('cold.limp',lambda:line([(.161,-.087,1.228),(.26,-.115,1.314),
            (.317,-.125,1.224),(.36,-.106,1.043),(.375,-.111,1.094)],.016,'#ffc347'))
kit.clean_light()
shots = [
    ((-.9,-4.41,1.54),(.01,.05,1.32),43),
    ((.11,-2.16,1.32),(.344,-.43,1.173),51),
    ((.83,-3.22,1.55),(-.045,.24,1.48),40),
    ((.11,-2.16,1.32),(.344,-.43,1.173),51),
    ((-1.11,-2.74,1.86),(-2.236,.258,1.796),45),
    ((.37,-3.12,1.73),(-.282,.373,1.654),42),
    ((1.38,-2.44,1.52),(1.927,.167,1.402),43),
    ((-.44,-2.96,1.28),(.668,-.21,1.17),43),
    ((-.32,-3.41,1.94),(-.019,.203,1.951),46),
    ((-.25,-1.98,1.14),(.123,-.193,1.019),52),
    ((.67,-3.41,1.45),(-.039,.111,1.264),41),
    ((.67,-3.41,1.45),(-.039,.111,1.264),41),
]
shots += [((.23,-4.31,1.52),(-.143,.36,1.31),44)]*2
tin=tray()
spuds=[potato(),potato()]
vapour=[fx.Steam(.045,.15,18,seed) for seed in (2,7)]
shots.append(((.0,-.8,1.46),(0,0,.98),54))
for f in span(want,15):
    key(tin,f,location=(0,0,.89) if f==15 else off)
    for i,spud in enumerate(spuds):
        at=V((-.114+.228*i,0,.98))
        key(spud,f,location=at if f==15 else off,rotation_euler=(0,0,.32-.65*i))
        vapour[i].at(f,.85 if f==15 else 0,at+V((0,0,.051)))
    open_sash=f in (1,2,6,7,8,9,10,11,14)
    cold=f in (1,2,3,8)
    open_door=f in (7,8,9)
    for i,p in enumerate(panes):
        key(p,f,location=((2*i-1)*(.417+.71*open_sash),.84,1.758))
    key(leaf,f,rotation_euler=(0,0,2.18*open_door))
    snow.at(f,.69*open_sash)
    draft.at(f,1 if open_sash and f not in (10,11) else 0)
    chill.at(f,open_door)
    for actor in (h,m,robot,kid,mum):
        key(actor.rig,f,location=off)
    frost.at(f,.12 if f==1 else .79*cold)
    p=V((.349,-.303,0))
    key(stiff,f,location=p if cold and f!=1 else off)
    key(limp,f,location=p if f==4 else off)
    if f in (1,2,3,4,8):
        pose(h,f,p,-.12,(.124,-3.4,1.112),
             {'R':((.012,-.596,.79),(-.27,-.8,.18),(0,0,1),.09)})
        h.face.set(f,calm=1,happy=.87*(not cold),surprised=.79*cold,afraid=.19*cold)
    if f in (1,3):
        targets={'R':((.088,.746,1.625),(.07,1,0),(1,0,0),.78)} if f==3 else None
        pose(m,f,(-.53,.39,0),2.09 if f==3 else .761,
             (.067,.77,1.64) if f==3 else (.359,-.24,1.16),targets,lean=.19 if f==3 else .02)
    if f in (5,6,7,9,14):
        spot,yaw={14:((-.759,.19,0),2.07),5:((-2.42,.354,0),.46),6:((-.759,.19,0),2.07),
                  7:((2.768,-.062,0),-1.26),9:((-.669,.341,0),.36)}[f]
        a=dict(robot.hang)
        a['head']=Zt(.44 if f==5 else 0) @ X(.21 if f!=9 else -.18)
        if f in (6,7,14):
            grip=V((-.799,.74,1.64)) if f!=7 else hinge+Zt(2.18)@V((-.705,-.067,1.36))
            a=metal(robot,f,a,V(),'L',where(spot,yaw).inverted() @ grip,(0,-1,0),(1,0,0),.06)
        put(robot,f,a,V(),spot,yaw)
        rtv02.scan(robot,f,glow=1,spot=.67 if f==5 else 0,point=1 if f==9 else 0)
    if f in (13,14):
        aim=(.092,.738,1.53) if f==13 else (-.76,.14,1.86)
        grip={'L':((.1,.71,1.39),(-.12,.62,.97),(0,1,0),.55)}
        pose(kid,f,(.347,.25,0),-2.46 if f==13 else -1.12,aim,grip if f==13 else None)
    if 10<=f<=12:
        warm=f==12
        pos=V((.128,-.18,0))
        tp={'L':((.034,-.315,.802),(-1,-.26,0),(0,1,0),.81),
            'R':((.201,-.367,.733),(1,0,.22),(0,1,0),.72)}
        pose(kid,f,pos,-.18,(-.334,-1,1.12) if not warm else (-.72,-.83,1.72),
             None if warm else tp,lean=.12*(not warm),tilt=-.124)
        kid.face.set(f,unsure=1.0*(not warm),laugh=.92*warm)
        if f>10:
            hug={'L':((.252,-.177,.872),(0,-1,-.12),(-1,0,0),.24),
                 'R':((.007,-.204,.848),(.6,-.6,0),(1,1,0),.34)}
            pose(mum,f,(-.127,.059,0),.29,(.216,-.549,1.012),hug,lean=.275)
            mum.face.set(f,shocked=.78*(not warm),blink=.95*warm)
    shot(cam,f,*shots[f-1])
    signal.at(f,.89 if f==9 else 0,cam,0,1 if f==9 else 0)
jumps(cam,cam.data)
render(out,15,[],want)
