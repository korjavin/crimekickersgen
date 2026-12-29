"""Part Five. Final stage, moon, spotlight, encore and empty hall.
blender -b --python scenes/s503.py -- OUT 504a half [frame ...]
"""
import math
from pathlib import Path
import random
import sys
film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film), str(film/'scenes'), str(film/'board')]
from four_kitchen import kit, primm, moods, pose, box, egg, group, motion, key, shot, render, span, parse, ease
from heroes import daughter

from five_common import begin, speak
from four_kitchen import V, Stroll, where, stand, put, phoboman, windman
import fx
from s07_people import tips

out,name,stop,frames,want,cam=begin(sys.argv)
rng = random.Random(504)
for i in range(-10,6):
    box(0,.204*i,-.041,7,.2,.08,('#ad6343','#ca7a49','#bc704d')[i%3],.001)
box(0,.65,1.35,2.88,.05,2.7,'*#0e1028',0)
for i in range(72):
    x,z = rng.uniform(-1.72,1.72),rng.uniform(.12,2.2)
    r = rng.uniform(.005,.014)
    egg((x,.61,z),(r,.003,r),'*#fff2b3',0)
    if i%5==0:
        for a,b in ((.003,.045),(.032,.003)):
            egg((x,.608,z),(a,.003,b),'*#fff2b3',0)
for side in (-1,1):
    if name=='504b' and side==1: continue
    for j in range(7):
        x=side*(1.49+.15*j)
        egg((x,.27,1.35),(.11,.12,2.45),('#a41f3a','#74122e')[j%2],0)
        box(x,.14,.12,.15,.016,.028,'*#ffb947',0)


if name=='504d' or name.startswith('511') and name!='511a':
    import bpy
    for obj in list(bpy.context.scene.objects):
        if obj.type=='MESH':
            if name=='504d': obj.hide_render=True
            else: obj.location.y -= 2.45
    box(0,2,-.05,9,10,.095,'#553645',0)
    box(0,6.42,1.9,10,.08,4,'#c28560',0)
    for side in (-1,1):
        box(3.35*side,2,1.91,.1,10,3.8,'#74394a',0)
        box(3.25*side,2,1.08,.1,10,.05,'#e0ad5a',0)


def lunar_disk():
    egg((0,0,0),(.227,.026,.227),'*#efa542',.002)
    egg((0,-.013,.003),(.216,.027,.216),'*#fff1a0',0)
    for x,z,r in ((-.095,.103,.043),(-.142,.035,.019),(.086,-.11,.031),(.14,-.066,.016)):
        egg((x,-.039,z),(r,.004,r),'*#fbd374',0)


if name in ('503a','507c','511a'):
    # Separate balcony, backed by velvet, revolving follow spot on a yoke.
    pho=phoboman.build()
    box(.32,-.78,.45,.11,.11,.92,'#17192a')
    box(.32,-.78,.83,.58,.12,.08,'#596486')
    def lamp():
        egg((0,0,0),(.26,.35,.26),'#283349')
        for y in (-.26,-.32):
            egg((0,y,0),(.226,.045,.226),'#162239')
        for x in (-.24,.24):
            box(x,0,-.08,.04,.06,.36,'#d7842a')
        egg((0,-.35,0),(.194,.032,.194),'#675948')
    light=group('follow spot',lamp)
    lens=egg((0,0,0),(.187,.032,.187),'*#fff4c2',0)
    lens.parent=light
    lens.location=(0,-.36,0)
    kit.clean_light()
    for f in frames:
        u=ease(f,1,stop)
        ask=name=='507c'
        off=name=='511a'
        turn=.36*math.sin(5*u) if not ask else -.25+.48*ease(f,42,63)
        key(light,f,location=(.32,-.78,1.08),rotation_euler=(.22*u,0,turn))
        power=1-ease(f,36,39) if off else (ease(f,48,53) if ask else 1)
        key(lens,f,scale=(power,)*3)
        pose(pho,f,(-.22,-.27,0),.32,(-.3+turn,-3,1.0-.65*u),
             {'L':((.09,-.74,1.04),(0,-1,.1),(1,0,0),.6),
              'R':((-.44,-.68,.74+.42*ease(f,12,32)),(.18,-1,.6),(1,0,.2),.2,.95 if ask else 0)},
             tilt=.31*math.sin(u*math.pi) if ask else -.04)
        shot(cam,f,(.48,-3.35+.19*u,1.35),(0,-.41,1.03),48)
