"""From film: blender -b --python-exit-code 1 --python batch/encore_hands.py

Check actual keyed poses, including the cook's apron clearance correction.
No rendering. Keep the two characters in the same scene.
"""
from pathlib import Path
import sys

import bpy

film = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(film), str(film / 'scenes'), str(film / 'board')]

import kit
from five_magic import pinch
from four_kitchen import pose
from heroes import lunchlady, primm
from s07_people import tips


def check(hero, frame, side, at, yaw, target, toward, lean=0):
    matrices, world = pose(hero, frame, at, yaw, target,
                           {side: pinch(target, toward)}, lean=lean)
    bpy.context.scene.frame_set(frame)
    bones = hero.rig.pose.bones
    name = 'hand.' + side
    rotation = (world @ bones[name].matrix @ hero.rest[name].inverted()).to_3x3()
    normal = rotation @ hero.grids[side][3]
    evaluated = {n: bones[n].matrix for n in ('thumb2.' + side, 'index2.' + side)}
    error = (tips(hero, world, matrices, side) - tips(hero, world, evaluated, side)).length
    print(f'{hero.rig.name} {frame} {side}: palm Z {normal.z:.3f}, fingertip error {error*1000:.3f} mm')
    assert normal.z < -.5, 'Expected a downward grip'
    assert error < .0001, 'Prop anchor disagrees with the animated fingers'


kit.stage()
cook = lunchlady.build()
check(cook, 42, 'L', (-1.3, 5.53, 0), .7, (-.82, 5.32, 1.3), (1, -.38, .16))
check(cook, 45, 'L', (-2.213, 4.87, 0), 1.368, (-1.677, 4.897, 1.139), (1, 0, 0), .135)
check(primm.build(), 38, 'R', (-.365, 5.48, 0), .16, (-.705, 5.06, 1.31), (-.2, -1, .3))
