"""Encore. The audience sees the extra red silk go into Dad's breast pocket.
Run with -- OUT 504p [half] [frames], then 504q, 504r, 504s.
"""
from pathlib import Path
from math import sin, cos, pi
import sys

film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film), str(film/'scenes'), str(film/'board')]
from five_common import begin, speak
from five_magic import magician, hat, pinch, GOLD
from five_audience import parent
from four_kitchen import box, egg, shot, pose, key, ease, motion, kit, V, render, mat
from s07_people import tips

args = list(sys.argv)
i = args.index('--') + 2
if args[i].startswith('s504'):
    args[i] = args[i][1:]
out, name, stop, frames, want, cam = begin(args)


def silk():
    """Pleated silk pinched at its upper corner, with a gold rolled edge."""
    points, faces = [], []
    rows, cols = 30, 36
    for j in range(rows+1):
        v = j/rows
        for i in range(cols+1):
            u = i/cols
            x = (.012+.124*v**.72)*(u-.5)
            y = (.002+.013*v)*sin(7*pi*u+.86*v)
            z = -v*(.167-.041*abs(2*u-1)+.006*sin(6*pi*u))
            points.append((x,y,z))
            if i and j:
                a = len(points)-1
                faces.append((a-1,a,a-cols-1,a-cols-2))
    obj = kit.mesh('scarlet silk', (points,faces), mat('#fa1024'))
    obj.data.materials.append(mat('#ffce49'))
    for poly in obj.data.polygons:
        row,col = divmod(poly.index,cols)
        if row == rows-2 or col in (1,cols-2):
            poly.material_index = 1
    obj.shape_key_add(name='loose')
    fold = obj.shape_key_add(name='gather')
    for pt in fold.data:
        pt.co.x *= .48
        pt.co.y *= .55
        pt.co.z *= .54
    return obj,fold


def carry(f, at, fold, sway=0):
    key(fabric,f,location=at,rotation_euler=(0,sway,0))
    key(pleat,f,value=fold)


def react(person, f, turn, nod, surprise, blink):
    key(person.head,f,rotation_euler=(nod,.035*sin(.12*f),turn))
    key(person.mouth,f,scale=(.035-.016*surprise,.008,.012+.012*surprise))
    for eye in person.eyes:
        key(eye,f,scale=(.91,1,(.78+.12*surprise)*max(.07,min(1,abs(f-blink)/2))))


# Match the star backdrop, table and hat in 505.
box(0,1.35,1.7,12,.1,3.8,'*#0e1028',0)
for i in range(50):
    egg((1.45*sin(i*8.13),1.27,1.18+1.15*cos(i*3.13)),(.011,.005,.011),'*#ffeeac',0)
for sign in (-1,1):
    for i in range(12):
        egg((sign*(1.46+i*.19),.95,1.6),(.129,.128,2.4),('#aa2037','#841334')[i%2],0)
box(0,-.47,.45,.32,.28,.90,'#57203f')
box(0,-.47,.91,.66,.5,.035,GOLD,.002)
box(0,-.47,.935,.66,.5,.015,'#9b2856',.001)
top = hat(lined=False)
top.location = (0,-.47,1.174)
top.rotation_euler.x = pi
man = magician()
dad = parent(0,standing=True,at=(-.59,0,0))
mum = parent(1,standing=True,at=(.64,0,0))
# The top of the breast pocket is 1.20 m above the stage.
box(-.48,-.155,1.144,.136,.019,.112,'#3982c6',.002)
box(-.48,-.16,1.193,.142,.023,.017,'#263d6e',.001)
box(-.48,-.174,1.187,.134,.003,.004,'#92d3fa',0)
pocket = V((-.48,-.134,1.219))
fabric,pleat = silk()
if name == '504p':
    original,_ = silk()
    original.location = (.40,-.28,1.22)
    mum.arm(None,-1,(-.25,-.09,1.10),(-.15,-.205,1.126),(-.24,-.28,1.22))
if name == '504q':
    hidden,folded = silk()
    hidden.location = pocket
    folded.value = 1
if name in ('504r','504s'):
    speak(man,name)
motion.blink(man.face,18)
motion.blink(man.face,76)

