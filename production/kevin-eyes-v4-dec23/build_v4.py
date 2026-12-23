"""Kevin eyes reseated v3 candidate NOT APPROVED Dec23.
Owner verdict on v2: eyes too close together and too high.
Root cause measured: v2 seated globes on the very-dark painted cluster
centroid, which includes brow/lash/nose-shadow dark pixels (z775-787 brow
arc, medial shadow), pulling centers medial + up. Painted fissure/sclera
itself sits wider and lower. V3 seats on measured painted fissure canthi
centers, symmetrized about measured face midline, cross-checked against
Kevin landmarks (mouth/nose/chin/crown/bizygomatic) and GNM donor ratios.
Approved rig static_v6_approved read-only; body/legs/weights/voice untouched.
"""
import numpy as np, json, collections, os
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23"
V2 = "/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
meta = json.loads(str(d["meta"])); bones = meta["bones"]
head = d["p1_basis"].astype(float); lv = d["p1_lv"]; cols = d["p1_cols"].astype(float); tri = d["p1_tri"]
vc = np.zeros((len(head), 3)); cnt = np.zeros(len(head))
np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1); vc /= cnt[:, None]
donor = np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz", allow_pickle=True)
gnm = donor["gnm_verts"].astype(float)
report = {}

# ---------- measured landmarks ----------
V = lv[tri]
edges = np.vstack([V[:, [0, 1]], V[:, [1, 2]], V[:, [2, 0]]]); edges = np.sort(edges, axis=1)
uniq, counts = np.unique(edges, axis=0, return_counts=True); bnd = uniq[counts == 1]
adj = collections.defaultdict(list)
for a, b in bnd: adj[int(a)].append(int(b)); adj[int(b)].append(int(a))
seen = set(); comps = []
for s in adj:
    if s in seen: continue
    stack = [s]; comp = []
    while stack:
        u = stack.pop()
        if u in seen: continue
        seen.add(u); comp.append(u); stack += adj[u]
    comps.append(comp)
mouth_loop = max([c for c in comps if 0.68 < head[c, 2].mean() < 0.72], key=len)
mp = head[mouth_loop]
mouth_c = mp.mean(0); midline_y = float(mouth_c[1])
nose_i = np.argmax(np.where((head[:, 2] > 0.71) & (head[:, 2] < 0.76), head[:, 0], -9))
nose_tip = head[nose_i]
chin_mask = (head[:, 0] > 0.11) & (np.abs(head[:, 1] - midline_y) < 0.03) & (head[:, 2] > 0.60) & (head[:, 2] < 0.68)
chin_z = float(head[chin_mask, 2].min()); crown_z = float(head[:, 2].max())
cheek = head[(head[:, 2] > 0.735) & (head[:, 2] < 0.775) & (head[:, 0] > 0.0)]
bizygomatic = float(cheek[:, 1].max() - cheek[:, 1].min())
report["landmarks_mm"] = {
    "mouth_centroid": (mouth_c * 1000).round(1).tolist(),
    "mouth_width": float((mp[:, 1].max() - mp[:, 1].min()) * 1000),
    "mouth_height": float((mp[:, 2].max() - mp[:, 2].min()) * 1000),
    "face_midline_y": midline_y * 1000,
    "nose_tip": (nose_tip * 1000).round(1).tolist(),
    "chin_z": chin_z * 1000, "crown_z": crown_z * 1000,
    "bizygomatic_width": bizygomatic * 1000,
}
# painted fissure: sclera-light + iris-dark inside fissure band z 764-778
# (brow arc dark sits z>=779, excluded); canthi from 2-98 percentile extents
fiss = {}
for side, s in [("L", 1), ("R", -1)]:
    m = ((np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.06)
         & (np.abs(head[:, 1] - midline_y) > 0.010) & (np.abs(head[:, 1] - midline_y) < 0.070)
         & (head[:, 2] > 0.764) & (head[:, 2] < 0.778)
         & ((vc.max(1) < 0.08) | ((vc.max(1) > 0.20) & (vc.max(1) - vc.min(1) < 0.10))))
    p = head[m]
    ylo, yhi = np.percentile(p[:, 1], [2, 98]); zlo, zhi = np.percentile(p[:, 2], [5, 95])
    fiss[side] = {"n": int(m.sum()), "y_extent_mm": [float(ylo * 1000), float(yhi * 1000)],
                  "z_extent_mm": [float(zlo * 1000), float(zhi * 1000)],
                  "center_y_mm": float((ylo + yhi) / 2 * 1000),
                  "center_z_mm": float((zlo + zhi) / 2 * 1000),
                  "width_mm": float((yhi - ylo) * 1000), "height_mm": float((zhi - zlo) * 1000)}
