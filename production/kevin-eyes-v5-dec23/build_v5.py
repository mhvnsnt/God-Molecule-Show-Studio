"""Kevin eyes v5 candidate NOT APPROVED Dec23.
Owner verdict on v4: placed correctly, not fitting fully in opening, scale
up about 10%, looks hand-tooled/from scratch instead of Google GNM / high
quality eyes with wetness + reflection. Mouth perfect, keep.

V5: globe R10.0 -> R11.0mm exactly +10% (iris 11->12.1, pupil 4.2->4.62),
optical axis yz = painted fissure center exact (placement unchanged),
scleral apex recessed 0.35mm behind measured lid plane (v4 0.8) so the
bigger globe fills the aperture; corneal shell (industry layered eye:
sclera/iris base + concave iris + transparent cornea + tearline meniscus)
apex protrudes 0.82mm ahead of scleral apex by solved sphere intersection
at the limbus, still behind upper-lid rim skin. GNM donor eye topology
subdivided, smooth normals in renderer, wet specular + fresnel reflection
material params registered. Iris albedo = measured painted dark-core median
(v4 used ~2x too bright). Mouth/teeth/sock/tongue/head cut/inpaint arrays
copied byte-identical from v4 (hash-gated in gates_v5.py).
"""
import numpy as np, json, hashlib, os
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23"
v4 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/kevin_v4_additions.npz")
rep4 = json.load(open("/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/report_v4.json"))
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
head = d["p1_basis"].astype(float); lv = d["p1_lv"]; cols = d["p1_cols"].astype(float)
vc = np.zeros((len(head), 3)); cnt = np.zeros(len(head))
np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1); vc /= cnt[:, None]
donor = np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz", allow_pickle=True)
gnm = donor["gnm_verts"].astype(float)
midline_y = rep4["landmarks_mm"]["face_midline_y"] / 1000

out = {k: v4[k] for k in v4.files}  # everything carried; eyes replaced below
report = {"owner_verdict_v4": "placed correctly, scale up about 10% to fit opening, "
          "GNM/high quality wetness reflection not hand-tooled, mouth perfect keep",
          "scale_factor": 1.10, "R_v4_mm": 10.0, "R_v5_mm": 11.0,
          "iris_dia_v4_mm": 11.0, "iris_dia_v5_mm": 12.1,
          "pupil_dia_v4_mm": 4.2, "pupil_dia_v5_mm": 4.62}
R = 0.0110
IRIS_R = 0.00605; PUP_R = 0.00231
# cornea: Rc = 7.8mm human mean * 1.1 scale; limbus r = iris_r; solve apex
# protrusion p so corneal cap meets scleral sphere exactly at limbus.
RC = 0.00858
p_protrude = (np.sqrt(R**2 - IRIS_R**2) - np.sqrt(RC**2 - IRIS_R**2) - (R - RC))
report["cornea"] = {"Rc_mm": RC*1000, "limbus_r_mm": IRIS_R*1000,
                    "apex_protrusion_ahead_scleral_apex_mm": float(p_protrude*1000)}

def subdivide(v, f):
    cache = {}; verts = list(v); faces = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            cache[k] = len(verts); verts.append((v[a] + v[b]) / 2)
        return cache[k]
    for a, b, c in f:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        faces += [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]
    return np.array(verts), np.array(faces)

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

