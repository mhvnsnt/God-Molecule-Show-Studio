import numpy as np, json
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
d=np.load(f'{OUT}/extract.npz'); meta=json.load(open(f'{OUT}/extract_meta.json'))
solve={k:v.copy() for k,v in np.load(f'{OUT}/solve.npz').items()}
pos=d['Peanut_basis']; tris=d['Peanut_tris']
e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
n,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
sizes=np.bincount(lab)
flap=np.isin(lab,[140,75]); print('flap comps 140/75 verts',int(flap.sum()),sizes[140],sizes[75])
big=(sizes[lab]>900)
tree=cKDTree(pos[big]); dist,idx=tree.query(pos[flap],k=8)
big_idx=np.flatnonzero(big)[idx]; wgt=1/np.maximum(dist,1e-4); wgt/=wgt.sum(1,keepdims=True)
print('flap dist to big surf mm p50/p95',np.percentile(dist[:,0]*1000,[50,95]).round(1))
for k in meta['Peanut']['keys']:
    if k=='Basis' or k.startswith('blink'): continue
    delta=solve[f'skin_delta_{k}']
    clamped=np.einsum('ij,ijk->ik',wgt,delta[big_idx])
    delta[flap]=0.15*delta[flap]+0.85*clamped; solve[f'skin_delta_{k}']=delta
w=solve['skin_w_jaw']; w[flap]=0.15*w[flap]+0.85*np.einsum('ij,ij->i',wgt,w[big_idx])
solve['skin_w_jaw']=np.clip(w,0,1)
# basis flatten within flap comps, cap 4mm
se=np.unique(np.sort(e,axis=1),axis=0); se=se[flap[se[:,0]]&flap[se[:,1]]]
A=csr_matrix((np.ones(len(se)*2),(np.r_[se[:,0],se[:,1]],np.r_[se[:,1],se[:,0]])),shape=(len(pos),len(pos)))
deg=np.asarray(A.sum(1)).ravel(); X=solve['skin_basis'].copy(); X0=X.copy()
for _ in range(50):
    avg=(A@X)/np.maximum(deg,1e-9)[:,None]; Xn=X+0.5*(avg-X); X=np.where(flap[:,None],Xn,X)
move=X-X0; mn=np.linalg.norm(move,axis=1); move*=np.minimum(1,0.004/np.maximum(mn,1e-12))[:,None]
solve['skin_basis']=X0+move
print('flap basis move mm mean/max',round(float(np.linalg.norm(move[flap],axis=1).mean()*1000),2),
      round(float(np.linalg.norm(move[flap],axis=1).max()*1000),2))
np.savez_compressed(f'{OUT}/solve.npz',**solve); print('CLAMP6 DONE')
