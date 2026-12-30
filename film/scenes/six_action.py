"""One shot from the approved return cut. Render through batch/six_run.py."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from six_common import *

env=begin()
out,k,n,frames,want,cam=env
people={}
def take(ids):
    people.update(cast(k,ids))
    return [people[i] for i in ids]
def view(eye,focus,lens=45,travel=.16):
    shot(cam,f,(eye[0]+.09*(u-.5),eye[1]+u*travel,eye[2]),focus,lens)
def beat():
    global f,u
    for f in frames:
        u=ease(f,1,n)
        yield f
def prop(obj,p,angle=0,scale=1):
    key(obj,f,location=p,rotation_euler=(0,angle,0),scale=(scale,)*3)
def lift(h,x,z,tilt=0,lean=0):
    shift=.43*ease(z,1.08,1.46)
    center=(x+shift,-.42,z)
    human(h,f,(x,0,0),0,(x,-2,z),{side:target((x+shift+sd*.17,-.42,z),(-sd,-.1,0),(0,1,0)) for side,sd in [('L',1),('R',-1)]},lean=lean,tilt=tilt)
    prop(moon,center,tilt)
def stage():
    floor()
    backdrop()
def audience():
    floor()
    wall()
    rows()

if k in ('608a','608f'):
    audience()
    h,=take('W')
    chair(0,.29)
    for f in beat():
        human(h,f,(0,0,0),aim=(0,-4,1.6),seat=.52,lean=.12*u,tilt=-.28*u if k=='608f' else 0)
        view((.13,-3.61,1.21),(0,0,1.14),48)
elif k in ('601f','602e','611b','608b','608g'):
    winter=k=='611b'
    if winter:
        snow=snowfield()
        for sd in (-1,1):
            box(sd*1.14,-1,1.3,.14,.13,2.7,'#6f3030')
            box(.8*sd,-1,.19,.8,.14,.36,'#a04c3a')
    else: audience()
    isbot=k in ('601f','602e','611b')
    gloves=k in ('602e','611b','608g')
    actor,=take('R' if isbot else 'W')
    if gloves: pair=mitts()
    if not isbot: chair(0,.29)
    for f in beat():
        c=clap(f)
        if isbot:
            drop=0 if winter else 1
            if winter: snow.at(f,.8)
            z=1.44-drop*.78
            bones,world=robot(actor,f,(0,0,0),head=-.14+.24*u,nod=-.13+.16*c,
                               seat=None if winter else .14,
                               arms=palms(0,-.59,z,c))
        else:
            bones,world=human(actor,f,(0,0,0),aim=(0,-4,1.6),arms=applause(0,-.5,1.22,c),seat=.52,lean=.1*c)
        if gloves: glove_at(pair,f,actor,bones,world)
        if isbot and not winter:
            view((.13,-4.68+.72*u,.92),(0,-.18,.69),40)
        else:
            view((.13,-4.75+.68*u,1.21),(0,0,1.14 if not winter else 1.45),43 if not winter else 37)
elif k in ('602a','602b','613a','608c'):
    stage()
    h,=take('P')
    moon=group('moon',disc)
    for f in beat():
        bow=(ease(f,6,40)-ease(f,68,101)) if k=='602b' else 0
        rise=ease(f,26,76) if k in ('613a','602a') else .8
        z=1.04+.76*rise-.72*bow
        if k=='613a': z-=.68*ease(f,104,181)
        lift(h,0,z,.12*math.sin(f*.05),.7*bow)
        view((-.65,-5.7,1.26),(0,0,1.06),44,.73)
elif k=='602c':
    stage()
    h,=take('P')
    moon=group('moon',disc)
    for f in beat():
        a,r=seated(h,motion.idle(h,f,f/24),.08)
        a['shin.L']=(.12,-.46,.92)
        a['thigh.L']=(.11,-.95,.32+.1*math.sin(f*.11))
        a['shin.R']=(-.13,-1,0)
        a['foot.L']=(0,-.94,.37)
        m,w=put(h,f,a,r,(0,0,0),.88)
        foot=w@m['foot.L']@V((0,.15,0))
        prop(moon,foot+V((0,0,.24)),.22*math.sin(f*.11))
        view((.41,-3.65,.89),(.3,-.17,.65),47)
elif k=='602d':
    audience()
    h,=take('W')
    pair=mitts()
    box(-.82,0,.63,.64,.5,1.26,'#713e34')
    for f in beat():
        q=ease(f,2,20)-ease(f,51,95)
        human(h,f,(.2,0,0),-.38,(-1,-1,.9),{'R':target((.06,-.31,1.55),(0,0,1),amt=q)})
        for j,o in enumerate(pair): prop(o,(-.95+.19*j,-.09,1.36),.31)
        view((.25,-3.04,1.49),(-.38*u,0,1.39),48)
elif k=='603a':
    floor()
    wall()
    doors()
    girl,dad,pho=take('DMF')
    for f in beat():
        q=ease(f,1,22)-ease(f,65,91)
        human(girl,f,(0,-.42,0),.1,(.25,-2,1.1),{'L':target((.22,-.92,1.13),(.23,-1,.4),amt=q)})
        human(dad,f,(-.61,.14,0),.23,(0,-.42,1.04))
        human(pho,f,(.79,.05,0),-.21,(0,-2,1.02))
        view((.04,-4.56,1.15),(0,0,1.03),43,.58)
else:
    from six_school import school
    from six_choice import choice
    def ticks():
        for i in beat():
            yield i,u
    if k.startswith(('611','612','609','616')) or k in ('603d','614a','614b','604h','604i','604j'):
        school(k,take,ticks,view,prop,people,stage)
    elif k.startswith(('30','603d','613','614')):
        choice(k,take,ticks,view,prop,people,stage)
    else:
        from six_rescue import rescue
        rescue(k,take,ticks,view,prop,people,stage)
finish(env,people)