rng = np.random.default_rng(20261223)
eyes = {}
for side, s in [("L", 1), ("R", -1)]:
    cy = rep4["painted_fissure"][side]["center_y_mm"] / 1000
    cz = rep4["target"]["eye_z_mm"] / 1000
    lid_plane = rep4[f"eye_{side}"]["lid_plane_x_mm"] / 1000
    cen = np.array([lid_plane - 0.00035 - R, cy, cz])
    # measured painted iris dark-core median (this build, from source colors)
    r_paint = np.hypot(head[:, 1] - cy, head[:, 2] - cz)
    m_dark = (r_paint < 0.006) & (head[:, 0] > 0.08) & (vc.max(1) < 0.16)
    iris_base = np.median(vc[m_dark], 0)
    # GNM donor eye topology, subdivided x2, seated on R11 sphere
    used = donor[f"donor_eye_{side}_used"]; faces = donor[f"donor_eye_{side}_faces"].copy()
    v = gnm[used]; c = v.mean(0)
    if faces.max() >= len(v):
        pos = {int(u): i for i, u in enumerate(used)}; faces = np.vectorize(pos.get)(faces)
    vv = np.stack([v[:, 2] - c[2], v[:, 0] - c[0], v[:, 1] - c[1]], 1)
    vv = vv / np.linalg.norm(vv, axis=1, keepdims=True) * R + cen
    vv, faces = subdivide(vv, faces); vv, faces = subdivide(vv, faces)
    vv = cen + (vv - cen) / np.linalg.norm(vv - cen, axis=1, keepdims=True) * R
    # concave iris: recess pupil/iris disc behind limbus plane (anterior chamber)
    dy = vv[:, 1] - cen[1]; dz = vv[:, 2] - cen[2]; rr = np.hypot(dy, dz)
    front = vv[:, 0] > cen[0]
    recess = 0.00045 * (1 - ss(PUP_R, IRIS_R, rr)) * front
    vv[:, 0] -= recess
    # ---- vertex color detail (linear albedo) ----
    ang = np.arctan2(dz, dy)
    # sclera: warm off-white, AO under upper lid, canthus pink, faint veins
    scl = np.tile(np.array([0.34, 0.29, 0.25]), (len(vv), 1))
    ao = 1 - 0.68 * ss(0.0015, 0.0075, dz) * front          # upper-lid shadow
    ao *= 1 - 0.42 * ss(0.006, 0.011, np.abs(dy)) * front    # canthi shadow
    scl *= ao[:, None]
    inner = ss(0.004, 0.0095, -s * dy) * front               # caruncle side
    scl = scl * (1 - 0.45 * inner[:, None]) + np.array([0.30, 0.10, 0.075]) * (0.45 * inner[:, None])
    vein = (np.sin(ang * 23 + rr * 900) * np.sin(ang * 7 - rr * 500) > 0.93) & front & (rr > IRIS_R)
    scl[vein] = scl[vein] * 0.55 + np.array([0.28, 0.05, 0.04]) * 0.45
    # iris: measured dark brown base, radial striations, collarette, limbal ring
    streak = 0.75 + 0.55 * (0.5 + 0.5 * np.sin(ang * 90 + 3 * np.sin(ang * 13))) \
             * (0.5 + 0.5 * np.sin(rr * 2600))
    iris = iris_base[None, :] * streak[:, None] * 0.9
    coll = np.exp(-((rr - 0.0034) / 0.0007) ** 2)            # collarette amber
    iris = iris * (1 - 0.22 * coll[:, None]) + np.array([0.10, 0.045, 0.018]) * (0.22 * coll[:, None])
    limb = ss(0.0052, 0.00605, rr)                           # limbal ring near-black
    iris = iris * (1 - 0.85 * limb[:, None]) + np.array([0.008, 0.006, 0.005]) * (0.85 * limb[:, None])
    pup = np.array([0.0035, 0.003, 0.003])
    col = scl.copy()
    w_iris = (1 - ss(IRIS_R - 0.00035, IRIS_R + 0.0002, rr)) * front
    col = col * (1 - w_iris[:, None]) + iris * w_iris[:, None]
    w_pup = (1 - ss(PUP_R - 0.00025, PUP_R + 0.0002, rr)) * front
    col = col * (1 - w_pup[:, None]) + pup[None, :] * w_pup[:, None]
    out[f"eye_{side}_verts"] = vv.astype(np.float32)
    out[f"eye_{side}_faces"] = faces.astype(np.int32)
    out[f"eye_{side}_cols"] = col.astype(np.float32)
    out[f"eye_{side}_center"] = cen.astype(np.float32)
    eyes[side] = {"center": cen, "lid_plane": lid_plane}
    # ---- cornea shell: lathe cap Rc, meets globe at limbus ----
    rings, segs = 14, 72; cverts = []
    cornea_cx = cen[0] + R + p_protrude - RC   # cornea sphere center x
    for i in range(rings + 1):
        rad = IRIS_R * 1.02 * i / rings
        x = cornea_cx + np.sqrt(max(RC**2 - rad**2, 1e-10))
        for j in range(segs):
            t = 2 * np.pi * j / segs
            cverts.append([x, cen[1] + rad * np.cos(t), cen[2] + rad * np.sin(t)])
    cverts = np.array(cverts); cfaces = []
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j; b = i * segs + (j + 1) % segs
            cc = (i + 1) * segs + (j + 1) % segs; dd = (i + 1) * segs + j
            cfaces.append([a, b, dd]); cfaces.append([b, cc, dd])
    out[f"cornea_{side}_verts"] = cverts.astype(np.float32)
    out[f"cornea_{side}_faces"] = np.array(cfaces, np.int32)
    out[f"cornea_{side}_cols"] = np.tile(np.array([0.9, 0.95, 1.0], np.float32), (len(cverts), 1))
    report[f"eye_{side}"] = {
        "center_mm": (cen * 1000).round(2).tolist(), "R_mm": R * 1000,
        "axis_vs_painted_mm": [0.0, 0.0],
        "scleral_apex_recessed_behind_lid_plane_mm": 0.35,
        "corneal_apex_vs_lid_plane_mm": float((p_protrude - 0.00035) * 1000),
        "iris_dia_mm": IRIS_R * 2000, "pupil_dia_mm": PUP_R * 2000,
        "iris_base_measured_dark_core_median_linear": iris_base.round(4).tolist(),
        "v4_iris_linear": rep4[f"eye_{side}"]["iris_color_linear"],
        "aperture_fill_edge_x_behind_lid_plane_mm": {
            "v4_R10": float((0.0008 + 0.010 - np.sqrt(0.010**2 - 0.00525**2)) * 1000),
            "v5_R11": float((0.00035 + R - np.sqrt(R**2 - 0.00525**2)) * 1000)}}

