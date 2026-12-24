"""Kevin canonical gates (no render). Muse Fringe."""
import numpy as np, json, os
W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
d = np.load(f"{W}/KEVIN_CANONICAL.npz")
man = json.loads(str(d["manifest_json"]))
parts = {p["name"]: p for p in man["parts"]}
names = [p["name"] for p in man["parts"]]
gates = {}
def gate(n, ok, detail=""):
    gates[n] = {"pass": bool(ok), "detail": str(detail)}
    print(("PASS" if ok else "FAIL"), n, detail, flush=True)
gate("no_lid_cap_broken", not any("CAP" in n for n in names))
gate("no_old_sock_gnm_sock", "KEVIN_MOUTH_SOCK" not in names
     and "KEVIN_GNM_MOUTH_SOCK" in names)
gate("blink_v7_lid_sheets_3977", all(
    parts[f"KEVIN_LID_{k}_{s}"]["verts"] == 3977
    for k in ["UPPER", "LOWER"] for s in "LR"))
head = parts["KEVIN_head"]
gate("talk_keys", all(k in head["morphs"] for k in
     ["AA", "OH", "EE", "MM", "FV", "smile", "blink_L", "blink_R"]))
gate("expr_keys", all(k in head["morphs"] for k in
     ["brow_raise_L", "squint_R", "cheek_raise", "nostril_flare",
      "jawline_tense", "mouth_seal", "brow_lower", "nose_wrinkle"]))
gate("bones_53_jaw", len(man["bones"]) == 53 and "Jaw" in man["bones"])
bw = d["part0_weights"]
knee = np.load(os.path.expanduser(
    "~/workspace/god-molecule-kevin-approved-rig-dec20/"
    "kevin_body_weights_v6_knee.npy"))
gate("body_weights_v6_knee_exact", np.array_equal(bw, knee))
gate("weights_sum", abs(bw.sum(1) - 1).max() < 0.01,
     float(abs(bw.sum(1) - 1).max()))
gate("interior_9_parts", sum(1 for n in names
     if n.startswith("KEVIN_INTERIOR")) == 9)
gate("eyes_stack", all(f"KEVIN_{t}_{s}" in names for t in
     ["EYE", "CORNEA", "TEARLINE", "SOCKET", "LID_RIM"] for s in "LR"))
gate("teeth_gums_tongue_palate_uvula_pharynx", all(n in names for n in
     ["KEVIN_TEETH_UPPER", "KEVIN_TEETH_LOWER", "KEVIN_GUMS_UPPER",
      "KEVIN_GUMS_LOWER", "KEVIN_TONGUE", "KEVIN_SOFT_PALATE",
      "KEVIN_UVULA", "KEVIN_PHARYNX"]))
for s in "LR":
    i = parts[f"KEVIN_LID_UPPER_{s}"]["index"]
    tr = np.linalg.norm(d[f"part{i}_morph_blink_{s}"], axis=1).max()
    gate(f"lid_travel_{s}", tr > 0.005, f"{tr*1000:.1f}mm")
hi = head["index"]
tr = np.linalg.norm(d[f"part{hi}_morph_blink_L"], axis=1).max()
gate("blink_skin_travel_v7_small", tr < 0.006, f"{tr*1000:.1f}mm")
aa = np.linalg.norm(d[f"part{hi}_morph_AA"], axis=1).max()
gate("talk_AA_travel", aa > 0.001, f"{aa*1000:.1f}mm")
gate("parts_count", len(names) == 34, len(names))
json.dump(gates, open(f"{W}/gates_canonical.json", "w"), indent=1)
print("gates", sum(g["pass"] for g in gates.values()), "/", len(gates))
assert all(g["pass"] for g in gates.values())
