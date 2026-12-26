import numpy as np, json, heapq, math, os
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; tri=lv[z["p0_tri"]].astype(np.int64); vn=z["p0_vn"].astype(np.float64)
vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
hair=w[:,6:].sum(1)>0.01
rw=np.load("/home/hatch/workspace/god-molecule-mars-restored-dec23/work/restored_weights.npz",allow_pickle=False)
geo=rw["geo"].astype(np.float64)
N=len(pos)
# edges
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.unique(np.sort(e,axis=1),axis=0)
he=e[hair[e[:,0]]&hair[e[:,1]]]
elen=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
print("hair",hair.sum(),"hair edges",len(he),"edge len mm median",np.median(elen)*1000)
# adjacency sparse (hair subgraph, full indexing)
A=csr_matrix((np.concatenate([elen,elen]),(np.concatenate([he[:,0],he[:,1]]),np.concatenate([he[:,1],he[:,0]]))),shape=(N,N))
deg=np.asarray((A>0).sum(1)).ravel()
# --- relief: Laplacian smoothing of hair surface, residual along normal
sm=pos.copy()
# neighbor mean operator via sparse
rows=np.concatenate([he[:,0],he[:,1]]); cols=np.concatenate([he[:,1],he[:,0]])
M=csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(N,N))
dinv=1.0/np.maximum(deg,1)
for it in range(40):
    avg=(M@sm)*dinv[:,None]
    upd=sm+0.45*(avg-sm)
    sm=np.where(hair[:,None],upd,sm)
relief=np.sum((pos-sm)*vn,axis=1)   # >0 ridge crest, <0 groove
# --- mean curvature (cotangent-ish: Laplacian vector / area approx via uniform laplacian)
avg=(M@pos)*dinv[:,None]
lap=avg-pos
curv=np.sum(lap*vn,axis=1)  # <0 convex crest
print("relief hair mm pct",np.percentile(relief[hair]*1000,[1,25,50,75,90,99]).round(2))
print("curv hair pct",np.percentile(curv[hair]*1000,[1,25,50,75,90,99]).round(3))
print("geo hair pct",np.percentile(geo[hair],[1,25,50,75,90,99]).round(3))
print("corr relief,geo",np.corrcoef(relief[hair],geo[hair])[0,1],"corr z,geo",np.corrcoef(pos[hair,2],geo[hair])[0,1])
# root-to-tip scalar t: roots high on scalp near boundary-top, tips low far from boundary
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
t_scalar=np.clip(0.65*ss((0.80-pos[:,2])/0.48)+0.35*ss(geo/0.42),0,1)
print("t pct hair",np.percentile(t_scalar[hair],[1,25,50,75,99]).round(3))
# flow direction = mesh gradient of t_scalar (per-vertex, least squares on edges approx via neighbor diff)
# grad approx: sum_j (t_j-t_i)*(p_j-p_i)/|p_j-p_i|^2 / deg
dt=t_scalar[cols]-t_scalar[rows]; dp=pos[cols]-pos[rows]; l2=np.maximum(np.sum(dp*dp,axis=1),1e-12)
g=np.zeros((N,3))
for c in range(3): g[:,c]=np.bincount(rows,weights=dt*dp[:,c]/l2,minlength=N)
g*=dinv[:,None]
# project to tangent
g-=np.sum(g*vn,axis=1,keepdims=True)*vn
gn=np.linalg.norm(g,axis=1); flow=g/np.maximum(gn[:,None],1e-12)
print("flow grad mag pct",np.percentile(gn[hair],[10,50,90]).round(2))
np.savez_compressed(f"{ROOT}/work/sensing.npz",relief=relief.astype(np.float32),curv=curv.astype(np.float32),
    t_scalar=t_scalar.astype(np.float32),flow=flow.astype(np.float32),hair=hair,geo=geo.astype(np.float32))
json.dump({"hair_verts":int(hair.sum()),"hair_edges":int(len(he)),
 "edge_len_mm_median":float(np.median(elen)*1000),
 "relief_mm_pct":{str(p):float(np.percentile(relief[hair]*1000,p)) for p in (1,25,50,75,90,99)},
 "curv_mm_pct":{str(p):float(np.percentile(curv[hair]*1000,p)) for p in (1,25,50,75,90,99)}},
 open(f"{ROOT}/work/sensing.json","w"),indent=1)
print("saved sensing")
