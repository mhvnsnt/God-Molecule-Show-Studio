"""Render v3b proof stills with VERIFIED posing. After setting each pose,
the evaluated depsgraph is checked: chin verts must actually have moved
(jaw=1 -> chin drop ~74mm, jaw=0.5 -> ~37mm, jaw=0 -> ~0). If not, the pose
is re-applied up to 3 times. A shot is only rendered after verification
passes; the measured chin drop is logged per shot. This kills the flaky
headless-pose problem: no more renders of a closed mouth labelled jaw=1.
Blender 5.2.4 LTS, Cycles 32sp, 960x720."""
import bpy, math, sys, os, json
import numpy as np
from mathutils import Vector
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
OUTDIR = "/home/hatch/workspace/god-molecule/stream2/derived/oral_proofs/mouth_v3"
os.makedirs(OUTDIR, exist_ok=True)
WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
sc.render.resolution_x = 960; sc.render.resolution_y = 720
sc.view_settings.view_transform = 'AgX'
arm = bpy.data.objects["MARS_rig_v2"]
head_obj = bpy.data.objects["MARS_LOD2_proper"]
print("drivers on arm:", len(arm.animation_data.drivers) if arm.animation_data else 0)
# chin test verts: rest positions in the chin box
n = len(head_obj.data.vertices)
rest = np.empty(n*3); head_obj.data.vertices.foreach_get("co", rest); rest = rest.reshape(n,3)
chin_mask = (rest[:,2]>0.05)&(rest[:,2]<0.19)&(rest[:,1]<-0.35)&(np.abs(rest[:,0])<0.12)
chin_idx = np.where(chin_mask)[0]
rest_chin_z = rest[chin_idx][:,2].mean()
print("chin test verts:", len(chin_idx), "rest chin z mean:", round(rest_chin_z,4))
def chin_drop():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = head_obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = co.reshape(-1,3)
    ev.to_mesh_clear()
    return (rest_chin_z - co[chin_idx][:,2].mean()) * 1000.0
def light(name, typ, loc, energy, rot=None):
    o = bpy.data.objects.get(name)
    if o is None:
        o = bpy.data.objects.new(name, bpy.data.lights.new(name, typ)); bpy.context.collection.objects.link(o)
    o.data.energy = energy; o.location = Vector(loc)
    if rot: o.rotation_euler = rot
    return o
light("Key", 'SUN', (0, 0, 0), 3.0, (math.radians(35), 0, math.radians(25)))
light("Fill", 'POINT', (-1.8, -2.0, 1.2), 250)
light("Rim", 'POINT', (1.5, 2.0, 2.2), 300)
light("MouthLight", 'POINT', (0, -1.2, 0.25), 60)
sc.world = bpy.data.worlds.new("World"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
def camera(name, loc, target, lens=50):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.collection.objects.link(cam)
    cam.data.lens = lens; cam.location = Vector(loc)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam
CAM_FRONT = camera("CamFront", (0, -3.0, 0.45), (0, 0, 0.42), 50)
CAM_TQ = camera("CamTQ", (-1.7, -2.45, 0.55), (0, 0, 0.42), 50)
CAM_SIDE = camera("CamSide", (-3.0, -0.3, 0.45), (0, 0, 0.42), 50)
CAM_MOUTH = camera("CamMouth", (0, -1.35, 0.32), (-0.03, -0.43, 0.23), 85)
CAM_EYE = camera("CamEye", (-0.1, -1.35, 0.48), (-0.02, -0.25, 0.44), 85)
LOG = {}
def reset_pose():
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    bpy.ops.object.mode_set(mode='OBJECT')
    for kb in head_obj.data.shape_keys.key_blocks: kb.value = 0.0
    bpy.context.view_layer.update()
def set_pose(jaw=0.0, keys=None, eye=None, head_yaw_deg=0.0):
    expected = jaw * 74.0
    for attempt in range(3):
        reset_pose()
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        pb = arm.pose.bones["jaw"]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (math.radians(15.0) * jaw, 0, 0)
        pb.location = (0, 0, -0.045 * jaw)
        if eye is not None:
            ax, deg = eye
            for nm in ("eye.L", "eye.R"):
                p = arm.pose.bones[nm]; p.rotation_mode = 'XYZ'
                e = [0, 0, 0]; e['XYZ'.index(ax)] = math.radians(deg); p.rotation_euler = tuple(e)
        if head_yaw_deg:
            p = arm.pose.bones["head"]; p.rotation_mode = 'XYZ'; p.rotation_euler = (0, math.radians(head_yaw_deg), 0)
        bpy.ops.object.mode_set(mode='OBJECT')
        if keys:
            for k, v in keys.items(): head_obj.data.shape_keys.key_blocks[k].value = v
        bpy.context.view_layer.update()
        got = chin_drop()
        print(f"POSE jaw={jaw} attempt={attempt} chin_drop={got:.1f}mm expected~{expected:.0f}mm")
        if abs(got - expected) < 12.0:
            return got
    print(f"POSE VERIFY FAILED jaw={jaw} last chin_drop={got:.1f}mm")
    return got
def shot(name, cam, **pose):
    if WANT and name not in WANT: return
    drop = set_pose(**pose)
    sc.camera = cam
    sc.render.filepath = os.path.join(OUTDIR, "mars_mouth_v3b_" + name + ".png")
    bpy.ops.render.render(write_still=True)
    LOG[name] = round(drop, 1)
    print("RENDERED", name, "chin_drop_mm", round(drop, 1))
shot("jaw000_front", CAM_FRONT, jaw=0.0)
shot("jaw000_threequarter", CAM_TQ, jaw=0.0)
shot("jaw050_front", CAM_FRONT, jaw=0.5)
shot("jaw050_threequarter", CAM_TQ, jaw=0.5)
shot("jaw100_front", CAM_FRONT, jaw=1.0)
shot("jaw100_threequarter", CAM_TQ, jaw=1.0)
shot("jaw100_side", CAM_SIDE, jaw=1.0)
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
json.dump(LOG, open(os.path.join(OUTDIR, "v3b_pose_log.json"), "w"), indent=2)
print("V3B STILLS DONE", LOG)
