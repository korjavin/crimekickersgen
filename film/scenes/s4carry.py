"""The heavy parcel, 120 frames at 24 fps. Audit every keyed frame before rendering.

Use -- OUT audit 1-120 to check the moving rig without scenery or rendering.
"""
import csv
from math import pi, sin
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector as V

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM/'scenes')]
from four_kitchen import box, egg
from four_quay import quay
from heroes import rtv02
from scene import ease, key, render, shot
from sets import harbour
from sets.home import group
from two_common import parse, put, span, X, Zt
from s304_merge import metal
import kit

out, _, half, want = parse(sys.argv)
delivery = 'delivery' in want
if delivery:
    want.remove('delivery')
audit_only = 'audit' in want
if audit_only:
    want.remove('audit')
stage = kit.stage(night=harbour.LOOK['sunrise'])
stage.render.resolution_percentage = 50 if half else 100
stage.eevee.taa_render_samples = 5
cam = kit.camera((0,-6,2),(0,0,1))
cam.data.clip_end = 1600
if not audit_only:
    quay()
navy, red, ivory = '#243553', '#a33c37', '#fff2d6'
wood = ('#d59656', '#e3a15c', '#d09052', '#d59656', '#e0a461', '#ce8745')
iron, oak = '#722f32', '#99512c'

STOP, CUT = (72, 73) if delivery else (120, 55)
RAIL, UNDER, HALF = 1.754, .755, .011
STANCE, LANE, GRIP = 2.283, .758, .562
END = LANE + GRIP + .121
WALL = 1.506  # Includes the overhanging lid and the iron corner guards.

def shipping():
    box(0,0,.053,2.88,1.98,.106,oak)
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
        # Two hands fit between the standoffs. The extension leaves room
        # for two pairs of broad shoulder caps side by side at each end.
        for t in (-LANE, 0, LANE):
            box(s*(1.44+RAIL)/2,t,UNDER+HALF,RAIL-1.44,.058,2*HALF,navy)
        box(s*RAIL,0,UNDER+HALF,.035,2*END,2*HALF,navy)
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


def riverboat():
    # Deck surface is at local z=0. The waterline is at -.54.
    box(0,0,-.55,10.72,4.59,.48,red,.014)
    box(0,0,-.223,11.06,4.72,.35,navy,.014)
    box(0,0,-.047,11.12,4.78,.094,'#828aa2',.009)
    box(0,-2.366,-.18,10.95,.016,.047,ivory)
    for i in range(-4,5):
        egg((i,-2.389,-.223),(.15,.077,.155),'#161c30')
        egg((i,-2.46,-.223),(.078,.012,.08),'#536380')
    box(3.66,.25,.965,2.48,3.1,1.93,ivory,.012)
    box(3.66,.25,.225,2.52,3.13,.45,red)
    for i in range(3):
        box(2.94+.72*i,-1.314,1.32,.585,.04,.68,navy)
        box(2.94+.72*i,-1.343,1.32,.493,.028,.59,'*#8db6ce')
        box(2.40,-.66+.86*i,1.32,.048,.702,.68,navy)
    box(3.66,.25,1.98,2.89,3.49,.126,navy)
    box(3.66,.25,2.083,2.93,3.54,.08,'#fff7ec')
    for z,col in ((2.34,red),(2.72,ivory),(3.1,navy)):
        box(4.32,.45,z,.618,.646,.38,col)
    box(2.97,.05,2.89,.038,.038,1.58,navy)
    for i,c in enumerate((red,ivory,'#419371')):
        box(3.406,.05,3.55-.145*i,.836,.023,.144,c)
    for sx in (-5.06,5.06):
        for sy in (-1.886,1.886):
            box(sx,sy,.172,.177,.177,.344,navy)
            box(sx,sy,.333,.34,.224,.08,navy)


crate = group('freight', shipping)
lid = group('freight.lid', cover)
if not audit_only:
    group('barge', riverboat, at=(1.28,7.36,0))
    group('ramp',lambda: box(0,0,-.057,5.47,2.04,.114,'#515a73'), at=(0,3.98,0))
robots = [rtv02.build() for i in range(4)]
steel = [o for robot in robots for o in robot.rig.children if o.type == 'MESH']
kit.clean_light('fleet',steel,steel)
solo = [(1, 0)]
team = [(s, t*LANE) for s in (1, -1) for t in (-1, 1)]


def porter(bot, f, side, lane, lift, crouch, look, turn, jitter):
    # The rail, not the bobbing pelvis, drives each hand. Both magnets
    # sit flush against the underside, with the thumbs over the rail.
    root = V((jitter, .053*crouch/.45, -crouch))
    a = dict(bot.hang)
    # Plant both feet and fold the knees between the heavy forearm discs.
    for s,k in ((1,'L'),(-1,'R')):
        hip,knee,foot = (V(bot.joints[b+k][0]) for b in ('thigh.', 'shin.', 'foot.'))
        a['thigh.'+k],a['shin.'+k] = kit.reach(
            hip+root, foot, (knee-hip).length, (foot-knee).length, (-s*.054,-1,0))
        a['foot.'+k] = Quaternion()
    a['spine'] = X(.12 + .61*crouch)
    a['chest'] = X(.15 + .72*crouch)
    a['head'] = Zt(turn) @ X(look)
    for s,k in ((1,'L'),(-1,'R')):
        at = V((s*GRIP, RAIL+.035-STANCE, UNDER+lift))
        a = metal(bot,f,a,root,k,at,(0,-1,0),(0,0,1),.32,pole=(s*.12,1,-.12))
    put(bot,f,a,root,(side*STANCE,lane,0),-side*pi/2)
    rtv02.scan(bot,f,glow=1,spot=turn,point=.65)


