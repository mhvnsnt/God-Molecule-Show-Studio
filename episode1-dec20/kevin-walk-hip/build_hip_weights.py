"""Kevin walk hip/buttock shelf fix (owner Dec 20 18:58 CST).
Root cause: buttock/pelvis flesh ABOVE the hip joint (z up to 0.213, joint
z=0.056) is weighted ~100% to UpLeg. When the thigh flexes forward in the
walk cycle, above-pivot verts rotate BACKWARD, so the leg top slides back
like a shelf instead of connecting flush at pelvis/hip. Anatomical fix:
above-joint buttock mass belongs to Hips (pelvis), thigh below the joint
rotates under it. Transfer UpLeg->Hips with height+backness falloff, then
Laplacian smooth in the pelvis band. Rest unchanged, outside band
byte-identical to static_v4 weights. Talk/blink/voice/head untouched."""
import sys, os, shutil, json
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20/src")
from rig import Rig
D = "/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20"
Wdir = "/home/hatch/workspace/god-molecule-promo-redo/work"
kev = Rig(f"{Wdir}/kevin_rig.npz"); B = kev.bidx
basis = kev.parts[0]["basis"].astype(np.float32)
W4 = np.load("/home/hatch/workspace/god-molecule-kevin-trap-dec20/kevin_body_weights_v4_trap.npy").astype(np.float32)
JOINT_Z = 0.056

def smoothstep(u):
    u = np.clip(u, 0, 1); return u*u*(3-2*u)

def build():
    W = W4.copy(); p = basis
    # treatment band: pelvis/hip region with any Hips/UpLeg weight
    band = (p[:,2] > -0.20) & (p[:,2] < 0.26) & (np.abs(p[:,1]) < 0.26) & \
           ((W4[:,B["Hips"]] + W4[:,B["LeftUpLeg"]] + W4[:,B["RightUpLeg"]]) > 0.01)
    h = smoothstep((p[:,2] + 0.07) / 0.24)          # 0 below crease, 1 at z>=0.13
    back = smoothstep((-p[:,0] + 0.03) / 0.13)      # buttock (-x) strongest
    lat = 1 - 0.45*smoothstep((np.abs(p[:,1]) - 0.13) / 0.08)  # trochanter keeps some leg
    f = np.clip(h * (0.30 + 0.70*back) * lat, 0, 0.96)
    for side in ("Left", "Right"):
        bi = B[side+"UpLeg"]
        move = W[:,bi] * f * band
        W[:,bi] -= move; W[:,B["Hips"]] += move
    # Laplacian smooth inside band over body edges
    lv, tri = kev.parts[0]["lv"], kev.parts[0]["tri"]
    verts = lv[tri]
    e = np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
    em = band[e[:,0]] & band[e[:,1]]; be = e[em]
    bidx = np.where(band)[0]
    loc = np.full(len(basis), -1, np.int32); loc[bidx] = np.arange(len(bidx))
    el = loc[be]
    src = np.concatenate([el[:,0],el[:,1]]); dst = np.concatenate([el[:,1],el[:,0]])
    deg = np.bincount(src, minlength=len(bidx)).astype(np.float32)
    cols = [c for c in range(W.shape[1]) if W[bidx,c].max() > 0]
    sub = W[bidx][:,cols].copy()
    for _ in range(40):
        acc = np.zeros_like(sub)
        for j in range(len(cols)):
            acc[:,j] = np.bincount(src, weights=sub[dst,j], minlength=len(bidx))
        sub = 0.65*sub + 0.35*(acc/np.maximum(deg,1)[:,None])
    W[bidx,:] = 0; W[np.ix_(bidx,cols)] = sub
    # re-apply a soft cap so smoothing cannot reattach buttock to leg
    for side in ("Left","Right"):
        bi = B[side+"UpLeg"]
        cap = 1 - f*0.92
        excess = np.maximum(0, W[:,bi] - cap) * band
        W[:,bi] -= excess; W[:,B["Hips"]] += excess
    W[W < 0.004] = 0
    s = W.sum(1, keepdims=True); bad = s[:,0] <= 0; W[bad] = W4[bad]
    s = W.sum(1, keepdims=True); W = (W/np.maximum(s,1e-9)).astype(np.float32)
    W[~band] = W4[~band]
    return W, band, be

