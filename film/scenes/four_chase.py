"""Winter interiors for Part Four. Props face -Y, placement is at floor level."""
import math
import kit
from mathutils import Vector as V  # noqa: F401 - re-exported for the chase scenes
from sets.home import group, tone
from sets.vehicles import letters


def paint(c):
    return tone('four.chase.' + c, c)


def cube(pos, size, colour, ink=.004):
    return kit.box('chase', *((a - b/2, a + b/2) for a,b in zip(pos,size)), paint(colour), ink)


def dot(pos, size, colour, ink=.002):
    o = kit.mesh('chase', kit.ball(pos,size),paint(colour))
    if ink:
        kit.ink_outline(o,ink)
    return o


def line(path, radius, colour):
    return kit.mesh('chase', kit.tube([(*v,radius,radius) for v in path],n=max(6,4*len(path)),m=10),paint(colour))


def fridge():
    """Open white refrigerator on casters. Rear grille at y=.423, front y=-.385."""
    def build():
        for x in (-.32,.32):
            for y in (-.315,.315):
                dot((x,y,.054),(.032,.054,.054),'#252637')
        cube((0,.35,1.005),(.81,.07,1.85),'#f8f6e8')
        for s in (-1,1):
            cube((s*.378,0,1.005),(.054,.77,1.85),'#f5f4ed')
        for z in (.12,.468,1.405,1.894):
            cube((0,0,z),(.706,.758,.07),'#f8f9ea')
        for z in (.8,1.08,1.63):
            cube((0,-.01,z),(.70,.65,.022),'#a6d6de')
        for x in (-.291,.291):
            cube((x,.397,1.013),(.021,.017,1.6),'#292337')
        for i in range(14):
            z=.27+.11*i
            cube((0,.412,z),(.63,.021,.022),'#362c32',.002)
        for z in (.53,.835,1.112):
            for i,c in enumerate(('#d73537','#f5d774','#91c47d','#72bfc7')):
                x=-.25+.153*i
                cube((x,.104,z+.092),(.117,.18,.18),c)
                cube((x,.012,z+.09),(.101,.008,.075),'#fff3cb',0)
    return group('chase.fridge',build)


def drawer():
    """Carrots seen through the open front of a wire crisper. Height .274."""
    def build():
        cube((0,0,.014),(.705,.57,.028),'#b2d8e3')
        for x in (-.343,.343):
            cube((x,0,.125),(.019,.57,.25),'#b2d8e3')
        for y in (-.276,.276):
            for z in (.042,.225,.261):
                cube((0,y,z),(.704,.02,.026),'#e2f6ef')
            for i in range(-4,5):
                cube((.071*i,y,.13),(.008,.014,.19),'#b2d8e3',0)
        for i in range(5):
            z,y=.083+.108*(i%2),-.19+.087*i
            kit.mesh('carrot',kit.tube([(-.269,y,z,.009,.009),(.049,y-.023,z,.046,.046),(.151,y,z,.058,.058),(.202,y,z,.019,.019)],n=24,m=18,wide=(0,1,0)),paint('#ff7317'))
            for j in (-1,1):
                line([(.184,y,z),(.213,y,z+.03),(.283,y+j*.04,z+.052)],.017,'#67ac3b')
    return group('chase.drawer',build)


def pedal(number=12):
    """Sign centre z=1.38. Spin about Z to show green. Lower yellow pedal by .06."""
    def plate():
        for side,colour in ((-1,'#faf7ed'),(1,'#37bc4a')):
            cube((0,.017*side,0),(.41,.034,.36),colour,.007)
            txt=letters('number',str(number),.278 if number>9 else .17,'*#21212c',depth=.004,slant=0)
            txt.location=(0,.038*side,0)
            txt.rotation_euler.z=math.pi if side>0 else 0
    sign=group('chase.number',plate,(0,-.221,1.38))
    def shoe():
        cube((0,0,0),(.375,.32,.045),'#ffc424',.006)
        for i in (-1,0,1):
            cube((0,.063*i,.023),(.315,.013,.003),'#c28021',0)
    foot=group('chase.pedal',shoe,(0,-.23,.0925))
    return sign,foot


def cuckoo():
    """Mechanical clock. The two movable parts are children of the case."""
    def body():
        cube((0,-.045,.074),(.45,.09,.584),'#ae5633',.007)
        for side in (-1,1):
            roof = group("roof",lambda:cube((0,0,0),(.338,.176,.042),'#623132'),(side*.14,-.066,.402))
            roof.rotation_euler.y=side*.57
            cube((side*.197,-.106,.037),(.027,.033,.432),'#743b26')
        cube((0,-.102,.242),(.164,.019,.142),'#301d2d')
        dot((0,-.111,-.002),(.16,.024,.16),'#fadd9c')
        for i in range(12):
            a=math.tau*i/12
            dot((.126*math.cos(a),-.13,.126*math.sin(a)),(.008,.009,.008),'#432628',0)
        for x,z in ((.04,.081),(-.088,.044)):
            line([(0,-.139,0),(x/2,-.141,z/2),(x,-.14,z)],.007,'#372735')
        line([(0,-.04,-.2),(0,-.04,-.3),(0,-.04,-.39)],.008,'#634629')
        dot((0,-.04,-.4),(.05,.022,.063),'#e3ae33')
    def sparrow():
        dot((0,0,0),(.052,.073,.052),'#cd2639')
        dot((0,-.051,.028),(.042,.037,.041),'#ef4535')
        dot((0,-.10,.023),(.024,.043,.012),'#ffc934')
        for side in (-1,1):
            dot((side*.033,-.074,.039),(.007,.008,.009),'#211729')
            dot((side*.046,.017,.007),(.015,.048,.03),'#8f213b')
    base=group('chase.clock',body)
    bird=group('chase.bird',sparrow,(0,.04,.24),parent=base)
    hatch=group('chase.hatch',lambda:cube((-.082,0,0),(.164,.014,.142),'#d98d49'),(.082,-.135,.24),parent=base)
    # Tie the spring length to the bird in clock space, including on recoil.
    coil=line([(.028*math.cos(i*math.tau/12),-.24*i/72,.028*math.sin(i*math.tau/12))
               for i in range(73)],.005,'#e6b958')
    coil.parent=base
    coil.location=(0,-.11,.24)
    driver=coil.driver_add('scale',1).driver
    v=driver.variables.new()
    v.name='bird_y'
    v.type='SINGLE_PROP'
    v.targets[0].id=bird
    v.targets[0].data_path='location[1]'
    driver.expression='max(0.001,(-bird_y-0.15)/0.24)'
    return base,bird,hatch


