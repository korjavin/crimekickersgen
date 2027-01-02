"""Card with the name of the film: [CARD="PART TWO"] blender -b --python scenes/s17_card.py -- <out dir> [title|end|title3|end3|title4|end4|510z|end7|end8] [half] [first-last | frame frame ...]
CARD is the lower line; without it this is the end card of film one. title and end: the two cards of film two, with their music; title3 and end3: film three. Part four uses music spanning multiple scenes in its board."""
import math, os, sys
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FILM), str(FILM / "scenes")]
import kit
from kit import hexc
from s09_common import parse, span
from scene import ease, jumps, key, render, shot
from sets.home import patches
from sets.vehicles import letters

CARDS = {"end8": ("END OF PART EIGHT", 72, []),
         "end7": ("END OF PART SEVEN", 72, []),
         "510z": ("END OF PART FIVE", 72, []),
         "title4": ("PART FOUR", 96, []), "end4": ("END OF PART FOUR", 120, []),
         "title": ("PART TWO", 96, [("board/music/two_title", 1, .55)]), "end": ("END OF PART TWO", 210, [("fx/ending_tail", 1, .55)]),
         "title3": ("PART THREE", 96, [("board/music/three_title", 1, .55)]), "end3": ("END OF PART THREE", 210, [("board/music/three_end", 1, .55, 211)])}
part = next((a for a in sys.argv if a in CARDS), None)
out, _, half, want = parse([a for a in sys.argv if a != part])
s = kit.stage(bg="#1d1238")
s.render.resolution_x, s.render.resolution_y = (1280, 720) if half else (1920, 1080)
cam = kit.camera((0, -10, 0), (0, 0, 0), 36)                               # 10 m wide, 5.6 m high at y 0
F = lambda n, c: kit.flat("card." + n, hexc(c), True)
low, STOP, sounds = CARDS.get(part) or (os.environ.get("CARD", "END OF PART ONE"), 100, [])
rays = patches("rays", [[(0, 3, 0), *((14 * math.cos(a + d), 3, 14 * math.sin(a + d)) for d in (0, math.pi / 14))] for a in (2 * math.pi * k / 14 for k in range(14))], F("ray", "#2c1b52"))
dots = patches("dots", [[(x + r * math.cos(b), 2.9, z + r * math.sin(b)) for b in (2 * math.pi * i / 14 for i in range(14))]
                        for i in range(-26, 27) for j in range(9) for x, z in [(i * .26 + .13 * (j % 2), -3.6 + j * .22)] for r in [.105 * (1 - j / 9)]], F("dot", "#5a2b63"))
for o in (rays, dots):
    o.visible_shadow = False
name = letters("card.name", "CRIME KICKERS", 4.3, "*#ffb52e", .02, None, .035)
end = letters("card.end", low, 7.6 * min(1, len(low) / 13), "*#fff3da", .02, None, .055)
for f in span(want, STOP):
    pop = lambda a: .6 + .4 * ease(f, a, a + 7) + .10 * math.sin(math.pi * ease(f, a + 2, a + 13))
    for o, z, a in ((name, 1.12, 5), (end, -.15, 1)):
        for p in (o, *(q for q in s.objects if q.name == o.name + ".ink")):
            key(p, f, location=(0, 0, z), scale=(pop(a) * (1 + .0004 * f),) * 3, hide_render=o is name and f < 5)
    key(rays, f, rotation_euler=(0, f * .0022, 0))
    shot(cam, f, (0, -10, 0), (0, 0, 0), 36)
jumps(cam, cam.data)
if part in ("end7", "end8") and not want:
    import draft_review
    Path(out).mkdir(parents=True, exist_ok=True)
    draft_review.review(out, "credits", list(range(1, STOP + 1)), {}, cam)
render(out, STOP, sounds, want)
