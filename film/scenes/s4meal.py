"""Dinner pilot inserts in editorial order, 24 fps.

Run with -- OUT [half] [frame ...]. The edit uses the 21 dinner shots
in this order, including all reaction shots and the later spoon reveal.
"""
import os
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_kitchen import (V, kit, things, fx, group, primm, windman, ease, motion,
                          phoboman, tiebi, kitchen, moods, pose, box, egg, sitting,
                          where, local_hand, off, up, key, shot, jumps, render, span, parse)
from s07_people import pin, tips, between
from sets import lab

# (source animatic pose, frame count). The second use of a camera is
# a separate performance, even when it originally used the same still.
CUT = ((4,68),(1,69),(2,112),(3,112),(3,84),(13,103),(14,47),
       (15,47),(16,101),(5,42),(6,28),(7,28),(8,36),(9,54),
       (10,52),(11,38),(12,65),(10,62),(8,37),(11,41),(12,36))
decision = os.getenv('FOUR_NIGHT') == 'decision'
if decision:
    CUT = ((14,56),)
STOP = sum(n for _,n in CUT)
out, _, half, want = parse(sys.argv)
frames = list(span(want, STOP))
stage = kit.stage(bg='#543337')
if half:
    stage.render.resolution_percentage = 50
kit.sun((.29, .72, -.85), 2.5)
stage.eevee.taa_render_samples = 5
camera = kit.camera((0, -4, 1), (0, 0, 1))
dad, pho, lad, wind = tiebi.build(), phoboman.build(), primm.build(), windman.build()
for hero in (dad, lad, wind):
    moods(hero.face, 5 if hero is wind else 3)
frost = fx.Frost(pho, icicles=13)


def dining_table():
    box(0, -.54, .735, 2.57, .92, .075, '#924737')
    for s in (-1, 1):
        for side in (-1, 1):
            box(1.09*s, -.54+.328*side, .35, .074, .074, .71, '#833c32')
    # Match the checked cloth at the end of Part One.
    box(0, -.54, .777, 2.59, .93, .013, '#fff3ce', .001)
    for i in range(-9, 10):
        box(i*.135, -.54, .785, .05, .93, .003, '#efabb3', 0)
    for i in range(-3, 4):
        box(0, -.54+.134*i, .788, 2.59, .051, .003, '#f3b4ba', 0)
        for j in range(-9, 10):
            box(j*.135, -.54+.134*i, .79, .05, .051, .002, '#c3585b', 0)


def hold():
    # Warm shafts through the cracks, no view of the harbour.
    warm = ('#b5653f', '#cb8153', '#bd744a', '#a65938')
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
    for i in range(10):
        z = i*.193+.096
        box(0, .95, z, 3.65, .072, .186, warm[i%4], .002)
        box(0, .995, z+.096, 3.66, .004, .022, '*#ffd99c', 0)
        for side in (-1, 1):
            box(1.80*side, -.21, z, .068, 2.32, .189, warm[(i+2)%4], .002)
            for x in (.84, 1.65):
                egg((x*side, .91, z), (.012, .008, .012), '#563438', .001)
    for x in (-1.68, -.8, .8, 1.68):
        box(x, .858, .95, .111, .107, 1.90, '#915039')
    for z in (.09, 1.49):
        box(0, .80, z, 3.53, .087, .122, '#df965e')
    for i in range(11):
        box(0, .812-.21*i, -.029, 3.64, .208, .058, warm[(i+1)%4], .002)
    box(0, -1.392, .031, 3.65, .08, .133, '#a15635')
    box(0, -1.392, 1.62, 3.65, .08, .146, '#854433')


def loaf():
    egg((0,0,.065),(.185,.085,.081),'#b85c26',.003)
    for i in (-1,0,1):
        slash = egg((0,0,0),(.016,.054,.01),'#ffcc7b',.001)
        slash.location = (i*.071,0,.141-.007*abs(i))
        slash.rotation_euler = (0,.145*i,-.41)


room = kitchen(night=True)
table = group('kitchen table', dining_table)
crate = group('pine crate', hold)
pot = lab.pot('dinner', .193, .218)
bread = group('bread', loaf)
bowls = [things.bowl() for _ in range(4)]
spoons = [things.spoon() for _ in range(4)]
for b in bowls:
    b.scale = (1.29,)*3
for sp in spoons:
    sp.scale = (1.25,)*3
puffs = fx.Steam(.115, .40, 16, 11)
kit.clean_light()

