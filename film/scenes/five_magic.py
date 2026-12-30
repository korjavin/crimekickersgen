"""Encore props. The hat's brim is at z=0 with crown above. The envelope faces -Y.
The trunk includes its wheels at ground level. The lid pivots at the rear edge.
"""
from math import sin, cos, pi
from importlib.util import module_from_spec, spec_from_file_location
from mathutils import Matrix
from heroes import boss
import kit
from four_kitchen import box, egg, group, mat

GOLD = '#f9ba3b'
BLACK = '#211b32'


def magician(street=False, worn=False):
    # Private wardrobe palette on the tall adult rig, never alter the source hero.
    spec = spec_from_file_location('illusionist_rig',boss.__file__)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    m.SUIT, m.SUIT_D, m.ORANGE, m.ORANGE_D, m.HAIR, m.HAIR_D, m.BROW = map(kit.hexc, (
        '#272333' if street else '#6524ac', '#181426' if street else '#321550',
        '#462836' if street else '#ffba3c', '#9c4a26', '#b83416', '#5a1715','#561512'))
    m.SHINE, m.SKIN, m.SKIN_D = map(kit.hexc, ('#f97925','#e9906c','#aa503f'))
    if not street:
        def gloves(h, add, grid):
            m.SKIN, m.SKIN_D = m.WHITE, m.WHITE_D
            boss_hands(h,add,grid)
        boss_hands=m._hands
        m._hands=gloves
    h=m.build()
    h.rig.name='Illusionist'
    # Keep his copper widow's peak and pointed beard visible even under the brim.
    for title, path, color in (
        ('forelock', [(26,969,49,14,9),(12,961,54,19,12),
                      (-5,950,60,15,11),(-14,945,70,7,6),(-12,946,78,.6,.6)], '#b83416'),
        ('goatee', [(0,934,163,9,6),(0,929,171,15,8),
                    (0,928,183,12,10),(0,922,196,7,6),(0,909,206,.7,.7)], '#7e2213')):
        lock=kit.mesh(title,kit.tube(m.path(path),wide=(0,1,0) if title=='forelock' else (1,0,0)),mat(color))
        h.skin(lock,['head'])
        kit.ink_outline(lock,.002)
    for s in (-1,1):
        hair=kit.tube([(s*m.X(x),m.Y(y),m.Z(z),m.X(w),m.X(w)) for x,y,z,w in (
            (1,927,122,1),(7,928,121,5.1),(16,935,119,5.8),(26,947,116,5.2),
            (35,952,113,3),(43,947,107,1.8),(45,943,102,.3))],wide=(0,0,1))
        h.skin(kit.mesh('waxed whisker',hair,mat('#621613')),['head'])
        if not street:
            h.skin(egg((s*.039,-.106,1.548),(.048,.025,.032),'#f74942',0),['chest'])
        if not worn:
            quiff=kit.tube([(s*x,y,z,a,b) for x,y,z,a,b in (
                (.009,-.062,1.888,.015,.013),(.023,-.046,1.932,.04,.034),
                (.027,.016,1.967,.046,.039),(.04,.081,1.965,.031,.023),
                (.043,.136,1.986,.001,.001))])
            o=kit.mesh('swept hair',quiff,mat('#c23d17'))
            h.skin(o,['head'])
            kit.ink_outline(o,.002)
    h.skin(egg((0,-.116,1.546),(.023,.021,.022),GOLD,0),['chest'])
    if worn:
        o=h.hat=hat()
        b=h.rig.data.bones['head']
        o.parent,o.parent_type,o.parent_bone=h.rig,'BONE','head'
        o.matrix_basis=(b.matrix_local @ Matrix.Translation((0,b.length,0))).inverted() @ Matrix.Translation((0,0,1.913))
    return h


def turned(name, profile, tint):
    geo=kit.rings([[(r*cos(i*pi/32),r*sin(i*pi/32),z) for i in range(64)] for r,z in profile])
    return kit.mesh(name,(geo[0],geo[1][:-2]),mat(tint))


def hat(lined=True):
    def make():
        turned('brim',[(.1,-.005),(.161,-.005),(.163,.002),(.16,.008),(.1,.008),(.1,-.005)],BLACK)
        turned('crown',[(.1,0),(.106,0),(.112,.225),(.108,.23),(0,.23),(0,.223),(.104,.223),(.1,0)],'#282337')
        turned('ribbon',[(.106,.013),(.108,.013),(.109,.05),(.106,.05)],GOLD)
        turned('welt',[(.106,.055),(.108,.055),(.108,.06),(.106,.06)],'#cd6438')
        if lined:
            egg((0,0,.143),(.104,.104,.005),BLACK,0)
    return group('silk hat',make)


def envelope():
    def make():
        box(0,0,0,.16,.008,.10,'#ed2327',.001)
        egg((0,-.005,0),(.021,.002,.021),'*#ffdf40',0)
        for i in range(11):
            a=i*2*pi/11
            egg((.033*cos(a),-.005,.033*sin(a)),(.003,.002,.003),'*#ffdf40',0)
    return group('school fund',make)


def chest(opened=False):
    def make():
        box(0,0,.20,.87,.56,.05,'#513143')
        for s in (-1,1):
            box(s*.384,0,.48,.032,.48,.48,'#2564a3')
            box(0,s*.224,.48,.74,.032,.48,'#2764a5')
            for k in (-1,1):
                egg((s*.33,k*.19,.093),(.093,.033,.093),BLACK)
                box(s*.334,k*.243,.48,.035,.017,.48,GOLD,.001)
        box(0,0,.247,.8,.48,.045,'#1c3559')
        box(0,-.25,.641,.118,.023,.13,GOLD,.002)
        egg((0,-.264,.645),(.018,.006,.02),BLACK,0)
        def lid():
            box(0,-.24,.037,.82,.50,.074,'#4279bf')
            box(0,-.49,.018,.82,.016,.027,GOLD,.001)
        top=group('chest lid',lid,(0,.24,.723))
        top.rotation_euler.x=-1.73 if opened else 0
    return group('blue chest',make)


def pinch(point, way, curl=.62, weight=1):
    """Take a thin prop by its upper edge, palm down."""
    return point, way, (0,0,-1), curl, weight


def hanging_key():
    """Pivot at the top of the bow, held between thumb and forefinger."""
    def make():
        egg((0,0,-.034),(.036,.009,.036),GOLD,.001)
        egg((0,-.009,-.034),(.016,.004,.016),BLACK,0)
        box(0,0,-.107,.014,.014,.095,GOLD,.001)
        box(.016,0,-.146,.035,.014,.014,GOLD,.001)
    return group('hanging key',make)
