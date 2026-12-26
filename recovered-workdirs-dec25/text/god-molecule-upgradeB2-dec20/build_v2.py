import sys, numpy as np, json, copy, os, shutil
sys.path.insert(0,"/home/hatch/workspace/god-molecule-upgradeB2-dec20")
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from collision import k,basis,Wfix,poses,skin,arm_idx,pen_stats,dom
from rig import Rig
D="/home/hatch/workspace/god-molecule-upgradeB2-dec20"
part=k.parts[0]; tri=part["tri"]; lv=part["lv"]
verts=lv[tri]
edges=np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
print("edges",len(edges),flush=True)
# shoulder/sleeve band
band=(basis[:,2]>0.30)&(basis[:,2]<0.64)&(np.abs(basis[:,1])>0.08)&(np.abs(basis[:,1])<0.40)
print("band verts",int(band.sum()),flush=True)
src=np.concatenate([edges[:,0],edges[:,1]]); dst=np.concatenate([edges[:,1],edges[:,0]])
deg=np.bincount(src,minlength=len(basis)).astype(np.float32)
def smooth(W0,iters,alpha):
    Wm=W0.copy()
    for it in range(iters):
        acc=np.zeros_like(Wm)
        for c in range(Wm.shape[1]):
            if Wm[:,c].max()>0: acc[:,c]=np.bincount(src,weights=Wm[dst,c],minlength=len(basis))
        avg=acc/np.maximum(deg,1)[:,None]
        new=Wm.copy(); new[band]=(1-alpha)*Wm[band]+alpha*avg[band]; Wm=new
        print(" iter",it,flush=True)
    Wm[~band]=W0[~band]; Wm[Wm<0.006]=0
    s=Wm.sum(1,keepdims=True); bad=s[:,0]<=0; Wm[bad]=W0[bad]; s=Wm.sum(1,keepdims=True)
    return (Wm/s).astype(np.float32)
def stretch(Wx,pose):
    idx=np.where(band)[0]
    pos,_=skin(pose,idx,Wx)
    # edges inside band
    m=band[edges[:,0]]&band[edges[:,1]]
    e=edges[m]; posmap={v:i for i,v in enumerate(idx)}
    # vectorized via full pos array sparse
    full=np.zeros((len(basis),3),np.float32); full[idx]=pos
    e0=np.linalg.norm(basis[e[:,0]]-basis[e[:,1]],axis=1); e1=np.linalg.norm(full[e[:,0]]-full[e[:,1]],axis=1)
    ok=e0>1e-6; r=e1[ok]/e0[ok]
    return float(np.percentile(r,99)),float(np.percentile(r,99.9)),float((r>2).mean()),float((r>3).mean())
def grad(Wx):
    m=band[edges[:,0]]&band[edges[:,1]]; e=edges[m]
    d=np.abs(Wx[e[:,0]]-Wx[e[:,1]]).sum(1)
    return float(d.mean()),float(np.percentile(d,99))
# T-raise pose: down + da 1.35 both arms
raise_pose=copy.deepcopy(poses["down"])
for side in ["Left","Right"]:
    e=list(raise_pose[side+"Arm"]); e[0]+=1.35; raise_pose[side+"Arm"]=e
print("grad before",grad(Wfix),flush=True)
print("stretch raise before",stretch(Wfix,raise_pose),flush=True)
print("stretch down before",stretch(Wfix,poses["down"]),flush=True)
W2=smooth(Wfix,6,0.45)
print("grad after",grad(W2),flush=True)
print("stretch raise after",stretch(W2,raise_pose),flush=True)
print("stretch down after",stretch(W2,poses["down"]),flush=True)
# clavicle/shoulder follow test on raise
for f in [0.1,0.18,0.25]:
    p2=copy.deepcopy(raise_pose)
    for side in ["Left","Right"]:
        p2[side+"Shoulder"]=[f*1.35,0,0]
    print("stretch raise shoulder-follow",f,stretch(W2,p2),flush=True)
np.save(f"{D}/kevin_body_weights_v2.npy",W2)
# build static_v2 (same as charfix build_static but W2)
W="/home/hatch/workspace/god-molecule-promo-redo/work"; OUT=f"{D}/static_v2"; os.makedirs(OUT,exist_ok=True)
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
kev.parts[0]["W"]=W2
for f in ["tri.bin","lv.bin","cols.bin","meta.txt","skin.json"]:
    shutil.copy(os.path.join(W,"static",f),os.path.join(OUT,f))
rigs=[mars,kev]; NB=sum(len(r.bones) for r in rigs)
basis_l=[];vn_l=[];woff=[0];wbone=[];wval=[];parts=[];keys=[];kidx=[];kdelta=[];keyval_names=[];voff=0;boff=0
for ri,r in enumerate(rigs):
    for part in r.parts:
        nv=len(part["basis"]); basis_l.append(part["basis"]); vn_l.append(part["vn"]); Wx=part["W"]
        for vi in range(nv):
            nz=np.where(Wx[vi]>0)[0]
            for bi in nz: wbone.append(boff+int(bi)); wval.append(Wx[vi,bi])
            woff.append(len(wbone))
        pm=part["meta"]; has_weights=bool((Wx>0).any())
        parent=boff+r.bidx[pm["parent_bone"]] if (pm["parent_type"]=="BONE" and pm["parent_bone"] in r.bidx and not has_weights) else -1
        parts.append([voff,voff+nv,parent,ri]+list(part["mw"].astype(np.float32).ravel()))
        for kname,(idx,delta) in part["keys"].items():
            if (ri,kname) not in keyval_names: keyval_names.append((ri,kname))
            keys.append([len(kidx),len(idx),voff,keyval_names.index((ri,kname))]); kidx.extend(idx.tolist()); kdelta.append(delta)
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
print("static_v2 done NV",NV,"NB",NB,flush=True)
