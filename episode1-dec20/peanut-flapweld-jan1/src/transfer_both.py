import bpy, numpy as np, sys
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']; me=o.data
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
C=np.array([0.12,-0.325,-0.235]); R=np.array([0.020,0.04,0.017])
q=np.minimum(np.sum(((V-C)/R)**2,axis=1),np.sum(((V-C*np.array([-1,1,1]))/R)**2,axis=1))
patch=q<1; ring=(q>=1)&(q<4)
print('patch verts',patch.sum(),'ring',ring.sum())
# IDW weights patch->ring (numpy, chunked)
P=V[patch]; Q=V[ring]
W=np.empty((len(P),len(Q)))
for i in range(0,len(P),256):
    d=np.linalg.norm(P[i:i+256,None,:]-Q[None,:,:],axis=2)
    W[i:i+256]=1/np.maximum(d,0.002)**2
W/=W.sum(1,keepdims=True)
for k in me.shape_keys.key_blocks[1:]:
    if k.name.startswith('blink'): continue
    D=np.empty(len(me.vertices)*3); k.data.foreach_get('co',D); D=D.reshape(-1,3)-V
    if np.abs(D[patch]).max()<1e-7: continue
    D[patch]=W@D[ring]
    k.data.foreach_set('co',(V+D).ravel())
# weights transfer jaw/head
for gname in ['jaw','head']:
    g=o.vertex_groups[gname]; w=np.zeros(len(V))
    for v in me.vertices:
        for ge in v.groups:
            if ge.group==g.index: w[v.index]=ge.weight
    w[patch]=W@w[ring]
    g.add(np.where(patch)[0].tolist(),0.0,'REPLACE')
    for i in np.where(patch)[0]: g.add([int(i)],float(w[i]),'REPLACE')
me.update(); bpy.ops.wm.save_as_mainfile(filepath=out); print('SAVED')
