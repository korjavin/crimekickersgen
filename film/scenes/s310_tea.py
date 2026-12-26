"""One bench, four friends, three cups. The last cup changes hands in full view."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import kit, hands, motion, things, fx
from heroes import tiebi, phoboman, windman, primm
from mathutils import Vector as V, Matrix
from three_common import Board, mug, pier
from s301_tea import thermos, coat
from s07_people import seated, look, moods, where, X, Zt
from scene import shot, key, ease, jumps, render, lerp
from two_common import reach, stand, span, put, parse
from sets import harbour

out,_,half,want=parse(sys.argv)
b=Board('310a','310d')
s=kit.stage(night=harbour.LOOK['sunrise'])
if half: s.render.resolution_percentage=50
pier()
cam=kit.camera((0,-4,1),(0,0,.9))
cam.data.clip_end=1600
frames=span(want,b.stop)
p,w,t,h=primm.build(),windman.build(),tiebi.build(),phoboman.build()
moods(p.face),moods(w.face,5),moods(t.face)
wood=things.T('slats','#bd6d3e','#783648')
iron=things.T('benchIron','#3b3e60','#1e213d')
for i in range(4):
    y=-.34+i*.146
    kit.box('bench.seat',(-1.32,1.32),(y,y+.139),(.395,.46),wood,.005)
for i in range(3):
    z=.58+i*.145
    kit.box('bench.back',(-1.32,1.32),(.265,.316),(z,z+.135),wood,.006)
for x in (-1.13,1.13):
    kit.box('bench.leg',(x-.046,x+.046),(-.27,-.19),(0,.415),iron,.009)
    kit.box('bench.post',(x-.046,x+.046),(.20,.26),(0,1.02),iron,.009)
kit.box('wall',(-1.6,1.6),(.87,1.19),(-.04,.86),things.T('wall','#a99c9a','#686279'))
kit.box('snow',(-1.61,1.61),(.86,1.20),(.85,.91),things.T('icing','#fff6f0','#acc7e6'))
flask=thermos()
for x in (-.08,.32): mug(False).location=(x,1,.91)
cup=mug(False)
# Local transforms from wrist to cup. Fit each set of fingers against the
# actual enamel once, then use the posed hand matrices to drive the cup.
def hold(hero,k,way,palm,offset):
    bone=hero.rig.data.bones['hand.'+k]
    rot=hands.turned(hero,k,way,palm)
    rest=Matrix.Translation(hero.grids[k][0]) @ rot.inverted().to_matrix().to_4x4()
    local=rest @ Matrix.Translation(offset) @ Matrix.Rotation(math.pi,4,'Z')
    cup.parent,cup.parent_type,cup.parent_bone=hero.rig,'BONE',bone.name
    cup.matrix_basis=(bone.matrix_local @ Matrix.Translation((0,bone.length,0))).inverted() @ local
    hands.grip(hero,k,cup)
    cup.parent=None
    return bone.matrix_local.inverted() @ local

forward=V((.018,-1,0)).normalized()
inward=V((forward.y,-forward.x,0))
under=V((-.65,-.76,0)).normalized()
upward=V((0,0,1))
grips={p:(forward,inward,forward*.092+inward*.026+V((.095,0,-.062))),
       w:(under,upward,under*.087+upward*.025)}
socket={hero:hold(hero,k,*grips[hero]) for hero,k in ((p,'L'),(w,'R'))}

def guide(hero,f,a,r,W,k,target,amount):
    direction,palm,offset=grips[hero]
    space=W.inverted().to_3x3()
    wrist=W.inverted() @ (target-offset)
    way=space @ direction
    shoulder=hero.pose(f,a,r)['arm.'+k].translation
    def length(bone):
        start,end,_=hero.joints[bone+'.'+k]
        return (V(end)-V(start)).length
    pose=dict(a)
    pose['arm.'+k],pose['fore.'+k]=kit.reach(shoulder,wrist,length('arm'),length('fore'),(.55 if hero is p else -.55,.32,-1))
    pose=motion.wrist(hero,pose,k,way,space @ palm)
    return motion.mix(hero,(a,r),(pose,r),amount)[0]

tea=fx.Steam(.057,.24,16,6)
pour=fx.Pour((-.08,1,1.184),(-.08,1,1.018),.007,noodles=0)
kit.clean_light()
for f in frames:
    u,n=b.along(f),b.cut(f)
    # The second exception earns a look, then a short shuffle across the seat.
    move=ease(f,267,287)*.48+ease(f,300,322)*.52
    offer=ease(f,344,396)
    take=ease(f,380,412)
    release=ease(f,424,449)
    cup_at=V((-.57+.83*move,-.46,.86+.05*math.sin(f*.042)))
    cup_at=cup_at.lerp(V((.493,-.286,.978)),offer).lerp(V((.69,-.35,1.05)),ease(f,443,478))
    held={}
    for hero,sign in ((p,-1),(w,1)):
        pr=hero is p
        x=-.94+.92*move if pr else .92
        spot=V((x,0,0))
        turn=-sign*(.09+.23*ease(f,100,170))
        W=where(spot,turn)
        a,r=seated(hero,motion.idle(hero,f,f/24))
        if pr:
            r.z+=.05*abs(math.sin(move*math.tau))
        gaze=V((-sign,0,1.26))
        glance=ease(f,106 if pr else 79,147)
        if pr: gaze=gaze.lerp(cup_at,.68*(ease(f,316,345)-ease(f,420,453)))
        a=look(hero,a,r,W,gaze,glance,1.13,.14)
        a['head']=a['head'] @ X(.11*math.sin(.22*f)*((ease(f,204,217)-ease(f,245,263)) if pr else ease(f,315,344)))
        for k,side in [('L',1),('R',-1)]:
            p0=spot+V((side*.20,-.41,.58))
            q=p0
            if (pr and k=='L') or (not pr and k=='R'):
                amount=1-release if pr else take
                target=cup_at.copy()
                if pr:
                    target.x-=.113*ease(f,422,440)
                    target.y+=.074*ease(f,414,430)
                    target.z+=.028*ease(f,414,430)
                    fingers=1-ease(f,413,425)
                else:
                    target.z-=.074*(1-ease(f,398,413))
                    fingers=ease(f,401,413)
                a=reach(hero,f,a,r,W,k,p0,1,(-side*.33,-.77,-.4),(-side,0,0))
                a=guide(hero,f,a,r,W,k,target,amount)
                hands.shape(hero,k,held=fingers,open=.69)
                continue
            point=(ease(f,123,150)-ease(f,246,265)) if not pr and k=='L' else 0
            q=q.lerp(spot+V((.28,-.35,1.4)),point)
            way=V((-side*.33,-.77,-.4)).lerp(V((0,-.08,1)),point)
            a=reach(hero,f,a,r,W,k,q,1,way,(-side,0,0))
            hands.shape(hero,k,point=point,open=(1-point)*.26)
        if pr:
            M,_=put(hero,f,a,r,spot,turn)
        else:
            # Windman's automatic clearance is for hanging arms. Preserve
            # the solved elbow on his receiving arm once it leaves his lap.
            clear=hero.clear(a)
            a=motion.mix(hero,(clear,r),(a,r),take)[0]
            M=kit.Hero.pose(hero,f,a,r)
            key(hero.rig,f,location=spot,rotation_euler=(0,0,turn))
        held[hero]=W @ M['hand.L' if pr else 'hand.R'] @ socket[hero]
        laugh=ease(f,313 if not pr else 333,355)
        hero.face.set(f,smile=.85*laugh,sad=.32*(1-glance))
    if f==413:
        assert (held[p].translation-held[w].translation).length < .001, "cup jumps between palms"
    at=held[p] if f<413 else held[w]
    key(cup,f,location=at.translation,rotation_euler=at.to_euler())
    tea.at(f,.29,at @ V((0,0,.127)))
    up=ease(f,1,22)-ease(f,61,90)
    pos=V((-.252,1,1.105+.14*up))
    key(flask,f,location=pos,rotation_euler=(0,1.92*up,0))
    pour.at(f,ease(f,18,26),ease(f,57,65))
    for hero,x in ((t,-.45),(h,.56)):
        spot=V((x,1.46,0))
        W=where(spot,0)
        a,r=stand(hero,f,W,pos.lerp(V((-.92,0,1.12)),ease(f,70,102)),.07)
        if hero is t:
            a=reach(t,f,a,r,W,'L',pos,1,(0,-1,-.3),(-1,0,0))
            hands.shape(t,'L',hold=.72)
        put(hero,f,a,r,spot,0)
    if n=='310a':
        shot(cam,f,(0,-5.7+.58*u,1.48+.39*u),(0,.24,.92),50)
    elif n=='310b':
        wind=f<193 or 214<=f<244
        x=.90 if wind else -.94
        shot(cam,f,(-x*.07,-2.45+.13*u,1.32),(x,0,1.235),52)
    elif n=='310c':
        shot(cam,f,(.53,-3.96+.34*u,1.27),(.14,0,1.06),50)
    elif f<440:
        shot(cam,f,(.35,-1.69+.22*u,1.29),(.37,-.40,1.02),49)
    else:
        shot(cam,f,(.47,-3.38-.63*u,1.39),(.25,0,1.08),54)
coat(p,frames,want,b)
t.face.set(1,smile=.55)
h.face.set(1,calm=1)
b.speak({'P':p,'W':w})
for f in (76,181,232,314,441): motion.blink(p.face,f)
for f in (11,89): motion.blink(t.face,f)
jumps(cam,cam.data,p.rig,w.rig)
render(out,b.stop,b.sounds,want)
