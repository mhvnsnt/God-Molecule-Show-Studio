import bpy, os
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_pilot.blend')
src=bpy.data.objects['Peanut']; ret=bpy.data.objects['PeanutRetopo']
for o in list(bpy.data.objects):
    if o not in (src,ret): bpy.data.objects.remove(o,do_unlink=True)
for im in list(bpy.data.images):
    if not im.name.startswith('Color_'): bpy.data.images.remove(im)
for im in bpy.data.images:
    if im.size[0]>1024: im.scale(1024,1024)
# simple source material for bake
smat=bpy.data.materials.new('BakeSource'); smat.use_nodes=True
sb=smat.node_tree.nodes['Principled BSDF']; sb.inputs['Roughness'].default_value=1.0; sb.inputs['Metallic'].default_value=0.0
st=smat.node_tree.nodes.new('ShaderNodeTexImage'); st.image=[im for im in bpy.data.images if im.name.startswith('Color_')][0]
smat.node_tree.links.new(st.outputs['Color'],sb.inputs['Base Color'])
src.data.materials.clear(); src.data.materials.append(smat)
# clean unwrap
bpy.context.view_layer.objects.active=ret; ret.select_set(True); src.select_set(False)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0.003)
bpy.ops.object.mode_set(mode='OBJECT')
# bake images
def bake_image(name,noncolor=False):
    im=bpy.data.images.new(name,1024,1024,alpha=False)
    if noncolor: im.colorspace_settings.name='Non-Color'
    return im
diff=bake_image('PeanutRetopo_Diffuse'); norm=bake_image('PeanutRetopo_Normal',True)
mat=ret.data.materials[0]; nt=mat.node_tree
# add bake target nodes
for im in (diff,norm):
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=im; n.name='BAKE_'+im.name
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=1; scene.cycles.device='CPU'; scene.render.threads_mode='FIXED'; scene.render.threads=1; scene.cycles.use_denoising=False
scene.render.bake.use_selected_to_active=True; scene.render.bake.cage_extrusion=0.01; scene.render.bake.max_ray_distance=0.05; scene.render.bake.margin=8
src.select_set(True); ret.select_set(True); bpy.context.view_layer.objects.active=ret
for im,btype in [(diff,'DIFFUSE'),(norm,'NORMAL')]:
    for n in nt.nodes: n.select=False
    node=nt.nodes['BAKE_'+im.name]; node.select=True; nt.nodes.active=node
    if btype=='DIFFUSE':
        scene.render.bake.use_pass_direct=False; scene.render.bake.use_pass_indirect=False; scene.render.bake.use_pass_color=True
    bpy.ops.object.bake(type=btype)
    im.filepath_raw=os.path.abspath(im.name+'.png'); im.file_format='PNG'; im.save()
    print('BAKED',im.name)
# wire material to baked
bsdf=nt.nodes['Principled BSDF']
for l in list(bsdf.inputs['Base Color'].links): nt.links.remove(l)
nt.links.new(nt.nodes['BAKE_PeanutRetopo_Diffuse'].outputs['Color'],bsdf.inputs['Base Color'])
nmap=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nt.nodes['BAKE_PeanutRetopo_Normal'].outputs['Color'],nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'],bsdf.inputs['Normal'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_baked.blend'))
print('SAVED')
