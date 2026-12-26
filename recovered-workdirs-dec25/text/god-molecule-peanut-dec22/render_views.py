import bpy, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/hatch/workspace/god-molecule-peanut-dec22/model/peanut_production.glb')
obj=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
obj.name='Peanut'
# world
w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
w.node_tree.nodes['Background'].inputs[1].default_value=1.0
# lights
for name,loc,energy in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2),500)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=energy
    lo=bpy.data.objects.new(name,ld); lo.location=loc; bpy.context.scene.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=50
co=bpy.data.objects.new('cam',cam); bpy.context.scene.collection.objects.link(co); bpy.context.scene.camera=co
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=640; sc.render.resolution_y=640; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
out='/home/hatch/workspace/god-molecule-peanut-dec22/views'; os.makedirs(out,exist_ok=True)
def look(co,target):
    d=Vector(target)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
views={'front_minusY':(0,-2.4,0.05),'front_plusY':(0,2.4,0.05),'side_plusX':(2.4,0,0.05),'threequarter':(1.6,-1.8,0.35)}
for name,loc in views.items():
    co.location=loc; look(co,(0,0,0.02))
    sc.render.filepath=f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
    print('RENDERED',name)
