"""Export the largest mesh in a .blend as GLB (for the final proper head).
Usage: blender -b <blend> --factory-startup --python export_glb.py -- <out_glb>
"""
import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True)
print(f"EXPORTED {OUT}", flush=True)
print("EXPORT_GLB: DONE", flush=True)
