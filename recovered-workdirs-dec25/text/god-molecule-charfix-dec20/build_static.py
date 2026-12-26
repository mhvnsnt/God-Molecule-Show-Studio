import numpy as np, os, sys, json, shutil
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
W="/home/hatch/workspace/god-molecule-promo-redo/work"
OUT="/home/hatch/workspace/god-molecule-charfix-dec20/static_fixed"
os.makedirs(OUT,exist_ok=True)
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))

# --- Kevin shirt weight smoothing (only change) ---
body=kev.parts[0]; basis=body["basis"]; W0=body["W"].astype(np.float64)
lv=body["lv"]; tri=body["tri"]
verts=lv[tri]  # (ntri,3) vert idx
edges=np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]])
edges=np.unique(np.sort(edges,axis=1),axis=0)
print("body verts",len(basis),"edges",len(edges),flush=True)
# shirt/torso/sleeve region: torso height, not legs/head; any spine/shoulder/arm weight
arm_bones=[kev.bidx[b] for b in ["Spine","Spine1","Spine2","Neck","LeftShoulder","LeftArm","LeftForeArm","RightShoulder","RightArm","RightForeArm"]]
region=(basis[:,2]>0.02)&(basis[:,2]<0.62)&(W0[:,arm_bones].sum(1)>0.01)
print("region verts",int(region.sum()),flush=True)
# Targeted shirt fix: torso shirt verts must not be dragged by arm bones
# (pinch at sleeve/torso boundary). Transfer Arm/ForeArm weight on torso
# (|y|<0.20) to spine, partial in sleeve transition band 0.20-0.30,
# then light Laplacian only to smooth the boundary.
W1=W0.copy()
spine_hi=kev.bidx["Spine2"]; spine_lo=kev.bidx["Spine1"]
for side in ["Left","Right"]:
    for bn in [side+"Arm",side+"ForeArm"]:
        bi=kev.bidx[bn]; w=W1[:,bi].copy()
        ay=np.abs(basis[:,1]); z=basis[:,2]
        band=np.clip((0.30-ay)/0.10,0,1)  # 1 on torso, 0 on sleeve/arm
        band[(z<0.02)|(z>0.60)]=0
        move=w*band
        W1[:,bi]-=move
        hi=z>0.32
        W1[hi,spine_hi]+=move[hi]; W1[~hi,spine_lo]+=move[~hi]
src=np.concatenate([edges[:,0],edges[:,1]]); dst=np.concatenate([edges[:,1],edges[:,0]])
deg=np.bincount(src,minlength=len(basis)).astype(np.float64)
Wm=W1.copy()
for it in range(4):
    acc=np.zeros_like(Wm)
    for c in range(Wm.shape[1]):
        acc[:,c]=np.bincount(src,weights=Wm[dst,c],minlength=len(basis))
    avg=acc/np.maximum(deg,1)[:,None]
    new=Wm.copy(); new[region]=0.65*Wm[region]+0.35*avg[region]
    Wm=new
W1[region]=0.6*W1[region]+0.4*Wm[region]
W1[W1<0.008]=0.0
s=W1.sum(1,keepdims=True); bad=(s[:,0]<=0); W1[bad]=W0[bad]; s=W1.sum(1,keepdims=True); W1=W1/s
W1[~region]=W0[~region]
# gate metrics: edge weight-gradient in region; posed stretch arms-up
def grad(Wx):
    d=np.abs(Wx[edges[:,0]]-Wx[edges[:,1]]).sum(1)
    m=region[edges[:,0]]&region[edges[:,1]]
    return float(d[m].mean()), float(np.percentile(d[m],99))