report["painted_fissure"] = fiss
# GNM donor ratios (x lat, y up, z fwd)
geye = {s: gnm[donor[f"donor_eye_{s}_used"]].mean(0) for s in "LR"}
gnose = gnm[np.argmax(gnm[:, 2])]; gmouth = gnm[donor["donor_mouth_sock_used"]].mean(0)
report["gnm_ratios"] = {
    "ipd_mm": float(abs(geye["L"][0] - geye["R"][0]) * 1000),
    "eye_above_nose_tip_mm": float((geye["L"][1] - gnose[1]) * 1000),
    "nose_tip_above_mouth_mm": float((gnose[1] - gmouth[1]) * 1000),
    "eye_above_mouth_mm": float((geye["L"][1] - gmouth[1]) * 1000),
}
# v2 centers for delta
v2 = json.load(open(f"{V2}/report_v2.json"))
report["v2_centers_mm"] = {s: (np.array(v2[f"eye_{s}"]["center"]) * 1000).round(1).tolist() for s in "LR"}
report["v2_ipd_mm"] = float(abs(v2["eye_L"]["center"][1] - v2["eye_R"]["center"][1]) * 1000)

# ---------- target seat: painted fissure centers symmetrized about midline ----------
# multi-anchor seat (all measured, no guess): painted canthi centers are
# pulled medial/up by lash+brow shadow; sclera-light centers sit wider/lower;
# GNM eye-nose-mouth ratios scaled by Kevin nose-mouth; canon IPD/bizygomatic
# 0.40 (human 0.45, GNM stylized 0.34, Kevin broad head between).
scl = {}
for side, s_ in [("L", 1), ("R", -1)]:
    m = ((np.sign(head[:, 1] - midline_y) == s_) & (head[:, 0] > 0.08)
         & (np.abs(head[:, 1] - midline_y) > 0.010) & (np.abs(head[:, 1] - midline_y) < 0.065)
         & (head[:, 2] > 0.760) & (head[:, 2] < 0.800)
         & (vc.max(1) > 0.20) & (vc.max(1) - vc.min(1) < 0.10))
    scl[side] = {"n": int(m.sum()), "center_mm": (head[m].mean(0) * 1000).round(1).tolist()}
report["painted_sclera"] = scl
# V4 EYE-SEATING STANDARD (owner Dec23 four-eyes verdict): globe center =
# measured painted fissure center EXACTLY. V3 averaged anchors (canon IPD,
# GNM ratio) and moved seat 5mm below / 3mm wider than the painted eye while
# leaving painted eye visible above aperture = four eyes. Never average away
# from the painted eye; if seat must move, painted eye must be fully inpainted.
canthi_ipd = abs(fiss["L"]["center_y_mm"] - fiss["R"]["center_y_mm"])
report["seat_rule"] = "globe center = painted fissure center exact; aperture covers full painted fissure; residual painted-eye color inpainted to skin"
seat_y = {"L": fiss["L"]["center_y_mm"]/1000, "R": fiss["R"]["center_y_mm"]/1000}
eye_z = float(np.mean([fiss["L"]["center_z_mm"], fiss["R"]["center_z_mm"]]))/1000
ipd_mm = canthi_ipd
half_ipd = ipd_mm/2000
report["target"] = {"half_ipd_mm": half_ipd*1000, "ipd_mm": ipd_mm, "eye_z_mm": eye_z*1000,
                    "seat_y_mm": {k: v*1000 for k,v in seat_y.items()},
                    "ipd_over_bizygomatic": ipd_mm/(bizygomatic*1000),
                    "eye_height_frac_chin_crown": (eye_z-chin_z)/(crown_z-chin_z),
                    "eye_above_nose_tip_mm": (eye_z-nose_tip[2])*1000,
                    "eye_above_mouth_mm": (eye_z-mouth_c[2])*1000}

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

