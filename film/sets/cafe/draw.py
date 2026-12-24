"""The simple night street behind the café window and door: python3 sets/cafe/draw.py (needs rsvg-convert)."""
import random, subprocess
from pathlib import Path

W, H, INK, rnd = 2800, 1200, "#070a18", random.Random(5)
b = f'<rect width="{W}" height="{H}" fill="#14265c"/>'
b += "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 420):.0f}" r="3.5" fill="#8fa6dc"/>' for _ in range(40))
x = -40
while x < W:                                                    # houses across the street
    w, top = rnd.randrange(300, 440, 20), rnd.randrange(330, 520, 20)
    b += f'<path d="M{x} {H} V{top} L{x + 50} {top - 110} H{x + w - 50} L{x + w} {top} V{H}Z" fill="#0d1a44" stroke="{INK}" stroke-width="7"/>'
    for i in range(3):
        for j in range(3):
            b += f'<rect x="{x + 45 + i * (w - 60) / 3:.0f}" y="{top + 50 + j * 170}" width="56" height="100" fill="{"#d9942c" if rnd.random() < .10 else "#1b2f6a"}" stroke="{INK}" stroke-width="5"/>'
    x += w
for cx in (330, 1080, 1900, 2560):                              # trees
    b += f'<rect x="{cx - 14}" y="600" width="28" height="600" fill="#0a1230"/>'
    b += "".join(f'<circle cx="{cx + rnd.gauss(0, 85):.0f}" cy="{540 + rnd.gauss(0, 80):.0f}" r="{rnd.uniform(38, 66):.0f}" fill="#0a1536"/>' for _ in range(22))
for cx in (640, 1500, 2300):                                    # street lamps
    b += f'<path d="M{cx} {H} V520" stroke="{INK}" stroke-width="20"/><circle cx="{cx}" cy="455" r="105" fill="#f0a030" fill-opacity=".22"/>'
    b += f'<path d="M{cx - 34} 400 H{cx + 34} L{cx + 24} 510 H{cx - 24}Z" fill="#ffd468" stroke="{INK}" stroke-width="9"/><path d="M{cx - 46} 402 L{cx} 352 L{cx + 46} 402Z" fill="#1a1c30" stroke="{INK}" stroke-width="7"/>'
b += f'<rect y="1060" width="{W}" height="140" fill="#101b40" stroke="{INK}" stroke-width="7"/>'
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{b}</svg>'
subprocess.run(["rsvg-convert", "-o", str(Path(__file__).parent / "street.png")], input=svg.encode(), check=True)
