"""Bars isolation, verified pose (chin-drop check). v3b blend, low-res.
1) head only, textured, jaw1 closeup
2) head only, slot0 solid blue (slot2 cavity kept), jaw1 closeup
3) head+oral, slot0 solid blue, jaw1 closeup
Also prints MARS_CAVITY principled base + wall face count by material."""
import bpy, math
import numpy as np
from mathutils import Vector
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
sc.render.resolution_x = 480; sc.render.resolution_y = 360
sc.view_settings.view_transform = 'AgX'
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
for m in bpy.data.materials:
    if m.name in ("MARS_CAVITY", "MARS_proper"):
        if m.use_nodes:
            for nd in m.node_tree.nodes:
                print("MAT", m.name, nd.type, tuple(round(v,3) for v in nd.inputs['Base Color'].default_value) if nd.type=='BSDF_PRINCIPLED' else '')
import collections
cnt = collections.Counter(p.material_index for p in head.data.polygons)
print("head faces by material_index:", dict(cnt))
n = len(head.data.vertices)
rest = np.empty(n*3); head.data.vertices.foreach_get("co", rest); rest = rest.reshape(n,3)
chin_idx = np.where((rest[:,2]>0.05)&(rest[:,2]<0.19)&(rest[:,1]<-0.35)&(np.abs(rest[:,0])<0.12))[0]
rest_chin_z = rest[chin_idx][:,2].mean()
def chin_drop():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = head.evaluated_get(dg); me = ev.to_mesh()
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
light("MouthLight", 'POINT', (0, -1.2, 0.25), 60)
sc.world = bpy.data.worlds.new("World"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
cam = bpy.data.objects.new("CamMouth", bpy.data.cameras.new("CamMouth")); bpy.context.collection.objects.link(cam)
cam.data.lens = 85; cam.location = Vector((0, -1.35, 0.32))
d = Vector((-0.03, -0.43, 0.23)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
def pose_jaw(frac):
    for attempt in range(3):
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='POSE')
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
        pb = arm.pose.bones["jaw"]; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (math.radians(15.0) * frac, 0, 0)
        pb.location = (0, 0, -0.045 * frac)
        bpy.ops.object.mode_set(mode='OBJECT')
        for kb in head.data.shape_keys.key_blocks: kb.value = 0.0
        bpy.context.view_layer.update()
        got = chin_drop()
        print(f"pose jaw={frac} attempt={attempt} chin_drop={got:.1f}mm")
        if abs(got - frac*74.0) < 12.0: return got
    return got
oral_names = ["MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK","MARS_EYE_L","MARS_EYE_R","MARS_SOCKET_L","MARS_SOCKET_R"]
def hide_oral(hide):
    for nm in oral_names:
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = hide
hide_oral(True); pose_jaw(1.0)
sc.render.filepath = OUT + "v3b_iso_head_textured_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3b_iso_head_textured_jaw1")
m = bpy.data.materials.new("SOLID_BLUE"); m.use_nodes = True
bsdf = [nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'][0]
bsdf.inputs['Base Color'].default_value = (0.08, 0.25, 0.75, 1)
bsdf.inputs['Roughness'].default_value = 0.65
head.data.materials[0] = m
print("slot0 -> SOLID_BLUE, slot2 =", head.data.materials[2].name if len(head.data.materials) > 2 else None)
sc.render.filepath = OUT + "v3b_iso_head_solid_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3b_iso_head_solid_jaw1")
hide_oral(False)
sc.render.filepath = OUT + "v3b_iso_all_solid_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3b_iso_all_solid_jaw1")
print("ISOLATE BARS DONE")
