import bpy, numpy as np, os
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_finish.blend')
o=bpy.data.objects['Peanut']; me=o.data
# lip material for roll faces (polys with any vert index >=15484)
mat=bpy.data.materials.new('LipRoll'); mat.use_nodes=True
b=mat.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.42,0.16,0.14,1); b.inputs['Roughness'].default_value=0.5
me.materials.append(mat); idx=len(me.materials)-1
n=0
for p in me.polygons:
    if max(p.vertices)>=15484: p.material_index=idx; n+=1
print('roll faces material',n)
# blink extra closure: verts in eye regions move z toward eye center line, y back
basis=np.array([v.co[:] for v in me.vertices])
for name,cx in [('blink_L',0.14),('blink_R',-0.15)]:
    kb=me.shape_keys.key_blocks[name]
    co=np.empty(len(me.vertices)*3,np.float32); kb.data.foreach_get('co',co); co=co.reshape(-1,3)
    d=np.linalg.norm(basis-np.array([cx,-0.24,0.015]),axis=1)
    w=np.clip(1-d/0.11,0,1)**1.5
    co[:,2]+= (0.012-co[:,2])*w*0.85
    co[:,1]+= 0.012*w
    kb.data.foreach_set('co',co.astype(np.float32).ravel())
    print(name,'adjusted verts',int((w>0.01).sum()))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_retopo_finish.blend'))
print('SAVED')
