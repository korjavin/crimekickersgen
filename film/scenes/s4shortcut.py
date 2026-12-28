"""Part four. The escort, the shortcut, and the open hatch, in edit order.

Use -- OUT [half] [frames]. The cutaway to the warm windows is spliced after
frame 109. Source indices here refer to the route strip, not the whole film.
"""
import bpy
import os
import numpy as np
import json
import sys
from pathlib import Path
from math import pi, cos, sin

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM/'scenes')]
from four_common import dialogue
from four_kitchen import box, egg
from four_quay import quay
from four_chase import gallery, panel
from heroes import phoboman, primm, windman, rtv02, tiebi
from scene import ease, jumps, key, render, shot
from sets import harbour, lab
from sets.home import group
from two_common import parse, put, reach, span, stand, where, X, Zt, WALK, RUN, brace
from mathutils import Vector as V
import kit, fx, hands, motion

out, _, half, want = parse(sys.argv)
durations = (59,50,98,79,36,35,36,34,35,34)
stop = sum(durations)
assert stop == 496
approach = os.getenv('FOUR_NIGHT') == 'approach'
if approach:
    stop = 66
frames = list(span(want, stop))
stage = kit.stage(night=harbour.LOOK['sunrise'])
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 5
cam = kit.camera((0,-6,2),(0,0,1))
cam.data.clip_end = 1600
cam.data.clip_start = .019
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
            leaf = panel(left+1.92+i*4,-8.74)
            if approach and left < 0 and i == 1:
                # The landing door closes behind him, before the original wide.
                for f in frames:
                    key(leaf,f,rotation_euler=(0,0,-1.47*(1-ease(f,21,52))))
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
    # The floor is flush with the pavement at the hatch. Leave room for
    # the toes below the lower edge of the opening.
    box(0,0,.009,2.88,1.98,.018,oak)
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
        # The same outboard rails that the porters use in s4carry.py.
        for t in (-.758,0,.758):
            box(s*1.597,t,.766,.314,.058,.022,navy)
        box(s*1.754,0,.766,.035,2.882,.022,navy)
        box(s*1.025,-1.01,.058,.83,.067,.114,oak)
        box(0,s*1.01,1.552,2.91,.067,.061,oak)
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
    box(0,-.339,.021,2.69,1.063,.006,'#5b3837')


def door():
    box(-.619,0,.06,1.24,.056,.084,oak)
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
fan=windman.hold(w)
pot=lab.pot('dinner',.193,.218)
kit.clean_light()

# The first seven frames of every spoken beat are the lead-in in dinner.mix.
def letters(name):
    return json.loads((FILM/'sound/board/dinner'/f'{name}.json').read_text())['letters']


found = letters('found')
farewell = letters('farewell')
last_space = max(i for i,row in enumerate(farewell) if row[0]==' ')
dialogue(pho.face,farewell[:last_space],67)
dialogue(p.face,letters('door'),215)
for at in (28,97,145,194,419):
    motion.blink(pho.face,at)
for at in (234,278,306):
    motion.blink(p.face,at)
motion.blink(m.face,301)
march=rtv02.Gait(bot,WALK,swing=.34)


def searcher(f,pos,yaw,pitch,steps=None,turn=0):
    if steps is None:
        a,r=dict(bot.hang),V()
    else:
        a,r=march.at(steps)
        r=V((r.x,0,r.z))
    a['head']=Zt(turn) @ X(pitch)
    put(bot,f,a,r,pos,yaw)
    # His only visible voice is the scanner. Two pulses for "Found him."
    t=(f-8)/24
    pulse=sum(max(0,1-abs(t-(lo+hi)*.5)/.18)
              for ch,lo,hi in found if ch in 'oi')
    rtv02.scan(bot,f,glow=.55+.45*min(pulse,1),point=.48+.51*min(pulse,1),
               spot=.78*sin(.125*f) if f<60 else .3*sin(.07*f))


