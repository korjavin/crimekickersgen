"""The long walk and the short way through. Still poses, -- OUT half 1 ... 10."""
import sys
from pathlib import Path
from math import pi, cos, sin

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM/'scenes')]
from four_kitchen import box, egg
from four_quay import quay
from four_chase import gallery, panel
from heroes import phoboman, primm, windman, rtv02, tiebi
from scene import key, render, shot
from sets import harbour, lab
from sets.home import group
from two_common import parse, put, reach, span, stand, where, X, WALK, RUN
from mathutils import Vector as V
import kit, fx, hands

out, _, half, want = parse(sys.argv)
frames = list(span(want, 10))
stage = kit.stage(night=harbour.LOOK['sunrise'])
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 5
cam = kit.camera((0,-6,2),(0,0,1))
cam.data.clip_end = 1600
quay()
navy, red, ivory = '#243553', '#a33c37', '#fff2d6'
wood = ('#d59656', '#e3a15c', '#d09052', '#d59656', '#e0a461', '#ce8745')
iron, oak = '#722f32', '#99512c'
off = (0,0,-28)


def yard():
    # The driver has to go around the building. The arch opens straight onto the river.
    for left in (-13.6,1.6):
        gallery(left,3,y=-8.7,rail=None)
        for i in range(3):
            panel(left+1.92+i*4,-8.74)
    for side in (-1,1):
        box(side*1.72,-7.43,1.59,.43,2.52,3.18,'#d39061')
        box(side*1.72,-8.756,1.15,.51,.22,2.3,'#ebac73')
        for z in (.126,2.26):
            box(side*1.713,-8.837,z,.603,.25,.192,ivory)
    box(0,-7.43,3.74,28,2.58,1.41,'#fed498')
    box(0,-8.86,3.95,28,.32,.094,ivory)
    box(0,-8.86,4.087,28,.27,.15,'#af5a45')
    for i in range(17):
        angle=i*pi/16
        b=box(0,0,0,.331,2.84,.319,ivory if i!=8 else '#da8559')
        b.location=(1.61*cos(angle),-7.5,2.18+1.35*sin(angle))
        b.rotation_euler.y=pi/2-angle
    box(0,-7.38,.006,3.06,2.68,.012,'#8a6472')
    for n in range(7):
        box(0,-8.48+n*.369,.015,3.05,.354,.015,'#c4937b',0)
    # Back wall glimpsed on the reverse angle as the three emerge.
    box(0,-21,2.9,19,.14,6,'#ffe1b5')
    for i in range(-4,5):
        for z in (1.55,4.7):
            box(2*i,-20.88,z,1.22,.11,1.69,'#98452e')
            box(2*i,-20.812,z,1.07,.04,1.54,'#97c6d6')
            box(2*i,-20.762,z,.075,.05,1.56,'#98452e')
            box(2*i,-20.762,z+.154,1.16,.05,.083,'#98452e')
            box(2*i,-20.76,z-.85,1.32,.299,.097,ivory)


def freight():
    box(0,0,.053,2.88,1.98,.106,oak)
    for s in (-1,1):
        for i,col in enumerate(wood):
            z=.222+i*.247
            box(1.41*s,0,z,.06,1.88,.239,col)
            box(s*1.025,-.97,z,.83,.059,.239,col)
        for t in (-1,1):
            box(t*1.264,s*1.018,.814,.135,.062,1.55,iron)
            for z in (.16,.835,1.454):
                egg((t*1.264,s*1.054,z),(.028,.01,.028),'#e2af77')
            box(s*1.458,t*.847,.814,.068,.142,1.55,iron)
        for t in (-.875,0,.875):
            box(s*1.533,t,.766,.19,.058,.068,navy)
        box(s*1.62,0,.766,.063,1.82,.076,navy)
        for z in (.098,1.521):
            box(0,s*1.01,z,2.91,.067,.088,oak)
        x=-.96+.18*(s+1)/2
        box(x,-1.005,1.142,.042,.012,.22,iron,0)
        for t in (-1,1):
            tip=box(0,0,0,.042,.012,.113,iron,0)
            tip.location=(x+t*.035,-1.006,1.222)
            tip.rotation_euler.y=-.73*t
        box(s*.629,-1.015,.81,.065,.09,1.419,oak)
    for i,col in enumerate(wood):
        box(0,.97,.222+i*.247,2.88,.059,.239,col)
        box(0,(i-2.5)*.352,1.623,3.012,.35,.08,col)
    for x in (-1.264,1.264):
        box(x,0,1.675,.135,2.114,.033,iron)
    box(0,.911,.819,2.74,.048,1.439,'#261934')
    box(0,-.339,.115,2.69,1.063,.014,'#5b3837')


