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
box=(np.abs(pos[:,0])>0.07)&(np.abs(pos[:,0])<0.17)&(pos[:,1]<-0.27)&(pos[:,2]>-0.30)&(pos[:,2]<-0.20)
strip=np.zeros(len(pos),bool); comps=[]
for c in range(n):
    m=lab==c
    if sizes[c]<350 and box[m].sum()>0.5*sizes[c]:
        strip|=m; comps.append((int(c),int(sizes[c])))
print('strip comps',comps,'verts',int(strip.sum()))
# basis: strong Laplacian flatten on strip subgraph, cap 6mm
se=np.unique(np.sort(e,axis=1),axis=0); se=se[strip[se[:,0]]&strip[se[:,1]]]
A=csr_matrix((np.ones(len(se)*2),(np.r_[se[:,0],se[:,1]],np.r_[se[:,1],se[:,0]])),shape=(len(pos),len(pos)))
deg=np.asarray(A.sum(1)).ravel()
X=solve['skin_basis'].copy(); X0=X.copy()
for _ in range(80):
    avg=(A@X)/np.maximum(deg,1e-9)[:,None]
    Xn=X+0.5*(avg-X); X=np.where(strip[:,None],Xn,X)
move=X-X0; mn=np.linalg.norm(move,axis=1); move*=np.minimum(1,0.006/np.maximum(mn,1e-12))[:,None]
solve['skin_basis']=X0+move
print('strip basis move mm mean/max',round(float(np.linalg.norm(move[strip],axis=1).mean()*1000),2),
      round(float(np.linalg.norm(move[strip],axis=1).max()*1000),2))
# deltas + weights: clamp to IDW of nearest large-component verts
big=sizes[lab]>900
tree=cKDTree(pos[big]); dist,idx=tree.query(pos[strip],k=8)
big_idx=np.flatnonzero(big)[idx]; wgt=1/np.maximum(dist,1e-4); wgt/=wgt.sum(1,keepdims=True)
for k in meta['Peanut']['keys']:
    if k=='Basis' or k.startswith('blink'): continue
    delta=solve[f'skin_delta_{k}']
    clamped=np.einsum('ij,ijk->ik',wgt,delta[big_idx])
    delta[strip]=0.2*delta[strip]+0.8*clamped; solve[f'skin_delta_{k}']=delta
w=solve['skin_w_jaw']; wc=np.einsum('ij,ij->i',wgt,w[big_idx])
w[strip]=0.2*w[strip]+0.8*wc; solve['skin_w_jaw']=np.clip(w,0,1)
# sock corner seal expansion
sp=solve['GNM_MouthSock_basis'].copy()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
fx=ss(0.07,0.115,np.abs(sp[:,0])); fz=ss(-0.32,-0.29,sp[:,2])*(1-ss(-0.24,-0.21,sp[:,2]))
f=fx*fz
sp[:,0]*=(1+0.10*f); sp[:,1]-=0.008*f*ss(-0.20,-0.30,sp[:,1]) if False else 0.008*f
solve['GNM_MouthSock_basis']=sp
print('sock corner expand verts f>0.5',int((f>0.5).sum()),'new xmax',round(float(np.abs(sp[:,0]).max()),4))
np.savez_compressed(f'{OUT}/solve.npz',**solve)
json.dump({'strip_comps':comps,'strip_verts':int(strip.sum())},open(f'{OUT}/clamp2.json','w'),indent=1)
print('CLAMP2 DONE')
