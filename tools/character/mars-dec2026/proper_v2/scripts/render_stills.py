"""Proof stills for MARS proper v2. Cycles 32sp, 960x720, wide framing
(head fills ~45% of frame height; dreads top + chin in frame).
Poses are set through the rig: arm['jaw_open'] 0/0.5/1, shape keys,
eye/head pose bones. Run with an optional shot filter, e.g.
  blender -b --python render_stills.py -- jaw100_front jaw100_threequarter
"""
import bpy, math, sys, os
from mathutils import Vector

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
OUTDIR = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders"
os.makedirs(OUTDIR, exist_ok=True)
WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 32
sc.cycles.device = 'CPU'
sc.render.resolution_x = 960
sc.render.resolution_y = 720
sc.view_settings.view_transform = 'AgX'
arm = bpy.data.objects["MARS_rig_v2"]
head_obj = bpy.data.objects["MARS_LOD2_proper"]
# lights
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

def camera(name, loc, target, lens=50):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = Vector(loc)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam
CAM_FRONT = camera("CamFront", (0, -3.0, 0.45), (0, 0, 0.42), 50)
CAM_TQ = camera("CamTQ", (-1.7, -2.45, 0.55), (0, 0, 0.42), 50)
CAM_MOUTH = camera("CamMouth", (0, -1.35, 0.32), (-0.03, -0.43, 0.23), 85)
CAM_EYE = camera("CamEye", (-0.1, -1.35, 0.48), (-0.02, -0.25, 0.44), 85)

def reset_pose():
    arm["jaw_open"] = 0.0
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.ops.object.mode_set(mode='OBJECT')
    for kb in head_obj.data.shape_keys.key_blocks:
        kb.value = 0.0
    bpy.context.view_layer.update()

def set_pose(jaw=0.0, keys=None, eye=None, head_yaw_deg=0.0):
    reset_pose()
    arm["jaw_open"] = jaw
    if keys:
        for k, v in keys.items():
            head_obj.data.shape_keys.key_blocks[k].value = v
    if eye is not None:
        # eye = ('Z', degrees) applied to both eye bones
        ax, deg = eye
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        for nm in ("eye.L", "eye.R"):
            pb = arm.pose.bones[nm]
            pb.rotation_mode = 'XYZ'
            e = [0, 0, 0]; e['XYZ'.index(ax)] = math.radians(deg)
            pb.rotation_euler = tuple(e)
        bpy.ops.object.mode_set(mode='OBJECT')
    if head_yaw_deg:
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        pb = arm.pose.bones["head"]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, math.radians(head_yaw_deg), 0)
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()

def shot(name, cam, **pose):
    if WANT and name not in WANT:
        return
    set_pose(**pose)
    sc.camera = cam
    sc.render.filepath = os.path.join(OUTDIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)

shot("jaw000_front", CAM_FRONT, jaw=0.0)
shot("jaw000_threequarter", CAM_TQ, jaw=0.0)
shot("jaw050_front", CAM_FRONT, jaw=0.5)
shot("jaw050_threequarter", CAM_TQ, jaw=0.5)
shot("jaw100_front", CAM_FRONT, jaw=1.0)
shot("jaw100_threequarter", CAM_TQ, jaw=1.0)
shot("blink_front", CAM_FRONT, jaw=0.0, keys={"blink_L": 1.0, "blink_R": 1.0})
shot("look_left_front", CAM_FRONT, jaw=0.0, eye=('Z', 15))
shot("look_right_front", CAM_FRONT, jaw=0.0, eye=('Z', -15))
shot("headturn_left", CAM_FRONT, jaw=0.0, head_yaw_deg=15)
shot("mouth_closeup_jaw100", CAM_MOUTH, jaw=1.0)
shot("mouth_closeup_jaw000", CAM_MOUTH, jaw=0.0)
shot("eyes_closeup_open", CAM_EYE, jaw=0.0)
shot("eyes_closeup_blink", CAM_EYE, jaw=0.0, keys={"blink_L": 1.0, "blink_R": 1.0})
shot("aa_front", CAM_FRONT, jaw=0.5, keys={"AA": 1.0})
shot("oh_front", CAM_FRONT, jaw=0.5, keys={"OH": 1.0})
print("STILLS DONE")
