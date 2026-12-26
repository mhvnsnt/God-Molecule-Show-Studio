# Kevin TOP of shoulder above clavicle -> trapezius -> neck-shoulder
# connection jagged triangles fix (Dec 20, owner exact area).
# Root cause measured on B2 weights: the shoulder cap at the very top
# (z 0.60-0.626, |y| 0.098-0.178, 2,468 verts) is Arm-dominant while its
# neighbours on the trap slope are Spine2/Shoulder, plus isolated Head=1.0
# verts embedded in the trap and Neck weight only ~0.1 in the neck column.
# Arm moves, trap stays: spike triangles along the top shoulder line.
# An earlier band that excluded Arm-dominant verts made this exact region
# worse at p99.9 (boundary ring); this build treats the cap itself.
# Fix: authored Arm/ForeArm weight cap on the top surface (cap grows with
# lateral distance, excess to same-side Shoulder/Spine2), Laplacian
# smoothing over the full neck-trap-clavicle band INCLUDING the cap,
# authored Neck/Head falloff in the neck column, cap re-applied, re-smooth.
# Rest pose unchanged (weights sum to 1, skin=I at rest). Outside the
# treatment band weights are byte-identical to B2.
import sys, os, shutil
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-trap-dec20")
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from common import k, basis, W2, band, bidx, B
from common2 import band2, b2idx, b2e_loc, fh_dom
from rig import Rig
D="/home/hatch/workspace/god-molecule-kevin-trap-dec20"
src=np.concatenate([b2e_loc[:,0],b2e_loc[:,1]]); dst=np.concatenate([b2e_loc[:,1],b2e_loc[:,0]])
deg=np.bincount(src,minlength=len(b2idx)).astype(np.float32)
cols=[c for c in range(W2.shape[1]) if W2[b2idx,c].max()>0]
def _finish(W,W0,keep_mask):
    W[W<0.004]=0; s=W.sum(1,keepdims=True); bad=s[:,0]<=0; W[bad]=W0[bad]
    s=W.sum(1,keepdims=True); W=(W/np.maximum(s,1e-9)).astype(np.float32)
    W[~keep_mask]=W0[~keep_mask]; return W
def smooth_band(W0,iters,alpha):
    W=W0.copy(); sub=W[b2idx][:,cols].copy()
    for it in range(iters):
        acc=np.zeros_like(sub)
        for j in range(len(cols)): acc[:,j]=np.bincount(src,weights=sub[dst,j],minlength=len(b2idx))
        sub=(1-alpha)*sub+alpha*(acc/np.maximum(deg,1)[:,None])
    W[b2idx,:]=0; W[np.ix_(b2idx,cols)]=sub
    return _finish(W,W0,band2)
def arm_cap(W0):
    W=W0.copy(); p=basis
    m=(p[:,2]>0.52)&(np.abs(p[:,1])<0.34)&(~fh_dom)
    idx=np.where(m)[0]; ay=np.abs(p[idx,1])
    cap=0.02+0.85*np.clip((ay-0.09)/0.32,0,1)**1.5  # tuned: top-cap lateral fly 55mm->5.5mm arms-down
    zf=np.clip((p[idx,2]-0.52)/0.06,0,1); cap=1-(1-cap)*zf
    for side,sgn in [("Left",-1),("Right",1)]:
        sel=idx[np.sign(p[idx,1])==sgn]; c=cap[np.sign(p[idx,1])==sgn]
        armcols=[B[side+"Arm"],B[side+"ForeArm"]]
        tot=W[sel][:,armcols].sum(1); excess=np.maximum(0,tot-c)
        frac=np.where(tot>1e-6,excess/np.maximum(tot,1e-6),0)
        for ac in armcols: W[sel,ac]*=(1-frac)
        W[sel,B[side+"Shoulder"]]+=excess*0.65; W[sel,B["Spine2"]]+=excess*0.35
    return _finish(W,W0,band2)
