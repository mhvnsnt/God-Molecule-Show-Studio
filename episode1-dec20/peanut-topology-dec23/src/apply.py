import bpy, numpy as np, os, json
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/solve.npz')
meta=json.load(open(f'{OUT}/extract_meta.json'))
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/rig/peanut_mouthclamp_rig.blend')
skin=bpy.data.objects['Peanut']; old_me=skin.data
old_mats=list(old_me.materials)
# capture shape-key drivers (name-based data paths)
drivers=[]
sk=old_me.shape_keys
if sk and sk.animation_data:
    for fc in sk.animation_data.drivers:
        drv=fc.driver
        vars_=[]
        for v in drv.variables:
            tgts=[(t.id.name if t.id else None, t.data_path, t.transform_type,
                   t.transform_space, t.bone_target if hasattr(t,'bone_target') else '') for t in v.targets]
            vars_.append((v.name,v.type,tgts))
        drivers.append((fc.data_path,fc.array_index,drv.type,drv.expression,vars_))
print('drivers captured',len(drivers))
pos=s['pos'].astype(float); tris=s['tris']; loop_uv=s['loop_uv'].astype(float)
me=bpy.data.meshes.new('Peanut_topology_dec23')
me.from_pydata(pos.tolist(),[],[tuple(t) for t in tris.tolist()])
me.update()
uvl=me.uv_layers.new(name='UVMap')
uvl.data.foreach_set('uv',loop_uv.reshape(-1,2).astype(np.float32).ravel())
for m in old_mats: me.materials.append(m)
for p in me.polygons: p.use_smooth=True
# jaw weight viz
w=s['wjaw'].astype(float)
ca=me.color_attributes.new(name='jaw_weight_viz',type='FLOAT_COLOR',domain='POINT')
col=np.c_[w,0.25*(1-np.abs(2*w-1)),1-w,np.ones_like(w)]
ca.data.foreach_set('color',col.astype(np.float32).ravel())
skin.data=me
# shape keys in original order
keys=meta['Peanut']['keys']
basis=skin.shape_key_add(name='Basis',from_mix=False)
for k in keys:
    if k=='Basis': continue
    kb=skin.shape_key_add(name=k,from_mix=False)
    co=(pos+s[f'delta_{k}'].astype(float)).astype(np.float32)
    kb.data.foreach_set('co',co.ravel())
    kb.value=0.0
print('shape keys',len(me.shape_keys.key_blocks))
# vertex groups
for gname,gw in [('head',1-w),('jaw',w)]:
    vg=skin.vertex_groups.new(name=gname) if gname not in skin.vertex_groups else skin.vertex_groups[gname]
    # clear existing assignments by removing all then add
    vg.remove(list(range(len(pos))))
    for i in range(len(pos)):
        if gw[i]>0: vg.add([i],float(gw[i]),'REPLACE')
print('weights done')
# restore drivers
if drivers:
    ad=me.shape_keys.animation_data_create()
    for data_path,array_index,dtype,expr,vars_ in drivers:
        fc=ad.drivers.new(data_path,index=array_index)
        fc.driver.type=dtype; fc.driver.expression=expr
        for vname,vtype,tgts in vars_:
            v=fc.driver.variables.new(); v.name=vname; v.type=vtype
            for ti,(idname,dp,tt,ts,bone) in enumerate(tgts):
                t=v.targets[ti]
                if idname and idname in bpy.data.objects: t.id=bpy.data.objects[idname]
                if dp: t.data_path=dp
                try: t.transform_type=tt
                except Exception: pass
                try: t.transform_space=ts
                except Exception: pass
                if bone:
                    try: t.bone_target=bone
                    except Exception: pass
    print('drivers restored',len(ad.drivers))
# remove old mesh if orphan
if old_me.users==0: bpy.data.meshes.remove(old_me)
rig=bpy.data.objects['PeanutRig']
rig['topology_dec23']='weld 106164->96749, components 211->2(+closed side), left mouth patch stitched 181 pairs <=1.82mm, lip-slit strip deleted, mouth nonmanifold cleaned, Delaunay flips+ tangential relax cap0.5mm mouth ROI, delta/weight smoothing on welded graph; teeth/gums/tongue/sock/eyes/brain/skull untouched; blink keys unsmoothed'
os.makedirs(f'{OUT}/rig',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_topology_rig.blend')
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/rig/peanut_topology_rigged.glb',export_format='GLB',
    export_apply=False,export_yup=True,export_morph=True,export_skins=True,export_animations=False,
    export_morph_normal=False,export_morph_tangent=False)
print('SAVED blend+glb')