out = {}; eyes = {}
R = 0.0100  # 20mm globe (human 24; Kevin fissure ~30x8 narrow-eye read)
for side, s in [("L", 1), ("R", -1)]:
    cy = seat_y[side]; cz = eye_z
    # lid plane: median x of skin annulus 12-20mm from new center in yz
    r = np.hypot(head[:, 1] - cy, head[:, 2] - cz)
    ann = (r > 0.012) & (r < 0.020) & (head[:, 0] > 0.06) & (np.sign(head[:, 1] - midline_y) == s)
    lid_plane = float(np.median(head[ann, 0]))
    cen = np.array([lid_plane - 0.0008 - R, cy, cz])  # corneal apex 0.8mm recessed behind lid plane
    iris_col = np.array(v2[f"eye_{side}"]["iris_color_linear"])  # exact dark brown kept
    used = donor[f"donor_eye_{side}_used"]; faces = donor[f"donor_eye_{side}_faces"].copy()
    v = gnm[used]; c = v.mean(0)
    if faces.max() >= len(v):
        pos = {int(u): i for i, u in enumerate(used)}; faces = np.vectorize(pos.get)(faces)
    vv = np.stack([v[:, 2] - c[2], v[:, 0] - c[0], v[:, 1] - c[1]], 1)
    vv = vv / np.linalg.norm(vv, axis=1, keepdims=True) * R + cen
    vv, faces = subdivide(vv, faces); vv, faces = subdivide(vv, faces)
    vv = cen + (vv - cen) / np.linalg.norm(vv - cen, axis=1, keepdims=True) * R
    n = (vv - cen) / R; ang = n[:, 0]
    def ss(a, b, x):
        t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    scl = np.array([0.205, 0.175, 0.135]); pup = np.array([0.006, 0.005, 0.004])
    iris_r = 0.0055; cos_i = np.sqrt(1 - (iris_r / R) ** 2)   # 11mm iris
    pup_r = 0.0021; cos_p = np.sqrt(1 - (pup_r / R) ** 2)     # 4.2mm pupil
    # limbal ring darkening at iris edge
    col = scl[None, :] * (1 - ss(cos_i - 0.035, cos_i + 0.012, ang)[:, None]) + iris_col[None, :] * ss(cos_i - 0.035, cos_i + 0.012, ang)[:, None]
    col = col * (1 - ss(cos_p - 0.015, cos_p + 0.015, ang)[:, None]) + pup[None, :] * ss(cos_p - 0.015, cos_p + 0.015, ang)[:, None]
    out[f"eye_{side}_verts"] = vv.astype(np.float32); out[f"eye_{side}_faces"] = faces.astype(np.int32)
    out[f"eye_{side}_cols"] = col.astype(np.float32); out[f"eye_{side}_center"] = cen.astype(np.float32)
    eyes[side] = {"center": cen, "R": R, "lid_plane": lid_plane}
    report[f"eye_{side}"] = {"center_mm": (cen * 1000).round(1).tolist(), "R_mm": R * 1000,
                             "lid_plane_x_mm": lid_plane * 1000, "apex_recessed_mm": 0.8,
                             "iris_dia_mm": 11.0, "pupil_dia_mm": 4.2,
                             "iris_color_linear": iris_col.tolist(),
                             "moved_from_v2_mm": ((cen - np.array(v2[f"eye_{side}"]["center"])) * 1000).round(1).tolist()}

# aperture almond 29 x 7mm, center 1.5mm below globe center (upper lid covers top iris)
cent = head[V].mean(1); cut = np.zeros(len(tri), bool)
for side in "LR":
    e = eyes[side]; cy, cz = e["center"][1], e["center"][2] - 0.0005
    cut |= (cent[:, 0] > 0.080) & (((cent[:, 1] - cy) / 0.0165) ** 2 + ((cent[:, 2] - cz) / 0.00525) ** 2 < 1.0)
out["head_aperture_cut_tris"] = np.where(cut)[0].astype(np.int32)
report["eye_aperture_cut_tris"] = int(cut.sum()); report["fissure_cut_mm"] = [33.0, 10.5]

# lid drape onto globe offset shell
drape_idx, drape_delta = [], []
for side, s in [("L", 1), ("R", -1)]:
    e = eyes[side]; cen = e["center"]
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

