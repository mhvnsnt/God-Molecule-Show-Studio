import numpy as np, json, math
from scipy.spatial import cKDTree
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64); w=w_prior=z["p0_weights"].astype(np.float64)
st=np.load(f"{ROOT}/work/strands.npz",allow_pickle=False)
hair,prior_hair,grown,bnd=st["hair"],st["prior_hair"],st["grown"],st["bnd"]
lab1,lab2,d1,d2=st["lab1"],st["lab2"],st["d1"].astype(float),st["d2"].astype(float)
geo_bnd,groot=st["geo_bnd"].astype(float),st["groot"].astype(float)
guides,radii=st["guides"],st["radii"]; K=len(guides)
hi=st["hi"]; gdist=np.zeros(len(pos)); garc=np.zeros(len(pos))
gdist[hi]=st["gdist_hi"]; garc[hi]=st["garc_hi"]
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
# ---- skinning weights: sparse (vert, bone, weight); bones 0..5 prior head set, dread bones 6+i*4+s
# dread_total: boundary weld (0 at hairline) x root baseline/tip freedom x guide-distance attenuation
weld=np.maximum(ss(geo_bnd/0.055), ss((garc-0.55)/0.30)*0.95)  # tips free even near lower boundary; hairline garc~0 stays welded
tip_free=ss((garc-0.40)/0.60)*ss((geo_bnd-0.05)/0.10)
att=1.0-0.55*ss((gdist-0.045)/0.06)
dread_total=np.where(hair, weld*(0.40+0.52*tip_free)*att, 0.0)
# strand blend primary/secondary (sharp softmax on anisotropic distance gap)
gap=np.where(np.isfinite(d2-d1),d2-d1,1.0)
alpha=np.where(hair, 1.0/(1.0+np.exp(-np.clip(gap/0.010,-30,30))), 1.0)
# segment blend gaussian over arc t
centers=np.array([0.125,0.375,0.625,0.875])
cw=np.exp(-0.5*((garc[:,None]-centers[None,:])/0.17)**2); cw/=cw.sum(1,keepdims=True)
verts=[];bones=[];ws=[]
# non-hair: EXACT prior head/jaw (cols 2,3); also any other prior cols for non-hair are zero except head/jaw
nh=np.where(~hair)[0]
for col in (2,3):
    m=nh[w_prior[nh,col]>0]
    verts.append(m); bones.append(np.full(len(m),col)); ws.append(w_prior[m,col])
# hair: head remainder + strand segments (jaw weight of hair verts is 0 in prior; assert)
head_w=1.0-dread_total-w_prior[:,3]  # preserve tiny prior jaw weight on grown hair verts exact
mj=hi[w_prior[hi,3]>0]; verts.append(mj); bones.append(np.full(len(mj),3)); ws.append(w_prior[mj,3])
m=hi[head_w[hi]>1e-7]; verts.append(m); bones.append(np.full(len(m),2)); ws.append(head_w[m])
for lab,frac in ((lab1,alpha),(lab2,1-alpha)):
    for s in range(4):
        ww=dread_total[hi]*frac[hi]*cw[hi,s]
        sel=ww>1e-6
        verts.append(hi[sel]); bones.append(6+lab[hi[sel]]*4+s); ws.append(ww[sel])
verts=np.concatenate(verts); bones=np.concatenate(bones); ws=np.concatenate(ws)
# gates
wsum=np.bincount(verts,weights=ws,minlength=len(pos))
fore=(~hair)&(pos[:,2]>0.50)&(pos[:,2]<0.72)&(pos[:,1]<-0.12)
mouth=(~hair)&(pos[:,2]>0.15)&(pos[:,2]<0.40)&(pos[:,1]<-0.15)
# non-hair exactness: reconstruct head/jaw from sparse
rec=np.zeros((len(pos),2))
for j,col in enumerate((2,3)):
    sel=bones==col; rec[:,j]=np.bincount(verts[sel],weights=ws[sel],minlength=len(pos))
gate={
 "expanded_hair_verts":int(hair.sum()),"prior_hair_verts":int(prior_hair.sum()),"grown_lower_dread_verts":int(grown.sum()),
 "nonhair_verts":int((~hair).sum()),
 "nonhair_head_jaw_maxdiff_vs_prior":float(np.abs(rec[~hair]-w_prior[~hair,2:4]).max()),
 "nonhair_changed_verts":int((np.abs(rec[~hair]-w_prior[~hair,2:4]).max(1)>0).sum()),
 "nonhair_dread_weight_max":float(ws[(bones>=6)&(~hair[verts])].max()) if ((bones>=6)&(~hair[verts])).any() else 0.0,
 "forehead_nonhair_n":int(fore.sum()),"forehead_changed_verts":int((np.abs(rec[fore]-w_prior[fore,2:4]).max(1)>0).sum()),
 "mouth_jaw_nonhair_n":int(mouth.sum()),"mouth_changed_verts":int((np.abs(rec[mouth]-w_prior[mouth,2:4]).max(1)>0).sum()),
 "boundary_hair_n":int(bnd.sum()),"boundary_dread_w_max":float(dread_total[bnd].max()),
 "hair_dread_w_mean":float(dread_total[hair].mean()),"hair_dread_w_max":float(dread_total[hair].max()),
 "tip_dread_w_mean_arc_gt_0.8":float(dread_total[hair&(garc>0.8)].mean()),
 "weight_sum_min":float(wsum.min()),"weight_sum_max":float(wsum.max()),
 "sparse_influences":int(len(ws)),"max_influences_per_vert":int(np.bincount(verts,minlength=len(pos)).max()),
 "bones_total":int(6+K*4),"strands":int(K)}
print(json.dumps(gate,indent=1))
np.savez_compressed(f"{ROOT}/work/weights.npz",verts=verts.astype(np.int32),bones=bones.astype(np.int32),
 ws=ws.astype(np.float32),dread_total=dread_total.astype(np.float32),garc=garc.astype(np.float32),alpha=alpha.astype(np.float32))
json.dump(gate,open(f"{ROOT}/work/weight_gates.json","w"),indent=1)