for f in frames:
    breath = sin(f*.11)
    if name == '504p':
        # The father looks at the audience as the magician straightens his lapel.
        move = ease(f,5,39)
        drop = ease(f,41,63)
        back = ease(f,68,93)
        target = V((-.24,-.34,1.31)).lerp(V((-.48,-.16,1.399)),move)
        target.z -= .18*drop
        target += V((.21,-.19,-.09))*back
        grip = pinch(target+V((-.039,.002,-.033)),(-1,.06,-.72),.63*(1-back))
        base = V((0,-.04,0))
        bones,W = pose(man,f,base,-.72,(-.58,-.16,1.37),{'R':grip},lean=.07*move)
        fingers = tips(man,W,bones,'R')
        planted = ease(f,35,46)*(1-back)
        correction = (target-fingers)*planted
        key(man.rig,f,location=base+correction)
        carry(f,(fingers+correction+V((0,0,.009))).lerp(pocket,ease(f,59,65)),ease(f,29,53),-.22*sin(pi*move))
        react(dad,f,.44*(1-ease(f,2,23)),-.05,.05,30)
        react(mum,f,-.44,-.04,0,56)
        # Keep the second silk clearly separated from the one in Mum's hand.
        push = ease(f,1,39)
        shot(cam,f,(-.34,-3.84+2.55*push,1.56-.30*push),
             (-.36,-.12,1.465-.19*push),53+13*push)
    elif name == '504q':
        offer = ease(f,1,20)-ease(f,29,55)
        pass_to = ease(f,20,25)
        lower = ease(f,54,76)
        cross = ease(f,27,54)
        flourish = ease(f,77,96)
        mother_tip = V((-.24-.115*offer,-.28-.11*offer,1.22+.235*offer))
        mum.arm(f,-1,(-.25,-.09,1.10+.12*offer),mother_tip+V((.09,.075,-.094)),mother_tip)
        at = mother_tip+V((.64,0,0))
        target = V((.285,-.39,1.455)).lerp(V((0,-.47,1.475)),cross)
        target.z += .055*(1-ease(f,1,20))+.06*sin(pi*cross)-.286*lower+.228*flourish
        target.x += .193*flourish-.15*(1-ease(f,1,20))
        grip = pinch(target+V((.008,-.03,-.034)),(.12,-.63,-1),.58*(1-flourish))
        base = V((0,0,0))
        bones,W = pose(man,f,base,.26-.46*cross,target,{'L':grip},lean=.18*lower)
        fingers = tips(man,W,bones,'L')
        correction = (target-fingers)
        key(man.rig,f,location=base+correction)
        fall = ease(f,75,84)
        carry(f,at.lerp(fingers+correction,pass_to).lerp(V((0,-.47,1.05)),fall),
              ease(f,59,80),.24*sin(pi*cross))
        react(mum,f,-.45,.08+.27*lower,.48*lower,33)
        react(dad,f,.39,.11+.23*lower,.44*lower,18)
        shot(cam,f,(.22,-3.86+1.89*lower,1.93),(.18-.11*lower,-.32,1.45-.24*lower),52)
    elif name == '504r':
        check = ease(f,17,36)
        touch = ease(f,30,52)
        pull = ease(f,55,78)
        raise_up = ease(f,70,91)
        point = ease(f,5,19)*(1-ease(f,34,65))
        pose(man,f,(0,0,0),-.54,(-.59,0,1.53),
             {'R':((-.32,-.34,1.28),(-1,.18,.11),(0,0,1),.04,point)},tilt=.12*point)
        local_tip = V((.24,-.14,.706)).lerp(V((.11,-.156,1.219)),touch)
        local_tip += V((.05,-.13*pull,.205))*pull+V((.11,-.075,.20))*raise_up
        wrist = V((.24,-.11,.86)).lerp(V((.237,-.218,1.154)),touch)
        wrist += V((.019,-.109,.145))*pull+V((.06,-.03,.176))*raise_up
        dad.arm(f,1,(.247+.079*touch+.049*pull,-.16*touch,1.08+.135*pull+.026*raise_up),wrist,local_tip)
        # Keep the fabric motionless inside the pocket until fingers close.
        lift = V((-.59,0,0)) + local_tip
        lift.y += .022*(1-pull)
        carry(f,pocket.lerp(lift,ease(f,51,55)),1-pull,.29*sin(pi*pull))
        react(dad,f,.41-.25*check+.38*pull,.55*check-.61*pull,pull,38)
        react(mum,f,-.56,.12-.15*pull,pull,23)
        shot(cam,f,(-.43,-3.15+1.23*check-1.42*pull,1.46),(-.32,-.16,1.53-.218*check+.22*pull),53)
    else:
        sweep = ease(f,22,58)
        pose(man,f,(0,0,0),-.32+.61*sweep,(-.55+2*sweep,-.24-2.56*sweep,1.5-.31*sweep),
             {'L':((.39,-.36,1.37+.20*sweep),(.73,-.51,.19),(0,0,1),.06,sweep)},
             tilt=-.08*breath)
        react(mum,f,-.45,.07*breath,0,24)
        react(dad,f,.45,.04*breath,0,50)
        dad.arm(f,1,(.375,-.16,1.241),(.316,-.357,1.475),(.27,-.361,1.624))
        carry(f,(-.32,-.361,1.624),0,.05*breath)
        shot(cam,f,(.16,-3.18+.09*sweep,1.62),(.014*sweep,0,1.64),62)

kit.clean_light()
render(out,stop,[],want)
