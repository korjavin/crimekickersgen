"""Twelve stills for the river cut. The same crate leaves the quay with four carriers."""
import sys
from pathlib import Path
from math import pi

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM/'scenes')]
from mathutils import Vector as V
from four_kitchen import box, egg
from four_quay import quay
from heroes import phoboman, rtv02, tiebi
from scene import key, render, shot
from sets import harbour, lab
from sets.home import group
from two_common import parse, put, reach, span, stand, where, X, Zt
from s304_merge import metal
import kit, fx, motion

out, _, half, want = parse(sys.argv)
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


def shipping():
    box(0,0,.053,2.88,1.98,.106,oak)
    for s in (-1,1):
        for i,col in enumerate(wood):
            z = .222 + i*.247
            box(0,s*.97,z,2.88,.059,.239,col)
            box(1.41*s,0,z,.06,1.88,.239,col)
        for t in (-1,1):
            box(t*1.264,s*1.018,.814,.135,.062,1.55,iron)
            for z in (.16,.835,1.454):
                egg((t*1.264,s*1.054,z),(.028,.01,.028),'#e2af77')
            box(s*1.458,t*.847,.814,.068,.142,1.55,iron)
        # One full grab rail on each end. No need to push fingers into the wood.
        for t in (-.875,0,.875):
            box(s*1.533,t,.766,.19,.058,.068,navy)
        box(s*1.62,0,.766,.063,1.82,.076,navy)
        for z in (.098,1.521):
            box(0,s*1.01,z,2.91,.067,.088,oak)
        # A pair of conventional upright marks.
        x = -.96 + .18*(s+1)/2
        box(x,-1.005,1.142,.042,.012,.22,iron,0)
        for t in (-1,1):
            tip = box(0,0,0,.042,.012,.113,iron,0)
            tip.location = (x+t*.035,-1.006,1.222)
            tip.rotation_euler.y = -.73*t


def cover():
    for i,c in enumerate(wood):
        box(0,(i-2.5)*.352,.04,3.012,.35,.08,c)
    for x in (-1.264,1.264):
        box(x,0,.092,.135,2.114,.033,iron)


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


crate = group('freight', shipping)
lid = group('freight.lid', cover)
glow = group('freight.slit', lambda: box(0,0,0,1.64,.01,.028,'*#ffdf67',0))
boat = group('barge', riverboat)
plank = group('ramp',lambda: box(0,0,-.057,5.47,2.04,.114,'#515a73'))
robots = [rtv02.build() for i in range(4)]
steel = [o for robot in robots for o in robot.rig.children if o.type == 'MESH']
kit.clean_light('fleet',steel,steel)
pho = phoboman.build()
frost = fx.Frost(pho,icicles=18)
friend = tiebi.build()
pot = lab.pot('dinner',.193,.218)
kit.clean_light()


def porter(i,f,pos,turn,job='stand',height=0):
    bot = robots[i]
    crouch = {7:.295,8:.393}.get(f,0)
    root = V((0,.086 if crouch else 0,-crouch))
    a = dict(bot.hang)
    a.update(motion.planted(bot,root,.095 if crouch else 0))
    a['head'] = X({3:.396,4:.39,5:.452,6:.16,7:.54,8:-.465}.get(f,.082))
    if job == 'carry':
        a['spine'] = X(.192 if crouch else .044)
        a['chest'] = X(.162 if f==7 else .01)
        for s,k in ((1,'L'),(-1,'R')):
            a = metal(bot,f,a,root,k,V((s*.301,-.485,.716+height)),(0,-1,.21),(0,0,1),.14)
    elif job == 'lower':
        for s,k in ((1,'L'),(-1,'R')):
            a = metal(bot,f,a,root,k,V((s*.363,-.622,1.827)),(0,-1,.12),(-s,0,0),-.4)
    elif job == 'notice':
        a['head'] = Zt(-.23) @ X(.42)
    put(bot,f,a,root,pos,turn)
    rtv02.scan(bot,f,glow=1,spot=(.47 if f==8 else -.24),point=float(f in (3,4,5)))


