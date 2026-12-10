"""Create a phone and low-poly gripping hand for the private VIDEO_17 study.

The reference video is never imported into this asset. Run with Blender 5.3.1.
"""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/public/models/original/video17-device.glb"
OUT.parent.mkdir(parents=True, exist_ok=True)

for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

def mat(name, color, rough=0.55, metal=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

phone = mat("Device | graphite ceramic", (0.025, 0.045, 0.075), 0.24, 0.56)
rim = mat("Device | titanium frame", (0.18, 0.24, 0.31), 0.28, 0.72)
detail = mat("Device | sensor glass", (0.01, 0.025, 0.04), 0.14, 0.2)

def cube(name, loc, dims, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft machined edges", "BEVEL")
        mod.width = min(bevel, min(dims) * 0.2)
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

# Blender Z is vertical, +Y faces the viewer after glTF's Y-up conversion.
cube("Phone_Back", (0, 0, 0), (2.48, 0.16, 4.62), phone, 0.2)
# Frame rails leave the glass screen open so Three.js can render the room behind it.
cube("Frame_Left", (-1.15, 0.092, 0), (0.18, 0.08, 4.12), rim, 0.07)
cube("Frame_Right", (1.15, 0.092, 0), (0.18, 0.08, 4.12), rim, 0.07)
cube("Frame_Top", (0, 0.092, 2.16), (2.22, 0.08, 0.22), rim, 0.07)
cube("Frame_Bottom", (0, 0.092, -2.16), (2.22, 0.08, 0.22), rim, 0.07)
cube("Earpiece", (0, 0.145, 1.98), (0.42, 0.025, 0.035), detail, 0.017)
cube("Camera_Sensor", (0.42, 0.145, 1.98), (0.065, 0.028, 0.065), detail, 0.03)
cube("Volume_Button", (-1.258, 0, 1.05), (0.055, 0.17, 0.46), rim, 0.025)
cube("Power_Button", (1.258, 0, 0.7), (0.055, 0.17, 0.48), rim, 0.025)

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    if o.type == "MESH":
        o.select_set(True)
        o.location.x = round(o.location.x, 5)
        o.location.y = round(o.location.y, 5)
        o.location.z = round(o.location.z, 5)
bpy.context.view_layer.objects.active = bpy.data.objects["Phone_Back"]
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_materials="EXPORT")
print(f"VIDEO17_DEVICE_EXPORTED={OUT} bytes={OUT.stat().st_size}")
