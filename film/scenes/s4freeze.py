"""Freeze inserts, in edit order, 24 fps. See cold/still_* in Dinner-pilot-edit.json.
Pass -- OUT [half] [frames] as for the other Part Four scenes.
"""
import json
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_common import dialogue
from four_kitchen import (kit, fx, phoboman, tiebi, rtv02, children, V, pose, box,
                          group, egg, kitchen, potato, tray, ivory, brass, pi, math, off,
                          parse, span, put, where, key, shot, jumps, render, X, Zt, ease, motion, stand, FILM)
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

    box(0,-.018,.203,.81,.064,.043,ivory)
    for x in (-.11,.12):
        line([(x-.12,-.018,.25),(x+.02,-.018,.42),(x+.16,-.018,.59)],.009,'#d7eaff')
panes=[group('cold.sash',pane) for _ in range(2)]
# The leaves retract into the outside frame. The pulls ride the inside rails
# at constant size. A second grip is low enough for a child on a step.
def pull():
    for z, height in ((1.553,.268),(1.057,.128)):
        box(0,.61,z,.047,.052,height,'#713c37')
        for side in (-1,1):
            box(0,.696,z+side*(height/2-.012),.04,.161,.023,'#714133')
handles = [group('cold.pull',pull) for _ in range(2)]
step = group('cold.step',lambda:box(.405,.394,.052,.461,.376,.104,'#ba7455'))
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
    box(-.705,-.165,1.358,.064,.06,.43,'#46507b')
    for z in (1.158,1.558):
        box(-.705,-.105,z,.048,.15,.03,'#46507b')
    box(-.405,-.04,1.393,.805,.014,.025,'#848895')
    box(-.216,-.042,1.663,.133,.018,.157,'#f57c62')
    for z in (.55,.99,1.372):
        box(-.402,.062,z,.68,.064,.043,'#94bcc7')
    for x in (-.581,-.39,-.219):
        egg((x,.066,.689),(.055,.032,.118),'#458959')
        box(x,.066,.817,.061,.042,.058,'#e7cc88')
hinge=V((1.875,.205,0))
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
# Rigid when frozen. One continuous strand, anchored to his helmet.
strand=line([(.161,-.087,1.228),(.247,-.115,1.413),(.26,-.125,1.56),
             (.227,-.122,1.607),(.194,-.127,1.573)],.017,'#ffcb51')
strand.shape_key_add(name='frozen')
melt=strand.shape_key_add(name='limp')
loose=kit.tube([(*pt,.017,.017) for pt in [
    (.161,-.087,1.228),(.26,-.115,1.314),(.317,-.125,1.224),
    (.36,-.106,1.043),(.375,-.111,1.094)]],n=20,m=10)
assert len(loose[0])==len(melt.data)
for vert,co in zip(melt.data,loose[0]):
    vert.co=co
h.skin(strand,['head'])
kit.clean_light()
shots = [
    ((-.9,-4.41,1.54),(.01,.05,1.32),43),
    ((.11,-2.34,1.32),(.344,-.43,1.225),48),
    ((.83,-3.22,1.55),(-.045,.24,1.48),40),
    ((.11,-2.34,1.32),(.344,-.43,1.225),48),
    ((-1.11,-2.74,1.86),(-2.236,.258,1.796),45),
    ((.88,-3.04,1.72),(-.343,.273,1.604),42),
    ((1.275,-2.573,1.607),(1.403,.132,1.362),44),
    ((-.44,-2.96,1.28),(.668,-.21,1.17),43),
    ((-.32,-3.41,1.94),(-.019,.203,1.951),46),
    ((-.25,-1.98,1.14),(.123,-.193,1.019),52),
    ((.67,-3.41,1.45),(-.039,.111,1.264),41),
    ((.67,-3.41,1.45),(-.039,.111,1.264),41),
]
shots += [((.23,-4.31,1.52),(-.143,.36,1.31),44)]*2
tin=tray()
spuds=[potato(),potato()]
vapour=[fx.Steam(.048,.175,19,count=10,seed=seed) for seed in (2,7)]
shots.append(((.0,-.8,1.46),(0,0,.98),54))