# blink whole-eye symmetric: upper lid rotates about globe center, margin below
# lower fissure; lower lid raises 18% to meet it. Same angle both sides.
for side, s in [("L", 1), ("R", -1)]:
    e = eyes[side]; cen = e["center"]
    m = ((np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.095)
         & (np.abs(head[:, 1] - cen[1]) < 0.017) & (head[:, 2] > cen[2] - 0.002) & (head[:, 2] < cen[2] + 0.010))
    idx = np.where(m)[0]; p = head[idx] - cen
    h = np.clip((head[idx, 2] - cen[2]) / 0.008, 0, 1); theta = -1.08 * (1 - h * 0.22)
    ct, st = np.cos(theta), np.sin(theta); q = p.copy()
    q[:, 0] = ct * p[:, 0] - st * p[:, 2]; q[:, 2] = st * p[:, 0] + ct * p[:, 2]
    rad = np.linalg.norm(q, axis=1, keepdims=True)
    q = q / np.maximum(rad, 1e-9) * np.maximum(rad, R + 0.0010)
    fall = np.exp(-((head[idx, 1] - cen[1]) / 0.017) ** 2) * np.exp(-((head[idx, 2] - cen[2] - 0.001) / 0.005) ** 2)
    out[f"blink_whole_{side}_idx"] = idx.astype(np.int32)
    out[f"blink_whole_{side}_delta"] = (((cen + q) - head[idx]) * np.clip(fall * 1.7, 0, 1)[:, None]).astype(np.float32)
    report[f"blink_{side}_max_travel_mm"] = float(np.linalg.norm(out[f"blink_whole_{side}_delta"], axis=1).max() * 1000)

# lid margin rim sealing aperture edge to globe (thin 0.55mm, skin-dark)
for side in "LR":
    e = eyes[side]; cen = e["center"]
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
            a = i * 8 + j; b = ((i + 1) % 72) * 8 + j; c = ((i + 1) % 72) * 8 + (j + 1) % 8; dd = i * 8 + (j + 1) % 8
            faces.append([a, b, dd]); faces.append([b, c, dd])
    out[f"lid_rim_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_rim_{side}_faces"] = np.array(faces, np.int32)
    out[f"lid_rim_{side}_cols"] = np.tile(np.array([0.085, 0.048, 0.034], np.float32), (len(verts), 1))
    out[f"lid_rim_{side}_loop"] = loop.astype(np.float32)


# inner socket shell: dark cap behind aperture so canthi gaps read shadow, never see-through
for side in "LR":
    e = eyes[side]; cen = e["center"]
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
            a=i*40+j; b=i*40+(j+1)%40; c=(i+1)*40+(j+1)%40; dd=(i+1)*40+j
            faces.append([a,b,dd]); faces.append([b,c,dd])
    out[f"socket_{side}_verts"] = verts.astype(np.float32)
    out[f"socket_{side}_faces"] = np.array(faces, np.int32)
    out[f"socket_{side}_cols"] = np.tile(np.array([0.055,0.032,0.024],np.float32),(len(verts),1))


# blink lid cap: almond shell on globe offset, rotates down to cover fissure
for side in "LR":
    e = eyes[side]; cen = e["center"]
    ny, nz = 25, 9; verts = []
    for iz in range(nz):
        v = iz/(nz-1)  # 0 top .. 1 bottom of cap
        for iy in range(ny):
            u = iy/(ny-1)*2-1
            y = cen[1] + u*0.0175
            ztop = cen[2] + 0.0062*np.sqrt(max(1-u*u,0)) - 0.0008
            z = ztop - v*0.0130*np.sqrt(max(1-u*u*0.85,0.05))
            dy, dz = y-cen[1], z-cen[2]
            x = cen[0] + np.sqrt(max((R+0.0014)**2-dy*dy-dz*dz, 1e-8))
            verts.append([x, y, z])
    verts = np.array(verts); faces = []
    for iz in range(nz-1):
        for iy in range(ny-1):
            a=iz*ny+iy; b=a+1; c=a+ny+1; dd=a+ny
            faces.append([a,b,dd]); faces.append([b,c,dd])
    # skin tone sampled from annulus around eye
    r = np.hypot(head[:,1]-cen[1], head[:,2]-cen[2])
    ann = (r>0.014)&(r<0.022)&(head[:,0]>0.08)
    tone = np.percentile(vc[ann],78,axis=0)*0.95
    out[f"lid_cap_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_cap_{side}_faces"] = np.array(faces, np.int32)
    out[f"lid_cap_{side}_cols"] = np.tile(tone.astype(np.float32),(len(verts),1))

