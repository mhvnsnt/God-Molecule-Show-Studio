import numpy as np, json
W="/home/hatch/workspace/god-molecule-promo-redo/work"
z=np.load(f"{W}/mars_rig.npz",allow_pickle=True)
meta=json.loads(str(z["meta"]))
for i,p in enumerate(meta["parts"]): print(i,p)
print("bone_rest translations")
for i,b in enumerate(meta["bones"]): print(b, z["bone_rest"][i][:3,3], "pose_rest", z["bone_pose_rest"][i][:3,3])
pos=z["p0_basis"].astype(np.float64); tri=z["p0_tri"]; w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; cols=z["p0_cols"].astype(np.float64)
vc=np.zeros((len(pos),3))
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
print("p0 bbox",pos.min(0),pos.max(0))
for i in range(9):
    p=z[f"p{i}_basis"]; print(i,"centroid",p.mean(0).round(3),"bbox",p.min(0).round(3),p.max(0).round(3))
dread=w[:,6:].sum(1)
print("dread weight sum quantiles",np.quantile(dread,[0,.5,.8,.9,.95,.99,1]))
for th in [0,0.01,0.1,0.2,0.3,0.39]:
    m=dread>th; print(f"dread>{th}: {m.sum()} verts centroid {pos[m].mean(0) if m.any() else None} bbox {pos[m].min(0) if m.any() else None} {pos[m].max(0) if m.any() else None}")
    if m.any(): print("  color median",np.median(vc[m],0),"mean",vc[m].mean(0))
m=dread<=0.01
print("non-dread color median",np.median(vc[m],0),"mean",vc[m].mean(0),"centroid",pos[m].mean(0))
# per dread bone dominant
for b in range(6,12):
    mm=(w[:,b]>0.05); print(meta["bones"][b],mm.sum(),"centroid",pos[mm].mean(0).round(3),"z range",pos[mm][:,2].min(),pos[mm][:,2].max())
# connected components on p0 (union find via scipy? check)
try:
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    g=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos)))
    n,lab=connected_components(g,directed=False)
    print("components",n)
    sizes=np.bincount(lab); order=np.argsort(-sizes)
    for k in order[:40]:
        mm=lab==k
        print(f" comp {k} n={sizes[k]} centroid={pos[mm].mean(0).round(3)} bboxmin={pos[mm].min(0).round(3)} bboxmax={pos[mm].max(0).round(3)} dreadMean={dread[mm].mean():.3f} dreadMax={dread[mm].max():.3f} colMed={np.median(vc[mm],0).round(3)}")
    np.savez_compressed("work/p0_analysis.npz",pos=pos,tri=tri,w=w,vc=vc,lab=lab,dread=dread)
except Exception as ex: print("scipy fail",ex)
# color clusters rough: R/B ratio
ratio=vc[:,0]/np.maximum(vc[:,2],1e-6)
print("R/B quantiles",np.quantile(ratio,[0,.5,.8,.9,.95,.99,1]))
for name,m in [("violet R/B>0.35 & B>0.1",(ratio>0.35)&(vc[:,2]>0.1)),("cobalt R/B<0.15 B>0.15",(ratio<0.15)&(vc[:,2]>0.15)),("bright all>0.8",(vc>0.8).all(1)),("dark B<0.08",vc[:,2]<0.08)]:
    print(name,m.sum(),"centroid",pos[m].mean(0) if m.any() else None,"dreadMean",dread[m].mean() if m.any() else None)
