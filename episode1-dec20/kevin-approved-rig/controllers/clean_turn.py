"""Kevin clean turn: whole-body chain + arm self-collision solver.

Owner Dec 20 16:32 CST: arms crushed into body during turn = defect;
legs hidden in a scene can be a purposeful feature, but TEST proof must
show whole body incl. legs. Permanent gate all characters:
 1) shoulder/hip yaw track head yaw (no head-only turn)
 2) arm/hand verts clear torso capsule by >=0mm (target >=5mm) every
    sampled turn angle, solver abduction searched per side
 3) full-body framing: feet and head inside frame in test proof
APPROVED static_v6 Kevin ONLY (owner perfect Dec 20 19:20 CST); talk/blink/voice safeguard exercised. Old rigs superseded/deleted, never use.
"""
import copy, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-promo-redo/work")
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-turn-dec20")
from rig import Rig, Rz
from turn_chain import apply_turn

W = "/home/hatch/workspace/god-molecule-promo-redo/work"
D = "/home/hatch/workspace/god-molecule-kevin-clean-turn-dec20"
CH = "/home/hatch/workspace/god-molecule-charfix-dec20"
STATIC = "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved"
kev = Rig(f"{W}/kevin_rig.npz"); mars = Rig(f"{W}/mars_rig.npz")
poses = json.loads(open(f"{W}/kevin_poses.json").read()[6:])
basis = kev.parts[0]["basis"].astype(np.float32)
W4 = np.load("/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/kevin_body_weights_v6_knee.npy")  # v6 approved weights (name kept for callers).astype(np.float32)
B = kev.bidx
CHAIN2 = {"Hips":0.30,"Spine":0.10,"Spine1":0.10,"Spine2":0.12,"Neck":0.14,"Head":0.24}

def clean_pose(yaw, dL, dR):
    p = {k: list(v) for k, v in poses["relaxed"].items()}
    for bone, frac in CHAIN2.items():
        e = p.get(bone, [0,0,0]); e[1] += frac*yaw; p[bone] = e
    for side, d, sgn in (("Left", dL, 1), ("Right", dR, -1)):
        sh = p.get(side+"Shoulder", [0,0,0]); sh[1] += 0.02*yaw; sh[0] += -0.04; p[side+"Shoulder"] = sh
        a = p[side+"Arm"]; a[0] += d; a[2] += sgn*0.07; p[side+"Arm"] = a
        f = p[side+"ForeArm"]; f[0] += d*0.55; f[2] += sgn*0.05; p[side+"ForeArm"] = f
    return {k: tuple(v) for k, v in p.items()}

def old_pose(yaw):
    down = {k: tuple(v) for k, v in poses["down"].items()}
    return apply_turn(down, yaw)

# --- self-collision gate: arm verts vs torso capsule chain ---
dom = W4.argmax(1)
arm_idx = {}
for side in ("Left", "Right"):
    ab = [B[side+s] for s in ("Arm","ForeArm","Hand")] + [B[b] for b in kev.bones if b.startswith(side+"Hand") and b != side+"Hand"]
    arm_idx[side] = np.where(np.isin(dom, ab) & (W4[:,ab].sum(1) > 0.7) & (np.abs(basis[:,1]) >= 0.24) & (basis[:,2] < 0.48))[0][::2]
def skin_idx(pose, idx):
    pm = kev.pose_matrices(pose)
    sk = np.array([pm[i] @ kev.rest_inv[i] for i in range(len(kev.bones))], np.float32)
    pts, Wx = basis[idx], W4[idx]; out = np.zeros_like(pts)
    for bi in range(len(kev.bones)):
        sel = Wx[:,bi] > 0
        if sel.any(): out[sel] += Wx[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T + sk[bi][:3,3])
    return out, pm
# torso capsule: spine chain points, radius by height (shirt surface approx)
TORSO = [("Hips",0.175),("Spine",0.185),("Spine1",0.195),("Spine2",0.205),("Neck",0.10)]
def clearance(pose, side):
    # Elliptical torso (depth rx, width ry) in Spine1 local frame, so the
    # ellipse turns with the torso; circular capsule overstates the sides.
    pos, pm = skin_idx(pose, arm_idx[side])
    inv = np.linalg.inv(pm[B["Spine1"]] @ kev.rest_inv[B["Spine1"]])
    loc = pos @ inv[:3,:3].T + inv[:3,3]
    # taper: hips narrower, chest widest, neck narrow (z in rest coords)
    z = loc[:,2]
    ry = np.interp(z, [-0.05,0.10,0.30,0.48,0.60], [0.165,0.185,0.205,0.20,0.09])
    rx = ry * 0.76
    norm = np.sqrt((loc[:,0]/rx)**2 + (loc[:,1]/ry)**2)
    clear = (norm - 1.0) * rx
    clear = np.where((z > -0.05) & (z < 0.58), clear, 9.9)
    return clear  # >0 clear, <0 penetration (m)

def solve(yaw):
    ds = []
    for si, side in enumerate(("Left","Right")):
        found = 0.40
        for d in np.arange(0, 0.401, 0.025):
            trial = clean_pose(yaw, d if si==0 else ds[0], d if si==1 else 0.15)
            if clearance(trial, side).min() >= 0.005:
                found = float(d); break
        ds.append(found)
    return ds

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "gate":
    res = {"angles": {}, "standard": "shoulder>=50% turn, hip>5deg@0.9, arm clearance>=0mm all angles, full-body test framing"}
    for yaw in (-0.9,-0.6,-0.3,0,0.3,0.6,0.9):
        ds = solve(yaw)
        row = {"solver_delta_rad": [round(x,3) for x in ds]}
        for label, pose in (("before_old", old_pose(yaw)), ("after_clean", clean_pose(yaw, *ds))):
            row[label] = {s: {"min_clear_mm": round(float(clearance(pose,s).min())*1000,1),
                              "verts_pen": int((clearance(pose,s)<0).sum())} for s in ("Left","Right")}
        res["angles"][str(yaw)] = row
        print(yaw, row, flush=True)
    json.dump(res, open(f"{D}/gate.json","w"), indent=1)
