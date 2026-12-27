"""The four red catches. A single mechanism from the same side in both demonstrations."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import box,egg,kit,group,parse,shot,key,render,things

out,_,half,want=parse(sys.argv)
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
    egg((0,-.67,-.009),(.068,.79,.055),cuff,.002)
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
    parts.append((group('pin',bolt),things.spoon(),egg((0,0,0),(.026,.015,.013),gold,.001)))
kit.clean_light()
for f in range(1,21):
    key(plate,f,location=(-.9,-.49,.014) if 4<=f<=6 else (0,0,-4))
    for j,(pin,spoon,pat) in enumerate(parts):
        x=xs[j]
        lift=.108 if f==1 or (f>=14+j) else .044 if f==2 else 0
        key(pin,f,location=(x,0,lift))
        active=(j==0 and 5<=f<=10) or (11<=f<=18)
        t=max(0,min(1,(f-5)/3))
        y=-.484*(1-t)-.112*t
        z=.092+.065*t+lift
        a=-1.24+.32*t+.46*lift/.108
        loc=(x,y+.131*math.sin(a),z-.131*math.cos(a))
        key(spoon,f,location=loc if active else (0,0,-3),rotation_euler=(a,0,0),scale=(1.74,)*3)
        key(hands[j],f,location=(x,loc[1]-.018,loc[2]) if active else (0,0,-3))
        key(pat,f,location=(x,y,z+.008) if active and f<17 else (0,0,-3))
    if f in (4,5,6):
        shot(cam,f,(-.75,-1.053,.52),(-.9,-.473,.081),48)
    elif 11<=f<=17 or f==20:
        shot(cam,f,(0,-2.43,1.68),(0,-.04,.158),42)
    else:
        shot(cam,f,(-.757,-.8,.41),(-.9,-.056,.157),44)
render(out,20,[],want)
