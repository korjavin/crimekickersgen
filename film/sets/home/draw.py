"""Drawn pictures of the kitchen: python3 sets/home/draw.py (needs rsvg-convert). View from the window, painting, TV card, invitation, child's drawing."""
import math, random, subprocess
from pathlib import Path

OUT, INK = Path(__file__).parent, "#1c1512"


def save(name, w, h, body, defs=""):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'
    subprocess.run(["rsvg-convert", "-o", str(OUT / f"{name}.png")], input=svg.encode(), check=True)


poly = lambda pts, fill, sw=5, extra="": f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
rect = lambda x, y, w, h, fill, sw=5: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'
circle = lambda x, y, r, fill, sw=5: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'
line = lambda d, c=INK, w=6: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def view(name, sky, cloud, wall, shade, roof, glass, leaf, leaf2, wood):
    rnd = random.Random(4)
    b = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .3}" fill="{cloud}"/>' for x, y, r in ((300, 210, 240), (520, 260, 200), (1150, 160, 260), (1420, 220, 200)))
    for x, w, top in ((60, 420, 640), (480, 380, 560), (860, 460, 660), (1320, 330, 590)):           # houses across the street
        b += poly([(x - 20, top), (x + 50, top - 150), (x + w - 50, top - 150), (x + w + 20, top)], roof)
        b += rect(x + w * .7, top - 230, 54, 110, shade) + rect(x, top, w, 1800, wall)
        for i in range(3):
            for j in range(8):
                b += rect(x + 45 + i * (w - 70) / 3, top + 60 + j * 190, 62, 110, glass[(i * 2 + j + x // 100) % len(glass)], 4)
    for d, w in (("M1520 2400 L1500 1200 C1440 900 1500 700 1380 480 C1330 380 1200 330 1080 300", 34), ("M1420 620 C1250 560 1150 600 1020 540", 20), ("M90 2400 L100 1200 C130 900 60 700 180 420 C220 330 330 260 420 240", 30), ("M130 640 C240 560 300 560 400 520", 18)):
        b += line(d, INK, w + 10) + line(d, wood, w)
    for cx, cy, n in ((1080, 300, 10), (1250, 380, 12), (1400, 500, 12), (1030, 550, 9), (1200, 580, 8), (1500, 330, 10), (190, 400, 12), (420, 240, 9), (300, 320, 9), (390, 520, 8), (90, 560, 9), (1480, 800, 9)):
        for _ in range(n):
            x, y, r, a = cx + rnd.uniform(-110, 110), cy + rnd.uniform(-80, 80), rnd.uniform(24, 40), rnd.uniform(0, 180)
            b += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.0f}" ry="{r * .6:.0f}" transform="rotate({a:.0f} {x:.0f} {y:.0f})" fill="{rnd.choice((leaf, leaf2))}" stroke="{INK}" stroke-width="4"/>'
    half = lambda move: f'<g transform="{move}">{b}</g>'                     # twice, the second time mirrored, so that the ends meet
    save(name, 1600, 1200, f'<rect width="1600" height="1200" fill="{sky}"/>' + half("translate(0 90) scale(.5)") + half("translate(1600 90) scale(-.5 .5)"))


view("view_day", "#bfe0ee", "#fdf3d8", "#f6dcae", "#e0b98a", "#8fa0b8", ("#8fb0c4", "#a9c4d0"), "#c9c83c", "#9fae35", "#8a5a36")
view("view_evening", "#6a4a8c", "#c56a78", "#3d3560", "#322a50", "#2b2647", ("#ffc64f", "#2a2546", "#2a2546", "#2a2546"), "#6e6a34", "#4f5230", "#3a2638")

save("painting", 600, 720, '<rect width="600" height="720" fill="#f0dfbb"/><g>' + rect(70, 80, 460, 560, "#8fc0d8")
     + f'<g clip-path="url(#c)"><ellipse cx="250" cy="190" rx="140" ry="40" fill="#f4e8cc"/>' + poly([(0, 420), (160, 330), (330, 400), (600, 300), (600, 720), (0, 720)], "#7fa05a") + poly([(0, 520), (220, 450), (600, 540), (600, 720), (0, 720)], "#d9b04a")
     + poly([(0, 610), (330, 560), (600, 650), (600, 720), (0, 720)], "#a8763a") + rect(330, 230, 70, 180, "#e5b27c") + poly([(318, 232), (365, 170), (412, 232)], "#b5523a") + rect(250, 330, 90, 90, "#e9c08e") + poly([(236, 332), (294, 285), (352, 332)], "#b5523a")
     + "".join(circle(x, y, 34, "#4f7a3c") for x, y in ((190, 420), (440, 400), (490, 430))) + "</g></g>", '<clipPath id="c"><rect x="72" y="82" width="456" height="556"/></clipPath>')

logo = lambda x, y, s: f'<g transform="translate({x} {y}) scale({s})"><path d="M-470 -20 C-420 -190 330 -230 480 -70 C300 -170 -300 -160 -470 -20Z M470 40 C420 200 -330 240 -480 90 C-300 190 300 180 470 40Z" fill="#e8641c"/><text text-anchor="middle" y="50" font-family="Arial" font-weight="bold" font-style="italic" font-size="106" fill="#e8641c">GASTRODEFENSE</text></g>'
save("tv", 1200, 900, '<rect width="1200" height="900" fill="#fbeecb"/><rect y="640" width="1200" height="260" fill="#9cc4b2"/>' + logo(600, 270, .95)
     + line("M835 470 C815 640 770 700 700 720", INK, 34) + line("M835 470 C815 640 770 700 700 720", "#c9ccd2", 20) + poly([(400, 690), (800, 690), (760, 800), (690, 840), (510, 840), (440, 800)], "#ffffff", 8)
     + '<ellipse cx="600" cy="690" rx="200" ry="38" fill="#e8952c" stroke="#1c1512" stroke-width="8"/>' + "".join(line(f"M{x} 630 C{x - 40} 580 {x + 40} 550 {x} 490", "#ffffff", 14) for x in (520, 600, 680)))

save("invitation", 760, 900, '<rect width="760" height="900" fill="#f58a2c"/>'
     + "".join(f'<text x="380" y="{300 + i * 165}" text-anchor="middle" font-family="Comic Sans MS" font-weight="bold" font-style="italic" font-size="{s}" fill="{INK}">{t}</text>' for i, (t, s) in enumerate((("TOMORROW:", 102), ("FAMILY DAY.", 98), ("ROBOT DEMO", 94)))))

# ---- the girl's drawing: wax crayon = scribbled hatching inside a wobbly outline
rnd, clips = random.Random(8), []


def wax(d, c, box, gap=9, out=INK, w=6):
    """Shape `d` (path) scribbled full of colour c; box = (x, y, w, h) around it."""
    clips.append(f'<clipPath id="w{len(clips)}"><path d="{d}"/></clipPath>')
    x, y, bw, bh = box
    z, k, pts = 1, 0, []
    while k < bw + bh:
        a, e = (x + k, y), (x + k - bh, y + bh)
        pts += [a, e] if z > 0 else [e, a]
        k, z = k + gap + rnd.uniform(-2, 2), -z
    s = "M" + " L".join(f"{p:.0f} {q:.0f}" for p, q in pts)
    return f'<g clip-path="url(#w{len(clips) - 1})"><path d="{d}" fill="{c}" fill-opacity=".55"/>{line(s, c, gap * .62)}</g>' + line(d, out, w)


def R(x, y, w, h, c, **k): return wax(f"M{x} {y} L{x + w} {y + 3} L{x + w - 3} {y + h} L{x + 3} {y + h - 2}Z", c, (x, y, w, h), **k)
def O(x, y, r, c, ry=None, **k):
    q = ry or r
    return wax(f"M{x - r} {y} A{r} {q} 0 1 1 {x + r} {y} A{r} {q} 0 1 1 {x - r} {y}Z", c, (x - r, y - q, 2 * r, 2 * q), **k)
def P(pts, c, **k):
    xs, ys = zip(*pts)
    return wax("M" + " L".join(f"{a} {b}" for a, b in pts) + "Z", c, (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)), **k)
def arm(x, y, x2, y2, c): return line(f"M{x} {y} L{x2} {y2}", c, 13) + "".join(line(f"M{x2} {y2} l{dx} {dy}", INK, 6) for dx, dy in ((-20, 14), (0, 24), (20, 14)))
smile = lambda x, y, r: line(f"M{x - r} {y} Q{x} {y + r * 1.2} {x + r} {y}", INK, 7)
SKIN = "#f0a860"
b = '<rect width="1400" height="1050" fill="#f6eedd"/>'
for i, (ch, c) in enumerate(zip("CRIME KICKERS", ["#d92b2b", "#2b66d0", "#ef7d1a", "#3c9b3c", "#7b3fb0", "", "#d92b2b", "#2b66d0", "#f0b818", "#3c9b3c", "#ef7d1a", "#7b3fb0", "#2b66d0"])):
    if ch != " ":
        x, y = 165 + i * 90, 190 + (-1) ** i * 12
        b += f'<text x="{x}" y="{y}" text-anchor="middle" transform="rotate({(-1) ** i * 5} {x} {y})" font-family="Chalkboard SE" font-weight="bold" font-size="140" fill="{c}" stroke="{c}" stroke-width="5">{ch}</text>'
# Windman
b += "".join(line(f"M{250 + 78 * math.cos(a):.0f} {330 + 74 * math.sin(a):.0f} q{26 * math.cos(a) + 16:.0f} {26 * math.sin(a) - 18:.0f} {34 * math.cos(a):.0f} {34 * math.sin(a):.0f}", "#8a4a22", 14) for a in [k * math.pi / 9 for k in range(8, 20)] + [.2, 2.9, .5, 2.6])
b += O(250, 335, 80, SKIN) + R(168, 295, 164, 34, "#2446b0") + R(168, 328, 164, 26, "#d92b2b") + smile(250, 372, 26) + arm(170, 460, 95, 560, SKIN) + arm(330, 460, 400, 560, SKIN)
b += P([(170, 420), (330, 420), (352, 600), (150, 600)], "#2446b0") + line("M212 470 L228 545 L250 495 L272 545 L290 470", "#fffdf4", 15) + R(165, 600, 78, 95, "#a0602c") + R(258, 600, 78, 95, "#a0602c") + R(178, 695, 45, 85, "#33302f") + R(278, 695, 45, 85, "#33302f")
# Primm
b += arm(530, 450, 452, 590, "#7b3fb0") + arm(660, 450, 735, 590, "#7b3fb0") + P([(528, 420), (660, 420), (705, 735), (485, 735)], "#7b3fb0") + R(558, 420, 76, 165, "#33302f") + line("M596 430 L596 490 L575 530 M596 490 L618 530", "#25b8d8", 7)
b += R(552, 585, 40, 190, "#33409a") + R(602, 585, 40, 190, "#33409a") + O(596, 350, 62, SKIN) + P([(525, 330), (520, 275), (555, 290), (560, 245), (595, 280), (625, 240), (636, 285), (676, 275), (665, 330), (630, 315), (590, 322), (560, 315)], "#6a3a1e") + R(535, 335, 122, 32, "#39c8ee") + smile(596, 380, 20)
b += line("M470 330 L520 430 M722 330 L672 430", "#5a5a62", 15) + line("M452 372 L502 352 M690 352 L740 372", INK, 9)
# Pho-boman
b += arm(800, 500, 748, 600, SKIN) + arm(1000, 500, 1052, 600, SKIN) + O(900, 555, 112, "#2446b0", 125) + line("M850 590 C880 470 910 660 935 540 C945 500 970 500 975 525 M935 560 l24 -24", "#d92b2b", 15) + R(835, 668, 52, 105, "#33302f") + R(915, 668, 52, 105, "#33302f")
b += R(862, 235, 76, 36, "#d99c20") + O(900, 360, 112, "#d99c20") + O(900, 362, 84, "#a8431c") + line("M848 345 a18 18 0 1 1 26 12 a10 10 0 1 1 -8 -14 M926 345 a18 18 0 1 1 26 12 a10 10 0 1 1 -8 -14 M842 312 q22 -20 44 -4 M916 308 q22 -16 44 4", "#ffd75a", 8) + O(902, 392, 13, "#3c9b3c") + line("M846 410 q26 18 52 4 q26 -12 54 0", "#ffd75a", 9)
# Marcel
b += arm(1135, 440, 1075, 575, "#e8b01e") + arm(1255, 440, 1318, 575, "#e8b01e") + P([(1135, 415), (1255, 415), (1262, 580), (1128, 580)], "#e8b01e") + R(1132, 580, 58, 190, "#5a3a26") + R(1200, 580, 58, 190, "#5a3a26") + O(1195, 350, 62, SKIN) + P([(1108, 300), (1130, 255), (1200, 232), (1268, 262), (1272, 305), (1190, 312)], "#2a3a90")
b += circle(1175, 350, 6, INK, 2) + circle(1215, 350, 6, INK, 2) + smile(1195, 375, 22) + line("M1195 425 L1195 575", INK, 5)
b += line("M70 790 q60 -14 120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t100 0", "#a05cc8", 12)
# The robot on its back
b += line("M640 905 L560 965 M700 890 L742 838", "#8c8c94", 24) + P([(640, 865), (800, 880), (795, 965), (630, 960)], "#a9a9b2") + P([(530, 860), (630, 850), (640, 935), (545, 945)], "#a9a9b2") + R(565, 875, 58, 20, "#f0b818") + line("M592 852 L586 826", INK, 7) + O(584, 820, 9, "#d92b2b")
b += R(800, 888, 95, 28, "#8c8c94") + R(797, 932, 95, 28, "#8c8c94") + O(918, 896, 24, "#6c6c74", 34) + O(914, 954, 24, "#6c6c74", 30)
b += "".join(line(d, "#f0b818", 11) for d in ("M95 140 l-45 -22 M90 180 l-52 4 M1310 140 l42 -28 M1316 180 l50 0 M455 880 l-44 -24 M450 925 l-52 2 M985 880 l42 -26 M992 925 l50 2".split("M")[1:]) for d in ["M" + d])
wobble = '<filter id="f" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="13" xChannelSelector="R" yChannelSelector="G"/></filter>'
save("drawing", 1400, 1050, f'<rect width="1400" height="1050" fill="#f6eedd"/><g filter="url(#f)">{b}</g>', wobble + "".join(clips))
