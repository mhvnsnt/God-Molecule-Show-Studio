import bpy, bmesh, numpy as np, os
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath='peanut_finish_geom.blend')
o=bpy.data.objects['Peanut']; me=o.data
# fix nonmanifold: delete smallest face sharing an edge used >2
cnt=defaultdict(list)
for p in me.polygons:
    vs=list(p.vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]): cnt[tuple(sorted((a,b)))].append(p.index)
bad=[e for e,fs in cnt.items() if len(fs)>2]
print('nonman edges',bad)
if bad:
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill=[]
    for e in bad:
        fs=cnt[e]; kill.append(min(fs,key=lambda i:bm.faces[i].calc_area()))
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in set(kill)],context='FACES_ONLY')
    bm.to_mesh(me); bm.free(); me.update(); print('deleted dup fill faces',kill)
# append source soup for bake + drivers
with bpy.data.libraries.load(os.path.abspath('peanut_flapweld_jan1.blend')) as (df,dt):
    dt.objects=['Peanut']
src=[x for x in dt.objects][0]; src.name='BakeSource'
bpy.context.scene.collection.objects.link(src)
# shape keys all
keys=np.load('retopo_keys_all.npz')
o.shape_key_add(name='Basis')
for k in keys.files:
    sk=o.shape_key_add(name=k); sk.data.foreach_set('co',keys[k].astype(np.float32).ravel())
print('keys',len(me.shape_keys.key_blocks))
# copy drivers from source
sdrivers=src.data.shape_keys.animation_data.drivers if src.data.shape_keys.animation_data else []
rig=bpy.data.objects['PeanutRig']
for d in sdrivers:
    name=d.data_path.split('"')[1]
    if name not in me.shape_keys.key_blocks: continue
    nd=me.shape_keys.driver_add(f'key_blocks["{name}"].value')
    nd.driver.type=d.driver.type; nd.driver.expression=d.driver.expression
    for v in d.driver.variables:
        nv=nd.driver.variables.new(); nv.name=v.name; nv.type=v.type
        for t,nt in zip(v.targets,nv.targets):
            nt.id=rig; nt.data_path=t.data_path
print('drivers copied',len(me.shape_keys.animation_data.drivers))
# corrective smooth + armature already? check modifiers
print('modifiers',[m.name for m in o.modifiers])
# source bake material 4096 color
img=[im for im in bpy.data.images if im.name.startswith('Color_')][0]
print('source img',img.name,img.size[:])
smat=bpy.data.materials.new('BakeSourceMat'); smat.use_nodes=True
sb=smat.node_tree.nodes['Principled BSDF']; sb.inputs['Roughness'].default_value=1.0
st=smat.node_tree.nodes.new('ShaderNodeTexImage'); st.image=img
smat.node_tree.links.new(st.outputs['Color'],sb.inputs['Base Color'])
src.data.materials.clear(); src.data.materials.append(smat)
for k in src.data.shape_keys.key_blocks: k.value=0
# unwrap retopo
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0.002)
bpy.ops.object.mode_set(mode='OBJECT')
def bake_image(name,noncolor=False):
    im=bpy.data.images.new(name,4096,4096,alpha=False)
    if noncolor: im.colorspace_settings.name='Non-Color'
    return im
diff=bake_image('PeanutFinish_Diffuse'); norm=bake_image('PeanutFinish_Normal',True)
mat=o.data.materials[0]; nt=mat.node_tree
for im in (diff,norm):
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=im; n.name='BAKE_'+im.name
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=1; scene.cycles.device='CPU'
scene.render.threads_mode='FIXED'; scene.render.threads=2; scene.cycles.use_denoising=False
scene.render.bake.use_selected_to_active=True; scene.render.bake.cage_extrusion=0.008; scene.render.bake.max_ray_distance=0.04; scene.render.bake.margin=16
bpy.ops.object.select_all(action='DESELECT'); src.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o
for im,btype in [(diff,'DIFFUSE'),(norm,'NORMAL')]:
    for n in nt.nodes: n.select=False
    node=nt.nodes['BAKE_'+im.name]; node.select=True; nt.nodes.active=node
    if btype=='DIFFUSE':
        scene.render.bake.use_pass_direct=False; scene.render.bake.use_pass_indirect=False; scene.render.bake.use_pass_color=True
    bpy.ops.object.bake(type=btype)
    im.filepath_raw=os.path.abspath(im.name+'.png'); im.file_format='PNG'; im.save()
    print('BAKED',im.name,im.size[:])
bsdf=nt.nodes['Principled BSDF']
for l in list(bsdf.inputs['Base Color'].links): nt.links.remove(l)
nt.links.new(nt.nodes['BAKE_PeanutFinish_Diffuse'].outputs['Color'],bsdf.inputs['Base Color'])
# replace normal map wiring
for n in list(nt.nodes):
    if n.type=='NORMAL_MAP': nt.nodes.remove(n)
nmap=nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(nt.nodes['BAKE_PeanutFinish_Normal'].outputs['Color'],nmap.inputs['Color'])
nt.links.new(nmap.outputs['Normal'],bsdf.inputs['Normal'])
# remove bake source + old images
bpy.data.objects.remove(src,do_unlink=True)
for im in list(bpy.data.images):
    if im.name.startswith('PeanutRetopo_'): bpy.data.images.remove(im)
for im in bpy.data.images:
    if im.name.startswith('PeanutFinish_'):
        try: im.pack()
        except Exception as e: print('pack',e)
for k in me.shape_keys.key_blocks: k.value=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_finish.blend'))
print('SAVED finish verts',len(me.vertices),'polys',len(me.polygons))