# These addresses are local to the continuous cold reel. The second robot
# demonstration stays contiguous so the cuts can follow "window" and "freezer".
stop = 804
starts = [(1,1),(56,2),(118,3),(181,4),(217,5),(291,6),(387,7),
          (432,8),(469,9),(509,15),(581,10),(627,13),(672,14),(717,11),(763,12)]
ends = dict(zip([n for _,n in starts],[s-1 for s,_ in starts[1:]]+[stop]))

# dinner.read splits the original take in the middle of the last space.
# Pho-boman speaks with the leaf floating in the broth.
bread = json.loads((FILM/'sound/board/dinner/bread.json').read_text())
split = bread['said'][1].rindex(' ')
_,lo,hi = bread['letters'][split]
cut = (lo+hi)/2
dialogue(h.face,bread['letters'][:split],8)
dialogue(h.face,[(k,a-cut,b-cut) for k,a,b in bread['letters'][split+1:]],188)


def pulse(f,centre,width=3):
    return max(0,1-abs(f-centre)/width)


def state(f,n):
    if n<=4:
        return 1-ease(f,137,162),0
    if n in (6,7,8,9):
        # The palm takes the weight until 25 degrees. The door coasts
        # through the rest of the swing while the arm recoils out of the arc.
        a = .44*ease(f,401,413)+1.74*ease(f,412,432)
        a += .038*math.sin(math.pi*ease(f,432,441))
        return ease(f,363,382),a
    if n in (10,13,14,11):
        return 1-ease(f,640,663)+ease(f,704,721),0
    if n==12:
        return 1-ease(f,763,780),0
    return 0,0


def hero(f,n):
    surprise = ease(f,33,45)-ease(f,178,190) if n!=8 else ease(f,432,444)
    reached = ease(f,4,36)
    shock = .034*math.sin(.97*f)*(ease(f,36,39)-ease(f,42,46))
    at = (.349,-.303,0)
    aim = (.124,-3.4,1.112)
    # Once the ice sets, even the idle breathing stops until the thaw.
    local = f if f<46 else 46+max(0,f-176)
    if n==8:
        local = min(f,449)
    base = stand(h,local,where(at,-.12),aim)
    targets = {'R':((.012+shock,-.596,.79+.07*ease(f,188,202)),
                     (-.27,-.8,.18),(0,0,1),.09,reached)}
    pose(h,f,at,-.12,aim,targets,base=base,tilt=shock)
    h.face.set(f,calm=1,happy=.74*(1-surprise),surprised=.81*surprise,
               afraid=.17*surprise,blink=pulse(f,26)+pulse(f,184),
               slosh=.27*math.sin(.17*f)*(1-surprise),swell=.09*(1-surprise))


def friend(f,n,x):
    if n==1:
        alarm=ease(f,30,49)
        pose(m,f,(-.53,.331,0),.761,(.359,-.24,1.16),lean=.02+.106*alarm)
        m.face.set(f,blink=pulse(f,27),o=.77*alarm)
    else:
        # Draw the left pull to centre. Let go before turning back to check.
        amount = ease(f,119,135)-ease(f,163,178)
        end = ease(f,165,180)
        target = V((-x,.584,1.551))
        aim = target.lerp(V((.35,-.303,1.12)),end)
        pose(m,f,(-.523,.295,0),2.82-.7*end,aim,
             {'R':(target,(.22,1,.19),(.95,-.1,.34),.35,amount)},
             lean=.09+.051*amount)
        m.face.set(f,o=0,blink=pulse(f,166))


def magnet(a,f,side,spot,yaw,target,way,palm,power=1):
    inv = where(spot,yaw).inverted()
    rotate = inv.to_3x3()
    return metal(robot,f,a,V(),side,inv@V(target),rotate@V(way),rotate@V(palm),
                 -.95,power,pole=(0,.7,-.51))


