import numpy as np, json, heapq, math
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; tri=lv[z["p0_tri"]].astype(np.int64); vn=z["p0_vn"].astype(np.float64)
vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
hair=w[:,6:].sum(1)>0.01; N=len(pos)
s=np.load(f"{ROOT}/work/sensing.npz"); relief=s["relief"].astype(np.float64)
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.unique(np.sort(e,axis=1),axis=0)
he=e[hair[e[:,0]]&hair[e[:,1]]]; elen=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
rows=np.concatenate([he[:,0],he[:,1]]); cols=np.concatenate([he[:,1],he[:,0]])
def sparse(weights): return csr_matrix((np.concatenate([weights,weights]),(rows,cols)),shape=(N,N))
A=sparse(elen)
# root set: top scalp + high front/side hairline boundary
cross=e[hair[e[:,0]]!=hair[e[:,1]]]
bnd=np.zeros(N,bool); bnd[np.unique(cross[hair[cross[:,0]],0])]=True; bnd[np.unique(cross[hair[cross[:,1]],1])]=True
rootset=hair&((pos[:,2]>0.765)|((bnd)&(pos[:,2]>0.62)))
print("rootset",rootset.sum(),"boundary",bnd.sum())
rs=np.where(rootset)[0]
Av=csr_matrix((np.concatenate([elen,elen,np.zeros(len(rs))]),
 (np.concatenate([he[:,0],he[:,1],np.full(len(rs),N)]),np.concatenate([he[:,1],he[:,0],rs]))),shape=(N+1,N+1))
groot=dijkstra(Av,indices=N)[:N]; del Av
groot=np.where(np.isfinite(groot),groot,0.65)
print("groot hair pct",np.percentile(groot[hair],[1,25,50,75,90,99,100]).round(3))
# flow = gradient of groot
deg=np.bincount(rows,minlength=N).astype(float); dinv=1/np.maximum(deg,1)
dt=groot[cols]-groot[rows]; dp=pos[cols]-pos[rows]; l2=np.maximum(np.sum(dp*dp,axis=1),1e-12)
g=np.zeros((N,3))
for c in range(3): g[:,c]=np.bincount(rows,weights=dt*dp[:,c]/l2,minlength=N)
g*=dinv[:,None]; g-=np.sum(g*vn,axis=1,keepdims=True)*vn
gn=np.linalg.norm(g,axis=1); flow=g/np.maximum(gn[:,None],1e-12)
# anisotropic + groove-penalised edge cost
edir=(pos[he[:,1]]-pos[he[:,0]])/elen[:,None]
favg=flow[he[:,0]]+flow[he[:,1]]; favg/=np.maximum(np.linalg.norm(favg,axis=1,keepdims=True),1e-12)
align=np.abs(np.sum(edir*favg,axis=1))
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
rel_mid=0.5*(relief[he[:,0]]+relief[he[:,1]])
cost=elen*(1.0+3.0*(1-align))*(1.0+2.0*ss((0.0015-rel_mid)/0.004))
C=sparse(cost)
# seed candidates: ridge crest, mid strand
cand=np.where(hair&(relief>0.0025)&(groot>0.07)&(groot<0.36))[0]
print("candidates",len(cand))
K=48
seeds=[]; mind=np.full(N,np.inf)
first=cand[np.argmax(relief[cand])]
for k in range(K):
    if k==0: nxt=first
    else:
        score=mind[cand].copy(); nxt=cand[np.argmax(score)]
    seeds.append(int(nxt))
    d=dijkstra(C,indices=int(nxt))
    mind=np.minimum(mind,d)
    if k%8==0 or k==K-1: print(k,"seed",nxt,"pos",pos[nxt].round(3),"groot",round(groot[nxt],3),"relief mm",round(relief[nxt]*1000,1),"next mind max cand",round(mind[cand].max(),3))
seeds=np.array(seeds)
# top-2 multi-source Dijkstra (custom heap)
adj=[[] for _ in range(N)]
for (a,b),c in zip(he,cost):
    adj[a].append((int(b),float(c))); adj[b].append((int(a),float(c)))
lab1=np.full(N,-1,np.int32); d1=np.full(N,np.inf); lab2=np.full(N,-1,np.int32); d2=np.full(N,np.inf)
pq=[]
for i,sd in enumerate(seeds): heapq.heappush(pq,(0.0,int(sd),i))
while pq:
    d,u,l=heapq.heappop(pq)
    if lab1[u]==l:
        if d>d1[u]+1e-12: continue
    elif lab2[u]==l:
        if d>d2[u]+1e-12: continue
    else:
        if d<d1[u]:
            if lab1[u]>=0 and d1[u]<d2[u]: lab2[u],d2[u]=lab1[u],d1[u]
            lab1[u],d1[u]=l,d
        elif d<d2[u]: lab2[u],d2[u]=l,d
        else: continue
    for v,c in adj[u]:
        nd=d+c
        if lab1[v]!=l and lab2[v]!=l and nd>=d2[v]: continue
        if lab1[v]==l and nd>=d1[v]: continue
        if lab2[v]==l and nd>=d2[v]: continue
        heapq.heappush(pq,(nd,v,l))
