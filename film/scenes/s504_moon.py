"""Part Five. Four-second stage motion test: she conducts, sneezes, he peeks.
blender -b --python scenes/s504_moon.py -- OUT half [frame ...]
"""
import math
from pathlib import Path
import random
import sys
film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film), str(film/'scenes'), str(film/'board')]
from four_kitchen import kit, primm, moods, pose, box, egg, group, motion, key, shot, render, span, parse, ease
from heroes import daughter

out, _, half, want = parse(sys.argv)
stop = 96
stage = kit.stage(bg='#111026')
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 4
kit.sun((.45,.54,-.74),2.6)
cam = kit.camera((0,-4,1),(0,0,1))
rng = random.Random(504)
for i in range(-10,6):
    box(0,.204*i,-.041,7,.2,.08,('#ad6343','#ca7a49','#bc704d')[i%3],.001)
box(0,.65,1.35,5,.05,2.7,'*#0e1028',0)
for i in range(72):
    x,z = rng.uniform(-1.72,1.72),rng.uniform(.12,2.2)
    r = rng.uniform(.005,.014)
    egg((x,.61,z),(r,.003,r),'*#fff2b3',0)
    if i%5==0:
        for a,b in ((.003,.045),(.032,.003)):
            egg((x,.608,z),(a,.003,b),'*#fff2b3',0)
for side in (-1,1):
    for j in range(7):
        x=side*(1.49+.15*j)
        egg((x,.27,1.35),(.11,.12,2.45),('#a41f3a','#74122e')[j%2],0)
        box(x,.14,.12,.15,.016,.028,'*#ffb947',0)


def lunar_disk():
    egg((0,0,0),(.227,.026,.227),'*#efa542',.002)
    egg((0,-.013,.003),(.216,.027,.216),'*#fff1a0',0)
    for x,z,r in ((-.095,.103,.043),(-.142,.035,.019),(.086,-.11,.031),(.14,-.066,.016)):
        egg((x,-.039,z),(r,.004,r),'*#fbd374',0)


moon = group('Paper moon',lunar_disk)
kid, lad = daughter.build(), primm.build()
moods(lad.face,3)
kit.clean_light()
motion.blink(kid.face,53)
motion.blink(lad.face,84)
for f in span(want,stop):
    lift = ease(f,6,40)
    windup = ease(f,39,50)
    sneeze = ease(f,50,55)-ease(f,58,77)
    peek = ease(f,58,69)
    t = min(1,max(0,(f-53)/23))
    x = .35+.19*lift+.37*t-.13*ease(f,76,88)
    z = .72+.65*lift+.033*math.sin(f*.18)+.34*4*t*(1-t)-.73*t+.07*ease(f,76,86)
    key(moon,f,location=(x,.51,z),rotation_euler=(0,.13*lift+2.9*t,0))
    target = (-.13-.21*sneeze,-.49,.67+.53*lift+.08*windup-.42*sneeze)
    kid.face.set(f,happy=.65*(1-windup),amazed=.65*peek,worried=.52*windup*(1-peek))
    pose(kid,f,(-.58,-.16,0),.48,(x,-.16,z-1.6*sneeze),
         {'L':(target,(1,-.28,-.45+lift),(0,-1,.3),.12)},
         lean=.51*sneeze-.08*windup*(1-peek),tilt=-.1*lift+.13*sneeze)
    lad.face.set(f,sad=.84*peek,o=.77*peek)
    pose(lad,f,(.24,1.05-.255*peek,-.38*peek),.16,(x,-.3,z),
         {'L':((x,.57,z),(0,-1,.13),(0,0,1),.45)},lean=.54*peek,tilt=.17*peek)
    shot(cam,f,(0,-4.67+.19*lift,1.03),(0,.22,.93+.07*lift),48)
render(out,stop,[],want)
