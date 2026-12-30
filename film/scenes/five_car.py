"""Dark green getaway sedan with orange dice. Front -Y, body 1.76 x 4 m.
getaway() includes a driver. For animation use getaway(driver=False), driver(), drive().
"""
import math
import kit
import motion
from heroes import children
from four_kitchen import box, egg, group, pose
from s07_people import seated, moods
from sets.street import wheel
from sets.vehicles import ringed

GREEN, PALE, DARK = '#14574c', '#43a181', '#1d2131'


def driver():
    dimensions = dict(children.ADULT, head=(1.6,1.04), sleeve=.067)
    dimensions['trunk'] = [(z,x*1.23,y*1.17) for z,x,y in dimensions['trunk']]
    h = children._figure('driver',dimensions,'#c87a47','#39211b','#282535','#bd5b28','#23222e','bald','coat',adult=True)
    mouth = h.face.parts['mouth']
    for name,w,d in [('a',.038,.017),('e',.043,.010),('o',.019,.021)]:
        k = mouth.shape_key_add(name=name)
        k.value = 0
        m = (len(mouth.data.vertices)-1)//7
        pts = kit.oval(0,1.532,w,d,m)
        k.data.foreach_set("co",[v for p in h.face._lay(pts,1) for v in p])
    moods(h.face,1)
    for c,r,col in [((0,.015,1.713),(.133,.14,.118),'#db531a'),
                    ((0,.0,1.685),(.143,.15,.058),'#ff8523'),
                    ((0,.022,1.825),(.038,.039,.037),'#ffc550')]:
        h.skin(egg(c,r,col,0),['head'])
    return h


def drive(h,f,aim=(0,-3,1.25),laugh=0):
    base = seated(h, motion.idle(h,f,f/24), .53)
    base[1].z += .019*math.sin(f*.56)*laugh
    h.face.set(f,laugh=laugh)
    return pose(h,f,(.422,-.10,0),0,aim,
                {k:((.422+s*.157,-.546,1.014),(0,-1,-.28),(-s,0,0),.7)
                 for s,k in ((1,'L'),(-1,'R'))},base=base)


_make_driver=driver


def waiting_car(driver=True):
    car=getaway(driver, passenger_open=True)
    car.location=(.18,11.3,0)
    car.rotation_euler.z=.75
    return car


def getaway(driver=True, passenger_open=False):
    def shell():
        for side in (-1,1):
            for y in (-1.24,1.23):
                wheel('sedan',.319,.193,(side*.784,y,.319),None)
            opened = passenger_open and side == -1
            if opened:
                # The passenger door swings out from the front pillar.
                for a,b in [(-1.915,-.844),(.235,1.915)]:
                    box(-.851,(a+b)/2,.702,.058,b-a,.33,GREEN,.009)
                    box(-.885,(a+b)/2,.738,.015,b-a,.03,PALE,.003)
                def door():
                    box(0,.54,.702,.058,1.08,.33,GREEN,.009)
                    box(-.034,.54,.738,.015,1.07,.03,PALE,.003)
                    box(-.04,.90,.802,.018,.161,.025,'#e0d7b6',.004)
                    box(-.117,.149,.94,.198,.155,.106,GREEN,.009)
                    box(0,.54,1.459,.056,1.08,.048,GREEN,.005)
                    for y in (.022,1.058):
                        box(0,y,1.154,.056,.044,.592,GREEN,.005)
                group('passenger door',door,(-.851,-.844,0),1.16)
                box(-.422,-.168,.529,.57,.53,.116,'#523c3e',.015)
            else:
                box(.851*side,0,.702,.058,3.83,.33,GREEN,.009)
                box(.885*side,0,.738,.015,3.72,.03,PALE,.003)
            box(.85*side,.235,1.18,.076,.087,.688,GREEN,.006)
            for y in (-.844,1.07):
                box(.816*side,y,1.184,.086,.092,.66,GREEN,.005)
            for y in ((.89,) if opened else (.05,.89)):
                box(.891*side,y,.802,.018,.161,.025,'#e0d7b6',.004)
            if not opened: box(.968*side,-.695,.94,.198,.155,.106,GREEN,.009)
            egg((.648*side,-1.969,.687),(.17,.032,.102),'*#fff4ba',.008)
            box(.647*side,1.963,.67,.318,.074,.112,'#bd3621')
            box(.422*side,.125,.88,.57,.137,.74,'#523c3e',.02)
            box(.422*side,.14,1.244,.263,.102,.215,'#46303c',.015)
        box(0,0,.453,1.49,3.8,.285,DARK,.01)
        box(0,-1.362,.701,1.682,1.212,.369,GREEN,.012)
        box(0,1.50,.701,1.682,.91,.369,GREEN,.012)
        box(0,-1.977,.671,.829,.047,.219,DARK)
        for i in range(-6,7):
            box(i*.062,-2.004,.671,.023,.013,.183,'#d7c6a9',.002)
        box(0,-1.97,.45,1.76,.110,.106,'#b4c6c7')
        box(0,-.725,.834,1.621,.184,.174,DARK)
        box(0,.122,1.538,1.78,2.1,.105,GREEN,.011)
        box(0,.12,1.599,1.745,2.04,.024,'#dce7ed',.006)
        box(0,-.741,1.42,.253,.057,.078,DARK,.008)
        for s in (-1,1):
            x=.039*s
            z=1.232+.029*s
            box(x,-.741,1.32,.004,.004,.179,DARK,0)
            box(x,-.741,z,.066,.066,.066,'#ff8523',.003)
            for i,j in [(-1,-1),(1,1),(0,0)]+([(-1,1),(1,-1)] if s==1 else []):
                egg((x+.017*i,-.775,z+.017*j),(.006,.002,.006),'*#fff9e2',0)
        def steering():
            kit.mesh('wheel rim',ringed(.17,.019),kit.toon('rim',kit.hexc(DARK)))
            box(0,0,0,.341,.036,.03,DARK,.003)
            egg((0,0,-.196),(.029,.029,.234),DARK,0)
        hub=group('steering',steering,(.422,-.51,1.00))
        hub.rotation_euler.x=-1.09
        if driver:
            h=_make_driver()
            drive(h,1)
    return group('getaway',shell)