print("weight-grad mean/p99 before",grad(W0),"after",grad(W1),flush=True)
kposes=json.loads(open(os.path.join(W,"kevin_poses.json")).read()[6:])
def stretch(Wx,pose):
    pm=kev.pose_matrices(pose); skin=np.array([pm[i]@kev.rest_inv[i] for i in range(len(kev.bones))])
    pts=basis.astype(np.float64); out=np.zeros_like(pts)
    for bi in range(len(kev.bones)):
        w=Wx[:,bi]; sel=w>0
        if sel.any(): out[sel]+=w[sel,None]*(pts[sel]@skin[bi][:3,:3].T+skin[bi][:3,3])
    e0=np.linalg.norm(basis[edges[:,0]]-basis[edges[:,1]],axis=1)
    e1=np.linalg.norm(out[edges[:,0]]-out[edges[:,1]],axis=1)
    m=region[edges[:,0]]&region[edges[:,1]]&(e0>1e-6)
    r=e1[m]/e0[m]
    return float(np.percentile(r,99)),float(np.percentile(r,99.9)),float((r>2).mean())
for pn in ["down","relaxed","gesture"]:
    if pn in kposes: print("stretch",pn,"before",stretch(W0,kposes[pn]),"after",stretch(W1,kposes[pn]),flush=True)
# arms raised pose: rotate arms up from relaxed (test only)
up={k:list(v) for k,v in kposes["relaxed"].items()}
for b,sgn in [("LeftArm",1),("RightArm",-1)]:
    if b in up: up[b][0]+= -1.9
print("stretch arms-up before",stretch(W0,up),"after",stretch(W1,up),flush=True)
np.save("/home/hatch/workspace/god-molecule-charfix-dec20/kevin_body_weights_fixed.npy",W1.astype(np.float32))
kev.parts[0]["W"]=W1.astype(np.float32)

# --- rebuild skin.bin exactly as prep_skin.py, copy tri/lv/cols/meta exact ---
for f in ["tri.bin","lv.bin","cols.bin","meta.txt","skin.json"]:
    shutil.copy(os.path.join(W,"static",f),os.path.join(OUT,f))
rigs=[mars,kev]; NB=sum(len(r.bones) for r in rigs)
basis_l=[];vn_l=[];woff=[0];wbone=[];wval=[];parts=[];keys=[];kidx=[];kdelta=[];keyval_names=[]
voff=0;boff=0
for ri,r in enumerate(rigs):
    for part in r.parts:
        nv=len(part["basis"]); basis_l.append(part["basis"]); vn_l.append(part["vn"])
        Wx=part["W"]
        for vi in range(nv):
            nz=np.where(Wx[vi]>0)[0]
            for bi in nz: wbone.append(boff+int(bi)); wval.append(Wx[vi,bi])
            woff.append(len(wbone))
        pm=part["meta"]; has_weights=bool((Wx>0).any())
        parent=boff+r.bidx[pm["parent_bone"]] if (pm["parent_type"]=="BONE" and pm["parent_bone"] in r.bidx and not has_weights) else -1
        parts.append([voff,voff+nv,parent,ri]+list(part["mw"].astype(np.float32).ravel()))
        for kname,(idx,delta) in part["keys"].items():
            if (ri,kname) not in keyval_names: keyval_names.append((ri,kname))
            keys.append([len(kidx),len(idx),voff,keyval_names.index((ri,kname))])
            kidx.extend(idx.tolist()); kdelta.append(delta)
        voff+=nv
    boff+=len(r.bones)
NV=voff; rest_inv=np.vstack([r.rest_inv.reshape(len(r.bones),16) for r in rigs]).astype(np.float32)
with open(os.path.join(OUT,"skin.bin"),"wb") as f:
    np.array([NV,NB,len(keys),len(parts),len(wbone),len(kidx),len(keyval_names)],np.int32).tofile(f)
    np.vstack(basis_l).astype(np.float32).tofile(f); np.vstack(vn_l).astype(np.float32).tofile(f)
    np.array(woff,np.int32).tofile(f); np.array(wbone,np.uint8).tofile(f)
    pad=(4-len(wbone)%4)%4; f.write(b"\0"*pad)
    np.array(wval,np.float32).tofile(f)
    for p in parts:
        np.array(p[:4],np.int32).tofile(f); np.array(p[4:],np.float32).tofile(f)
    np.array(keys,np.int32).tofile(f); np.array(kidx,np.int32).tofile(f)
    if kdelta: np.vstack(kdelta).astype(np.float32).tofile(f)
    rest_inv.tofile(f)
print("NV",NV,"NB",NB,"weights",len(wbone),"keyvals",keyval_names,flush=True)
print("DONE")
