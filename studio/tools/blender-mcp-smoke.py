"""Optional integration check for an empty, unsaved Blender scene."""
import argparse
import asyncio
import base64
import json
from pathlib import Path
import shutil
import struct

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

FIXTURE = """
import bpy
assert not bpy.data.filepath and not any(o.name.startswith("RAS_MCP_") for o in bpy.data.objects)
scene = bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(0.25, 0, 1.7))
mesh = bpy.context.object
mesh.name = "RAS_MCP_Mesh"
mesh.location.x = 0.4
mat = bpy.data.materials.new("RAS_MCP_Teal")
mat.diffuse_color = (0.05, 0.6, 0.53, 1)
mat.use_nodes = True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = mat.diffuse_color
mesh.data.materials.append(mat)
bpy.ops.object.armature_add(location=(0, 0, 1))
rig = bpy.context.object
rig.name = "RAS_MCP_Rig"
mesh.parent = rig
bone = rig.pose.bones[0]
bone.rotation_mode = "XYZ"
bone.rotation_euler.z = 0
bone.keyframe_insert(data_path="rotation_euler", frame=1)
bone.rotation_euler.z = 0.6
bone.keyframe_insert(data_path="rotation_euler", frame=20)
scene.frame_end = 24
scene.frame_set(12)
mesh.select_set(True)
bpy.ops.export_scene.gltf(filepath=output_path, use_selection=True, export_format="GLB", export_animation_mode="SCENE")
print("RAS_MCP_EXPORT_OK")
"""


async def smoke(args):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    model = output / "smoke.glb"
    view = output / "viewport.png"
    if model.exists() or view.exists():
        raise RuntimeError("Choose a fresh output directory")
    binary = shutil.which("mcp-for-blender")
    if binary:
        command, arguments = binary, []
    else:
        command = shutil.which("uvx")
        if command is None:
            raise RuntimeError("Install uv first")
        arguments = ["--from", "mcp-for-blender==2.4.0", "mcp-for-blender"]
    params = StdioServerParameters(
        command=command, args=[*arguments, "--host", "127.0.0.1", "--port", str(args.port)]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print(init.serverInfo.name, init.protocolVersion)

            async def call(tool, values):
                result = await asyncio.wait_for(session.call_tool(tool, values), timeout=60)
                if result.isError:
                    raise RuntimeError(f"MCP failed in {tool}")
                return result.content

            await call("get_addon_status", {})
            await call("get_scene_info", {})
            result = await call("execute_blender_code", {"code": f"output_path = {str(model)!r}\n{FIXTURE}"})
            assert any(block.type == "text" and "RAS_MCP_EXPORT_OK" in block.text for block in result)
            result = await call("look", {
                "mode": "angles", "target": ["RAS_MCP_Mesh"], "views": ["three_quarter"],
                "shading": "solid", "max_size": 640,
            })
            image = next(block for block in result if block.type == "image")
            view.write_bytes(base64.b64decode(image.data))

    glb = model.read_bytes()
    assert glb[:4] == b"glTF" and struct.unpack_from("<I", glb, 4)[0] == 2
    size = struct.unpack_from("<I", glb, 12)[0]
    scene = json.loads(glb[20:20 + size])
    for section in ("meshes", "skins", "materials", "animations"):
        assert scene.get(section), section
    print("GLB and viewport verified", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9876)
    parser.add_argument("--output", type=Path, required=True)
    asyncio.run(smoke(parser.parse_args()))
