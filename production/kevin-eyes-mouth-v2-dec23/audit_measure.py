import numpy as np, json, collections
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"]))
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float); tri=d["p1_tri"]
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
V=lv[tri]
# boundary edges of head mesh
edges=np.vstack([V[:,[0,1]],V[:,[1,2]],V[:,[2,0]]]); edges=np.sort(edges,axis=1)
uniq,counts=np.unique(edges,axis=0,return_counts=True)
bnd=uniq[counts==1]
print("head tris",len(tri),"boundary edges",len(bnd))
if len(bnd):
    bv=np.unique(bnd); p=head[bv]
    print("boundary verts",len(bv),"bbox",p.min(0),p.max(0))
    # cluster boundary verts by z bands
    for zlo,zhi in [(0.42,0.6),(0.6,0.68),(0.68,0.72),(0.72,0.76),(0.76,0.80),(0.80,0.91)]:
        m=(p[:,2]>=zlo)&(p[:,2]<zhi)
        if m.sum(): print(f" bnd z {zlo}-{zhi}: n={m.sum()} x {p[m,0].min():.3f}..{p[m,0].max():.3f} y {p[m,1].min():.3f}..{p[m,1].max():.3f}")
# mouth region: front verts
for name,m in [
 ("lip front z.685-.715 x>.12", (head[:,0]>0.12)&(head[:,2]>0.685)&(head[:,2]<0.715)),
 ("mouth dark red z.68-.72 x>.10", (head[:,0]>0.10)&(head[:,2]>0.68)&(head[:,2]<0.72)&(vc[:,0]>vc[:,1]*1.8)&(vc.max(1)<0.25)),
 ("nose tip region", (head[:,0]>0.145)&(head[:,2]>0.71)&(head[:,2]<0.76)),
]:
    p=head[m]; print(name,"n",m.sum(),"bbox",p.min(0).round(4),p.max(0).round(4),"extent mm",((p.max(0)-p.min(0))*1000).round(1),"centroid",p.mean(0).round(4))
# mouth aperture: verts in mouth box sorted; find inner lip: x profile at y~0
for y0 in [-0.02,-0.01,0,0.01,0.02]:
    m=(np.abs(head[:,1]-y0)<0.003)&(head[:,2]>0.675)&(head[:,2]<0.725)&(head[:,0]>0.08)
    p=head[m]; 
    if len(p): print(f"mouth slice y={y0}: n={len(p)} x {p[:,0].min():.3f}..{p[:,0].max():.3f} z {p[:,2].min():.3f}..{p[:,2].max():.3f}")
# eye color clusters: sample verts front eye box, classify by color
for side,s in [("L",1),("R",-1)]:
    m=(np.sign(head[:,1])==s)&(head[:,0]>0.07)&(np.abs(head[:,1])>0.005)&(np.abs(head[:,1])<0.065)&(head[:,2]>0.755)&(head[:,2]<0.805)
    p,c=head[m],vc[m]
    print(f"\nEYE {side} box n={m.sum()}")
    for label,cm in [("very dark max<0.06",c.max(1)<0.06),("dark 0.06-0.12",(c.max(1)>=0.06)&(c.max(1)<0.12)),
                     ("mid 0.12-0.25",(c.max(1)>=0.12)&(c.max(1)<0.25)),("light >0.25",c.max(1)>=0.25),
                     ("light neutral (sclera?)",(c.max(1)>0.18)&(c.max(1)-c.min(1)<0.06))]:
        if cm.sum()>2:
            q=p[cm]; print(f" {label}: n={cm.sum()} centroid {q.mean(0).round(4)} bbox y {q[:,1].min():.4f}..{q[:,1].max():.4f} z {q[:,2].min():.4f}..{q[:,2].max():.4f} x {q[:,0].min():.4f}..{q[:,0].max():.4f} extent yz mm {((q.max(0)-q.min(0))[1:]*1000).round(1)} meancol {c[cm].mean(0).round(3)}")
    # x depth profile: max x per z band (lid/brow protrusion)
    for zlo in np.arange(0.76,0.801,0.005):
        mm=(p[:,2]>=zlo)&(p[:,2]<zlo+0.005)
        if mm.sum(): print(f"  z {zlo:.3f}: xmax {p[mm,0].max():.4f} xmed {np.median(p[mm,0]):.4f} n={mm.sum()}")
# parts centers
for i in range(2,8):
    v=d[f"p{i}_basis"].astype(float); c=d[f"p{i}_cols"].astype(float)
    print(meta["parts"][i]["name"],"centroid",v.mean(0).round(4),"meancol",c.mean(0).round(3))
