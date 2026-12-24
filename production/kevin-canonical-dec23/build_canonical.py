"""Kevin CANONICAL bake Dec23 2026. Muse Fringe.

Owner verdict Dec23 22:34 CST on blink v7: "Alright perfect bake that
into his model and only don't regress back into none of his broken
models all his models have to be able to blink and talk now and have
all that stuff rigged that we've made so far. And then get it all
pushed and merged into main"

This builds ONE canonical Kevin model file (KEVIN_CANONICAL.npz)
containing everything approved/built so far, with broken predecessors
EXCLUDED by construction:
- body: approved static_v6 lineage, v6 knee-anatomical weights
  (kevin_body_weights_v6_knee.npy, hash-gated), 53 bones
- head: aperture cut baked into faces (488 tris removed), lid drape +
  mouth-loop smooth baked into basis, painted-eye color override baked
- blink: v7 APPROVED (parametric lid sheets always present + C2
  graph-smoothed skin delta). Old lid caps (225v pop-in) EXCLUDED.
  Old rig blink keys EXCLUDED (replaced by v7 blink_whole delta).
- eyes: v6 solver globes (coverage 96/97.3%), cornea, tearline,
  socket, lid rim (blink morph computed smooth angle-weighted)
- talk: AA/OH/EE/MM/FV/smile keys, jaw bone, teeth upper/lower,
  gums, tongue + tongue morphs, GNM mouth sock (old p7 sock
  EXCLUDED), soft palate, uvula + sway morphs, pharynx
- expressions: brow raise/furrow, squint, nose wrinkle, mouth seal,
  whole-face cheek raise / nostril flare / jawline tense / brow
- interior: BodyParts3D cerebrum/cerebellum/brainstem/deep organs/
  ventricles/cranial nerves/skull/arteries/jugular (hidden group)
- voice: Kokoro am_michael 0.95 locked (repo voice/voices.json),
  referenced in manifest, weights not duplicated
Episode 1 posted cut untouched. Double Mars occasional canon stands.
"""
import numpy as np, json, hashlib, os

W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
d = np.load(os.path.expanduser(
    "~/workspace/god-molecule-promo-redo/work/kevin_rig.npz"),
    allow_pickle=True)
meta = json.loads(str(d["meta"])); bones = meta["bones"]
add = np.load(os.path.expanduser(
    "~/workspace/god-molecule-kevin-blink-v7-dec23/kevin_v7_additions.npz"))
org = np.load(os.path.expanduser(
    "~/workspace/god-molecule-kevin-eyes-mouth-dec23/kevin_v2_organs.npz"))
interior = np.load(os.path.expanduser(
    "~/workspace/god-molecule-brain-organs-dec23/rig/kevin_head_interior.npz"))
knee_w = np.load(os.path.expanduser(
    "~/workspace/god-molecule-kevin-approved-rig-dec20/"
    "kevin_body_weights_v6_knee.npy"))

out = {}
parts = []   # manifest entries
def sha(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def add_part(name, verts, faces, cols, bone, morphs=None, hidden=False,
             weights=None, alpha=None):
    i = len(parts)
    out[f"part{i}_verts"] = np.asarray(verts, np.float32)
    out[f"part{i}_faces"] = np.asarray(faces, np.int32)
    out[f"part{i}_cols"] = np.asarray(cols, np.float32)
    if weights is not None:
        out[f"part{i}_weights"] = np.asarray(weights, np.float32)
    morph_names = []
    for mname, delta in (morphs or {}).items():
        out[f"part{i}_morph_{mname}"] = np.asarray(delta, np.float32)
        morph_names.append(mname)
    parts.append({"index": i, "name": name, "bone": bone,
                  "verts": int(len(verts)), "faces": int(len(faces)),
                  "morphs": morph_names, "hidden": hidden,
                  "alpha": alpha,
                  "has_weights": weights is not None})
    return i

def loop_to_vertex_cols(lv, cols, n):
    vc = np.zeros((n, 3)); cnt = np.zeros(n)
    np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1)
    return vc / np.maximum(cnt, 1)[:, None]

def sparse_delta(n, idx, delta):
    full = np.zeros((n, 3), np.float32)
    full[idx] = delta
    return full

# ---- body: approved v6 knee weights baked ----
body = d["p0_basis"].astype(float)
blv = d["p0_lv"]; bfaces = blv[d["p0_tri"]]
bcols = loop_to_vertex_cols(blv, d["p0_cols"].astype(float), len(body))
assert knee_w.shape == (len(body), 53)
add_part("KEVIN_body", body, bfaces, bcols, None, weights=knee_w)

