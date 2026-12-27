"""Dinner stays on the quay. Run with -- OUT half 1 ... 8."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import (V, kit, things, fx, group, primm, windman,
                          phoboman, tiebi, moods, pose, box, egg, sitting,
                          where, local_hand, off, up, key, shot, jumps, render, span, parse, ease)
from s07_people import pin, tips
from four_quay import quay
from sets import lab, harbour

out, _, half, want = parse(sys.argv)
action = 'action' in want
if action:
    want.remove('action')
frames = list(span(want, 92 if action else 8))
stage = kit.stage(night=harbour.LOOK['sunrise'])
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 5
camera = kit.camera((0,-4,1),(0,0,1))
camera.data.clip_end = 1600
quay()

navy, red, ivory = '#243553', '#a33c37', '#fff2d6'
wood = ('#d59656', '#e3a15c', '#d09052', '#d59656', '#e0a461', '#ce8745')
iron, oak = '#722f32', '#99512c'



def shipping():
    for s in (-1,1):
        for i,col in enumerate(wood):
            z = .222 + i*.247
            box(0,s*.97,z,2.88,.059,.239,col)
            box(1.41*s,0,z,.06,1.88,.239,col)
        for t in (-1,1):
            box(t*1.264,s*1.018,.814,.135,.062,1.55,iron)
            for z in (.16,.835,1.454):
                egg((t*1.264,s*1.054,z),(.028,.01,.028),'#e2af77')
            box(s*1.458,t*.847,.814,.068,.142,1.55,iron)
        # One full grab rail on each end. No need to push fingers into the wood.
        for t in (-.875,0,.875):
            box(s*1.533,t,.766,.19,.058,.068,navy)
        box(s*1.62,0,.766,.063,1.82,.076,navy)
        for z in (.098,1.521):
            box(0,s*1.01,z,2.91,.067,.088,oak)
        # A pair of conventional upright marks.
        x = -.96 + .18*(s+1)/2
        box(x,-1.005,1.142,.042,.012,.22,iron,0)
        for t in (-1,1):
            tip = box(0,0,0,.042,.012,.113,iron,0)
            tip.location = (x+t*.035,-1.006,1.222)
            tip.rotation_euler.y = -.73*t


def cover():
    for i,c in enumerate(wood):
        box(0,(i-2.5)*.352,.04,3.012,.35,.08,c)
    for x in (-1.264,1.264):
        box(x,0,.092,.135,2.114,.033,iron)


def shell():
    shipping()
    group('cover',cover,(0,0,1.583))
    # Vertical slings continue off the top of the frame.
    for sx in (-1,1):
        for sy in (-1,1):
            box(sx*1.264,sy*.746,5.67,.022,.022,8,navy,.002)


def deck():
    for i in range(11):
        box(0, .812-.21*i, -.029, 3.64, .208, .058, wood[i%6], .002)
    box(0, -1.392, .031, 3.65, .08, .133, oak)
    for x in (-1.47, 0, 1.47):
        box(x,-.217,-.113,.21,2.32,.11,oak)
    # The loose packing plank becomes a dinner board on two end blocks.
    for x in (-1.20,1.20):
        box(x,-.48,.175,.094,.36,.35,'#77402c')
    box(0,-.48,.364,2.58,.432,.042,'#d39054')
    box(0,-.48,.388,2.56,.418,.006,'#fff3ce',0)
    for i in range(-9,10):
        box(i*.135,-.48,.393,.05,.416,.004,'#efabb3',0)
    for i in (-1,0,1):
        box(0,-.48+.134*i,.396,2.56,.048,.002,'#f3b4ba',0)
        for j in range(-9,10):
            box(j*.135,-.48+.134*i,.398,.05,.048,.002,'#c3585b',0)


def butter_dish():
    box(0,0,.012,.293,.156,.024,'#faf9ef',.002)
    box(0,0,.031,.292,.156,.014,'#ffffff',.002)
    box(0,0,.07,.189,.099,.063,'#ffcb23',.002)
    box(0,0,.102,.185,.097,.003,'#ffe76c',0)
    for x in (-.072,-.056):
        box(x,0,.104,.003,.095,.002,'#d58b23',0)


def loaf():
    egg((0,0,.065),(.185,.085,.081),'#b85c26',.003)
    for i in (-1,0,1):
        slash = egg((0,0,0),(.016,.054,.01),'#ffcc7b',.001)
        slash.location = (i*.071,0,.141-.007*abs(i))
        slash.rotation_euler = (0,.145*i,-.41)


if action:
    # The same setting and positions as the following moving butter pass.
    def deck():
        for i in range(11):
            box(0, .812-.21*i, -.029, 3.64, .208, .058, wood[i%6], .002)
        box(0, -1.392, .031, 3.65, .08, .133, oak)
        for x in (-1.47, 0, 1.47):
            box(x,-.217,-.113,.21,2.32,.11,oak)
        # The loose packing plank becomes a dinner board on two end blocks.
        for x in (-1.20,1.20):
            box(x,-.365,.175,.094,.36,.35,'#77402c')
        box(0,-.365,.364,2.58,.432,.042,'#d39054')
        box(0,-.365,.388,2.56,.418,.006,'#fff3ce',0)
        for i in range(-9,10):
            box(i*.135,-.365,.393,.05,.416,.004,'#efabb3',0)
        for i in (-1,0,1):
            box(0,-.365+.134*i,.396,2.56,.048,.002,'#f3b4ba',0)
            for j in range(-9,10):
                box(j*.135,-.365+.134*i,.398,.05,.048,.002,'#c3585b',0)


    def butter_dish():
        box(0,0,.012,.293,.156,.024,'#faf9ef',.002)
        box(0,0,.031,.293,.156,.014,'#ffffff',.002)
        for side in (-1, 1):
            box(side*.1395,0,.055,.014,.156,.034,'#fffdf7',.001)

        box(0,0,.07,.189,.099,.063,'#ffcb23',.002)
        box(0,0,.102,.185,.097,.003,'#ffe76c',0)
        for x in (-.072,-.056):
            box(x,0,.104,.003,.095,.002,'#d58b23',0)



rise = .168
pallet = group('pallet.table',deck,(0,0,rise))
case = group('airborne',shell)
case.scale = (1.275,1.22,1.085)
butter = group('dish',butter_dish)
dad, pho, lad, wind = tiebi.build(), phoboman.build(), primm.build(), windman.build()
for hero in (dad, lad, wind):
    moods(hero.face, 5 if hero is wind else 3)
pot = lab.pot('dinner', .193, .218)
bread = group('bread', loaf)
bowls = [things.bowl() for _ in range(4)]
spoons = [things.spoon() for _ in range(4)]
for b in bowls:
    b.scale = (1.10 if action else 1.29,)*3
for sp in spoons:
    sp.scale = (1.25,)*3
puffs = fx.Steam(.115, .40, 16, 11)
kit.clean_light()

coords = [(-1.149,.233,.579), (-.369,.32,.025), (.374,.378,-.188), (1.174,.203,-.601)]
views = {
    # Locked framing keeps the dropped panel and the dinner fixed on screen.
    1:((.12,-6.11,1.37),(0,-.05,1.10),43),
    2:((.12,-6.11,1.37),(0,-.05,1.10),43),
    3:((.12,-6.11,1.37),(0,-.05,1.10),43),
    4:((1.08,-7.21,1.87),(0,-.12,1.04),41),
    5:((.206,-2.36,1.18),(1.021,-.11,1.019),48),
    6:((-.81,-2.286,1.163),(-.272,.031,.958),53),
    7:((.29,-2.967,1.27),(.531,-.056,.952),45),
    8:((-.23,-5.093,1.682),(0,-.13,.913),45),
}

if action:
    coords[2]=(.312,.062,.105)
    case.scale=(1.34,1.25,1.085)
    for f in frames:
        # Keep the whole party clear of the travelling shell and lid.
        key(case,f,location=(0,-.21,rise+.103+2.35*ease(f,-1,36)) if f<=32 else off)
        target=V((-.16,-2,2.1+1.5*ease(f,1,32)))
        key(pot,f,location=(-.22,-.982,.005+rise))
        key(bread,f,location=(.44,-.902,.014+rise))
        key(butter,f,location=(.64133,-.476,rise+.399))
        puffs.at(f,.37,V((-.22,-.982,.205+rise)))
        for i,(who,(x,y,turn),bowl,spoon) in enumerate(zip((dad,pho,lad,wind),coords,bowls,spoons)):
            p=V(((-.99,-.358,.178,1.01)[i],-.263,rise+.399))
            key(bowl,f,location=p)
            key(spoon,f,location=p+V((.03,.026,.115)),rotation_euler=(.29,-.40,0))
            blink=max(0,1-abs(f-(27+6*i))/3)
            if who is pho:
                who.face.set(f,calm=1,happy=.58,blink=blink,surprised=.7*(1-ease(f,45,62)))
            else:
                who.face.set(f,smile=.66*ease(f,30,65),blink=blink)
            spot=V((x,y,rise))
            aim=target.lerp(V((-.21,.06,1.08) if who is wind else (1.02,-.17,1.11)),ease(f,60+i*2,88))
            goals={}
            if who is wind:
                goals['R']=((.834,-.227,.847),(-.84,-.51,.13),(0,0,1),.115,ease(f,67,92))
            if who is lad:
                goals['L']=((.403,-.229,.834),(.36,-1,-.28),(0,0,-1),0)
            pose(who,f,spot,turn,aim,goals,base=sitting(who,f,.101),tilt=-.136 if who is pho else 0)
        if f<=32:
            shot(camera,f,*views[1])
        else:
            shot(camera,f,(1.08,-7.21+.53*ease(f,33,92),1.87),(0,-.12,1.04),41)
    primm.coat(lad,frames[0],frames[-1])
for f in ([] if action else frames):
    key(case,f,location=(0,-.21,rise+{1:.10,2:.69,3:1.55}.get(f,0)) if f<=3 else off)
    pot_at = V((-.22,-.982,.005+rise))
    key(pot,f,location=pot_at)
    key(bread,f,location=(.44,-.902,.014+rise))
    puffs.past.clear()
    puffs.at(f,.37,pot_at+up*.20)
    pho.face.set(f,calm=1,happy=.98 if f>=5 else .50,surprised=.52 if f==3 else 0)
    dish_at=V((.018 if f!=8 else .655,-.483,rise+.402))
    for i,(who,(x,y,turn),bowl,spoon) in enumerate(zip((dad,pho,lad,wind),coords,bowls,spoons)):
        spot=V((x,y,rise))
        W=where(spot,turn)
        if who is not pho:
            who.face.set(f,smile=.8,laugh=.84 if (f==8 and who is not dad) else 0)
        base=sitting(who,f,.101)
        target=V((-.16,-2,2.34)) if f<5 else V((.94,-.028,1.13))
        if who is wind:
            target=V((-.33,.09,1.11))
        if f==8:
            target=V((.07,-.57,.601))
        pt=V(((-.99,-.315,.331,.965)[i],-.473,.399+rise))
        key(bowl,f,location=pt)
        goals={}
        if who is wind and f in (5,7):
            goals['R']=((.74,-.314,.922),(-.87,-.41,.03),(0,0,1),.072)
        if who is pho and f==6:
            goals['L']=((-.051,-.19,.828),(.63,-.69,.13),(0,0,1),.18)
        if who is lad and f==7:
            goals['L']=((.569,-.267,.925),(.7,-.71,.12),(0,0,1),.114)
        if f==8 and who in (dad,lad):
            goals['R']=local_hand(W,(-.124,-.332,.795),'R',.85)
        M,world=pose(who,f,spot,turn,target,goals,base=base,
                     tilt=-.174 if who is pho and f>=6 else 0)
        if f==6 and who is pho:
            dish_at=tips(who,world,M,'L')+V((.016,-.025,.014))
        if f==7 and who is lad:
            dish_at=tips(who,world,M,'L')+V((.049,-.009,.019))
        if f==8 and who in (dad,lad):
            pin(spoon,f,tips(who,world,M,'R'),(0,-1,.12),(.57,0,1))
        else:
            key(spoon,f,location=pt+V((.037,.041,.141)),rotation_euler=(.29,-.40,turn))
    key(butter,f,location=dish_at)
    shot(camera,f,*views[f])
    primm.coat(lad,f,f)
jumps(camera,camera.data)
render(out,92 if action else 8,[],want)
