"""The two memories, the repaired chairs, and the decision to stay."""
from six_common import *

def choice(k,take,beat,view,prop,people,stage):
    if k=='613b':
        floor()
        wall()
        chair(0,0,turn=pi)
        pair=mitts()
        r,=take('R')
        for f,u in beat():
            arms={}
            for j,(side,sd) in enumerate([('L',1),('R',-1)]):
                t=ease(f,8+j*36,61+j*36)
                pt=(sd*(.4-.29*t),-.35+.27*t,1.19-.62*t)
                arms[side]=(pt,(0,0,-1),1-ease(f,64+j*36,95+j*36))
                prop(pair[j],pt,-sd*.36)
            robot(r,f,(0,.64,-.33),nod=.45,arms=arms)
            view((.73,-2.36,1.24),(0,.03,.64),56,.2)
    elif k in ('613c','613d'):
        floor()
        wall()
        drape(-3.62,.94)
        drape(2.17,.94)
        chair(-1.06,0,legs=6)
        leaning=chair(0,0,legs=2)
        leaning.rotation_euler.y=-.32
        chair(1.05,0,turn=pi,hole=True)
        if k=='613c':
            r,=take('R')
            tool=group('driver',lambda:(box(0,0,-.09,.025,.025,.28,'#b0a7a5'),egg((0,0,.12),(.059,.058,.116),'#1d6773')))
            for f,u in beat():
                a=.03*math.sin(f*.25)
                pt=(.85,.21,.65+a)
                key(tool,f,location=pt,rotation_euler=(.3,.2,math.sin(.2*f)))
                robot(r,f,(1.27,.89,0),head=-.23,nod=.46,seat=.15,arms={'R':(pt,(0,-1,0))})
                view((3.37,-1.84,1.91),(1,.12,.87),47,.42)
        else:
            p,r=take('PR')
            for f,u in beat():
                human(p,f,(-1.68,.54,0),.55,(.4,0,.54),lean=.19+.09*math.sin(f*.226))
                robot(r,f,(1.61,.87,0),head=-.74+1.62*ease(f,85,134),nod=.48-.39*u)
                view((.31,-5.45,2.36),(0,.12,1),41,.48)
    elif k in ('613e','613f','613g','613h','614d'):
        floor()
        wall()
        lids=carton()
        ids='PR' if k not in ('613g','613h') else ('PF' if k=='613h' else 'P')
        p=take(ids)[0]
        if k=='613h':
            box(-1.54,-2,1.52,1.6,.12,3.04,'#763c39')
        for f,u in beat():
            close=1 if k in ('613g','613h') else ease(f,83,140) if k=='613f' else 1-ease(f,1,39) if k=='614d' else 0
            close_lid(lids,f,close)
            if 'R' in people:
                z=1.13-1.42*close
                if k=='613e': z+=.67*(1-ease(f,5,84))
                point=ease(f,8,35)*(1-ease(f,63,88)) if k=='613f' else 0
                robot(people['R'],f,(0,0,z-2.0),head=-.73+.74*point,nod=.08,
                      arms={'R':((-.52-.27*point,-.59,1.22+.58*point),(-.83,-.4,.31),1-close)})
            seated_now=k in ('613g','613h')
            x=-.53 if seated_now else -1.32
            human(p,f,(x,-.99 if seated_now else -.49,0),.26 if seated_now else 1.14,(0,-2,.31) if seated_now else (0,0,1.39),seat=.09 if seated_now else None,lean=.24 if not seated_now else .04)
            if k=='613h':
                human(people['F'],f,(-.73,-2.33,0),2,(0,0,.64),tilt=-.16)
                view((.89,-5.06,1.19),(-.19,-1.25,1.06),37)
            elif k=='614d':
                view((.4,-3.05,1.58),(0,0,1.26),54)
            else:
                view((-.23,-5.52,1.58),(-.48,0,.95),42,.92)
    elif k in ('614c','614c_290','614e'):
        floor()
        wall()
        h=take('WD' if k=='614e' else 'W')[0]
        frame=chair(0,.18)
        frame.scale=(1.65,1.65,1)
        for f,u in beat():
            rise=ease(f,20,104) if k=='614e' else 0
            c=clap(f) if k=='614c' else 0
            arms=applause(0,-.45,.94,c) if k=='614c' else None
            a=motion.idle(h,f,f/24)
            sitting,offset=seated(h,a,.55)
            for side in ('L','R'):
                for part in ('thigh','shin','foot'):
                    name=part+'.'+side
                    rest=V(h.joints[name][1])-V(h.joints[name][0])
                    sitting[name]=V(sitting[name]).normalized().lerp(rest.normalized(),rise)
            pos=(0,-.43*rise,0)
            pose(h,f,pos,0,(0,-3,1.62),arms,lean=.08,base=(sitting,offset*(1-rise)))
            if k=='614e':
                human(people['D'],f,(.89,-.39,0),-1.2,(0,0,1.2),lean=.21*(1-rise))
            view((.52,-4.91,1.1),(.15,0,.91+.19*rise),44,.18)
    else:
        raise ValueError(k)
