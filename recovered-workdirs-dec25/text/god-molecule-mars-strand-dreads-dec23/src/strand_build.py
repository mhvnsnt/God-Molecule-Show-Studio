import numpy as np, json, heapq, math, time
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
t0=time.time(); ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; tri=lv[z["p0_tri"]].astype(np.int64)
vn=z["p0_vn"].astype(np.float64); vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
prior_hair=w[:,6:].sum(1)>0.01; N=len(pos)
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.unique(np.sort(e,axis=1),axis=0)
elen_all=np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1)
# CSR adjacency all
rows=np.concatenate([e[:,0],e[:,1]]); cols=np.concatenate([e[:,1],e[:,0]])
order=np.lexsort((cols,rows)); rows,cols=rows[order],cols[order]
indptr=np.zeros(N+1,np.int64); np.add.at(indptr,rows+1,1); indptr=np.cumsum(indptr)
ew=np.concatenate([elen_all,elen_all])[order]
def neighbors(u): return cols[indptr[u]:indptr[u+1]], ew[indptr[u]:indptr[u+1]]
# relief all verts (40 iter Laplacian smoothing residual along normal)
M=csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(N,N))
deg=np.bincount(rows,minlength=N).astype(float); dinv=1/np.maximum(deg,1)
sm=pos.copy()
for it in range(40):
    avg=(M@sm)*dinv[:,None]; sm=sm+0.45*(avg-sm)
relief=np.sum((pos-sm)*vn,axis=1); del sm,M
print("relief done",round(time.time()-t0,1),flush=True)
# --- expanded hair: region-grow from lower prior-hair cut (z<0.45 boundary)
cross=e[prior_hair[e[:,0]]!=prior_hair[e[:,1]]]
bnd_non=np.unique(np.concatenate([cross[prior_hair[cross[:,0]],1],cross[prior_hair[cross[:,1]],0]]))
seeds_grow=bnd_non[pos[bnd_non,2]<0.45]
dist=np.full(N,np.inf); pq=[]
for i in seeds_grow: dist[i]=0.001; heapq.heappush(pq,(0.001,int(i)))
grown=np.zeros(N,bool)
while pq:
    d,u=heapq.heappop(pq)
    if d>dist[u]+1e-12: continue
    grown[u]=True
    nb,nw=neighbors(u)
    for v,dd in zip(nb,nw):
        if prior_hair[v]: continue
        nd=d+dd
        if nd>0.42 or nd>=dist[v]: continue
        if w[v,3]>0.001: continue
        if pos[v,1]<-0.16 and abs(pos[v,0])<0.30: continue
        if pos[v,2]>0.47: continue
        if vn[v,2]<-0.75 and pos[v,2]<0.30: continue
        dist[v]=nd; heapq.heappush(pq,(nd,int(v)))
hair=prior_hair|grown
print("hair prior",prior_hair.sum(),"grown",grown.sum(),"expanded",hair.sum(),round(time.time()-t0,1),flush=True)
# hair edges
he=e[hair[e[:,0]]&hair[e[:,1]]]; elen=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
hrows=np.concatenate([he[:,0],he[:,1]]); hcols=np.concatenate([he[:,1],he[:,0]])
def sparse(weights,shape=(N,N)): return csr_matrix((np.concatenate([weights,weights]),(hrows,hcols)),shape=shape)
# boundary of expanded hair (hairline/face) geodesic weld distance
cross2=e[hair[e[:,0]]!=hair[e[:,1]]]
bnd=np.zeros(N,bool)
bnd[np.unique(cross2[hair[cross2[:,0]],0])]=True; bnd[np.unique(cross2[hair[cross2[:,1]],1])]=True
rs=np.where(bnd)[0]
Av=csr_matrix((np.concatenate([elen,elen,np.zeros(len(rs))]),
 (np.concatenate([he[:,0],he[:,1],np.full(len(rs),N)]),np.concatenate([he[:,1],he[:,0],rs]))),shape=(N+1,N+1))
