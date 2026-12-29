"""Parents of Part Five. Local -Y faces stage. Rows run from y=0 to 4, feet z=0.
audience(skip={(0,1)}) omits the father in the aisle seat to shoot a separate performance.
parent(0, standing=True) returns his rig, parent(1) his neighbour in green spectacles.
Arms take local elbow, wrist and fingertip coordinates, right side is -1.
"""
import math
import bpy
import kit
from mathutils import Vector as V, Euler
from types import SimpleNamespace
from functools import lru_cache
import numpy as np
from scene import key
from four_kitchen import mat

INK='#251832'
SKIN=['#f7b672','#ffbd7e','#c47c4c','#805039','#e8a465','#ae643a']
HAIR=['#66371d','#a44125','#261b26','#4e2f26','#d99842','#74645d','#d5d1b6']
TOP=['#579add','#38875a','#86384a','#7f569c','#e08c32','#255177','#398a89','#b44b40','#85634b','#384057']
NAVY='#353149'


def empty(name,base=None,at=(0,0,0)):
    o=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(o)
    o.parent=base
    o.location=at
    return o


# Keep the five aisle actors' jointed fingers. For distant guests assemble
# immutable parts directly into one mesh per moving parent transform.
_BATCH = None


@lru_cache(None)
def lowball():
    points,faces=kit.rings([[(math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))
                             for a in np.linspace(0,math.tau,12,endpoint=False)]
                            for b in np.linspace(-1.54,1.54,9)])
    return np.array(points),faces


def bake_batch():
    global _BATCH
    points,faces=lowball()
    for base,items in _BATCH.items():
        vertices,polys,materials,indices=[],[],[],[]
        for piece in items:
            if piece.color not in materials: materials.append(piece.color)
            rot=Euler(tuple(piece.rotation_euler)).to_matrix()
            coords=(points*np.array(piece.scale))@np.asarray(rot).T+np.array(piece.location)
            idx=len(vertices)
            vertices.extend(coords.tolist())
            polys.extend(tuple(idx+j for j in face) for face in faces)
            indices.extend([materials.index(piece.color)]*len(faces))
        obj=kit.mesh('parent.detail',(vertices,polys),mat(materials[0]))
        for c in materials[1:]: obj.data.materials.append(mat(c))
        obj.data.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
        obj.parent=base
    _BATCH=None


def orb(base,p,r,c,turn=0,animated=False):
    if _BATCH is not None and not animated:
        o=SimpleNamespace(location=V(p),scale=V(r),rotation_euler=Euler((0,turn,0)),color=c)
        _BATCH.setdefault(base,[]).append(o)
        return o
    # Share geometry even between parents in different rows.
    me=bpy.data.meshes.get('parent.ball.'+c)
    if me is None:
        o=kit.mesh('parent',kit.ball((0,0,0),(1,1,1)),mat(c))
        o.data.name='parent.ball.'+c
    else:
        o=bpy.data.objects.new('parent',me)
        bpy.context.collection.objects.link(o)
    o.parent=base
    o.location=p
    o.scale=r
    o.rotation_euler.y=turn
    return o


def segment(o,a,b,f=None):
    v=V(b)-V(a)
    params=dict(location=(V(a)+V(b))*.5,scale=(o.scale.x,o.scale.y,v.length*.56),
                rotation_euler=v.to_track_quat('Z','Y').to_euler())
    if f is None:
        for k,w in params.items(): setattr(o,k,w)
    else:
        key(o,f,**params)


