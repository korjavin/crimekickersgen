"""Match Budapest's window and freezer inserts in s4freeze.py."""

import fx


class Freeze:
    def __init__(self, pho):
        self.frost = fx.Frost(pho, icicles=24)

    def at(self, frame, amount):
        # The same peak keeps his expression visible through the frosted glass.
        self.frost.at(frame, 0.82 * amount)
