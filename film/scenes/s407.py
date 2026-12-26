"""Between the mitts. The gutter runs left to right, down from eleven to twelve."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *
from four_chase import fridge

t=Take('407',{'cold':'ab','ask':'c','gutter':'d','warm':'ef'})
b=t.b
if t.part in ('cold','warm'):
    p,h,m=t.actors('PFM')
    kitchen()
    ice=fridge()
    ice.location=(.97,.25,0)
    ice.rotation_euler.z=pi/2
    wrap=[mitt(),mitt()]
    food=[potato(),potato()]
    if t.part=='warm':
        steam=fx.Steam(.095,.33,15,7)
elif t.part=='ask':
    p,g=t.actors('PG')
    kitchen()
    box(.43,0,1.63,.085,3.54,3.28,mint)
    box(-.67,-.23,.914,1.96,.97,.055,'#b67a46')
    tin,_=loaded()
    tin.location=(-.62,-.25,.945)
    spoon=things.spoon()
else:
    p,g,r=t.actors('PGR')
    box(0,.465,.355,12,.19,.71,cream)
    box(0,.465,2.77,12,.19,1,cream)
    box(0,1.76,1.43,12,.14,3.45,mint)
    box(0,0,-.055,12,4,.11,ivory)
    for x in (-3.35,0,3.35):
        box(x,.465,1.52,1.94,.19,1.73,cream)
    for x in (-1.68,1.68):
        for s in (-1,1):
            box(x+s*.677,.315,1.51,.091,.14,1.73,'#924532')
        box(x,.251,.724,1.55,.406,.088,'#b97850')
        box(x,.352,2.295,1.55,.241,.088,'#b97850')
    for z in (.1,.86):
        box(0,-1.69,z,10,.06,.056,wine)
    for i in range(-16,17):
        box(i*.29,-1.69,.42,.023,.024,.84,wine,.002)
    def trough():
        box(0,0,0,3.18,.19,.023,'#66859b')
        for s in (-1,1):
            box(0,s*.094,.021,3.18,.014,.045,'#9ccbd4')
    group('gutter',trough,at=(0,.072,.984)).rotation_euler.y=.102
    food=[potato() for _ in range(3)]
    steam=fx.Steam(.083,.218,11,6)
kit.clean_light()
for f in t.frames:
    n,u=b.cut(f)[-1],b.along(f)
    if n in 'ab':
        t.cut(f,V(),'PFM')
        reveal=ease(f,57,104)
        quiet=ease(f,99,141)
        part=ease(f,139,172)
        x=.026*math.sin(f*.49)*(1-quiet)*.14
        boy=V((0,-.398,.515+.046*reveal-.015*quiet))
        for i,k in enumerate((-1,1)):
            at=V((x+k*(.065+.053*reveal+.018*part),-.381,.68-.062*reveal))
            key(food[i],f,location=at,rotation_euler=(.08,k*.25,0))
            key(wrap[i],f,location=at+V((.022*k,-.042,-.067)),rotation_euler=(.23,-k*.45,.09*k))
        # Hands part slowly to expose Tiebi. The bundle stays fixed against the shirt.
        pose(h,f,(x,0,0),0,boy,{'L':((.133+.066*reveal,-.381,.595),(-1,-.38,0),(-.28,.94,.13),.79),
                                'R':((-.133-.066*reveal,-.381,.595),(1,-.38,0),(.28,.94,.13),.79)},lean=.079)
        h.face.set(f,sad=.79,down=.31,blink=.29+.13*math.cos(.052*f))
        pose(m,f,boy,-.19,(-.63,-.9,1.31),size=.124,tilt=.12*math.sin(u*pi))
        m.face.set(f,smile=quiet)
        goal=V((-.21,-.428,.62+.026*math.sin(f*.31)))
        pose(p,f,(-.716,-.215,0),1.24,boy,{'R':(goal,(1,0,0),(0,1,0),.38,1-part),
              'L':(goal+V((0,.009,.05)),(1,0,-.1),(0,0,-1),.29,1-part)},lean=.46,
              base=seated(p,motion.idle(p,f,f/24,.25),.233))
        p.face.set(f,sad=.70*(1-quiet),smile=.61*quiet)
        if n=='a': t.shot((-.59+.41*u,-3.18+.79*u,1.12),(-.25,-.17,.875-.145*u),48)
        else: t.shot((-.142+.183*u,-1.19-.27*part,.82),(.003,-.405,.647+.043*reveal),58)
    elif n=='c':
        t.cut(f,V(),'PG')
        cross=ease(f,9,38)
        hear=ease(f,23,46)
        tap=.053*abs(math.sin(.23*f))*(1-hear)
        hand=V((-.465,.036,1.17+.131*hear+tap))
        pose(g,f,(-.65,.542,0),.22,V((-.64,-.25,.947)).lerp(V((.24,0,1.51)),hear),
             {'L':(hand+V((0,-.081,0)),(0,-1,0),(-1,0,0),1)},lean=.134)
        g.face.set(f,shocked=hear*(1-ease(f,62,81)),smile=ease(f,62,81))
        key(spoon,f,location=hand,rotation_euler=(.44,-.38,-.29))
        place=V((.76-.34*cross,.19,0))
        pose(p,f,place,-1.06,(-.61,.12,1.39),lean=.59*cross,tilt=.137*math.sin(pi*u))
        p.face.set(f,sad=.49,smile=.27*ease(f,65,84))
        t.shot((-.32+.35*u,-2.61+.247*u,1.33),(-.156,.12,1.346),49)
    elif n=='d':
        t.cut(f,V(),'PGR')
        # Accelerating potato. Each one leaves the neighbour's hand before the next.
        for i,o in enumerate(food):
            a=max(0,min(1,(f-6-i*22)/53))
            x=-1.52+3.035*(.24*a+.76*a*a)
            pos=V((x,.072,1.061-.1025*x))
            key(o,f,location=pos if 6+i*22<=f<=59+i*22 else off,rotation_euler=(0,(x+1.52)/.072,0))
            if i==0: steam.at(f,.52 if 0<a<1 else 0,pos)
        tap=abs(math.sin((f-6)*pi/22)) if f<58 else .6
        pose(g,f,(-1.67,.66,0),.15,(.84,.085,1.09),
            {'L':((-1.43,.088+.14*tap,1.18+.142*tap),(.33,-1,-.18),(-1,0,.33),.52)},lean=.22)
        close=1-abs(math.sin((f-59)*pi/22)) if f>=48 else 0
        pose(p,f,(1.63,.648,0),-.27,(-.65,.08,1.13),{'R':((1.483,.059,.913+.065*close),(-.31,-.57,-1),(.1,0,1),.12+.6*close)},lean=.344)
        a=dict(r.hang)
        a['head']=Zt(.158*math.sin(.078*f))
        put(r,f,a,V(),(0,-.884,0),-.42)
        rtv02.scan(r,f,glow=.85,point=.58,spot=.49*math.sin(.1*f))
        if f<32:
            t.shot((-1.79,-2.11,1.848),(-1.28,.215,1.25),43)
        else:
            t.shot((2.61,-.94,1.536),(1.3*(u-.42),.12,1.086),39)
    else:
        t.cut(f,V(),'PFM')
        toss=ease(f,6,25)
        drop=ease(f,24,47)
        rise=ease(f,54,121)
        lift=ease(f,110,147)
        boy=V((-.335,-.104,.762+.038*rise))
        pos=V((-.316,-.183,.883)).lerp(V((-.11,-.292,.775)),toss)
        pos.z+=.049*math.sin(pi*toss)
        if f>=25:
            pos=V((-.11,-.214,.734)).lerp(V((-.158,-.346,.345)),drop)
            pos=pos.lerp(V((-.344,-.184,.892)),rise)
        key(food[0],f,location=pos,rotation_euler=(0,.43+3*drop,0),scale=(.67,)*3)
        key(food[1],f,location=(.314,-.037,.713+.052*math.sin(.15*f)))
        for i,o in enumerate(wrap):
            key(o,f,location=(.116*(-1)**i,-.329,.52),rotation_euler=(.13,.53*(-1)**i,0))
        pose(h,f,(0,0,0),-.05,V((-.15,-1,.437)).lerp(boy+V((-.28,-.04,.162)),lift),
             {'R':((-.37,-.168,.804),(-.1,-.5,1),(.6,.12,1),.21),
              'L':((.29,-.23,.61),(0,-.8,-.4),(-1,0,0),.41)},tilt=-.123*lift)
        h.face.set(f,happy=.87*rise,sad=.87*(1-rise),swell=.19*rise,slosh=.135*math.sin(f*.066))
        pose(m,f,boy,.87,(.021,-.085,1.11),{
             'L':(pos+V((.021,-.035,.007)),(.15,-.74,.22),(0,.2,1),.42,1-drop+rise),
             'R':(pos+V((-.027,-.035,.006)),(.15,-.71,.19),(0,.2,1),.42,1-drop+rise)},size=.131)
        near=ease(f,20,48)-ease(f,107,132)
        # Pass the same potato back up.
        at=V((-.69,-.38,0))
        pose(p,f,at,1.27,pos,{'R':(pos+V((.039,-.026,-.068)),(1,0,0),(0,0,1),.43,near)},
             base=seated(p,motion.idle(p,f,f/24,.24),.146+.146*rise))
        steam.at(f,.61,pos+V((0,0,.039)))
        if n=='e':
            t.shot((-.96+.42*u,-2.796+.26*u,1.29),(-.291,-.01,.817-.19*math.sin(pi*u)),51)
        else:
            t.shot((-.838+.435*u,-1.55+.18*u,1.10),(-.16,-.11,1.009),51)
t.finish()