VIEWS = {
    1:((.08,-5.51,2.13),(.02,-.06,1.15),51),
    2:((-.373,-2.14,1.55),(-.867,.026,1.47),47),
    3:((-.124,-1.88,1.275),(-.272,.124,1.074),54),
    4:((-.052,-1.91,2.125),(-.15,-.489,.898),32),
    5:((-1.18,-2.418,1.326),(-.562,-.12,1.366),52),
    6:((-.355,-1.49,.835),(-.378,.12,.87),52),
    7:((-.193,-1.419,.996),(-.375,.119,.91),52),
    8:((-.427,-1.048,.805),(-.371,.136,.91),48),
    9:((.026,-4.661,1.184),(.006,.01,.727),43),
    10:((-.406,-1.458,1.024),(-1.07,.117,.844),54),
    11:((.188,-2.596,1.211),(.794,.17,.787),48),
    12:((.072,-5.183,1.144),(0,0,.676),47),
    13:((-.9,-3.62,1.54),(-.39,.05,1.207),51),
    14:((.204,-1.813,1.28),(-.23,.156,1.16),49),
    15:((-.36,-2.62,1.31),(-.683,.08,1.371),46),
    16:((-.435,-1.704,1.45),(-.902,.108,1.53),46),
}

# Mouth keys follow the exact takes, even when the camera cuts away.
# Pho-boman's voice moves a leaf. It is the same take before and after the thaw.
lines = Path(__file__).resolve().parents[1]/'sound/board/dinner'
speech = {}
for speaker, start, line in (
        (dad,145,'invite'),(pho,556,'why'),(dad,650,'plan'),
        (pho,849,'farewell'),(dad,939,'answer'),(dad,991,'butter'),
        (pho,1029,'slice'),(dad,1094,'lube'),(lad,1193,'ready'),(pho,1234,'three')):
    letters = json.loads((lines/(line+'.json')).read_text())['letters']
    if line=='farewell':
        space = next(i for i in reversed(range(len(letters))) if letters[i][0]==' ')
        cut = sum(letters[space][1:])/2
        letters = [(char,a-cut,b-cut) for char,a,b in letters[space+1:]]
    # Blender extrapolates the first vowel backwards and interpolates
    # between takes. Keep silent listeners at rest right up to each line.
    speaker.face.set(start-1,a=0,e=0,o=0)
    if line == 'invite':
        # Mouth poses at 24 fps relative to "Tonight". Avoid sounding
        # silent letters (night, friend) or flapping through the pauses.
        beats = [
            (0,'e',.25),(4,'o',.74),(7,'e',.32),(10,'a',1),(13,'e',.62),(16,'',0),
            (34,'',0),(35,'o',.56),(37,'e',.95),(40,'e',.28),(42,'e',.82),(45,'',0),
            (47,'e',.34),(48,'a',.91),(50,'o',.72),(54,'',0),
            (58,'',0),(61,'o',.63),(64,'e',.31),(66,'e',1),(69,'e',.27),
            (72,'a',.51),(75,'',0),
            (96,'',0),(99,'a',.92),(102,'o',.6),(104,'',0),(107,'e',.21),
            (110,'o',.94),(113,'e',.32),(116,'o',.65),(118,'',0),
            (121,'a',.77),(124,'e',.26),(126,'',0),
            (142,'',0),(144,'a',.97),(148,'e',.28),(150,'e',.58),(153,'o',.94),
            (157,'',0),(163,'',0),(165,'a',.85),(167,'e',.51),(168,'',0),
            (170,'e',.35),(172,'e',1),(175,'',0),(179,'a',.87),(181,'e',.28),
            (184,'e',.59),(186,'e',.29),(189,'e',1),(192,'e',.26),(195,'',0)]
        for offset,shape,weight in beats:
            speaker.face.set(start+offset,**{k:weight if k==shape else 0 for k in 'aeo'})
    else:
        motion.speak(speaker.face,letters,start)
    speech.setdefault(id(speaker),[]).append((start,start+round(letters[-1][-1]*24)))

crew = (dad,pho,lad,wind)
stools = ((-1.149,.233,.579),(-.369,.32,.025),(.374,.378,-.188),(1.174,.203,-.601))
standing = ((-.997,.288,.406),(-.25,.25,-.21),(.472,.376,-.23),(1.31,.154,-.538))
blinks = (
    (87,154,224,471,596,669,715,762,914,972,1116,1244),
    (116,262,316,379,424,463,557,617,838,875,949,1065,1156,1229),
    (98,466,539,921,1002,1167,1218),
    (115,493,904,1015,1189),
)


