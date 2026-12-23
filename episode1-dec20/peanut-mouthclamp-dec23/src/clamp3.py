import numpy as np, json
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
d=np.load(f'{OUT}/extract.npz')
solve={k:v.copy() for k,v in np.load(f'{OUT}/solve.npz').items()}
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
tree=cKDTree(pos[big]); dist,idx=tree.query(pos[strip],k=8)
big_idx=np.flatnonzero(big)[idx]; wgt=1/np.maximum(dist,1e-4); wgt/=wgt.sum(1,keepdims=True)
offset=solve['skin_basis']-pos
solve['skin_basis'][strip]=pos[strip]+np.einsum('ij,ijk->ik',wgt,offset[big_idx])
print('strip basis restored to source+surrounding offset, verts',int(strip.sum()))
np.savez_compressed(f'{OUT}/solve.npz',**solve)
print('CLAMP3 DONE')