def door():
    for i,col in enumerate(wood):
        box(-.619,0,.222+i*.247,1.24,.056,.239,col)
    box(-1.122,-.048,.82,.078,.046,1.392,iron)
    for x in (-.097,-1.12):
        for z in (.223,1.374):
            egg((x,-.074,z),(.028,.017,.028),ivory)
    box(-1.087,-.098,.752,.18,.094,.084,navy)


def riverboat():
    # Deck surface is at local z=0. The waterline is at -.54.
    box(0,0,-.55,10.72,4.59,.48,red,.014)
    box(0,0,-.223,11.06,4.72,.35,navy,.014)
    box(0,0,-.047,11.12,4.78,.094,'#828aa2',.009)
    box(0,-2.366,-.18,10.95,.016,.047,ivory)
    for i in range(-4,5):
        egg((i,-2.389,-.223),(.15,.077,.155),'#161c30')
        egg((i,-2.46,-.223),(.078,.012,.08),'#536380')
    box(3.66,.25,.965,2.48,3.1,1.93,ivory,.012)
    box(3.66,.25,.225,2.52,3.13,.45,red)
    for i in range(3):
        box(2.94+.72*i,-1.314,1.32,.585,.04,.68,navy)
        box(2.94+.72*i,-1.343,1.32,.493,.028,.59,'*#8db6ce')
        box(2.40,-.66+.86*i,1.32,.048,.702,.68,navy)
    box(3.66,.25,1.98,2.89,3.49,.126,navy)
    box(3.66,.25,2.083,2.93,3.54,.08,'#fff7ec')
    for z,col in ((2.34,red),(2.72,ivory),(3.1,navy)):
        box(4.32,.45,z,.618,.646,.38,col)
    box(2.97,.05,2.89,.038,.038,1.58,navy)
    for i,c in enumerate((red,ivory,'#419371')):
        box(3.406,.05,3.55-.145*i,.836,.023,.144,c)
    for sx in (-5.06,5.06):
        for sy in (-1.886,1.886):
            box(sx,sy,.172,.177,.177,.344,navy)
            box(sx,sy,.333,.34,.224,.08,navy)


yard()
freight()
gate=group('door',door,(.621,-1.064,0))
group('barge',riverboat,(1.28,7.36,0))
box(0,3.98,-.057,5.47,2.04,.114,'#515a73')
bot=rtv02.build()
pho=phoboman.build()
frost=fx.Frost(pho,icicles=12)
p,m,w=primm.build(),tiebi.build(),windman.build()
windman.hold(w)
pot=lab.pot('dinner',.193,.218)
kit.clean_light()

angles={
    1:((-5.1,-15.99,1.66),(-5.46,-10.54,1.22),42),
    2:((-7.03,-12.66,1.31),(-6.31,-10.63,1.075),53),
    3:((-4.33,-18.48,2.59),(-2.01,-10.28,1.27),36),
    4:((-1.37,-14.53,1.44),(-.98,-10.25,1.54),39),
    5:((.08,-2.61,1.084),(-.006,-7.13,1.13),33),
    6:((-3.6,-6.2,2.07),(.093,-.31,1.01),43),
    7:((-.901,-3.07,.395),(-.096,-1.022,.458),48),
    8:((-1.38,-5.45,1.54),(-1.21,-1.32,1.01),22),
    9:((-1.544,-4.018,1.053),(-.168,-1.07,.817),46),
    10:((-3.55,-6.26,1.57),(-.464,-.279,1.05),43),
}


