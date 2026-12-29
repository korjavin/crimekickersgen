"""The two memories, the repaired chairs, and the decision to stay."""
from six_common import *

def choice(k,take,beat,view,prop,people,stage):
    if k in ('603d','603d_375'):
        floor()
        h,=take('W')
        lids=carton()
        for f,u in beat():
            close_lid(lids,f,.2+.74*u)
            human(h,f,(0,.07,0),aim=(0,-.3,4),seat=.1,arms={side:target((sd*.55,-.26,1.23),(sd*.4,0,1)) for sd,side in [(1,'L'),(-1,'R')]})
            view((.04,-.74,4.22),(0,.03,.38),43,.12)
    elif k in ('304b','304d','306cb','306d'):
        from s304_merge import cyan,metal
        from mathutils import Vector
        snow=snowfield()
        for x in range(-5,6):
            box(x,2,.22,.98,.68,.44,'#758da4')
            box(x,2,.46,1,.69,.08,'#f3fcff')
        if k=='304b':
            p,w=take('PW')
            glow=group('joining hands',lambda:egg((0,0,0),(.15,.16,.16),'*#69ffff',0))
            for f,u in beat():
                t=ease(f,12,56)
                for x,h in [(-.59,p),(.59,w)]:
                    hand={side:target((x*.55*(1-t),-.21+sd*.16,1.19),(-x,0,.03),amt=.3+.7*t)
                          for side,sd in [('L',1),('R',-1)]}
                    human(h,f,(x,0,0),-x*2.35,(-x,0,1.53),hand,lean=.12*t)
                prop(glow,(0,-.27,1.18),scale=.001+10*ease(f,75,120)**3)
                snow.at(f,.3)
                view((.34,-3.93,1.47),(0,0,1.28),46,.66)
        elif k=='304d':
            r,=take('R')
            for f,u in beat():
                robot(r,f,(0,0,0),head=.42*math.sin(5*u),nod=.32,
                      arms={side:((sd*.46,-.59,1.41),(sd*.24,-.56,.68),ease(f,7,48)) for side,sd in [('L',1),('R',-1)]})
                cyan(r,f)
                snow.at(f,.31)
                view((.14,-4.73,1.61),(0,0,1.49),46,.74)
        else:
            r,dad=take('RM')
            box(0,-.71,.89,1.65,.85,1.78,'#524253')
            box(0,-.71,1.79,1.71,.9,.085,'#ffb971')
            # Atop the high pedestal in the tight reverse angle.
            for a in (-1,1):
                box(a*.239,-.75,1.99,.018,.32,.32,'#d56522')
                box(0,-.75+a*.164,1.99,.49,.018,.32,'#f7832b')
            for f,u in beat():
                t=(.46*u+.07*math.sin(15*u)) if k=='306cb' else .46+.54*u
                palm=V((.04,-.71,2.38-.51*t))
                # Raise the machine behind the insert so the hands are at chest height.
                a=dict(r.hang)
                a['head']=X(.46)
                for side,delta in [('L',(0,0,0)),('R',(-.18,.03,.1))]:
                    a=metal(r,f,a,V(),side,palm+V(delta)-V((0,0,.75)),(-.9,-.3,.15) if side=='L' else (.88,-.2,.15),(0,0,1))
                put(r,f,a,V(),(0,0,.75),0)
                cyan(r,f,1-.93*t)
                human(dad,f,palm+V((0,0,.034)),0,(0,-2,3.8),size=.145)
                snow.at(f,.27)
                view((-.5,-3.14 if k=='306cb' else -2.37,2.81),(0,-.69,2.37-.27*t),49,.19)
    elif k=='613b':
        floor()
        wall()
        chair(0,0)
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
        chair(1.05,0,hole=True)
        if k=='613c':
            r,=take('R')
            tool=group('driver',lambda:(box(0,0,-.09,.025,.025,.28,'#b0a7a5'),egg((0,0,.12),(.059,.058,.116),'#1d6773')))
            for f,u in beat():
                a=.03*math.sin(f*.25)
                pt=(1.03,-.05,.72+a)
                key(tool,f,location=pt,rotation_euler=(.3,.2,math.sin(.2*f)))
                robot(r,f,(1.27,.62,0),head=-.23,nod=.46,seat=.15,arms={'R':(pt,(0,-1,0))})
                view((1.99,-2.88,1.52),(1,.12,.87),47,.42)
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
        frame=chair(0,0,hole=True)
        for f,u in beat():
            rise=ease(f,20,104) if k=='614e' else 0
            c=clap(f) if k=='614c' else 0
            arms=applause(0,-.45,.94,c) if k=='614c' else None
            human(h,f,(0,0,0),0,(0,-3,1.62),arms,seat=.18+.67*rise,tilt=.12*math.sin(f*.065))
            key(frame,f,location=(0,0,.42*rise),rotation_euler=(.05*math.sin(f*.16),0,0))
            if k=='614e':
                human(people['D'],f,(.74,0,0),-1.2,(0,0,1),{'R':target((.29,-.13,.45+.4*rise),(-1,0,0))},lean=.18*(1-rise))
            view((.7,-3.82,1.06),(.15,0,.78+.26*rise),44,.3)
    else:
        raise ValueError(k)