class parent:
    def __init__(self,n=0,standing=False,at=(0,0,0),turn=0):
        self.root=h=empty('parent.%02d'%n,None,at)
        h.rotation_euler.z=turn
        height=1.35 if standing else .95+(.03*(n%4)-.045 if n>1 else -.035*n)
        self.height=height
        skin=SKIN[n%6]
        hair=HAIR[n%7]
        top=TOP[n%10]
        wide=.166+.011*((n*3+1)%5)
        z=height
        for sign in (-1,1):
            hip=(sign*.09,0,z-.42)
            knee=(sign*.115,0 if standing else -.35,.49)
            foot=(sign*.125,-.33 if not standing else .005,.064)
            for a,b,w in [(hip,knee,.089),(knee,foot,.067)]:
                segment(orb(h,a,(w,w,1),NAVY),a,b)
            orb(h,(foot[0],foot[1]-.06,.063),(.077,.143,.06),'#291e2a')
        orb(h,(0,0,z-.235),(wide,.136,.312),top)
        orb(h,(0,0,z-.041),(wide+.035,.126,.115),top)
        orb(h,(0,0,z+.049),(.061,.067,.102),skin)
        # Layered shirt, lapels and a button placket. The palette follows
        # each seat so reverse angles preserve the same costume.
        trim=['#263d6e','#154c41','#532139','#482651','#86411f'][n%5]
        linen=['#eaf7ff','#fff1c8','#f1cd9b','#ffcfae'][n%4]
        orb(h,(0,-.12,z-.058),(.059,.016,.083),linen)
        orb(h,(0,-.133,z-.24),(.013,.009,.12),trim)
        for s in (-1,1):
            orb(h,(s*.052,-.135,z-.075),(.024,.012,.097),trim,s*.49)
            orb(h,(s*.042,-.144,z-.027),(.019,.009,.040),linen,-s*.59)
            orb(h,(s*.133,-.106,z-.29),(.046,.012,.011),trim,-s*.22)
        for q in range(3): orb(h,(0,-.144,z-.17-.068*q),(.009,.005,.009),'#ffc04f')
        if n%4==0:
            orb(h,(0,-.151,z-.045),(.021,.013,.024),'#a93037')
            orb(h,(0,-.15,z-.088),(.016,.009,.043),'#c73836')
        if n%4==1:
            orb(h,(-.085,-.146,z-.104),(.024,.01,.024),'#eaaa33')
            orb(h,(-.085,-.156,z-.104),(.014,.007,.014),'#177780')
        self.head=g=empty('parent.head',h,(0,-.018,z+.21))
        g.scale=(1+.038*(n%4),1,1.08+.03*(n%3))
        orb(g,(0,0,0),(.116,.115,.154),skin)
        orb(g,(0,-.033,-.054),(.092,.083,.101),skin)
        orb(g,(0,-.124,-.031),(.021,.032,.024),skin)
        self.mouth=orb(g,(0,-.112,-.084),(.035,.007,.012),'#641f2f',animated=True)
        # Normalised mouth children follow the animated jaw.
        orb(self.mouth,(0,-.76,-.44),(.65,.27,.39),'#e57c71')
        orb(self.mouth,(0,-.75,.55),(.78,.28,.245),'#fff4d8')
        if n==0:
            # The front-row father's brush moustache follows the jaw.
            for sign in (-1,1):
                orb(g,(sign*.021,-.124,-.058),(.03,.012,.011),hair,sign*.22)
                orb(g,(sign*.042,-.118,-.066),(.013,.009,.007),hair,sign*.60)
                orb(g,(sign*.103,-.041,.048),(.014,.028,.052),hair)
        self.eyes=[]
        for sign in (-1,1):
            orb(g,(sign*.113,-.003,-.02),(.022,.019,.036),skin)
            orb(g,(sign*.119,-.02,-.019),(.011,.005,.022),'#ab593e')
            if n%5 in (1,3):
                orb(g,(sign*.118,-.048,-.061),(.011,.011,.014),'#ffcb51')
            eye=empty('eye',g,(sign*.047,-.104,.006))
            self.eyes.append(eye)
            eye.scale=(.91,1,.66 if n==0 else .78 if n==1 else .83)
            if n%6==1:
                orb(eye,(0,-.002,0),(.047,.016,.044),'#124f42')
                orb(g,(0,-.119,.011),(.021,.006,.007),'#124f42')
            orb(eye,(0,-.008,.005),(.039,.017,.032),INK)
            orb(eye,(0,-.011,0),(.036,.017,.031),'#fff4d8')
            orb(eye,(0,-.025,0),(.017,.006,.022),['#633822','#216358','#314465'][n%3])
            orb(eye,(0,-.03,0),(.011,.004,.016),INK)
            orb(eye,(-.005,-.035,.01),(.005,.002,.006),'*#fffaf0')
            orb(g,(sign*.048,-.106,.054),(.037,.011,.009 if n==0 else .006),hair,sign*.10)
            if n==1:
                for i in range(3): orb(g,(sign*(.056+i*.011),-.102+i*.004,-.042+.009*(i%2)),(.0035,.004,.004),'#a34e32')
        cut=n%5
        orb(g,(0,.032,.064 if cut!=4 else .005),(.128,.119,.122),hair)
        if cut==0:
            for i in range(11):
                a=i*.571
                orb(g,(.106*math.cos(a),.094*math.sin(a),.107+.025*math.cos(3*a)),(.051,.049,.051),hair)
        elif cut in (1,3):
            for sign in (-1,1):
                orb(g,(sign*.107,.034,-.009),(.049,.083,.157),hair,-sign*.12)
            orb(g,(-.051,-.079,.106),(.091,.054,.043),hair,-.46)
            if cut==3: orb(g,(0,.111,.156),(.069,.067,.067),hair)
        elif cut==2:
            orb(g,(.033,-.056,.129),(.118,.063,.071),hair,.33)
        if _BATCH is None or n in (0,1):
            # Fine ink and highlights for the foreground actors.
            def stroke(points, color, width):
                obj=kit.mesh('parent.line',kit.tube(
                    [(*p,width*r,width*r) for p,r in zip(points,(.3,1,.75,.22))],
                    n=12,m=8,wide=(0,1,0)),mat(color))
                obj.parent=g
            for sign in (-1,1):
                stroke([(sign*x,y,a) for x,y,a in
                        ((.015,-.113,.048),(.037,-.119,.061),(.065,-.108,.06),(.09,-.09,.043))],hair,.006)
                stroke([(sign*x,y,a) for x,y,a in
                        ((.027,-.116,-.024),(.046,-.113,-.031),(.064,-.103,-.029),(.076,-.093,-.022))],'#a5563a',.0019)
                if n%6==1:
                    stroke([(sign*x,y,a) for x,y,a in
                            ((.029,-.12,.025),(.045,-.121,.034),(.065,-.12,.031),(.078,-.119,.02))],'*#70c6a9',.0028)
                    orb(g,(sign*.102,-.072,.013),(.006,.051,.006),'#124f42')
                if n==0:
                    stroke([(sign*x,y,a) for x,y,a in
                            ((.003,-.137,-.054),(.022,-.137,-.059),(.04,-.131,-.065),(.054,-.124,-.061))],'#3d201a',.004)
            if cut==0:
                for i in range(5):
                    a=3.45+i*.58
                    x,y,t=.106*math.cos(a),.094*math.sin(a)-.047,.107+.025*math.cos(3*a)
                    stroke([(x+dx,y,t+dz) for dx,dz in ((-.031,.009),(-.012,.025),(.011,.023),(.025,.01))],'#92502e' if n==0 else hair,.005)
            if cut in (1,3):
                for i in range(3):
                    stroke([(.03,-.12,.154-i*.009),(-.032,-.137,.145-i*.009),
                            (-.086,-.133,.116-i*.009),(-.12,-.11,.087-i*.009)],'#d36a39' if n==1 else hair,.0034)
            if n in (0,1):
                for obj in list(g.children):
                    if obj.type=='MESH' and obj.scale.x>.075 and obj.scale.y>.035 and obj.scale.x<.2:
                        kit.ink_outline(obj,.02)
        self.parts={}
        for sign in (-1,1):
            upper=orb(h,(0,0,0),(.064,.062,1),top)
            sleeve=orb(h,(0,0,0),(.056,.05,1),top)
            if _BATCH is None:
                orb(sleeve,(0,0,.72),(.91,.97,.18),trim)
                orb(sleeve,(0,0,.87),(.83,.88,.105),linen)
            wrist=orb(h,(0,0,0),(.036,.036,1),skin)
            palm=orb(h,(0,0,0),(.043,.027,1),skin)
            fingers=[orb(h,(0,0,0),(.011,.013,1),skin) for _ in range(5)]
            self.parts[sign]=(upper,sleeve,wrist,palm,fingers)
            if standing:
                self.arm(None,sign,(sign*.247,0,1.08),(sign*.24,-.11,.86),(sign*.24,-.14,.706))
            else:
                self.arm(None,sign,(sign*.232,-.026,z-.228),(sign*.109,-.234,.644),(sign*.031,-.335,.598))

    def arm(self,f,side,elbow,wrist,tip):
        upper,sleeve,arm,palm,fingers=self.parts[side]
        shoulder=V((side*.179,0,self.height))
        e,w,t=map(V,(elbow,wrist,tip))
        segment(upper,shoulder,e,f)
        segment(sleeve,e,e.lerp(w,.745),f)
        segment(arm,e.lerp(w,.60),w,f)
        segment(palm,w,w.lerp(t,.65),f)
        # Bring the thumb edge into view when the palm turns for a clap.
        across=(t-w).normalized().cross(V((side,-.52,0)))
        if across.length<.05: across=V((0,1,0))
        across.normalize()
        for i,obj in enumerate(fingers):
            off=across*(i-1.5)*.019
            segment(obj,w.lerp(t,.49 if i!=4 else .26)+off*.80,w.lerp(t,(.91,1,.97,.85,.66)[i])+off,f)


