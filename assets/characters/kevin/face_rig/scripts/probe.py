import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/user/work/kevin/kevin_tripo_A1_dec.glb")
for o in bpy.data.objects: print(o.name, o.type, o.parent.name if o.parent else None, tuple(round(x,3) for x in o.location), tuple(round(x,3) for x in o.rotation_euler), tuple(round(x,3) for x in o.scale))
mo=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='Icosphere'][0]
me=mo.data; print("verts",len(me.vertices),"faces",len(me.polygons),"uv",[u.name for u in me.uv_layers],"mats",[m.name for m in me.materials], "mods",[m.type for m in mo.modifiers])
ev=mo.evaluated_get(bpy.context.evaluated_depsgraph_get())
R=np.array([v.co[:] for v in me.vertices]); E=np.array([v.co[:] for v in ev.data.vertices])
M=np.array(mo.matrix_world); Rw=(np.c_[R,np.ones(len(R))]@M.T)[:,:3]; Ew=(np.c_[E,np.ones(len(E))]@np.array(ev.matrix_world).T)[:,:3]
# fit affine Ew = A Rw + t
X=np.c_[Rw,np.ones(len(Rw))]; sol,res,_,_=np.linalg.lstsq(X,Ew,rcond=None); err=np.abs(X@sol-Ew).max()
print("affine fit max err",err); print(sol.T.round(4))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for b in arm.pose.bones:
    if b.name in("Hips","Spine","Head","Neck"): print(b.name, np.array(b.matrix_basis).round(3).tolist())
print([a.name for a in bpy.data.actions])
