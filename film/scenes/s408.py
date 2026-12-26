"""One small step. Keep the pedal and door 12 on the right."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_kitchen import *
import four_chase as chase
from s304_merge import metal
from heroes import lunchlady

t=Take('408',{'pedal':'abc','leave':'de','family':'f','more':'g'})
if t.part in ('pedal','leave'):
    first=t.part=='pedal'
    if first:
        h,m,r=t.actors('FMR')
        spoon=lunchlady.ladle()
        ice=chase.fridge()
        ice.location=(-1.91,.54,0)
        ice.rotation_euler.z=pi/2
        steam=fx.Steam(.095,.33,15,7)
    else:
        p,h,w,m,r=t.actors('PFWMR')
        from two_common import WALK
        gait=rtv02.Gait(r,WALK)
        y_start=gait.at(.85)[1].y
        strolls=[Stroll(o,(x,.074,0),(-2.87,.55,0),74,.72) for o,x in [(h,-1.69),(w,-.61),(p,.54)]]
    chase.gallery(-4.26,3,y=1,rail=None if first else -1.32)
    sign,foot=chase.pedal()
    for x,num in ((1.96,12),(-2.04,11)):
        box(x,.963,1.38,.165,.08,.428,green)
        box(x,.77,.017,.409,.353,.034,'#3b3043')
        if num==11:
            sn,ft=chase.pedal(11)
            sn.location=(x,.779,1.38)
            sn.rotation_euler.z=pi
            ft.location=(x,.77,.033)
    food=potato()
    drawer=chase.drawer()
elif t.part=='family':
    h,r=t.actors('FR')
    g=children._figure('parent',children.ADULT,'#c6865b','#3e2935','#418888','#e29a5c','#634c55','long','cardigan',adult=True)
    child=children.build(1)
    kitchen()
    sill()
    ice=chase.fridge()
    ice.location=(1.34,.59,0)
    def door():
        box(-.405,0,1.005,.81,.068,1.85,'#fcfcf5')
        box(-.705,-.067,1.206,.043,.083,.428,'#849dac')
        box(-.405,-.037,1.395,.805,.014,.026,'#848895')
        box(-.216,-.042,1.663,.133,.018,.157,'#f57c62')
    panel=group('family.fridge.door',door,(1.745,.165,0))
    wraps=[egg((0,0,0),(.339,.276,.59),wine),egg((0,0,0),(.266,.232,.392),'#e29636')]
    snow=[egg((0,0,0),(.019,.011,.014),'*#edfaff',0) for i in range(45)]
else:
    p,h,m,g=t.actors('PFMG')
    kitchen()
    sill()
    tin,_=loaded(7)
    tin.location=(.51,-.749,.553)
    spoon=lunchlady.ladle()
    serve=things.spoon()
    food=potato()
    glove=mitt()
    steam=fx.Steam(.121,.52,23,9)

kit.clean_light()
for f in t.frames:
    n,u=t.b.cut(f)[-1],t.b.along(f)
    if n in 'abcde':
        t.cut(f,V(),{'a':'FMR','b':'FM','c':'M','d':'PRM','e':'PFWM'}[n])
        press=ease(f,181,185) if first else 1
        z=.118-.06*press
        key(foot,f,location=(1.96,.77,z-.025))
        key(sign,f,location=(1.96,.779,1.38),rotation_euler=(0,0,pi*ease(f,185,198) if first else pi))
        a=ease(f,19,45)
        lift=ease(f,59,80)
        fly=min(1,max(0,(f-80)/29))
        bowl=V((-.54,.235,.789-.147*a+.45*lift))
        ball=V((-.54,.235,.716)).lerp(bowl+up*.02,a)
        land=V((2.039,.738,z+.069))
        if f>=80: ball=(bowl+up*.02).lerp(land,fly)+up*(1.85*fly*(1-fly)+.044*math.sin(pi*ease(f,109,117)))
        if not first: ball=land
        key(food,f,location=ball,rotation_euler=(0,fly*9,0))
        if first: steam.at(f,.52,ball+up*.04)
        if n in 'ad':
            turn=2.49 if first else pi/2
            arm,root=(dict(r.hang),V()) if first else gait.at(.85+(f-1)/29)
            pos=V((.963,1.47,0)) if first else V((2.91+y_start-root.y,-.17,0))
            root.y=0
            shove=.5-.5*math.cos(f*.17) if first else .25
            base=root+V((0,-.553-.167*shove,.98+.056*shove))
            key(drawer,f,location=where(pos,turn) @ base,rotation_euler=(0,0,turn))
            for s,k in ((1,'L'),(-1,'R')):
                arm=metal(r,f,arm,root,k,base+V((s*.36,0,.127)),(0,-1,0),(-s,0,0),-.4)
            put(r,f,arm,root,pos,turn)
            rtv02.scan(r,f,glow=.94,spot=.54*math.sin(.13*f))
        else: key(drawer,f,location=off)
        if n in 'ab':
            M,W=pose(h,f,(-1.12,.541,0),.43,ball.lerp(land,ease(f,44,62)),
                 {'L':((-.789,.159,.69+.245*lift),(1,-.13,.19),(.03,.16,1),1)},lean=.103*a-.18*lift)
            ladle(spoon,h,M,W,f,bowl)
            h.face.set(f,angry=.43,swell=.29*lift)
        elif first: key(spoon,f,location=off)
        if n=='a':
            pose(m,f,(-1.438,.306,.805),1.142,land,size=.131)
            t.shot((-.33,-3.56+.39*u,1.315),(-.272,.546,1.086),40)
        elif n in 'bc':
            run=min(1,max(0,(f-101)/69))
            jump=ease(f,165,182)
            hop=math.sin(pi*jump)
            squash=math.sin(pi*ease(f,182,193))
            spot=V((-.435+2.01*run+.31*jump,.52+.212*run,.022*abs(math.sin(run*28))+jump*z+.342*hop))
            a=motion.idle(m,f,f/24,.2)
            for k,s in [('L',1),('R',-1)]:
                step=s*math.sin(run*28)*(1-jump)
                a['thigh.'+k]=X(.72*step+.85*hop+.49*squash)
                a['shin.'+k]=X(-.6*max(0,-step)-.98*squash)
                a['arm.'+k]=X(-.57*step+1.93*hop)
            pose(m,f,spot,1.37-1.11*jump,land+up*2*press,size=.131,base=(a,-up*.019*squash/.131))
            if n=='b': t.shot((2.553,-1.14+.68*u,.32),(1.072+.863*u,.69,.27),32)
            elif f<192: t.shot((1.623,-.384,.325),(1.948,.748,.25+.229*hop),53)
            elif f<209: t.shot((1.36,-1.11,.774),(1.94,.76,1.38),67)
            else: t.shot((1.69,-.21,.259),(1.909,.714,.195),62)
        elif n=='d':
            rise=ease(f,24,66)
            hand=V((1.883,.692,.066)).lerp(V((1.657,.329,.988)),rise)
            pose(p,f,(1.381,.408,0),1.94,hand,{'R':(hand,(1,0,0),(0,0,1),.29)},base=seated(p,motion.idle(p,f,f/24),.186+.645*rise))
            pose(m,f,hand+up*.018,-1.41,(1.3,.32,1.75),size=.131)
            t.shot((3.11,-3.27,1.63),(2.21-.56*u,.37,.747+.336*rise),44)
        else:
            for who,walk in zip((h,w,p),strolls):
                a,root,pos,turn=walk.at(f)
                goals={}
                if who==p:
                    W=where(pos,turn)
                    for k,s in [('L',1),('R',-1)]: goals[k]=local_hand(W,(s*.075,-.399,1.069),k,.27)
                    pose(m,f,W @ V((0,-.40,1.088)),.51,pos+up*1.72,size=.131)
                pose(who,f,pos,turn,(-3,1.95,1.18),goals,base=(a,root))
            t.shot((-.32-2.27*u,-4.47,1.91),(-.51-2.11*u,.135,1.05),45)
    elif n=='f':
        t.cut(f,V(),'FR')
        pose(h,f,(-1.07,-3.07,0),2.75,(0,0,1.31))
        for i,who in enumerate((g,child)):
            x=-1.263+i*.492+.014*math.sin(.99*f+i)
            y=.238-i*.29
            z=1.399-i*.544
            pose(who,f,(x,y,0),.29,(.21,0,1.75),tilt=.023*math.sin(.83*f))
            key(wraps[i],f,location=(x,y-.057,z-(.486 if not i else .268)))
        pull=ease(f,15,62)
        angle=1.46*pull
        key(panel,f,rotation_euler=(0,0,angle))
        yaw=1.54-.622*pull
        spot=V((.207+.353*pull,.235-.353*pull,0))
        grip=where(panel.location,angle) @ V((-.705,-.067,1.207))
        a=metal(r,f,dict(r.hang),V(),'R',where(spot,yaw).inverted() @ grip,(0,-1,0),(1,0,0),.24)
        put(r,f,a,V(),spot,yaw)
        rtv02.scan(r,f,glow=.95,spot=.64*math.sin(f*.12))
        for i,o in enumerate(snow):
            q=(i*.279+f*.023)%1
            key(o,f,location=(-1.75+i*.079+.38*q,-1.43+1.876*q,2.1-.71*q-(i*.531)%1))
        t.shot((-.399+.243*u,-4.29+.18*u,1.395),(-.151,-.11,1.282),40)
    else:
        t.cut(f,V(),'PFMG')
        want=ease(f,56,85)
        boy=V((-.661,-.641,.55+.54*(1-ease(f,5,39))))
        pose(p,f,(-1.05,-.13,0),.348,boy,{'L':(boy-up*.027,(.53,-1,0),(0,0,1),.21,1-ease(f,41,69))},lean=.59*math.sin(pi*ease(f,1,93)))
        pose(m,f,boy,.973,(.338,-.142,1.255),size=.131)
        at=V((.31+.15*want,-.53,.877-.194*want))
        M,W=pose(h,f,(-.138,-.144,0),.352,(.96,.06,1.61),{'L':((.119,-.534,.733),(1,0,.32),(0,0,1),1)})
        ladle(spoon,h,M,W,f,at)
        h.face.set(f,happy=.75*want)
        pt=V((.389+.229*want,-.492,.981+.133*want))
        pose(g,f,(.889,.006,0),-.46,pt.lerp(V((-.11,-.14,1.22)),want),{'R':(pt+V((.131,.061,-.088)),(-1,-.32,.08),(0,0,1),.73)},lean=.19)
        key(food,f,location=pt)
        key(serve,f,location=pt+V((.087,.012,-.071)),rotation_euler=(0,-1.464,0),scale=(1.75,)*3)
        key(glove,f,location=pt+V((.167,.061,-.081)),rotation_euler=(0,-1.36,0))
        steam.at(f,.71,(.441,-.663,.658))
        t.shot((-.49+.88*u,-4.49+1.68*u,1.763),(-.18+.59*u,-.136,1.141),44)
t.finish()
