import numpy as np, json
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"]))
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float)
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
print("parts",[p["name"] for p in meta["parts"]])
print("bones",meta["bones"])
print("head bbox min",head.min(0).round(4),"max",head.max(0).round(4),"extent mm",((head.max(0)-head.min(0))*1000).round(1))
# z profile width / front x
for z in np.arange(0.60,0.905,0.02):
    m=(np.abs(head[:,2]-z)<0.01)
    if m.sum()>5:
        p=head[m]; print(f"z {z:.2f} n={m.sum()} y {p[:,1].min()*1000:.0f}..{p[:,1].max()*1000:.0f} width {(p[:,1].max()-p[:,1].min())*1000:.0f} xmax {p[:,0].max()*1000:.0f} xmin {p[:,0].min()*1000:.0f}")
# front profile: max x in narrow midline band per z
print("midline front profile |y+0.004|<8mm")
for z in np.arange(0.62,0.905,0.01):
    m=(np.abs(head[:,2]-z)<0.005)&(np.abs(head[:,1]+0.004)<0.008)
    if m.sum()>2: print(f" z {z:.2f} xmax {head[m,0].max()*1000:.1f} n={m.sum()}")
# dark clusters finer: eye region color histogram by z rows
for side,s in [("L",1),("R",-1)]:
    print(side)
    for zlo in np.arange(0.75,0.82,0.005):
        m=(np.sign(head[:,1]+0.004)==s)&(head[:,0]>0.07)&(np.abs(head[:,1]+0.004)>0.008)&(np.abs(head[:,1]+0.004)<0.07)&(head[:,2]>=zlo)&(head[:,2]<zlo+0.005)&(vc.max(1)<0.08)
        if m.sum(): print(f"  dark z {zlo:.3f} n={m.sum()} ymean {head[m,1].mean()*1000:.1f} y {head[m,1].min()*1000:.0f}..{head[m,1].max()*1000:.0f} xmean {head[m,0].mean()*1000:.0f}")
# light sclera-ish in eye box
for side,s in [("L",1),("R",-1)]:
    m=(np.sign(head[:,1]+0.004)==s)&(head[:,0]>0.08)&(np.abs(head[:,1]+0.004)>0.01)&(np.abs(head[:,1]+0.004)<0.065)&(head[:,2]>0.76)&(head[:,2]<0.80)&(vc.max(1)>0.20)&(vc.max(1)-vc.min(1)<0.10)
    if m.sum(): print(side,"light-neutral n",m.sum(),"centroid mm",(head[m].mean(0)*1000).round(1),"y range",(head[m,1].min()*1000,head[m,1].max()*1000),"z",(head[m,2].min()*1000,head[m,2].max()*1000))
# nose: frontmost points by z
for zlo,zhi in [(0.70,0.72),(0.72,0.74),(0.74,0.76),(0.76,0.78)]:
    m=(head[:,2]>zlo)&(head[:,2]<zhi); i=np.where(m)[0][np.argmax(head[m,0])]
    print(f"frontmost z{zlo}-{zhi}: {(head[i]*1000).round(1)} col {vc[i].round(3)}")
# alae: width of nose at z .715-.735 front x>0.11
m=(head[:,0]>0.11)&(head[:,2]>0.71)&(head[:,2]<0.74)
print("nose front y extent mm",head[m,1].min()*1000,head[m,1].max()*1000)
# ears: extreme y in z .72-.80, x<0.03
m=(head[:,2]>0.72)&(head[:,2]<0.81)&(head[:,0]<0.04)
print("ear zone y",head[m,1].min()*1000,head[m,1].max()*1000)
# chin: lowest front
m=head[:,0]>0.07; i=np.where(m)[0][np.argmin(head[m,2])]; print("chin lowest front mm",(head[i]*1000).round(1))
print("crown mm",head[:,2].max()*1000)
# bone rest positions eye/jaw/head/neck
for b in meta["bones"]:
    if any(k in b.lower() for k in ["eye","jaw","head","neck","brow"]):
        print(b,(d["bone_rest"][meta["bones"].index(b)][:3,3]*1000).round(1))
# GNM donor proportions
donor=np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz",allow_pickle=True)
print("donor keys",donor.files)
g=donor["gnm_verts"].astype(float)
print("gnm bbox min",g.min(0).round(3),"max",g.max(0).round(3),"extent",((g.max(0)-g.min(0))).round(3))
for side in "LR":
    used=donor[f"donor_eye_{side}_used"]; v=g[used]
    print("gnm eye",side,"center",v.mean(0).round(4),"extent",(v.max(0)-v.min(0)).round(4))