geo_bnd=dijkstra(Av,indices=N)[:N]; del Av
# root set + groot
rootset=hair&((pos[:,2]>0.765)|((bnd)&(pos[:,2]>0.62)))
rs=np.where(rootset)[0]
Av=csr_matrix((np.concatenate([elen,elen,np.zeros(len(rs))]),
 (np.concatenate([he[:,0],he[:,1],np.full(len(rs),N)]),np.concatenate([he[:,1],he[:,0],rs]))),shape=(N+1,N+1))
groot=dijkstra(Av,indices=N)[:N]; del Av
groot=np.where(np.isfinite(groot),groot,0.8); geo_bnd=np.where(np.isfinite(geo_bnd),geo_bnd,0.8)
print("geo done groot pct",np.percentile(groot[hair],[50,90,99]).round(3),round(time.time()-t0,1),flush=True)
# flow = gradient of groot
hdeg=np.bincount(hrows,minlength=N).astype(float); hdinv=1/np.maximum(hdeg,1)
dt=groot[hcols]-groot[hrows]; dp=pos[hcols]-pos[hrows]; l2=np.maximum(np.sum(dp*dp,axis=1),1e-12)
g=np.zeros((N,3))
for c in range(3): g[:,c]=np.bincount(hrows,weights=dt*dp[:,c]/l2,minlength=N)
g*=hdinv[:,None]; g-=np.sum(g*vn,axis=1,keepdims=True)*vn
flow=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); del g,dp
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
edir=(pos[he[:,1]]-pos[he[:,0]])/elen[:,None]
favg=flow[he[:,0]]+flow[he[:,1]]; favg/=np.maximum(np.linalg.norm(favg,axis=1,keepdims=True),1e-12)
align=np.abs(np.sum(edir*favg,axis=1))
rel_mid=0.5*(relief[he[:,0]]+relief[he[:,1]])
cost=elen*(1.0+6.0*(1-align))*(1.0+3.0*ss((0.0015-rel_mid)/0.004))
C=sparse(cost)
cand=np.where(hair&(relief>0.002)&(groot>0.08)&(groot<0.58)&(geo_bnd>0.02))[0]
print("candidates",len(cand),flush=True)
K=52; seeds=[]; mind=np.full(N,np.inf)
for k in range(K):
    nxt=int(cand[np.argmax(relief[cand])]) if k==0 else int(cand[np.argmax(mind[cand])])
    seeds.append(nxt); mind=np.minimum(mind,dijkstra(C,indices=nxt))
seeds=np.array(seeds); print("seeds done",round(time.time()-t0,1),flush=True)
# top-2 labels from per-seed anisotropic Dijkstra distance matrix
D=np.stack([dijkstra(C,indices=int(sd)) for sd in seeds])  # K x N
oo=np.argsort(D,axis=0)
lab1=oo[0].astype(np.int32); lab2=oo[1].astype(np.int32)
d1=D[oo[0],np.arange(N)]; d2=D[oo[1],np.arange(N)]; del D,oo
lab1=np.where(hair,lab1,-1).astype(np.int32); lab2=np.where(hair,lab2,-1).astype(np.int32)
un=np.where(hair&(lab1<0))[0]
print("unassigned",len(un),round(time.time()-t0,1),flush=True)
if len(un):
    dd=np.linalg.norm(pos[un][:,None,:]-pos[seeds][None,:,:],axis=2); oo=np.argsort(dd,axis=1)
    lab1[un]=oo[:,0]; lab2[un]=oo[:,1]; d1[un]=dd[np.arange(len(un)),oo[:,0]]; d2[un]=dd[np.arange(len(un)),oo[:,1]]
