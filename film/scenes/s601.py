"""One More Time, curtain reveal. Local frame 1 = 00:28 of the story mix."""
import json, math, sys
from pathlib import Path
film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film),str(film/'scenes')]
from four_kitchen import (kit, group, egg, box, primm, windman, rtv02, key,
                          pose, shot, jumps, moods, render, X, Zt)
from four_common import dialogue
from scene import ease

out, part, *want = sys.argv[sys.argv.index('--')+1:]
stop = 360
s = kit.stage(bg='#251735')
s.render.threads_mode = 'FIXED'
s.render.threads = 2
s.eevee.taa_render_samples = 4
s.render.resolution_percentage = 50 if want else 100
kit.sun((.45,.54,-.74),2.6)
cam = kit.camera((0,-5,1),(0,0,1))
for j in range(-19,13):
    box(0,.21*j,-.041,12,.208,.08,('#ad6343','#ca7a49','#bc704d')[j%3],.001)
box(0,2.4,2,12,.1,4,'#352438')
for x in range(-6,7):
    box(x,2.28,1.9,.09,.12,3.8,'#6c3a36')
box(0,2.19,.19,12,.13,.22,'#ac5934')
for z in (1.1,2.65):
    box(0,2.18,z,12,.08,.05,'#cf8351')

def curtain():
    for j in range(24):
        x=.07+.17*j
        egg((x,0,1.84),(.13,.135,2.95),('#9f1737','#76132d','#b02240')[j%3],0)
        box(x,-.115,.125,.18,.018,.033,'*#fdb44a',0)
wings=[group('velvet',curtain) for _ in range(2)]

def broken(tilt):
    # Flattened seat, splayed feet and an off-square back, one complete silhouette.
    for sign in (-1,1):
        for y in (-.18,.18):
            leg=group('bent leg',lambda:box(0,0,-.19,.052,.054,.38,'#473448'))
            leg.location=(sign*.19,y,.139)
            leg.rotation_euler.y=-sign*1.27
        box(sign*.215,.195,.34,.047,.045,.45,'#524057')
    box(0,0,.165,.54,.47,.093,'#801632')
    box(0,-.007,.205,.52,.45,.055,'#ed4544')
    back=group('crooked back',lambda:box(0,0,0,.532,.083,.32,'#c22a39'))
    back.location=(0,.191,.51)
    back.rotation_euler.y=tilt
    for x in (-.19,.19):
        egg((x,.143,.51-.17*x),(.016,.01,.016),'*#ffb545')
for x,a,tilt in [(-1.25,-.13,.22),(0,.1,-.28),(1.25,-.22,.13)]:
    group('broken chair',lambda:broken(tilt),(x,.03,0),a)

bot=rtv02.build()
lad=primm.build()
wind=windman.build()
moods(lad.face,3)
rtv02.crisp(bot)
for actor,k,start in [(lad,'601c',11),(wind,'601e',251)]:
    dialogue(actor.face,json.loads((film/f'sound/board/{k}_0.json').read_text())['letters'],start)

def disk():
    egg((0,0,0),(.227,.026,.227),'*#efa542')
    egg((0,-.013,.003),(.216,.027,.216),'*#fff1a0')
    for x,z,r in ((-.095,.103,.043),(-.142,.035,.019),(.086,-.11,.031)):
        egg((x,-.039,z),(r,.004,r),'*#fbd374')
moon=group('moon',disk)
frames = list(map(int,want)) if want else range(1,stop+1)
for f in frames:
    open_amount=ease(f,4,52)
    for i,side in enumerate((-1,1)):
        key(wings[i],f,location=(side*(2.18*open_amount+.035*math.sin(f*.14)*open_amount),-.48,0),
            scale=(side*(1-.35*open_amount),1,1))
    glance=ease(f,66,100)-ease(f,213,247)
    turn=-.4+.74*ease(f,115,192)+.25*ease(f,245,268)-.94*ease(f,310,351)
    bot.pose(f,{**bot.hang,'head':Zt(turn) @ X(.31*glance+.06*math.sin(f*.07))})
    key(bot.rig,f,location=(0,1.02,0))
    rtv02.scan(bot,f,glow=1,spot=math.sin(.05*f),point=.9)
    nod=ease(f,52,87)-ease(f,205,238)
    lower=.24*ease(f,302,353)
    pose(lad,f,(-2.04,-1.23,0),.8,(0,1,1.97-1.6*nod),
         {k:((-1.76+sg*.16,-1.53,.96-lower+.014*math.sin(.08*f)),(-sg,-.2,0),(-sg,0,.4),.37)
          for k,sg in [('L',1),('R',-1)]},tilt=-.15*nod)
    key(moon,f,location=(-1.76,-1.53,.96-lower+.014*math.sin(.08*f)))
    point=ease(f,232,260)-ease(f,297,326)
    pose(wind,f,(2.21,-1.37,0),-1.32,(0,.9,1.84-1.45*point),
         {'R':((1.49,-1.23,.89),(-.5,0,-1),(0,1,0),.12,point)},lean=.16*point)
    if f<121:
        shot(cam,f,(0,-7.75+.48*ease(f,1,120),1.69),(0,0,1.15-.28*nod),39)
    elif f<210:
        u=ease(f,121,224)
        shot(cam,f,(-.75+1.5*u,-3.18,1.19),(0,.08,.29),29)
    elif f<293:
        shot(cam,f,(.19,-4.75,1.42),(1.99,-1.28,1.34-.32*point),43)
    else:
        shot(cam,f,(-.46,-6.58,1.57),(-.32,0,1.1-.16*ease(f,310,355)),38)
jumps(cam,cam.data)
if want:
    for f in frames: primm.coat(lad,f,f)
else:
    primm.coat(lad,1,stop)
render(out,stop,[],want)
