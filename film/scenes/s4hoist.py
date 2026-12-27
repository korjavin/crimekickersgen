"""The dinner stays on the quay. A travelling hoist packs four porters in the shell."""
import sys
from pathlib import Path
from math import pi, sin

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM/'scenes')]
from mathutils import Vector as V
from four_kitchen import box, egg
from four_quay import quay
from heroes import rtv02
from scene import key, render, shot, jumps, ease
from sets import harbour
from sets.home import group
from two_common import parse, put, span, X, Zt
from s304_merge import metal
import kit, motion

out, _, half, want = parse(sys.argv)
action = 'action' in want
if action:
    want.remove('action')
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


# The vanishing floor is independent of the four boards and lid.
gold, black, wire = '#fabc48', '#342739', '#5b3840'
river_y, shore_y = 5.84, 1.22
base = V((0,shore_y,0))


def strut(a,b,w,c):
    a,b=V(a),V(b)
    beam=box(0,0,0,w,w,(b-a).length,c,.003)
    beam.location=(a+b)*.5
    beam.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return beam


def hood():
    shipping()
    group('cap',cover,(0,0,1.583))
    for x in (-1.264,1.264):
        for y in (-.85,.85):
            strut((x,y,1.68),(0,0,2.59),.041,wire)
            box(x,y,1.714,.13,.124,.11,navy)
    egg((0,0,2.59),(.126,.112,.113),gold)
    box(0,0,2.716,.072,.064,.21,black)


def skid():
    box(0,0,.057,2.88,1.986,.114,oak)
    for x in (-1.26,1.26):
        box(x,-1,.067,.141,.04,.13,iron)
        egg((x,-1.03,.065),(.033,.016,.033),gold)


def gantry():
    # Bridge over the robots. The carriage rolls shore to ship along the centre rail.
    for x in (-3.29,2.68):
        box(x,.02,3.825,.19,.19,7.65,gold)
        box(x,.02,.22,.464,.55,.44,navy)
        for z in (.64,.95,1.26):
            box(x,.02,z,.203,.203,.138,black)
        strut((x,.02,5.75),(x*.59,.02,7.58),.129,gold)
        strut((x,1.96,.28),(x,.02,4.6),.151,iron)
    box(-.31,.02,7.57,6.32,.354,.24,iron)
    for z in (7.64,8.06):
        box(0,-2.31,z,.29,5.97,.124,gold)
    for i in range(10):
        strut((0,-5.24+i*.586,7.64+.42*(i%2)),
              (0,-5.24+(i+1)*.586,8.06-.42*(i%2)),.088,red)
    box(0,-5.25,7.84,.316,.122,.468,red)
    strut((-3.29,.02,1.129),(-3.29,.02,7.59),.063,black)
    strut((-3.29,-.109,7.58),(0,-.109,7.58),.049,wire)
    egg((-3.29,-.149,1.129),(.281,.101,.281),navy)
    egg((-3.29,-.27,1.129),(.15,.06,.15),gold)
    for y in (-.5,.5):
        box(.05,y,.003,4.67,.039,.006,ivory,0)


def travelling_block():
    box(0,0,0,.495,.735,.272,red)
    egg((0,0,-.206),(.14,.213,.213),black)
    egg((-.142,0,-.206),(.041,.125,.125),gold)
    egg((.142,0,-.206),(.041,.125,.125),gold)
    for x in (-.157,.157):
        for y in (-.23,.23):
            egg((x,y,.18),(.131,.16,.16),navy)


def boot():
    # The squashed toes appear only after the shell lands.
    box(0,.177,.167,.234,.412,.245,'#646174',.01)
    egg((0,-.066,.093),(.226,.289,.076),'#403c4b',.009)
    egg((0,-.086,.164),(.21,.271,.125),'#ded9d2',.009)
    box(0,.044,.232,.375,.104,.1,'#858393')
    for x in (-.171,.171):
        egg((x,-.018,.222),(.028,.018,.028),navy)


boat=group('barge',riverboat)
frame=group('beam',gantry)
shell=group('shell',hood)
pallet=group('pallet',skid)
block=group('carriage',travelling_block)
cable=box(0,0,0,.056,.056,1,black)
rope=box(0,0,0,1,.061,.061,'#a15723')
boots=[group('toe',boot) for _ in range(4)]
robots=[rtv02.build() for i in range(4)]
steel=[o for robot in robots for o in robot.rig.children if o.type=='MESH']
kit.clean_light('fleet',steel,steel)
kit.clean_light()