# ---------- expression drivers (measured-anchor, GNM-named) ----------
def band_key(name, mask_fn, delta_fn):
    idx = np.where(mask_fn())[0]
    out[f"expr_{name}_idx"] = idx.astype(np.int32)
    out[f"expr_{name}_delta"] = delta_fn(idx).astype(np.float32)
    report[f"expr_{name}"] = {"verts": int(len(idx)),
                              "max_mm": float(np.linalg.norm(out[f"expr_{name}_delta"], axis=1).max() * 1000)}
for side, s in [("L", 1), ("R", -1)]:
    cen = eyes[side]["center"]
    def brow_mask(cen=cen, s=s):
        return ((np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.09)
                & (np.abs(head[:, 1] - cen[1]) < 0.026) & (head[:, 2] > cen[2] + 0.007) & (head[:, 2] < cen[2] + 0.024))
    def brow_raise(idx, cen=cen):
        w = np.exp(-((head[idx, 1] - cen[1]) / 0.024) ** 2) * np.exp(-((head[idx, 2] - cen[2] - 0.014) / 0.009) ** 2)
        dl = np.zeros((len(idx), 3)); dl[:, 2] = 0.0032 * w; dl[:, 0] = -0.0006 * w; return dl
    def brow_furrow(idx, cen=cen, s=s):
        inner = np.exp(-((head[idx, 1] - (midline_y + s * 0.012)) / 0.016) ** 2)
        w = inner * np.exp(-((head[idx, 2] - cen[2] - 0.012) / 0.009) ** 2)
        dl = np.zeros((len(idx), 3)); dl[:, 2] = -0.0030 * w; dl[:, 1] = -s * 0.0022 * w; dl[:, 0] = 0.0012 * w; return dl
    def squint(idx, cen=cen):
        up = np.exp(-((head[idx, 1] - cen[1]) / 0.016) ** 2) * np.exp(-((head[idx, 2] - cen[2] - 0.003) / 0.004) ** 2)
        lo = np.exp(-((head[idx, 1] - cen[1]) / 0.016) ** 2) * np.exp(-((head[idx, 2] - cen[2] + 0.006) / 0.004) ** 2)
        dl = np.zeros((len(idx), 3)); dl[:, 2] = -0.0024 * up + 0.0012 * lo; return dl
    band_key(f"brow_raise_{side}", brow_mask, brow_raise)
    band_key(f"brow_furrow_{side}", brow_mask, brow_furrow)
    band_key(f"squint_{side}",
             lambda cen=cen, s=s: (np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.09)
             & (np.abs(head[:, 1] - cen[1]) < 0.020) & (head[:, 2] > cen[2] - 0.012) & (head[:, 2] < cen[2] + 0.010),
             squint)
band_key("nose_wrinkle",
         lambda: (head[:, 0] > 0.11) & (np.abs(head[:, 1] - midline_y) < 0.022)
         & (head[:, 2] > nose_tip[2] + 0.012) & (head[:, 2] < nose_tip[2] + 0.045),
         lambda idx: np.stack([np.zeros(len(idx)), np.zeros(len(idx)),
                               0.0022 * np.exp(-((head[idx, 1] - midline_y) / 0.018) ** 2)
                               * np.exp(-((head[idx, 2] - nose_tip[2] - 0.028) / 0.012) ** 2)], 1))

# ---------- mouth line: smooth aperture loop, seal + corner drivers ----------
loop_set = set(mouth_loop)
nbr = collections.defaultdict(list)
for a, b, c in V:
    for u, w_ in [(a, b), (b, c), (c, a)]:
        nbr[int(u)].append(int(w_)); nbr[int(w_)].append(int(u))
smooth = head.copy()
for _ in range(2):
    new = smooth.copy()
    for i in mouth_loop:
        ns = [j for j in nbr[i] if j in loop_set]
        if ns: new[i] = smooth[i] * 0.75 + smooth[ns].mean(0) * 0.25
    smooth = new
