import numpy as np, json, hashlib, subprocess, os
from PIL import Image, ImageDraw
W="/home/hatch/workspace/god-molecule-kevin-face-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
add=np.load(f"{W}/kevin_face_candidate_additions.npz")
head=d["p1_basis"].astype(np.float64); lv=d["p1_lv"]; cols=d["p1_cols"]
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
tri=d["p1_tri"]; V=lv[tri]; cut=set(add["head_aperture_cut_tris"].tolist())
keep_tri=np.array([i for i in range(len(tri)) if i not in cut])
jaw_w=d["p1_weights"][:,bones.index("Jaw")].astype(np.float64)
pivot=d["bone_rest"][bones.index("Jaw")][:3,3].astype(np.float64)
def jaw_rot(p,ang,w=None):
    # pitch about lateral y axis through pivot; sign chosen chin drops
    q=p-pivot; ct,st=np.cos(ang),np.sin(ang)
    r=q.copy(); r[:,0]=ct*q[:,0]+st*q[:,2]; r[:,2]=-st*q[:,0]+ct*q[:,2]
    if w is not None: r=q*(1-w[:,None])+r*w[:,None]
    return r+pivot
def key_delta(name):
    ki=meta["parts"][1]["keys"].index(name); delta=np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]]=d[f"p1_key{ki}_delta"]; return delta
def head_pose(blink=0,aa=0,jaw=0,wf=0):
    p=head.copy()
    if blink:
        for s in "LR":
            p[add[f"blink_whole_{s}_idx"]]+=blink*add[f"blink_whole_{s}_delta"]
        p+=blink*(key_delta("blink_L")+key_delta("blink_R"))*0.5
    if aa: p+=aa*key_delta("AA")
    if wf:
        for k in ["brow_raise","nostril_flare","cheek_raise","jawline_tense"]:
            p[add[f"wf_{k}_idx"]]+=wf*add[f"wf_{k}_delta"]
    if jaw: p=jaw_rot(p,jaw,jaw_w)
    return p
def part(i,jaw=0,extra=None):
    p=d[f"p{i}_basis"].astype(np.float64); c=d[f"p{i}_cols"]; l=d[f"p{i}_lv"]
    cc=np.zeros((len(p),3)); n=np.zeros(len(p)); np.add.at(cc,l,c); np.add.at(n,l,1); cc/=n[:,None]
    if extra is not None: p=p+extra
    if jaw and meta["parts"][i]["name"] in ("KEVIN_TEETH_LOWER","KEVIN_GUMS_LOWER","KEVIN_TONGUE"):
        p=jaw_rot(p,jaw)
    return p,cc
def srgb(c): return np.clip(np.power(np.clip(c,0,1),0.45)*255,0,255).astype(np.uint8)
def render(items,cam,center,scale=2600,size=(720,540),label=""):
    # items: list (verts, cols_linear, point_radius_px)
    img=np.tile(np.array([28,30,38],np.uint8),(size[1],size[0],1))
    cam=np.array(cam,float); center=np.array(center,float)
    fwd=center-cam; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,0,1]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
    for verts,col,rad in items:
        rel=verts-center; x=rel@right; y=rel@up; depth=rel@fwd
        px=(size[0]/2+x*scale).astype(int); py=(size[1]/2-y*scale).astype(int)
        order=np.argsort(-depth)  # far first (depth larger = farther from cam? fwd cam->center, larger = beyond)
        cc=srgb(col)
        for r in range(rad+1):
            for s in range(rad+1):
                X=px[order]+r; Y=py[order]+s
                m=(X>=0)&(X<size[0])&(Y>=0)&(Y<size[1])
                img[Y[m],X[m]]=cc[order][m]
    im=Image.fromarray(img); dr=ImageDraw.Draw(im)
    dr.rectangle([0,size[1]-26,size[0],size[1]],fill=(0,0,0)); dr.text((8,size[1]-20),label,fill=(255,255,0))
    return im
def face_items(blink=0,aa=0,jaw=0,wf=0,tongue_key=None,uvula=0):
    items=[(head_pose(blink,aa,jaw,wf),vc,1)]
    for s in "LR": items.append((add[f"eye_{s}_verts"].astype(float),add[f"eye_{s}_cols"].astype(float),1))
    for i in range(2,8):
        extra=None
        if meta["parts"][i]["name"]=="KEVIN_TONGUE" and tongue_key: extra=add[tongue_key+"_delta"].astype(float)
        p,c=part(i,jaw,extra); items.append((p,c,1))
    items.append((add["palate_verts"].astype(float),add["palate_cols"].astype(float),1))
    uv=add["uvula_verts"].astype(float)+uvula*add["uvula_sway_fwd_delta"].astype(float)
    items.append((uv,add["uvula_cols"].astype(float),1))
    return items
