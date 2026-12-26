import numpy as np, os, sys, shutil
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
W="/home/hatch/workspace/god-molecule-promo-redo/work"; D="/home/hatch/workspace/god-molecule-upgradeB2-dec20"; OUT=f"{D}/static_v2"
os.makedirs(OUT,exist_ok=True)
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
kev.parts[0]["W"]=np.load(f"{D}/kevin_body_weights_v2.npy")
for f in ["tri.bin","lv.bin","cols.bin","meta.txt","skin.json"]:
    shutil.copy(os.path.join(W,"static",f),os.path.join(OUT,f))
rigs=[mars,kev]; NB=sum(len(r.bones) for r in rigs)
basis_l=[];vn_l=[];woff=[0];wbone_l=[];wval_l=[];parts=[];keys=[];kidx=[];kdelta=[];keyval_names=[];voff=0;boff=0
for ri,r in enumerate(rigs):
    for part in r.parts:
        nv=len(part["basis"]); basis_l.append(part["basis"]); vn_l.append(part["vn"]); Wx=part["W"]
        vi,bi=np.nonzero(Wx>0)
        cnt=np.bincount(vi,minlength=nv)
        woff.extend((woff[-1]+np.cumsum(cnt)).tolist())
        wbone_l.append((bi+boff).astype(np.uint8)); wval_l.append(Wx[vi,bi].astype(np.float32))
        pm=part["meta"]; has_weights=bool((Wx>0).any())
        parent=boff+r.bidx[pm["parent_bone"]] if (pm["parent_type"]=="BONE" and pm["parent_bone"] in r.bidx and not has_weights) else -1
        parts.append([voff,voff+nv,parent,ri]+list(part["mw"].astype(np.float32).ravel()))
        for kname,(idx,delta) in part["keys"].items():
            if (ri,kname) not in keyval_names: keyval_names.append((ri,kname))
            keys.append([len(kidx),len(idx),voff,keyval_names.index((ri,kname))]); kidx.extend(idx.tolist()); kdelta.append(delta)
        voff+=nv; print("part",ri,pm.get("name"),nv,flush=True)
    boff+=len(r.bones)
wbone=np.concatenate(wbone_l); wval=np.concatenate(wval_l); NV=voff
rest_inv=np.vstack([r.rest_inv.reshape(len(r.bones),16) for r in rigs]).astype(np.float32)
with open(os.path.join(OUT,"skin.bin"),"wb") as f:
    np.array([NV,NB,len(keys),len(parts),len(wbone),len(kidx),len(keyval_names)],np.int32).tofile(f)
    np.vstack(basis_l).astype(np.float32).tofile(f); np.vstack(vn_l).astype(np.float32).tofile(f)
    np.array(woff,np.int32).tofile(f); wbone.tofile(f)
    pad=(4-len(wbone)%4)%4; f.write(b"\0"*pad); wval.tofile(f)
    for p in parts:
        np.array(p[:4],np.int32).tofile(f); np.array(p[4:],np.float32).tofile(f)
    np.array(keys,np.int32).tofile(f); np.array(kidx,np.int32).tofile(f)
    if kdelta: np.vstack(kdelta).astype(np.float32).tofile(f)
    rest_inv.tofile(f)
print("DONE NV",NV,"NB",NB,"weights",len(wbone),flush=True)
