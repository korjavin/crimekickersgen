"""The relay. Cross the line, take the orange carton, four unchallenged steps."""
import math
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import bpy
import hands, kit, motion, things
from heroes import rtv02, phoboman
from mathutils import Vector as V
from s301_tea import thermos
from s304_merge import cargo, metal, cyan
from scene import key, jumps, ease, shot, render, lerp
from sets import harbour
from three_common import Board, carton, pier, mug
from two_common import X, Yt, Zt, parse, put, span, stand, where

HALF = math.pi / 2
SIDES = ((1,"L"),(-1,"R"))


def measured_walk(h, f, times, stride=.55):
    """Footfalls timed to the count. Keep the planted boot fixed, solve the knee."""
    legs, front = {}, {}
    for s,k in SIDES:
        y = 0
        for i,(start, end) in enumerate(times):
            if (i%2 == 0) == (s == 1) and start <= f:
                t = ease(f,start,end)
                y += ((i+1)*stride-y)*t
                legs[k] = .138*math.sin(math.pi*t)
        front[k] = y
    pos = sum(front.values())*.5
    a = dict(h.hang)
    shift = (legs.get("L",0)-legs.get("R",0))/.138
    r = V((-.048*shift,-pos,-.066+.039*abs(shift)))
    for s,k in SIDES:
        hip, knee, foot = (V(h.joints[b+"."+k][0]) for b in ("thigh","shin","foot"))
        target = foot + V((s*.014,-front[k],legs.get(k,0)))
        a["thigh."+k],a["shin."+k] = kit.reach(hip+r,target,(knee-hip).length,(foot-knee).length,(s*.15,-1,0))
        a["foot."+k] = X(-.11*abs(shift) if legs.get(k,0)>.04 else 0)
    a["chest"] = Yt(-.055*shift) @ X(.05)
    r.y = 0
    return a, r, pos


def tea(pho, f, start, pos):
    back = ease(f,start,start+12)*(1-ease(f,start+34,start+60))
    offer = ease(f,start+53,start+89)
    spot = V(pos)
    a,r = stand(pho,f,where(spot,.43),(pos[0]+1.8,pos[1],1.85),-.22*back+.09*offer,much=.53)
    r.x -= .055*back
    for s,k in SIDES:
        hands.shape(pho,k,held=1)
        a = motion.touch(pho,f,a,r,k,(s*(.24+.10*back),-.29-.12*offer,.55+.22*offer+.16*back),
                         1,(0,-1,.1),(s,.45,-1),palm=(-s,0,0))
    pho.face.set(f,afraid=back,happy=offer,slosh=.45*math.sin((f-start)*.25)*back)
    return put(pho,f,a,r,spot,.43)


