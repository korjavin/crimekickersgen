"""Sky before dawn for sets/rooftop.py: python3 sets/rooftop/draw.py (needs rsvg-convert). Painted all round, horizon in the middle."""
import random, subprocess
from pathlib import Path

rnd, W, H = random.Random(5), 4096, 2048
stops = ((0, "#0e1438"), (.30, "#141e4e"), (.42, "#1d2c68"), (.462, "#2b3a7c"), (.481, "#4a4288"), (.490, "#8a4f92"), (.4965, "#e8789c"), (.503, "#4a4478"), (.52, "#1e2450"), (1, "#141838"))
b = f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
for _ in range(70):                                                      # long flat clouds, dark against the light
    x, y, w = rnd.uniform(0, W), H * rnd.triangular(.30, .478, .44), rnd.uniform(90, 330)
    c = "#121a44" if y < H * .44 else "#222c66"
    for dx in (-W, 0, W):
        b += "".join(f'<ellipse cx="{x + dx + a * w:.0f}" cy="{y + e * 9:.0f}" rx="{w * r:.0f}" ry="{4 + w * r * .035:.0f}" fill="{c}"/>' for a, e, r in ((0, 0, 1), (.5, -1, .6), (-.6, .8, .5)))
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><linearGradient id="g" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + f"</linearGradient></defs>{b}</svg>"
subprocess.run(["rsvg-convert", "-o", str(Path(__file__).parent / "sky.png")], input=svg.encode(), check=True)