# Coordinates in metres relative to the centre of the crate footprint.
angles = {
    1:((4.8,-7.8,3.1),(.41,.44,1.14),36),
    2:((-3.9,-6.8,5.38),(.26,0,.92),40),
    3:((-2.45,-8.13,1.65),(-2.87,-.08,1.046),39),
    4:((-4.823,-2.89,1.27),(-3.41,-.49,1.09),58),
    5:((-2.24,-7.61,2.52),(-.934,.05,1.04),36),
    6:((-1.73,-4.29,1.78),(-.012,.45,1.809),49),
    7:((3.766,-6.456,1.29),(.389,0,.914),44),
    8:((2.943,-2.43,.715),(1.859,0,1.022),41),
    9:((.075,-5.03,9.21),(0,0,1.1),43),
    10:((-5.29,-10.3,3.87),(1.024,.08,1.186),32),
    11:((-6.96,-16.84,4.89),(1.3,0,1.059),32),
    12:((.44,-2.656,1.012),(0,-1,.848),51),
}
for f in span(want,12):
    centre = V((0,0,0))
    if f >= 10:
        centre = V((0,8.5,0)) if f==10 else V((-4,18,0))
    if f == 1:
        centre.y = 3.97
    key(boat,f,location=centre+V((1.28,0,0)) if f>=10 else (1.28,7.36,0))
    key(plank,f,location=(0,3.98,0) if f<10 else off)
    height = .499 if f in (1,9) else 0
    base = centre + V((0,0,height))
    key(crate,f,location=base)
    key(lid,f,location=base+V((0,0,1.583)) if f==1 or f>=7 else off)
    key(glow,f,location=base+V((0,-1.009,.838)) if f==12 else off)
    placements = {
        1:[((2.105,0,0),-pi/2,'carry')],
        2:[((2.087,.376,0),-1.09,'notice')],
        3:[((-2.174,.247,0),-1.053,'notice')],
        4:[((-2.174,.247,0),-1.053,'notice')],
        5:[((-2.174,.247,0),-1.053,'notice'),((-2.979,1.193,0),-.36,'notice')],
        6:[((0,1.642,0),0,'lower')],
        7:[((2.105,0,0),-pi/2,'carry')],
        8:[((2.105,0,0),-pi/2,'carry')],
        9:[((s*2.105,t*.535,0),-s*pi/2,'carry') for s in (-1,1) for t in (-1,1)],
        10:[((-2.202,-.24,0),.73,'stand')],
    }.get(f,[])
    for i in range(4):
        pos,turn,job = placements[i] if i<len(placements) else ((5*i,0,-50),0,'stand')
        porter(i,f,centre+V(pos),turn,job,height)
    spot = {3:(-5.176,-.773,0),4:(-3.41,-.49,0),5:(-3.41,-.49,0),6:(0,.854,1.108)}.get(f,off)
    turn = {3:1.168,4:-.428,5:-.428,6:0}.get(f,0)
    aim = (-2.174,.247,1.88) if f==3 else (-4.65,-3.6,1.12)
    a,r = stand(pho,f,where(spot,turn),aim,.052)
    if f in (4,5,6):
        a['arm.L'] = (.85,-.37,-.29)
        a['fore.L'] = (.71,-.54,.49)
    put(pho,f,a,r,spot,turn)
    pho.face.set(f,sad=.84 if f==3 else .29,surprised=.39 if f==4 else 0)
    frost.at(f,{3:.22,4:.61,5:.86,6:.9}.get(f,0))
    # A glimpse of the beret and saucepan just as the patrol turns away.
    pos = V((2.39,1.306,0)) if f==5 else V(off)
    turn = -.647
    wd = where(pos,turn)
    a,r = stand(friend,f,wd,(-2.1,0,1.65),.23)
    bottom = V((0,-.444,.847))
    for sign,k in ((1,'L'),(-1,'R')):
        a = reach(friend,f,a,r,wd,k,wd@(bottom+V((sign*.23,0,.175))),way=(-.35*sign,-1,-.28))
    put(friend,f,a,r,pos,turn)
    key(pot,f,location=wd@bottom,rotation_euler=(0,0,turn))
    eye,target,lens = angles[f]
    shot(cam,f,centre+V(eye),centre+V(target),lens)

render(out,12,[],want)
