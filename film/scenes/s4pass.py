"""Pass the butter. blender -b --python scenes/s4pass.py -- OUT half 1-144

24 fps. Frames 62..88 are contact. For stills, request e.g. 10 54 62 76 88 122.
The dish is driven by the surface of Primm's animated glove, not by his bones.
"""
import json
import math
import sys
import bpy
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_common import dialogue
from four_kitchen import (V, kit, things, fx, group, primm, windman, hands, motion,
                          phoboman, tiebi, moods, pose, box, egg, sitting,
                          where, reach, look, put, up, key, shot, jumps, render,
                          ease, span, parse)
from four_quay import quay
from sets import lab, harbour

FIRST, LAST, STOP = 62, 88, 144
out, _, half, want = parse(sys.argv)
frames = sorted(set(span(want, STOP)) | {FIRST, LAST})
stage = kit.stage(night=harbour.LOOK['sunrise'])
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 5
camera = kit.camera((0,-4,1),(0,0,1))
camera.data.clip_end = 1600
quay()

wood = ('#d59656', '#e3a15c', '#d09052', '#d59656', '#e0a461', '#ce8745')
iron, oak = '#722f32', '#99512c'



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


def loaf():
    egg((0,0,.065),(.185,.085,.081),'#b85c26',.003)
    for i in (-1,0,1):
        slash = egg((0,0,0),(.016,.054,.01),'#ffcc7b',.001)
        slash.location = (i*.071,0,.141-.007*abs(i))
        slash.rotation_euler = (0,.145*i,-.41)


rise = .168
pallet = group('pallet.table',deck,(0,0,rise))
butter = group('dish',butter_dish)
dad, pho, lad, wind = tiebi.build(), phoboman.build(), primm.build(), windman.build()
for hero in (dad, lad, wind):
    moods(hero.face, 5 if hero is wind else 3)
pot = lab.pot('dinner', .193, .218)
bread = group('bread', loaf)
bowls = [things.bowl() for _ in range(4)]
spoons = [things.spoon() for _ in range(4)]
for b in bowls:
    b.scale = (1.10,)*3
for sp in spoons:
    sp.scale = (1.25,)*3
puffs = fx.Steam(.115, .40, 16, 11)
kit.clean_light()

# Two separate lanes. The bowls never move and the dish rests on the red checks.
top = rise + .399
lane = -.476
seats = ((dad,-1.149,.233,.579), (pho,-.369,.32,.025),
         (lad,.312,.062,.105), (wind,1.174,.203,-.601))
places = [V((x,-.263,top)) for x in (-.99,-.358,.178,1.01)]
for bowl, spoon, p in zip(bowls, spoons, places):
    bowl.location = p
    spoon.location = p + V((.03,.026,.115))
    spoon.rotation_euler = (.29,-.40,0)
pot.location = (-.22,-.982,.005+rise)
bread.location = (.44,-.902,.014+rise)


def pass_pose(f, spot, turn, target, base, laugh):
    # Move the elbow outwards so the forearm clears the bowl and the plank.
    W = where(spot, turn)
    a, r = base
    a = look(lad, a, r, W, target, .87, 1.12, .18, laugh)
    slide = ease(f,FIRST,LAST)
    hand = V((.461+.314*slide, -.508, top+.038))
    hand = hand.lerp(V((.403,-.229,.834)), 1-ease(f,40,FIRST))
    hand = hand.lerp(V((.501,-.229,.837)), ease(f,LAST,108))
    a = reach(lad,f,a,r,W,'L',hand,way=(.36,-1,-.28),palm=(0,0,-1),pole=(1,.1,.4))
    hands.shape(lad,'L',open=1)
    put(lad,f,a,r,spot,turn)


line = Path(__file__).resolve().parents[1]/'sound/board/dinner/last.json'
dialogue(wind.face,json.loads(line.read_text())['letters'],8)


