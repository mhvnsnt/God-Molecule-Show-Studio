"""Kevin v6 leg weights: anatomical knee/ankle weight transitions.
Measured defect in v4/v5: UpLeg->Leg weight transition is a hard cliff at
z=-0.125, which is 0.22 above the knee joint (z=-0.344). Lower thigh and
shorts hem (z -0.30..-0.15) are 100% Leg-bone, so bending the knee drags
that whole chunk around the knee pivot: the weird triangle curve at the
pants. Ankle transition likewise cliffs at z=-0.55 vs ankle joint -0.774.
Fix: redistribute UpLeg/Leg share with a smooth band centred on the knee
joint (patella front keeps thigh a little lower, back crease earlier),
Leg/Foot share centred on the ankle joint. Total leg-chain weight per
vertex preserved, all other bones untouched, outside bands byte-identical
to v5, rest pose unchanged, head/shape keys/voice untouched.
static_v4 stays approved, v5 hip candidate gains kept, v6 = v5 + legs."""
import json, os, shutil
import numpy as np
from rig import Rig

D = "/home/hatch/workspace/god-molecule-kevin-knee-dec20"
Wdir = "/home/hatch/workspace/god-molecule-promo-redo/work"
kev = Rig(f"{Wdir}/kevin_rig.npz"); B = kev.bidx
basis = kev.parts[0]["basis"].astype(np.float32)
W5 = np.load("/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20/kevin_body_weights_v5_hip.npy").astype(np.float32)
KNEE_Z, ANKLE_Z = -0.344, -0.774