# Each RTV skin plate is bound rigidly to one bone. Compare the hand,
# fingers and forearm vertices in the sliding or turning prop's frame.
solids = {}
for obj,bone in robot.parts:
    if bone.startswith(('hand.','fore.','grip')) and not obj.name.split(':')[-1].startswith('gap'):
        data = np.empty(3*len(obj.data.vertices),dtype='f')
        obj.data.vertices.foreach_get('co',data)
        solids.setdefault(bone,[]).append(data.reshape((-1,3)))
solids = {b:np.concatenate(parts) for b,parts in solids.items()}
checks = []


def measure(f,n,world,bones,x,angle,solve=False):
    door = n==7
    side = '.L' if door else '.R'
    local = where(hinge,angle).inverted() @ world if door else world
    clouds = []
    for bone,points in solids.items():
        if bone.endswith(side):
            M = np.asarray(local @ bones[bone] @ robot.rest[bone].inverted())
            clouds.append(points @ M[:3,:3].T + M[:3,3])
    cloud = np.concatenate(clouds)
    if solve:
        # Keep the entire gripper on the near side of the panel. Against
        # the narrow handle, only the part inside its footprint needs to
        # clear the contact plane. Move along the door normal, never across it.
        cx,cz,width,height = (-.705,1.358,.032,.215) if door else (-x,1.553,.0235,.134)
        near = cloud[(np.abs(cloud[:,0]-cx)<width+.003) & (np.abs(cloud[:,2]-cz)<height+.003)]
        face = cloud[(cloud[:,0]>-.814)&(cloud[:,0]<.004)] if door else cloud
        back = float(face[:,1].max()) - (-.034 if door else .778) if len(face) else -1
        grip = float(near[:,1].max()) - (-.195 if door else .584) if len(near) else -1
        return max(0,back+.002,grip+.001)
    def gap(centre,extent):
        # A negative value indicates a vertex inside a solid.
        offset = np.abs(cloud-centre)-extent
        dist = np.linalg.norm(np.maximum(offset,0),axis=1)+np.minimum(offset.max(axis=1),0)
        return round(float(dist.min())*1000,3)
    if door:
        panel = gap((-.405,0,1.005),(.405,.034,.925))
        handle = gap((-.705,-.165,1.358),(.032,.030,.215))
    else:
        panel = gap((0,.84,1.758),(.854,.062,.79))
        handle = gap((-x,.61,1.553),(.0235,.026,.134))
    checks.append(dict(frame=f,shot=n,panel_mm=panel,handle_mm=handle))


