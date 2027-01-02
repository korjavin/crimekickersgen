"""Cargo box. Front at local -X. Raise the slats with shutter.location.z, from 0 to 2.42."""

from sets import eight_lab as lab
from sets.home import group


def shell():
    x, y = 0, 0
    for side in (-1, 1):
        lab.box(x, y + side * 0.813, 1.215, 1.34, 0.08, 2.43, lab.WOOD, 0.012)
        for z in (0.08, 2.35):
            lab.box(x, y + side * 0.863, z, 1.39, 0.047, 0.155, lab.GOLD, 0.006)
    lab.box(x + 0.69, y, 1.215, 0.06, 1.64, 2.43, lab.DARK, 0.015)
    lab.box(x, y, 2.44, 1.51, 1.788, 0.073, lab.BRASS, 0.01)


def build(at=(0, 0, 0), turn=0):
    def lid():
        for j in range(10):
            lab.box(0, 0, 0.12 + j * 0.24, 0.06, 1.65, 0.23, lab.WOOD, 0.012)
            lab.box(-0.04, 0, 0.019 + j * 0.24, 0.04, 1.7, 0.024, lab.BRASS)
        lab.box(-0.06, 0, 0.058, 0.06, 1.75, 0.079, lab.GOLD)

    crate = group("eightLab.opening", shell, at, turn)
    shutter = group("eightLab.crate", lid, (-0.715, 0, 0), parent=crate)
    return crate, shutter
