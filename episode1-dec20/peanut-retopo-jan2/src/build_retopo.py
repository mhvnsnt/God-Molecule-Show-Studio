import bpy, numpy as np, os
bpy.ops.wm.open_mainfile(filepath='peanut_flapweld_jan1.blend')
src=bpy.data.objects['Peanut']
sk=src.data.shape_keys
for k in sk.key_blocks: k.value=0
bpy.ops.wm.obj_import(filepath='peanut_retopo.obj',forward_axis='NEGATIVE_Y',up_axis='Z')
ret=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in bpy.data.objects][0] if False else bpy.context.selected_objects[0]
ret.name='PeanutRetopo'
from mathutils import Matrix
ret.data.transform(Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))); ret.data.update(); ret.matrix_world=Matrix.Identity(4)
print('RETOPO',len(ret.data.vertices),len(ret.data.polygons))
# UV layer + data transfer
if not ret.data.uv_layers: ret.data.uv_layers.new(name='UVMap')
dt=ret.modifiers.new('UVTransfer','DATA_TRANSFER'); dt.object=src; dt.use_loop_data=True; dt.data_types_loops={'UV'}; dt.loop_mapping='POLYINTERP_NEAREST'
bpy.context.view_layer.objects.active=ret; ret.select_set(True)
bpy.ops.object.modifier_apply(modifier=dt.name)
# vertex groups transfer
for gname in ['head','jaw']:
    if gname not in ret.vertex_groups: ret.vertex_groups.new(name=gname)
dt=ret.modifiers.new('WeightTransfer','DATA_TRANSFER'); dt.object=src; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}; dt.vert_mapping='POLYINTERP_NEAREST'
bpy.ops.object.modifier_apply(modifier=dt.name)
# material: simple principled with source color texture only (avoid ORM orange)
mat=bpy.data.materials.new('PeanutRetopoMat'); mat.use_nodes=True
bsdf=mat.node_tree.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value=0.55
tex=mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images['Color_97a43582-a052-4723-8074-cb42cbff4573']
mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
ret.data.materials.append(mat)
# distance gate
from mathutils import kdtree
kd=kdtree.KDTree(len(src.data.vertices))
for i,v in enumerate(src.data.vertices): kd.insert(v.co,i)
kd.balance(); dists=np.array([kd.find(v.co)[2] for v in ret.data.vertices])
print('DIST mean mm',dists.mean()*1000,'p95',np.percentile(dists,95)*1000,'max',dists.max()*1000)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_pilot.blend'))