elif name=='504d':
    from five_audience import audience
    people=audience()
    for f in frames:
        for i in [1,2]:
            h=people[0,i]
            a=math.sin(.48*f+i)
            key(h.mouth,f,scale=(.038,.009,.023+.008*a))
            key(h.head,f,rotation_euler=(-.22+.12*a,.05*a,-.23+.07*a))
        shot(cam,f,(1.27,-2.49+.18*ease(f,1,stop),1.32),(1.38,0,1.14),49)
elif name.startswith('511'):
    from five_audience import audience
    audience(empty_seats=True)
    for side in (-1,1):
        box(side*1.12,5.08,1.37,.15,.28,2.8,'#5e3931')
    box(0,5.08,2.65,2.35,.28,.22,'#774838')
    if name!='511b':
        lad,wind=primm.build(),windman.build()
        moods(lad.face,3)
        moon=group('packed moon',lunar_disk)
        speak(lad if name=='511c' else wind,name)
        kit.clean_light()
    for f in frames:
        u=ease(f,1,stop)
        if name=='511b':
            shot(cam,f,(0,5.84-.5*u,1.82),(0,.7,.92),27)
        else:
            listen=ease(f,8,50)
            key(moon,f,location=(-.49,4.88,.97+.013*math.sin(.12*f)))
            pose(lad,f,(-.5,5.24,0),.16,(.49,-1+6*listen,1.55),
                 {k:((-.49+s*.18,4.86,.87),(-s,-.2,0),(-s,0,.4),.37) for k,s in [('L',1),('R',-1)]})
            pose(wind,f,(.48,5.28,0),-.27+.41*listen,(.04,1,1.35),tilt=-.21*listen)
            if name=='511c':
                shot(cam,f,(0,2.1,1.43),(0,5.2,1.36),46)
            else:
                shot(cam,f,(.04,3.54+.23*u,1.68),(.48,5.28,1.57),60)
