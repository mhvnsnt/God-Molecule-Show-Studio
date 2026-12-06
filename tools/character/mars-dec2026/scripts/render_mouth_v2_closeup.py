"""Close-up + corrected 3/4 renders for mouth v2. Own code.
Copies ProofCam lens/sensor to new cameras (previous 3/4 used default
50mm lens, so the head came out small).
Cameras:
- Cam_MouthClose: in front of mouth, ~1.0 m away, looking at mouth centre.
- Cam_ThreeQuarter2: same distance/lens as ProofCam, rotated -35 deg about head centre.
Renders jaw 50% and 100% close-up, jaw 100% 3/4, 640x480 16sp.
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
print("PROOFCAM lens", front.data.lens, "sensor", front.data.sensor_width, "type", front.data.type)
def make_cam(name, loc, target):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = name
    cam.data.lens = front.data.lens
    cam.data.sensor_width = front.data.sensor_width
    cam.data.type = front.data.type
    cam.data.clip_start = front.data.clip_start
    cam.data.clip_end = front.data.clip_end
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam
mouth_c = Vector((-0.036, -0.432, 0.237))
close_cam = make_cam("Cam_MouthClose", Vector((-0.036, -1.35, 0.30)), mouth_c)
c = Vector((0.0, 0.0, 0.42))
v = Vector(front.location) - c
loc2 = c + mathutils.Matrix.Rotation(math.radians(-35), 4, 'Z') @ v
cam34 = make_cam("Cam_ThreeQuarter2", loc2, c)
print("CLOSE CAM", close_cam.location, close_cam.data.lens)
print("3/4 CAM2", cam34.location, cam34.data.lens)

def set_jaw(val):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("jaw_open")
            if kb: kb.value = val
    bpy.context.view_layer.update()

for jaw, cams in [(1.0, [("closeup", close_cam), ("threequarter2", cam34)]), (0.5, [("closeup", close_cam)])]:
    set_jaw(jaw)
    for cname, cam in cams:
        scene.camera = cam
        scene.render.filepath = str(OUT / f"mars_mouth_v2_jaw{int(jaw*100):03d}_{cname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED jaw{int(jaw*100)} {cname}", flush=True)
print("CLOSEUP: DONE", flush=True)
