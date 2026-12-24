import numpy as np, json, hashlib
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23"
v6 = np.load(f"{W}/kevin_v6_additions.npz")
v5 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23/kevin_v5_additions.npz")
rep = json.load(open(f"{W}/report_v6.json"))
g = {"solver_radii_mm": rep["solver"]["radii_mm"], "globe_width_mm": rep["solver"]["globe_width_mm"],
     "coverage_v6": {s: rep["solver"]["per_eye"][s]["cover"] for s in "LR"},
     "coverage_v5": {s: rep["solver"]["per_eye_v5"][s]["cover"] for s in "LR"},
     "poke_v6": {s: rep["solver"]["per_eye"][s]["poke"] for s in "LR"},
     "objective_v6": rep["solver"]["objective_v6"], "objective_v5": rep["solver"]["objective_v5_sphere_R11"]}
for s in "LR":
    v = v6[f"eye_{s}_verts"].astype(float); cen = v6[f"eye_{s}_center"].astype(float)
    g[f"{s}_globe_bbox_mm"] = ((v.max(0) - v.min(0)) * 1000).round(2).tolist()
    g[f"{s}_center_mm"] = (cen * 1000).round(2).tolist()
    g[f"{s}_corneal_apex_x_mm"] = float(v6[f"cornea_{s}_verts"][:, 0].max() * 1000)
    loop = v6[f"lid_rim_{s}_loop"].astype(float) * 1000
    g[f"{s}_rim_loop_extent_mm"] = (loop.max(0) - loop.min(0)).round(2).tolist()
keep = [k for k in v5.files if k.startswith(("mouth", "expr_mouth", "part", "gnm_sock",
        "tongue", "uvula", "head_aperture", "head_col"))]
g["mouth_keep_byte_identical"] = all(
    hashlib.sha256(v6[k].tobytes()).hexdigest() == hashlib.sha256(v5[k].tobytes()).hexdigest()
    for k in keep)
g["mouth_keep_arrays_checked"] = len(keep)
g["coverage_gate_pass"] = all(g["coverage_v6"][s] > 0.95 for s in "LR")
g["signed"] = "Fringe"
json.dump(g, open(f"{W}/gates_v6.json", "w"), indent=1)
print(json.dumps(g, indent=1))
