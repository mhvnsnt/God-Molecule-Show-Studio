import bpy, math, sys
sys.path.insert(0, "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts")
# replicate render_stills pose path exactly
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.device='CPU'
sc.render.resolution_x=480; sc.render.resolution_y=360
sc.view_settings.view_transform='AgX'
arm=bpy.data.objects["MARS_rig_v2"]
head_obj=bpy.data.objects["MARS_LOD2_proper"]
mat=bpy.data.materials.new("SOLIDBLUE2")
mat.use_nodes=True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.1,0.3,0.9,1.0)
head_obj.data.materials[0]=mat
for n in ["MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK","MARS_EYE_L","MARS_EYE_R","MARS_SOCKET_L","MARS_SOCKET_R"]:
    o=bpy.data.objects.get(n)
    if o: o.hide_render=True
def light(name,typ,loc,energy,rot=None):
    o=bpy.data.objects.get(name)
    if o is None:
        o=bpy.data.objects.new(name, bpy.data.lights.new(name,typ)); bpy.context.collection.objects.link(o)
    o.data.energy=energy; o.location=Vector(loc)
    if rot: o.rotation_euler=rot
    return o
light("Key",'SUN',(0,0,0),3.0,(math.radians(35),0,math.radians(25)))
light("Fill",'POINT',(-1.8,-2.0,1.2),250)
light("MouthLight",'POINT',(0,-1.2,0.25),60)
sc.world=bpy.data.worlds.new("World"); sc.world.use_nodes=True
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(0.04,0.04,0.05,1)
cam=bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam)
cam.data.lens=85; cam.location=Vector((0,-1.35,0.32))
d=Vector((-0.03,-0.43,0.23))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.camera=cam
def reset_pose():
    arm["jaw_open"]=0.0
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    bpy.ops.object.mode_set(mode='OBJECT')
    for kb in head_obj.data.shape_keys.key_blocks: kb.value=0.0
    bpy.context.view_layer.update()
reset_pose()
arm["jaw_open"]=1.0
bpy.context.view_layer.update()
print("eval jaw rot after reset+set:", tuple(round(v,4) for v in arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones["jaw"].rotation_euler))
sc.render.filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/diag_closeup2_solid_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED closeup2")
