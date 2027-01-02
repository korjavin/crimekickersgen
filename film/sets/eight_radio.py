"""The switch on the left interrupts the radio on the right. All dimensions in metres."""

import math
from types import SimpleNamespace

from mathutils import Vector

from scene import key
from sets.eight_lab import BRASS, DARK, GOLD, ball, box, disc
from sets.home import group


def build(x, y, z):
    def shell():
        # Coils recessed in the walnut bakelite case.
        box(0.064, 0, 0.088, 0.29, 0.12, 0.166, "#9b2622", 0.003)
        box(0.064, -0.061, 0.088, 0.268, 0.006, 0.144, GOLD)
        box(0.064, -0.066, 0.088, 0.257, 0.006, 0.136, "#411927")
        for s in (-1, 1):
            box(0.064 + s * 0.102, 0, 0.006, 0.048, 0.095, 0.012, DARK)
        for i in range(7):
            box(0.094, -0.072, 0.035 + 0.017 * i, 0.138, 0.007, 0.008, BRASS)
        ball((-0.019, -0.075, 0.064), (0.037, 0.013, 0.037), GOLD)
        box(-0.019, -0.074, 0.12, 0.085, 0.008, 0.023, "*#ffeaa0")
        for j in range(7):
            box(-0.049 + 0.010 * j, -0.08, 0.124, 0.0015, 0.003, 0.01, DARK)

    def dial():
        ball((0, 0, 0), (0.03, 0.017, 0.03), DARK)
        box(0, -0.017, 0.014, 0.004, 0.003, 0.02, "*#fff4c2")

    def jammer():
        box(0, 0, 0.026, 0.13, 0.108, 0.052, "#152838", 0.002)
        box(0, 0, 0.044, 0.133, 0.111, 0.008, BRASS)
        disc(0, 0, 0.051, 0.047, 0.009, DARK)

    def signal():
        # A luminous ring surrounds the switch. Red bars replace green bars
        # while the button is physically held down.
        for j in range(3):
            box(
                -0.029 + j * 0.029,
                -0.055,
                0.019,
                0.018,
                0.004,
                0.009 + j * 0.006,
                "*#58ff9e",
            )
        disc(0, 0, 0.052, 0.045, 0.009, "*#50ff97")

    def blocked():
        box(0, -0.056, 0.021, 0.081, 0.005, 0.012, "*#ff453d")
        disc(0, 0, 0.052, 0.045, 0.009, "*#ff3029")

    def cap():
        disc(0, 0, 0, 0.037, 0.018, GOLD)
        disc(0, 0, 0.018, 0.034, 0.002, "*#fff486")

    origin = Vector((x, y, z))
    return SimpleNamespace(
        origin=origin,
        radio=group("valve radio", shell, origin),
        knob=group("volume", dial, origin + Vector((-0.019, -0.089, 0.064))),
        box=group("jammer", jammer, origin + Vector((-0.155, 0, 0))),
        live=group("signal on", signal, origin + Vector((-0.155, 0, 0))),
        cut=group("signal off", blocked, origin + Vector((-0.155, 0, 0))),
        button=group("switch", cap, origin + Vector((-0.155, 0, 0.059))),
        top=origin + Vector((-0.155, 0, 0.079)),
    )


def press(device, f, value):
    for lamp, on in ((device.live, value < 0.5), (device.cut, value >= 0.5)):
        key(lamp, f, scale=(1 if on else 0,) * 3)
    key(device.button, f, location=device.top - Vector((0, 0, 0.02 + 0.014 * value)))


def mute(device, f, value):
    key(device.knob, f, rotation_euler=(0, -math.pi * 0.45 * value, 0))
