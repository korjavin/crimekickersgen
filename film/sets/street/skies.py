"""Draws the skies round the street (whole circle, 8192x4096): uv run --with pillow sets/street/skies.py

Left quarter mark = +Y, middle = +X, right quarter mark = -Y. Flat shapes only; the pictures lie next to this file."""
import math, random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H, HERE, DEG = 8192, 4096, Path(__file__).parent, 8192 / 360
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
KINDS = dict(      # sky from the horizon up [(degrees, colour)], land below, far houses, near houses, lit windows, cloud, cloud shade
    day=([(0, "#cfe9fb"), (12, "#8fcaf6"), (35, "#4a9be8"), (90, "#2f7fd6")], "#e3ebf8", "#a8c8ea", "#86aad6", None, "#ffffff", "#cfe2f6"),
    evening=([(0, "#f08a5a"), (7, "#c9607a"), (18, "#6f4387"), (40, "#33296a"), (90, "#221c50")], "#5b4a72", "#6c4a78", "#46345f", "#ffc65c", "#d9708a", "#a9527f"),
    night=([(0, "#33457c"), (10, "#1f2c5e"), (35, "#111a40"), (90, "#0a1030")], "#1b2447", "#1c2850", "#121a38", "#ffc04a", None, None),
    steep=([(0, "#ffd070"), (6, "#ffab5c"), (16, "#ee7f66"), (34, "#a9639a"), (90, "#6b4f94")], "#a87a78", "#c97a74", "#9a5f74", None, "#ffb890", "#d96f78"))

for kind, (sky, land, far, near, lit, cloud, dim) in KINDS.items():
    r = random.Random(5)
    im = Image.new("RGB", (W, H), rgb(land))
    d = ImageDraw.Draw(im)
    for y in range(H // 2):
        a = (H / 2 - y) / DEG
        k = max(i for i in range(len(sky) - 1) if sky[i][0] <= a)
        t = (a - sky[k][0]) / (sky[k + 1][0] - sky[k][0])
        d.line([(0, y), (W, y)], fill=tuple(round(p + (q - p) * t) for p, q in zip(rgb(sky[k][1]), rgb(sky[k + 1][1]))))
    at = lambda az, up: (W / 4 + az * DEG, H / 2 - up * DEG)                # azimuth from +Y clockwise, height
    if kind == "steep":
        x, y = at(135, 9)
        for rad, c in ((92, "#ffc56a"), (64, "#fff0a0")):
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=rgb(c))
    if kind == "night":
        for _ in range(420):
            x, y, s = r.random() * W, r.random() ** 1.3 * H * .44, r.choice((2, 2, 3, 4))
            d.ellipse((x - s, y - s, x + s, y + s), fill=rgb("#dfe6ff"))
    if cloud:
        for _ in range(26 if kind == "day" else 70):
            x, y = at(r.uniform(-86, 266), r.uniform(9, 40) if kind == "day" else r.uniform(5, 26))
            s = r.uniform(.6, 1.3)
            if kind == "day":
                puffs = [(x + (i - 3) * 62 * s, r.uniform(46, 105) * s * (1 - abs(i - 3) / 5)) for i in range(7)]
                for c, up in ((dim, 0), (cloud, 16 * s)):
                    for px, q in puffs:
                        d.pieslice((px - q * 1.3, y - q - up, px + q * 1.3, y + q - up), 180, 360, fill=rgb(c))
                    d.rounded_rectangle((x - 250 * s, y - 14 * s - up, x + 250 * s, y + 12 * s - up), 12 * s, fill=rgb(c))
            else:                                                            # long evening streaks, pointed at both ends
                n, t = r.uniform(140, 420) * s, r.uniform(9, 24) * s
                for c, k in ((dim, 1), (cloud, .55)):
                    up = [(x + n * k * u / 10, y - t * k * (1 - (u / 10) ** 2) * (1 + .35 * math.sin(u * 1.3 + x))) for u in range(-10, 11)]
                    d.polygon(up + [(px, y + (y - py) * .25) for px, py in reversed(up)], fill=rgb(c))
    for layer, (c, low, high, step) in enumerate(((far, 2.2, 8.5, (55, 130)), (near, 1.0, 4.6, (70, 170)))):
        x = 0
        while x < W:
            w = min(r.uniform(*step), W - x)
            h = (low + (high - low) * r.random() ** 2.6) * DEG
            top = H / 2 - h
            d.rectangle((x, top, x + w, H / 2), fill=rgb(c))
            if h > 5 * DEG:
                d.rectangle((x + w * .25, top - .7 * DEG, x + w * .75, top), fill=rgb(c))
                d.rectangle((x + w * .47, top - 2 * DEG, x + w * .53, top), fill=rgb(c))
            if lit:
                for i in range(int(w // 22)):
                    for j in range(int(h // 26)):
                        if r.random() < .38:
                            d.rectangle((x + 8 + i * 22, top + 9 + j * 26, x + 17 + i * 22, top + 20 + j * 26), fill=rgb(lit if r.random() < .7 else "#e08a3a"))
            x += w
    if kind == "steep":                                                      # the bay, from +X round to -Y and a little further
        x0, x1 = at(70, 0)[0], at(215, 0)[0]
        d.rectangle((x0, H / 2 - 4, x1, H / 2 + 16 * DEG), fill=rgb("#d98a78"))
        for _ in range(260):
            y, x, n = H / 2 + 6 + 15.5 * DEG * r.random() ** 1.5, r.uniform(x0 + 60, x1 - 60), r.uniform(18, 75)
            d.rounded_rectangle((x - n, y - 2.5, x + n, y + 2.5), 2, fill=rgb("#b86c78"))
        for i in range(46):
            y = H / 2 + 6 + i * 7.6
            n, x = r.uniform(25, 95), at(135, 0)[0] + r.uniform(-26, 26)
            d.rounded_rectangle((x - n, y - 3, x + n, y + 3), 3, fill=rgb("#ffe08a"))
    im = im.filter(ImageFilter.GaussianBlur(1.3))                             # stairs on slanted edges would show in the film
    im.save(HERE / f"{kind}.png", optimize=True)