def expression(f,i):
    who = crew[i]
    blink = max(max(0,1-abs(f-t)/3) for t in blinks[i])
    if who is pho:
        # The second look toward the window costs him his smile. He sees
        # his friends after finishing his sentence, never before it.
        if f<=445:
            happy = .47+.48*ease(f,287,323)-.46*ease(f,392,433)
            sad,shock = 0,.3*(ease(f,362,369)-ease(f,383,394))
        elif f<786:
            happy = .36*(1-ease(f,457,497))
            sad = .89*ease(f,471,537)-.38*ease(f,621,642)
            shock = .34*(ease(f,467,487)-ease(f,498,514))
        else:
            happy = .92*ease(f,902,975)-.58*ease(f,1138,1168)+.53*ease(f,1227,1246)
            sad = .69*(1-ease(f,791,833))
            shock = .92*ease(f,809,856)*(1-ease(f,900,973))
        total = max(1,happy+sad+shock)
        swell = .16*math.sin(f*.147)+.49*(ease(f,1231,1240)-ease(f,1240,1255))
        who.face.set(f,calm=1,happy=happy/total,sad=sad/total,surprised=shock/total,
                     blink=blink,slosh=.16*math.sin(.114*f),swell=swell)
        return
    talking = any(a-2<=f<=b+1 for a,b in speech.get(id(who),()))
    concern = ease(f,451+i*6,527+i*4)*(1-ease(f,756,784))
    smile = (.68+.21*math.sin(.097*f+i))*(1-concern)
    if f>1121:
        smile *= 1-.7*ease(f,1121,1167)
    who.face.set(f,smile=smile*(.12 if talking else 1),
                 sad=concern*(.13 if talking else .66),blink=blink)


def standing_pose(f,i,carrying,rise):
    who = crew[i]
    x,y,turn = standing[i] if not carrying else (-.566,.035,0)
    spot = V((x,y,0))
    W = where(spot,turn)
    goals = {}
    tilt = .026*math.sin(f*.091+i)
    lean = .082 if who is dad else .01
    if carrying:
        # Both handles move with the wrists. Never drag the pot through
        # the tabletop or sweep a forearm through its rim.
        target = between(f,[(744,(-.57,-.54,1)),(754,(-1.25,-2,1.48))],11)
        goals = {k:local_hand(W,(s*.249,-.434,1.159+rise),k,.74)
                 for s,k in ((1,'L'),(-1,'R'))}
    elif who is dad:
        target = between(f,[(1,(-.69,-.47,.85)),(76,(-.34,-.6,1.05)),
                            (146,(-.08,-1.03,1.24)),(223,(.92,-.53,1.57)),
                            (273,(-.34,-.6,1.05)),(462,(-.21,.04,1.08)),
                            (674,(-.24,-.55,.95)),(692,(-.21,.04,1.08))],13)
        # Offer the table with an open palm high above the bowl, then
        # ask him to sit down again. No hand target sweeps through food.
        gesture = (ease(f,122,163)-ease(f,218,244)+ease(f,659,698)-ease(f,716,742))
        if gesture>0:
            goals['L'] = ((-.593,-.116,1.19+.088*gesture),(.64,-.77,.035),
                          (0,0,1),.115,gesture)
        tilt += .126*(ease(f,645,669)-ease(f,685,719))
    elif who is pho:
        target = between(f,[(1,(-.65,-.69,.95)),(83,(-.96,-.3,1.55)),
                            (242,(-.67,-1.08,1.31)),(295,(-.96,-.33,1.51)),
                            (348,(-.12,-.86,.8)),(365,(-.62,-1.05,1.31)),
                            (446,(-.96,-.37,1.52)),(467,(-1.85,-1.34,1.33)),
                            (587,(-1.04,-.04,1.46)),(687,(-.37,-.66,.86))],15)
        tilt += .168*(ease(f,277,309)-ease(f,322,348))
        tilt -= .16*(ease(f,549,568)-ease(f,581,608))
    else:
        target = between(f,[(1,(-.96,-.3,1.55)),(106+i*7,(-.21,.04,1.08)),
                            (151+i*3,(-.96,-.3,1.55)),(293,(-.21,.04,1.08)),
                            (482+i*5,(-1.85,-1.34,1.33)),(566,(-.21,.04,1.08))],13)
    pose(who,f,spot,turn,target,goals,lean=lean,tilt=tilt)