sizes=np.bincount(lab1[hair],minlength=K)
print("sizes min/med/max",sizes.min(),int(np.median(sizes)),sizes.max())
# guides by groot quantile bins per strand
qs=[0.03,0.27,0.52,0.77,0.97]
guides=np.zeros((K,5,3)); radii=np.zeros((K,5))
for i in range(K):
    idx=np.where(hair&(lab1==i))[0]; gv=groot[idx]
    edges=np.quantile(gv,[0,0.18,0.40,0.64,0.87,1.0])
    for j in range(5):
        m=idx[(gv>=edges[j])&(gv<=edges[j+1] if j==4 else gv<edges[j+1])]
        if len(m)==0: m=idx[np.argsort(np.abs(gv-np.quantile(gv,qs[j])))[:20]]
        guides[i,j]=pos[m].mean(0)
        radii[i,j]=np.percentile(np.linalg.norm(pos[m]-guides[i,j],axis=1),60)
    # smooth interior stations lightly (preserve root/tip)
    smg=guides[i].copy()
    for j in range(1,4): smg[j]=0.25*guides[i,j-1]+0.5*guides[i,j]+0.25*guides[i,j+1]
    guides[i]=smg
radii=np.clip(radii,0.016,0.042)
seg=np.linalg.norm(np.diff(guides,axis=1),axis=2)
print("guide seg med",np.median(seg,axis=0).round(3),"radii med mm",(np.median(radii,axis=0)*1000).round(1))
print("root z pct",np.percentile(guides[:,0,2],[0,50,100]).round(3),"tip z",np.percentile(guides[:,4,2],[0,50,100]).round(3))
# per-vert guide distance + arc t (primary strand)
hi=np.where(hair)[0]
def proj(p,a,b):
    ab=b-a; tt=np.clip(np.sum((p-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-12),0,1)
    return np.linalg.norm(p-(a+ab*tt[:,None]),axis=1),tt
gdist=np.full(len(hi),np.inf); garc=np.zeros(len(hi))
cum=np.concatenate([np.zeros((K,1)),np.cumsum(seg,axis=1)],axis=1); tot=cum[:,4]
for j in range(4):
    dd,tt=proj(pos[hi],guides[lab1[hi],j],guides[lab1[hi],j+1])
    arc=(cum[lab1[hi],j]+tt*seg[lab1[hi],j])/tot[lab1[hi]]
    upd=dd<gdist; gdist[upd]=dd[upd]; garc[upd]=arc[upd]
print("guide dist mm pct",np.percentile(gdist*1000,[50,90,99]).round(1))
np.savez_compressed(f"{ROOT}/work/strands.npz",seeds=seeds,lab1=lab1,lab2=lab2,d1=d1.astype(np.float32),d2=d2.astype(np.float32),
 groot=groot.astype(np.float32),geo_bnd=geo_bnd.astype(np.float32),flow=flow.astype(np.float32),guides=guides,radii=radii,
 hair=hair,prior_hair=prior_hair,grown=grown,bnd=bnd,relief=relief.astype(np.float32),
 gdist_hi=gdist.astype(np.float32),garc_hi=garc.astype(np.float32),hi=hi)
json.dump({"K":K,"prior_hair":int(prior_hair.sum()),"grown_lower_dread":int(grown.sum()),"expanded_hair":int(hair.sum()),
 "sizes_min_med_max":[int(sizes.min()),int(np.median(sizes)),int(sizes.max())],
 "guide_seg_med_m":np.median(seg,axis=0).tolist(),"radii_med_mm":(np.median(radii,axis=0)*1000).tolist(),
 "guide_dist_mm_pct":{str(p):float(np.percentile(gdist*1000,p)) for p in (50,90,99)},
 "root_z_pct":np.percentile(guides[:,0,2],[0,50,100]).tolist(),"tip_z_pct":np.percentile(guides[:,4,2],[0,50,100]).tolist()},
 open(f"{ROOT}/work/cluster.json","w"),indent=1)
print("saved",round(time.time()-t0,1))
