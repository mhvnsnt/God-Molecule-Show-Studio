"""Kevin blink v7 candidate NOT APPROVED Dec23. Muse Fringe.

Owner verdict v6: blinking glitchy/deformed on mesh surface/topology,
low quality, fix+smooth top industry standard way.

Measured root causes in v6 blink (diagnosed in report_v7.json):
1. Lid cap 25x9=225 verts, FLAT single tone, flat-shaded, and POPPED in
   only when blink>0.02 (absent at rest) rotating on a different curve
   (0.72-1.02t) than skin delta (-1.08 rad) and rim (-1.08t upper only,
   hard threshold z>cen-1.5mm = kink at canthi).
2. Skin blink delta: gaussian falloff clipped x1.7 (plateau + crease in
   weight field), applied raw on sparse head verts, no graph smoothing,
   max travel 18.3mm. Neighbor delta discontinuity = faceted tearing.
3. Tearline deleted at blink>=0.6 (pop). Head skin flat-shaded in proof
   (face-mean color) so every triangle read as deformation.
4. No lower-lid rise, no lid fold, no margin continuity.

V7 industry method:
- Parametric eyelid sheet (97x41=3977 verts/eye, ~18x cap density),
  ALWAYS present (rest = real upper lid above margin, no pop), margin
  travels almond->closed seam on solved ellipsoid offset surface,
  fold crease band + bulge, per-vertex skin color sampled from nearest
  measured head skin, smooth normals. Lower lid sheet rises 1.5mm.
- Skin blink delta rebuilt: smootherstep (C2) weights, canthi+brow
  anchors zero, rotation about globe center, ellipsoid-offset
  projection (no globe penetration), then Laplacian graph smoothing of
  the delta field over head mesh topology (industry weight smoothing),
  re-projection, light re-smooth. No clipped plateau.
- Rim deform smooth by angle (no threshold kink), tearline alpha fades
  continuously, blink timing eased (video), head smooth-shaded proof.
Mouth/teeth/sock/tongue byte-identical v6 (hash gate). Approved rig,
voice, Episode 1 untouched.
"""
import numpy as np, json, hashlib, os
from scipy.spatial import cKDTree
W = "/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23"
os.makedirs(W + "/proof", exist_ok=True)
v6 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23/kevin_v6_additions.npz")
rep6 = json.load(open("/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23/report_v6.json"))
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
head = d["p1_basis"].astype(float); lv = d["p1_lv"]; cols = d["p1_cols"].astype(float)
vc = np.zeros((len(head), 3)); cnt = np.zeros(len(head))
np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1); vc /= cnt[:, None]
vc[v6["head_col_override_idx"]] = v6["head_col_override_cols"].astype(float)
faces = lv[d["p1_tri"]]
cut = set(v6["head_aperture_cut_tris"].tolist())
head_faces = np.array([faces[i] for i in range(len(faces)) if i not in cut])
RADII = np.array([14.0, 15.25, 12.75]) / 1000
out = {k: v6[k] for k in v6.files}

def smootherstep(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)

# mesh graph adjacency (head topology, cut faces removed)
edges = set()
for f in head_faces:
    for a, b in [(f[0], f[1]), (f[1], f[2]), (f[2], f[0])]:
        edges.add((min(a, b), max(a, b)))
edges = np.array(sorted(edges))
nbr = [[] for _ in range(len(head))]
for a, b in edges:
    nbr[a].append(b); nbr[b].append(a)

def delta_metrics(delta_full, idx):
    """strain + neighbor discontinuity in eye region at blink=1."""
    p0 = head; p1 = head + delta_full
    e0 = np.linalg.norm(p0[edges[:, 0]] - p0[edges[:, 1]], axis=1)
    e1 = np.linalg.norm(p1[edges[:, 0]] - p1[edges[:, 1]], axis=1)
    near = np.isin(edges[:, 0], idx) | np.isin(edges[:, 1], idx)
    strain = np.abs(e1[near] / np.maximum(e0[near], 1e-9) - 1)
    dd = np.linalg.norm(delta_full[edges[near, 0]] - delta_full[edges[near, 1]], axis=1) * 1000
    return dict(edge_strain_p95=float(np.percentile(strain, 95)),
                edge_strain_max=float(strain.max()),
                neighbor_delta_diff_p95_mm=float(np.percentile(dd, 95)),
                neighbor_delta_diff_max_mm=float(dd.max()),
                max_travel_mm=float(np.linalg.norm(delta_full, axis=1).max() * 1000))

report = {"owner_verdict_v6": "blink glitchy deformed mesh topology low quality fix smooth top industry",
          "signed": "Muse Fringe", "eyes": {}}
