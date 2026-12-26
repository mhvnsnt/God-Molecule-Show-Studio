import numpy as np, heapq, json
z=np.load("work/p0.npz"); pos=z["pos"].astype(np.float64); e=z["edges"]; hair=z["hair"]; w=z["w"]
# redo geodesic float64
he_mask=hair[e[:,0]]&hair[e[:,1]]; he=e[he_mask]
el=np.linalg.norm(pos[he[:,0]]-pos[he[:,1]],axis=1)
bnd=e[hair[e[:,0]]^hair[e[:,1]]]; bv=np.unique(bnd)
adj=[[] for _ in range(len(pos))]
for (a,b),l in zip(he.tolist(),el.tolist()):
    adj[a].append((b,l)); adj[b].append((a,l))
dist=np.full(len(pos),np.inf); pq=[]
for v in bv.tolist():
    if hair[v]: dist[v]=0.0; heapq.heappush(pq,(0.0,v))
while pq:
    d,v=heapq.heappop(pq)
    if d>dist[v]+1e-12: continue
    for to,l in adj[v]:
        nd=d+l
        if nd<dist[to]-1e-12: dist[to]=nd; heapq.heappush(pq,(nd,to))
print("finite hair",np.isfinite(dist[hair]).sum(),hair.sum())
print("geodesic q",np.quantile(dist[hair&np.isfinite(dist)],[0,.1,.25,.5,.75,.9,.99,1]))
np.save("work/hair_geodesic.npy",dist.astype(np.float32))
# azimuth around head center: face -Y. angle from back(+Y)
c=np.array([-0.02,0.03])
az=np.arctan2(pos[:,0]-c[0],pos[:,1]-c[1])  # 0=back, +-pi=front
for lo in np.arange(-180,180,30):
    m=hair&(np.degrees(az)>=lo)&(np.degrees(az)<lo+30)
    print(f"az {lo:4.0f}..{lo+30:4.0f} hair {int(m.sum()):6d} zmean {pos[m][:,2].mean() if m.any() else 0:.3f} zmin {pos[m][:,2].min() if m.any() else 0:.3f}")
# head ellipsoid fit from non-hair, z 0.15..0.75, exclude beard/jaw low front? use percentiles
skin=~hair
for name,m in [("skin all",skin),("skin z>0.35",skin&(pos[:,2]>0.35)),("hair",hair)]:
    print(name,"centroid",pos[m].mean(0).round(3),"p5",np.quantile(pos[m],0.05,axis=0).round(3),"p95",np.quantile(pos[m],0.95,axis=0).round(3))
# existing group azimuth/z
names=['dread_T','dread_L','dread_R','dread_BL','dread_BR','dread_B']
for gi,b in enumerate(range(6,12)):
    m=w[:,b]>0.01
    print(names[gi],"az deg mean",np.degrees(np.arctan2(np.sin(az[m]).mean(),np.cos(az[m]).mean())).round(1),"az sd",np.degrees(az[m]).std().round(1),"z q",np.quantile(pos[m][:,2],[0,.5,1]).round(3),"geo med",np.median(dist[m]).round(3))
