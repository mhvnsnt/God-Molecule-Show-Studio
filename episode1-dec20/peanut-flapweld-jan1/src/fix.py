import bpy, bmesh, numpy as np, sys
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']; me=o.data
print('before verts',len(me.vertices),'polys',len(me.polygons))
bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.delete_loose(use_verts=True,use_edges=True,use_faces=False)
bpy.ops.mesh.dissolve_degenerate(threshold=0.0001)
bpy.ops.mesh.normals_make_consistent(inside=False)
# fill tiny holes only (<=8 sides): mouth/eye loops are 269+ sides, untouched
bpy.ops.mesh.fill_holes(sides=8)
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
print('after cleanup verts',len(me.vertices),'polys',len(me.polygons))
# ROI merge by distance via bmesh weld of near-duplicate verts in mouth ROI
bm=bmesh.new(); bm.from_mesh(me)
roi=[v for v in bm.verts if abs(v.co.x)<0.19 and -0.40<v.co.z<-0.10 and v.co.y<-0.12]
print('roi verts',len(roi))
res=bmesh.ops.remove_doubles(bm,verts=roi,dist=0.0004)
print('remove_doubles done',res)
bm.to_mesh(me); bm.free(); me.update()
print('after weld verts',len(me.vertices),'polys',len(me.polygons))
# weight smooth all groups then normalize + limit total (Blender standard ops)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o]):
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=0.5,repeat=5)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    bpy.ops.object.vertex_group_limit_total(limit=4)
bpy.ops.object.mode_set(mode='OBJECT')
# delta discontinuity repair: mouth/face keys, ROI, short-edge jumps
me.calc_loop_triangles()
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
T=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
el=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
roi_mask=(np.abs(V[:,0])<0.19)&(V[:,2]>-0.40)&(V[:,2]<-0.10)&(V[:,1]<-0.12)
short=E[(el<0.0025)&roi_mask[E[:,0]]&roi_mask[E[:,1]]]
print('short ROI edges',len(short))
for k in me.shape_keys.key_blocks[1:]:
    if k.name.startswith('blink'): continue
    D=np.empty(len(me.vertices)*3); k.data.foreach_get('co',D); D=D.reshape(-1,3)-V
    if np.abs(D[roi_mask]).max()<1e-6: continue
    for it in range(30):
        jump=np.linalg.norm(D[short[:,0]]-D[short[:,1]],axis=1)
        bad=jump>0.0015
        if not bad.any(): break
        acc=np.zeros_like(D); cnt=np.zeros(len(V))
        for a,b in short[bad]:
            acc[a]+=D[b]; cnt[a]+=1; acc[b]+=D[a]; cnt[b]+=1
        m=cnt>0
        D[m]=0.5*D[m]+0.5*(acc[m]/cnt[m,None])
    k.data.foreach_set('co',(V+D).ravel())
    print('key repaired',k.name,'iters',it+1)
me.update()
# corrective smooth stronger
for mod in o.modifiers:
    if mod.type=='CORRECTIVE_SMOOTH':
        mod.factor=0.9; mod.iterations=50; print('corrective',mod.name,mod.factor,mod.iterations)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED',out)