# --- gates ---
g={}
# lip vs teeth front clearance (rest + talk): upper lip verts z .695-.715 x front vs teeth xmax in y bins
teeth=parts_t=d["p2_basis"].astype(float)
lip=head[(head[:,2]>0.695)&(head[:,2]<0.72)&(np.abs(head[:,1])<0.03)&(head[:,0]>0.10)]
g["upper_lip_front_x_mm"]=float(lip[:,0].max()*1000); g["upper_teeth_front_x_mm"]=float(teeth[:,0].max()*1000)
g["lip_teeth_clearance_mm"]=float((lip[:,0].max()-teeth[:,0].max())*1000)
# tongue keys vs palate/teeth: min distance tongue posed to palate verts & upper teeth
from scipy.spatial import cKDTree
tongue=d["p6_basis"].astype(float)
for k in ["tongue_up","tongue_out","tongue_groove","tongue_retract"]:
    p=tongue+add[k+"_delta"].astype(float)
    g[k+"_min_dist_palate_mm"]=float(cKDTree(add["palate_verts"].astype(float)).query(p)[0].min()*1000)
    g[k+"_min_dist_upper_teeth_mm"]=float(cKDTree(teeth).query(p)[0].min()*1000)
# uvula vs tongue
for s in [0,1]:
    uv=add["uvula_verts"].astype(float)+s*add["uvula_sway_fwd_delta"].astype(float)
    g[f"uvula_sway{s}_min_dist_tongue_mm"]=float(cKDTree(tongue).query(uv)[0].min()*1000)
# eyeball vs lid skin (aperture rim verts distance to globe center - R)
for s in "LR":
    cen=add[f"eye_{s}_center"].astype(float)
    rim=head[(np.abs(np.linalg.norm(head-cen,axis=1)-0.0125)<0.01)&(head[:,0]>0.09)]
    g[f"eye_{s}_lid_skin_near_globe_verts"]=int(len(rim))
    g[f"eye_{s}_center"]=cen.tolist()
# blink coverage: margin travel
for s in "LR":
    idx=add[f"blink_whole_{s}_idx"]; delta=add[f"blink_whole_{s}_delta"].astype(float)
    g[f"blink_whole_{s}_max_travel_mm"]=float(np.linalg.norm(delta,axis=1).max()*1000)
    g[f"blink_whole_{s}_margin_final_z"]=float((head[idx]+delta)[:,2].min())
# skull/brain containment vs head ellipsoid approx from cross-sections + nearest head vert
for name in ["skull","brain"]:
    v=add[f"{name}_verts"].astype(float)
    dist=cKDTree(head).query(v)[0]
    g[f"{name}_min_dist_to_head_skin_mm"]=float(dist.min()*1000)
    g[f"{name}_bbox_min"]=v.min(0).tolist(); g[f"{name}_bbox_max"]=v.max(0).tolist()
g["head_bbox_min"]=head.min(0).tolist(); g["head_bbox_max"]=head.max(0).tolist()
# jaw chin travel
cand=np.where((jaw_w>0.85)&(np.abs(head[:,1])<0.03)&(head[:,2]>0.62)&(head[:,2]<0.70))[0]; chin=cand[np.argmax(head[cand,0])]
posed=jaw_rot(head[chin:chin+1],0.16)[0]
g["chin_rest"]=head[chin].tolist(); g["chin_jaw016"]=posed.tolist()
g["chin_drop_mm"]=float((head[chin,2]-posed[2])*1000)
# approved unchanged hashes
for f in ["skin.bin","cols.bin","lv.bin","tri.bin"]:
    g[f"approved_{f}_sha256"]=hashlib.sha256(open(f"/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved/{f}","rb").read()).hexdigest()
g["approved_gates_carried"]={"knee_deg":[5.0,62.0],"hyperextension_frames":0,"fullanim_clearance_min_mm":16.1,
 "facing_dot_velocity":1.0,"voice":"Kokoro am_michael 0.95 untouched","note":"candidate adds face parts only; body/legs/weights byte-unchanged"}
json.dump(g,open(f"{W}/gates.json","w"),indent=1); print(json.dumps(g,indent=1))