def inspector(f,n,x,angle):
    a = dict(robot.hang)
    point = 1
    glow = 1
    scan = 0
    if n==5:
        # Hold the watcher in the jamb, then snap back from the window to
        # the frozen guest. The moving amber dot registers the discovery.
        spot,yaw = (-2.174,.194,0),.39
        look = ease(f,231,247)-ease(f,254,262)
        a['head'] = Zt(.26+.53*look) @ X(.27-.31*look-.08*pulse(f,272,7))
        scan = .7*(ease(f,228,237)-ease(f,254,258))-.47*ease(f,260,266)
        glow = .6+.4*ease(f,259,268)
    elif n in (6,14):
        spot,yaw = (-.924,.154,0),2.86
        ready,grab,pull,end = (335,358,363,382) if n==6 else (672,696,704,721)
        power = ease(f,ready,grab-7)
        a['head']=Zt(-.82+.58*ease(f,ready-7,grab)) @ X(.13+.22*power)
        # Both wheels on the same rail. The magnet sits on the face of
        # the pull, with space for the thumb between the handle and glass.
        if power>0:
            y = .571-.184*(1-ease(f,grab-8,grab))
            a = magnet(a,f,'R',spot,yaw,(-x,y,1.554),(0,0,-1),(0,1,0),power)
        scan = -.58+.45*ease(f,pull,end)
    elif n==7:
        spot,yaw = (.377,-.432,0),.12
        a['head']=Zt(1.09) @ X(.4)
        # First pull. The handle is offset from the solid door so the forearm
        # has room to rotate. Release as soon as the door has momentum.
        rotate=Zt(min(angle,.44))
        contact=hinge+rotate@V((-.705,-.208,1.36))
        contact.y -= .245*(1-ease(f,395,401))
        retract=ease(f,412,418)
        contact=contact.lerp(V((.808,-.673,1.272)),retract)
        a=magnet(a,f,'L',spot,yaw,contact,rotate@V((0,0,-1)),rotate@V((0,1,0)),
                 ease(f,387,395)-ease(f,421,431))
        scan=.56
    else:
        spot,yaw = (-.669,.212,0),.36
        a['head']=Zt(.7*ease(f,476,493)) @ X(.12-.38*ease(f,469,482))
        scan = -.42+1.29*ease(f,473,496)
        point = 1-ease(f,486,499)
    bones,world = put(robot,f,a,V(),spot,yaw)
    if n in (6,7,14):
        if n==7 and f>414:
            # Once the hand is outside the sweep, the opposite side of the
            # open door is no longer a constraint. Settle back onto both feet.
            shift=.134*(1-ease(f,413,419))
        else:
            shift=measure(f,n,world,bones,x,angle,True)
        assert shift<.24, (f,shift)
        if shift>0:
            # Follow through from the torso with the feet planted.
            root=Zt((angle if n==7 else 0)-yaw) @ V((0,-shift,0))
            a.update(motion.planted(robot,root))
            bones,world=put(robot,f,a,root,spot,yaw)
        measure(f,n,world,bones,x,angle)
        checks[-1]['lean_mm']=round(shift*1000,3)
    rtv02.scan(robot,f,glow=glow,spot=scan,point=point)


def family(f,n,x,opening):
    tremble = .014*math.sin(f*1.35)*opening
    if n in (13,14):
        alarm=ease(f,677,700)
        pull=ease(f,627,638)-ease(f,664,675)
        grip={'L':((x,.579,1.059),(-.16,1,.24),(0,1,0),.21,pull)}
        aim=V((x,.62,1.085)).lerp(V((-.78,.13,1.79)),alarm)
        pose(kid,f,(.413,.371,.104),-3.10+1.86*alarm,aim,grip,
             lean=.103*pull,tilt=-.127*alarm)
        kid.face.set(f,unsure=.87-.75*ease(f,659,666)+.83*alarm,
                     laugh=0,blink=pulse(f,675))
        return
    relief = ease(f,770,794) if n==12 else 0
    hug = n in (11,12)
    pos = V((.128,-.18,0))
    hands = {'L':((.034,-.315,.802+tremble),(-1,-.26,0),(0,1,0),.81,1-relief),
             'R':((.201,-.367,.733+tremble),(1,0,.22),(0,1,0),.72,1-relief)}
    aim = V((-.334,-1,1.12)).lerp(V((-.72,-.83,1.72)),relief)
    pose(kid,f,pos,-.18,aim,hands,lean=.12*(1-relief)+tremble,tilt=-.124+tremble)
    kid.face.set(f,unsure=.97*(1-relief),laugh=.92*relief,
                 blink=pulse(f,602)+pulse(f,736))
    if hug:
        settle = ease(f,717,741)
        tp={'L':((.294,-.206,.892),(0,-1,-.12),(-1,0,0),.24,settle),
            'R':((-.05,-.221,.855),(.6,-.6,0),(1,1,0),.34,settle)}
        pose(mum,f,(-.094,.12,0),.29,(.216,-.549,1.012),tp,
             lean=.109+.132*settle,tilt=.151*relief)
        mum.face.set(f,shocked=.76*(1-relief),blink=.95*relief+pulse(f,744))