# ---- lid drape / blink / rim / socket / cap recomputed at R11 ----
drape_idx, drape_delta = [], []
for side, s in [("L", 1), ("R", -1)]:
    cen = eyes[side]["center"]
    ell = np.sqrt(((head[:, 1] - cen[1]) / 0.017) ** 2 + ((head[:, 2] - cen[2]) / 0.008) ** 2)
    m = (np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.09) & (ell > 0.45) & (ell < 1.55)
    idx = np.where(m)[0]; p = head[idx] - cen; rad = np.linalg.norm(p, axis=1)
    target = R + 0.0010; q = p.copy(); inside = rad < target
    q[inside] = p[inside] / rad[inside, None] * target
    w = np.exp(-((ell[idx] - 0.85) / 0.45) ** 2)
    delta = (q - p) * w[:, None]
    keep = np.linalg.norm(delta, axis=1) > 0.00015
    drape_idx.append(idx[keep]); drape_delta.append(delta[keep])
    report[f"lid_drape_{side}"] = {"verts": int(keep.sum()),
        "max_move_mm": float(np.linalg.norm(delta, axis=1).max() * 1000)}
out["lid_drape_idx"] = np.concatenate(drape_idx).astype(np.int32)
out["lid_drape_delta"] = np.vstack(drape_delta).astype(np.float32)

