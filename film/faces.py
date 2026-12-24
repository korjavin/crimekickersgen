"""Close-ups of a hero's head and left hand: blender -b --python faces.py -- <hero> <out dir>."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
name, out = sys.argv[sys.argv.index("--") + 1:][:2]
kit.stage(800, 800)
kit.sun((.3, .9, -.5), 3)
hero = importlib.import_module("heroes." + name).build()
for view, eye in dict(front=(0, -6, 1.66), three=(-3.6, -4.8, 1.75), side=(-6, 0, 1.66), low=(-2, -5.5, .6)).items():
    kit.camera(eye, (0, 0, 1.66), ortho=.52)
    kit.shoot(f"{out}/face_{view}.png")
x, y, z = hero.joints["hand.L"][0]
for view, eye in dict(back=(0, -6, 0), palm=(0, 6, 0), thumb=(-5, -2.5, 0)).items():
    kit.camera((x + eye[0], y + eye[1], z - .06), (x + .02, y, z - .06), ortho=.34)
    kit.shoot(f"{out}/hand_{view}.png")
