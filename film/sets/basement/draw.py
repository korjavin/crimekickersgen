"""The cheerful manual on the basement wall and the picture on the machine's screen: uv run --with pillow sets/basement/draw.py"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
K, W, H = 2, 1800, 1000
INK, PAPER, BLUE, RED, SUN, SKIN = "#231f26", "#f7efdc", "#1f55b5", "#d8302a", "#f2b01e", "#f3b06c"
im = Image.new("RGB", (W * K, H * K), PAPER)
d = ImageDraw.Draw(im)
S = lambda pts: [(x * K, y * K) for x, y in pts]


def poly(pts, fill, w=7):
    d.polygon(S(pts), fill=fill)
    line([*pts, pts[0]], w)


def line(pts, w=7, fill=INK):
    d.line(S(pts), fill=fill, width=w * K, joint="curve")
    for x, y in pts:
        r = w / 2
        d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill)


def oval(x, y, rx, ry, fill, w=7):
    d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=fill, outline=INK, width=w * K)


def rect(x0, y0, x1, y1, r, fill, w=7, edge=INK):
    d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=fill, outline=edge, width=w * K)


def arc(x, y, rx, ry, a, b, w=7, n=20):
    line([(x + rx * math.cos(math.radians(a + (b - a) * i / n)), y + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)], w)


def joy(x, y, side):
    for a in (-62, -38, -14):
        c, s = math.cos(math.radians(a)) * side, math.sin(math.radians(a))
        line([(x + c * 22, y + s * 22), (x + c * 62, y + s * 62)], 11, SUN)


def thumb(x, y, fill, k=1.0):
    rect(x - 34 * k, y - 26 * k, x + 34 * k, y + 40 * k, 16 * k, fill)
    for w, c in ((42, INK), (28, fill)):
        line([(x - 9 * k, y - 10 * k), (x - 4 * k, y - 62 * k)], int(w * k), c)
    for i in range(3):
        line([(x + 4 * k, y - 8 * k + i * 16 * k), (x + 28 * k, y - 8 * k + i * 16 * k)], 5)


def bust(x, y, cloth, arm=None, w=105):
    """Shoulders from y downward, one arm up with the thumb raised."""
    d.pieslice([(x - w) * K, y * K, (x + w) * K, (y + 260) * K], 180, 360, fill=cloth, outline=INK, width=7 * K)
    d.rectangle([(x - w + 7) * K, (y + 116) * K, (x + w - 7) * K, (y + 150) * K], fill=cloth)
    line([(x - w + 3, y + 128), (x - w + 3, y + 152), (x + w - 3, y + 152), (x + w - 3, y + 128)])
    rect(x + w - 16, y + 62, x + w + 42, y + 152, 20, arm or cloth)
    thumb(x + w + 14, y + 40, SKIN)


def face(x, y, eyes=True, r=62):
    rect(x - 22, y + 40, x + 22, y + 92, 10, SKIN)
    oval(x, y, r, r * 1.12, SKIN)
    if eyes:
        for s in (-1, 1):
            d.ellipse([(x + s * 23 - 7) * K, (y - 16) * K, (x + s * 23 + 7) * K, (y + 6) * K], fill=INK)
    d.chord([(x - 32) * K, (y - 6) * K, (x + 32) * K, (y + 46) * K], 0, 180, fill="#ffffff", outline=INK, width=6 * K)


def arrow(pts, tip):
    line(pts, 24, RED)
    x, y = tip
    d.polygon(S([(x - 74, y - 48), (x, y), (x - 74, y + 48)]), fill=RED)


for y0, y1 in ((36, 490), (510, 964)):
    rect(36, y0, W - 36, y1, 48, PAPER, 16, BLUE)

# Row one: the curly man and the man with the visor become one robot.
x, y = 270, 205
bust(x, 290, "#ffffff", SKIN)
face(x, y)
for a in range(-205, 30, 26):
    oval(x + 60 * math.cos(math.radians(a)), y - 22 + 52 * math.sin(math.radians(a)), 23, 22, "#8a4b26", 6)
d.ellipse([(x - 50) * K, (y - 62) * K, (x + 50) * K, (y - 22) * K], fill="#8a4b26")
line([(x - 52, 352), (x - 28, 412), (x, 366), (x + 28, 412), (x + 52, 352)], 16, "#1c2f7a")
joy(x + 100, 150, 1)
x = 690
for s in (-1, 1):
    line([(x + s * 60, 300), (x + s * 128, 178)], 26)
    line([(x + s * 62, 296), (x + s * 126, 182)], 13, "#8a8c99")
bust(x, 290, "#4b4658", "#4b4658")
face(x, y)
d.pieslice([(x - 72) * K, (y - 88) * K, (x + 72) * K, (y + 44) * K], 178, 362, fill=INK)
rect(x - 74, y - 34, x + 74, y + 10, 16, "#aab4c4")
line([(x - 44, y - 20), (x + 6, y - 20)], 7, "#ffffff")
line([(x - 66, 330), (x + 58, 436)], 13, "#8a5a30")
joy(x + 118, 150, 1)
arrow([(890, 180), (990, 180), (1036, 220), (1036, 262), (1200, 262)], (1262, 262))
line([(270, 459), (1006, 459), (1036, 430), (1036, 262)], 20, RED)
x, y = 1500, 175
bust(x, 300, "#dfe2e8", "#dfe2e8", 112)
rect(x - 170, 362, x - 106, 452, 20, "#dfe2e8")
thumb(x - 140, 340, "#ffffff")
thumb(x + 128, 340, "#ffffff")
line([(x, 76), (x, 96)], 9)
oval(x, 74, 13, 13, RED, 6)
rect(x - 24, 268, x + 24, 310, 6, "#aab0bb")
for s in (-1, 1):
    rect(x + s * 112 - 16, 150, x + s * 112 + 16, 214, 10, "#aab0bb")
rect(x - 106, 92, x + 106, 276, 58, "#f4f5f7")
rect(x - 78, 124, x + 78, 236, 36, "#25262e")
for s in (-1, 1):
    d.arc([(x + s * 34 - 17) * K, 158 * K, (x + s * 34 + 17) * K, 192 * K], 180, 360, fill=SUN, width=8 * K)
d.arc([(x - 32) * K, 178 * K, (x + 32) * K, 218 * K], 10, 170, fill=SUN, width=8 * K)
oval(x, 384, 24, 24, SUN, 6)
joy(x + 150, 130, 1)
joy(x - 150, 130, -1)

# Row two: the man with the beret and the man with the helmet go into the bin.
x, y = 270, 690
bust(x, 770, "#e8a41c", SKIN)
face(x, y)
d.pieslice([(x - 68) * K, (y - 78) * K, (x + 68) * K, (y + 40) * K], 180, 360, fill=INK)
tilt = lambda a: (x - 14 + 102 * math.cos(a) + 8 * math.sin(a), y - 70 + 46 * math.sin(a) - 12 * math.cos(a))
poly([tilt(i * math.pi / 30) for i in range(60)], "#262f63")
line([(x - 6, y - 118), (x - 2, y - 138)], 12)
line([(x - 26, 782), (x, 812), (x + 26, 782)], 7)
joy(x + 108, 640, 1)
x = 690
bust(x, 790, "#22306e", SKIN, 122)
oval(x, 690, 122, 116, "#d79a34")
for s in (-1, 1):
    oval(x + s * 122, 694, 24, 40, "#d79a34")
rect(x - 40, 556, x + 40, 590, 10, "#d79a34")
rect(x - 100, 796, x + 100, 830, 14, "#d79a34")
oval(x, 694, 86, 82, "#e8842a")
for s in (-1, 1):
    arc(x + s * 34, 690, 18, 18, 180, 360, 9)
    arc(x + s * 36, 650, 24, 12, 190, 350, 8)
arc(x, 712, 34, 26, 10, 170, 9)
joy(x + 150, 610, 1)
arrow([(930, 740), (1200, 740)], (1270, 740))
x = 1500
poly([(x - 124, 690), (x + 124, 690), (x + 98, 936), (x - 98, 936)], "#a9adb6")
for s in (-.6, -.2, .2, .6):
    line([(x + s * 112, 736), (x + s * 92, 904)], 11)
rect(x - 136, 672, x + 136, 710, 14, "#c9ccd3")
poly([(x - 128, 640), (x - 108, 594), (x + 96, 540), (x + 138, 566), (x + 134, 584)], "#c9ccd3")
arc(x - 8, 566, 40, 26, 170, 345, 13)
joy(x + 178, 610, 1)
joy(x - 178, 610, -1)
im.resize((W, H), Image.LANCZOS).save(HERE / "manual.png")

# The screen shows the picture that the storyboard fixed, unchanged.
Image.open(HERE.parents[1] / "board" / "who" / "S.png").convert("RGB").resize((1280, 720), Image.LANCZOS).save(HERE / "deal.png")
