"""Winter in Budapest. The quay runs along X. Water starts three metres behind the pedal."""
import math
from math import pi
import kit, things
from sets import harbour as h
from sets.home import group
from sets.vehicles import letters
from scene import key

def flat(col):
    return kit.flat('quay'+col,kit.hexc(col),True)

def block(name,at,size,mat,ink=0):
    return kit.box(name,*[(a-d*.5,a+d*.5) for a,d in zip(at,size)],mat,ink)

def potato():
    def bake():
        skin=things.T('baked','#eeac53','#a45222')
        body=kit.mesh('skin',kit.ball((0,0,0),(.106,.076,.079)),skin)
        kit.ink_outline(body,.002)
        for i in range(7):
            t=i*2.4
            z=(i-3)*.019
            r=math.sqrt(1-(z/.079)**2)
            kit.mesh('eye',kit.ball((.105*r*math.cos(t),.075*r*math.sin(t),z),(.009,.007,.006)),flat('#914720'))
    return things.make('potato',bake,False)

def tray():
    def build():
        steel=things.T('tray','#465473','#22283e')
        rim=things.T('rim','#ddecf4','#8591aa')
        block('base',(0,0,.006),(.72,.42,.012),steel,.003)
        for i in (-1,1):
            for x,y,a,b in [(0,i*.203,.72,.012),(i*.354,0,.012,.4)]:
                block('edge',(x,y,.025),(a,b,.04),steel,.002)
                block('lip',(x,y,.046),(a+.004,b+.004,.007),rim)
    return things.make('tray',build,False)

class sign:
    def __init__(self,x=2,y=0,label='BUDAPEST',scale=1):
        rail=things.T('pedal post','#9a3e34','#542236')
        steel=things.T('pedal steel','#495165','#282133')
        gold=things.T('pedal yellow','#ffcc30','#d37b13')
        def board():
            block('frame',(0,0,0),(2.8,.115,.88),steel,.012)
            for i,c in [(-1,'#fffae9'),(1,'#43df79')]:
                block('face',(0,i*.06,0),(2.72,.016,.79),flat(c))
                text=letters('number',str(label),min(2.42,.42*len(str(label))),'*#201c2b',.006,slant=0)
                text.location=(0,i*.074,0)
                text.rotation_euler.x=pi if i>0 else 0
                for a in (-1,1):
                    for b in (-1,1):
                        kit.mesh('stud',kit.ball((a*1.29,i*.073,b*.33),(.022,.012,.022)),steel)
        def pedal():
            block('pedal',(0,0,-.024),(.89,.64,.045),gold,.004)
            for i in range(-2,3):
                block('tread',(0,i*.105,.002),(.64,.013,.005),steel)
        def assemble():
            for i in (-1,1):
                block('post',(i*1.47,.62,.85),(.115,.12,1.7),rail,.007)
                block('foot',(i*1.47,.62,.065),(.31,.5,.13),steel,.007)
            block('cross',(0,.62,.21),(2.94,.09,.08),rail,.005)
            self.panel=group('flipper',board,(0,.62,1.55))
            self.pad=group('pedal',pedal,(0,0,.1))
        self.root=group('search',assemble,(x,y,0))
        self.root.scale=(scale,)*3

    def at(self,f,flip=0,press=0):
        key(self.panel,f,rotation_euler=(pi*flip,0,0))
        key(self.pad,f,location=(0,0,.1-.08*press))

def quay():
    sky=h.heaven('sunrise')
    sky.rotation_euler.z=math.radians(198)
    water=h.sea_paint('sunrise',h.heading(195),True)
    sea=h.grid('danube',h.stretch(-45,45,2,1100),h.stretch(-10,90,2,1100),lambda x,y:-.54,water,
               off=lambda x,y:max(y-3,abs(x)-32))
    sea.visible_shadow=False
    h.lamp_sun((-.5,.48,-.68),(1,0,0))
    snow=things.T('quay snow','#fff6eb','#ccc9e3')
    stone=things.T('quay stone','#99869a','#524767')
    iron=things.T('bridge','#43556a','#202339')
    block('granite',(0,-8,-.81),(64,22,1.5),stone)
    block('snow',(0,-8,-.03),(64,22,.06),snow)
    for i in range(-25,25):
        block('kerb',(i,2.88,-.11),(.992,.24,.22),stone,.004)
    for i in range(7):
        block('step',(0,3.2+i*.35,-.3-i*.09),(7,.37,.45),snow,.004)
    for x in (-9,-5,6,11):
        block('lamp',(x,2.45,1.97),(.09,.09,3.94),iron,.01)
        block('plinth',(x,2.45,.31),(.28,.28,.62),iron,.008)
        block('glass',(x,2.45,4.14),(.31,.31,.51),flat('#ffe697'),.018)
        block('cap',(x,2.45,4.43),(.49,.49,.09),iron)
        block('snow',(x,2.45,4.51),(.46,.46,.08),snow)
    # Distant embankment, alternating roofs, lighted windows and spires.
    for i in range(-24,25):
        x=i*6
        top=5+(i*17%7)*.8
        paint=flat(('#bc8491','#b18897','#d99c87','#99829b')[i%4])
        block('facade',(x,74,top/2-1),(6,5,top+2),paint)
        block('cornice',(x,74,top+.1),(6.1,5.1,.2),snow)
        for j in range(3):
            block('windows',(x,71.4,top-1.1-1.55*j),(4.9,.13,.55),flat('#ffd698' if (i+j)%3==0 else '#66597a'))
        if i%5==1:
            kit.slab('spire',[(x-1.4,top),(x,top+6),(x+1.4,top)],(72,74),iron,0)
    # Chain bridge with paired stone towers and hanging links.
    for a in (-15,14):
        for dx in (-1,1):
            block('tower',(a+dx*1.9,32,4),(1.6,3,10),stone,.022)
            block('crown',(a+dx*1.9,32,9),(1.88,3.3,.38),snow)
        block('lintel',(a,32,7.8),(5.5,3,1.6),stone,.022)
        block('cap',(a,32,8.65),(5.8,3.2,.23),snow)
    block('deck',(0,32,2),(110,3,.44),iron)
    block('rail',(0,32,2.29),(110,3,.1),snow)
    for x0 in (-44,-15,14):
        pts=[]
        for i in range(31):
            x=x0+i*29/30
            z=3.1+5.7*(1-i/15)**2
            pts.append((x,30.35,z,.095,.095))
            block('link',(x,30.35,(2+z)/2),(.054,.065,z-2),iron)
        kit.mesh('chain',kit.tube(pts,48,8,(0,1,0)),iron)
    return sky