def choose(f,i):
    # The window is to his left. Follow his gaze across the counter,
    # then cut on his first stride past the place he leaves empty.
    who = crew[i]
    x,y,turn = standing[i]
    if who is pho:
        depart = ease(f,28,48)
        distance = .91*ease(f,29,56)
        x += distance
        target = between(f,[(1,(-.37,-.66,.86)),(8,(-1.85,-1.34,1.48)),
                            (24,(-1.85,-1.34,1.48)),(29,(2.3,-.51,1.12))],6)
        turn += 1.65*ease(f,29,42)
        base = None
        if f>31:
            a,r=motion.walk(pho,f,.25+distance/.66,stride=.33,lift=.067,swing=.12,bounce=.01)
            base=motion.mix(pho,(a,r),(motion.idle(pho,f,f/24),V()),1-ease(f,31,37))
        pose(pho,f,(x,y,0),turn,target,base=base,tilt=-.066*ease(f,14,24))
        who.face.set(f,calm=1,sad=.62-.32*depart,blink=1-min(1,abs(f-27)/3),slosh=.11*math.sin(f*.38))
    else:
        if who is lad or who is wind:
            x += 1.03*ease(f,24,52)
        pose(who,f,(x,y,0),turn,(-.25+.91*ease(f,29,56),.17,1.12))
        who.face.set(f,sad=.59)


def crate_pose(f,i):
    who = crew[i]
    x,y,turn = stools[i]
    spot = V((x,y,0))
    W = where(spot,turn)
    base = sitting(who,f,.101)
    # Fold the forearms forward over the lap, keeping them clear of the floor.
    a,_ = base
    for s,k in ((1,'L'),(-1,'R')):
        a['fore.'+k] = (-.22*s,-1,.12)
        a['hand.'+k] = (-.25*s,-1,.06)
        if hasattr(who,'grids'):
            a.update(motion.wrist(who,a,k,a['hand.'+k],(0,0,-1)))
    target = between(f,[(786,(-.39,-.07,.885)),(984+i*3,(-1.09,-.385,.95)),
                        (1030,(-.39,-.07,.885)),(1100,(-1.09,-.385,.95)),
                        (1149,(.03,-.862,.395)),(1193,(.35,-.35,.976)),
                        (1227,(-.39,-.13,.895))],10)
    tilt = .033*math.sin(.143*f+i)
    goals = {}
    if who is pho:
        target = between(f,[(786,(-.37,-.81,.24)),(806,(-.37,-.81,.93)),
                            (869,(-1.13,-.31,1.08)),(986,(-.05,-.76,.49)),
                            (1038,(-1.13,-.31,1.08)),(1138,(-.37,-.81,.49)),
                            (1161,(.19,-.66,.91)),(1207,(.03,-.862,.395)),
                            (1229,(-.37,-.81,1.05)),(1240,(.03,-.862,.395))],12)
        tilt += -.23*(ease(f,1021,1033)-ease(f,1056,1086))
    if who is dad:
        target = between(f,[(786,(-.31,-.707,.98)),(978,(.27,-.63,.67)),
                            (1072,(-.31,-.707,.98)),(1124,(-.27,-.86,.24))],10)
        if f>=932 and f<1149:
            # One continuous grip over the reverse angle. The spoon bowl
            # tilts toward the floor catches on "not for the bread".
            lift = ease(f,932,948)-ease(f,976,992)+ease(f,1086,1107)-ease(f,1123,1147)
            goals['R'] = local_hand(W,(-.23,-.387,.658+.087*lift),'R',.78)
    if who is lad:
        target = between(f,[(786,(-.39,-.07,.885)),(976,(1.21,-.37,1.2)),
                            (1002,(-1.13,-.31,1.08)),(1041,(-.39,-.07,.885)),
                            (1129,(.03,-.862,.395)),(1181,(-.39,-.07,.885)),
                            (1201,(.03,-.862,.395))],10)
    M,world = pose(who,f,spot,turn,target,goals,base=base,tilt=tilt)
    if goals:
        pin(spoons[i],f,tips(who,world,M,'R'),(0,-1,.12),
            (.57+.51*ease(f,1124,1147),0,1))


