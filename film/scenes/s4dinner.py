"""Two dinners, sixteen animatic poses. -- OUT half 1 2 ... 12"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_kitchen import (V, kit, things, fx, group, primm, windman,
                          phoboman, tiebi, kitchen, moods, pose, box, egg, sitting,
                          where, local_hand, off, up, key, shot, jumps, render, span, parse)
from s07_people import pin, tips
from sets import lab

out, _, half, want = parse(sys.argv)
frames = list(span(want, 16))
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

for f in frames:
    inside = 6 <= f <= 12
    key(room, f, location=off if inside else V())
    key(table, f, location=off if inside else V())
    key(crate, f, location=V() if inside else off)
    if inside:
        coords = [(-1.149,.233,.579), (-.369,.32,.025), (.374,.378,-.188), (1.174,.203,-.601)]
        pot_at = V((-.22,-.982,.005))
    else:
        coords = [(-.997,.288,.406), (-.25,.25,-.21), (.472,.376,-.23), (1.31,.154,-.538)]
        pot_at = V((-.69,-.433,.793))
    if f == 5:
        coords[0] = (-.566,.035,0)
        pot_at = V((-.566, -.372, .995))
    key(pot, f, location=pot_at)
    key(bread, f, location=(.44, -.902, .014) if inside else (.162, -.798, .8))
    # Steam stores a history of emitter positions. These are isolated takes.
    puffs.past.clear()
    puffs.at(f, .44 if f < 6 else .26, pot_at+up*.20)
    frost.at(f, {6:.87, 7:.59, 8:.17}.get(f, 0))
    pho.face.set(f, calm=1, happy={1:.59, 3:1., 4:.72, 11:.5, 12:.98}.get(f,0),
                 surprised={6:.3, 7:.5, 8:.89, 9:.91}.get(f,0),
                 sad={13:.29, 14:.94, 15:.86, 16:.71,6:.60, 7:.31, 10:.41}.get(f,0), bob=.65 if f==8 else 0)

    for i,(who, (x,y,turn), bowl, spoon) in enumerate(zip((dad,pho,lad,wind), coords, bowls, spoons)):
        spot = V((x,y,0))
        W = where(spot, turn)
        if who is not pho:
            who.face.set(f, smile=.80 if f not in (5,11,13,14,15,16) else 0,
                         laugh=.96 if f==11 else 0, sad=.54 if f in (5,13,14,15,16) else 0)
        if not inside:
            if f == 5 and who is not dad:
                key(who.rig, f, location=off)
            else:
                target = V((-.34,-.6,1.05)) if who is dad else V((-.96,-.3,1.55))
                if f>=13:
                    target = V((-.21,.04,1.08)) if who is not pho else V((-1.85,-1.34,1.33) if f<15 else (-1.04,-.04,1.46))
                if who is dad and f==2:
                    target = V((-.08,-1.03,1.24))
                if who is pho and f==3:
                    target = V((-.67,-1.08,1.31))
                goals = {}
                if who is dad and f == 5:
                    goals = {k:local_hand(W, (s*.249,-.434,1.159),k,.74) for s,k in ((1,'L'),(-1,'R'))}
                    target = V((-1.25,-2,1.48))
                pose(who, f, spot, turn, target, goals, lean=.092 if who is dad else 0)
            bp = V(((-1.005,-.149,.387,.942)[i],-.539+.095*(i%2),.794))
            key(bowl, f, location=bp)
            key(spoon, f, location=bp+V((.15,0,.013)), rotation_euler=(-1.57,0,-.186))
            continue
        base = sitting(who, f, .101)
        # Match the soup's close-up across the interruption. Do not reveal the
        # others or their bowls until the pull-back to the four of them.
        target = V((-.37,-.81,.93 if f>=7 else .24)) if who is pho else V((-.39,-.07,.885))
        if f >= 9 and who is pho:
            target = V((-1.13,-.31,1.08))
        if f == 11 and who is lad:
            target = V((1.21,-.37,1.2))
        if f == 12:
            target = V((.03,-.862,.395))
        if f <= 8 and who is not pho:
            key(who.rig, f, location=off)
            key(bowl, f, location=off)
            key(spoon, f, location=off)
            continue
        point = W.inverted() @ V(((-.99,-.315,.331,.965)[i],-.473,.399))
        goals = {}
        if who is dad and f == 10:
            goals['R'] = local_hand(W,(-.23,-.387,.717),'R',.78)
            target = V((-.31,-.707,.98))
        M, world = pose(who, f, spot, turn, target, goals, base=base,
                        tilt=-.21 if f==12 and who is pho else .16 if f==11 else 0)
        key(bowl, f, location=W @ point)
        if who is dad and f == 10:
            pin(spoon, f, tips(who, world, M, 'R'), (0,-1,.12), (.57,0,1))
        else:
            key(spoon, f, location=W @ (point+V((.037,.041,.141))), rotation_euler=(.29,-.40,turn))

    eye, aim, lens = {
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
    }[f]
    shot(camera, f, eye, aim, lens)

for frame in frames:
    if frame in (1,2,3,4,9,10,11,12):
        primm.coat(lad,frame,frame)
jumps(camera,camera.data)
render(out,16,[],want)