def skin_idx(Wx, pose, idx):
    pm = kev.pose_matrices(pose)
    sk = np.array([pm[i] @ kev.rest_inv[i] for i in range(len(kev.bones))], np.float32)
    pts, Ws = basis[idx], Wx[idx]; out = np.zeros_like(pts)
    for bi in range(len(kev.bones)):
        sel = Ws[:,bi] > 0
        if sel.any(): out[sel] += Ws[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T + sk[bi][:3,3])
    return out

def gate(W5, band, be):
    poses = json.loads(open(f"{Wdir}/kevin_poses.json").read()[6:])
    base = {k: tuple(v) for k,v in poses["relaxed"].items()}
    # buttock shelf verts: above joint, back side, leg-dominant in v4
    butt = np.where((basis[:,2] > 0.10) & (basis[:,0] < -0.07) &
                    ((W4[:,B["LeftUpLeg"]] + W4[:,B["RightUpLeg"]]) > 0.5))[0]
    # thigh verts below joint (must still swing with leg)
    thigh = np.where((basis[:,2] < -0.10) & (basis[:,2] > -0.30) &
                     ((W4[:,B["LeftUpLeg"]] + W4[:,B["RightUpLeg"]]) > 0.5))[0]
    e0 = np.linalg.norm(basis[be[:,0]]-basis[be[:,1]],axis=1); ok = e0 > 1e-6
    be2, e0 = be[ok], e0[ok]
    out = {}
    for label, ang in (("flex_+0.55", 0.55), ("extend_-0.55", -0.55)):
        pose = dict(base)
        for side, sgn in (("Left",1),("Right",-1)):
            e = list(pose.get(side+"UpLeg",(0,0,0))); e[2] += sgn*ang; pose[side+"UpLeg"] = tuple(e)
        row = {}
        for nm, Wx in (("v4",W4),("v5",W5)):
            pb = skin_idx(Wx, pose, butt); pt = skin_idx(Wx, pose, thigh)
            bandpos = skin_idx(Wx, pose, np.where(band)[0])
            loc = np.full(len(basis),-1,np.int32); loc[np.where(band)[0]] = np.arange(band.sum())
            r = np.linalg.norm(bandpos[loc[be2[:,0]]]-bandpos[loc[be2[:,1]]],axis=1)/e0
            row[nm] = dict(
                buttock_dx_mm=round(float((pb[:,0]-basis[butt,0]).mean())*1000,1),
                buttock_dx_min_mm=round(float((pb[:,0]-basis[butt,0]).min())*1000,1),
                thigh_dx_mm=round(float((pt[:,0]-basis[thigh,0]).mean())*1000,1),
                stretch_p99=round(float(np.percentile(r,99)),3),
                stretch_p999=round(float(np.percentile(r,99.9)),3),
                frac_gt2=round(float((r>2).mean()),5))
        out[label] = row
    out["buttock_verts"] = int(len(butt)); out["thigh_verts"] = int(len(thigh))
    out["band_verts"] = int(band.sum())
    out["changed_verts"] = int((np.abs(W5-W4).max(1) > 1e-6).sum())
    out["outside_band_identical"] = bool(np.array_equal(W5[~band], W4[~band]))
    out["weight_sums"] = [float(W5.sum(1).min()), float(W5.sum(1).max())]
    return out

