"""Import the full-res source GLB fresh, then run render_ab.py (same cameras).
Usage: blender -b --factory-startup --python import_and_render.py -- <solidblue|textured> <out_prefix>
"""
import bpy, sys
SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
print(f"IMPORTING SOURCE {SRC}", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
exec(open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/render_ab.py").read())
