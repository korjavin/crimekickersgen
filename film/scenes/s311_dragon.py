"""Dripping carrier, the dragon in the scan, and the same dragon on the shore."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import bpy, kit, things, motion
from mathutils import Vector as V
from three_common import Board, carton, flaps, pier, mug, item
from scene import shot, key, ease, jumps, render, lerp
from two_common import parse, span, put, where, stand, reach, X, Zt
from s304_merge import cargo
from sets import harbour
from heroes import rtv02, phoboman
from spark import Spark

out,part,half,want=parse(sys.argv,('hall','shore'))
hall=part=='hall'
b=Board('311a','311d') if hall else Board('311e')
s=kit.stage(bg='#191a29',night=harbour.LOOK['sunrise'] if not hall else None)
if half: s.render.resolution_percentage=50
cam=kit.camera((0,-5,2),(0,0,1))
cam.data.clip_end=1600
pho=phoboman.build()
cup=mug() if hall else None
if hall:
    kit.sun((.45,.3,-.88))
    flat=lambda c: kit.flat('station'+c,kit.hexc(c),True)
    kit.box('floor',(-30,30),(-16,120),(-.25,0),flat('#303244'),0)
    for i in range(-4,28):
        y=i*4
        for sign in (-1,1):
            x=sign*3.4
            kit.box('column',(x-.29,x+.29),(y-.38,y+.38),(0,7),things.T('pillar','#515670','#222335'),.018)
            kit.box('strip',(x-.2,x+.2),(y-.4,y-.39),(2.8,2.85),flat('#ffba69'),0)
        kit.box('ceiling light',(-1,1),(y-.25,y+.25),(5.8,5.9),flat('#b6c4df'),0)
        kit.box('tile',(-24,24),(y-.018,y+.018),(0,.003),flat('#1d1c2a'),0)
    for i in range(10):
        kit.mesh('wet boot',kit.ball((-1.15-.52*i,(-1)**i*.19,.007),(.24,.14,.006)),flat('#161725'))
    courier,chief=rtv02.build(),rtv02.build()
    for bot in (chief,courier): rtv02.crisp(bot)
    box=carton()
    tag=item(.054)
    tag.parent=cup
    tag.location=(-.042,-.041,.092)
    tag.rotation_euler.z=-.66
    laser=kit.box('scan',(-.075,.075),(-.001,.001),(-.0014,.0014),flat('#ffb224'),0)
    panel=things.make('panel',lambda: None)
    amber=flat('#ffb336')
    def edge(x,y,z,mat):
        o=kit.box('scanner',x,y,z,mat,0)
        o.parent=panel
    edge((-.51,.51),(.50,.52),(-.06,1.52),flat('#5d3540'))
    for i in (-1,1):
        edge((i*.52-.014,i*.52+.014),(-.36,-.35),(-.06,1.52),amber)
        z=.73+.79*i
        edge((-.531,.531),(-.36,-.35),(z-.014,z+.014),amber)
    kit.clean_light()
    for f in span(want,b.stop):
        n,u=b.cut(f),b.along(f)
        angle=1.36
        base=V((-.98,0,0))
        centre=V((0,-.61-.2*ease(f,1,55),1.01+.12*ease(f,1,48)))
        W=where(base,angle)
        a,r=stand(courier,f,W,(1,0,1.8))
        for k in 'LR': a=cargo(courier,f,a,r,k,centre)
        put(courier,f,a,r,base,angle)
        key(box,f,location=W@centre,rotation_euler=(0,0,angle))
        flaps(box,f,ease(f,64,100))
        pos=W@centre+V((0,0,.033+.24*ease(f,104,144)))
        key(cup,f,location=pos)
        key(laser,f,location=pos+V((0,-.061,.12-.11*ease(f,146,188))),hide_render=n!='311c')
        target=V((.86,0,0))
        a,r=dict(chief.hang),V((0,0,0))
        a['head']=X(.36*ease(f,21,80)*(1-ease(f,175,206)))
        put(chief,f,a,r,target,-1.15)
        rtv02.scan(chief,f,point=1,spot=math.sin(.08*f),glow=.85+.15*math.sin(f*.24))
        # The projection is a small, live rig, not a flat image.
        anchor=V((-.47,-.77,1.22 if f>=193 else -8))
        scale=.62*ease(f,192,207)+.001
        key(panel,f,location=anchor,scale=(scale,)*3)
        pa,pr=stand(pho,f,where(anchor,0,scale),(0,-5,1.65))
        put(pho,f,pa,pr,anchor,0,scale)
        if n=='311a':
            shot(cam,f,(0,-5.7+.85*u,1.7),(-.05,0,1.18),46)
        elif n=='311b':
            shot(cam,f,(-.21,-1.33,2.65),pos+V((0,0,.04)),56+18*u)
        elif n=='311c':
            shot(cam,f,pos+V((0,-.34+.04*u,.11)),pos+V((0,0,.067)),45)
        else:
            shot(cam,f,(-.93+.26*u,-3.18,1.96),(-.04,-.52,1.75),46)
    b.sounds.append(('fx/hall',1,.18))
    jumps(cam,cam.data,courier.rig,chief.rig,pho.rig,panel)
else:
    pier()
    spark=Spark([(4.5-6*i/40,3,1.29+.58*math.sin(i*math.pi/40)) for i in range(41)],.014)
    kit.clean_light()
    for f in span(want,b.stop):
        u=b.along(f)
        a,r=stand(pho,f,where((0,0,0),0),(-.8,-3,.96))
        a['head']=Zt(-.24+.54*ease(f,48,70)) @ X(.2-.32*ease(f,47,69))
        put(pho,f,a,r,(0,0,0),0)
        shot(cam,f,(0,-.96-1.94*ease(f,1,39),.72+.24*u),(.29*u,0,.68+.28*ease(f,1,38)),43)
        spark.at(f,ease(f,21,75),cam,ease(f,40,78),ease(f,18,23))
    pho.face.set(1,calm=1)
    jumps(cam,cam.data,pho.rig)
render(out,b.stop,b.sounds,want)
