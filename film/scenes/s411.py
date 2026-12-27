"""411. Budapest receives the all-clear, down to the last little door."""
import os,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
from math import sin,pi
import bpy,kit,motion
from mathutils import Vector as V
from sets import harbour
from sets.home import group
from heroes import rtv02
from four_common import Board
from four_quay import sign,quay,tray,block,potato
from four_chase import cube,dot,fridge,cuckoo,drawer
from four_street import folded,carry,column,flat
from scene import shot,key,ease,jumps,render
from two_common import parse,span,X,Yt,Zt,where,put
from s304_merge import metal,cargo
from s308_soup import march
from spark import Spark

parts={'city':('411a',),'clock':('411b','411c'),'river':('411d','411e')}
out,part,half,want=parse(sys.argv,tuple(parts))
b=Board(*parts[part])
s=kit.stage(bg='#ffebcc') if part=='clock' else kit.stage(night=harbour.LOOK['sunrise'])
if half:s.render.resolution_percentage=50
cam=kit.camera((0,-5,2),(0,0,1))
cam.data.clip_end=1600
if part!='clock':
    quay()
    pan=tray()
    pan.location=(2,0,.022) if part=='city' else (3.104,2.573,.004)

if part=='city':
    board=sign()
    for i in (-1,1):
        block('runner',(2+i*1.47,.62,2.17),(.07,.07,1.3),flat('#6e5561'))
    guard=rtv02.build()
    rtv02.crisp(guard)
    for i in (-1,0,1):
        for j in (0,1):
            for t in ((0,1,2) if i==0 else (0,1)):
                spud=potato()
                spud.location=(1.705+.641-.144*j,-.162+.19*i,1.20+.139*t)
                spud.rotation_euler=(.8*i,.21*j,pi/2)
    paths=[]
    for j in range(3):
        y=-4.6-5.8*j
        for i in (-3,-2,-1,1,2,3):
            x=2+6.6*i
            h=5.6+((i-j)%3)*.51
            wall=('#d48771','#fdc78b','#e6a692','#b67367')[(i+2*j)%4]
            cube((x,y,h/2),(5.43,3.8,h),wall,0)
            for z in (h,h-2.7):
                cube((x,y,z),(5.61,4.03,.18),'#fee6c2',0)
            cube((x,y,h+.18),(5.68,4.08,.23),'#fff9ec',0)
            cube((x-1.6,y,h+.55),(.41,.44,.77),'#913e37',0)
            cube((x-1.6,y,h+1),(.48,.49,.16),'#fff8f1',0)
            for k in (-1,0,1):
                for z in (h-1.32,h-3.98):
                    cube((x+k*1.62,y-1.934,z),(1.05,.08,1.64),'#534464',0)
                    cube((x+k*1.62,y-1.99,z-.84),(1.26,.24,.13),'#fffaf0',0)
            if abs(i)==3: continue
            end=V((x,y-2.01,h-1.32))
            pts=kit.smooth([(2,.62,3.16),(2,-1,6.8),(2+.32*(x-2),y,8.35),
                            (x,y-2.61,h+.87),tuple(end)],58)
            eye=block('scanner',(0,0,0),(.93,.05,.19),flat('#ffb224'))
            arrival=38+16*j+10*(abs(i)-1)+(4 if i>0 else 0)
            paths.append((Spark(pts,.055),eye,end,arrival))

