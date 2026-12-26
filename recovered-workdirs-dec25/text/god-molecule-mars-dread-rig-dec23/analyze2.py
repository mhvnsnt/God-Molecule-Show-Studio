import numpy as np, json, gc, heapq
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
W="/home/hatch/workspace/god-molecule-promo-redo/work"
z=np.load(f"{W}/mars_rig.npz",allow_pickle=True)
pos=z["p0_basis"].astype(np.float32); lv=z["p0_lv"]; tri=lv[z["p0_tri"]].astype(np.int32)
w=z["p0_weights"].astype(np.float32); dread=w[:,6:].sum(1); hair=dread>0.01
cols=z["p0_cols"].astype(np.float32)
vc=np.zeros((len(pos),3),np.float32)
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None].astype(np.float32)
del cols,lv,z; gc.collect()
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]).astype(np.int32)
e.sort(axis=1); e=np.unique(e,axis=0); print("unique edges",len(e),flush=True)
el=np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1)
print("edge mm q",np.quantile(el*1000,[0,.5,.9,.99,1]))
def comps(mask_e, mask_v):
    ee=e[mask_e]
    g=csr_matrix((np.ones(len(ee),np.int8),(ee[:,0],ee[:,1])),shape=(len(pos),len(pos)))
    n,lab=connected_components(g+g.T,directed=False)
    sizes=np.bincount(lab[mask_v]); return lab,sizes
lab,sizes=comps(np.ones(len(e),bool),np.ones(len(pos),bool))
print("full components",len(sizes),"top",np.sort(sizes)[::-1][:10])
he_mask=hair[e[:,0]]&hair[e[:,1]]
labh,sizesh=comps(he_mask,hair)
print("hair components",len(sizesh),"top30",np.sort(sizesh)[::-1][:30])
bnd=e[hair[e[:,0]]^hair[e[:,1]]]
bv=np.unique(bnd); print("boundary edges",len(bnd),"verts",len(bv),"centroid",pos[bv].mean(0),"z q",np.quantile(pos[bv][:,2],[0,.25,.5,.75,1]))
names=['dread_T','dread_L','dread_R','dread_BL','dread_BR','dread_B']
for gi,b in enumerate(range(6,12)):
    grp=w[:,b]>0.01
    _,ss=comps(grp[e[:,0]]&grp[e[:,1]],grp)
    print(names[gi],"verts",int(grp.sum()),"components",len(ss),"top",np.sort(ss)[::-1][:8])
np.savez_compressed("work/p0.npz",pos=pos,tri=tri,vc=vc,w=w,edges=e,hair=hair,labh=labh)
# geodesic from boundary: heap dijkstra on hair edges only
he=e[he_mask]; hel=el[he_mask]
adj=[[] for _ in range(len(pos))]
for (a,b),l in zip(he.tolist(),hel.tolist()):
    adj[a].append((b,l)); adj[b].append((a,l))
dist=np.full(len(pos),np.inf,np.float32); pq=[]
for v in bv.tolist():
    if hair[v]: dist[v]=0; heapq.heappush(pq,(0.0,v))
while pq:
    d,v=heapq.heappop(pq)
    if d>dist[v]: continue
    for to,l in adj[v]:
        nd=d+l
        if nd<dist[to]: dist[to]=nd; heapq.heappush(pq,(nd,to))
print("hair geodesic m q",np.quantile(dist[hair],[0,.25,.5,.75,.9,.99,1]))
np.save("work/hair_geodesic.npy",dist)
for zlo in np.arange(0.3,0.85,0.05):
    m=hair&(pos[:,2]>=zlo)&(pos[:,2]<zlo+0.05)
    if m.sum(): print(f"z {zlo:.2f} hair {int(m.sum())} x[{pos[m][:,0].min():.3f},{pos[m][:,0].max():.3f}] y[{pos[m][:,1].min():.3f},{pos[m][:,1].max():.3f}]")