def animate(f):
    if f < CUT:
        # A long trembling heave, a buckling of knees, then a look for help.
        load = ease(f,7,18)-ease(f,29,33)
        tremor = sin(f*2.35)*load
        crouch = (.433+.061*ease(f,1,7)-.091*load+.009*tremor
                  +.066*(ease(f,29,33)-ease(f,34,41)))
        lift = 0
        look = .54-.87*load-.59*ease(f,35,42)
        turn = -.84*ease(f,41,48)
        if delivery:
            # Empty on arrival. The same grip takes one robot no effort.
            lift = .47*(1-ease(f,31,61))
            crouch = .494-.84*lift
            look,turn,tremor = .16+.35*ease(f,31,57),0,0
        porter(robots[0],f,1,0,lift,crouch,look,turn,.011*tremor)
        for i,bot in enumerate(robots[1:]):
            key(bot.rig,f,location=(i*4,0,-50))
        if delivery:
            # Stay on the handle side throughout the descent. The reverse
            # angle used to flip the screen direction just as the box moved.
            u = ease(f,1,71)
            shot(cam,f,(4.36,-6.8+.38*u,2.38-.24*u),(.38,0,1.14-.31*u),45)
        else:
            push = ease(f,1,38)
            shot(cam,f,(3.766,-6.456+.72*push,1.29-.18*push),(.389+.35*push,0,.914),44)
    else:
        # Four scanners dip in sequence. One lift, a little overshoot and settle.
        lift = .55*ease(f,72,93)-.06*ease(f,93,100)+.009*ease(f,100,107)
        for i,(side,lane) in enumerate(team):
            dip = ease(f,56+i*2,66+i*2)
            crouch = .415+.079*dip-.84*lift
            look = .12+.39*dip-.48*ease(f,76,94)
            porter(robots[i],f,side,lane,lift,crouch,look,0,0)
        # Descend a little so daylight under the box reads after the lift.
        drop = ease(f,59,114)
        shot(cam,f,(.075,-5.03-2.95*drop,9.21-2.96*drop),(0,0,1.1),43)
    key(crate,f,location=(0,0,lift))
    key(lid,f,location=(0,0,lift+1.583))


def audit(f):
    stage.frame_set(f)
    graph = bpy.context.evaluated_depsgraph_get()
    local = crate.evaluated_get(graph).matrix_world.inverted()
    for i,(side,lane) in enumerate(solo if f < CUT else team):
        for hand in 'LR':
            gap, nearest, contact = float('inf'), '', None
            # parts is the rig's list of solid meshes, excluding outline copies.
            for obj,bone in robots[i].parts:
                if not bone.endswith('.'+hand) or not bone.startswith(('hand.', 'fore.', 'grip')):
                    continue
                # Building a second rig prefixes all prior meshes with 'rig:'.
                kind = obj.name.rsplit(':',1)[-1].split('.',1)[0]
                if kind == 'gap':
                    continue
                mesh = obj.evaluated_get(graph)
                transform = np.asarray(local @ mesh.matrix_world)
                verts = mesh.data.vertices
                coords = np.empty(3*len(verts),dtype=np.float32)
                verts.foreach_get('co',coords)
                points = coords.reshape((-1,3)) @ transform[:3,:3].T + transform[:3,3]
                # A separating plane outside the entire wooden box proves
                # clearance even for triangles with no vertex inside a plank.
                x = side*points[:,0]
                clearance = x.min()-WALL
                if clearance < gap:
                    gap,nearest = clearance,obj.name
                if kind == 'magnet':
                    pad = points[(abs(x-RAIL)<.0175) & (abs(points[:,1])<END)]
                    contact = UNDER-pad[:,2].max() if len(pad) else float('inf')
            if not nearest or contact is None:
                parts = [o.name for o,b in robots[i].parts if b == 'hand.'+hand]
                raise RuntimeError(f'No physical hand or magnet: {f=} {i=} {hand=} {nearest=} {contact=} {parts=}')
            yield f,i,hand,nearest,gap*1000,contact*1000


frames = span(want,STOP)
for frame in frames:
    animate(frame)
Path(out).mkdir(parents=True,exist_ok=True)
with (Path(out)/'carry-clearance.csv').open('w',newline='') as stream:
    writer = csv.writer(stream)
    writer.writerow(['frame','robot','hand','nearest_mesh','wall_clearance_mm','magnet_gap_mm'])
    worst_gap, worst_error, count = float('inf'), 0, 0
    for frame in frames:
        for row in audit(frame):
            count += 1
            worst_gap = min(worst_gap,row[-2])
            worst_error = max(worst_error,abs(row[-1]))
            writer.writerow(row)
            if row[-2] < 2 or abs(row[-1]) > 1:
                raise RuntimeError(f'Unsafe grip: {row}')
    print(f'Carry: {count} hand checks, minimum clearance {worst_gap:.3f} mm, '
          f'maximum contact error {worst_error:.3f} mm', flush=True)
if not audit_only:
    render(out,STOP,[],want)
