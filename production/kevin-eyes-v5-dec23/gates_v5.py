import numpy as np, json, hashlib
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23"
v5 = np.load(f"{W}/kevin_v5_additions.npz")
v4 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/kevin_v4_additions.npz")
rep = json.load(open(f"{W}/report_v5.json"))
g = {}
for s in "LR":
    v = v5[f"eye_{s}_verts"].astype(float); cen = v5[f"eye_{s}_center"].astype(float)
    r = np.linalg.norm(v - cen, axis=1)
    g[f"{s}_globe_bbox_mm"] = ((v.max(0) - v.min(0)) * 1000).round(2).tolist()
    g[f"{s}_radius_max_mm"] = float(r.max() * 1000)
    g[f"{s}_center_mm"] = (cen * 1000).round(2).tolist()
    cv = v5[f"cornea_{s}_verts"].astype(float)
    g[f"{s}_corneal_apex_x_mm"] = float(cv[:, 0].max() * 1000)
    g[f"{s}_scleral_apex_x_mm"] = float(v[:, 0].max() * 1000)
g["scale_vs_v4"] = 11.0 / 10.0
keep = [k for k in v4.files if k.startswith(("mouth", "expr_mouth", "part", "gnm_sock",
        "tongue", "uvula", "head_aperture", "head_col"))]
g["mouth_keep_byte_identical"] = all(
    hashlib.sha256(v5[k].tobytes()).hexdigest() == hashlib.sha256(v4[k].tobytes()).hexdigest()
    for k in keep)
g["mouth_keep_arrays_checked"] = len(keep)
g["aperture_fill_edge_behind_lid_mm"] = rep["eye_L"]["aperture_fill_edge_x_behind_lid_plane_mm"]
json.dump(g, open(f"{W}/gates_v5.json", "w"), indent=1)
print(json.dumps(g, indent=1))
