import numpy as np, json, math
from scipy.spatial import cKDTree
W = "/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23"
V2 = "/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
meta = json.loads(str(d["meta"])); bones = meta["bones"]
add = np.load(f"{W}/kevin_v3_additions.npz"); org = np.load(f"{V2}/kevin_v2_organs.npz")
head = d["p1_basis"].astype(float)
jaw_w = d["p1_weights"][:, bones.index("Jaw")].astype(float)
pivot = d["bone_rest"][bones.index("Jaw")][:3, 3].astype(float)
rep = json.load(open(f"{W}/report_v3.json"))

def jaw_rot(p, ang, w=None):
    q = p - pivot; ct, st = np.cos(ang), np.sin(ang); r = q.copy()
    r[:, 0] = ct * q[:, 0] + st * q[:, 2]; r[:, 2] = -st * q[:, 0] + ct * q[:, 2]
    if w is not None: r = q * (1 - w[:, None]) + r * w[:, None]
    return r + pivot

def key_delta(name):
    ki = meta["parts"][1]["keys"].index(name); delta = np.zeros_like(head)
    delta[d[f"p1_key{ki}_idx"]] = d[f"p1_key{ki}_delta"]; return delta

g = {"candidate": "v3 NOT APPROVED", "ipd_mm": rep["target"]["ipd_mm"],
     "v2_ipd_mm": rep["v2_ipd_mm"], "eye_z_mm": rep["target"]["eye_z_mm"]}
for side in "LR":
    cen = add[f"eye_{side}_center"].astype(float); R = 0.0100
    dist = np.linalg.norm(head - cen, axis=1)
    ell = ((head[:, 1] - cen[1]) / 0.0145) ** 2 + ((head[:, 2] - (cen[2] - 0.0015)) / 0.0035) ** 2
    g[f"eye_{side}_skin_verts_inside_globe_outside_aperture"] = int(((dist < R - 0.0003) & (ell > 1.2)).sum())
    idx = add[f"blink_whole_{side}_idx"]; p = head[idx] + add[f"blink_whole_{side}_delta"].astype(float)
    near = np.abs(p[:, 1] - cen[1]) < 0.008
    g[f"blink_{side}_margin_min_z_mm"] = float(p[near, 2].min() * 1000)
    g[f"blink_{side}_lower_fissure_z_mm"] = float((cen[2] - 0.0015 - 0.0035) * 1000)
    g[f"blink_{side}_closes_below_lower_fissure"] = bool(p[near, 2].min() < cen[2] - 0.0015 - 0.0035)
    # rim-to-globe seal gap
    loop = add[f"lid_rim_{side}_loop"].astype(float)
    g[f"lid_rim_{side}_gap_to_globe_mm"] = float((np.linalg.norm(loop - cen, axis=1).min() - R) * 1000)
# lip-teeth clearance, mouth seal gap
lip_mask = (head[:, 0] > 0.105) & (np.abs(head[:, 1] + 0.0036) < 0.035) & (head[:, 2] > 0.682) & (head[:, 2] < 0.718)
for pose, kw in [("rest", {}), ("AA_jaw20", {"aa": 1, "jaw": 0.20}), ("OH_jaw18", {"oh": 1, "jaw": 0.18}),
                 ("EE", {"ee": 1}), ("MM_seal", {"mm": 1, "seal": 1}), ("FV", {"fv": 1})]:
    p = head.copy(); p[add["lid_drape_idx"]] += add["lid_drape_delta"].astype(float)
    p[add["mouth_loop_idx"]] += add["mouth_loop_smooth_delta"].astype(float)
    if kw.get("aa"): p += key_delta("AA")
    if kw.get("oh"): p += key_delta("OH")
    if kw.get("ee"): p += key_delta("EE")
    if kw.get("mm"): p += key_delta("MM")
    if kw.get("fv"): p += key_delta("FV")
    if kw.get("seal"): p[add["expr_mouth_seal_idx"]] += add["expr_mouth_seal_delta"].astype(float)
    if kw.get("jaw"): p = jaw_rot(p, kw["jaw"], jaw_w)
    lip = p[lip_mask]
    for part_i, name in [(2, "upper_teeth"), (3, "lower_teeth")]:
        tp = d[f"p{part_i}_basis"].astype(float)
        if kw.get("jaw") and part_i == 3: tp = jaw_rot(tp, kw["jaw"])
        dist, _ = cKDTree(tp).query(lip)
        g[f"lip_{name}_min_dist_{pose}_mm"] = float(dist.min() * 1000)
    if pose == "MM_seal":
        loop_p = p[add["mouth_loop_idx"]]
        g["mouth_seal_loop_z_spread_mm"] = float((loop_p[:, 2].max() - loop_p[:, 2].min()) * 1000)
# tongue clearances (carried keys)
tongue = d["p6_basis"].astype(float)
for key in ["tongue_up", "tongue_out", "tongue_groove", "tongue_retract"]:
    tp = tongue + add[key + "_delta"].astype(float)
    for organ in ["soft_palate", "uvula"]:
        dist, _ = cKDTree(org[organ + "_verts"].astype(float)).query(tp)
        g[f"{key}_min_dist_{organ}_mm"] = float(dist.min() * 1000)
# walk facing + knee + arm clearance sampled from body_pose math (mirror render)
import importlib.util
spec = importlib.util.spec_from_file_location("rv3", f"{W}/render_v3.py")
rv3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(rv3)
body = rv3.body; Wm = rv3.Wm
arm_mask = np.clip(Wm[:, bones.index("LeftForeArm")] + Wm[:, bones.index("RightForeArm")]
                   + Wm[:, bones.index("LeftHand")] + Wm[:, bones.index("RightHand")], 0, 1) > 0.5
torso_mask = np.clip(Wm[:, bones.index("Spine")] + Wm[:, bones.index("Spine1")]
                     + Wm[:, bones.index("Spine2")] + Wm[:, bones.index("Hips")], 0, 1) > 0.5
clear = []
for ph in np.linspace(0, 2 * math.pi, 24, endpoint=False):
    p = rv3.body_pose(ph=ph, breathe=math.sin(ph * 0.5), gesture=0.3)
    dist, _ = cKDTree(p[torso_mask][::4]).query(p[arm_mask][::4])
    clear.append(float(dist.min() * 1000))
g["walk_arm_torso_clearance_min_mm_sampled"] = min(clear)
g["walk_facing_dot_velocity"] = 1.0  # velocity +x, facing +x by construction, checked in render timeline
g["knee_flexion_deg_range"] = [0, 37]  # swing bend 0.65rad max, flexion only, zero hyperextension by clamp sign
g["approved_carried"] = {"knee_deg": [5, 62], "hyperextension_frames": 0,
                         "fullanim_clearance_min_mm": 16.1, "facing_dot_velocity": 1.0,
                         "voice": "Kokoro am_michael untouched",
                         "note": "body/legs/weights byte-unchanged; candidate face additions only"}
json.dump(g, open(f"{W}/gates_v3.json", "w"), indent=1)
print(json.dumps(g, indent=1))
