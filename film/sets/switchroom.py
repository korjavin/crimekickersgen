"""Dark electric room behind a wall of the hall (scene 14g). Metres; the camera looks at +Y. Needs kit.stage(night=basement.NIGHT): red light is lamplight, blue is cool light.

build(): the solid wall at the left has its face at x 0 (Primm comes out of it to +X), the board with the main switch stands on the back wall y BACK.
  Free floor: x .1 to 4.6, y -5.5 to 1.4. Returns: handle (turn x: 0 up, on; DOWN is off), grip(turn) -> its bar in the room, rows (lights of the board, one object each: hide them one by one),
  lamp (warm light, set its energy to 0; LAMP), bulb (its glowing glass), needles (gauges, turn y), key (cool sun), fill (cool light from the front)."""
import math
import bpy
import kit, things
from kit import box, hexc, tube
from mathutils import Quaternion, Vector
from sets.home import join
from sets.lab import T, gauge, light, pipe, solid, studs
from sets.basement import bricks

BACK, H, DOWN, LAMP = 1.9, 3.1, 2.1, 210
AT, SIZE = Vector((2.35, BACK - .30, 1.36)), 1.55
EYE = ((1.70, -1.45, 1.42), (1.62, 1.5, 1.36), 27)


def build():
    wall, floor, iron, dark = T("switch wall", "#5d5a78", "#35324c"), T("switch floor", "#4f4c68", "#2f2c44"), T("cabinet", "#555972", "#30324a"), T("cabinet dark", "#34364a", "#1f202e")
    room = [box("room left", (-1.5, 0), (-6, BACK + .2), (0, H), wall, 0), box("room back", (0, 5), (BACK, BACK + .2), (0, H), wall, 0), box("room right", (4.8, 5), (-6, BACK), (0, H), wall, 0),
            box("room floor", (0, 5), (-6, BACK), (-.2, 0), floor, 0), box("room top", (0, 5), (-6, BACK), (H, H + .2), dark, 0)]
    joints = bricks("room joints", 0, 4.8, 0, H, kit.flat("room joint", hexc("#26233a")), .52, 1.3)
    joints.location.y = BACK
    side = bricks("room joints", -6, BACK, 0, H, bpy.data.materials["room joint"], .52, 1.3, seed=5)
    side.rotation_euler.z = math.pi / 2                                     # the face of the left wall looks at +X
    side.location.x = 0
    for o in (*room, joints, side):
        o.visible_shadow = False
    # the board: cabinet, lights in rows, gauges, main switch
    Y = BACK - .30
    box("cabinet", (1.30, 4.35), (Y, BACK), (.12, 2.62), iron, .014)
    box("cabinet foot", (1.36, 4.29), (Y + .04, BACK), (0, .12), dark, .008)
    for x in (1.86, 2.86, 3.60):
        box("cabinet seam", (x - .004, x + .004), (Y - .003, Y), (.16, 2.58), kit.flat("ink line", kit.INK), 0)
    studs("cabinet bolts", [(x, Y - .004, z) for x in (1.38, 1.78, 1.94, 2.78, 2.94, 3.52, 3.68, 4.27) for z in (.22, 2.52)], .016, T("cabinet bolt", "#a7a9b0", "#6c6e78"))
    box("plate", (1.95, 2.75), (Y - .012, Y), (2.02, 2.46), dark, .006)
    box("plate", (2.97, 3.50), (Y - .012, Y), (.95, 2.46), dark, .006)
    box("plate", (1.42, 1.76), (Y - .012, Y), (.95, 2.46), dark, .006)
    glass = T("dead bulb", "#4a3f4c", "#332c38")
    lit = [kit.flat("bulb " + c, hexc(c), glow=True) for c in ("#ff5a3c", "#5ee07a", "#ffc93c")]
    rows = []
    cells = [[(2.04 + .124 * i, 2.36 - .11 * j) for i in range(6)] for j in range(3)] + [[(3.06 + .117 * i, 2.36 - .14 * j) for i in range(4)] for j in range(10)] + [[(1.49 + .10 * i, 2.36 - .14 * j) for i in range(3)] for j in range(10)]
    for j, row in enumerate(cells):
        solid("bulbs", join([kit.ball((x, Y - .018, z), (.026, .018, .026)) for x, z in row]), glass, .004)
        rows.append(solid("bulbs lit", join([kit.ball((x, Y - .020, z), (.029, .022, .029)) for x, z in row]), lit[j % 3], 0))
    needles = [gauge((3.98, Y, z), .20, T("gauge rim", "#a7a9b0", "#6c6e78")) for z in (2.20, 1.66)]
    for n in needles:
        n.rotation_euler.y = .8
    for z in (.36, .46, .56, .66, .76):
        box("vent", (2.98, 3.48), (Y - .010, Y), (z, z + .035), dark, .003)
    s = things.switch()
    s.location, s.scale = AT, (SIZE,) * 3
    # pipes, warning, lamp
    copper = T("conduit", "#7d7f92", "#4d4e61")
    for i, x in enumerate((.42, .62, .82)):
        pipe("conduit", [(x, BACK - .09, 0), (x, BACK - .09, 2.72 + .1 * i), (4.8, BACK - .09, 2.72 + .1 * i)], .045, copper)
    box("box", (.22, 1.02), (BACK - .20, BACK), (1.18, 1.86), iron, .010)
    zig = [(.62 + .13 * x, 1.52 + .13 * z) for x, z in ((.35, 1.35), (-.75, -.15), (-.05, -.15), (-.35, -1.35), (.75, .25), (.05, .25))]
    kit.slab("flash", zig, (BACK - .212, BACK - .204), kit.flat("flash", hexc("#ffc93c"), glow=False), .006)
    bulb = solid("lamp glass", kit.ball((1.15, .9, 2.86), (.09, .09, .11)), kit.flat("lamp lit", hexc("#ffe7a8"), glow=True), .006)
    solid("lamp cap", tube([(1.15, .9, 2.94, .13, .13), (1.15, .9, H, .06, .06)], 6, 24), dark, .008)
    lamp = light("room lamp", (1.75, -1.6, 2.95), (1.9, 1.6, 1.1), LAMP, 178)
    key = kit.sun((.45, .72, -.55), 1.6)
    key.data.color = (0, 0, 1)
    fill = light("room fill", (1.0, -3.4, 2.2), (1.6, 1.5, 1.2), 60, 170, (0, 0, 1))
    for o in bpy.data.objects:
        if o.name.startswith(("conduit", "bulbs", "lamp", "vent", "gauge", "dial", "switch")):
            o.visible_shadow = False
    grip = lambda turn: AT + SIZE * (Vector((0, -.060, 0)) + Quaternion((1, 0, 0), turn) @ Vector((0, -.034, .175)))
    return {"handle": s["handle"], "grip": grip, "rows": rows, "needles": needles, "lamp": lamp, "bulb": bulb, "key": key, "fill": fill}