for f in frames:
    puffs.at(f,.37,pot.location+up*.20)
    focus = V((.66+.314*ease(f,FIRST,LAST),lane,top+.07))
    for i,(who,x,y,turn) in enumerate(seats):
        start = (103,97,93,110)[i]
        joy = ease(f,start,start+6)
        beat = joy * math.sin((f-start)*(.56+.03*i))
        blink = max(0,1-abs(f-(19,34,48,54)[i])/3)
        if who is pho:
            pho.face.set(f,calm=1,happy=.58+.4*joy,blink=blink)
        else:
            talking = who is wind and 6<=f<=36
            who.face.set(f,smile=(.66-.51*joy)*(.12 if talking else 1),
                         laugh=.72*joy+.22*beat,blink=blink)
        target = V((-.21,.06,1.08)) if who is wind else V((1.02,-.17,1.11))
        target = target.lerp(focus,ease(f,32+i*3,45+i*3))
        target = target.lerp(V((-.11 if who is wind else .71,-.25,1.17+.115*beat)),
                             ease(f,start-3,start+8))
        spot = V((x,y,rise))
        base = sitting(who,f,.101)
        if who is lad:
            pass_pose(f,spot,turn,target,base,.065*beat)
        else:
            goals = {}
            if who is wind:
                hand = V((.834,-.227,.847+.08*ease(f,5,21)-.069*ease(f,33,49)+.012*beat))
                goals['R'] = (hand,(-.84,-.51,.13),(0,0,1),.115)
            pose(who,f,spot,turn,target,goals,base=base,
                 tilt=.073*beat-(.136 if who is pho else 0))
    if f<49:
        shot(camera,f,(.206,-2.36,1.18),(1.021,-.11,1.019),48)
    elif f<95:
        dx = .22*ease(f,58,91)
        shot(camera,f,(.31+dx,-1.665,1.156),(.56+dx,-.405,.667),53)
    else:
        shot(camera,f,(-.23,-5.093+.22*ease(f,95,144),1.682),(0,-.13,.913),45)

jumps(camera,camera.data)
if len(frames) == frames[-1]-frames[0]+1:
    primm.coat(lad,frames[0],frames[-1])
else:
    for f in frames:
        primm.coat(lad,f,f)


def hand_meshes(hero, side):
    # Includes the forearm where it is fused to the glove. Exclude ink copies.
    return [o for o in hero.rig.children if o.type=='MESH' and '.ink' not in o.name
            and not o.hide_render
            and ('hand.'+side in o.vertex_groups or 'thumb0.'+side in o.vertex_groups)]


def points(objects, graph):
    chunks = []
    for original in objects:
        obj = original.evaluated_get(graph)
        verts = obj.data.vertices
        xyz = np.empty(3*len(verts),dtype=np.float32)
        verts.foreach_get('co',xyz)
        M = np.array(obj.matrix_world)
        chunks.append(xyz.reshape(-1,3) @ M[:3,:3].T + M[:3,3])
    return np.concatenate(chunks)


def gap(vertices,center,extent):
    # Signed minimum vertex distance to a solid box (half sizes), millimetres.
    delta = np.abs(vertices-center)-extent
    dist = np.linalg.norm(np.maximum(delta,0),axis=1)+np.minimum(delta.max(axis=1),0)
    return round(float(dist.min())*1000,3)


pairs = {(i,k):hand_meshes(hero,k) for i,(hero,*_) in enumerate(seats) for k in 'LR'}
assert all(pairs.values()), 'missing hand mesh'


def support(glove):
    # Outermost glove vertex in the dish lane, plus a sub-millimetre air gap.
    tips = glove[glove[:,1] < lane+.081]
    return float(tips[:,0].max()) + .1465 + .001


def endpoint(f):
    stage.frame_set(f)
    return support(points(pairs[2,'L'],bpy.context.evaluated_depsgraph_get()))


begin, end = endpoint(FIRST), endpoint(LAST)
checks = []
for f in frames:
    stage.frame_set(f)
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = {pair:points(objects,graph) for pair,objects in pairs.items()}
    active = meshes[2,'L']
    x = begin if f<FIRST else end if f>LAST else support(active)
    if FIRST-4<=f<=LAST+4:
        x = max(x,support(active))
    if checks:
        x = max(x,checks[-1]['dish_x_m'])
    key(butter,f,location=(x,lane,top))
    all_hands = np.concatenate(list(meshes.values()))
    def dish_gap(v):
        return min(gap(v,(x,lane,top+.019),(.1465,.078,.019)),
                   *(gap(v,(x+s*.1395,lane,top+.055),(.007,.078,.017)) for s in (-1,1)))
    checks.append(dict(frame=f,dish_x_m=round(x,5),glove_dish_mm=dish_gap(active),
                       dish_mm=dish_gap(all_hands), butter_mm=gap(all_hands,(x,lane,top+.0715),(.0945,.0495,.0335)),
                       bowls_mm=min(gap(all_hands,p+V((0,0,.045)),(.105,.105,.045)) for p in places),
                       plank_mm=gap(all_hands,(0,-.365,top-.028),(1.29,.216,.028))))
Path(out).mkdir(parents=True,exist_ok=True)
(Path(out)/'clearance.json').write_text(json.dumps(checks,indent=2)+'\n')
print('Glove push',begin,end,'minimum clearance (mm)',
      {k:min(r[k] for r in checks) for k in checks[0] if k.endswith('_mm')},flush=True)
for check in checks:
    if min(v for k,v in check.items() if k.endswith('_mm')) < 0:
        raise RuntimeError(f'Hand crosses a solid: {check}')
render(out,STOP,[],want)
