"""Authoring only. Run with Blender's background Python; no rendering."""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "skills/roblox-engine/engine"
MODELS = ROOT / "studio/public/models"
sys.path.insert(0, str(ENGINE))
import faces
import locomotion
import rig

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 0, 239

hero = rig.make("Courier", at=(0, 6), shirt="#207E84", pants="#26344D",
                skin="#F5BD63", hair="#35252F", hair_style="spiky")
bpy.data.objects["Courier face smile"]["expression"] = "smile"
for expression in ("worry", "joy"):
    faces._decal(hero.name, expression, hero.head, False)["expression"] = expression

walk = locomotion.walk_planted(scene, hero, [(0, 3), (0, 0)], 12,
                             speed_studs_s=3.1, stride_deg=25)
print("LEGACY_WALK", {key: walk[key] for key in ("f_start", "f_end", "stride_deg", "bob_m")})

# glTF conversion preserves parent pivots. Tag the hand contact point independently
# from exporter-generated object names.
socket = bpy.data.objects.new("Grip", None)
scene.collection.objects.link(socket)
socket.parent = hero.arm["R"]
socket.location = (-0.25, 0, -1.06)
socket["socket"] = "grip"

def turn(obj, frame, x=0, y=0, z=0):
    obj.rotation_euler = tuple(math.radians(angle) for angle in (x, y, z))
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)

assert walk["f_end"] < 84
for frame, angle in [(84, 0), (113, -48), (128, -51), (151, -82), (184, -75), (239, -75)]:
    turn(hero.arm["R"], frame, angle)
for frame, pitch, yaw in [(0, 0, 0), (85, 0, 0), (101, 14, -8),
                          (136, 10, -8), (167, -4, 23), (239, 0, 30)]:
    turn(hero.head, frame, pitch, 0, yaw)
scene.frame_set(0)
bpy.ops.export_scene.gltf(filepath=str(MODELS / "courier.glb"), export_extras=True,
                          export_animation_mode="SCENE", export_yup=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
furniture = ENGINE / "assets/kenney/furniture-kit/Models/GLTF format"

def block(name, position, dimensions, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(rig.material(name, color, 0.55))
    bevel = obj.modifiers.new("Soft edges", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 3
    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")

def furniture_at(name, at, scale):
    bpy.ops.import_scene.gltf(filepath=str(furniture / f"{name}.glb"))
    roots = [obj for obj in bpy.context.selected_objects if not obj.parent]
    for obj in roots:
        obj.location *= scale
        obj.scale *= scale
        obj.location += Vector(at)

block("Terrazzo", (0, 0, -0.12), (19, 20, 0.24), "#527276")
block("Back wall", (0, 4.4, 3), (19, 0.28, 6), "#315360")
block("Counter", (-0.66, -1.29, 0.62), (0.83, 0.72, 1.24), "#22505C")
block("Countertop", (-0.66, -1.29, 1.27), (0.92, 0.8, 0.08), "#B77451")
for x in (-4.2, -2.1, 0, 2.1, 4.2):
    block("Wall panel", (x, 4.20, 2.6), (1.95, 0.1, 4.6), "#3D626B")
    block("Brass inlay", (x, 4.13, 4.54), (1.9, 0.04, 0.04), "#D49B54")
for x in (-3.7, 3.5):
    furniture_at("pottedPlant", (x, 3.5, 0), 2.5)
furniture_at("bench", (2.8, 3.5, 0), 2.3)
bpy.ops.export_scene.gltf(filepath=str(MODELS / "lobby.glb"), export_animations=False)
