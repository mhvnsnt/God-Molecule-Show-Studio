import bpy, numpy as np, os
bpy.ops.wm.open_mainfile(filepath='peanut_flapweld_jan1.blend')
with bpy.data.libraries.load(os.path.abspath('peanut_retopo_baked.blend')) as (df,dt):
    dt.objects=['PeanutRetopo']
ret=bpy.data.objects['PeanutRetopo']; bpy.context.scene.collection.objects.link(ret)
# shape keys
keys=np.load('retopo_keys.npz')
ret.shape_key_add(name='Basis')
for k in keys.files:
    sk=ret.shape_key_add(name=k); sk.data.foreach_set('co',keys[k].astype(np.float32).ravel())
# corrective smooth modifier live
cs=ret.modifiers.new('CorrectiveSmooth','CORRECTIVE_SMOOTH'); cs.factor=0.5; cs.iterations=10; cs.use_only_smooth=True
# armature
rig=bpy.data.objects['PeanutRig']
mod=ret.modifiers.new('Armature','ARMATURE'); mod.object=rig; ret.parent=rig
# normalize weights via ops
bpy.context.view_layer.objects.active=ret; ret.select_set(True)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
try:
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
except Exception as e: print('weight ops',e)
bpy.ops.object.mode_set(mode='OBJECT')
# remove old soup skin
old=bpy.data.objects['Peanut']; bpy.data.objects.remove(old,do_unlink=True)
ret.name='Peanut'
# pack baked images
for im in bpy.data.images:
    if im.name.startswith('PeanutRetopo_'):
        try: im.pack()
        except Exception as e: print('pack',e)
print('FINAL objects',[o.name for o in bpy.data.objects])
print('verts',len(ret.data.vertices),'polys',len(ret.data.polygons),'keys',len(ret.data.shape_keys.key_blocks))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_final.blend'))