if part=='clock':
    kit.sun((.16,.82,-.63),3)
    old=set(bpy.data.objects)
    cube((0,0,-.074),(4.1,2.86,.148),'#9f5536')
    cube((0,.93,1.31),(4.1,.14,2.62),'#98d7bc')
    for d in (-1,1):
        cube((d*2,0,1.31),(.1,2.86,2.62),'#f8cb9d')
    cold=fridge()
    cold.location=(-1.19,.47,0)
    def fridge_door():
        cube((.405,0,1.012),(.81,.08,1.84),'#fff1c8')
        cube((.405,-.043,1.405),(.803,.008,.018),'#84463b')
        cube((.7,-.087,1.16),(.049,.09,.38),'#bf3533')
        dot((.192,-.052,1.65),(.092,.025,.092),'#ec4142')
    leaf=group('door',fridge_door,(-1.595,.042,0))
    # Blue recess behind the open casement. Fabric swings back to vertical.
    cube((1.22,.72,1.51),(.98,.06,1.57),'#88c3e1')
    cube((1.22,.54,.67),(1.34,.83,.082),'#fffadd')
    for x in (.694,1.742):
        cube((x,.45,1.51),(.09,.63,1.65),'#fff5cd')
    cube((1.22,.45,2.31),(1.16,.63,.089),'#fff5cd')
    def casement():
        for x in (-.94,-.475,-.027):
            cube((x,0,0),(.055,.058,1.54),'#fff7cf')
        for z in (-.742,0,.742):
            cube((-.484,0,z),(.969,.06,.056),'#fff7cf')
        cube((-.91,-.06,0),(.052,.073,.22),'#c83933')
    sash=group('casement',casement,(1.699,.095,1.51))
    def fabric():
        for k in range(4):
            cube((k*.066,-.025*(k%2),-.79),(.081,.059,1.58),'#ea605b' if k%2 else '#bd3445')
    cloth=group('curtain',fabric,(1.731,.063,2.426))
    h=rtv02.build()
    rtv02.crisp(h)
    room=bpy.data.collections.new('cutaway')
    for obj in set(bpy.data.objects)-old:
        room.objects.link(obj)
    for dx,dz in ((4.1,0),(0,2.62),(4.1,2.62)):
        item=bpy.data.objects.new('repeat',None)
        bpy.context.collection.objects.link(item)
        item.instance_type='COLLECTION'
        item.instance_collection=room
        item.location=(dx,0,dz)
    cube((2.05,0,5.25),(8.2,2.86,.16),'#9f5536')
    # Separate close-up set. Its robot stays out of the repeated flats.
    cube((20,.11,1.8),(8,.22,6),'#98d7bc')
    clock,bird,hatch=cuckoo()
    clock.location=(20,0,1.59)
    watcher=rtv02.build()
    rtv02.crisp(watcher)

if part=='river':
    h=rtv02.build()
    rtv02.crisp(h)
    walk=march(h)
    case=folded()
    # The last rank disappears ahead of the sign carrier.
    troops=column(h,[(i*1.62,1.72*j) for i in range(-1,2) for j in range(1,9)])
    crisper=drawer()
    diver=rtv02.build()
    rtv02.crisp(diver)

