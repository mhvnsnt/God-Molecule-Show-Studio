import sys, numpy as np, json, copy
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
Wdir="/home/hatch/workspace/god-molecule-promo-redo/work"
k=Rig(f"{Wdir}/kevin_rig.npz"); part=k.parts[0]; basis=part["basis"].astype(np.float32)
W2=np.load("/home/hatch/workspace/god-molecule-upgradeB2-dec20/kevin_body_weights_v2.npy").astype(np.float32)
poses=json.loads(open(f"{Wdir}/kevin_poses.json").read()[6:])
B=k.bidx
# neck-trap-clavicle band: upper torso surface, excludes arm/hand dominant
dom=W2.argmax(1)
armdom=np.isin(dom,[B[b] for b in k.bones if ("Arm" in b or "Hand" in b)])
core=[B[b] for b in ["Spine1","Spine2","Neck","Head","LeftShoulder","RightShoulder"]]
band=(basis[:,2]>0.38)&(basis[:,2]<0.635)&(np.abs(basis[:,1])<0.32)&(~armdom)&(W2[:,core].sum(1)>0.5)
bidx=np.where(band)[0]
verts=part["lv"][part["tri"]]
edges=np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
em=band[edges[:,0]]&band[edges[:,1]]; bedges=edges[em]
e0=np.linalg.norm(basis[bedges[:,0]]-basis[bedges[:,1]],axis=1)
ok=e0>1e-6; bedges=bedges[ok]; e0=e0[ok]
# map global->band local
loc=np.full(len(basis),-1,np.int32); loc[bidx]=np.arange(len(bidx))
be_loc=loc[bedges]
def skin_idx(pose,idx,Wx):
    pm=k.pose_matrices(pose); sk=np.array([pm[i]@k.rest_inv[i] for i in range(len(k.bones))],dtype=np.float32)
    pts=basis[idx]; Wsub=Wx[idx]; out=np.zeros_like(pts)
    for bi in range(len(k.bones)):
        sel=np.where(Wsub[:,bi]>0)[0]
        if len(sel): out[sel]+=Wsub[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T+sk[bi][:3,3])
    return out
def stretch(Wx,pose):
    pos=skin_idx(pose,bidx,Wx)
    e1=np.linalg.norm(pos[be_loc[:,0]]-pos[be_loc[:,1]],axis=1); r=e1/e0
    return dict(p99=round(float(np.percentile(r,99)),3),p999=round(float(np.percentile(r,99.9)),3),
                frac_gt2=round(float((r>2).mean()),5),frac_gt3=round(float((r>3).mean()),5),
                max=round(float(r.max()),2))
def grad(Wx):
    d=np.abs(Wx[bedges[:,0]]-Wx[bedges[:,1]]).sum(1)
    return dict(mean=round(float(d.mean()),4),p99=round(float(np.percentile(d,99)),3),p999=round(float(np.percentile(d,99.9)),3))
def mkposes(clav=-0.18,neck_follow=0.0):
    down={kk:tuple(v) for kk,v in poses["down"].items()}
    # B2 solver arms-down delta 0.25 both sides
    d=copy.deepcopy(down)
    for s in ["Left","Right"]:
        for bn in [s+"Arm",s+"ForeArm"]:
            e=list(d[bn]); e[0]+=0.25; d[bn]=tuple(e)
    r=copy.deepcopy(down)
    for s in ["Left","Right"]:
        e=list(r[s+"Arm"]); e[0]+=1.35; r[s+"Arm"]=tuple(e)
        r[s+"Shoulder"]=(clav*min(1.0,max(0.0,r[s+"Arm"][0]+0.62)),0,0)
    ht=copy.deepcopy(d); ht["Head"]=(0,0.55,0); ht["Neck"]=(0,neck_follow*0.55,0)
    ht2=copy.deepcopy(d); ht2["Head"]=(0.35,0,0); ht2["Neck"]=(neck_follow*0.35,0,0)  # nod test
    sh=copy.deepcopy(d)
    for s in ["Left","Right"]: sh[s+"Shoulder"]=(0.30,0,0)
    return {"down_solver":d,"raise":r,"head_turn":ht,"head_nod":ht2,"shrug":sh}
