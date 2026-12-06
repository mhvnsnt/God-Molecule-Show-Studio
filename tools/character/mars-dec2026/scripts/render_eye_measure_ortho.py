"""Render ORTHO front of v2 repaired head, orbs + oral parts hidden, for MediaPipe measurement.
Same framing as derived/proofs/ortho_camera.json (orthoScale 1.0282910585403442, centre -0.000186,0.000334,0.42225).
Input: derived/MARS_LOD2_mouth_v2.blend. Output: derived/eye_measurement/v2_ortho_front.png (+ camera json copy)
Cycles CPU 32sp, 1024x1024, film transparent -> composited grey by mvmp478.py.
"""
import bpy, json, math
from pathlib import Path
OUT=Path("/home/hatch/workspace/god-molecule/stream2/derived/eye_measurement")
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend")
# hide orbs and oral parts from render AND viewport so raycast later also sees only head surface
for name in ["MARS_EYE_L","MARS_EYE_R","MARS_ORAL_TEETH","MARS_ORAL_GUMS","MARS_ORAL_TONGUE","MARS_ORAL_SOCK","MARS_LOD2"]:
    o=bpy.data.objects.get(name)
    if o:
        o.hide_render=True; o.hide_viewport=True
        print("HID", name)
# ensure repaired surface visible
rep=bpy.data.objects.get("MARS_ORAL_REPAIRED_SURFACE")
rep.hide_render=False; rep.hide_viewport=False
scene=bpy.context.scene
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=1024
scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.film_transparent=True
cam=bpy.data.objects.get("ProofCam")
if cam is None:
    cam_data=bpy.data.cameras.new("ProofCam"); cam=bpy.data.objects.new("ProofCam", cam_data); scene.collection.objects.link(cam)
scene.camera=cam
cam.data.type="ORTHO"; cam.data.ortho_scale=1.0282910585403442
cam.location=(-0.000186, -4.929287, 0.42225)
cam.rotation_euler=(math.radians(90),0,0)
scene.render.filepath=str(OUT/"v2_ortho_front.png")
bpy.ops.render.render(write_still=True)
print("RENDERED v2_ortho_front.png")
# also a side view (perspective, for marker renders later) is done in a separate script
