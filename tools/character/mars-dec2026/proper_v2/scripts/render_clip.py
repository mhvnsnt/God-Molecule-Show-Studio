"""Proof clip for MARS proper v2: 72 frames @ 24 fps (3 s), front camera.
Head turns left/right, jaw opens wide then closes, eyes look around,
a blink, a short talking bit (AA), dreads sway with a lag.
Usage: blender -b --python render_clip.py -- [eevee|cycles] [frames]
Default: cycles, 72 frames, 480x270, 16 samples (headless-safe).
Output: renders/clip_frames/frame_XXXX.png, then ffmpeg to
renders/mars_proper_v2_proof.mp4 (run ffmpeg after, see bottom).
Own script for this job.
"""
import bpy, math, sys, os
from mathutils import Vector

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
OUTDIR = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/clip_frames"
os.makedirs(OUTDIR, exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ENGINE = args[0].lower() if args else "cycles"
NFRAMES = int(args[1]) if len(args) > 1 else 72
FPS = 24

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 0
sc.frame_end = NFRAMES - 1
sc.render.resolution_x = 480
sc.render.resolution_y = 270
sc.view_settings.view_transform = 'AgX'
if ENGINE == "eevee":
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 16
else:
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 16
    sc.cycles.device = 'CPU'
sc.render.filepath = os.path.join(OUTDIR, "frame_")
sc.render.image_settings.file_format = 'PNG'
arm = bpy.data.objects["MARS_rig_v2"]
head_obj = bpy.data.objects["MARS_LOD2_proper"]

def light(name, typ, loc, energy, rot=None):
    o = bpy.data.objects.get(name)
    if o is None:
        o = bpy.data.objects.new(name, bpy.data.lights.new(name, typ))
        bpy.context.collection.objects.link(o)
    o.data.energy = energy
    o.location = Vector(loc)
    if rot: o.rotation_euler = rot
    return o
light("Key", 'SUN', (0, 0, 0), 3.0, (math.radians(35), 0, math.radians(25)))
light("Fill", 'POINT', (-1.8, -2.0, 1.2), 250)
light("Rim", 'POINT', (1.5, 2.0, 2.2), 300)
light("MouthLight", 'POINT', (0, -1.2, 0.25), 60)
sc.world = bpy.data.worlds.new("World")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
cam = bpy.data.objects.new("CamClip", bpy.data.cameras.new("CamClip"))
cam.data.lens = 50
cam.location = Vector((0, -3.0, 0.45))
d = Vector((0, 0, 0.42)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.collection.objects.link(cam)
sc.camera = cam

# ---------- keyframe helpers ----------
def kf_prop(frame, value):
    sc.frame_set(frame)
    arm["jaw_open"] = value
    arm.keyframe_insert(data_path='["jaw_open"]', frame=frame)

def kf_bone(frame, bone_name, rot_xyz_deg):
    sc.frame_set(frame)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones[bone_name]
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = tuple(math.radians(v) for v in rot_xyz_deg)
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode='OBJECT')

def kf_key(frame, key_name, value):
    sc.frame_set(frame)
    kb = head_obj.data.shape_keys.key_blocks[key_name]
    kb.value = value
    kb.keyframe_insert(data_path="value", frame=frame)

# ---------- the performance (frames) ----------
# jaw: closed, opens wide 12-30, closes 30-48, talking pulse 54-66
for f, v in [(0, 0.0), (12, 0.0), (30, 1.0), (48, 0.0), (54, 0.0), (60, 0.7), (66, 0.0), (71, 0.0)]:
    kf_prop(f, v)
# head yaw (local Y): centre, left 15 (f24), right -15 (f48), centre (f71)
for f, v in [(0, 0.0), (24, 15.0), (48, -15.0), (71, 0.0)]:
    kf_bone(f, "head", (0, v, 0))
# eyes look: forward, left (f20), right (f44), forward (f60)
for f, v in [(0, 0.0), (20, 15.0), (44, -15.0), (60, 0.0)]:
    kf_bone(f, "eye.L", (0, 0, v))
    kf_bone(f, "eye.R", (0, 0, v))
# blink at f50-56 (both lids)
for f, v in [(50, 0.0), (53, 1.0), (56, 0.0)]:
    kf_key(f, "blink_L", v)
    kf_key(f, "blink_R", v)
# AA talking shape with the f54-66 jaw pulse
for f, v in [(54, 0.0), (60, 1.0), (66, 0.0)]:
    kf_key(f, "AA", v)
# dread sway: follow the head turn with a lag + a little extra swing
for f, v in [(0, 0.0), (27, 5.0), (51, -5.0), (71, 0.0)]:
    for nm in ("dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"):
        kf_bone(f, nm, (0, v, 0))
# Interpolation is Blender's default Bezier (smooth) for keyframe_insert;
# no manual pass needed (the 5.x layered-action API moved fcurves and the
# old access pattern breaks the script).

print(f"CLIP keyframed: {NFRAMES} frames @{FPS}fps engine {ENGINE}")
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_clip.blend")
for f in range(NFRAMES):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUTDIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f}/{NFRAMES-1}")
print("CLIP FRAMES DONE")