def ss(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

def build():
    W = W5.copy(); z, x = basis[:, 2], basis[:, 0]
    changed = np.zeros(len(basis), bool)
    for side in ("Left", "Right"):
        up, leg, foot = B[side+"UpLeg"], B[side+"Leg"], B[side+"Foot"]
        # knee band: share of (UpLeg+Leg) going to Leg, centred on joint.
        # front (patella, x>0) transition 3cm lower, back crease 3cm higher
        centre = KNEE_Z + 0.02 - 0.03 * ss((x + 0.02) / 0.10) + 0.03 * ss((-x - 0.02) / 0.10)
        share_leg = ss(((centre + 0.12) - z) / 0.24)
        band = (z > KNEE_Z - 0.22) & (z < KNEE_Z + 0.30)
        total = W5[:, up] + W5[:, leg]
        apply = band & (total > 0.01)
        feather = np.ones_like(z)
        new_leg = total * share_leg
        blended = W5[:, leg] * (1 - feather) + new_leg * feather
        W[apply, leg] = blended[apply]
        W[apply, up] = total[apply] - blended[apply]
        changed |= apply & (np.abs(W[:, leg] - W5[:, leg]) > 1e-4)
        # ankle band: share of (Leg+Foot) going to Foot, centred on joint
        share_foot = ss(((ANKLE_Z + 0.10) - z) / 0.20)
        aband = (z > ANKLE_Z - 0.18) & (z < ANKLE_Z + 0.26)
        atotal = W[:, leg] + W5[:, foot]  # leg already knee-fixed above
        aapply = aband & (atotal > 0.01) & (z < KNEE_Z - 0.22)
        afeather = np.ones_like(z)
        new_foot = atotal * share_foot
        fblend = W5[:, foot] * (1 - afeather) + new_foot * afeather
        W[aapply, foot] = fblend[aapply]
        W[aapply, leg] = atotal[aapply] - fblend[aapply]
        changed |= aapply & (np.abs(W[:, foot] - W5[:, foot]) > 1e-4)
    # midline seam: duplicate verts at y=0 are split L/R, triangles between
    # them stretch into spikes when legs split. Blend crotch/inner-shorts
    # verts to pelvis + both legs, feathered by |y|.
    y = basis[:, 1]
    mid = (np.abs(y) < 0.03) & (z > KNEE_Z - 0.05) & (z < 0.10)
    cols = [B["Hips"], B["LeftUpLeg"], B["LeftLeg"], B["RightUpLeg"], B["RightLeg"]]
    tot = W[:, cols].sum(1)
    apply = mid & (tot > 0.5)
    if apply.any():
        up_share = np.zeros(len(basis)); leg_share = np.zeros(len(basis))
        for side in ("Left", "Right"):
            up_share += W[:, B[side+"UpLeg"]]; leg_share += W[:, B[side+"Leg"]]
        chain = np.maximum(up_share + leg_share, 1e-9)
        target = np.zeros((len(basis), len(cols)), np.float32)
        target[:, 0] = 0.45 * tot
        target[:, 1] = target[:, 3] = 0.275 * tot * up_share / chain
        target[:, 2] = target[:, 4] = 0.275 * tot * leg_share / chain
        f = (1 - ss(np.abs(y) / 0.03)) * apply
        W[:, cols] = W[:, cols] * (1 - f[:, None]) + target * f[:, None]
        changed |= apply & (f > 0.01)
    # seam smoothing: duplicate seam verts (shorts hem rim, inner leg) carry
    # split Hips/UpLeg or L/R weights and spike when legs move. Laplacian
    # smooth leg-chain weights only where neighbour weight disagreement is
    # large, so clean areas keep their authored weights.
    lv, tri = kev.parts[0]["lv"], kev.parts[0]["tri"]; verts = lv[tri]
    e = np.unique(np.sort(np.vstack([verts[:, [0,1]], verts[:, [1,2]], verts[:, [2,0]]]), axis=1), axis=0)
    cols = [B["Hips"], B["LeftUpLeg"], B["LeftLeg"], B["LeftFoot"],
            B["RightUpLeg"], B["RightLeg"], B["RightFoot"]]
    bandv = (z > -0.65) & (z < 0.12) & (np.abs(basis[:, 1]) < 0.26)
    em = bandv[e[:, 0]] & bandv[e[:, 1]]; be = e[em]
    diff = np.abs(W[be[:, 0]][:, cols] - W[be[:, 1]][:, cols]).sum(1)
    seam = np.zeros(len(basis), bool)
    seam[np.unique(be[diff > 0.6])] = True
    # dilate one ring
    ring = np.zeros(len(basis), bool)
    ring[np.unique(be[seam[be[:, 0]] | seam[be[:, 1]]])] = True
    seam |= ring
    sidx = np.where(seam)[0]
    if len(sidx):
        loc = np.full(len(basis), -1, np.int32); loc[sidx] = np.arange(len(sidx))
        sm = seam[be[:, 0]] & seam[be[:, 1]]; se = be[sm]
        el = loc[se]
        src = np.concatenate([el[:, 0], el[:, 1]]); dst = np.concatenate([el[:, 1], el[:, 0]])
        deg = np.maximum(np.bincount(src, minlength=len(sidx)).astype(np.float32), 1)
        sub = W[np.ix_(sidx, cols)].copy()
        for _ in range(25):
            acc = np.zeros_like(sub)
            for j in range(len(cols)):
                acc[:, j] = np.bincount(src, weights=sub[dst, j], minlength=len(sidx))
            sub = 0.6 * sub + 0.4 * (acc / deg[:, None])
        # preserve per-vertex total of smoothed columns
        tot0 = W[np.ix_(sidx, cols)].sum(1, keepdims=True)
        sub = sub * tot0 / np.maximum(sub.sum(1, keepdims=True), 1e-9)
        W[np.ix_(sidx, cols)] = sub
        changed |= seam
    W[W < 0.004] = 0
    s = W.sum(1, keepdims=True); bad = s[:, 0] <= 0; W[bad] = W5[bad]
    s = W.sum(1, keepdims=True); W = (W / np.maximum(s, 1e-9)).astype(np.float32)
    W[~changed] = W5[~changed]
    return W, changed

def skin_idx(Wx, pose, idx):
    pm = kev.pose_matrices(pose)
    sk = np.array([pm[i] @ kev.rest_inv[i] for i in range(len(kev.bones))], np.float32)
    pts, Ws = basis[idx], Wx[idx]; out = np.zeros_like(pts)
    for bi in range(len(kev.bones)):
        sel = Ws[:, bi] > 0
        if sel.any():
            out[sel] += Ws[sel, bi, None] * (pts[sel] @ sk[bi][:3, :3].T + sk[bi][:3, 3])
    return out

def gate(W6, changed):
    out = {"changed_verts": int(changed.sum()),
           "outside_bands_identical_to_v5": bool(np.array_equal(W6[~changed], W5[~changed])),
           "weight_sums": [float(W6.sum(1).min()), float(W6.sum(1).max())]}
    # shorts-hem / lower-thigh verts: must stay with thigh when knee flexes
    hem = np.where((basis[:, 2] > -0.32) & (basis[:, 2] < -0.16) &
                   (np.abs(basis[:, 1]) > 0.03) & (np.abs(basis[:, 1]) < 0.20) &
                   ((W5[:, B["LeftUpLeg"]] + W5[:, B["LeftLeg"]]) > 0.5))[0]
    shin = np.where((basis[:, 2] > -0.62) & (basis[:, 2] < -0.48) &
                    ((W5[:, B["LeftLeg"]] + W5[:, B["LeftFoot"]]) > 0.5))[0]
    for label, pose in (("knee_flex_60deg", {"LeftLeg": (0, 0, np.radians(60))}),
                        ("ankle_plantar_40deg", {"LeftFoot": (np.radians(-40), 0, 0)})):
        idx = hem if "knee" in label else shin
        row = {}
        for nm, Wx in (("v5", W5), ("v6", W6)):
            p = skin_idx(Wx, pose, idx)
            d = np.linalg.norm(p - basis[idx], axis=1) * 1000
            row[nm] = dict(mean_disp_mm=round(float(d.mean()), 1),
                           p95_disp_mm=round(float(np.percentile(d, 95)), 1))
        out[label] = row
    # edge stretch in leg band at 60 deg knee flex + 30 deg hip flex
    lv, tri = kev.parts[0]["lv"], kev.parts[0]["tri"]; verts = lv[tri]
    e = np.unique(np.sort(np.vstack([verts[:, [0, 1]], verts[:, [1, 2]], verts[:, [2, 0]]]), axis=1), axis=0)
    legband = (basis[:, 2] > -0.55) & (basis[:, 2] < -0.05) & (np.abs(basis[:, 1]) < 0.22)
    em = legband[e[:, 0]] & legband[e[:, 1]]; be = e[em]
    e0 = np.linalg.norm(basis[be[:, 0]] - basis[be[:, 1]], axis=1)
    ok = e0 > 0.002; be, e0 = be[ok], e0[ok]
    idx = np.where(legband)[0]
    loc = np.full(len(basis), -1, np.int32); loc[idx] = np.arange(len(idx))
    pose = {"LeftUpLeg": (0, 0, -np.radians(30)), "LeftLeg": (0, 0, np.radians(60)),
            "RightUpLeg": (0, 0, np.radians(15)), "RightLeg": (0, 0, np.radians(10))}
    row = {}
    for nm, Wx in (("v5", W5), ("v6", W6)):
        p = skin_idx(Wx, pose, idx)
        r = np.linalg.norm(p[loc[be[:, 0]]] - p[loc[be[:, 1]]], axis=1) / e0
        row[nm] = dict(stretch_p99=round(float(np.percentile(r, 99)), 3),
                       stretch_p999=round(float(np.percentile(r, 99.9)), 3),
                       frac_gt2=round(float((r > 2).mean()), 5))
    out["leg_band_stretch_hip30_knee60"] = row
    return out

if __name__ == "__main__":
    W6, changed = build()
    g = gate(W6, changed)
    print(json.dumps(g, indent=1))
    np.save(f"{D}/kevin_body_weights_v6_knee.npy", W6)
    json.dump(g, open(f"{D}/gate_weights.json", "w"), indent=1)
    # static_v6: copy v5 statics, rebuild skin.bin with v6 body + v4 head
    mars = Rig(f"{Wdir}/mars_rig.npz"); kev2 = Rig(f"{Wdir}/kevin_rig.npz")
    kev2.parts[0]["W"] = W6
    kev2.parts[1]["W"] = np.load("/home/hatch/workspace/god-molecule-kevin-trap-dec20/kevin_head_weights_v4.npy")
    OUT = f"{D}/static_v6"; os.makedirs(OUT, exist_ok=True)
    for fn in ("tri.bin", "lv.bin", "cols.bin", "meta.txt", "skin.json"):
        shutil.copy(f"/home/hatch/workspace/god-molecule-kevin-walk-hip-dec20/static_v5/{fn}", f"{OUT}/{fn}")
    rigs = [mars, kev2]; NB = sum(len(r.bones) for r in rigs)
    basis_l, vn_l, woff, wbone, wval, parts, keys, kidx, kdelta = [], [], [0], [], [], [], [], [], []
    keyval_names = []; voff = boff = 0
    for ri, r in enumerate(rigs):
        for part in r.parts:
            nv = len(part["basis"]); basis_l.append(part["basis"]); vn_l.append(part["vn"]); Wx = part["W"]
            for vi in range(nv):
                for bi in np.where(Wx[vi] > 0)[0]:
                    wbone.append(boff + int(bi)); wval.append(Wx[vi, bi])
                woff.append(len(wbone))
            pm = part["meta"]; has_w = bool((Wx > 0).any())
            parent = boff + r.bidx[pm["parent_bone"]] if (pm["parent_type"] == "BONE" and pm["parent_bone"] in r.bidx and not has_w) else -1
            parts.append([voff, voff + nv, parent, ri] + list(part["mw"].astype(np.float32).ravel()))
            for kname, (k_i, delta) in part["keys"].items():
                if (ri, kname) not in keyval_names:
                    keyval_names.append((ri, kname))
                keys.append([len(kidx), len(k_i), voff, keyval_names.index((ri, kname))])
                kidx.extend(k_i.tolist()); kdelta.append(delta)
            voff += nv
        boff += len(r.bones)
    rest_inv = np.vstack([r.rest_inv.reshape(len(r.bones), 16) for r in rigs]).astype(np.float32)
    with open(f"{OUT}/skin.bin", "wb") as fh:
        np.array([voff, NB, len(keys), len(parts), len(wbone), len(kidx), len(keyval_names)], np.int32).tofile(fh)
        np.vstack(basis_l).astype(np.float32).tofile(fh); np.vstack(vn_l).astype(np.float32).tofile(fh)
        np.array(woff, np.int32).tofile(fh); np.array(wbone, np.uint8).tofile(fh)
        fh.write(b"\0" * ((4 - len(wbone) % 4) % 4))
        np.array(wval, np.float32).tofile(fh)
        for p in parts:
            np.array(p[:4], np.int32).tofile(fh); np.array(p[4:], np.float32).tofile(fh)
        np.array(keys, np.int32).tofile(fh); np.array(kidx, np.int32).tofile(fh)
        if kdelta:
            np.vstack(kdelta).astype(np.float32).tofile(fh)
        rest_inv.tofile(fh)
    print("static_v6 done NV", voff, "NB", NB)