def main():
    out,_,half,want = parse(sys.argv)
    b = Board("305")
    scene = kit.stage(night=harbour.LOOK["sunrise"])
    if half:
        scene.render.resolution_percentage = 50
    pier()
    cam = kit.camera((0,-5,1),(0,0,1))
    cam.data.clip_end = 1600
    hero, giver, last = (rtv02.build() for i in range(3))
    steel = [o for h in (hero,giver,last) for o in h.rig.children if o.type=="MESH"]
    kit.clean_light("steel",steel,steel)
    box = carton()
    pho = phoboman.build()
    cups = []
    for s,k in SIDES:
        cup = mug(k=="R")
        handle = bpy.data.objects.new("handle",None)
        bpy.context.collection.objects.link(handle)
        cup.parent = handle
        cup.rotation_euler.z = math.pi if s>0 else 0
        cup.location = (s*.081,0,-.06)
        things.give(pho,handle,k,"fist")
        cups.append((s,k,handle,cup))
    thermos().location = (-1.9,-1.34,.17)
    B,C,D,E,F = [b.C['305'+i] for i in "bcdef"]
    times = [(C+i,C+j) for i,j in [(0,13),(13,26),(26,39),(41,55),(69,84),(84,99),(99,113),(113,128)]]
    for i,(_,end) in enumerate(times[:4]):
        x, y = 3.8-.55*(i+1), -.91-.26*(-1)**i
        o = kit.mesh("heel",kit.ball((0,0,0),(.265,.175,.006)),kit.flat("heel",kit.hexc("#99a1c0")))
        o.location = (x,y,.001)
        key(o,end-1,hide_render=True)
        key(o,end,hide_render=False)
    kit.clean_light()
    for f in span(want,b.stop):
        u, now = b.along(f), b.cut(f)[3:]
        cyan(hero,f)
        if f < E:
            key(pho.rig,f,location=(0,0,-8))
        else:
            M,W = tea(pho,f,E,(-1.95,-.75,0))
            for s,k,handle,cup in cups:
                # The two handles stay inside the fists, cups remain upright.
                q = (W@M["hand."+k]).to_quaternion() @ handle.matrix_basis.to_quaternion()
                up = q.inverted()@V((0,0,1))
                adjust = V((0,0,1)).rotation_difference(up)
                key(cup,f,location=adjust@V((s*.081,0,-.06)),
                    rotation_euler=(adjust@Zt(math.pi if s>0 else 0)).to_euler())
        if f < B:
            skid = ease(f,3,33)
            gathered = ease(f,34,72)
            wobble = skid*(1-gathered)
            a = dict(hero.hang)
            r = V((-.23*wobble,0,-.18*wobble))
            a.update(motion.planted(hero,r,.25*wobble))
            a["spine"] = Yt(-.47*wobble)
            a["chest"] = Yt(-.6*wobble)
            a["head"] = Zt(-.51+.98*gathered) @ X(.53*wobble)
            for s,k in SIDES:
                z = 1.4+.42*s*math.sin(.25*f)
                a = metal(hero,f,a,r,k,(s*1.14,-.24,z),(s,-.2,.7*s*math.sin(f*.25)),(0,-1,0),-.9,1-gathered*.78)
            spot = V((.94+1.18*skid,-.61-1.11*skid+.44*gathered,0))
            turn = .07+.51*skid
            if f>77:
                a,r,dist = measured_walk(hero,f,[(78,92),(92,106),(106,120)])
                spot += V((1.21,.20,0))*dist
                turn += 1.14*ease(f,77,91)
                a["head"] = Zt(.62)
                turn += 2.99*ease(f,100,121)
                spot.x += .28*ease(f,90,104)-.265*ease(f,106,121)
                spot.y += 1.585*ease(f,95,121)
                for k in "LR":
                    a = cargo(hero,f,a,r,k,r+V((0,-.63,1.21)),ease(f,B-11,B+7))
            put(hero,f,a,r,spot,turn)
        else:
            a,r,dist = measured_walk(hero,f,times)
            x = 3.8-dist
            y = -.91+1.49*(1-ease(f,B+51,B+95))
            turn = -HALF+.61*ease(f,B+49,B+67)*(1-ease(f,B+68,B+94))
            turn += .68*ease(f,D-6,D+17)
            spot = (x,y,0)
            laugh = ease(f,D,D+11)*(1-ease(f,D+16,D+27))
            r.z += .06*laugh+.012*math.sin(f*.14)
            a["head"] = Zt(.37*math.sin(u*math.pi)+.45*ease(f,D,D+16)-.94*ease(f,E-6,E+21)) @ X(.25-.56*laugh)
            base = r+V((0,-.63,1.21+.08*ease(f,B+23,B+43)))
            mouth = ease(f,D+16,D+26)*(1-ease(f,E-3,E+15))
            wave = ease(f,E-2,E+14)*(1-ease(f,F-15,F+9))
            for s,k in SIDES:
                a = cargo(hero,f,a,r,k,base,ease(f,B-11,B+7))
                if k=="L":
                    a = metal(hero,f,a,r,k,(.035,-.368,1.787),(-1,.03,.04),(0,1,0),-.84,mouth)
                    a = metal(hero,f,a,r,k,(.56+.11*math.sin(f*.32),-.54,1.779),(.51*math.sin(f*.32),0,1),(0,-1,0),-.98,wave)
            _,W = put(hero,f,a,r,spot,turn)
            boxpos = W@base
            key(box,f,location=boxpos,rotation_euler=(0,0,turn))
        for carrier,xx in ((giver,2.50),(last,5.63)):
            if f < 78 or f >= E:
                key(carrier.rig,f,location=(0,0,-9))
                if f<78:
                    key(box,f,location=(0,0,-9))
                continue
            if f < B:
                boxpos = V((3.17,.58,1.144))
                key(box,f,location=boxpos,rotation_euler=(0,0,-HALF))
            a,r = dict(carrier.hang),V((0,0,-.06))
            a.update(motion.planted(carrier,r))
            a["head"] = X(.25) @ Zt((-.94 if carrier is giver else .57)*ease(f,B+50,B+96))
            for s,k in SIDES:
                a = metal(carrier,f,a,r,k,(s*.31,-.71,1.26),(0,-1,0),(0,0,1))
                if carrier is giver:
                    a = metal(carrier,f,a,r,k,(s*.365,-.44,.975),(0,-1,0),(0,0,1))

                    p = where((xx,.58,0),HALF).inverted()@boxpos
                    a = metal(carrier,f,a,r,k,p+V((s*.115,.025,0)),(-s*.16,-1,0),(0,0,1),-.97,1-ease(f,B+17,B+41))
            put(carrier,f,a,r,(xx,.58,0),HALF if carrier is giver else -HALF)
        if now=="a":
            if f < 78:
                shot(cam,f,(1,-6.8,3.8),(1.4+1.77*u,-1.23,.97),39)
            else:
                shot(cam,f,(4.1,-7,3.63),(4,.1,1.09),43)
        elif now=="b":
            if f < B+33:
                shot(cam,f,(3.12,-2.61,1.41),(3.15,.59,1.37),58)
            else:
                shot(cam,f,(4.1,-7,2.96),(4,.1,1.09),47)
        elif now=="c":
            shot(cam,f,(x-2.85,-6.3,3.55),(x+1.12,-.52,1.07),41)
        elif now=="d":
            shot(cam,f,(x-2.19,-3.66,1.76),(x,-1.12,1.7),54)
        elif now=="e":
            shot(cam,f,(-1.81,-5.51,1.42),(-1.1,-1,1.19),44)
        else:
            shot(cam,f,(-.85,-3.21,1.31),(-1.55,-.98,1.02),45+6*u)
    motion.blink(pho.face,E+34)
    b.speak({"F":pho})
    jumps(cam,cam.data)
    render(out,b.stop,b.sounds,want)


if __name__ == "__main__":
    main()
