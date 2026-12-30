"""The robot's turn, the collapsed flat and the encore."""
from six_common import *

def rescue(k,take,beat,view,prop,people,stage):
    floor()
    wall()
    drape(-3.59,1.77)
    drape(2.07,1.77)
    if k in ('605a','605b','605c','605d','605e','605g','608d','608e'):
        moon=group('moon',disc)
        first=k.startswith('605')
        if first:
            frame=group('night',star_flat,(0,1.29,1.28))
            bar=group('support',lambda:box(0,0,0,1.25,.17,.14,'#e1a15e'))
            for i in (-1,1):
                box(i*1.94,.39,1.36,.13,.16,2.7,'#8e4b31')
            box(-.8,.38,2.64,2.45,.16,.14,'#b07540')
        if k=='605c':
            take('')
            for f,u in beat():
                key(bar,f,location=(1.03,.38,2.61-.23*u),rotation_euler=(0,-.038-.31*u,0))
                prop(moon,(.42,.34,2.31-u*2.15))
                view((.81,-1.62,2.31),(.49,.32,2.53),55,.42)
            return
        ids=('RPF' if k=='605g' else 'RP') if first else 'R'
        r=take(ids)[0]

        for f,u in beat():
            if first: key(bar,f,location=(1.03,.38,2.64-(.41 if k in ('605d','605e','605g') else 0)),rotation_euler=(0,-.39 if k in ('605d','605e','605g') else 0,0))
            lift=0
            x=.48
            y=-.12
            hand=1
            if first and k not in ('605a','605d'):
                human(people['P'],f,(-1.23,.33,0),1.05,(x,y,1.65+.6*u))
            if k=='605a':
                t=ease(f,26,91)
                x=-.77+.39*t
                lift=.12*t
                human(people['P'],f,(-1.23,.33,0),1.05,(x,y,1.37),{'L':target((x-.14,y,1.29+lift),(1,0,0),amt=1-ease(f,84,124))})
                hand=ease(f,33,81)
            elif k=='605b':
                x=-.38+.82*ease(f,1,29)
                lift=.15+.96*ease(f,32,49)-.44*ease(f,55,80)
                y=-.1+.47*ease(f,29,51)
                key(bar,f,location=(1.03,.38,2.64-.13*ease(f,49,97)),rotation_euler=(0,-.17*ease(f,49,99),0))
            elif k=='605d':
                human(people['P'],f,(-1.23,.33,0),1.08,(.22,0,1.95),{'L':target((-.69,-.27,1.14+.52*u),(.4,-.17,.65))})
            elif k=='605e': lift=.43*u
            elif k=='605g':
                lift=.49+.46*u
                human(people['F'],f,(-.92,-.98,0),.7,(.4,-.14,2),applause(-.7,-1.34,.89,clap(f,(12,25,38,51,64,77,90,103))))
            elif k=='608d': lift=.94*ease(f,15,99)
            elif k=='608e': lift=.94-1.08*ease(f,1,55)+.23*ease(f,85,118)
            z=1.29+lift
            side='R' if x<0 else 'L'
            robot(r,f,(0,.54,0),head=.26*x,nod=min(.46,.29-.61*lift),
                  arms={side:((x,y,z-.18),(0,0,1),hand)})
            prop(moon,(x,y,z),.14*math.sin(f*.07))
            view((.71,-5.78,1.42),(-.24,.04,1.35),39,.27)
    elif k=='605f':
        dad,d=take('MD')
        chair(-.29,.21)
        for f,u in beat():
            human(dad,f,(-.29,0,0),0,(0,-.34,.4),seat=.54,lean=.24+.05*math.sin(f*.069),tilt=-.33)
            dad.face.set(f,blink=1)
            human(d,f,(.53,-.05,0),-1.13,(-.24,0,1.25),{'R':target((.04,-.13,1.21),(-.86,0,.24),amt=ease(f,25,60))})
            view((-.43,-2.86,1.28),(.04,0,1.1),53)
    elif k in ('606a','606b','606c','606e','607c','607d'):
        flat=group('falling night',star_flat)
        disk=group('rolling moon',disc)
        ids={'606a':'RFDP','606b':'RFDP','606c':'RFDP','606e':'R','607c':'RM','607d':'RP'}[k]
        take(ids)
        if k=='606c':
            leave=Stroll(people['D'],(-2.01,-1.56,0),(-4.54,-2.16,0),1,.86)
            path=Stroll(people['F'],(-.92,-.98,0),(-3.35,-1.52,0),20,.61)
            guide=Stroll(people['P'],(-1.43,.04,0),(-3.91,-1.4,0),22,.57)
        for f,u in beat():
            fall=ease(f,14,92) if k=='606a' else 1
            lift=ease(f,1,98) if k=='607c' else 1 if k=='607d' else 0
            t=ease(f,2,47) if k=='606b' else 0 if k=='606a' else 1
            theta=fall*(.48+.85*t)-.49*lift
            height=1.27+.96*fall-.56*fall*t+1.24*lift
            key(flat,f,location=(.81,1.29-.7*fall,height),rotation_euler=(theta,0,.02))
            prop(disk,(-.32-1.67*u,-1,.23),-5*u)
            if 'R' in ids:
                z=height+.12
                tap=clap(f,(45,73,109))
                hand=(.69,-.7,.3-.18*tap) if k=='606e' else (.83,-.44,z-.32)
                robot(people['R'],f,(.48,.12,0),head=-.38,nod=.2,seat=1.02-.88*t+.39*lift,
                      arms={'R':((.03,-.52,z-.28),(0,-.25,1)),'L':(hand,(0,-1,-.28) if k=='606e' else (0,-.25,1))})
            if k in ('606a','606b','606c'):
                human(people['D'],f,(-2.01,-1.56,0),.8,(.4,.4,2.36),walk=leave if k=='606c' else None)
                if k!='606c':
                    human(people['F'],f,(-.92,-.98,0),.68,(.48,.12,z),lean=.13*t)
                    human(people['P'],f,(-1.43,.04,0),1.05,(.4,.4,z))
            if k=='606c':
                human(people['F'],f,(0,0,0),walk=path,aim=(-3,-1,1.21))
                human(people['P'],f,(0,0,0),walk=guide,aim=(-.6,-.6,1.08))
            if k=='607c':
                human(people['M'],f,(-1.69,-.69,0),1.14,(.31,.1,z),{'L':target((-.99,-.62,height-.31),(.64,.13,1))},size=1+.64*lift)
            if k=='607d':
                human(people['P'],f,(-.71,-.56,0),.94,(.32,-.61,.14),seat=.13,lean=.47,arms={'L':target((-.13,-.71,.27+.17*u),(.9,-.3,-.17))})
            if k=='606e': view((1.1,-2.93,.31),(.71,-.57,.31),54)
            elif k=='607d': view((.14,-3.1,.76),(-.07,-.39,.46),45)
            else: view((-.36,-6.47,1.03),(-.36-.9*u*(k=='606c'),0,1.31),37)
    elif k in ('606d','606f','607b'):
        doors()
        ids={'606d':'WMD','606f':'W','607b':'MD'}[k]
        take(ids)
        if k=='607b': path=Stroll(people['M'],(-.21,1.36,0),(-.34,-2.55,0),25,.61)
        for f,u in beat():
            if 'W' in ids:
                human(people['W'],f,(.57,.31,0),-.27,(-.25,-3,1.2-.84*u),tilt=.23*u)
            if 'M' in ids:
                human(people['M'],f,(-.46,.27,0),.2,(0,-4,1.19),walk=path if k=='607b' else None)
                human(people['D'],f,(-1.06,.02,0),.61,(0,-4,.79),{'L':target((-.65,-.3,1.02),(.4,-1,0))})
            if k=='606f': view((.33,-2,1.58),(.56,0,1.54),59,.41)
            else: view((-.35,-4.75-1.5*u*(k=='607b'),1.24),(-.21,0,1.14),42)
    elif k in ('615a','615b','615c','607e','607f'):
        w,r=take('WR')
        flat=group('fallen stars',star_flat)
        crawl=k in ('615a','615b','615c')
        for f,u in beat():
            lift=ease(f,9,83) if k=='607e' else 1 if k=='607f' else 0
            key(flat,f,location=(1.24,.47,1.85+1.43*lift),rotation_euler=(1.31-.53*lift,-.21,0))
            q=ease(f,11,91)
            hand=V((.04,-.37,.33+.38*lift))
            robot(r,f,(.84,.01,0),-.64,head=-.35,nod=.31,seat=.14,
                  arms={'R':(hand,(-1,-.1,-.17))})
            if crawl:
                a,r0=motion.idle(w,f,f/24),V()
                start=V((-3.12+.6*q if k=='615a' else -1.53 if k=='615c' else -2.52+.99*q,-.36,.32))
                rot=Quaternion((0,0,1),pi/2) @ Quaternion((1,0,0),pi/2)
                origin=start-rot@V(w.joints['hips'][0])
                space=Matrix.Translation(origin)@rot.to_matrix().to_4x4()
                a=reach(w,f,a,r0,space,'R',hand,1,(1,0,0))
                a['head']=X(-.87)
                w.pose(f,a,r0)
                key(w.rig,f,location=origin,rotation_euler=rot.to_euler())
            else:
                human(w,f,(-.79,-.08,0),1.08,(.57,0,.64),{'L':target(hand,(1,.15,.13),amt=.49+.51*q if k=='615a' else 1)},seat=.16,lean=.32*(1-lift))
            if k=='615c': view((-.23,-1.64,.52),hand,63,.12)
            elif k=='615a': view((-1.4,-5.34,.74),(-1.04,0,.91),38)
            elif crawl: view((-.72,-3.12,.34),(-.46,0,.39),47,.44)
            else: view((-.9,-4.58,1.13),(0,0,.81),47,.41)
    else:
        raise ValueError(k)
