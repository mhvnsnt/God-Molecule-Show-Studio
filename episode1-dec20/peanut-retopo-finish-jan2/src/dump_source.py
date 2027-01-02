import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath='peanut_flapweld_jan1.blend')
o=bpy.data.objects['Peanut']; me=o.data
me.calc_loop_triangles()
tris=np.array([t.vertices[:] for t in me.loop_triangles],np.int32)
out={'tris':tris}
for kb in me.shape_keys.key_blocks:
    co=np.empty(len(me.vertices)*3,np.float32); kb.data.foreach_get('co',co)
    out['key_'+kb.name]=co.reshape(-1,3)
np.savez_compressed('source_keys_all.npz',**out)
print('dumped',len(out)-1,'keys tris',len(tris))
