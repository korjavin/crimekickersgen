"""Hero check: blender -b --python sheet.py -- <hero> <out dir>. Renders front, side, back, three-quarter and face."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
name, out = sys.argv[sys.argv.index("--") + 1:][:2]
s = kit.stage(700, 1100)
kit.sun((-.6, .6, -.6), 3)
hero = importlib.import_module("heroes." + name).build()
for view, eye in dict(front=(0, -6, .93), side=(-6, 0, .93), back=(0, 6, .93), three=(-3.6, -4.8, 1.2)).items():
    kit.camera(eye, (0, 0, .93), ortho=2.0)
    kit.shoot(f"{out}/{view}.png")
s.render.resolution_x, s.render.resolution_y = 1000, 1000
import mocap
aims, root = mocap.Move('104_19').at(hero, 0)
hero.pose(1, aims, root)
s.render.resolution_y = 1500
kit.camera((-3.6, -4.8, 1.2), (0, 0, .93), ortho=2.0)
kit.shoot(f"{out}/stand.png")
s.render.resolution_y = 1000
kit.camera((-.9, -2.2, 1.72), (0, 0, 1.68), lens=110)
kit.shoot(f"{out}/face.png")