def porter(i,f,deck,beat,u):
    h=robots[i]
    a=dict(h.hang)
    root=V()
    at=V(off)
    yaw=-pi/2
    if beat in (2,3,4,5,6):
        strain={2:0,3:.34,4:1,5:1,6:.4}[beat]
        if action:
            pulse=.5-.5*sin(f*.27+i*.42)
            strain={2:.30*ease(u,0,1),3:.3+.43*u,4:.73+.23*pulse,
                    5:.94,6:.94-.68*u}[beat]
        at=deck+V((-2.37+i*1.168,.095*(-1)**i,0))
        root=V((0,.13*strain,-.088-.18*strain))
        a.update(motion.planted(h,root,.045))
        a['spine']=X(-.14*strain)
        a['chest']=X(-.19*strain)
        a['head']=X(.18*strain-.23-.155*(i%2))
        for k,offset in (('L',-.16),('R',.16)):
            # Local X points towards shore. The rope spans the whole line of hands.
            grip=V((at.y-deck.y+.19,-.493+offset,1.127))
            a=metal(h,f,a,root,k,grip,(0,-1,.12),(1 if k=='R' else -1,0,0),.88)
    elif beat==7:
        # Successive bodies tip towards the wheelhouse. Keep all four feet on the deck.
        at=deck+V((-2.18+i*1.076,.22*(-1)**i,0))
        fall=(.93,.74,.50,.29)[i]
        if action:
            fall=.08+.84*ease(u,i*.12,i*.12+.55)
        root=V((0,.166*fall,-.5*fall))
        a.update(motion.planted(h,root,.091))
        a['spine']=X(-.81*fall)
        a['chest']=X(-.65*fall)
        a['head']=X(-.19)
        for s,k in ((1,'L'),(-1,'R')):
            a['arm.'+k]=(s*.59,-.34,.23+.23*s)
            a['fore.'+k]=(s*.31,-.42,.66)
    elif beat==8:
        x,y=(-.662 if i%2 else .662),(-.49 if i<2 else .49)
        at=deck+V((x,y,0))
        yaw=.17*x if i<2 else pi-.17*x
        root=V((0,.08,-.31-.15*u if action else -.43))
        a.update(motion.planted(h,root,.025))
        a['head']=X(-.87) @ Zt(.26*(-1)**i)
        a['spine']=X(-.146)
    put(h,f,a,root,at,yaw)
    rtv02.scan(h,f,glow=1,spot=(.46 if beat==7 else -.16),point=0)


# Ship-relative camera coordinates, except for the first two views and the skid insert.
views={
    1:((-8.13,-13.7,6.19),(.17,4.1,3.09),33),
    2:((-4.279,-6.79,3.11),(.048,2.14,1.73),38),
    3:((-2.58,-5.77,2.21),(-.638,.04,1.121),36),
    4:((-2.35,-3.52,1.049),(-.854,.05,1.285),43),
    5:((-1.439,-1.947,.20),(-1.177,.223,.181),52),
    6:((9.67,-6.414,1.036),(0,-1.964,3.43),32),
    7:((1.57,-5.31,1.24),(-.114,.061,1.077),34),
    8:((1.86,-6.57,6.84),(.036,.16,2.446),34),
    9:((1.633,-5.41,1.066),(0,0,.962),39),
    10:((-.69,-2.913,.228),(-.58,-.949,.32),43),
    11:((-5.79,-10.28,3.175),(.49,.12,1.863),32),
    12:((-12.7,-23.72,7.29),(.34,0,2.76),33),
}
# Shots 2 and 4 recur. Continue the strain on the cable across the cutaways.
# Shot 2 includes the short approach to the crate interior.
schedule=((1,35),(2,71),(3,36),(4,36),(4,29),(5,11),(6,17),(7,18),(8,17),
          (9,28),(10,27),(11,34),(12,34))
ticks=[(k,i/(length-1)) for k,length in schedule for i in range(length)]
stop=len(ticks) if action else 12
for f in span(want,stop):
    beat,u=ticks[f-1] if action else (f,0)
    deck=V((0,river_y,0))
    if beat in (11,12):
        drift=ease(f,stop-68,stop) if action else float(beat==12)
        deck=V((-1.15-6.85*drift,8.48+11.77*drift,0))
    key(boat,f,location=deck+V((.75,0,0)))
    key(frame,f,location=deck)
    key(pallet,f,location=base if 2<=beat<=5 else off)
    pos=base.copy()
    pitch=0
    if beat==1:
        pos=deck.copy()
    elif beat==5:
        pos.z=.242*ease(u,-.2,1) if action else .242
    elif beat==6:
        pos=deck+V((0,-3.93+2.21*u,2.52+1.24*u))
        pitch=.41-.22*u
    elif beat==7:
        pos=deck+V((0,-1.72+1.63*u,3.76-.30*u))
        pitch=.19-.14*u
    elif beat==8:
        pos=deck+V((0,-.09*(1-u),3.46-1.10*u*u))
        pitch=.05*(1-u)
    elif beat==9:
        # Cut on impact. The porters disappear only once the shell covers them.
        bounce=.077*(ease(u,0,.14)-ease(u,.14,.31)) if action else .049
        pos=deck+V((0,0,.169+bounce))
    elif beat>=10:
        pos=deck+V((0,0,.169))
    key(shell,f,location=pos,rotation_euler=(pitch,0,0))
    end=pos+X(pitch)@V((0,0,2.80))
    top=V((deck.x,min(deck.y,end.y+.87 if beat in (6,7) else end.y),7.42))
    key(block,f,location=top)
    d=top-end
    key(cable,f,location=(top+end)*.5,scale=(1,1,d.length),
        rotation_euler=d.to_track_quat('Z','Y').to_euler())
    key(rope,f,location=deck+V((-.905,-.19,1.127)) if 2<=beat<=6 else off,scale=(4.78,1,1))
    for i,shoe in enumerate(boots):
        wiggle=.12*sin(12*u+i)*sin(pi*u) if beat==10 else 0
        key(shoe,f,location=deck+V(((-1.068,-.486,.38,.97)[i],-1.11,.006)) if beat>=9 else off,
            rotation_euler=(0,0,(-.367,.083,-.18,.36)[i]+wiggle))
    for i in range(4):
        porter(i,f,deck,beat,u)
    eye,target,lens=views[beat]
    anchor=V() if beat in (1,2,5) else deck
    if beat==2 and action:
        # The slats fill the frame before the reverse shot inside.
        push=ease(u,.49,1)
        eye=V(eye).lerp(V((-.11,-.44,1.03)),push)
        target=V(target).lerp(V((0,.26,.99)),push)
    if action and beat in (11,12):
        anchor=anchor-V((0,1.9*u,0))
    shot(cam,f,anchor+V(eye),anchor+V(target),lens*(1+.035*u))
jumps(cam,cam.data)
render(out,stop,[],want)
