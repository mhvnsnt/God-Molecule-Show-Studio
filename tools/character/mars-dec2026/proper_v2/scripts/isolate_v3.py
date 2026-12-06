"""v3 curtain isolation, low-res quick. Loads MARS_LOD2_mouth_v3.blend.
1) wall/cavity material check (print, no render)
2) head-only jaw1 textured closeup
3) head-only jaw1 solid-blue slot0, cavity slot2 KEPT, closeup
4) head+oral jaw1 solid-blue slot0, cavity kept, closeup
If streaks vanish in (3)/(4) -> skin texture/UV stretch. If they stay blue -> geometry.
"""
import bpy, math, os
from mathutils import Vector
BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
sc.render.resolution_x = 480; sc.render.resolution_y = 360
sc.view_settings.view_transform = 'AgX'
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
# material audit
for m in bpy.data.materials:
    print("MAT", m.name, "use_nodes", m.use_nodes)
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                print("  principled base", tuple(round(v,3) for v in n.inputs['Base Color'].default_value), "emission", tuple(round(v,3) for v in n.inputs['Emission Color'].default_value) if 'Emission Color' in n.inputs else None)
print("head materials:", [m.name if m else None for m in head.data.materials])
print("head material slots:", len(head.material_slots))
# count faces by material index in mouth box
import collections
cnt = collections.Counter()
for p in head.data.polygons:
    c = p.center
    if -0.14 < c.x < 0.08 and -0.46 < c.y < -0.38 and 0.19 < c.z < 0.26:
        cnt[p.material_index] += 1
print("mouth-box faces by material_index:", dict(cnt))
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
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    pb = arm.pose.bones["jaw"]; pb.rotation_mode = 'XYZ'
    pb.rotation_euler = (math.radians(15.0) * frac, 0, 0)
    pb.location = (0, 0, -0.045 * frac)
    print("jaw pose", frac, tuple(round(v,4) for v in pb.rotation_euler), tuple(round(v,4) for v in pb.location))
    bpy.ops.object.mode_set(mode='OBJECT')
    for kb in head.data.shape_keys.key_blocks: kb.value = 0.0
    bpy.context.view_layer.update()
oral_names = ["MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK","MARS_EYE_L","MARS_EYE_R","MARS_SOCKET_L","MARS_SOCKET_R"]
def hide_oral(hide):
    for nm in oral_names:
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = hide
def solid_skin():
    m = bpy.data.materials.new("SOLID_BLUE")
    m.use_nodes = True
    bsdf = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bsdf.inputs['Base Color'].default_value = (0.08, 0.25, 0.75, 1)
    bsdf.inputs['Roughness'].default_value = 0.65
    head.data.materials[0] = m
    print("slot0 -> SOLID_BLUE, slot2 =", head.data.materials[2].name if len(head.data.materials) > 2 else None)
# (2) head only, textured, jaw1
hide_oral(True); pose_jaw(1.0)
sc.render.filepath = OUT + "v3_iso_head_textured_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3_iso_head_textured_jaw1")
# (3) head only, solid blue slot0, cavity kept, jaw1
solid_skin()
sc.render.filepath = OUT + "v3_iso_head_solid_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3_iso_head_solid_jaw1")
# (4) head+oral, solid blue slot0, jaw1
hide_oral(False)
sc.render.filepath = OUT + "v3_iso_all_solid_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED v3_iso_all_solid_jaw1")
print("ISOLATE V3 DONE")
