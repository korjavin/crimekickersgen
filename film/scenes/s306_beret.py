"""One carton, one beret. The same hand that lifts a corner presses it down again."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import hands, kit, motion, things
from heroes import rtv02, phoboman, tiebi, lunchlady
from mathutils import Vector as V, Quaternion, Matrix
from s302_tag import paper
from s304_merge import metal, cyan, cargo
from s305_four import measured_walk
from scene import key, jumps, ease, shot, render
from sets import harbour
from three_common import Board, carton, pier, flaps, mug
from two_common import X, Yt, Zt, Stroll, parse, put, span, moods

BASE = V((0,-.685,.91))
UP = V((0,0,1))
LEFT = V((-.13,-.576,1.535))


def index_lift(h):
    """RTV normally moves all four fingers as a row. Hinge the first alone."""
    axis = h.grip["L"]
    rest = V(h.joints["grip0.L"][0])
    shift = -axis * rtv02.S(37)
    pivot = rest+shift
    def around(at,q):
        return Matrix.Translation(at) @ q.to_matrix().to_4x4() @ Matrix.Translation(-at)
    # Shape keys are evaluated before skinning. Move the entire straight finger
    # about the same knuckle after undoing each phalanx's rest curl.
    lift = around(pivot, Quaternion(axis,.38))
    rtv02.grip(h,"L",-1)
    straight = Matrix.Identity(4)
    turns = {}
    for i in range(3):
        bone = "grip%d.L" % i
        straight = straight @ around(V(h.joints[bone][0]),h.bend[bone])
        turns[bone] = straight.inverted() @ lift @ straight

    keys = []
    for o,bone in h.parts:
        if bone not in turns:
            continue
        if "finger0." not in o.name:
            if "joint" not in o.name or (sum((v.co for v in o.data.vertices),V())/len(o.data.vertices)-pivot).dot(shift.normalized())<-.018:
                continue
        o.shape_key_add(name="rigid")
        k = o.shape_key_add(name="answer")
        for p in k.data:
            p.co = turns[bone]@p.co
        k.value = 0
        keys.append(k)
    return keys


def word():
    data = bpy.data.curves.new("ITEM", "FONT")
    data.body, data.align_x, data.align_y, data.size = "ITEM", "CENTER", "CENTER", .043
    data.offset = .001
    data.materials.append(kit.flat("alert", (1,.34,.001), True))
    o = bpy.data.objects.new("ITEM",data)
    bpy.context.collection.objects.link(o)
    o.visible_shadow = False
    return o


def main():
    out,_,half,want = parse(sys.argv)
    b = Board("306")
    B,C,CA,CB,D,DA,E,F,G = [b.C["306"+i] for i in ("b","c","ca","cb","d","da","e","f","g")]
    sc = kit.stage(night=harbour.LOOK["sunrise"])
    if half:
        sc.render.resolution_percentage = 50
    pier()
    cam = kit.camera((0,-4,1),(0,0,1))
    cam.data.clip_end,cam.data.clip_start = 1600,.002
    kit.box("wall",(-1.72,.41),(-.95,-.43),(-.06,.86),things.T("wall","#a99c9a","#686279"))
    kit.box("cap",(-1.73,.42),(-.96,-.42),(.85,.91),things.T("icing","#fff6f0","#acc7e6"),.005)
    mug(False).location = (-1.38,-.72,.91)
    box = carton()
    h, dad, pho = rtv02.build(), tiebi.build(), phoboman.build()
    rtv02.crisp(h)
    taps = index_lift(h)
    for k in taps:
        k.keyframe_insert("value",frame=G-1)
    moods(dad.face)
    label = paper(things.stick(dad,"ITEM",.287,z=1.325,back=True))
    label.shape_key_add(name="flat")
    peel = label.shape_key_add(name="corner")
    for v in peel.data:
        k = max(0,(v.co.z-1.29-v.co.x)*4.7)
        v.co.y += .10*k*k
        v.co.x += .048*k*k
    peel.value = 0
    alert = word()
    cyan_dot = kit.flat("blue pin",(.02,1.15,2),True)
    spark = [kit.mesh("pin",kit.ball((0,0,0),(1,1,1)),cyan_dot) for i in range(3)]
    for o in spark:
        o.visible_shadow = False
    things.give(pho,mug(),"R","fist",(-.08,0,-.06))
    things.give(pho,lunchlady.ladle(),"L","fist",(0,0,-.12))
    chase = Stroll(pho,(-1.7,-1.34,0),(3,-1.34,0),E-3,1.55,t0=1.6,quiet=.63)
    # Interior insert, at human scale so that the lens clears the back wall.
    origin = V((27,0,0))
    brown = things.T("kraft","#c27f48","#7c3d27")
    for name,x,y,z in (("back",(25,29),(1,1.1),(0,2.4)),
                       ("floor",(25,29),(-2,1.1),(-.08,0)),
                       ("lid",(25,29),(-1.5,1.1),(2.28,2.36))):
        kit.box(name,x,y,z,brown,0)
    for x in (25.28,28.72):
        kit.box("side",(x-.04,x+.04),(-1.5,1.1),(0,2.4),brown,0)
    kit.box("crack",(26.65,27.48),(-.22,-.207),(2.27,2.278),cyan_dot,0)
    kit.clean_light()
    for f in span(want,b.stop):
        u, now = b.along(f), b.cut(f)[3:]
        pick = ease(f,38,70)
        replace = ease(f,CB+14,D-23)
        opening = ease(f,12,26)*(1-ease(f,D+61,DA+3))
        flaps(box,f,opening)
        bent = ease(f,1,25)*(1-pick)+replace*(1-ease(f,DA+46,DA+84))
        wrestle = ease(f,CB+21,CB+48)*(1-ease(f,D-45,D-24))
        tremble = .035*math.sin(f*.76)*wrestle
        lift = ease(f,B+18,B+55)*(1-ease(f,C+10,C+26))
        peel.value = lift
        peel.keyframe_insert("value",frame=f)
        change = ease(f,C+6,C+31)
        blue = 1-.5*change+.5*ease(f,CA-3,CA+5)-.93*ease(f,CA+44,CB+6)-.07*ease(f,D+22,D+56)
        cyan(h,f,max(0,blue))
        if E <= f < F:
            a,r,at,turn = chase.at(f)
            for s,k in ((1,"L"),(-1,"R")):
                hands.shape(pho,k,held=1)
                a = motion.touch(pho,f,a,r,k,(s*.32,-.32,.68+.045*math.sin(f*.41+s)),1,(0,-1,.1),(s,.45,-1),palm=(-s,0,0))
            pho.face.set(f,afraid=1)
            put(pho,f,a,r,at,turn)
        else:
            key(pho.rig,f,location=(0,0,-14))
        home = BASE+UP*.031
        tiny = home.lerp(LEFT,pick).lerp(home+UP*.346,replace)+UP*(tremble-.346*min(1,max(0,(f-D+19)/7)**2))
        small = .14
        turn = math.pi*ease(f,46,B-4)*(1-ease(f,D-25,D+2))
        if now == "f":
            tiny, turn, small = origin,0,1
        elif (f<13 or DA<=f<F or f>=G):
            tiny = V((0,0,-15))
        a = motion.idle(dad,f,f/24)
        startle = ease(f,D-25,D-18)*(1-ease(f,D-11,D+6))
        raise_arms = 1-ease(f,41,67)+ease(f,F,F+27)+startle*.56
        a["head"] = X(-.37*raise_arms-.17*math.sin(f*.094)) @ Yt(.12*math.sin(f*.064))
        dad.bend["beret"] = Yt(-.27*ease(f,CB,D-6)*(1-ease(f,D+13,D+35)))
        for s,k in ((1,"L"),(-1,"R")):
            hands.shape(dad,k,open=raise_arms)
            a = motion.touch(dad,f,a,V(),k,(s*.31,-.34,1.99),raise_arms,(s*.4,-.23,1),(s,-.28,-.45),palm=(0,-1,.1))
        put(dad,f,a,V(),tiny,turn,small)
        # One upturned hand comes beneath him. Its mate first helps, then fights it.
        bend = .205*bent
        a,r = dict(h.hang),V((0,0,-.163*bent+tremble))
        a.update(motion.planted(h,r))
        a["spine"],a["chest"] = X(bend),X(bend)
        a["head"] = X(.35+.16*bent) @ Zt(-.16+.1*math.sin(.06*f))
        if now == "ca":
            a["head"] = X(.025+.05*u)
        carry = ease(f,DA+40,DA+84)
        base = BASE.lerp(V((0,-.64,1.23)),1-ease(f,1,13)+carry)
        root, yaw = V(),0
        lid = base+V((.018,-.073,.33))
        pulse = 0
        if E <= f < F:
            a,r,distance = measured_walk(h,f,[(E+10*i,E+10*(i+1)) for i in range(5)])
            root,yaw = V((distance,0,0)),math.pi/2
            base = r+V((0,-.62,1.22))
            a["head"] = X(.17)
        if f >= G:
            base = V((0,-.62,1.22))
            lid = base+V((.044,-.066,.33))
            # reply.mp3 has exactly 24 frames of room tone before the impact.
            for t in (G+58,G+74):
                pulse += ease(f,t-5,t)*(1-ease(f,t,t+5))
            for k in taps:
                k.value = 1-pulse
                k.keyframe_insert("value",frame=f)
        key(box,f,location=root+Zt(yaw)@base,rotation_euler=(0,0,yaw))
        if f < E and f < DA+54:
            palm = LEFT.lerp(home,replace)+UP*tremble
            palm.x -= .34*(1-ease(f,51,70))+.493*ease(f,D-25,D-8)
            palm.z += .346*replace-.205*ease(f,36,49)*(1-ease(f,62,70))
            palm.y += .096
            a = metal(h,f,a,r,"R",palm,(.42,-1,0),(0,0,1))
            a = cargo(h,f,a,r,"R",base,1-ease(f,12,25)+ease(f,D+32,DA+52))
            p = tiny+V((.013-.009*lift,-.026-.023*lift,.187+.018*lift))
            p += V((.27,-.015,.09))*(1-ease(f,B+1,B+29)+ease(f,C+44,CA+3))
            a = metal(h,f,a,r,"L",p,(-.87,.05,-.56),(0,1,0),index=True)
            if f < B:
                a = metal(h,f,a,r,"L",home.lerp(LEFT,pick)+V((.012+.15*(1-ease(f,26,38)),-.009,.193)),(-.57,-.2,-1),(0,1,0),-1,index=True)
                a = cargo(h,f,a,r,"L",base,1-ease(f,16,30))
            if CB <= f < D:
                wrist = palm+V((-.052,.058,.068))
                a = metal(h,f,a,r,"L",wrist,(-1,-.28,-.19),(0,.2,-1),.26,wrestle)
            if f>=D-23:
                p = home+V((.014-.023*ease(f,D+11,D+34),0,.265+.086*(1-ease(f,D-13,D+9)+ease(f,D+37,D+52))))
                a = metal(h,f,a,r,"L",p,(-.61,-.3,-1),(0,1,0),-1,ease(f,D-23,D),index=True)
            if f>=D+43:
                a = metal(h,f,a,r,"L",lid,(-.8,-.4,-.72),(0,-.48,1),-1,ease(f,D+43,DA),index=True)
                a = cargo(h,f,a,r,"L",base,ease(f,DA+26,DA+50))
        else:
            for k in "LR":
                a = cargo(h,f,a,r,k,base)
            if f>=G:
                a = metal(h,f,a,r,"L",lid,(-.77,-.32,-.66),(0,-.68,1),index=True)
        M,W = put(h,f,a,r,root,yaw)
        visor = W@M["head"]@h.rest["head"].inverted()
        center = visor@V((0,-.287,rtv02.Z(114)))
        key(alert,f,location=center,rotation_euler=(visor.to_quaternion()@X(math.pi/2)).to_euler(),
            scale=((1 if CA+3 <= f < CB-8 else 0),)*3)
        dot = lid
        size = .026*ease(f,DA-2,DA+8)*(1-ease(f,DA+20,DA+29))
        if now=="f":
            dot,size = origin+V((.25,-.21,2.254)),.041+.01*math.sin(f*.3)
        elif now=="g":
            size = .011*pulse
        for o,scale in zip(spark,((1,1,1),(4,.17,.17),(.17,.17,4))):
            key(o,f,location=dot,scale=tuple(size*q for q in scale))
        if now=="a":
            if f<29:
                shot(cam,f,(1.13,-2.61,1.54),(0,-.59,1.33),48)
            elif f<39:
                shot(cam,f,(-.095,-.838,1.132),(0,-.685,1.177),22)
            else:
                shot(cam,f,(-.35,-1.68,1.68),home.lerp(LEFT,pick)+UP*.15,59)
        elif now in ("b","c"):
            shot(cam,f,(-.16,-1.235,1.582),LEFT+UP*.195,54+9*ease(f,B,C+6))
        elif now=="ca":
            q = visor.to_quaternion()
            shot(cam,f,center+q@V((0,-.483,.018)),center,41+4*u)
        elif now=="cb":
            shot(cam,f,(-1.01,-2.12,2.14),(-.09,-.48,1.54),40+4*u)
        elif now=="d" and f < DA-20:
            shot(cam,f,(.16,-1.07,1.51),home+UP*.216,46+5*u)
        elif now in ("d","da"):
            u = ease(f,DA-20,E)
            shot(cam,f,(.81,-2.44-1.68*u,1.69),(0,-.55,1.27+.20*u),51)
        elif now=="e":
            shot(cam,f,(root.x-.45,-6.23,1.53),(root.x-1,-.34,1.1),41)
        elif now=="f":
            shot(cam,f,origin+V((0,-2.48,1.44)),origin+V((0,0,1.60)),29+2*u)
        else:
            shot(cam,f,(-.054,-1.16,1.709),lid+UP*.049,50+5*u)
    dad.face.set(1,smile=1)
    dad.face.set(C,smile=.5,sad=0)
    dad.face.set(C+36,smile=0,sad=.84)
    for f in (34,D+25,F+39):
        motion.blink(dad.face,f)
    b.speak({"F":pho,"M":dad})
    jumps(cam,cam.data)
    render(out,b.stop,b.sounds,want)


if __name__ == "__main__":
    main()
