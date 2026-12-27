"""The four red catches. A single mechanism from the same side in both demonstrations."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import box,egg,kit,group,parse,shot,key,render,things,ease,jumps,mat

out,_,half,want=parse(sys.argv)
setup='setup' in want
if setup:
    want.remove('setup')
action='action' in want
if action:
    want.remove('action')
s=kit.stage(bg='#efbe81')
s.render.resolution_percentage=50 if half else 100
s.eevee.taa_render_samples=4
kit.sun((.45,.54,-.74),2.6)
cam=kit.camera((0,-1,.4),(0,0,.2))
cam.data.clip_start=.008
iron='#34405a'
tin='#a9bfce'
red='#cb3531'
gold='#ffcd2a'
for j in range(5):
    box(0,.044,.12+.244*j,3.62,.08,.24,['#bc653e','#cd814f'][j%2])
    for side in (-1,1):
        for i in (.294,.882,1.43):
            egg((i*side,-.004,.091+.244*j),(.011,.005,.011),iron,.0008)
for j in range(9):
    box(0,-.093-.195*j,-.038,3.62,.192,.076,['#a05a39','#b87349'][j%2])
def bolt():
    box(0,-.049,.137,.045,.045,.225,tin,.002)
    box(0,-.049,.251,.075,.075,.04,red,.002)
    box(0,-.071,.192,.052,.044,.038,red,.002)
    box(0,-.102,.192,.098,.067,.028,red,.002)
def spread():
    box(0,0,0,.24,.14,.012,'#fdfaf0',.0018)
    box(0,.003,.035,.157,.086,.062,gold,.002)
    for x in (.024,.053):
        box(x,.002,.066,.002,.083,.002,'#d58c0d',0)
plate=group('butter dish',spread)
xs=[-.9,-.3,.3,.9]
def hand(j):
    skin=['#cf8b54','#d58e34','#ffac6f','#b66533'][j]
    cuff=['#dda433','#193776','#592f65','#2449a6'][j]
    egg((0,-.061,-.008),(.05,.074,.037),skin,.0014)
    # A full-width sleeve meets the cuff from behind.
    sleeve=kit.tube([(0,-.122,-.009,.047,.039),(0,-.27,-.009,.05,.043),
                     (0,-.58,-.009,.057,.048),(0,-1.44,-.009,.068,.054)],16,24)
    kit.ink_outline(kit.mesh('sleeve',sleeve,mat(cuff)),.002)
    egg((0,-.109,-.008),(.056,.026,.046),cuff,.002)
    for k in range(4):
        egg((.012,-.018-.016*k,.006),(.038,.011,.022),skin,.001)
    egg((-.014,-.029,.026),(.024,.037,.014),skin,.001)
hands=[group('handle',lambda j=j:hand(j)) for j in range(4)]
parts=[]
for x in xs:
    box(x,-.018,.221,.166,.035,.308,iron,.002)
    for i in (-1,1):
        for z in (.094,.342):
            egg((x+.062*i,-.039,z),(.009,.007,.009),tin,.001)
    for z in (.108,.307):
        box(x,-.061,z,.105,.069,.043,'#778ea4',.002)
    box(x,-.063,.028,.149,.124,.056,iron,.002)
    box(x,-.064,.057,.073,.064,.003,'#111828',0)
    parts.append((group('pin',bolt),things.spoon(),egg((0,0,0),(.026,.015,.009),gold,.001)))
kit.clean_light()
# 1..42 spoon picks up a pat and slides under the bolt. 43..66 four lifts.
# The numbered stills are also used by the earlier board.
stop = 146 if setup else 66 if action else 20
for f in range(1,stop+1):
    beat = (5 if f<=21 else 8 if f<=42 else 14) if action else f
    if setup:
        beat=20 if f<=18 else 1 if f<=72 else 4 if f<=92 else 9 if f<=116 else 11
    tick = f if action else {5:6,6:17,7:32}.get(f,42)
    dish = 4<=beat<=6
    key(plate,f,location=(-.9,-.49,.014) if dish else (0,0,-4))
    for j,(pin,spoon,pat) in enumerate(parts):
        x=xs[j]
        if setup:
            # One close view follows the pin all the way into its socket.
            lift=.108*(1-ease(f,30,54))+.009*(ease(f,54,57)-ease(f,57,60))
        elif action:
            lift=.108*ease(f,43+j*6,48+j*6)
        else:
            lift=.108 if f==1 or (f>=14+j) else .044 if f==2 else 0
        key(pin,f,location=(x,0,lift))
        active=(j==0 and 5<=beat<=10) or (11<=beat<=18)
        # Raise the spoon before travelling across the dish. The handle
        # slopes up toward the wrist, clear of the butter and the floor.
        t=ease(tick,16,40)
        y=-.516+.032*ease(tick,1,7)+.359*t
        z=.09+.094*ease(tick,7,17)-.034*ease(tick,22,32)+.009*ease(tick,36,42)+lift
        a=-1.85+.22*t+.25*lift/.108
        if setup and beat==9:
            a+=.075*math.sin(math.pi*(f-93)/23)
        if setup and beat==11 and j:
            enter=ease(f,115+3*j,128+3*j)
            y-=.52*(1-enter)
            z-=.032*(1-enter)
        loc=(x,y+.131*math.sin(a),z-.131*math.cos(a))
        key(spoon,f,location=loc if active else (0,0,-3),rotation_euler=(a,0,0),scale=(1.74,)*3)
        palm=(x,loc[1]-.018,loc[2])
        if active:
            # Bounds include the thumb and sleeve. The spoon alone can touch food.
            assert palm[2]>.065 and palm[1]+.014<-.136, (f,j,palm)
            if dish:
                assert palm[1]+.014<-.56 or palm[2]-.065>.081, (f,j,palm)
        key(hands[j],f,location=palm if active else (0,0,-3))
        key(pat,f,location=(x,y,z+.01) if active and tick>=5 else (0,0,-3))
    if dish:
        shot(cam,f,(-.363-.054*ease(f,73,92),-.86,.365),(-.9,-.534,.121),46)
    elif 11<=beat<=17 or beat==20:
        shot(cam,f,(0,-2.43+(.20*ease(f,1,18) if setup else 0),1.68),(0,-.04,.158),42)
    else:
        shot(cam,f,(-.715,-.878,.42),(-.9,-.101,.157+(.086*(1-ease(f,30,54)) if setup else 0)),44)
jumps(cam,cam.data)
render(out,stop,[],want)
