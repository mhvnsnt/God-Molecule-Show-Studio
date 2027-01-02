import numpy as np, trimesh, json
src=np.load('source_keys_all.npz'); basis=src['key_Basis']; tris=src['tris']
ret=np.load('retopo_basis.npy')
mesh=trimesh.Trimesh(vertices=basis,faces=tris,process=False)
closest,dist,tri_id=trimesh.proximity.closest_point(mesh,ret)
print('dist mean mm',dist.mean()*1000,'p95',np.percentile(dist,95)*1000,'max',dist.max()*1000)
tri=basis[tris[tri_id]]
bary=trimesh.triangles.points_to_barycentric(tri,closest)
out={}; stats={}
for name in src.files:
    if not name.startswith('key_') or name=='key_Basis': continue
    k=name[4:]; delta=src[name]-basis
    d=np.einsum('ij,ijk->ik',bary,delta[tris[tri_id]])
    if k in ('blink_L','blink_R'): d=d*1.22  # close white slit fully
    out[k]=(ret+d).astype(np.float32)
    stats[k]=float(np.linalg.norm(d,axis=1).max()*1000)
np.savez_compressed('retopo_keys_all.npz',**out)
json.dump(stats,open('key_stats.json','w'),indent=1)
print('keys transferred',len(out))
print('blink max mm',stats['blink_L'],stats['blink_R'])