if __name__ == "__main__":
    W5, band, be = build()
    g = gate(W5, band, be)
    print(json.dumps(g, indent=1))
    np.save(f"{D}/kevin_body_weights_v5_hip.npy", W5)
    json.dump(g, open(f"{D}/gate.json","w"), indent=1)
    # static_v5: copy v4 statics, rebuild skin.bin with v5 body + v4 head
    mars = Rig(f"{Wdir}/mars_rig.npz"); kev2 = Rig(f"{Wdir}/kevin_rig.npz")
    kev2.parts[0]["W"] = W5
    kev2.parts[1]["W"] = np.load("/home/hatch/workspace/god-molecule-kevin-trap-dec20/kevin_head_weights_v4.npy")
    OUT = f"{D}/static_v5"; os.makedirs(OUT, exist_ok=True)
    for fn in ("tri.bin","lv.bin","cols.bin","meta.txt","skin.json"):
        shutil.copy(f"/home/hatch/workspace/god-molecule-kevin-trap-dec20/static_v4/{fn}", f"{OUT}/{fn}")
    rigs = [mars, kev2]; NB = sum(len(r.bones) for r in rigs)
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
    with open(f"{OUT}/skin.bin","wb") as fh:
        np.array([NV,NB,len(keys),len(parts),len(wbone),len(kidx),len(keyval_names)],np.int32).tofile(fh)
        np.vstack(basis_l).astype(np.float32).tofile(fh); np.vstack(vn_l).astype(np.float32).tofile(fh)
        np.array(woff,np.int32).tofile(fh); np.array(wbone,np.uint8).tofile(fh)
        fh.write(b"\0"*((4-len(wbone)%4)%4))
        np.array(wval,np.float32).tofile(fh)
        for p in parts:
            np.array(p[:4],np.int32).tofile(fh); np.array(p[4:],np.float32).tofile(fh)
        np.array(keys,np.int32).tofile(fh); np.array(kidx,np.int32).tofile(fh)
        if kdelta: np.vstack(kdelta).astype(np.float32).tofile(fh)
        rest_inv.tofile(fh)
    print("static_v5 done NV",NV,"NB",NB)

def gate2(W5):
    poses = json.loads(open(f"{Wdir}/kevin_poses.json").read()[6:])
    base = {k: tuple(v) for k,v in poses["relaxed"].items()}
    lv, tri = kev.parts[0]["lv"], kev.parts[0]["tri"]; verts = lv[tri]
    e = np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
    pelv = (basis[:,2]>-0.20)&(basis[:,2]<0.26)&(np.abs(basis[:,1])<0.26)&((W4[:,[0,45,49]].sum(1))>0.5)
    em = pelv[e[:,0]]&pelv[e[:,1]]; be=e[em]
    e0=np.linalg.norm(basis[be[:,0]]-basis[be[:,1]],axis=1); ok=e0>0.002; be,e0=be[ok],e0[ok]
    pidx=np.where(pelv)[0]; loc=np.full(len(basis),-1,np.int32); loc[pidx]=np.arange(len(pidx))
    out={}
    for side,sgn in (("Left",1),("Right",-1)):
        butt=np.where((basis[:,2]>0.10)&(basis[:,0]<-0.07)&(W4[:,B[side+"UpLeg"]]>0.5))[0]
        thigh=np.where((basis[:,2]<-0.10)&(basis[:,2]>-0.30)&(W4[:,B[side+"UpLeg"]]>0.5))[0]
        for label,ang in (("flex",0.55),("extend",-0.55)):
            pose=dict(base); ee=list(pose.get(side+"UpLeg",(0,0,0))); ee[2]+=sgn*ang; pose[side+"UpLeg"]=tuple(ee)
            row={}
            for nm,Wx in (("v4",W4),("v5",W5)):
                pb=skin_idx(Wx,pose,butt); pt=skin_idx(Wx,pose,thigh); pp=skin_idx(Wx,pose,pidx)
                r=np.linalg.norm(pp[loc[be[:,0]]]-pp[loc[be[:,1]]],axis=1)/e0
                row[nm]=dict(buttock_dx_mm=round(float((pb[:,0]-basis[butt,0]).mean())*1000,1),
                    buttock_back_mm=round(float(np.percentile(pb[:,0]-basis[butt,0],5))*1000,1),
                    thigh_dx_mm=round(float((pt[:,0]-basis[thigh,0]).mean())*1000,1),
                    stretch_p99=round(float(np.percentile(r,99)),3),stretch_p999=round(float(np.percentile(r,99.9)),3),
                    frac_gt2=round(float((r>2).mean()),5))
            out[f"{side}_{label}"]=row
    return out
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="gate2":
    W5=np.load(f"{D}/kevin_body_weights_v5_hip.npy")
    print(json.dumps(gate2(W5),indent=1))
