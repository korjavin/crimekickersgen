"""Draws map.png, the night city seen from the stratosphere: uv run --no-project --with numpy --with pillow python draw_map.py. x -16..16, y -4..28 on the map -> 4096 px."""
import math, random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N, X0, Y0, SPAN = 4096, -16, -4, 32
random.seed(5)
rng = np.random.default_rng(5)
px = lambda x, y: ((x - X0) / SPAN * N, N - (y - Y0) / SPAN * N)


def noise(cells):
    g = Image.fromarray((rng.random((cells, cells)) * 255).astype("uint8"))
    return np.asarray(g.resize((N, N), Image.BICUBIC), float) / 255


# Land in three flat blues, like cut paper.
h = noise(9) * .5 + noise(22) * .3 + noise(60) * .2
land = np.zeros((N, N, 3), "uint8")
for level, c in ((0, (5, 14, 38)), (.44, (9, 22, 54)), (.55, (14, 31, 70))):
    land[h >= level] = c
img = Image.fromarray(land)
d = ImageDraw.Draw(img)
roads, dots = Image.new("L", (N, N)), Image.new("L", (N, N))
rd, dd = ImageDraw.Draw(roads), ImageDraw.Draw(dots)


def road(x, y, a, length, width, bright, bend=.10, step=.09, branch=0.0):
    pts = [(x, y)]
    for i in range(int(length / step)):
        a += random.gauss(0, bend)
        x, y = x + math.cos(a) * step, y + math.sin(a) * step
        pts.append((x, y))
        fade = 1 - i * step / length
        for _ in range(3):                                          # houses along the road
            if random.random() < .25 + .7 * fade:
                u, v = px(x + random.gauss(0, .045), y + random.gauss(0, .045))
                r = random.choice((1, 1, 1.5, 2.2))
                dd.rectangle((u - r, v - r, u + r, v + r), fill=int(120 + 135 * random.random() * (.4 + .6 * fade)))
        if random.random() < branch * (.3 + fade):
            road(x, y, a + random.choice((-1, 1)) * random.uniform(1.2, 1.8), length * .32, max(1, width * .55), int(bright * .72), bend, step, branch * .5)
    rd.line([px(*p) for p in pts], fill=bright, width=round(width), joint="curve")


towns = [(0, 5.0, 3.4)]
while len(towns) < 230:
    x, y = random.uniform(-15.5, 15.5), random.uniform(-3.6, 27)
    if all(math.hypot(x - a, y - b) > .55 + s * .42 for a, b, s in towns):
        towns.append((x, y, random.choice((.5, .7, .9, 1.3, 1.7))))
for x, y, s in towns:
    n = 26 if s > 3 else random.randint(5, 9)
    for i in range(n):
        road(x, y, 2 * math.pi * (i + random.random() * .5) / n, s * random.uniform(.8, 1.35), 3.4 if s > 3 else 2.4, 235 if s > 1.2 else 190, branch=.42 if s > 3 else .30)
    if s > 3:
        for r in (.45, .9, 1.5, 2.2):
            rd.line([px(x + r * 1.15 * math.cos(a) * (1 + .05 * math.sin(3 * a + r)), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)], fill=210, width=3)
        for _ in range(5200):
            r = abs(random.gauss(0, 1.0))
            a = random.uniform(0, 2 * math.pi)
            u, v = px(x + r * 1.15 * math.cos(a), y + r * math.sin(a))
            q = random.choice((1.5, 2, 3))
            dd.rectangle((u - q, v - q, u + q, v + q), fill=random.randint(150, 255))
    for a, b, _ in sorted(towns, key=lambda t: math.hypot(t[0] - x, t[1] - y))[1:4]:
        k = random.uniform(-.15, .15)
        mid = ((x + a) / 2 - (b - y) * k, (y + b) / 2 + (a - x) * k)
        rd.line([px((1 - t) ** 2 * x + 2 * t * (1 - t) * mid[0] + t * t * a, (1 - t) ** 2 * y + 2 * t * (1 - t) * mid[1] + t * t * b) for t in np.linspace(0, 1, 24)], fill=175, width=2)

lights = np.maximum(np.asarray(roads, float), np.asarray(dots, float)) / 255
halo = np.asarray(Image.fromarray((lights * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(11)), float) / 255
base = np.asarray(img, float)
out = base + halo[..., None] * np.array((190, 96, 26)) * 1.0
gold = np.stack([np.interp(lights, (0, .5, 1), c) for c in ((200, 245, 255), (100, 160, 214), (20, 44, 120))], -1)
a = np.clip(lights * 1.25, 0, 1)[..., None]
img = Image.fromarray(np.clip(out * (1 - a) + gold * a, 0, 255).astype("uint8"))

# The river, drawn over everything, with its bridges.
d = ImageDraw.Draw(img)
way = [(-4.6, -4.2), (-3.0, -.6), (-1.5, 1.4), (-1.35, 3.0), (.2, 4.0), (.75, 5.2), (.55, 6.6), (2.0, 7.6), (2.3, 9.4), (4.4, 11.5), (4.6, 14), (7.5, 18), (7, 28)]
t = np.linspace(0, len(way) - 1, 700)
from_way = [np.interp(t, range(len(way)), [p[i] for p in way]) for i in (0, 1)]
for _ in range(60):
    from_way = [np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]]) for c in from_way]
for _ in range(400):
    from_way = [np.concatenate([c[:1], (c[:-2] + 2 * c[1:-1] + c[2:]) / 4, c[-1:]]) for c in from_way]
wide = lambda y: .23 - .012 * min(max(y, 0), 16)
for extra, c in ((.035, (30, 62, 120)), (0, (4, 14, 44))):
    for x, y in zip(*from_way):
        u, v = px(x, y)
        r = (wide(y) + extra) * N / SPAN
        d.ellipse((u - r, v - r, u + r, v + r), fill=c)
for y in (1.2, 2.4, 3.5, 4.6, 5.5, 6.7, 8.4, 10.5):
    i = int(np.argmin(abs(from_way[1] - y)))
    x, dx, dy = from_way[0][i], from_way[0][i + 4] - from_way[0][i - 4], from_way[1][i + 4] - from_way[1][i - 4]
    q, w = math.hypot(dx, dy), wide(y) + .06
    d.line([px(x - dy / q * w, y + dx / q * w), px(x + dy / q * w, y - dx / q * w)], fill=(255, 176, 60), width=4)
img.save(Path(__file__).parent / "map.png")
