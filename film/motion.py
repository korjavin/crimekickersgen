"""Motions shared by every two-legged hero."""
import math

import hands
from kit import reach, smoothstep as ease  # noqa: F401  (ease is used by scenes)
from mathutils import Quaternion, Vector


def idle(hero, frame, t, lean=0.0):
    """Standing: arms down, slow breathing. Returns the aims for Hero.pose()."""
    b = math.sin(t * 1.6) * .012
    a = {"spine": (0, -lean, 1), "chest": (0, -lean - b, 1), "neck": (0, -.05, 1), "head": (0, 0, 1)}
    for s, k in ((1, "L"), (-1, "R")):
        a["arm." + k] = (s * (.13 + b), .03, -1)
        a["fore." + k] = (s * .05, -.16, -1)
        a["hand." + k] = (s * .02, -.12, -1)
        a["thigh." + k], a["shin." + k], a["foot." + k] = (s * .02, -.02, -1), (s * .01, .06, -1), (s * .1, -1, -.12)
        if hasattr(hero, "grids"):
            a = wrist(hero, a, k, a["hand." + k], (-s, .45, 0))
    return a


def wrist(hero, aims, side, way, palm):
    """Point a jointed hand `way` with its palm to `palm`; the forearm takes over most of the twist, as a real one does."""
    hand = hands.turned(hero, side, way, palm)
    J, b = hero.joints["fore." + side], aims["fore." + side]
    q = b if isinstance(b, Quaternion) else (Vector(J[1]) - Vector(J[0])).rotation_difference(Vector(b))
    axis = (q @ (Vector(J[1]) - Vector(J[0]))).normalized()
    rel = hand @ q.inverted()
    twist = 2 * math.atan2(Vector((rel.x, rel.y, rel.z)).dot(axis), rel.w)
    twist = (twist + math.pi) % (2 * math.pi) - math.pi
    return {**aims, "fore." + side: Quaternion(axis, twist * .6) @ q, "hand." + side: hand}


def walk(hero, frame, phase, stride=.62, lift=.11, swing=.42, bounce=.022):
    """One frame of a walk on the spot; phase 1.0 = one full cycle (two steps). Move the rig by 2 * stride per cycle."""
    J, tau = hero.joints, 2 * math.pi
    up, lo = ((Vector(J[b + ".L"][1]) - Vector(J[b + ".L"][0])).length for b in ("thigh", "shin"))
    ankle = J["foot.L"][0][2]
    hips = Vector(J["hips"][0])
    drop = J["thigh.L"][0][2] - ankle - (up + lo) * .985          # legs are never quite straight
    sway = math.sin(phase * tau) * .018
    root = Vector((sway, 0, -drop - bounce + bounce * -math.cos(phase * 2 * tau)))
    twist = math.sin(phase * tau + math.pi / 2) * .13
    aims = {"hips": Quaternion((0, 0, 1), -twist), "spine": (0, -.045, 1), "chest": Quaternion((0, 0, 1), twist) @ Quaternion((1, 0, 0), .05),
            "neck": (0, -.10, 1), "head": Quaternion((1, 0, 0), .015 * math.cos(phase * 2 * tau))}
    for s, k, off in ((1, "L", 0.0), (-1, "R", .5)):
        p = (phase + off) % 1
        if p < .5:                                                  # on the ground: slides back at walking speed
            u = p / .5
            y, z = -stride / 2 + stride * u, 0.0
            roll = .32 * max(0, 1 - u * 5) - 1.0 * max(0, (u - .62) / .38) ** 1.6
        else:                                                       # in the air
            u = (p - .5) / .5
            e = u * u * (3 - 2 * u)
            y, z = stride / 2 - stride * e, lift * math.sin(math.pi * u) ** 1.2
            roll = -1.0 * (1 - u) ** 2 + .32 * u ** 2
        z += .10 * max(0, -roll) ** 1.3                             # the heel rises over the toes
        q = Quaternion((0, 0, 1), -twist)
        joint = hips + root + q @ (Vector(J["thigh." + k][0]) - hips)
        foot = Vector((s * .085, hips.y + .03 + y, ankle + z))
        aims["thigh." + k], aims["shin." + k] = reach(joint, foot, up, lo)
        aims["foot." + k] = Vector((s * .10, -math.cos(roll), math.sin(roll) - .10))
        a = math.cos((phase + off) * tau) * swing                   # arms go against the legs
        aims["arm." + k] = Vector((s * .16, math.sin(a), -math.cos(a)))
        f = a - .22 - .25 * max(0, -a)
        aims["fore." + k] = Vector((s * .03, math.sin(f), -math.cos(f)))
        aims["hand." + k] = Vector((0, math.sin(f - .08), -math.cos(f - .08)))
    return aims, root


