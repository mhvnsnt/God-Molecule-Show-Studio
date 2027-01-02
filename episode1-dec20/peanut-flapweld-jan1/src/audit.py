import numpy as np, sys, collections
d=np.load(sys.argv[1]); V=d['Peanut_basis'].astype(float); T=d['Peanut_tris'].astype(int)
def edges(T):
    E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); return E
E=edges(T); Es=np.sort(E,axis=1); eu,ec=np.unique(Es,axis=0,return_counts=True)
print(f"verts {len(V)} tris {len(T)} boundary_edges {(ec==1).sum()} nonmanifold {(ec>2).sum()}")
# boundary loops components via graph on boundary edges
bnd=eu[ec==1]
adj=collections.defaultdict(list)
for a,b in bnd: adj[a].append(b); adj[b].append(a)
seen=set(); loops=[]
for s in list(adj):
    if s in seen: continue
    stack=[s]; comp=[]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); comp.append(u); stack+=adj[u]
    loops.append(comp)
loops.sort(key=len,reverse=True)
print(f"boundary components {len(loops)} sizes {[len(x) for x in loops[:15]]}")
for i,comp in enumerate(loops[:12]):
    P=V[comp]; print(f" loop{i} n={len(comp)} center mm {np.round(P.mean(0)*1000)} extent mm {np.round((P.max(0)-P.min(0))*1000)}")
# components of mesh
adj2=collections.defaultdict(list)
for a,b in eu[ec>=1][:2000000]:
    pass
# union find verts via tris (sample full)
parent=np.arange(len(V))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
for a,b,c in T[::1]:
    for x,y in [(a,b),(b,c)]:
        ra,rb=find(x),find(y)
        if ra!=rb: parent[ra]=rb
roots=np.array([find(i) for i in range(len(V))]); u,c=np.unique(roots,return_counts=True)
print(f"mesh components {len(u)} sizes {sorted(c,reverse=True)[:10]}")
# weights
wh=d['Peanut_w_head']; wj=d['Peanut_w_jaw']; tot=wh+wj
print(f"weights sum: min {tot.min():.3f} max {tot.max():.3f} mean {tot.mean():.3f} zero {(tot<1e-6).sum()} >1.001 {(tot>1.001).sum()} <0.999 {(tot<0.999).sum()}")
print(f"jaw w: >0 {(wj>0.001).sum()} max {wj.max():.3f}; head max {wh.max():.3f}")
roi=(np.abs(V[:,0])<0.19)&(V[:,2]>-0.40)&(V[:,2]<-0.10)&(V[:,1]<-0.12)
er=roi[eu].all(1); dw=np.abs(wj[eu[er,0]]-wj[eu[er,1]])
print(f"ROI jaw gradient p95 {np.percentile(dw,95):.4f} p99 {np.percentile(dw,99):.4f} max {dw.max():.3f} edges>0.2 {(dw>0.2).sum()}")
# flipped vs smooth normal approx: face normal dot vertex normal avg? use radial from head center
C=np.array([0,0,0.0])
a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; n=np.cross(b-a,c-a); cen=(a+b+c)/3
rad=cen-C; dot=np.einsum('ij,ij->i',n,rad)
roif=roi[T].all(1)
print(f"faces normal inward (radial) all {(dot<0).sum()} ROI {(dot[roif]<0).sum()} / {roif.sum()}")
# opposite duplicate pairs ROI: centroid grid 2mm
key=np.round(cen[roif]/0.002).astype(int)
from collections import defaultdict
groups=defaultdict(list); idx=np.where(roif)[0]
for i,k in zip(idx,map(tuple,key)): groups[k].append(i)
pairs=0
for g in groups.values():
    for ii in range(len(g)):
        for jj in range(ii+1,len(g)):
            i,j=g[ii],g[jj]
            if np.linalg.norm(cen[i]-cen[j])<0.003:
                ni=n[i]/ (np.linalg.norm(n[i])+1e-12); nj=n[j]/(np.linalg.norm(n[j])+1e-12)
                if ni@nj<-0.5: pairs+=1
print(f"opposite-normal near-duplicate pairs ROI {pairs}")
# corner boxes
for nm,mask in [('cornerR(+x)',(V[:,0]>0.06)&(V[:,0]<0.17)&(V[:,2]>-0.34)&(V[:,2]<-0.18)&(V[:,1]<-0.15)),
                ('cornerL(-x)',(V[:,0]<-0.06)&(V[:,0]>-0.17)&(V[:,2]>-0.34)&(V[:,2]<-0.18)&(V[:,1]<-0.15))]:
    f=mask[T].all(1); print(nm,f"verts {mask.sum()} faces {f.sum()} inward {(dot[f]<0).sum()}")
# sliver/stretch via gate poses
poses={'talk':{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'nostril_flare':.7,'brow_lower':.5,'coll_jaw_open':.6,'coll_mouth_AA':.9,'coll_jaw_open_x_mouth_AA':.73,'coll_corner_smooth':.73},
'OO':{'mouth_OO':1,'cheek_suck':.6,'jaw_open':.25,'coll_mouth_OO':1,'coll_cheek_suck':.6,'coll_jaw_open':.25,'coll_mouth_OO_x_cheek_suck':.6},
'EE':{'mouth_EE':.9,'smile':.6,'dimpler':.7,'jaw_open':.15,'coll_mouth_EE':.9,'coll_smile':.6,'coll_dimpler':.7,'coll_jaw_open':.15,'coll_mouth_EE_x_smile':.54}}
Tr=T[roif]
def aspect(P,Tr):
    a,b,c=P[Tr[:,0]],P[Tr[:,1]],P[Tr[:,2]]
    la,lb,lc=[np.linalg.norm(x-y,axis=1) for x,y in [(b,c),(a,c),(a,b)]]
    s=(la+lb+lc)/2; ar=np.sqrt(np.maximum(s*(s-la)*(s-lb)*(s-lc),1e-18))
    return (la*lb*lc)/(4*ar*np.maximum(np.minimum(np.minimum(la,lb),lc),1e-9))
print(f"SLIVER ROI rest {100*(aspect(V,Tr)>4).mean():.2f}%")
for name,ks in poses.items():
    P=V.copy()
    for k,w in ks.items():
        if 'Peanut_delta_'+k in d: P+=w*d['Peanut_delta_'+k]
    st=np.max([np.linalg.norm(P[Tr[:,A]]-P[Tr[:,B]],axis=1)/np.maximum(np.linalg.norm(V[Tr[:,A]]-V[Tr[:,B]],axis=1),1e-9) for A,B in [(0,1),(1,2),(2,0)]],axis=0)
    e=np.vstack([Tr[:,[0,1]],Tr[:,[1,2]],Tr[:,[2,0]]]); el=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1)
    dd=np.linalg.norm((P-V)[e[:,0]]-(P-V)[e[:,1]],axis=1)
    print(f"{name} stretch p95 {np.percentile(st,95):.3f} max {st.max():.1f} >5x {(st>5).sum()} delta-jump short>5mm {((el<0.001)&(dd>0.005)).sum()} maxjump {dd[el<0.001].max()*1000:.1f}mm sliver {100*(aspect(P,Tr)>4).mean():.2f}%")
