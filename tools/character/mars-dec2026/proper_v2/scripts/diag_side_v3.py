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
def cam(name,loc,target,lens=50):
    c=bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.collection.objects.link(c)
    c.data.lens=lens; c.location=Vector(loc)
    d=Vector(target)-c.location; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    return c
side=cam("Side",(-2.5,-0.6,0.35),(0,0,0.35),50)
front=cam("Front",(0,-3.0,0.45),(0,0,0.42),50)
arm["jaw_open"]=1.0
sc.camera=side
sc.render.filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/diag_side_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED side")
# solid blue: replace head material with plain blue principled, no texture
mat=bpy.data.materials.new("SOLIDBLUE")
mat.use_nodes=True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.1,0.3,0.9,1.0)
head.data.materials.clear()
head.data.materials.append(mat)
sc.camera=front
sc.render.filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/diag_solidblue_jaw1.png"
bpy.ops.render.render(write_still=True); print("RENDERED solidblue")
