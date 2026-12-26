"""One finger. Work at human scale inside the carton, then return to the pier."""
import math,sys
from pathlib import Path
FILM=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(FILM),str(FILM/'scenes')]
import kit, hands, motion, things
from mathutils import Vector as V
from sets import harbour
from heroes import tiebi, rtv02
from s07_people import tips
from s304_merge import metal
from s308_soup import label, marked, band, squat, lifeline, fingertip, hanging
from three_common import Board, carton, flaps, pier, item
from scene import shot, key, ease, jumps, render, lerp
from two_common import parse, span, put, where, stand, reach, X, Zt, moods

out,part,half,want=parse(sys.argv,('inside','outside'))
inside=part=='inside'
b=Board('307a','307ca') if inside else Board('307d','307f')
s=kit.stage(bg='#5d2b24') if inside else kit.stage(night=harbour.LOOK['sunrise'])
if half: s.render.resolution_percentage=50
cam=kit.camera((0,-4,2),(0,0,1.3))
cam.data.clip_end=1600
frames=span(want,b.stop)
if inside:
    kit.sun((.24,.88,-.38))
    brown=things.T('kraft','#c27f48','#7c3d27')
    ochre=things.T('edge','#f0b976','#a05836')
    kit.box('back',(-2,2),(1,1.1),(0,2.4),brown)
    kit.box('floor',(-2,2),(-2,1.1),(-.08,0),ochre)
    for side in (-1,1):
        kit.box('wall',(side*1.72-.04,side*1.72+.04),(-1.5,1.1),(0,2.4),brown)
        kit.box('fold',(-1.72,1.72),(side*.7-.62,side*.7+.62),(2.28,2.34),brown).visible_shadow=False
    kit.box('light leak',(-2,2),(-.1,.1),(2.35,2.36),kit.flat('light',(.8,1,1.4),True))
    # A folded mustard shirt in the hands, pale vest on the hero.
    tiebi.SHIRT=kit.hexc('#ffefdc')
    dad=tiebi.build()
    moods(dad.face)
    def folded():
        gold=things.T('shirtFold','#e4a927','#a46d18')
        kit.slab('mustard shirt',[(-.18,-.34),(-.17,.03),(-.275,-.08),(-.34,.01),(-.215,.13),
                                  (-.085,.15),(0,.105),(.085,.15),(.215,.13),(.34,.01),(.275,-.08),
                                  (.17,.03),(.18,-.34),(.08,-.32),(-.09,-.36)],(-.022,.025),gold,.004)
        kit.slab('collar',[(-.095,.139),(-.07,.19),(.07,.19),(.095,.139),(0,.1)],(-.03,.024),gold,.003)
    cloth=things.make('shirt',folded)
    tag=item(.285)
    steel=things.T('joint','#d2d7e3','#787486')
    glow=kit.flat('signal',(.01,.85,1.8),True)
    def finger():
        from sets.home import solid, inked
        inked('tip',solid([(0,.08),(.035,.14),(.10,.19),(.46,.19),(.5,.17)],32),steel,.008)
        inked('seam',solid([(.45,.193),(.479,.193)],32),glow,.002)
        inked('knuckle',solid([(.49,.16),(.51,.21),(1.4,.21)],32),steel,.009)
    digit=things.make('finger',finger)
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f),b.along(f)
        lower=ease(f,93,136)
        stick=ease(f,151,183)
        peel=ease(f,19,53)
        hand=V((.47,-.45,2.74-1.47*lower))
        key(digit,f,location=hand)
        cloth_pos=V((-.08,-.42,1.27-1.8*ease(f,37,67)))
        key(cloth,f,location=cloth_pos,rotation_euler=(.06*peel,0,0))
        pos=V((-.08,-.45,1.28)).lerp(V((.08,-.46,1.30)),peel)
        pos=pos.lerp(hand+V((0,-.196,.20)),stick)
        key(tag,f,location=pos,rotation_euler=(0,.13*math.sin(math.pi*peel),0))
        a,r=stand(dad,f,where((0,0,0),0),pos.lerp(hand,ease(f,45,79)))
        for k,sign in [('L',1),('R',-1)]:
            p=pos+V((sign*.134,-.012,0))
            if k=='R': p=p.lerp(cloth_pos+V((-.20,-.03,0)),1-ease(f,26,43))
            way=V((-.6*sign,-.8,.12)).normalized()
            a=reach(dad,f,a,r,where((0,0,0),0),k,p+.03*way,1,way,(-sign,.12,.1))
            hands.shape(dad,k,hold=.85)
        put(dad,f,a,r,(0,0,0),0)
        if n=='307a':
            shot(cam,f,(.25,-2.14+.15*u,1.74),(0,-.25,1.45),41)
        elif n=='307b':
            shot(cam,f,(.57,-2.04,1.47),(.03,-.12,1.55),43)
        elif n=='307c':
            shot(cam,f,(.25,-2.21,1.53),(.22,-.2,1.73-.14*u),39)
        else:
            shot(cam,f,(.30,-1.78+.12*u,1.68),(.29+.10*u,-.52,1.47),46)
    dad.face.set(1,smile=0)
    dad.face.set(119,smile=.6)
    motion.blink(dad.face,68)
    b.speak({'M':dad})
    jumps(cam,cam.data,dad.rig)
else:
    pier()
    dad=tiebi.build()
    bot=rtv02.build()
    rtv02.crisp(bot)
    case=carton()
    tag,strip=label(),band(.046)
    centre=V((6,0,0))
    kit.clean_light()
    for f in frames:
        n,u=b.cut(f),b.along(f)
        down=ease(f,83,128)
        lift=ease(f,132,161)
        a,r=squat(bot,f,.48*down+.22*(down-lift),0,.47*down)
        case.location=(6,-.70,.004)
        flaps(case,f,ease(f,91,117))
        point=V((.16+.48*ease(f,2,68),-.59,1.26+.54*ease(f,12,74)-.65*down))
        a=metal(bot,f,a,r,"L",point,(0,-.1,1),(-.2,-1,0),-1)
        cross=ease(f,155,187)
        p=V((6-.83*cross,-.72,.035+.515*lift+.06*math.sin(math.pi*cross)))
        a=lifeline(bot,f,a,r,p-centre+V((0,0,.62*(1-ease(f,108,130)))),1-ease(f,86,111))
        a["head"]=Zt(.64-1.03*down) @ X(.40+.09*down)
        M,W=put(bot,f,a,r,centre,0)
        marked(bot,M,W,f,tag,strip)
        tip=fingertip(M,W)
        hold=ease(f,120,131)
        p=p.lerp(tip-V((0,.025,.285)),hold)
        body=where(p,0,.14)
        a,r=stand(dad,f,body,tip)
        a=hanging(dad,f,a,r,body,tip,hold,math.sin(cross*math.pi)+.35*lift)
        put(dad,f,a,r,p,0,.14)
        if n=='307d':
            pt=V(tag.location)
            shot(cam,f,pt+V((-.16,-.6,.1)),pt,54)
        elif n=='307e':
            shot(cam,f,(6.6,-3.23+.46*u,1.71),(6.25,-.16,1.59),49)
        else:
            shot(cam,f,(5.65,-2.32,1.31-.62*lift),p+V((0,.01,.19)),50)
    jumps(cam,cam.data,bot.rig,dad.rig)
render(out,b.stop,b.sounds,want)