def tiled_floor(x,y,w,d):
    cube((x,y,-.066),(w,d,.122),'#a1a1ab',0)
    for i in range(-int(w/1.5),int(w/1.5)+1):
        for j in range(-int(d/1.5),int(d/1.5)+1):
            cube((x+.75*i,y+.75*j,-.015),(.741,.741,.03),('#f6ede4','#d4e0e2')[(i+j)%2],0)


def panel(x,y,left=False):
    """Door at (x,y) rotates about right hinge unless left. Grip centred 1.17m in from hinge."""
    s=1 if left else -1
    def planks():
        cube((s*.66,0,1.21),(1.32,.08,2.4),'#aa5c38',.008)
        for z,h in ((.56,.74),(1.72,1.01)):
            cube((s*.66,-.045,z),(1.036,.025,h),'#d78b54')
            cube((s*.66,-.061,z),(.91,.018,h-.124),'#a35431')
        for d in (-1,1):
            cube((s*1.169,d*.055,1.13),(.092,.027,.221),'#754432')
            dot((s*1.169,d*.125,1.16),(.055,.058,.055),'#f4af3b')
    return group('chase.door',planks,(x,y,0))


def gallery(start,count,y=2,rail=-1.52):
    """One repeating 4 m span per door. First opening x=start+.6…start+1.92."""
    w=4*count
    cube((start+w/2,y-1.6,-.105),(w+.1,5.25,.21),'#fffbef')
    cube((start+w/2,y-.10,2.93),(w,.45,.12),'#d6a168')
    for i in range(count):
        x=start+4*i
        cube((x+.3,y+.1,1.68),(.6,.2,3.36),'#ffd9a3',0)
        cube((x+2.96,y+.1,1.68),(2.08,.2,3.36),'#ffd9a3',0)
        cube((x+1.26,y+.1,2.89),(1.32,.2,.94),'#ffd9a3',0)
        cube((x+1.26,y+.2,-.01),(1.37,.5,.08),'#bd916d')
        cube((x+1.26,y+1.9,1.42),(3.8,.1,3.1),'#98d7bc',0)
        cube((x+1.26,y+1,-.03),(3.8,2,.06),'#ece0cf',0)
        for j in (.54,1.98):
            cube((x+j,y-.036,1.225),(.125,.107,2.45),'#f6b579')
        cube((x+1.26,y-.065,2.473),(1.74,.146,.11),'#fff3ce')
        cube((x+3.09,y-.03,1.53),(1.16,.06,1.54),'#923f32')
        for dx in (-.258,.258):
            for dz in (-.353,.353):
                cube((x+3.09+dx,y-.067,1.53+dz),(.45,.02,.628),'#97c6d6')
                cube((x+3.09+dx,y-.087,1.53+dz+.157),(.438,.01,.309),'#c4dfef',0)
        cube((x+3.09,y-.132,.754),(1.32,.319,.092),'#fff3ce')
        cube((x+3.12,y-.172,.82),(1.32,.26,.055),'#f7f8ff')
        if rail is not None:
            for j in range(10):
                cube((x+j*.4,rail,.47),(.026,.028,.94),'#962d32',.002)
                dot((x+j*.4,rail,.71),(.043,.043,.046),'#9d4240',0)
    if rail is not None:
        for z in (.1,.93):
            cube((start+w/2,rail,z),(w,.07,.07),'#962d32')
        cube((start+w/2,rail,.99),(w,.061,.053),'#fff5ee',0)


def start_scene(half):
    s=kit.stage(bg='#ffe4b2')
    if half:
        s.render.resolution_x,s.render.resolution_y=1280,720
    kit.sun((.16,.82,-.63),3)
    return kit.camera((0,-4,1.2),(0,0,1.2),42)


def finish(b,cast,frames,cam,out,want,*objects):
    import motion
    from heroes import primm
    from scene import jumps,render
    for h in cast.values():
        for k in range(39,b.stop,93):
            motion.blink(h.face,k+list(cast.values()).index(h)*7)
    if 'P' not in cast:
        pass
    elif want and '-' not in want[0]:
        for f in frames:
            primm.coat(cast['P'],f,f)
    else:
        for a,end in zip(b.C.values(),list(b.C.values())[1:]):
            if a<=frames[-1] and end>frames[0]:
                primm.coat(cast['P'],max(a,frames[0]),min(end-1,frames[-1]))
    b.speak(cast)
    jumps(cam,cam.data,*(h.rig for h in cast.values()),*objects)
    render(out,b.stop,b.sounds,want)


def stride(hero,a,b,first,last,sprint=False):
    """Cover the specified distance in the time the action allows."""
    from two_common import Stroll,WALK,RUN
    walk=Stroll(hero,a,b,first,1,RUN if sprint else WALK,t0=.3 if sprint else 1)
    walk.speed*=(walk.b-walk.a)/(last-first)
    walk.b=last
    return walk