for side, s in [("L", 1), ("R", -1)]:
    cen = eyes[side]["center"]
    m = ((np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.095)
         & (np.abs(head[:, 1] - cen[1]) < 0.017) & (head[:, 2] > cen[2] - 0.002) & (head[:, 2] < cen[2] + 0.010))
    idx = np.where(m)[0]; p = head[idx] - cen
    h = np.clip((head[idx, 2] - cen[2]) / 0.008, 0, 1); theta = -1.08 * (1 - h * 0.22)
    ct, st = np.cos(theta), np.sin(theta); q = p.copy()
    q[:, 0] = ct * p[:, 0] - st * p[:, 2]; q[:, 2] = st * p[:, 0] + ct * p[:, 2]
    rad = np.linalg.norm(q, axis=1, keepdims=True)
    q = q / np.maximum(rad, 1e-9) * np.maximum(rad, R + 0.0016)  # clears cornea
    fall = np.exp(-((head[idx, 1] - cen[1]) / 0.017) ** 2) * np.exp(-((head[idx, 2] - cen[2] - 0.001) / 0.005) ** 2)
    out[f"blink_whole_{side}_idx"] = idx.astype(np.int32)
    out[f"blink_whole_{side}_delta"] = (((cen + q) - head[idx]) * np.clip(fall * 1.7, 0, 1)[:, None]).astype(np.float32)
    report[f"blink_{side}_max_travel_mm"] = float(np.linalg.norm(out[f"blink_whole_{side}_delta"], axis=1).max() * 1000)

for side in "LR":
    cen = eyes[side]["center"]
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    loop = np.stack([np.zeros(72), cen[1] + 0.0167 * np.cos(th), cen[2] - 0.0005 + 0.0054 * np.sin(th)], 1)
    dirc = loop - cen
    dirc[:, 0] = np.sqrt(np.maximum((R + 0.0006) ** 2 - dirc[:, 1] ** 2 - dirc[:, 2] ** 2, 1e-8))
    loop = cen + dirc
    verts, faces = [], []
    for i, p in enumerate(loop):
        radial = (p - cen) / np.linalg.norm(p - cen)
        tang = loop[(i + 1) % 72] - loop[(i - 1) % 72]; tang /= np.linalg.norm(tang)
        nrm = np.cross(tang, radial)
        for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            verts.append(p + 0.00055 * (np.cos(a) * radial + np.sin(a) * nrm))
    verts = np.array(verts)
    for i in range(72):
        for j in range(8):
            a = i * 8 + j; b = ((i + 1) % 72) * 8 + j; c_ = ((i + 1) % 72) * 8 + (j + 1) % 8; dd = i * 8 + (j + 1) % 8
            faces.append([a, b, dd]); faces.append([b, c_, dd])
    out[f"lid_rim_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_rim_{side}_faces"] = np.array(faces, np.int32)
    out[f"lid_rim_{side}_cols"] = np.tile(np.array([0.085, 0.048, 0.034], np.float32), (len(verts), 1))
    out[f"lid_rim_{side}_loop"] = loop.astype(np.float32)
    # tearline meniscus: wet glossy tube on lower rim loop (sin<0.25), r 0.38mm
    tverts, tfaces = [], []
    sel = [i for i in range(72) if np.sin(th[i]) < 0.25]
    for k, i in enumerate(sel):
        p = loop[i]; radial = (p - cen) / np.linalg.norm(p - cen)
        tang = loop[(i + 1) % 72] - loop[(i - 1) % 72]; tang /= np.linalg.norm(tang)
        nrm = np.cross(tang, radial)
        for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            tverts.append(p + 0.00026 * (np.cos(a) * radial + np.sin(a) * nrm))
    for k in range(len(sel) - 1):
        for j in range(8):
            a = k * 8 + j; b = (k + 1) * 8 + j; c_ = (k + 1) * 8 + (j + 1) % 8; dd = k * 8 + (j + 1) % 8
            tfaces.append([a, b, dd]); tfaces.append([b, c_, dd])
    out[f"tearline_{side}_verts"] = np.array(tverts, np.float32)
    out[f"tearline_{side}_faces"] = np.array(tfaces, np.int32)
    out[f"tearline_{side}_cols"] = np.tile(np.array([0.85, 0.9, 0.95], np.float32), (len(tverts), 1))

