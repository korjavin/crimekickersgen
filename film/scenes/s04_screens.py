"""Pictures on the monitor of the security desk, scene 4: python3 scenes/s04_screens.py"""
import subprocess
from pathlib import Path

OUT = Path(__file__).parent / "s04"
OUT.mkdir(exist_ok=True)
PAPER, INK, GOLD, PALE = "#fff0b8", "#2a2430", "#d98a14", "#c9b884"
FONT = "/System/Library/Fonts/Menlo.ttc"


def page(name, *draw):
    cmd = ["magick", "-size", "1320x790", "xc:" + PAPER, "-font", FONT]
    cmd += ["-fill", INK, "-draw", "rectangle 0,0 1320,96", "-fill", PAPER, "-pointsize", "40", "-annotate", "+48+62", "GASTRODEFENSE  ASSET REGISTER"]
    for d in draw:
        cmd += d
    subprocess.run(cmd + [str(OUT / (name + ".png"))], check=True)


def text(x, y, size, words, color=INK):
    return ["-fill", color, "-stroke", "none", "-pointsize", str(size), "-annotate", f"+{x}+{y}", words]


def bold(x, y, size, words, color=INK):
    return ["-fill", color, "-stroke", color, "-strokewidth", "3", "-pointsize", str(size), "-annotate", f"+{x}+{y}", words, "-stroke", "none"]


rows = [("ITEM", "T-04"), ("CLASS", "EQUIPMENT"), ("STATUS", "RETURNED"), ("CONDITION", "USED")]
lines = [text(80, 225 + i * 130, 46, k, "#8a6f3a") + bold(480, 225 + i * 130, 84 if i < 2 else 60, v) for i, (k, v) in enumerate(rows)]
page("0_wait", text(80, 420, 60, "READING BADGE ..."))
for i in range(4):
    page(f"{i + 1}_record", *lines[:i + 1])
top = [bold(80, 220, 60, "SET OF 4 ITEMS"), text(80, 330, 52, "T-04"), text(480, 330, 52, "HERE"), text(80, 410, 52, "OTHER 3"), text(480, 410, 52, "MISSING")]
button = lambda fill, ink: [["-fill", fill, "-stroke", INK, "-strokewidth", "6", "-draw", "roundrectangle 80,530 1240,690 18,18"], bold(275, 632, 64, "RETURN OTHER 3 ITEMS", ink)]
page("5_choice", *top, *button(GOLD, INK))
page("6_pressed", *top, *button(INK, PAPER))