def mix(hero, one, two, w):
    """Blend two (aims, root) poses; w=0 is the first."""
    out = {}
    for b in {**one[0], **two[0]}:
        rest = Vector(hero.joints[b][1]) - Vector(hero.joints[b][0])
        a, c = (rest.rotation_difference(Vector(p[b])) if b in p and not isinstance(p[b], Quaternion) else p.get(b, Quaternion()) for p in (one[0], two[0]))
        out[b] = a.slerp(c, w)
    return out, Vector(one[1]).lerp(Vector(two[1]), w)


def planted(hero, root, apart=0.0, knees=(0, -1, 0)):
    """Legs for a body moved by `root` while the feet stay where they stand: crouching, bending, leaning. apart: metres each foot moves out."""
    J, out, root = hero.joints, {}, Vector(root)
    for s, k in ((1, "L"), (-1, "R")):
        hip, knee, foot = (Vector(J[b + k][0]) for b in ("thigh.", "shin.", "foot."))
        out["thigh." + k], out["shin." + k] = reach(hip + root, foot + Vector((s * apart, 0, 0)), (knee - hip).length, (foot - knee).length, Vector(knees) + Vector((s * .15, 0, 0)))
        out["foot." + k] = Quaternion()
    return out


def calm(hero, aims, amount):
    """Bring recorded arm gestures part of the way (0..1) down to hanging arms."""
    quiet = mix(hero, (aims, (0, 0, 0)), (idle(hero, 0, 0), (0, 0, 0)), amount)[0]
    return {b: quiet[b] if b[:-1] in ("arm.", "fore.", "hand.") else a for b, a in aims.items()}


SOUNDS = {**dict.fromkeys("aiy", "a"), **dict.fromkeys("ecdgknsthrzxjl", "e"), **dict.fromkeys("ouwq", "o")}


def speak(face, letters, start, fps=24):
    """Move the mouth to letters [[char, from, to], ...] that begin at frame `start`."""
    end = max((t for _, _, t in letters), default=0)
    for f in range(int(end * fps) + 4):
        t = f / fps
        amount = dict.fromkeys("aeo", 0.0)
        for ch, a, b in letters:
            k = SOUNDS.get(ch.lower())
            if k and a - .04 < t < b + .04:
                amount[k] = max(amount[k], (.45 if ch.lower() in "cdgknsthrzxjl" else 1) * math.sin(math.pi * (t - a + .04) / (b - a + .08)))
        top = max(sum(amount.values()), 1)
        face.set(start + f, **{k: v / top for k, v in amount.items()})


def blink(face, frame):
    for d, v in ((-2, 0), (0, 1), (1, 1), (4, 0)):
        face.set(frame + d, blink=v)


def touch(hero, frame, aims, root, side, point, amount=1.0, point_way=(0, -1, .1), pole=(0, .5, -1), palm=None):
    """Stretch one arm so that the fingertips come to `point` (hero's own space). amount 0..1 blends it in. Returns new aims.

    palm: where the palm faces, for heroes with jointed hands; their wrists never bend past WRIST."""
    M = hero.pose(frame, aims, root)
    J = hero.joints
    size = lambda b: (Vector(J[b + side][1]) - Vector(J[b + side][0])).length
    way = Vector(point_way).normalized()
    jointed = hasattr(hero, "grids")
    for _ in range(8):
        wrist_at = Vector(point) - way * size("hand.")
        up, low = reach(M["arm." + side].to_translation(), wrist_at, size("arm."), size("fore."), pole)
        over = low.angle(way) - WRIST
        if not jointed or over < .01:
            break
        way = Quaternion(way.cross(low).normalized(), over) @ way
    new = {**aims, "arm." + side: up, "fore." + side: low, "hand." + side: way}
    if jointed and palm:
        new = wrist(hero, new, side, way, palm)
    return mix(hero, (aims, root), (new, root), amount)[0]


WRIST = math.radians(50)