def audience(skip=(),reverse=False,empty_seats=False):
    """Return rigs by (row,signed seat). Reverse turns heads towards the rear exit."""
    global _BATCH
    crowd={}
    chair=empty('seating')
    for row in range(5):
        for s in (-1,1):
            for j in range(3):
                seat=(row,s*(j+1))
                if seat in skip: continue
                x=s*(1.05+j*.66)
                n=6*row+j+3*(s<0)
                _BATCH={}
                orb(chair,(x,row+.164,.67),(.29,.075,.424),'#931e39')
                orb(chair,(x,row-.122,.40),(.29,.254,.058),'#bd3346')
                orb(chair,(x,row,.22),(.077,.095,.23),NAVY)
                for sign in (-1,1):
                    orb(chair,(x+sign*.285,row-.08,.632),(.028,.252,.029),'#6b392a')
                if empty_seats:
                    bake_batch()
                    continue
                if seat[1]==1: bake_batch()
                turn=-s*(.14+j*.033+(.62 if reverse else 0))
                actor=parent(n,at=(x,row,0),turn=turn)
                if _BATCH is not None: bake_batch()
                crowd[seat]=actor
                for f in (1,26+n%9,60,104,144):
                    angle=math.sin(n+f*.08)
                    key(actor.head,f,rotation_euler=(.069*angle-.06,.044*math.sin(n*.7),.12*angle-s*(1.12 if reverse else .03)))
                for eye in actor.eyes:
                    t=9+(n*19)%72
                    normal=eye.scale.copy()
                    for frame,k in ((t-2,1),(t,.09),(t+2,1)):
                        key(eye,frame,scale=(normal.x,1,normal.z*k))
    return crowd


def rear(opened=False):
    """Rear wall, outward opening doors hinged at ±1.08. Returns left and right leaf."""
    from four_kitchen import box,group
    leaves=[]
    for s in (-1,1):
        box(2.54*s,6.21,1.9,2.92,.1,3.8,'#e9b879',0)
        box(2.54*s,6.15,.5,2.92,.05,1,'#184059',0)
        box(2.54*s,6.1,1,2.92,.047,.032,'#d58c43',0)
        box(1.115*s,6.16,1.25,.075,.22,2.5,'#402233')
        def leaf():
            x=-s*.54
            box(x,0,1.22,1.075,.068,2.44,'#98502b')
            box(x,-.04,1.68,.74,.03,.77,'#422a3c')
            box(x,-.06,1.68,.669,.01,.695,'#92c6de')
            box(x,-.061,.533,.81,.053,.73,'#78382b')
            box(x,-.088,1.05,.928,.065,.052,'#eba744')
        leaves.append(group('exit',leaf,(s*1.08,6.2,0),-s*1.45 if opened else 0))
    box(0,6.21,3.17,2.2,.1,1.46,'#e9b879',0)
    box(0,6.16,2.48,2.3,.19,.075,'#402233')
    return leaves
