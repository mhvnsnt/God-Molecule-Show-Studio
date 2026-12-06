"""Jaw-open proof render for the oral-repaired LOD2 (own code, Blender 5.2).

Opens MARS_LOD2_oral.blend, sets jaw_open=1.0 on the repaired surface AND
on the oral anatomy (lower teeth/gums/tongue follow the GNM jaw-open delta),
renders a front view with Cycles so Marquis can see the teeth/tongue deploy.
Also renders jaw_open=0.5 (half open) for a dialogue-ish pose.

Usage: blender -b MARS_LOD2_oral.blend --factory-startup --python render_jaw_open.py
"""
import bpy
from pathlib import Path

OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs")
OUT.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.device = "CPU"
scene.render.resolution_x = 960
scene.render.resolution_y = 720

# Front perspective camera (same framing as the textured front proof).
cam = bpy.data.objects.get("Camera_Front")
if cam is None:
    cam = bpy.data.objects.get("Camera")
if cam is not None:
    scene.camera = cam

repaired = bpy.data.objects.get("MARS_ORAL_REPAIRED_SURFACE")
oral = [o for o in bpy.data.objects if o.name.startswith("MARS_ORAL_") and o != repaired]

def set_jaw(v):
    for o in [repaired] + oral:
        if o and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("jaw_open")
            if kb:
                kb.value = v

for value, name in ((1.0, "jaw_open_100"), (0.5, "jaw_open_050")):
    set_jaw(value)
    bpy.context.view_layer.update()
    scene.render.filepath = str(OUT / f"mars_oral_{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"JAW_OPEN {name}: saved {scene.render.filepath}")

set_jaw(0.0)
print("JAW_OPEN_PROOFS: DONE")