def frame_camera(f,n,first):
    eye,aim,lens=shots[n-1]
    u=ease(f,first,ends[n])
    eye,aim=V(eye),V(aim)
    if n in (2,4):
        # Exact match across the shot of Tiebi shutting the sash.
        pass
    elif n in (13,14):
        reveal=ease(f,657,684)
        eye=V((.309,-2.457,1.447)).lerp(eye,reveal)
        aim=V((.464,.43,1.292)).lerp(aim,reveal)
    elif n==8:
        eye.y+=.31*u
    elif n==7:
        eye.x+=.134*u
        aim.x+=.17*u
    elif n==5:
        eye.y+=.35*u
    elif n==6:
        eye.x+=.445*u
        aim.x+=.15*u
    elif n==15:
        eye.x+=.079*(u-.5)
    elif n not in (11,12):
        eye.y+=.108*u
    shot(cam,f,eye,aim,lens)


frames = span(want,stop)
before_spuds = max((i for i in frames if i<509),default=None)
after_spuds = min((i for i in frames if i>580),default=None)
for f in frames:
    first,n=next(pair for pair in reversed(starts) if pair[0]<=f)
    opening,angle=state(f,n)
    # Each casement telescopes into its jamb rather than entering the fridge.
    for sign,panel,handle in zip((-1,1),panes,handles):
        key(panel,f,location=(sign*(.417+.284*opening),.84,1.758),
            scale=(1-.568/.812*opening,1,1))
        key(handle,f,location=(sign*(.09+.568*opening),0,0))
    x=.09+.568*opening
    key(leaf,f,rotation_euler=(0,0,angle))
    key(step,f,location=(0,0,0) if n in (13,14) else off)
    # Frost advances from his hand. Hold the final pose for the narrator.
    ice_level = .82*(ease(f,31,77)-ease(f,160,187)) if n<=4 else .82*ease(f,431,455) if n==8 else 0
    frost.at(f,ice_level)
    wind = opening if n not in (10,11,12) else .16*opening
    snow.at(f,.69*opening)
    draft.at(f,wind)
    chill.at(f,ease(angle,.2,1.2))
    melt.value = 1-(ease(f,33,50)-ease(f,173,191)) if n<=4 else 1-ease(f,433,448)
    melt.keyframe_insert('value',frame=f)
    for actor in (h,m,robot,kid,mum):
        key(actor.rig,f,location=off)
    if n in (1,2,3,4,8):
        hero(f,n)
    if n in (1,3):
        friend(f,n,x)
    if n in (5,6,7,9,14):
        inspector(f,n,x,angle)
    if 10<=n<=14:
        family(f,n,x,opening)
    key(tin,f,location=(0,0,.89) if n==15 else off)
    if f in (509,frames[0],after_spuds):
        for puff in vapour:
            puff.past.clear()
    if n==15 or f in (frames[0],before_spuds,after_spuds):
        for i,spud in enumerate(spuds):
            at=V((-.114+.228*i,0,.98))
            key(spud,f,location=at if n==15 else off,rotation_euler=(0,0,.32-.65*i))
            vapour[i].at(f,.85 if n==15 else 0,at+V((0,0,.051)))
    frame_camera(f,n,first)
    signal.at(f,ease(f,473,501) if n==9 else 0,cam,
              ease(f,480,507) if n==9 else 0,
              ease(f,472,479)-ease(f,500,507) if n==9 else 0)

jumps(cam,cam.data)
if checks:
    Path(out).mkdir(parents=True,exist_ok=True)
    (Path(out)/'freeze-clearance.json').write_text(json.dumps(checks,indent=2)+'\n')
    for row in checks:
        if min(row['panel_mm'],row['handle_mm'])<0:
            raise RuntimeError(f"Hand through kitchen prop: {row}")
    for n in (6,7,14):
        rows = [r for r in checks if r['shot']==n]
        if rows:
            print('Freeze contact',n,len(rows),'minimum (mm)',
                  {k:min(r[k] for r in rows) for k in ('panel_mm','handle_mm')},flush=True)
render(out,stop,[],want)
