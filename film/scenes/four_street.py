"""Small props and poses shared across the street, quay and hall in Part Four."""
from math import sin, cos, pi
import kit, things
from heroes import rtv02
from mathutils import Vector as V, Quaternion
from sets.vehicles import letters
from sets.home import group, inked
from scene import key, ease
from two_common import X, Yt, Zt
from s304_merge import metal

def flat(c):
    return kit.flat('four.' + c, kit.hexc(c), True)


def coat(c, shade=None):
    return things.T('four.' + c,c,shade)


def slab(name, x, y, z, c, ink=.007):
    return kit.box(name, x, y, z, coat(c) if isinstance(c,str) else c, ink)


def ell(name, centre, radii, c, ink=.004):
    geo=kit.ball(centre,radii)
    mat=coat(c) if isinstance(c,str) else c
    return inked(name,geo,mat,ink) if ink else kit.mesh(name,geo,mat)


def folded():
    """The green face stays visible even when the board is packed for transport."""
    def pieces():
        slab('folded sign',(-.42,.42),(-.11,.11),(0,.80),'#344458')
        slab('green face',(-.4,.4),(-.127,-.11),(.025,.775),'#22bf51')
        slab('back',(-.4,.4),(.11,.127),(.025,.775),'#22bf51')
        for side in (-1,1):
            for x in (-.355,.355):
                for z in (.09,.71):
                    ell('rivets',(x,side*.13,z),(.019,.011,.019),'#edce89',.002)
            o=letters('city','BUDAPEST',.71,'*#172f35',.01,slant=0)
            o.location=(0,.137*side,.415)
            o.rotation_euler.z=pi if side>0 else 0
            slab('handle',(.155*side-.015,.155*side+.015),(-.025,.025),(.8,.975),'#525974')
        slab('handle',(-.17,.17),(-.025,.025),(.95,.99),'#525974')
        for z in (.18,.65):
            slab('joint',(-.437,.437),(-.137,.137),(z,z+.024),'#3c4754')
    return group('green suitcase',pieces)


def carry(h,f,a,r,centre,amount=1):
    return metal(h, f, a, r, 'R', V(centre)+V((0,0,.987)),
                 (-.14, -.02, -1), (0,1,0), .28*amount-.13, amount)


def column(h, offsets):
    """Linked instances of one walking robot. Key their extra offsets per frame."""
    import bpy
    collection=bpy.data.collections.new('street.march')
    for o in (h.rig,*h.rig.children_recursive):
        collection.objects.link(o)
    copies=[]
    for dx,dy in offsets:
        item=bpy.data.objects.new('street.march',None)
        bpy.context.collection.objects.link(item)
        item.instance_type='COLLECTION'
        item.instance_collection=collection
        copies.append((item,dx,dy))
    return copies


def dog():
    """Ginger dachshund. Local +X is forward. Leg keys include the raised button paw."""
    body,shadow='#dc7029','#a3411c'
    leg,ears,eyes={},{},{}
    def build():
        nonlocal tail, head
        ell('ginger',(0,0,.196),(.275,.091,.099),body,.005)
        ell('hips',(-.169,0,.195),(.115,.099,.108),body)
        ell('bib',(.183,0,.203),(.108,.105,.132),'#f69d43')
        ell('neck',(.191,0,.276),(.088,.09,.133),body)
        ell('collar',(.204,0,.296),(.101,.107,.041),'#c72329')
        ell('disc',(.289,-.051,.25),(.016,.03,.033),'#ffdf57',.002)
        for i in (-1,1):
            for j in (-1,1):
                def limb():
                    ell('leg',(0,0,-.076),(.037,.037,.094),body,.003)
                    ell('paw',(.023,0,-.156),(.064,.046,.032),'#ffb35b',.003)
                    for dy in (-.014,.014):
                        ell('toe',(.078,dy,-.161),(.012,.002,.013),'#772c19',0)
                leg[i,j]=group('leg',limb,(i*.175,j*.066,.188))
        def muzzle():
            ell('skull',(0,0,.03),(.122,.108,.122),body)
            ell('bridge',(.122,0,.014),(.12,.068,.054),'#ffad52')
            ell('nose',(.218,0,.045),(.046,.054,.041),'#291a22',.003)
            ell('glint',(.237,-.028,.069),(.011,.013,.008),'#fff2dc',0)
            ell('smile',(.132,0,-.019),(.082,.058,.022),'#401b20',.002)
            ell('tongue',(.162,0,-.043),(.022,.032,.036),'#fd7980',.002)
            for i in (-1,1):
                def eye():
                    ell('eye',(0,0,0),(.036,.024,.044),'#fff7ec',.002)
                    ell('pupil',(.012,.016*i,0),(.021,.017,.032),'#241624',.001)
                    ell('glint',(.019,.03*i,.015),(.008,.006,.008),flat('#fff7fb'),0)
                eyes[i]=group('eye',eye,(.071,.075*i,.077))
                def ear():
                    ell('flap',(-.021,0,-.084),(.065,.033,.119),shadow,.003)
                ears[i]=group('flop',ear,(-.057,i*.092,.079))
                ell('brow',(.065,.064*i,.129),(.034,.012,.009),shadow,.001)
        head=group('head',muzzle,(.216,0,.363))
        def curl():
            inked('tail',kit.tube([(0,0,0,.022,.022),(-.086,0,.031,.018,.018),
                (-.16,0,.108,.012,.012),(-.188,0,.16,.006,.006)],15,9,(0,1,0)),coat(body),.0025)
        tail=group('tail',curl,(-.23,0,.222))
    tail=head=None
    root=group('dachshund',build)
    def animate(f,pos,yaw=0,stride=0,tilt=0,turn=0,press=0,lift=0,roll=0):
        phase=f*.64
        bounce=.021*stride*abs(sin(phase))
        key(root,f,location=V(pos)+V((0,0,bounce)),rotation_euler=(0,roll,yaw))
        key(head,f,rotation_euler=(.06*sin(.2*f),tilt+.03*sin(.21*f),turn))
        key(tail,f,rotation_euler=(0,.13*sin(f*.51),.77*sin(f*.43)))
        for (i,j),foot in leg.items():
            step=i*j*sin(phase)*stride
            paw=i==1 and j==1
            key(foot,f,rotation_euler=(0,-.72*step+(.36*lift if paw else 0),0),
                location=(i*.175+(.078*lift if paw else 0),j*.066,
                          .188-bounce+.062*max(0,i*j*cos(phase))*stride+(press if paw else 0)))
        for i in (-1,1):
            blink=max(.05,1-abs(sin(f*.037))**170)
            key(eyes[i],f,scale=(1,1,blink))
            key(ears[i],f,rotation_euler=(i*.1*sin(.4*f),.14+.26*stride+.21*sin(.51*f)*stride+.09*sin(.23*f),0))
    return animate


def owner():
    from heroes import children
    h=children._figure('dog owner',children.ADULT,'#edaa76','#6f301d','#fc7d9e','#ffe7ab','#8d3750','bob','cardigan',adult=True)
    for i in range(-2,3):
        at=(.057*i,-.107+.009*i*i,1.682-.011*i*i)
        m=kit.mesh('curler',kit.ball(at,(.032,.053,.033)),coat('#df4392'))
        h.skin(m,['head'])
        kit.ink_outline(m,.002)
        h.skin(kit.mesh('curler hole',kit.ball((at[0],at[1]-.052,at[2]),(.018,.004,.018)),coat('#762046')),['head'])
    return h
