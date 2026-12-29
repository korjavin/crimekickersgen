"""Both school exits, the argument, memories, and the walk into the snow."""
from six_common import *

def school(k,take,beat,view,prop,people,stage):
    if k in ('611a','611c','611e','611f','616a','609a','609b'):
        snow=snowfield()
        if k not in ('611f','609b'): house()
        if k=='611a':
            r,dad=take('RM')
            gait=rtv02.Gait(r,WALK)
            pair=mitts()
            for f,u in beat():
                b,w=robot(r,f,(0,0,0),walk=(gait,(0,2.15,0),8,.59),head=-.38*ease(f,46,87))
                glove_at(pair,f,r,b,w)
                human(dad,f,(-1.27,1.03,0),.56,(0,.24-u*2,1.83),{'R':target((-1.87,.69,1.24),(-1,-.4,0),amt=1-u)})
                snow.at(f,.52)
                view((.4,-5.7,1.22),(0,.55,1.29),36)
        if k=='611c':
            p,r=take('PR')
            gait=rtv02.Gait(r,WALK)
            pair=mitts()
            for f,u in beat():
                b,w=robot(r,f,(0,0,0),1.38,head=-1.24*ease(f,77,125),walk=(gait,(-.16,.06,0),22,.39))
                glove_at(pair,f,r,b,w)
                human(p,f,(-1.11,.32,0),.65,w.translation+V((0,0,1.94)),{'L':target((-.42,.08,1.56),(1,0,.15),amt=1-ease(f,78,105))})
                snow.at(f,.55)
                view((.13,-6.2,1.54),(.67*u,.16,1.16),40)
        if k in ('611e','611f'):
            pho,r=take('FR')
            pair=mitts()
            for i in range(10):
                egg((.91+.49*i,-.37+.09*i*i,.008),(.15,.26,.012),'#867e98',0)
            for f,u in beat():
                c=clap(f,(17,46,80))
                human(pho,f,(-.86,.42,0),1.12,(.65,0,1.95),tilt=-.17*ease(f,7,48))
                arms=palms(.73,-.6,1.38,c) if k=='611e' else {'R':((-.17,.13,1.96),(-1,.35,.5),ease(f,17,51))}
                b,w=robot(r,f,(.73,0,0),-.27,head=-.45-.43*u,nod=.36-.55*u,arms=arms)
                glove_at(pair,f,r,b,w)
                snow.at(f,.57)
                view((-.54,-4.9,1.2),(0,.1,1.21),42)
        if k=='616a':
            p,r,w=take('PRW')
            gait=rtv02.Gait(r,WALK)
            walkers=[Stroll(h,(x,.88,0),(x,-6,0),27,.53) for h,x in ((p,-1.23),(w,1.26))]
            for f,u in beat():
                snow.at(f,.3)
                for h,walk in zip((p,w),walkers):
                    human(h,f,(0,0,0),walk=walk,aim=(0,-1-u*4,1.8))
                robot(r,f,(0,0,0),head=.35*math.sin(f*.042),walk=(gait,(0,.88,0),27,.53))
                view((-.35,-5.9-4.9*u,1.7),(0,-3.85*u,1.2),42,0)
        if k=='609a':
            cook,r=take('LR')
            def flowers():
                for j in range(11):
                    x=.11*math.sin(j*4)
                    box(x,0,.14,.019,.018,.32,'#39703b')
                    egg((x,.07*math.sin(j),.345+.067*math.cos(j*2)),(.078,.08,.08),('#ff426a','#ffde66','#f68827')[j%3])
            bouquet=group('flowers',flowers)
            for f,u in beat():
                q=ease(f,16,66)
                human(cook,f,(-.64,.8,0),.83,(0,0,1.63),lean=.13*q)
                pt=(.38-.3*q,-.48,1.25+.11*q)
                robot(r,f,(.93,0,0),-.41,nod=.26*q,arms={'R':(pt,(-1,-.3,0))})
                prop(bouquet,pt,-.34)
                snow.at(f,.5)
                view((-.66,-4.19,1.42),(.14,.28,1.43),44)
        if k=='609b':
            cook,r=take('LR')
            # Linked posed meshes form the queue behind the visitor.
            for j in range(1,10):
                c=bpy.data.objects.new('queue',None)
                bpy.context.collection.objects.link(c)
                c.location=(.69+1.36*j,.1+1.15*j,0)
                c.rotation_euler.z=-1.15
                for mesh in list(r.rig.children):
                    if mesh.type!='MESH' or mesh.hide_render: continue
                    duplicate=mesh.copy()
                    duplicate.parent=c
                    duplicate.parent_type='OBJECT'
                    duplicate.matrix_basis=mesh.matrix_world.copy()
                    bpy.context.collection.objects.link(duplicate)
            for f,u in beat():
                human(cook,f,(-.86,.02,0),1.11,(4,3,2),tilt=-.17*u)
                robot(r,f,(.69,.1,0),-.98,nod=.13)
                snow.at(f,.42)
                view((1.1+3*u,-4.4-5*u,1.6+2.6*u),(2.6*u,2*u,1.22),35)
    elif k=='611g':
        stage()
        pho,r=take('FR')
        lids=carton()
        for f,u in beat():
            close_lid(lids,f,0)
            human(pho,f,(-1.32,-.61,0),1.01,(0,0,.45),lean=.25*u)
            robot(r,f,(1.52,0,0),-.86,nod=.46*u,arms={'R':((.8,-.4,1.27),(-.8,0,-1),ease(f,17,58))})
            view((.21,-5.2,1.54+u*.88),(0,0,1.12),38)
    elif k in ('611d','614b'):
        floor()
        doors()
        wall()
        ids='PW' if k=='611d' else 'WFMD'
        crowd=take(ids)
        walks=[Stroll(h,(x,1.14+i*.6,0),(x,-4,0),8+i*5,.57) for i,(h,x) in enumerate(zip(crowd,(-.55,.55,-.56,.54)))]
        for f,u in beat():
            for i,(h,walk) in enumerate(zip(crowd,walks)):
                human(h,f,(0,0,0),aim=((1 if i%2==0 else -1)*u,-4,1.22),walk=walk)
            view((.15,-4.6-2.67*u,1.26),(0,-1.95*u,1.14),38)
    elif k in ('612a','612b','612b_161','612c','612d','612e','612f','612g','612g_270','614a','604h','604i','604j'):
        corridor()
        if k=='612g':
            h,=take('W')
            for f,u in beat():
                human(h,f,(0,0,0),-.3,(-1.8,-3,1.52-.93*u),{'R':target((-.68,-.46,1.12),(-.8,-.6,.23),amt=1-ease(f,8,90))},lean=.16*u,tilt=-.17*u)
                view((-.4,-3.71,1.53),(-.12,0,1.44),48,1.4)
        elif k in ('612c','612f'):
            dad,girl=take('MD' if k=='612c' else 'MDW')[:2]
            for f,u in beat():
                x=0 if k=='612c' else -1.32
                human(dad,f,(x-.21,0,0),.35,(x+.45,-.5,1.02+.83*u),{'L':target((x+.41,-.36,1.02),(.32,0,-1))},lean=.11)
                human(girl,f,(x+.33,-.43,0),-.25,(x-.22,0,1.57),tilt=.2*math.sin(f*.053))
                if 'W' in people: human(people['W'],f,(.67,-.49,0),.29,(1,-3,1.5),{'L':target((1.13,-.94,1.25),(.39,-.9,.18))})
                view((-.51,-4.37 if x else -3.2,1.43),(-.14,0,1.23),39 if x else 50,.38)
        elif k=='612d':
            pho,p,r=take('FPR')
            for f,u in beat():
                human(pho,f,(-.84,-.43,0),.53,(.23,-.88,1.62),{'L':target((-.23,-.54,.99),(1,0,0),amt=ease(f,8,32))})
                human(p,f,(0,.22,0),-.22,(-.96,-.7,1.08+u*.6))
                robot(r,f,(1.21,.17,0),-.53,nod=.43*u)
                view((.42,-5.37,1.25),(.14,0,1.22),41)
        elif k=='612e':
            p,w=take('PW')
            walk=Stroll(p,(-.4,.08,0),(-3.4,-1.2,0),57,.47)
            for f,u in beat():
                human(w,f,(.61,.14,0),-.87,(-1-u*2,-.53,1.52),{'R':target((-.11,-.21,1.15),(-1,-.4,.1),amt=ease(f,42,86))})
                human(p,f,(-.4,.08,0),.83,(.64-5*ease(f,23,58),-.62,1.68),walk=walk if f>=57 else None)
                view((-.17,-4.88,1.41),(-.2-.78*u,0,1.12),41)
        elif k in ('604h','604i','614a','612g_270'):
            pho,w=take('FW')
            for f,u in beat():
                q=ease(f,10,49)
                human(pho,f,(-.62,-.06,0),.85,(.6,0,1.6),{'L':target((-.14,-.25,1.03),(.9,-.3,.24),amt=q)})
                human(w,f,(.56,0,0),-.8,(-.62,0,1.06+.34*(1-q)),tilt=.12*q)
                x={'604h':.39,'604i':-.38,'614a':0,'612g_270':.2}[k]
                view((x,-3.55,1.37),(x,0,1.23),52,.44)
        else:
            p,w=take('PWR' if k=='612a' else 'PW')[:2]
            for f,u in beat():
                q=ease(f,31,66)
                x=-.5 if k!='612a' else -.19
                human(p,f,(x,0,0),.93,(.56,-.1,1.59-.25*u),{'L':target((x+.52,-.34,1.23),(.86,-.47,.1),amt=(1-q)*.8)})
                arms={side:target((.91+sd*.7,-.21,1.41),(sd,0,0),amt=q) for side,sd in [('L',1),('R',-1)]} if k=='612a' else None
                human(w,f,(.91 if arms else .5,0,0),-.22 if arms else -.93,(x,0,1.46),arms,lean=.09*q,tilt=.09*math.sin(f*.05))
                if 'R' in people: robot(people['R'],f,(-1.38,.18,0),.54,nod=.24*q)
                view((.44-.8*u,-5.43 if arms else -2.94,1.58),(-.13 if arms else 0,0,1.18 if arms else 1.53),38 if arms else 52,.44)
    else:
        raise ValueError(k)
