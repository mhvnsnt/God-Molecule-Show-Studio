import bpy, numpy as np, os
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
fin=np.load(f'{OUT}/solve_final.npz'); st=np.load(f'{OUT}/solve_stage1.npz')
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend')
def set_co(obj,co,kb_name=None):
    me=obj.data
    dst=me.shape_keys.key_blocks[kb_name].data if kb_name else me.vertices
    dst.foreach_set('co',co.astype(np.float32).ravel())
skin=bpy.data.objects['Peanut']; basis=fin['basis_new'].astype(float)
for kb in skin.data.shape_keys.key_blocks:
    if kb.name=='Basis': continue
    set_co(skin,basis+fin[f'delta_{kb.name}'].astype(float),kb.name)
set_co(skin,basis,'Basis'); set_co(skin,basis)
print('skin basis+72 keys applied')
# rebuild sock mesh from loft
_so=bpy.data.objects['GNM_MouthSock']
_me=bpy.data.meshes.new('GNM_MouthSockMesh')
_sv=st['donor_GNM_MouthSock_basis'].astype(float); _st=st['sock_tris']
_me.from_pydata([tuple(v) for v in _sv],[],[tuple(t) for t in _st]); _me.update()
_me.materials.append(bpy.data.materials['GNM_MouthSock_Cavity'])
_so.data=_me
_so.shape_key_add(name='Basis')
for _k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']: _so.shape_key_add(name=_k)
for _gn in ['head','jaw']:
    if _gn not in _so.vertex_groups: _so.vertex_groups.new(name=_gn)
_w=st['sock_wjaw'].astype(float)
for _i in range(len(_w)):
    _so.vertex_groups['jaw'].add([_i],float(_w[_i]),'REPLACE')
    _so.vertex_groups['head'].add([_i],float(1-_w[_i]),'REPLACE')
print('sock loft mesh rebuilt',len(_sv))
for o_name in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']:
    o=bpy.data.objects[o_name]; b=st[f'donor_{o_name}_basis'].astype(float)
    for kb in o.data.shape_keys.key_blocks:
        if kb.name=='Basis': continue
        set_co(o,b+st[f'donor_{o_name}_key_{kb.name}'].astype(float),kb.name)
    set_co(o,b,'Basis'); set_co(o,b)
    print(o_name,'applied')
for _mn,_col,_rgh in [('GNM_Tongue',(0.16,0.028,0.038,1),0.65),('GNM_Gums',(0.26,0.035,0.045,1),0.65)]:
    _m=bpy.data.materials[_mn]
    for _n in _m.node_tree.nodes:
        if _n.type=='BSDF_PRINCIPLED':
            _n.inputs['Base Color'].default_value=_col; _n.inputs['Roughness'].default_value=_rgh
ao=bpy.data.objects['PeanutRig']
ao['mouth_dec23']='rest seal baked (MM-masked), corner Taubin+delta smoothing, OO purse rebuilt, tongue seated/scaled, gums narrowed/seated, sock expanded/deepened, collision correctives re-solved; blink/jaw bone untouched; voice unassigned'
os.makedirs(f'{OUT}/rig',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_mouth_rig.blend')
# GLB
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/rig/peanut_mouth_rigged.glb',export_format='GLB',
    export_apply=False,export_yup=True,export_morph=True,export_skins=True,export_animations=False,
    export_morph_normal=False,export_morph_tangent=False)
print('SAVED blend+glb')
