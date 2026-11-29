"""Load the bundled addon in an isolated Blender profile on loopback."""
import importlib.util
import os
import sys
from pathlib import Path

import bpy

addon_path = Path(os.environ["STUDIO_MCP_ADDON"])
spec = importlib.util.spec_from_file_location("blender_mcp_addon", addon_path)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

port = int(os.environ["STUDIO_MCP_PORT"])
server = addon.BlenderMCPServer(host="127.0.0.1", port=port)
bpy.types.Scene.blendermcp_server = server
server.start()
if not server.is_serving():
    raise RuntimeError("Blender MCP listener failed")
Path(os.environ["STUDIO_MCP_READY_FILE"]).touch()
