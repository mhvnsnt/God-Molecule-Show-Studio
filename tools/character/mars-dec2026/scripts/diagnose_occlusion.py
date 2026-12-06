"""Occlusion diagnostic: render jaw_open=1.0 front view with each oral layer
isolated, EEVEE if it works (fast), else Cycles. Own code.
Isolates: REPAIRED only, TEETH only, SOCK only, TEETH+SOCK, ALL.
Usage: blender -b derived/MARS_LOD2_oral.blend --factory-startup --python diagnose_occlusion.py
"""
import bpy
from pathlib import Path
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs/diag_occlusion")
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
# try EEVEE first
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.device = "CPU"
scene.render.resolution_x = 640; scene.render.resolution_y = 480
cam = bpy.data.objects.get("ProofCam") or bpy.data.objects.get("Camera_Front")
if cam: scene.camera = cam
repaired = bpy.data.objects.get("MARS_ORAL_REPAIRED_SURFACE")
oral = [o for o in bpy.data.objects if o.name.startswith("MARS_ORAL_") and o != repaired]
orig = bpy.data.objects.get("MARS_LOD2")
def set_jaw(v):
    for o in [repaired] + oral:
        if o and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("jaw_open")
            if kb: kb.value = v
set_jaw(1.0)
bpy.context.view_layer.update()
layers = {
 "all": [repaired] + oral,
 "repaired_only": [repaired],
 "teeth_only": [bpy.data.objects.get("MARS_ORAL_TEETH")],
 "sock_only": [bpy.data.objects.get("MARS_ORAL_SOCK")],
 "teeth_sock": [bpy.data.objects.get("MARS_ORAL_TEETH"), bpy.data.objects.get("MARS_ORAL_SOCK")],
 "teeth_gums_tongue": [bpy.data.objects.get(x) for x in ["MARS_ORAL_TEETH","MARS_ORAL_GUMS","MARS_ORAL_TONGUE"]],
}
all_objs = [repaired] + oral + ([orig] if orig else [])
for name, visible in layers.items():
    for o in all_objs:
        if o: o.hide_render = o not in visible
    scene.render.filepath = str(OUT / f"diag_{name}.png")
    try:
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED diag_{name}.png", flush=True)
    except Exception as e:
        print(f"RENDER FAIL {name}: {e}", flush=True)
        break
set_jaw(0.0)
print("DIAG_OCCLUSION: DONE", flush=True)
