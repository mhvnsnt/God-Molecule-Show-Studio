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
head=bpy.data.objects["MARS_LOD2_proper"]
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
oral=["MARS_TEETH_UPPER","MARS_TEETH_LOWER","MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK","MARS_EYE_L","MARS_EYE_R","MARS_SOCKET_L","MARS_SOCKET_R"]
def render(name):
    sc.render.filepath=f"/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/{name}.png"
    bpy.ops.render.render(write_still=True); print("RENDERED", name)
arm["jaw_open"]=1.0
# B: head hidden, oral only
head.hide_render=True
render("iso_head_hidden_jaw1")
head.hide_render=False
# C: oral hidden, head only
for n in oral:
    o=bpy.data.objects.get(n)
    if o: o.hide_render=True
render("iso_oral_hidden_jaw1")
for n in oral:
    o=bpy.data.objects.get(n)
    if o: o.hide_render=False
