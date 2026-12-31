import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath='peanut_cleanup_weld.blend')
o=bpy.data.objects['Peanut']; me=o.data; ao=bpy.data.objects['PeanutRig']
# ROI vertex group for corrective smooth
vg=o.vertex_groups.new(name='mouth_roi')
idx=[v.index for v in me.vertices if abs(v.co.x)<0.19 and -0.40<v.co.z<-0.10 and v.co.y<-0.12]
vg.add(idx,1.0,'REPLACE')
print('ROI group',len(idx))
mod=o.modifiers.new('CorrectiveSmoothMouth','CORRECTIVE_SMOOTH')
mod.vertex_group='mouth_roi'; mod.factor=0.6; mod.iterations=30; mod.scale=1.0
mod.use_only_smooth=True; mod.use_pin_boundary=True
bpy.context.view_layer.objects.active=o
bpy.ops.object.correctivesmooth_bind(modifier=mod.name)
print('bound')
# talk pose
for k in ao.keys():
    if isinstance(ao[k],float): ao[k]=0.0
ao['jaw_open']=0.6; ao['mouth_AA']=0.9; ao['jawline']=0.5
bpy.context.view_layer.update()
# evaluated positions with modifier
dg=bpy.context.evaluated_depsgraph_get()
ev=o.evaluated_get(dg); em=ev.to_mesh()
pos_mod=np.empty(len(em.vertices)*3); em.vertices.foreach_get('co',pos_mod); pos_mod=pos_mod.reshape(-1,3)
ev.to_mesh_clear()
# without modifier: hide and re-evaluate (shape keys + armature still on)
mod.show_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
ev=o.evaluated_get(dg); em=ev.to_mesh()
pos_raw=np.empty(len(em.vertices)*3); em.vertices.foreach_get('co',pos_raw); pos_raw=pos_raw.reshape(-1,3)
ev.to_mesh_clear()
delta=pos_mod-pos_raw
print('corrective delta mm max',np.linalg.norm(delta,axis=1).max()*1000,'mean ROI',np.linalg.norm(delta[idx],axis=1).mean()*1000)
np.save('corrective_delta.npy',delta)
# remove modifier, add corrective shape key = Basis + delta (driver sqrt(jaw*AA) approx talk)
o.modifiers.remove(mod)
basis=me.shape_keys.key_blocks['Basis']
kb=o.shape_key_add(name='coll_corner_smooth',from_mix=False)
co=np.empty(len(me.vertices)*3); basis.data.foreach_get('co',co); co=co.reshape(-1,3)
# cap delta 6mm
n=np.linalg.norm(delta,axis=1,keepdims=True); delta=np.where(n>0.006,delta*0.006/np.maximum(n,1e-9),delta)
new=co+delta
kb.data.foreach_set('co',new.reshape(-1).astype(np.float32))
# driver
fc=me.shape_keys.animation_data.drivers.new(f'key_blocks["coll_corner_smooth"].value')
fc.driver.type='SCRIPTED'; fc.driver.expression='sqrt(max(a*b,0))'
for var,prop in [('a','jaw_open'),('b','mouth_AA')]:
    v=fc.driver.variables.new(); v.name=var; v.type='SINGLE_PROP'
    v.targets[0].id=ao; v.targets[0].data_path=f'["{prop}"]'
for k in ao.keys():
    if isinstance(ao[k],float): ao[k]=0.0
bpy.ops.wm.save_as_mainfile(filepath='peanut_cleanup_corrective.blend')
print('SAVED corrective keys',len(me.shape_keys.key_blocks))
