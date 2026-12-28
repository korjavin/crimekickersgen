"""Part Four, after the end card. The one audience Primm isn't ready for."""
import json
import math
from pathlib import Path
import sys
film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film),str(film/'scenes'),str(film/'board')]
from four_common import dialogue
from four_kitchen import (V, kit, primm, moods, pose, box, egg, letters, group, motion,
                          where, stand, put, X, Yt, key, shot, jumps, render, span, parse, ease)
from heroes import daughter
from tag4_cues import starts,stop

out,_,half,want = parse(sys.argv)
frames = span(want,stop)
stage = kit.stage(bg='#363052')
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 4
kit.sun((.45,.54,-.74),2.6)
cam = kit.camera((0,-4,1),(0,0,1))
cream, gold, dark = '*#fff0b0','#ffbb49','#392549'
for i in range(-14,15):
    box(0,.204*i,-.041,12,.202,.082,('#b66941','#c7824d','#cb854d')[i%3],.001)
box(0,1.52,1.9,10,.12,4,'#405880')
for i in range(-10,11):
    box(.21*i,1.409,.35,.208,.08,.70,'#293358',.001)
for z in (.068,.708):
    box(0,1.344,z,5,.075,.05,gold,.002)
box(-.91,1.354,1.856,1.18,.06,.303,dark)
letters('wing','BACKSTAGE',1.015,cream,depth=.009,slant=0).location=(-.91,1.315,1.856)
# Curtain borders and the folds of two heavy velvet drops.
def curtain():
    box(0,0,1.72,3.98,.12,3.4,'#721839',0)
    for i in range(20):
        x = .2*i-1.9
        egg((x,-.06,1.74),(.123,.096,2.1),('#b7253f','#971734')[i%2],0)
    for z,h in ((.1,.048),(.176,.017)):
        box(0,-.165,z,4,.028,h,gold,.001)
wings = [group('velvet',curtain) for i in range(2)]
box(0,.38,2.286,3.33,.115,.475,dark,.007)
for sign in (-1,1):
    box(0,.314,2.286+sign*.214,3.3,.019,.016,gold,.001)
    for j in range(3):
        egg((sign*1.536,.31,2.18+.107*j),(.033,.021,.033),cream,.001)
letters('marquee','SCHOOL TALENT SHOW',2.76,cream,depth=.009,slant=0).location=(0,.293,2.286)
for x in (-1.63,1.63):
    box(x,.34,1.05,.095,.102,2.12,dark)
    for i in range(10):
        egg((x,.274,.125+.202*i),(.034,.023,.034),cream,.001)
kid, lad = daughter.build(), primm.build()
moods(lad.face,3)
kit.clean_light()
for name,at in starts.items():
    if name:
        who = lad if name in ('odds','robots') else kid
        speech = json.loads((film/'sound/board/dinner'/f'{name}.json').read_text())
        dialogue(who.face,speech['letters'],at+7)
for f in (18,93,207,306): motion.blink(kid.face,f)
for f in (50,167,270): motion.blink(lad.face,f)
for f in frames:
    shock = ease(f,264,271)
    # A single startled hop. He ducks behind his tiny escort, then peeks out.
    flight = min(1,max(0,(f-278)/10))
    duck = .17*(ease(f,271,278)-ease(f,278,282))+ease(f,282,292)
    peek = ease(f,295,312)
    jitter = math.sin((f-283)*1.46)*ease(f,282,289)*(1-.8*ease(f,312,331))
    for sign,wing in zip((-1,1),wings):
        key(wing,f,location=(sign*(3.43+.08*ease(f,277,309)),1.066,0))
    kspot = (-.37,-.43,0)
    hero = (.415-.846*flight,.006+.458*flight,.764*flight*(1-flight))
    # She looks to her brave escort. When the steel rattles, she looks down.
    glance = ease(f,289,309)
    kid.face.set(f,worried=.56*(1-ease(f,72,97))+.21*glance,
                 happy=.32*ease(f,90,116)*(1-ease(f,246,251)),amazed=.35*glance)
    pose(kid,f,kspot,.46,(.44-1.09*ease(f,309,325),-.91+.66*glance-2.11*ease(f,309,325),1.66-.59*glance),tilt=-.28*glance+.087)
    lad.face.set(f,smile=.6*(1-ease(f,253,269)),sad=.55*shock)
    if f>=257:
        lad.face.set(f,o=shock*(.81+.14*jitter))
    aim = V((-.48,-.67,1.02)).lerp(V((.47,-3,1.32)),ease(f,255,269))
    turn = -.43+.57*flight
    a,r = stand(lad,f,where(hero,turn),aim)
    nod = math.sin(2*math.pi*ease(f,84,107))
    a['head'] = a['head'] @ X(.12*nod-.17*shock+.04*jitter) @ Yt(.12*ease(f,202,233))
    r += V((.161*peek+.023*jitter,.08*duck,-.493*duck+.02*jitter))
    a.update(motion.planted(lad,r))
    a['chest'] = a['chest'] @ X(.217*duck) @ Yt(.06*jitter+.405*peek)
    for side,k in ((1,'L'),(-1,'R')):
        a['arm.'+k]=(side*(.14+.24*duck),.02,-1)
        a['fore.'+k]=(side*.04,-.16-.46*duck,-1)
    put(lad,f,a,r,hero,turn)
    if f<81:
        shot(cam,f,(0,-5.75+.16*ease(f,1,80),1.32),(0,0,1.243),40)
    elif f<161 or 201<=f<245:
        shot(cam,f,(-.25,-2.14,1.42),(.399,0,1.513),57)
    elif f<201 or 245<=f<271:
        shot(cam,f,(.19,-2.17,1.15),(-.37,-.43,1.057),53)
    else:
        shot(cam,f,(.102*peek,-4.75+2.25*peek,1.16),
             (-.223*peek,0,.967+.109*peek),43+12*peek)
jumps(cam,cam.data)
if len(frames)==frames[-1]-frames[0]+1:
    primm.coat(lad,frames[0],frames[-1])
else:
    for f in frames:
        primm.coat(lad,f,f)
render(out,stop,[],want)