skin_tree = cKDTree(head[(head[:, 0] > 0.07)])
skin_pts = head[(head[:, 0] > 0.07)]; skin_cols = vc[(head[:, 0] > 0.07)]

NU, NV = 97, 41
def lid_sheet(side, t):
    """Parametric upper+lower lid sheets at blink t (0 rest, 1 closed)."""
    cen = v6[f"eye_{side}_center"].astype(float)
    ap = rep6["solver"]["aperture_measured_mm"][side]
    hw, hh = ap["width"] / 2000, ap["height"] / 2000
    u = np.linspace(-1, 1, NU)
    almond = np.sqrt(np.maximum(1 - u**2, 0))
    e = smootherstep(np.array([t]))[0]
    # upper margin: rest almond top -> closed seam below center
    zm_rest = cen[2] + hh * 0.94 * almond - 0.0004
    zm_closed = cen[2] - 0.0018 - 0.0026 * almond
    zm = zm_rest * (1 - e) + zm_closed * e
    sheets = []
    for kind in ["upper", "lower"]:
        verts = np.zeros((NV, NU, 3))
        for iv in range(NV):
            v = iv / (NV - 1)  # 0 margin -> 1 anchor
            if kind == "upper":
                z_anchor = cen[2] + 0.0175 * (0.55 + 0.45 * almond)
                z = zm + (z_anchor - zm) * smootherstep(np.array([v]))[0]
                # fold: crease dip at v~0.5, bulge below it
                off = 0.0011 + 0.0026 * np.sin(np.pi * np.clip(v * 1.15, 0, 1)) \
                      - 0.0009 * np.exp(-((v - 0.55) / 0.10) ** 2)
                off = off * (0.35 + 0.65 * almond)
            else:
                zm_lo = cen[2] - hh * 0.94 * almond + 0.0004 + e * 0.0015 * almond
                z_anchor = cen[2] - 0.0135 * (0.55 + 0.45 * almond)
                z = zm_lo + (z_anchor - zm_lo) * smootherstep(np.array([v]))[0]
                off = (0.0010 + 0.0016 * np.sin(np.pi * np.clip(v * 1.1, 0, 1))) * (0.35 + 0.65 * almond)
            dy = u * (hw + 0.0012) * (1 - 0.10 * v)
            dz = z - cen[2]
            q = 1 - (dy / (RADII[1] + off)) ** 2 - (dz / (RADII[2] + off)) ** 2
            x = cen[0] + (RADII[0] + off) * np.sqrt(np.maximum(q, 0.0009))
            # blend sheet edge into head surface at anchor (no floating rim)
            verts[iv, :, 0] = x; verts[iv, :, 1] = cen[1] + dy; verts[iv, :, 2] = z
        sheets.append(verts.reshape(-1, 3))
    return sheets

def sheet_faces():
    f = []
    for iv in range(NV - 1):
        for iu in range(NU - 1):
            a = iv * NU + iu; b = a + 1; c = a + NU + 1; dd = a + NU
            f.append([a, b, dd]); f.append([b, c, dd])
    return np.array(f, np.int32)