out["mouth_loop_idx"] = np.array(mouth_loop, np.int32)
out["mouth_loop_smooth_delta"] = (smooth[mouth_loop] - head[mouth_loop]).astype(np.float32)
report["mouth_loop_smooth_max_mm"] = float(np.linalg.norm(out["mouth_loop_smooth_delta"], axis=1).max() * 1000)
# mouth seal: upper+lower lip band toward mouth line z (for MM/rest seal)
lip_m = (head[:, 0] > 0.105) & (np.abs(head[:, 1] - midline_y) < 0.030) & (np.abs(head[:, 2] - mouth_c[2]) < 0.014)
idx = np.where(lip_m)[0]
w = np.exp(-((head[idx, 2] - mouth_c[2]) / 0.010) ** 2)
dl = np.zeros((len(idx), 3)); dl[:, 2] = (mouth_c[2] - head[idx, 2]) * 0.35 * w
out["expr_mouth_seal_idx"] = idx.astype(np.int32); out["expr_mouth_seal_delta"] = dl.astype(np.float32)
report["expr_mouth_seal"] = {"verts": int(len(idx)), "max_mm": float(np.linalg.norm(dl, axis=1).max() * 1000)}

# teeth de-grit: neighbor-averaged vertex colors for teeth/gums parts
for i in range(2, 6):
    p = d[f"p{i}_basis"].astype(float); c = d[f"p{i}_cols"].astype(float); l = d[f"p{i}_lv"]; t = d[f"p{i}_tri"]
    cc = np.zeros((len(p), 3)); n = np.zeros(len(p)); np.add.at(cc, l, c); np.add.at(n, l, 1); cc /= n[:, None]
    F = l[t]
    for _ in range(2):
        acc = cc.copy(); cnt2 = np.ones(len(p))
        for a, b in [(0, 1), (1, 2), (2, 0)]:
            np.add.at(acc, F[:, a], cc[F[:, b]]); np.add.at(cnt2, F[:, a], 1)
            np.add.at(acc, F[:, b], cc[F[:, a]]); np.add.at(cnt2, F[:, b], 1)
        cc = acc / cnt2[:, None]
    # lift teeth toward clean enamel, keep gums hue
    name = meta["parts"][i]["name"]
    if "TEETH" in name:
        cc = np.clip(cc * 1.25 + np.array([0.03, 0.028, 0.02]), 0, 1)
    out[f"part{i}_cols_smooth"] = cc.astype(np.float32)

# carry v2 GNM sock + tongue keys + wf cheek/nostril/jawline (unchanged seats)
prev = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23/kevin_v3_additions.npz")
for k in prev.files:
    if k.startswith("gnm_sock") or k.startswith("tongue_") or k.startswith("wf_") or k.startswith("uvula_sway"):
        out[k] = prev[k]

# ---------- inpaint residual painted-eye color outside aperture ----------
# Any dark eye-paint vertex in fissure band (below brow z<779.5) inside the
# expanded eye ellipse but NOT cut away gets skin color sampled from below-eye
# skin at same lateral offset. This is the four-eyes kill: painted eye cannot
# read as a second pair. Brow (z>=779.5) untouched.
ov_idx, ov_col = [], []
for side, s in [("L", 1), ("R", -1)]:
    cen = eyes[side]["center"]
    ell = ((head[:,1]-cen[1])/0.0195)**2 + ((head[:,2]-(cen[2]-0.0005))/0.0075)**2
    cand = np.where((ell < 1.0) & (head[:,0] > 0.075) & (head[:,2] < 0.7795)
                    & (vc.max(1) < 0.16))[0]
    # skin reference: below-eye band z 752-762, same side, skin-bright
    ref = np.where((np.sign(head[:,1]-midline_y)==s) & (head[:,0]>0.07)
                   & (head[:,2]>0.752)&(head[:,2]<0.763)&(vc.max(1)>0.22))[0]
    for i in cand:
        # nearest ref by lateral distance
        j = ref[np.argmin(np.abs(head[ref,1]-head[i,1]))]
        ov_idx.append(i); ov_col.append(vc[j]*0.92)  # socket shade slightly darker than cheek
    report[f"inpaint_{side}"] = {"verts": int(len(cand))}
out["head_col_override_idx"] = np.array(sorted(set(ov_idx)), np.int32)
# rebuild colors aligned to sorted unique idx (last wins, same skin either way)
colmap = {}
for i,c in zip(ov_idx, ov_col): colmap[i]=c
out["head_col_override_cols"] = np.array([colmap[i] for i in out["head_col_override_idx"]], np.float32)
report["inpaint_total_verts"] = int(len(out["head_col_override_idx"]))
np.savez_compressed(f"{W}/kevin_v4_additions.npz", **out)
json.dump(report, open(f"{W}/report_v4.json", "w"), indent=1)
print(json.dumps(report, indent=1))
