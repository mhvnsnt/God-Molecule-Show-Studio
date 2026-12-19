import numpy as np, os, sys, json
sys.path.insert(0,os.path.dirname(__file__))
from rig import Rig
W=os.path.dirname(__file__)
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
rigs=[mars,kev]; NB=sum(len(r.bones) for r in rigs)
basis=[];vn=[];woff=[0];wbone=[];wval=[];parts=[];keys=[];kidx=[];kdelta=[]
keyval_names=[]  # (rig,keyname)
voff=0; boff=0
for ri,r in enumerate(rigs):
    for part in r.parts:
        nv=len(part["basis"]); basis.append(part["basis"]); vn.append(part["vn"])
        Wm=part["W"]
        for vi in range(nv):
            nz=np.where(Wm[vi]>0)[0]
            for bi in nz: wbone.append(boff+int(bi)); wval.append(Wm[vi,bi])
            woff.append(len(wbone))
        pm=part["meta"]
        # SINGLE DEFORM PATH (oral-rig fix 2026-12-19): weighted parts are
        # moved by skinning alone; bone-parent matrix only for unweighted
        # parts (eyes). Mars teeth/gums/tongue are BOTH bone-parented and
        # armature-weighted in the blend = double head transform = mouth
        # floating out of the face on turns. See oral_gate.py.
        has_weights=bool((Wm>0).any())
        parent=boff+r.bidx[pm["parent_bone"]] if (pm["parent_type"]=="BONE" and pm["parent_bone"] in r.bidx and not has_weights) else -1
        parts.append([voff,voff+nv,parent,ri]+list(part["mw"].astype(np.float32).ravel()))
        for kname,(idx,delta) in part["keys"].items():
            if (ri,kname) not in keyval_names: keyval_names.append((ri,kname))
            keys.append([len(kidx),len(idx),voff,keyval_names.index((ri,kname))])
            kidx.extend(idx.tolist()); kdelta.append(delta)
        voff+=nv
    boff+=len(r.bones)
NV=voff
rest_inv=np.vstack([r.rest_inv.reshape(len(r.bones),16) for r in rigs]).astype(np.float32)
out=os.path.join(W,"static")
with open(os.path.join(out,"skin.bin"),"wb") as f:
    np.array([NV,NB,len(keys),len(parts),len(wbone),len(kidx),len(keyval_names)],np.int32).tofile(f)
    np.vstack(basis).astype(np.float32).tofile(f); np.vstack(vn).astype(np.float32).tofile(f)
    np.array(woff,np.int32).tofile(f); np.array(wbone,np.uint8).tofile(f)
    # pad wbone to 4-byte alignment
    pad=(4-len(wbone)%4)%4; f.write(b"\0"*pad)
    np.array(wval,np.float32).tofile(f)
    for p in parts:
        np.array(p[:4],np.int32).tofile(f); np.array(p[4:],np.float32).tofile(f)
    np.array(keys,np.int32).tofile(f)
    np.array(kidx,np.int32).tofile(f)
    if kdelta: np.vstack(kdelta).astype(np.float32).tofile(f)
    rest_inv.tofile(f)
json.dump({"keyvals":keyval_names,"mars_bones":len(mars.bones),"kev_bones":len(kev.bones)},
          open(os.path.join(out,"skin.json"),"w"))
print("NV",NV,"NB",NB,"keys",len(keys),"keyvals",keyval_names,"parts",len(parts),"weights",len(wbone),"deltas",len(kidx))
