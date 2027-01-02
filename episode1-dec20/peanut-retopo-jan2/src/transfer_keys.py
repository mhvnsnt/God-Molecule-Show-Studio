import numpy as np, trimesh
src=np.load('source_keys.npz'); basis=src['key_Basis']; tris=src['tris']
ret=np.load('retopo_verts.npz')['verts']
mesh=trimesh.Trimesh(vertices=basis,faces=tris,process=False)
closest,dist,tri_id=trimesh.proximity.closest_point(mesh,ret)
print('surface dist mean mm',dist.mean()*1000,'p95',np.percentile(dist,95)*1000,'max',dist.max()*1000)
# barycentric
tri=basis[tris[tri_id]]
bary=trimesh.triangles.points_to_barycentric(tri,closest)
keys=['blink_L','blink_R','jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile','frown','brow_raise','brow_furrow','squint','cheek_raise','nose_wrinkle','upper_lip_raise','lower_lip_depress','chin_raise','jawline','nostril_flare']
out={}
for k in keys:
    if 'key_'+k not in src: print('missing',k); continue
    delta=src['key_'+k]-basis
    d=np.einsum('ij,ijk->ik',bary,delta[tris[tri_id]])
    out[k]=(ret+d).astype(np.float32)
    print(k,'max delta mm',np.linalg.norm(d,axis=1).max()*1000)
np.savez_compressed('retopo_keys.npz',**out)
