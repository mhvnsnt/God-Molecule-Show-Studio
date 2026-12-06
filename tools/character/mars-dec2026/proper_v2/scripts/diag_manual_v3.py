import bpy, math
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.device='CPU'
sc.render.resolution_x=480; sc.render.resolution_y=360
sc.view_settings.view_transform='AgX'
arm=bpy.data.objects["MARS_rig_v2"]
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
cam.data.lens=50; cam.location=Vector((0,-3.0,0.45))
d=Vector((0,0,0.42))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.camera=cam
# DIRECT pose, no driver: set jaw bone rotation + location in POSE mode
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones["jaw"]
pb.rotation_mode='XYZ'
pb.rotation_euler=(math.radians(15),0,0)
pb.location=(0,0,-0.045)
print("manual pose set:", tuple(pb.rotation_euler), tuple(pb.location))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
sc.render.filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/diag_manual_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED manual")
