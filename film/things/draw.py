"""Printed papers for things.py: python3 things/draw.py (needs rsvg-convert). Stickers after sets/hall/sticker.png, DAD, CLOSED, SAFETY CHECK."""
import subprocess
from pathlib import Path

OUT, INK = Path(__file__).parent, "#1c1512"


def save(name, w, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
    subprocess.run(["rsvg-convert", "-o", str(OUT / f"{name}.png")], input=svg.encode(), check=True)


word = lambda x, y, s, t, font="Arial Black", extra="": f'<text x="{x}" y="{y}" font-family="{font}" font-size="{s}" text-anchor="middle" fill="{INK}" {extra}>{t}</text>'
for name, text, size in (("P-03", "ITEM P-03", 150), ("ITEM", "ITEM", 250)):
    save("sticker_" + name, 928, 448, f'<rect width="928" height="448" fill="#1c191c"/><rect x="14" y="14" width="900" height="420" fill="#f2711c"/>' + word(464, 224 + size * .36, size, text))
save("dad", 960, 600, '<rect width="960" height="600" fill="#fbf5e8"/>' + word(480, 390, 260, "DAD", "Marker Felt"))
save("closed", 1000, 1240, '<rect width="1000" height="1240" fill="#f7e3a4"/><rect x="36" y="36" width="928" height="1168" fill="none" stroke="#1c1512" stroke-width="12"/>' + word(500, 330, 176, "CLOSED.")
     + "".join(word(500, y, s, t) for y, s, t in ((580, 120, "REASON:"), (800, 130, "SOUP IN"), (970, 112, "LABORATORY"))))
tick = lambda y: f'<path d="M98 {y} l26 30 l46 -66" fill="none" stroke="#3f9a3e" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
rows = "".join(f'<rect x="80" y="{y - 50}" width="84" height="84" fill="none" stroke="{INK}" stroke-width="9"/><path d="M220 {y} h{w}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>' for y, w in ((330, 420), (490, 360), (650, 440), (810, 380), (970, 420)))
save("check", 760, 1080, '<rect width="760" height="1080" fill="#fbf5e8"/>' + word(380, 170, 84, "SAFETY CHECK", extra='textLength="620"') + rows + tick(326) + tick(486) + tick(646))