print("unassigned hair",(lab1[hair]<0).sum())
un=np.where(hair&(lab1<0))[0]
if len(un):  # detached dread-tip island: nearest seed in space, groot from nearest assigned vert
    dd=np.linalg.norm(pos[un][:,None,:]-pos[seeds][None,:,:],axis=2); oo=np.argsort(dd,axis=1)
    lab1[un]=oo[:,0]; lab2[un]=oo[:,1]; d1[un]=dd[np.arange(len(un)),oo[:,0]]; d2[un]=dd[np.arange(len(un)),oo[:,1]]
    print("island assigned strands",np.unique(lab1[un],return_counts=True))
sizes=np.bincount(lab1[hair],minlength=K)
print("strand sizes min/med/max",sizes.min(),int(np.median(sizes)),sizes.max())
# guides: stations at groot bins
bins=[(0.0,0.07),(0.07,0.16),(0.16,0.25),(0.25,0.35),(0.35,0.60)]
guides=np.zeros((K,5,3)); radii=np.zeros((K,5)); counts=np.zeros((K,5),int)
for i in range(K):
    m=hair&(lab1==i)
    for j,(lo,hi) in enumerate(bins):
        mm=m&(groot>=lo)&(groot<hi); counts[i,j]=mm.sum()
        if mm.sum()>=5:
            guides[i,j]=pos[mm].mean(0)
            radii[i,j]=np.sqrt(np.mean(np.sum((pos[mm]-guides[i,j])**2,axis=1)))
    # fill missing by extrapolation along strand
    ok=np.where(counts[i]>=5)[0]
    for j in range(5):
        if counts[i,j]<5:
            if j<ok.min(): guides[i,j]=guides[i,ok.min()]+(guides[i,ok.min()]-guides[i,ok.min()+1])*(ok.min()-j); radii[i,j]=radii[i,ok.min()]
            elif j>ok.max(): guides[i,j]=guides[i,ok.max()]+(guides[i,ok.max()]-guides[i,ok.max()-1])*(j-ok.max()); radii[i,j]=radii[i,ok.max()]
            else:
                a=ok[ok<j].max(); b=ok[ok>j].min(); f=(j-a)/(b-a)
                guides[i,j]=(1-f)*guides[i,a]+f*guides[i,b]; radii[i,j]=(1-f)*radii[i,a]+f*radii[i,b]
seg=np.linalg.norm(np.diff(guides,axis=1),axis=2)
print("guide seg len med per station",np.median(seg,axis=0).round(3))
print("radii med mm per station",(np.median(radii,axis=0)*1000).round(1))
print("counts med per station",np.median(counts,axis=0))
print("guide root z pct",np.percentile(guides[:,0,2],[0,50,100]).round(3),"tip z",np.percentile(guides[:,4,2],[0,50,100]).round(3))
# coverage: distance hair vert to own guide polyline
def segdist(p,a,b):
    ab=b-a; t=np.clip(np.sum((p-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-12),0,1)
    return np.linalg.norm(p-(a+ab*t[:,None]),axis=1)
hi=np.where(hair)[0]; cov=np.full(len(hi),np.inf)
for j in range(4):
    cov=np.minimum(cov,segdist(pos[hi],guides[lab1[hi],j],guides[lab1[hi],j+1]))
print("coverage dist to own guide mm pct",np.percentile(cov*1000,[50,90,99,100]).round(1))
np.savez_compressed(f"{ROOT}/work/strands.npz",seeds=seeds,lab1=lab1,lab2=lab2,d1=d1.astype(np.float32),d2=d2.astype(np.float32),
    groot=groot.astype(np.float32),flow=flow.astype(np.float32),guides=guides,radii=radii,counts=counts,bnd=bnd,rootset=rootset)
json.dump({"K":K,"sizes_min_med_max":[int(sizes.min()),int(np.median(sizes)),int(sizes.max())],
 "guide_seg_med_m":np.median(seg,axis=0).tolist(),"radii_med_mm":(np.median(radii,axis=0)*1000).tolist(),
 "coverage_mm_pct":{str(p):float(np.percentile(cov*1000,p)) for p in (50,90,99,100)},
 "groot_pct":{str(p):float(np.percentile(groot[hair],p)) for p in (1,50,90,99,100)}},
 open(f"{ROOT}/work/cluster.json","w"),indent=1)
print("saved")