def step_out(f):
    # From the open door, arc into the patrol's view and plant both feet.
    from s07_people import look
    t = f-1
    # Constant stride, then decelerate over the last half second.
    coast = max(0,min(12,t-51))
    d = .053 * (min(t,51)+coast*(1-coast/24))
    u = min(1,d/3.021)
    angle = 1.49*u
    pos = (-8.34+2.03*(1-cos(angle))/(1-cos(1.49)),
           -8.45-2.18*sin(angle)/sin(1.49),0)
    yaw = angle-.28*ease(f,46,64)
    attention = ease(f,17,48)
    aim = V((-8.34,-12,1.14)).lerp(V((-4.45,-10.34,1.82)),attention)
    # Ease the last stride into the exact stance used in goodbye.
    a,r = motion.walk(pho,f,d/.67133,stride=.33567,lift=.072,swing=.19,bounce=.012)
    a=look(pho,a,r,where(pos,yaw),aim,.87,1.12,.18)
    if f >= 55:
        moving=a,r
        a,r=stand(pho,f-65,where(pos,yaw),aim,.034)
        a['arm.L']=(.31,-.33,-1)
        a['fore.L']=(.15,-.44,-1)
        a['hand.L']=(.32+.25*sin(.53*(f-65)),-.11,-1)
        a,r=motion.mix(pho,moving,(a,r),ease(f,55,64))
    put(pho,f,a,r,pos,yaw)
    pho.face.set(f,calm=1,sad=.37+.35*u,slosh=.18*sin(.5*f))
    frost.at(f,.03*u)
    # The scanner only looks down after he crosses into its field of view.
    notice=ease(f,40,65)
    a=dict(bot.hang)
    a['head']=Zt(-.61*(1-notice)) @ X(-.085+.242*notice)
    put(bot,f,a,V(),(-4.528,-10.215,0),-1.11)
    rtv02.scan(bot,f,glow=.55,point=.48,spot=.78*sin(.125*(f-65)))
    wide=ease(f,3,62)
    shot(cam,f,V((-8.31,-13.7,1.29)).lerp(V((-5.1,-16.24,1.66)),wide),
         V((-8.25,-8.75,1.06)).lerp(V((-5.46,-10.54,1.22)),wide)-V((0,0,.097*sin(pi*wide))),42)


def goodbye(f):
    searcher(f,(-4.528,-10.215,0),-1.11,
             .157+.286*ease(f,3,14)-.086*ease(f,18,29),turn=-.17*ease(f,1,7))
    # He turns away from the scanner and tries to wave back to his friends.
    spot=(-6.31,-10.63,0)
    turn=1.21-1.485*ease(f,33,63)
    look=V((-4.45,-10.34,1.82)).lerp(V((-7.18,-13.21,1.355)),ease(f,30,52))
    wave=ease(f,33,56)
    freeze=ease(f,76,84)
    a,r=stand(pho,f,where(spot,turn),look,.034+.043*freeze)
    a['arm.L']=(.31+.57*wave,-.33,-1+.915*wave)
    a['fore.L']=(.15+.15*wave+.19*sin(.53*f)*wave*(1-freeze),-.44,-1+1.95*wave)
    a['hand.L']=(.32+.25*sin(.53*f)*(1-freeze),-.11,-1+2*wave)
    hands.shape(pho,'L',open=.92*wave)
    put(pho,f,a,r,spot,turn)
    pho.face.set(f,calm=1,sad=.72-.35*freeze,surprised=.51*freeze,
                 slosh=.18*sin(.19*f)*(1-freeze),up=.44*freeze)
    frost.at(f,.03+.091*ease(f,2,47)+.237*ease(f,63,86))
    if f<60:
        shot(cam,f,(-5.1,-16.24+.53*ease(f,1,59),1.66),(-5.46,-10.54,1.22),42)
    else:
        shot(cam,f,(-7.03,-12.85+.22*ease(f,60,91),1.31),(-6.31,-10.63,1.075),53)


def escort(f):
    # They pass the arch in a single unbroken tracking shot. The guard keeps
    # going while Pho-boman steals one last look back at the passage.
    u=(f-110)/97
    x=-4.31+6.17*u
    searcher(f,(x-1.58,-10.42,0),pi/2,.27,steps=.82+(f-110)/24,turn=.115*sin(8*u))
    a,r=motion.walk(pho,f,6.17*u/.65,stride=.325,lift=.075,swing=.17,bounce=.011)
    a['head']=Zt(.57*(ease(f,153,167)-ease(f,178,198))) @ X(.1)
    hands.shape(pho,'L',open=.58)
    put(pho,f,a,r,(x,-10.79,0),pi/2)
    pho.face.set(f,calm=1,sad=.61,slosh=.24*sin(19*pi*u))
    frost.at(f,.358+.043*u)
    shot(cam,f,(x-2.65,-18.48,2.59),(x-.71,-10.28,1.27),36)


def point(f):
    spot=(-1.786,-10.195,0)
    show=ease(f,226,250)-ease(f,270,286)
    wd=where(spot,.777)
    look=V((-2.66,-13.72,1.63)).lerp(V((.14,-8.715,1.138)),ease(f,224,247))
    a,r=stand(p,f,wd,look,.057+.095*show)
    a=reach(p,f,a,r,wd,'L',(-.911,-9.957,1.343+.047*sin(.41*f)),
            much=show,way=(1,.398,.126),palm=(0,-1,-.26))
    hands.shape(p,'L',point=show)
    put(p,f,a,r,spot,.777)
    dolly=ease(f,208,280)
    shot(cam,f,(-1.37,-14.53+.78*dolly,1.44),(-1.27+.29*dolly,-10.25,1.54),39)