def gait(hero,move,t):
    a,r=move.at(hero,t)
    return a,V((r.x,0,r.z))


for f in frames:
    key(gate,f,rotation_euler=(0,0,0 if f==10 else 1.925))
    for actor in (bot,pho,p,m,w):
        key(actor.rig,f,location=off)
    key(pot,f,location=off)
    frost.at(f,{1:.085,2:.28,3:.34,8:.415,9:.44}.get(f,0))
    if f in (1,2,3,8,9,10):
        place,yaw={1:((-4.528,-10.215,0),-1.11),2:((-4.528,-10.215,0),-1.11),
                   3:((-2.69,-10.42,0),1.37),8:((-3.61,-1.805,0),1.37),
                   9:((-2.61,-1.805,0),1.37),10:((-2.135,-.773,0),1.15)}[f]
        a,r=dict(bot.hang),V()
        if f==3:
            a,r=rtv02.Gait(bot,WALK).at(.855)
            r=V((r.x,0,r.z))
        a['head']=X(.32)
        put(bot,f,a,r,place,yaw)
        rtv02.scan(bot,f,glow=1,spot=0,point=1 if f==1 else 0)
    if f in (1,2,3,8,9):
        spot,yaw={1:((-6.31,-10.63,0),1.21),2:((-6.31,-10.63,0),-.27),
                  3:((-1.22,-10.79,0),1.43),8:((-1.93,-1.93,0),1.83),
                  9:((-.13,-1.163,.095),2.921)}[f]
        aim={1:(-4.45,-10.34,1.82),2:(-7.18,-13.21,1.355)}.get(f,(0,-.32,.743))
        if f in (1,2):
            a,r=stand(pho,f,where(spot,yaw),aim,.071)
            a['arm.L']=(.881,-.337,-.085)
            a['fore.L']=(.29,-.44,.95)
            hands.shape(pho,'L',open=.92)
        else:
            a,r=gait(pho,WALK,1.203)
        put(pho,f,a,r,spot,yaw)
        pho.face.set(f,sad=.79 if f<3 else .47)
    if f==4:
        spot=(-1.786,-10.195,0)
        a,r=stand(p,f,where(spot,.777),(.14,-8.715,1.138),.16)
        a=reach(p,f,a,r,where(spot,.777),'L',(-.911,-9.957,1.343),
                way=(1,.398,.126),palm=(0,-1,-.26))
        hands.shape(p,'L',point=1)
        put(p,f,a,r,spot,.777)
    if f==5:
        for actor,x,y,phase in ((p,-.979,-6.603,.41),(w,.743,-6.787,.64),(m,-.041,-6.278,.51)):
            a,r=gait(actor,RUN,phase)
            spot=(x,y,0)
            yaw=pi-.078*x
            if actor==w:
                a=windman.carry(w,a,.95,.18)
            if actor==m:
                wd=where(spot,yaw)
                bottom=V((0,-.467,.858+r.z))
                for sign,k in ((1,'L'),(-1,'R')):
                    a=reach(m,f,a,r,wd,k,wd@(bottom+V((sign*.23,0,.175))),way=(-.35*sign,1,-.28))
                key(pot,f,location=wd@bottom,rotation_euler=(0,0,yaw))
            put(actor,f,a,r,spot,yaw)
    if f==7:
        a,r=gait(p,RUN,.508)
        put(p,f,a,r,(-.085,-1.026,.108),pi-.22)
    shot(cam,f,*angles[f])

for f in frames:
    if f in (4,5,7):
        primm.coat(p,f,f)
render(out,10,[],want)
