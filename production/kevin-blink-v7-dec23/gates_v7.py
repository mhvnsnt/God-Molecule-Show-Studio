import json, hashlib, numpy as np, os
W = "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23"
rep = json.load(open(f"{W}/report_v7.json"))
v6 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23/kevin_v6_additions.npz")
v7 = np.load(f"{W}/kevin_v7_additions.npz")
gates = {}
for s in "LR":
    e = rep["eyes"][s]
    gates[f"{s}_strain_p95_lt_0.25"] = e["v7_delta_metrics"]["edge_strain_p95"] < 0.25
    gates[f"{s}_neighbor_diff_p95_lt_1mm"] = e["v7_delta_metrics"]["neighbor_delta_diff_p95_mm"] < 1.0
    gates[f"{s}_skin_travel_lt_5mm"] = e["v7_delta_metrics"]["max_travel_mm"] < 5.0
    gates[f"{s}_lid_sheet_dense"] = e["v7_lid_sheet_verts_per_lid"] >= 3000
    gates[f"{s}_margin_travel_8_12mm"] = 8 < e["margin_travel_mm"] < 12
gates["keep_arrays_byte_identical"] = all(
    hashlib.sha256(v7[k].tobytes()).hexdigest()[:16] == v
    for k, v in rep["keep_arrays_sha16"].items())
gates["proof_contact_exists"] = os.path.exists(
    "/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23-contact.jpg")
gates["proof_video_exists"] = os.path.exists(
    "/home/hatch/workspace/your_files/god-molecule-kevin-blink-v7-dec23.mp4")
out = {"gates": gates, "pass": all(gates.values()), "signed": "Muse Fringe"}
json.dump(out, open(f"{W}/gates_v7.json", "w"), indent=1)
print(json.dumps(out, indent=1))