def framing(f,index,view,t,length):
    # Cut in the pauses of the invitation. Show the four place settings
    # on "All four", then both speaker and guest through the last syllable.
    if 138 <= f <= 361 and not decision:
        for start,end,angle in ((138,232,2),(233,279,1),(280,345,15),(346,361,3)):
            if start <= f <= end:
                view,t,length = angle,f-start,end-start+1
                break
    # Keep Tiebi in view for "Would you pass the butter" before cutting
    # to the plate. The opposite bench is listening to his request.
    if 932 <= f <= 1021:
        view,t,length = 10,f-932,90
    eye,aim,lens = VIEWS[view]
    u = ease(t,0,length-1)
    if 786<=f<878:
        # One thaw, continuous through the three close views.
        eye = between(f,[(786,VIEWS[6][0]),(796,VIEWS[7][0]),(821,VIEWS[8][0])],21)
        aim = between(f,[(786,VIEWS[6][1]),(796,VIEWS[7][1]),(821,VIEWS[8][1])],21)
        lens = 52-4*ease(f,821,842)
    elif view==9:
        # The wide cut is the reveal. Give the others time to register.
        eye = V(eye)+V((0,.32*(1-u),.08*(1-u)))
    elif view==4:
        eye = V(eye)+V((.28*(u-.5),-.11*u,.04*u))
    elif view==1:
        eye = V(eye)+V((0,-.17*(1-u),.08*(1-u)))
    else:
        # Small pushes favour the moments where the speaker changes their mind.
        if index in (4,17,18):
            lens -= 3
        lens += (3.4 if view in (13,14,16) else 1.65)*u
    shot(camera,f,eye,aim,lens)


first = 1
coat_runs = []
for index,(view,length) in enumerate(CUT):
    last = first+length-1
    inside = 6<=view<=12
    carrying = view==5
    close = view in (6,7,8)
    selected = [f for f in frames if first<=f<=last]
    if selected:
        print('Meal',index+1,first,last,flush=True)
        for f in (selected[0],selected[-1]):
            key(room,f,location=off if inside else V())
            key(table,f,location=off if inside else V())
            key(crate,f,location=V() if inside else off)
            key(bread,f,location=(.44,-.902,.014) if inside else (.162,-.798,.8))
        if not carrying and not close:
            if len(selected)==selected[-1]-selected[0]+1:
                coat_runs.append((selected[0],selected[-1]))
            else:
                coat_runs.extend((f,f) for f in selected)
    if first in (1,362,446,549,744,786,1022,1149,1227):
        puffs.past.clear()
    for f in selected:
        t = f-first
        rise = .076*ease(t,3,25) if carrying else 0
        pos = (-.22,-.982,.005) if inside else (-.69,-.433,.793)
        pot_at = V((-.566,-.372,.995+rise)) if carrying else V(pos)
        key(pot,f,location=pot_at)
        puffs.at(f,.29 if inside else .44,pot_at+up*.20)
        if 785<=f<=878 or f==frames[0] or f==frames[-1] or (want and '-' not in want[0]):
            frost.at(f,.905*(1-ease(f,786,865)) if f>=786 else 0)
        if decision:
            shot(camera,f,(-.42,-1.67,1.21),(-.25,.18,1.118),54)
        else:
            framing(f,index,view,t,length)
        for i,(who,bowl,spoon) in enumerate(zip(crew,bowls,spoons)):
            hidden = (carrying and who is not dad) or (close and who is not pho)
            if hidden:
                key(who.rig,f,location=off)
            if inside:
                point = V(((-.99,-.315,.331,.965)[i],-.473,.399))
                key(bowl,f,location=off if hidden else point)
                if hidden or f>=1149:
                    key(spoon,f,location=off)
                elif who is not dad or f<932:
                    key(spoon,f,location=point+V((.037,.041,.141)),rotation_euler=(.29,-.40,0))
            else:
                point = V(((-1.005,-.149,.387,.942)[i],-.539+.095*(i%2),.794))
                key(bowl,f,location=point)
                key(spoon,f,location=point+V((.15,0,.013)),rotation_euler=(-1.57,0,-.186))
            if hidden:
                continue
            if decision:
                choose(f,i)
                continue
            expression(f,i)
            # Sample subtle idle movement on twos. The camera, all speech
            # and any grip are keyed on every single frame.
            if t%2 and f not in (selected[0],selected[-1]) and not (
                    who is dad and (carrying or 932<=f<1149)):
                continue
            if inside:
                crate_pose(f,i)
            else:
                standing_pose(f,i,carrying,rise)
    first += length

for lo,hi in coat_runs:
    primm.coat(lad,lo,hi)
jumps(camera,camera.data)
render(out,STOP,[],want)
