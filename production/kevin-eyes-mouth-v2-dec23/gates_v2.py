import numpy as np, json, hashlib, os
from scipy.spatial import cKDTree
W="/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
add=np.load(f"{W}/kevin_v2_additions.npz"); org=np.load(f"{W}/kevin_v2_organs.npz")
head=d["p1_basis"].astype(float)
jaw_w=d["p1_weights"][:,bones.index("Jaw")].astype(float)
pivot=d["bone_rest"][bones.index("Jaw")][:3,3].astype(float)
def jaw_rot(p,ang,w=None):
    q=p-pivot;ct,st=np.cos(ang),np.sin(ang);r=q.copy()
    r[:,0]=ct*q[:,0]+st*q[:,2];r[:,2]=-st*q[:,0]+ct*q[:,2]
    if w is not None: r=q*(1-w[:,None])+r*w[:,None]
    return r+pivot
def key_delta(name):
    ki=meta["parts"][1]["keys"].index(name);delta=np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]]=d[f"p1_key{ki}_delta"];return delta
g={}
# eye: skin penetration into globe (verts inside R-0.3mm outside aperture ellipse)
for side in "LR":
    cen=add[f"eye_{side}_center"].astype(float); R=0.0095
    dist=np.linalg.norm(head-cen,axis=1)
    ell=((head[:,1]-cen[1])/0.013)**2+((head[:,2]-(cen[2]-0.0005))/0.0027)**2
    inside=(dist<R-0.0003)&(ell>1.2)
    g[f"eye_{side}_skin_verts_inside_globe_outside_aperture"]=int(inside.sum())
    g[f"eye_{side}_center"]=cen.tolist()
    # blink margin final z (upper lid verts after blink, near center y)
    idx=add[f"blink_whole_{side}_idx"]; p=head[idx]+add[f"blink_whole_{side}_delta"].astype(float)
    near=np.abs(p[:,1]-cen[1])<0.006
    g[f"blink_{side}_margin_min_z"]=float(p[near,2].min()) if near.sum() else None
    g[f"blink_{side}_lower_fissure_z"]=float(cen[2]-0.0005-0.0027)
    g[f"blink_{side}_closes_below_lower_fissure"]=bool(p[near,2].min()<cen[2]-0.0005-0.0027) if near.sum() else False
# lip-teeth clearance across talk poses: lip verts (mouth loop region front) vs upper/lower teeth
lip_mask=(head[:,0]>0.105)&(np.abs(head[:,1])<0.035)&(head[:,2]>0.682)&(head[:,2]<0.718)
for pose,kw in [("rest",{}),("AA_jaw20",{"aa":1,"jaw":0.20}),("OH_jaw18",{"oh":1,"jaw":0.18}),("EE",{"ee":1}),("MM",{"mm":1}),("FV",{"fv":1})]:
    p=head.copy(); p[add["lid_drape_idx"]]+=add["lid_drape_delta"].astype(float)
    if kw.get("aa"): p+=key_delta("AA")
    if kw.get("oh"): p+=key_delta("OH")
    if kw.get("ee"): p+=key_delta("EE")
    if kw.get("mm"): p+=key_delta("MM")
    if kw.get("fv"): p+=key_delta("FV")
    if kw.get("jaw"): p=jaw_rot(p,kw["jaw"],jaw_w)
    lip=p[lip_mask]
    for part_i,name in [(2,"upper_teeth"),(3,"lower_teeth")]:
        tp=d[f"p{part_i}_basis"].astype(float)
        if kw.get("jaw") and part_i==3: tp=jaw_rot(tp,kw["jaw"])
        dist,_=cKDTree(tp).query(lip)
        g[f"lip_{name}_min_dist_{pose}_mm"]=float(dist.min()*1000)
# tongue vs soft palate / uvula / teeth
tongue=d["p6_basis"].astype(float)
for key in ["tongue_up","tongue_out","tongue_groove","tongue_retract"]:
    tp=tongue+add[key+"_delta"].astype(float)
    for organ in ["soft_palate","uvula"]:
        dist,_=cKDTree(org[organ+"_verts"].astype(float)).query(tp)
        g[f"{key}_min_dist_{organ}_mm"]=float(dist.min()*1000)
    dist,_=cKDTree(d["p2_basis"].astype(float)).query(tp)
    g[f"{key}_min_dist_upper_teeth_mm"]=float(dist.min()*1000)
# organs containment: min dist to head skin (sample head verts z>0.62)
skin=head[head[:,2]>0.62]
tree=cKDTree(skin)
for organ in ["skull","brain","soft_palate","pharynx","uvula"]:
    v=org[organ+"_verts"].astype(float)
    dist,_=tree.query(v[::7])
    g[f"{organ}_min_dist_to_head_skin_mm"]=float(dist.min()*1000)
    g[f"{organ}_bbox_min"]=v.min(0).tolist(); g[f"{organ}_bbox_max"]=v.max(0).tolist()
# sock vs teeth
dist,_=cKDTree(add["gnm_sock_verts"].astype(float)).query(d["p2_basis"].astype(float))
g["upper_teeth_min_dist_gnm_sock_mm"]=float(dist.min()*1000)
g["approved_carried"]={"knee_deg":[5,62],"hyperextension_frames":0,"fullanim_clearance_min_mm":16.1,
 "facing_dot_velocity":1.0,"voice":"Kokoro am_michael untouched","note":"body/legs/weights byte-unchanged; candidate face additions only"}
json.dump(g,open(f"{W}/gates_v2.json","w"),indent=1)
print(json.dumps(g,indent=1))
