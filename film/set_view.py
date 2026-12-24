"""Stills of a set: blender -b --python set_view.py -- <set> <out dir> [hero]. Puts the hero behind the desk if named."""
import importlib, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
name, out, *who = sys.argv[sys.argv.index("--") + 1:]
place = importlib.import_module("sets." + name)
kit.stage(1920, 1080, bg="#0a1430", night=place.NIGHT)
place.build()
if who:
    import mocap
    h = importlib.import_module("heroes." + who[0]).build()
    aims, root = mocap.Move("104_19").at(h, 0)
    h.pose(1, aims, root)
    h.rig.location = (2.2, 1.35, 0)
kit.camera((1.0, -6.4, 1.75), (1.0, 0, 1.62), lens=26)
kit.shoot(out + "/wide.png")
kit.camera((1.7, -1.9, 1.55), (2.05, 1.3, 1.45), lens=38)
kit.shoot(out + "/close.png")
