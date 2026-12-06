"""Render mouth/eye v2 proofs. Own code.
Opens derived/MARS_LOD2_mouth_v2.blend, sets jaw_open on all oral +
repaired objects, renders front + 3/4 at given jaw values.
Usage: blender -b derived/MARS_LOD2_mouth_v2.blend --factory-startup --python render_mouth_v2.py -- --quick  (640x480, 16sp)
       without --quick: 960x720, 32sp, final filenames.
"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector

quick = "--quick" in sys.argv
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs/mouth_v2_check" if quick else "/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs/mouth_v2")
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16 if quick else 32
scene.cycles.device = "CPU"
scene.render.resolution_x = 640 if quick else 960
scene.render.resolution_y = 480 if quick else 720

front = bpy.data.objects.get("ProofCam")
print("FRONT CAM:", front.location if front else None, front.rotation_euler if front else None)
# 3/4 camera: rotate front camera position around Z (head vertical) by -35 deg
if front:
    import mathutils
    loc = Vector(front.location)
    # head centre approx (0,0,0.42)
    c = Vector((0.0, 0.0, 0.42))
    v = loc - c
    rot = mathutils.Matrix.Rotation(math.radians(-35), 4, 'Z')
    loc2 = c + rot @ v
    bpy.ops.object.camera_add(location=loc2)
    cam34 = bpy.context.active_object
    cam34.name = "Cam_ThreeQuarter"
    # point at head centre
    d = c - loc2
    cam34.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    print("3/4 CAM:", loc2, cam34.rotation_euler)
else:
    cam34 = None

def set_jaw(v):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("jaw_open")
            if kb: kb.value = v
    bpy.context.view_layer.update()

for jaw in [0.0, 0.5, 1.0]:
    set_jaw(jaw)
    for camname, cam in [("front", front), ("threequarter", cam34)]:
        if not cam: continue
        scene.camera = cam
        scene.render.filepath = str(OUT / f"mars_mouth_v2_jaw{int(jaw*100):03d}_{camname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED jaw{int(jaw*100)} {camname}", flush=True)
print("RENDER_MOUTH_V2: DONE", flush=True)