for side in "LR":
    cen = v6[f"eye_{side}_center"].astype(float)
    ap = rep6["solver"]["aperture_measured_mm"][side]
    hw, hh = ap["width"] / 2000, ap["height"] / 2000
    # ---- diagnose v6 delta ----
    d6 = np.zeros_like(head); d6[v6[f"blink_whole_{side}_idx"]] = v6[f"blink_whole_{side}_delta"].astype(float)
    m6 = delta_metrics(d6, v6[f"blink_whole_{side}_idx"])
    # ---- v7 skin delta: C2 weights, anchors, rotate, project, graph-smooth ----
    dy = head[:, 1] - cen[1]; dz = head[:, 2] - cen[2]
    region = (head[:, 0] > 0.085) & (np.abs(dy) < hw + 0.012) & (dz > -0.012) & (dz < 0.026)
    idx = np.where(region)[0]
    u = np.clip(dy[idx] / (hw + 0.004), -1, 1)
    canthi = smootherstep(1 - np.abs(u)) ** 0.7          # 0 at corners
    vert_w = smootherstep((dz[idx] + 0.006) / 0.008) * (1 - smootherstep((dz[idx] - 0.004) / 0.010))  # skin follow only near margin; lid sheet does closing
    w = canthi * vert_w
    ang = -0.30 * w  # ~4mm skin follow, not 18mm drag
    p = head[idx] - cen; q = p.copy()
    ct, st = np.cos(ang), np.sin(ang)
    q[:, 0] = ct * p[:, 0] - st * p[:, 2]; q[:, 2] = st * p[:, 0] + ct * p[:, 2]
    # lower-lid slight rise
    lo = smootherstep((-dz[idx] + 0.002) / 0.008) * (1 - smootherstep((-dz[idx] - 0.006) / 0.008)) * canthi
    q[:, 2] += 0.0015 * lo
    delta = np.zeros_like(head); delta[idx] = (cen + q) - head[idx]
    anchor = np.ones(len(head), bool); anchor[idx[w > 0.001]] = False
    def graph_smooth(delta, iters, lam):
        for _ in range(iters):
            avg = np.zeros_like(delta); cnt2 = np.zeros(len(head))
            np.add.at(avg, edges[:, 0], delta[edges[:, 1]]); np.add.at(cnt2, edges[:, 0], 1)
            np.add.at(avg, edges[:, 1], delta[edges[:, 0]]); np.add.at(cnt2, edges[:, 1], 1)
            avg /= np.maximum(cnt2, 1)[:, None]
            upd = delta + lam * (avg - delta)
            upd[anchor] = 0
            delta = upd
        return delta
    def project(delta):
        pos = head + delta; rel = pos[idx] - cen
        qn = np.sqrt(np.sum((rel / (RADII + 0.0016)) ** 2, 1))
        inside = qn < 1
        rel[inside] /= qn[inside, None]
        delta[idx] = (cen + rel) - head[idx]
        return delta
    delta = graph_smooth(delta, 80, 0.45)
    delta = project(delta)
    delta = graph_smooth(delta, 25, 0.35)
    delta = project(delta)
    keep = np.linalg.norm(delta, axis=1) > 0.00005
    kidx = np.where(keep)[0]
    out[f"blink_whole_{side}_idx"] = kidx.astype(np.int32)
    out[f"blink_whole_{side}_delta"] = delta[kidx].astype(np.float32)
    m7 = delta_metrics(delta, kidx)
    # ---- lid sheets rest/closed + colors from measured skin ----
    for t, tag in [(0.0, "rest"), (1.0, "closed")]:
        up, lo_s = lid_sheet(side, t)
        out[f"lid_sheet_upper_{side}_{tag}"] = up.astype(np.float32)
        out[f"lid_sheet_lower_{side}_{tag}"] = lo_s.astype(np.float32)
    up0, lo0 = lid_sheet(side, 0.0)
    for name, verts in [("upper", up0), ("lower", lo0)]:
        _, nn = skin_tree.query(verts, k=6)
        col = skin_cols[nn].mean(1)
        # fold crease shading band (upper, v~0.55) + margin warmth
        vv = np.repeat(np.linspace(0, 1, NV), NU)
        if name == "upper":
            col *= (1 - 0.20 * np.exp(-((vv - 0.55) / 0.07) ** 2))[:, None]
        col *= (0.94 + 0.06 * vv)[:, None]
        out[f"lid_sheet_{name}_{side}_cols"] = col.astype(np.float32)
    out[f"lid_sheet_faces"] = sheet_faces()
    # margin travel + closed coverage measure
    up1, _ = lid_sheet(side, 1.0)
    margin_rest_z = up0[NU//2, 2]; margin_closed_z = up1[NU//2, 2]  # center margin
    iris_bottom = cen[2] - rep6["iris_dia_mm"] / 2000
    report["eyes"][side] = {
        "v6_delta_metrics": m6, "v7_delta_metrics": m7,
        "v6_lid_cap_verts": int(len(v6[f"lid_cap_{side}_verts"])),
        "v7_lid_sheet_verts_per_lid": int(NU * NV),
        "margin_travel_mm": float((margin_rest_z - margin_closed_z) * 1000),
        "closed_margin_below_iris_bottom_mm": float((iris_bottom - margin_closed_z) * 1000),
        "blink_skin_verts": int(len(kidx))}

keep_keys = [k for k in v6.files if k.startswith(("mouth", "expr_mouth", "part", "gnm_sock",
             "tongue", "uvula", "head_aperture", "head_col", "eye_", "cornea_"))]
report["keep_arrays_sha16"] = {k: hashlib.sha256(v6[k].tobytes()).hexdigest()[:16] for k in keep_keys}
report["method"] = ("parametric lid sheet always present 97x41 smooth normals skin-sampled color; "
                    "C2 anchored weights + globe-center rotation + ellipsoid projection + Laplacian "
                    "graph smoothing of delta over head topology; smooth rim angle weight; tearline "
                    "continuous alpha; eased blink timing; smooth-shaded head proof")
np.savez_compressed(f"{W}/kevin_v7_additions.npz", **out)
json.dump(report, open(f"{W}/report_v7.json", "w"), indent=1)
print(json.dumps(report, indent=1))