kit.clean_light()
for f in span(want,b.stop):
    n,u=b.cut(f)[-1],b.along(f)
    if n=='a':
        board.at(f,1,1)
        key(board.panel,f,location=(0,.62,2.7))
        r=V((.085,-.108,-.068))
        arms=dict(guard.hang)
        for k in 'LR':
            arms=cargo(guard,f,arms,r,k,V((0,-.6,1.06))+r)
        put(guard,f,arms,r,(1.685,-.247,0),pi/2)
        rtv02.scan(guard,f,point=1,spot=0,glow=1)
        fly=ease(f,-15,99)
        shot(cam,f,(5+6*fly,-7-25*fly,7.7+22*fly),(2,-.12-10*fly,2.35),37-10*fly)
        for beam,eye,end,arrive in paths:
            start=arrive*.62-21
            beam.at(f,ease(f,start,arrive),cam,ease(f,start+21,arrive+19),
                    ease(f,start,start+6)-ease(f,arrive,arrive+9))
            key(eye,f,location=end,scale=(.0001+ease(f,arrive-2,arrive+5),1,1))
    if n=='b':
        # First visit is the cold wind. The all-clear comes much later in the cut.
        action=os.getenv('FOUR_NIGHT')=='clock'
        close_frame=(f-60)*2.1 if action else f
        clos=ease(close_frame,3 if action else 14,49 if action else 57)
        l=.97*(1-clos)
        w=-.83*(1-clos)
        key(leaf,f,rotation_euler=(0,0,-l))
        key(sash,f,rotation_euler=(0,0,-w))
        key(cloth,f,rotation_euler=(-.08,.29*sin(f*.22)*(1-ease(close_frame,44,86)),0))
        r=V((0,0,-.108+.046*clos))
        a={**h.hang,**motion.planted(h,r)}
        a['head']=Zt(-.41+.84*ease(f,19,44)-.43*ease(close_frame,53,72)) @ X(.27-.17*clos)
        release=1-ease(close_frame,51,72)
        for side,hinge,angle,offset in [('L',V((1.699,.095,1.51)),-w,(-.91,-.095,0)),
                                      ('R',V((-1.595,.042,1.16)),-l,(.7,-.125,0))]:
            target=hinge+Zt(angle)@V(offset)+V((0,.378,0))
            a=metal(h,f,a,r,side,target,(0,0,-1),Zt(angle)@V((0,1,0)),.18,release)
        put(h,f,a,r,(0,-.378,0),0)
        rtv02.scan(h,f,point=1,spot=sin(f*.095),glow=1)
        shot(cam,f,(2.05,-11.65+.65*u,2.6),(2.05,0,2.57),39)
    if n=='c':
        t=f-96
        peek=ease(t,8,18)-ease(t,18,23)+ease(t,28,40)
        close=ease(t,42,59)
        yaw=1.7*(1-close)
        key(hatch,f,rotation_euler=(0,0,yaw))
        key(bird,f,location=(0,-.255+.295*peek,.24+.018*sin(.65*t)*(1-peek)))
        base=(20.834,-.756,0)
        turn=-1.48
        inv=where(base,turn).inverted()
        wait=.175*(1-ease(t,30,42))+.21*ease(t,59,71)
        touch=V((20.082,-.135,1.83))+Zt(yaw)@V((-.14,-.014,0))+V((wait,-.26*wait,0))
        a=dict(watcher.hang)
        r=V((0,0,-.094))
        a.update(motion.planted(watcher,r))
        a['head']=Zt(.16)@X(.14+.13*sin(.16*t)*(1-close))
        a=metal(watcher,f,a,r,'R',inv@touch,inv.to_3x3()@V((-.97,.11+close,0)),(0,0,-1),index=True)
        put(watcher,f,a,r,base,turn)
        rtv02.scan(watcher,f,point=1,spot=.32+.3*peek,glow=1)
        shot(cam,f,(20.12,-2.46+.63*u,1.89),(20.42-.27*u,-.225,1.83),47+12*u)
    if part=='river':
        # The embankment steps become steeper below the surface.
        def depth(y):
            return -.257*max(0,y-2.92)-.395*max(0,y-5.21)
        seconds=(f-121)/24
        a,r,dist=walk.at(seconds)
        y=5.47+dist
        spot=V((.5,y,depth(y)))
        hand=V((-.99,-.29,.29+r.z+.07))
        a=carry(h,f,a,r,hand)
        put(h,f,a,r,spot,pi)
        rtv02.scan(h,f,point=1,spot=0,glow=1)
        key(case,f,location=where(spot,pi)@hand,rotation_euler=(0,0,pi))
        # Instance only the marcher, never the green sign.
        for item,dx,dy in troops:
            row=y+dy
            key(item,f,location=(dx*(1+.19*max(0,2-row)),dy,depth(row)-spot.z))
        lift=ease(f,125,155)
        land=ease(f,154,170)
        retract=ease(f,171,199)
        basket=V((3.945,3.91-.69*lift-.58*land,-1.07+1.24*lift-.165*land))
        key(crisper,f,location=basket)
        # Turn on his side under the surface. Only the returning arm breaks the water.
        roll=-1.24
        Q=Yt(roll)
        shoulder=V((3.945,3.98-.77*lift,-1.62+1.14*lift-.94*retract))
        root=shoulder-Q@V(diver.joints['arm.L'][0])
        point=basket+V((0,.278,.175-.39*retract))
        arm=metal(diver,f,dict(diver.hang),V(),'L',Q.inverted()@(point-root),Q.inverted()@V((0,0,1)),(0,-1,0))
        put(diver,f,arm,V(),root,0)
        key(diver.rig,f,rotation_euler=(0,roll,0))
        rtv02.scan(diver,f,point=0,spot=0,glow=0)
        if n=='d':
            shot(cam,f,(-4.2+5.9*u,-8.5+5*u,5.7-2.22*u),(.5,2+1.3*u,.6),31)
        else:
            shot(cam,f,(3.87+.42*u,-1.9+1.83*u,1.62-.51*u),(2.38+1.17*u,3.79-1.03*u,.31-.23*u),41+10*u)

if part=='clock':jumps(cam,cam.data,*[o for o in (h.rig,watcher.rig) if o.animation_data and o.animation_data.action])
elif part=='river':jumps(cam,cam.data,h.rig,diver.rig)
else:jumps(cam,cam.data)
render(out,b.stop,b.sounds,want)