def authored_neck(W0,neck_amt=0.40,head_amt=0.15):
    W=W0.copy(); p=basis[bidx]
    r=np.sqrt(p[:,0]**2+p[:,1]**2)
    zf=np.clip((p[:,2]-0.44)/0.16,0,1); zf=zf*zf*(3-2*zf)
    rf=np.clip(1-(r-0.05)/0.13,0,1); rf=rf*rf*(3-2*rf); f=zf*rf; sub=W[bidx].copy()
    donors=[B['Spine2'],B['LeftShoulder'],B['RightShoulder'],B['Spine1']]
    dsum=sub[:,donors].sum(1); take=np.minimum(dsum*0.85,(neck_amt+head_amt)*f)
    frac=np.where(dsum>1e-6,take/np.maximum(dsum,1e-6),0)
    for dcol in donors: sub[:,dcol]*=(1-frac)
    tot=neck_amt+head_amt
    sub[:,B['Neck']]+=take*(neck_amt/tot); sub[:,B['Head']]+=take*(head_amt/tot)
    W[bidx]=sub
    return _finish(W,W0,band2)
def build_head_W():
    # KEVIN_head part carries 32 stray Arm=1.0 verts at the trap ridge
    # (z 0.619-0.625, |y| 0.105-0.11) and 352 Shoulder=1.0 verts up the
    # neck sides: they fly with the arm/shrug as a dashed strip above the
    # shoulder line (owner exact triangles). Transfer Arm/Shoulder weight
    # to Head (top) / Neck (low) by height, then smooth over head edges.
    p=k.parts[1]; W0=p["W"].astype(np.float32); b=p["basis"]
    W=W0.copy()
    bad=[B[x] for x in ["LeftArm","RightArm","LeftShoulder","RightShoulder"]]
    amt=W[:,bad].sum(1); idx=np.where(amt>0)[0]
    zf=np.clip((b[idx,2]-0.50)/0.10,0,1)
    W[idx[:,None],bad]=0
    W[idx,B["Head"]]+=amt[idx]*zf; W[idx,B["Neck"]]+=amt[idx]*(1-zf)
    # smooth affected zone (z<0.66) over head-part edges
    tri=p["lv"][p["tri"]]
    e=np.unique(np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
    zone=b[:,2]<0.66; em=zone[e[:,0]]&zone[e[:,1]]; e=e[em]
    zidx=np.where(zone)[0]; loc=np.full(len(b),-1,np.int32); loc[zidx]=np.arange(len(zidx)); el=loc[e]
    src=np.concatenate([el[:,0],el[:,1]]); dst=np.concatenate([el[:,1],el[:,0]])
    deg=np.bincount(src,minlength=len(zidx)).astype(np.float32)
    cols=[c for c in range(W.shape[1]) if W[zidx,c].max()>0]
    sub=W[zidx][:,cols].copy()
    for it in range(15):
        acc=np.zeros_like(sub)
        for j in range(len(cols)): acc[:,j]=np.bincount(src,weights=sub[dst,j],minlength=len(zidx))
        sub=0.5*sub+0.5*(acc/np.maximum(deg,1)[:,None])
    W[zidx,:]=0; W[np.ix_(zidx,cols)]=sub
    W[W<0.004]=0; ssum=W.sum(1,keepdims=True); badrows=ssum[:,0]<=0; W[badrows]=W0[badrows]
    ssum=W.sum(1,keepdims=True); W=(W/np.maximum(ssum,1e-9)).astype(np.float32)
    W[~zone]=W0[~zone]
    print("head part: reweighted verts",len(idx),"zone",int(zone.sum()))
    return W
def build_W4():
    return smooth_band(arm_cap(authored_neck(smooth_band(arm_cap(W2),30,0.5))),12,0.5)
if __name__=="__main__":
    W4=build_W4()
    assert np.array_equal(W4[~band2],W2[~band2]), "outside band changed"
    print("treatment band verts",len(b2idx),"changed",int((np.abs(W4-W2).max(1)>1e-6).sum()))
    print("weight sums",float(W4.sum(1).min()),float(W4.sum(1).max()))
    np.save(f"{D}/kevin_body_weights_v4_trap.npy",W4)
    Wdir="/home/hatch/workspace/god-molecule-promo-redo/work"
    OUT=f"{D}/static_v4"; os.makedirs(OUT,exist_ok=True)
    mars=Rig(os.path.join(Wdir,"mars_rig.npz")); kev=Rig(os.path.join(Wdir,"kevin_rig.npz"))
    kev.parts[0]["W"]=W4
    HW=build_head_W(); np.save(f"{D}/kevin_head_weights_v4.npy",HW); kev.parts[1]["W"]=HW
    for f in ["tri.bin","lv.bin","cols.bin","meta.txt","skin.json"]:
        shutil.copy(f"/home/hatch/workspace/god-molecule-upgradeB2-dec20/static_v2/{f}",os.path.join(OUT,f))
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
    print("static_v4 done NV",NV,"NB",NB)
