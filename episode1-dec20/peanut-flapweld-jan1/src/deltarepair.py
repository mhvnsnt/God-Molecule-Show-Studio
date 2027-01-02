import bpy,numpy as np,sys
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']; me=o.data; me.calc_loop_triangles()
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
T=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
el=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
roi=(np.abs(V[:,0])<0.19)&(V[:,2]>-0.40)&(V[:,2]<-0.10)&(V[:,1]<-0.12)
short=E[(el<0.0025)&roi[E[:,0]]&roi[E[:,1]]]
for k in me.shape_keys.key_blocks[1:]:
    if k.name.startswith('blink'): continue
    D=np.empty(len(me.vertices)*3); k.data.foreach_get('co',D); D=D.reshape(-1,3)-V
    if np.abs(D[roi]).max()<1e-6: continue
    for it in range(40):
        jump=np.linalg.norm(D[short[:,0]]-D[short[:,1]],axis=1); bad=jump>0.0015
        if not bad.any(): break
        acc=np.zeros_like(D); cnt=np.zeros(len(V))
        np.add.at(acc,short[bad,0],D[short[bad,1]]); np.add.at(cnt,short[bad,0],1)
        np.add.at(acc,short[bad,1],D[short[bad,0]]); np.add.at(cnt,short[bad,1],1)
        m=cnt>0; D[m]=0.5*D[m]+0.5*(acc[m]/cnt[m,None])
    k.data.foreach_set('co',(V+D).ravel())
me.update(); bpy.ops.wm.save_as_mainfile(filepath=out); print('SAVED')
