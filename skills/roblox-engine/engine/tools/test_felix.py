"""Run with blender -b --factory-startup --python-exit-code 1 -P tools/test_felix.py"""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import felix, faces, rig

assert felix.defaults({}) == {}
assert felix.defaults({'production': 'felix-v1', 'fps': 25})['fps'] == 25
spec = felix.defaults({'production': 'felix-v1'})
assert spec['frame'] == [1080, 1920] and spec['fps'] == 30
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene['felix_v1'] = True
scene.frame_end = 29
hero = rig.make('Test', hair_style='none')
faces.set('Test', 'smile', 0)
faces.set('Test', 'joy', 10)
faces.set('Test', 'smile', 19)
felix.finish(scene, hero, faces._LIB, 42)
assert sum(o.name.startswith('VFX Felix glint') for o in scene.objects) == 48
for f, kind, scale in [(8, 'smile', .94), (10, 'joy', .82), (12, 'joy', 1), (19, 'smile', .82)]:
    scene.frame_set(f)
    obj = faces._LIB['Test'][kind]
    assert not obj.hide_render and abs(obj.scale.z - scale) < .001
print('Felix preset OK')