def carry_pot(f,a,r,spot,yaw,low=False):
    # Keep the soup level and reach from the shoulders to the two loops.
    wd=where(spot,yaw)
    base=V((0,-.49-.133*low,.856+r.z+.077*low))
    for sign,k in ((1,'L'),(-1,'R')):
        handle=base+V((sign*.246,.012,.175))
        a=reach(m,f,a,r,wd,k,wd@handle,way=wd.to_3x3()@V((-.13*sign,-1,-.12)),
                palm=wd.to_3x3()@V((-sign,0,.25)),pole=(sign,.25,-.65))
        hands.shape(m,k,hold=.91)
    key(pot,f,location=wd@base,rotation_euler=(0,0,yaw))
    return a


def dash(f):
    u=(f-287)/35
    m.face.set(f,down=.51,scared=.11)
    for actor,x,y,phase in ((p,-.988,-6.66,.41),(w,.843,-7.12,.64),(m,-.103,-6.081,.51)):
        a,r=RUN.on(actor,phase+(f-287)/24,level=.14)
        r=V((r.x*.54,0,r.z))
        spot=(x,y+3.45*(u-.5),.023)
        if actor is w:
            a=windman.carry(w,a,.95,.18)
            key(fan,f,rotation_euler=(0,.7*u,0))
        elif actor is m:
            a=carry_pot(f,a,r,spot,pi)
        else:
            hands.shape(p,'L',hold=.47)
            a=primm.clear(p,a,.15)
        put(actor,f,a,r,spot,pi)
    shot(cam,f,(.08,-1.65+.37*u,1.13),(-.035,-6.53+2.03*u,1.085),34)


def crouch(actor,f,phase,deep):
    # A bent-knee travelling step. Ankles plant in the world even when
    # the upper body folds forward below the lintel.
    small=actor is pho
    stride=.258 if small else .366
    a=motion.idle(actor,f,f/24)
    r=V((.012*sin(2*pi*phase),.021*deep,
         -(.127 if small else .564)*deep-.014-.013*cos(4*pi*phase)))
    feet={}
    for s,k,shift in ((1,'L',0),(-1,'R',.5)):
        u=(phase+shift)%1
        if u<.5:
            y=stride*(2*u-.5)
            z=0
        else:
            q=2*u-1
            y=stride*(.5-kit.smoothstep(q))
            z=(.048 if small else .087)*sin(pi*q)
        feet[k]=(s*(.146 if small else .113),y,z)
    a=brace(actor,a,r,feet,.18)
    # Opposite the upper body, the soles stay flat across the threshold.
    for k in 'LR':
        a['foot.'+k]=X(0)
    a['spine']=X(.32*deep)
    a['chest']=X(.49*deep)
    a['neck']=X(.34*deep)
    a['head']=X((.34 if small else .19)*deep+.024*sin(4*pi*phase))
    for side,k in ((1,'L'),(-1,'R')):
        a['arm.'+k]=(side*.184,.017,-1)
        a['fore.'+k]=(side*.129,-.74 if not small else -.29,-.83)
        a['hand.'+k]=(side*.04,-.85,-.59)
    if actor is p:
        # The tails fan backwards in the crouch instead of hanging through
        # the floor. Keep the two chains on each side clear of the legs.
        for side,k in ((1,'L'),(-1,'R')):
            for j in range(3):
                for stripe in 'FB':
                    a[f'coat.{stripe}{j}.{k}']=(side*(.35 if not j else .061),
                                               .94 if stripe=='B' else .78,
                                               -.35-.045*sin(phase*2*pi+j))
    if actor is w:
        a=windman.carry(w,a,1,0)
        # Tuck the fan in front of his chest to clear the near jamb.
        a['arm.R']=(-.13,-.30,-1)
        a['fore.R']=(.53,-1,.19)
    return a,r


