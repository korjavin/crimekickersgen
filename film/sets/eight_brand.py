"""Use the exact artwork and aspect ratio of s01_advert."""

from pathlib import Path
import kit


def logo(at, width):
    x, y, z = at
    half = width * 0.45 / 2.35
    return kit.picture(
        "GastroDefense",
        (x - width / 2, x + width / 2),
        (z - half, z + half),
        y,
        Path(__file__).resolve().parents[1] / "things/logo.png",
    )