# ---- head: aperture cut + drape + mouth loop + color override baked ----
head = d["p1_basis"].astype(float).copy()
head[add["lid_drape_idx"]] += add["lid_drape_delta"].astype(float)
head[add["mouth_loop_idx"]] += add["mouth_loop_smooth_delta"].astype(float)
lv = d["p1_lv"]; tri = d["p1_tri"]; V = lv[tri]
cut = set(add["head_aperture_cut_tris"].tolist())
head_faces = np.array([V[i] for i in range(len(tri)) if i not in cut])
hcols = loop_to_vertex_cols(lv, d["p1_cols"].astype(float), len(head))
hcols[add["head_col_override_idx"]] = \
    add["head_col_override_cols"].astype(float)
head_morphs = {}
# v7 approved blink skin delta replaces old rig blink keys
for s in "LR":
    head_morphs[f"blink_{s}"] = sparse_delta(
        len(head), add[f"blink_whole_{s}_idx"],
        add[f"blink_whole_{s}_delta"])
# talk keys from approved rig (AA OH EE MM FV smile; old blink excluded)
for ki, kname in enumerate(meta["parts"][1]["keys"]):
    if kname.startswith("blink"):
        continue
    head_morphs[kname] = sparse_delta(
        len(head), d[f"p1_key{ki}_idx"], d[f"p1_key{ki}_delta"])
# expression + whole-face keys
for key in add.files:
    if key.startswith("expr_") and key.endswith("_idx"):
        name = key[5:-4]
        head_morphs[name] = sparse_delta(
            len(head), add[key], add[f"expr_{name}_delta"])
    if key.startswith("wf_") and key.endswith("_idx"):
        name = key[3:-4]
        head_morphs[name] = sparse_delta(
            len(head), add[key], add[f"wf_{name}_delta"])
add_part("KEVIN_head", head, head_faces, hcols, None,
         morphs=head_morphs, weights=d["p1_weights"].astype(np.float32))

# ---- teeth / gums / tongue (smooth cols baked) ----
for i, bone in [(2, "Head"), (3, "Jaw"), (4, "Head"), (5, "Jaw"),
                (6, "Jaw")]:
    p = d[f"p{i}_basis"].astype(float)
    faces = d[f"p{i}_lv"][d[f"p{i}_tri"]]
    if f"part{i}_cols_smooth" in add.files:
        cols = add[f"part{i}_cols_smooth"].astype(float)
    else:
        cols = loop_to_vertex_cols(d[f"p{i}_lv"],
                                   d[f"p{i}_cols"].astype(float), len(p))
    morphs = {}
    if meta["parts"][i]["name"] == "KEVIN_TONGUE":
        for tk in ["tongue_up", "tongue_out", "tongue_groove",
                   "tongue_retract"]:
            morphs[tk] = add[f"{tk}_delta"].astype(np.float32)
    add_part(meta["parts"][i]["name"], p, faces, cols, bone,
             morphs=morphs)

# ---- GNM mouth sock (old p7 sock excluded) ----
add_part("KEVIN_GNM_MOUTH_SOCK", add["gnm_sock_verts"],
         add["gnm_sock_faces"], add["gnm_sock_cols"], "Jaw")

# ---- palate / uvula / pharynx ----
add_part("KEVIN_SOFT_PALATE", org["soft_palate_verts"],
         org["soft_palate_faces"], org["soft_palate_cols"], "Head")
uv = org["uvula_verts"].astype(float)
uv_morphs = {}
# uvula sway deltas are for first 80 verts in additions pack
for nm in ["uvula_sway_fwd", "uvula_sway_side"]:
    full = np.zeros_like(uv, dtype=np.float32)
    full[:len(add[f"{nm}_delta"])] = add[f"{nm}_delta"]
    uv_morphs[nm] = full
add_part("KEVIN_UVULA", uv, org["uvula_faces"], org["uvula_cols"],
         "Head", morphs=uv_morphs)
add_part("KEVIN_PHARYNX", org["pharynx_verts"], org["pharynx_faces"],
         org["pharynx_cols"], "Head")

