import numpy as np, json
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
d=np.load(f'{OUT}/extract.npz')
solve={k:v.copy() for k,v in np.load(f'{OUT}/solve.npz').items()}
# revert sock expansion to extract basis
solve['GNM_MouthSock_basis']=d['GNM_MouthSock_basis'].copy()
pos=d['Peanut_basis']; tris=d['Peanut_tris']
e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
n,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
sizes=np.bincount(lab)
box=(np.abs(pos[:,0])>0.07)&(np.abs(pos[:,0])<0.17)&(pos[:,1]<-0.27)&(pos[:,2]>-0.30)&(pos[:,2]<-0.20)
strip=np.zeros(len(pos),bool)
for c in range(n):
    m=lab==c
    if sizes[c]<350 and box[m].sum()>0.5*sizes[c]: strip|=m
big=sizes[lab]>900
basis=solve['skin_basis']
tree=cKDTree(basis[big]); dist,idx=tree.query(basis[strip],k=6)
big_idx=np.flatnonzero(big)[idx]; wgt=1/np.maximum(dist,2e-3); wgt/=wgt.sum(1,keepdims=True)
target=np.einsum('ij,ijk->ik',wgt,basis[big_idx])
# only pull verts far from big surface (folded flap), keep near-surface strip verts
pull=np.clip((dist[:,0]-0.004)/0.012,0,1)*0.9
new=basis[strip]*(1-pull[:,None])+target*pull[:,None]
print('strip verts',int(strip.sum()),'pulled>0.1',int((pull>0.1).sum()),
      'move mm mean/max',round(float(np.linalg.norm(new-basis[strip],axis=1).mean()*1000),2),
      round(float(np.linalg.norm(new-basis[strip],axis=1).max()*1000),2),
      'dist to big surf mm p50/p95/max',np.percentile(dist[:,0]*1000,[50,95,100]).round(1))
basis[strip]=new; solve['skin_basis']=basis
np.savez_compressed(f'{OUT}/solve.npz',**solve)
print('CLAMP4 DONE')
