"""Close-up v2 (ortho_scale fixed). Own code.
ProofCam is ORTHO, ortho_scale 1.028. Mouth close-up needs ortho_scale 0.35.
"""
import bpy, math
from pathlib import Path
from mathutils import Vector
import mathutils
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs/mouth_v2_check")
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.device = "CPU"
scene.render.resolution_x = 640
scene.render.resolution_y = 480
front = bpy.data.objects.get("ProofCam")
def make_cam(name, loc, target, ortho_scale):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = name
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = ortho_scale
    cam.data.clip_start = 0.1; cam.data.clip_end = 1000.0
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam
mouth_c = Vector((-0.036, -0.432, 0.237))
close_cam = make_cam("Cam_MouthClose2", Vector((-0.036, -1.35, 0.30)), mouth_c, 0.35)
c = Vector((0.0, 0.0, 0.42))
v = Vector(front.location) - c
loc2 = c + mathutils.Matrix.Rotation(math.radians(-35), 4, 'Z') @ v
cam34 = make_cam("Cam_ThreeQuarter3", loc2, c, 1.02829110622406)
def set_jaw(val):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("jaw_open")
            if kb: kb.value = val
    bpy.context.view_layer.update()
for jaw, cams in [(1.0, [("closeup2", close_cam), ("threequarter3", cam34)]), (0.5, [("closeup2", close_cam)]), (0.0, [("closeup2", close_cam)])]:
    set_jaw(jaw)
    for cname, cam in cams:
        scene.camera = cam
        scene.render.filepath = str(OUT / f"mars_mouth_v2_jaw{int(jaw*100):03d}_{cname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED jaw{int(jaw*100)} {cname}", flush=True)
print("CLOSEUP2: DONE", flush=True)