# ---- eyes / cornea / tearline / socket / rim / lid sheets ----
def smootherstep(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)
RADII = np.array([0.014, 0.01525, 0.01275])
for s in "LR":
    add_part(f"KEVIN_EYE_{s}", add[f"eye_{s}_verts"],
             add[f"eye_{s}_faces"], add[f"eye_{s}_cols"], "Head")
    add_part(f"KEVIN_CORNEA_{s}", add[f"cornea_{s}_verts"],
             add[f"cornea_{s}_faces"], add[f"cornea_{s}_cols"], "Head",
             alpha=0.05)
    add_part(f"KEVIN_TEARLINE_{s}", add[f"tearline_{s}_verts"],
             add[f"tearline_{s}_faces"], add[f"tearline_{s}_cols"],
             "Head", alpha=0.16)
    add_part(f"KEVIN_SOCKET_{s}", add[f"socket_{s}_verts"],
             add[f"socket_{s}_faces"], add[f"socket_{s}_cols"], "Head")
    # rim with blink morph (smooth angle-weighted, as approved render)
    rv = add[f"lid_rim_{s}_verts"].astype(float)
    cen = add[f"eye_{s}_center"].astype(float); q = rv - cen
    wgt = smootherstep((q[:, 2] + 0.004) / 0.010)
    ang = -0.85 * wgt
    ct, st = np.cos(ang), np.sin(ang); r = q.copy()
    r[:, 0] = ct * q[:, 0] - st * q[:, 2]
    r[:, 2] = st * q[:, 0] + ct * q[:, 2]
    rim_delta = (cen + r - rv).astype(np.float32)
    add_part(f"KEVIN_LID_RIM_{s}", rv, add[f"lid_rim_{s}_faces"],
             add[f"lid_rim_{s}_cols"], "Head",
             morphs={f"blink_{s}": rim_delta})
    # v7 lid sheets: rest basis + closed morph with ellipsoid reprojection
    for kind in ["upper", "lower"]:
        rest = add[f"lid_sheet_{kind}_{s}_rest"].astype(float)
        closed = add[f"lid_sheet_{kind}_{s}_closed"].astype(float)
        rel = closed - cen
        qn = np.sqrt(np.sum((rel / (RADII + 0.0011)) ** 2, 1))
        inside = qn < 1
        rel[inside] /= qn[inside, None]
        closed = cen + rel
        add_part(f"KEVIN_LID_{kind.upper()}_{s}", rest,
                 add["lid_sheet_faces"],
                 add[f"lid_sheet_{kind}_{s}_cols"], "Head",
                 morphs={f"blink_{s}": (closed - rest).astype(np.float32)})

# ---- interior (hidden group): brain / skull / organs / blood ----
interior_cols = {
    "cerebrum": (0.85, 0.55, 0.60), "cerebellum": (0.82, 0.52, 0.58),
    "brainstem": (0.80, 0.50, 0.55), "deep_organs": (0.75, 0.45, 0.55),
    "ventricles_csf": (0.55, 0.75, 0.90),
    "cranial_nerves": (0.90, 0.80, 0.45), "skull": (0.88, 0.85, 0.78),
    "arteries": (0.75, 0.12, 0.12),
    "jugular_veins_kevin": (0.15, 0.25, 0.70)}
for name, col in interior_cols.items():
    v = interior[f"{name}_verts"].astype(float)
    add_part(f"KEVIN_INTERIOR_{name.upper()}", v,
             interior[f"{name}_faces"],
             np.tile(np.array(col, np.float32), (len(v), 1)), "Head",
             hidden=True)

out["bone_rest"] = d["bone_rest"]
manifest = {
    "model": "KEVIN_CANONICAL",
    "owner_approval": "Dec23 2026 22:34 CST blink v7 perfect, bake "
                      "into his model only, no regress broken models, "
                      "all models blink+talk+all rigged stuff, push "
                      "merge main",
    "signed": "Muse Fringe",
    "bones": bones, "bone_parents": meta["bone_parent"],
    "parts": parts,
    "excluded_broken": ["lid_cap_L/R (225v pop-in, v6)",
                        "old rig blink_L/R keys (pre-v7)",
                        "KEVIN_MOUTH_SOCK p7 (replaced GNM sock)",
                        "static_v2/v4/v5 (deleted Dec20)",
                        "painted eyes (aperture cut + override baked)"],
    "voice": "Kokoro-82M am_michael 0.95 locked, repo voice/voices.json",
    "body_weights_sha256": sha(knee_w),
    "head_morphs": sorted(head_morphs.keys()),
    "blink": "v7 approved parametric lid sheets 3977v/lid + C2 "
             "graph-smoothed skin delta, strain p95 0.18",
    "eyes": "v6 solver globe radii 14.0/15.25/12.75mm coverage "
            "L96.0 R97.3%",
    "canon": "double Mars occasional only, default one Mars",
}
out["manifest_json"] = np.array(json.dumps(manifest))
np.savez_compressed(f"{W}/KEVIN_CANONICAL.npz", **out)
json.dump(manifest, open(f"{W}/KEVIN_CANONICAL_MANIFEST.json", "w"),
          indent=1)
print("parts", len(parts),
      "verts", sum(p["verts"] for p in parts),
      "faces", sum(p["faces"] for p in parts))
print("head morphs", sorted(head_morphs.keys()))
print("file bytes", os.path.getsize(f"{W}/KEVIN_CANONICAL.npz"))