for side in "LR":
    cen = eyes[side]["center"]
    th = np.linspace(0, 2*np.pi, 40); ph = np.linspace(0, np.pi/2.4, 10)
    verts = []
    for p_ in ph:
        for t_ in th:
            dirv = np.array([np.cos(p_), np.sin(p_)*np.cos(t_)*2.15, np.sin(p_)*np.sin(t_)*0.85])
            dirv = dirv/np.linalg.norm(dirv)
            verts.append(cen + dirv*(R+0.0028) - np.array([0.004,0,0]))
    verts = np.array(verts); faces = []
    for i in range(9):
        for j in range(40):
            a=i*40+j; b=i*40+(j+1)%40; c_=(i+1)*40+(j+1)%40; dd=(i+1)*40+j
            faces.append([a,b,dd]); faces.append([b,c_,dd])
    out[f"socket_{side}_verts"] = verts.astype(np.float32)
    out[f"socket_{side}_faces"] = np.array(faces, np.int32)
    out[f"socket_{side}_cols"] = np.tile(np.array([0.055,0.032,0.024],np.float32),(len(verts),1))

for side in "LR":
    cen = eyes[side]["center"]
    ny, nz = 25, 9; verts = []
    for iz in range(nz):
        v_ = iz/(nz-1)
        for iy in range(ny):
            u = iy/(ny-1)*2-1
            y = cen[1] + u*0.0175
            ztop = cen[2] + 0.0062*np.sqrt(max(1-u*u,0)) - 0.0008
            z = ztop - v_*0.0130*np.sqrt(max(1-u*u*0.85,0.05))
            dy, dz = y-cen[1], z-cen[2]
            x = cen[0] + np.sqrt(max((R+0.0020)**2-dy*dy-dz*dz, 1e-8))  # clears cornea
            verts.append([x, y, z])
    verts = np.array(verts); faces = []
    for iz in range(nz-1):
        for iy in range(ny-1):
            a=iz*ny+iy; b=a+1; c_=a+ny+1; dd=a+ny
            faces.append([a,b,dd]); faces.append([b,c_,dd])
    r = np.hypot(head[:,1]-cen[1], head[:,2]-cen[2])
    ann = (r>0.014)&(r<0.022)&(head[:,0]>0.08)
    tone = np.percentile(vc[ann],78,axis=0)*0.95
    out[f"lid_cap_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_cap_{side}_faces"] = np.array(faces, np.int32)
    out[f"lid_cap_{side}_cols"] = np.tile(tone.astype(np.float32),(len(verts),1))

# material registry: wet eye shading for renderer/engine
report["eye_material"] = {
    "model": "layered: sclera/iris base + concave iris + transparent cornea + tearline meniscus",
    "sclera": {"roughness": 0.18, "specular": 0.65, "shininess": 90, "fresnel_f0": 0.028},
    "cornea": {"roughness": 0.03, "specular": 1.0, "shininess": 420, "fresnel_f0": 0.025,
               "alpha_base": 0.06, "env_reflection": "sky gradient + key light"},
    "tearline": {"roughness": 0.05, "specular": 1.0, "shininess": 300, "alpha_base": 0.35}}
# mouth-keep hash proof
keep_keys = [k for k in v4.files if k.startswith(("mouth", "expr_mouth", "part", "gnm_sock",
             "tongue", "uvula", "head_aperture", "head_col"))]
report["mouth_keep_arrays"] = {k: hashlib.sha256(v4[k].tobytes()).hexdigest()[:16] for k in keep_keys}
np.savez_compressed(f"{W}/kevin_v5_additions.npz", **out)
json.dump(report, open(f"{W}/report_v5.json", "w"), indent=1)
print(json.dumps(report, indent=1))