def board(f):
    # Cut on each crossing. The fan, the stockpot and finally the tails
    # of the purple coat each travel through the same opening on screen.
    if f<346:
        actor,start,duration=w,323,23
        eye=(-3.88,-4.88,1.44)
        target=(-.02,-.97,.856)
        lens=48
    elif f<369:
        actor,start,duration=m,346,23
        eye=(-2.99,-3.67,1.25)
        target=(0,-1.166,.717)
        lens=48
    else:
        actor,start,duration=p,369,25
        eye=(-2.26,-3.451,.66)
        target=(0,-1.026,.562)
        lens=47
    u=(f-start)/(duration-1)
    distance=2.27*u
    spot=(0,-2.36+distance,.026)
    a,r=crouch(actor,f,distance/.732,.69+.31*ease(u,0,.19))
    if actor is m:
        a=carry_pot(f,a,r,spot,pi,True)
    if actor is w:
        key(fan,f,rotation_euler=(0,.7+.6*u,0))
    put(actor,f,a,r,spot,pi)
    shot(cam,f,eye,(target[0],target[1]-.169+.308*u,target[2]),lens)


def enter(f):
    x=-4.34+1.83*min(1,(f-394)/59)
    searcher(f,(x,-2.11,0),1.54,.34,steps=.91+min(59,f-394)*.013,
             turn=.37*ease(f,430,465)-.42*ease(f,474,496))
    # Show the stop on the far side of the door before letting it swing shut.
    if f<428:
        u=(f-394)/34
        loc=(-2.694+2.694*u,-2.11,0)
        yaw=pi/2+(pi/2)*ease(u,.69,1)
        a,r=motion.walk(pho,f,2.694*u/.62,stride=.31,lift=.071,swing=.13,bounce=.012)
        put(pho,f,a,r,loc,yaw)
        shot(cam,f,(-1.38,-5.45-.41*u,1.54),(-1.53+.67*u,-1.32,1.01),22)
    else:
        u=min(1,(f-428)/34)
        distance=2.07*u
        a,r=crouch(pho,f,distance/.516,.42+.58*ease(u,0,.25))
        put(pho,f,a,r,(0,-2.11+distance,.026),pi)
        if f<463:
            shot(cam,f,(-1.55,-4.12+.32*u,1.053),(-.092,-1.17+.41*u,.817),45)
        else:
            shot(cam,f,(-4.37,-6.58+.16*ease(f,463,496),1.71),(-.78,-.44,1.05),39)
    pho.face.set(f,calm=1,sad=.51,slosh=.14*sin(f*.51)*(1-ease(f,446,462)))
    frost.at(f,.401+.052*ease(f,394,462))


for f in frames:
    for actor in (bot,pho,p,m,w):
        key(actor.rig,f,location=off)
    key(pot,f,location=off)
    shut=ease(f,459,469)
    key(gate,f,rotation_euler=(0,0,1.925*(1-shut)))
    if approach:
        step_out(f)
    elif f<110:
        goodbye(f)
    elif f<208:
        escort(f)
    elif f<287:
        frost.at(f,0)
        point(f)
    elif f<323:
        dash(f)
    elif f<394:
        board(f)
    else:
        enter(f)
    if 287<=f<394:
        frost.at(f,0)

jumps(cam,cam.data)
cloth=[f for f in frames if 208<=f<=322]
if cloth and len(cloth)==cloth[-1]-cloth[0]+1:
    primm.coat(p,cloth[0],cloth[-1])
else:
    for f in cloth:
        primm.coat(p,f,f)


def check_opening():
    # Project actual hand and forearm vertices onto the opening. The complete
    # arm stays in the vertical corridor between jambs throughout each pass.
    groups={b+k for k in 'LR' for b in ('fore.','hand.','thumb0.','index0.')}
    for actor,first,last in ((w,323,345),(m,346,368),(p,369,393),(pho,428,462)):
        passage=[f for f in frames if first<=f<=last]
        if not passage:
            continue
        meshes=[o for o in actor.rig.children if o.type=='MESH' and '.ink' not in o.name
                and not o.hide_render and any(b in o.vertex_groups for b in groups)]
        if not meshes:
            raise RuntimeError(f'Missing hands for {actor.rig.name}')
        worst=(99,0)
        for f in passage:
            stage.frame_set(f)
            graph=bpy.context.evaluated_depsgraph_get()
            for source in meshes:
                obj=source.evaluated_get(graph)
                vertices=obj.data.vertices
                if not vertices:
                    continue
                xyz=np.empty(3*len(vertices),dtype=np.float32)
                vertices.foreach_get('co',xyz)
                row=np.asarray(obj.matrix_world[0])
                x=xyz.reshape(-1,3) @ row[:3]+row[3]
                worst=min(worst,(.5965-float(np.abs(x).max()),f))
        print(f'Hatch {actor.rig.name}, {len(passage)} poses, minimum arm clearance '
              f'{1000*worst[0]:.1f} mm at {worst[1]}',flush=True)
        if worst[0]<.002:
            raise RuntimeError(f'Check hand at the hatch: {actor.rig.name} {worst}')


check_opening()
render(out,stop,[],want)