else:
    kid,lad=daughter.build(),primm.build()
    moods(lad.face,3)
    moon=group('Paper moon',lunar_disk)
    trail=[]
    if name in ('504a','504c','510b','510c'):
        for i in range(24):
            tint=('*#ffdf55','*#fffcdd','*#70f3ff')[i%3]
            def glint():
                for width,height in ((.007,.048),(.037,.007)):
                    egg((0,0,0),(width,.003,height),tint,0)
            trail.append(group('starlight',glint))
    history=[]
    halo=egg((0,0,0),(.64,.002,1.16),'*#51486b',0)
    floor=egg((0,0,0),(.72,.49,.004),'*#ffdf95',0)
    if name in ('503d','504e','510c'): speak(kid,name)
    if name=='507d': speak(lad,name)
    kit.clean_light()
    motion.blink(kid.face,14 if name=='504f' else 28)
    motion.blink(lad.face,42)
    if name=='504g':
        # Mask knees behind the lower section of the star flat.
        box(.45,.32,.325,1.05,.01,.65,'*#0e1028',0)
    phase=fx.Phase(lad,wall=((0,.65,0),(0,-1,0))) if name in ('503c','504b','504g') else None
    if name=='507a':
        walk=Stroll(lad,(1.37,.7,0),(.41,-.16,0),7,speed=.84)
    if name=='510a':
        walk=Stroll(lad,(1.47,-.02,0),(.4,-.14,0),7,speed=.78)
    for f in frames:
        u=ease(f,1,stop)
        x,z=.35,.69
        peek=bow=lift=sneeze=nod=achoo=pop=0
        at=(.41,-.03,0)
        girl=(-.58,-.16,0)
        target=(0,-4,1.42)
        hand={}
        turn=-.2
        base=None
        hold=False
        visible=0
        if name=='503b':
            visible=1
            at=(.42+.009*math.sin(f*1.4),.02,.007*math.cos(f*1.4))
            target=(.1,-3,1.34)
        elif name=='503c':
            flight=ease(f,11,45)
            at=(.42,.02+1.6*flight,.19*4*flight*(1-flight))
            visible=1
            phase.at(f,ease(f,8,19)*(1-ease(f,41,52)))
        elif name.startswith('504') or name=='503d':
            lift={'504a':ease(f,6,30),'504b':1,'504c':1,'504f':1,'504g':1}.get(name,0)
            x=.35+.17*lift
            z=.69+.65*lift+.022*math.sin(f*.1)
            if name=='503d': z=.24+.45*ease(f,46,stop)
            if name=='504a':
                z+=.19*math.sin(math.pi*ease(f,18,40))-.09*math.sin(math.pi*ease(f,40,52))+.06*math.sin(math.pi*ease(f,52,66))
            if name=='504c':
                x+=.52*math.sin(u*math.pi)+.13*math.sin(u*math.pi*4)
                z-=.29*math.sin(u*math.pi*4)
            if name=='504f':
                sneeze=ease(f,8,13)-ease(f,16,37)
                z+=.36*ease(f,15,34)
            if name=='504g':
                t=ease(f,1,32)
                peek=ease(f,1,25)-ease(f,63,93)
                x+=.24*t
                z=1.7-1.11*t+.13*math.sin(9*t)
                give=ease(f,52,94)
                x-=1.1*give
                z+=.2*give
            if name=='504e':
                bow=ease(f,25,48)-ease(f,53,71)
                x,z=-.48,.67-.16*bow
            at=(x-.25,1.015-.301*peek,-.25*peek-.31*(1-lift))
            turn=.02
            hand={'L':((x,.48 if name=='504b' else .57,z),(0,-1,.05),(0,0,1),.29)}
            if name=='504g':
                hand={'L':((x+.056,.21,z+.085),(0,-1,-.28),(0,0,1),.29)}
            if phase: phase.at(f,.52 if name=='504b' else .68*peek,near=.8)
        elif name=='507a':
            a,r,at,turn=walk.at(f)
            base=(a,r)
            girl=(-.12,-.14,0)
            target=girl[:2]+(1.05,)
            hand={'R':((.065,-.32,.746),(-1,0,-.17),(0,-1,0),.52,ease(f,37,56))}
        elif name=='507b':
            hand={'R':((.37,-.24,1.3),(.48,.8,.42),(1,0,0),.4,ease(f,6,26))}
            target=(.05,-4,3.8)
        elif name=='507d':
            nod=.32*math.sin(math.pi*ease(f,2,16))
            visible=ease(f,2,9)
            at=(.42+.005*math.sin(f*1.3),0,0)
        elif name.startswith('510'):
            hold=True
            if name=='510a':
                a,r,at,turn=walk.at(f)
                base=(a,r)
            if name=='510b': lift=ease(f,8,36)+.11*math.sin(math.pi*ease(f,24,44))-.12*math.sin(math.pi*ease(f,44,62))
            if name=='510c':
                lift=1-ease(f,3,21)
                sneeze=.32*math.sin(math.pi*ease(f,1,26))
                achoo=ease(f,30,35)-ease(f,37,48)
                nod=-.32*(ease(f,20,29)-ease(f,29,34))+.63*achoo
                pop=max(0,1-((f-45)/9)**2)
                turn=-.49+.23*ease(f,24,34)-.23*ease(f,52,65)
            if name=='510d':
                bow=ease(f,10,44)-ease(f,59,90)
            x=at[0]-.07+.36*lift
            z=1.03+.68*lift-.24*bow+.013*math.sin(f*.15)
            target=(-.56,-.26,1.04-.9*bow)
            if name=='510c':
                target=(-.52+.58*achoo,-.53,1.14-1.6*achoo+.7*pop)
            hand={k:((x+s*.186,-.465,z-.055),(-s,-.4,.15),(-s,0,.4),.4) for k,s in [('L',1),('R',-1)]}
        track=name.startswith('504') or name=='503d' or hold
        y=-.46 if hold else (-.48 if name=='504e' else .51)
        key(moon,f,location=(x,y,z) if track else (0,0,-3),rotation_euler=(0,.13*lift+.11*math.sin(.12*f),0))
        if name=='510c':
            key(moon,f,location=(x+.4*pop,y-.19*pop,z+.87*pop),rotation_euler=(0,math.tau*ease(f,36,54),0))
            lad.face.set(f,o=achoo,up=ease(f,21,31)-ease(f,31,37))
        if trail:
            history.append(moon.location.copy())
            strength={'504a':ease(f,4,14)-ease(f,54,71),'504c':ease(f,1,8)-ease(f,60,72),
                      '510b':ease(f,5,14)-ease(f,54,72),'510c':ease(f,35,40)-ease(f,52,64)}[name]
            for i,star in enumerate(trail):
                age=(i*5+f)%24
                angle=i*2.4+.033*f
                radius=.23+.008*age+.03*math.sin(i*12)
                centre=history[max(0,len(history)-1-age//2)]
                pos=centre+V((radius*math.cos(angle),-.055,radius*math.sin(angle)-.002*age))
                scale=(.65+.6*(i%3)/2)*strength*math.sin(math.pi*age/24)
                key(star,f,location=pos,scale=(scale,)*3,rotation_euler=(0,angle,0))
        key(halo,f,location=(.43,.597,.99),scale=(visible,)*3)
        key(floor,f,location=(.43,-.04,.008),scale=(visible,)*3)
        point=(-.16-.17*sneeze,-.49,.68+.53*lift-.36*sneeze)
        hands={'L':(point,(1,-.28,-.45+lift),(0,-1,.3),.12)}
        if name=='504g':
            key(moon,f,location=(x,.245-.25*give,z))
            girl=(-.58+.14*give,-.16+.42*give,0)
            hands={'L':((x,.45,z-.03),(.4,1,0),(0,0,1),.43,give)}
        if name=='504e':
            hands={k:((x+s*.18,y-.03,z-.075),(-s,-.2,0),(-s,0,.4),.37) for k,s in [('L',1),('R',-1)]}
        if name=='510c':
            tickle=ease(f,1,10)-ease(f,19,29)
            hands={'L':((-.46+.028*math.sin(f*.62),-.36,1.10),(-.20,.5,.75),(0,1,.1),.3,tickle)}
        if name=='507a':
            hands={'L':((.17,-.32,.885),(1,0,.17),(0,-1,0),.5)}
        if name in ('504a','504c','510b'):
            point=(-.16+.19*math.sin(f*.14),-.49,.72+.47*lift+.11*math.sin(f*.16))
            hands={'L':(point,(1,-.28,-.45+lift),(0,-1,.3),.12)}
        kid.face.set(f,happy=.58*(1-sneeze),amazed=.59*peek+.78*pop,worried=.47*sneeze)
        look=(x,-.18,z-1.8*sneeze) if track else (.43,-.05,1.42)
        if name=='504f':
            look=(.06,-1.34,1.49-1.45*sneeze)
            kid.face.set(f,o=.86*sneeze,blink=sneeze)
        if name=='504e': look=(-.56,-3.3,1.13-2.0*bow)
        if name=='510c': look=(.17,-1.05,1.46+.55*pop)
        pose(kid,f,girl,.08 if name=='504e' else .45,look,
             hands,lean=.46*sneeze+.52*bow,tilt=-.09*lift+.13*sneeze)
        lad.face.set(f,sad=.64*(name.startswith('503') or name.startswith('507')),smile=.6*bow)
        bones,world=pose(lad,f,at,turn,target,hand,lean=.53*peek+.45*bow+.36*achoo,tilt=nod,base=base)
        if name=='510d':
            centre=(tips(lad,world,bones,'L')+tips(lad,world,bones,'R'))*.5
            key(moon,f,location=centre+V((0,-.015,.035)))
        eye=(0,-4.78+.22*u,1.06)
        focus=(0,.17,.95)
        lens=48
        if name=='504b':
            eye=(2.65,.65,1.56)
            focus=(.32,.65,1.29)
            lens=45
        if name=='504g':
            closer=ease(f,1,29)-ease(f,58,94)
            eye=(.39*closer,-4.75+1.93*closer,1.03)
            focus=(.46*closer,.28,.97)
        if name=='504f':
            eye=(-.14,-3.24,1.15)
            focus=(-.12,0,1.16)
        if name=='504e':
            focus=(-.54,-.22,.86)
            eye=(-.47,-2.96,1.05)
        if name in ('507b','507d'):
            focus=(.42,0,1.31)
            eye=(.13,-2.71+.28*u,1.38)
        if name in ('510b','510c'):
            eye=(0,-5.53+.12*u,1.1)
            focus=(0,.13,1.04)
        if name=='510c':
            # Both faces and the top of the airborne moon must fit.
            eye=(-.14,-3.84-1.16*ease(f,22,38)+.99*ease(f,54,73),1.27)
            focus=(.06,.01,1.28)
        if name in ('507a','510a'):
            eye=(.61,-4.74,1.1)
            focus=(.5-.35*u,.13,.98)
        shot(cam,f,eye,focus,lens)
    if len(frames)==frames[-1]-frames[0]+1:
        primm.coat(lad,frames[0],frames[-1])
    else:
        for f in frames: primm.coat(lad,f,f)
render(out,stop,[],want)
