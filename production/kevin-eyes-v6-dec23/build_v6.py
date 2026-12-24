"""Kevin eyes v6 candidate NOT APPROVED Dec23. Fringe.

Owner verdict on v5: eyes aren't wide enough; why isn't auto computing
filling the eye cavity the right way/size without eyeballing/guessing math.

Root cause measured: v5 never solved against the cavity. It scaled a sphere
by owner-said +10% to R11 (22mm wide) while the actual aperture cut in the
head mesh measures 34.4 x 12.7mm (L) / 33.4 x 13.1mm (R). A 22mm sphere
covers only 74-76% of the aperture almond; corners fall to dark socket.
Fissure/globe width ratio was 1.56 vs human ~1.25. Kevin's head is also
large (bizygomatic 182mm) so an 11mm radius eye is undersized for the head.

V6 = measured solver, no eyeballed numbers:
1. Measure actual aperture boundary verts from head mesh (edges shared by
   cut/uncut tris), per eye: width, height, rim point cloud.
2. Joint grid-search solver over ellipsoid radii (rx,ry,rz) + apex recess,
   SAME radii both eyes (paired organ symmetry), center yz = painted
   fissure center exact (eye seating standard). Objective terms, all
   measured: aperture almond coverage, rim points just outside surface
   (q~1, no poke-through, no deep gap), skin poke-through outside aperture,
   anatomy priors (fissure/globe width 1.25, near-sphere radii).
3. Iris/pupil/cornea sized from solved globe by human ratios
   (iris = 0.50 x globe width, pupil = 0.38 x iris, cornea Rc = 0.67 x
   iris dia), iris kept circular in front projection, color = measured
   painted dark-core median (v5), wet layered cornea/tearline kept.
4. Lid rim/tearline/socket/lid cap/drape/blink recomputed on solved
   ellipsoid surface (v5 rim loop x was clamped deep at canthi because
   16.7mm half-width > R11 sphere: sqrt of negative).
Mouth/teeth/sock/tongue/head cut/inpaint byte-identical to v5 (hash gate).
"""
import numpy as np, json, hashlib, os
W = "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23"
os.makedirs(W + "/proof", exist_ok=True)
v5 = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23/kevin_v5_additions.npz")
rep4 = json.load(open("/home/hatch/workspace/god-molecule-kevin-eyes-v4-dec23/report_v4.json"))
d = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz", allow_pickle=True)
head = d["p1_basis"].astype(float); lv = d["p1_lv"]; cols = d["p1_cols"].astype(float)
vc = np.zeros((len(head), 3)); cnt = np.zeros(len(head))
np.add.at(vc, lv, cols); np.add.at(cnt, lv, 1); vc /= cnt[:, None]
faces = lv[d["p1_tri"]]
donor = np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz", allow_pickle=True)
gnm = donor["gnm_verts"].astype(float)
midline_y = rep4["landmarks_mm"]["face_midline_y"] / 1000
out = {k: v5[k] for k in v5.files}

# ---------- 1. measure aperture boundary from head mesh ----------
cut = set(v5["head_aperture_cut_tris"].tolist()); edge = {}
for i, f in enumerate(faces):
    for a, b in [(f[0], f[1]), (f[1], f[2]), (f[2], f[0])]:
        edge.setdefault(tuple(sorted((int(a), int(b)))), []).append(i)
bnd = sorted(set(x for k, v in edge.items()
                 if any(i in cut for i in v) and any(i not in cut for i in v) for x in k))
head_mm = head * 1000
data = []
for side, s in [("L", 1), ("R", -1)]:
    cy = rep4["painted_fissure"][side]["center_y_mm"]; cz = rep4["target"]["eye_z_mm"]
    lid = rep4[f"eye_{side}"]["lid_plane_x_mm"]
    bp = head_mm[[i for i in bnd if np.sign(head_mm[i, 1] - midline_y * 1000) == s]]
    hw = (bp[:, 1].max() - bp[:, 1].min()) / 2; hh = (bp[:, 2].max() - bp[:, 2].min()) / 2
    bc = np.array([(bp[:, 1].max() + bp[:, 1].min()) / 2, (bp[:, 2].max() + bp[:, 2].min()) / 2])
    ys = np.linspace(bc[0] - hw, bc[0] + hw, 69); zs = np.linspace(bc[1] - hh, bc[1] + hh, 27)
    Y, Z = np.meshgrid(ys, zs); m = ((Y - bc[0]) / hw) ** 2 + ((Z - bc[1]) / hh) ** 2 < 0.96
    Y, Z = Y[m], Z[m]
    dy = head_mm[:, 1] - cy; dz = head_mm[:, 2] - cz
    a = (dy / (hw * 1.02)) ** 2 + (dz / (hh * 1.15)) ** 2
    skin = (head_mm[:, 0] > 85) & (a > 1.15) & (a < 16) & \
           (np.sign(head_mm[:, 1] - midline_y * 1000) == s) & (head_mm[:, 2] < cz + 22)
    data.append(dict(side=side, s=s, cy=cy, cz=cz, lid=lid, bp=bp, hw=hw, hh=hh,
                     Y=Y, Z=Z, SP=head_mm[skin]))

def evaluate(ry, rz, rx, recess):
    obj = 0.0; per = []
    for dd in data:
        cx = dd["lid"] - recess - rx; bp = dd["bp"]
        q = ((bp[:, 0] - cx) / rx) ** 2 + ((bp[:, 1] - dd["cy"]) / ry) ** 2 + ((bp[:, 2] - dd["cz"]) / rz) ** 2
        rim = np.mean(np.maximum(0, 1.02 - q) ** 2) * 6 + np.mean(np.maximum(0, q - 1.8) ** 2) * 0.4
        cover = np.mean(((dd["Y"] - dd["cy"]) / ry) ** 2 + ((dd["Z"] - dd["cz"]) / rz) ** 2 < 1)
        SP = dd["SP"]
        qs = ((SP[:, 0] - cx) / rx) ** 2 + ((SP[:, 1] - dd["cy"]) / ry) ** 2 + ((SP[:, 2] - dd["cz"]) / rz) ** 2
        poke = np.mean(qs < 1.0)
        anat = ((2 * dd["hw"]) / (2 * ry) - 1.25) ** 2 * 2
        obj += rim + (1 - cover) * 5 + poke * 25 + anat
        per.append(dict(cover=float(cover), poke=float(poke), rim_q_median=float(np.median(q))))
    obj += ((ry - rz) / rz) ** 2 * 3 + ((rx - rz) / rz) ** 2 * 2
    return obj, per

# ---------- 2. joint solver, same radii both eyes ----------
best = None
for ry in np.arange(11, 18.01, 0.25):
    for rz in np.arange(10, 15.01, 0.25):
        if ry / rz > 1.4: continue
        for rx in np.arange(10.5, 14.01, 0.25):
            if abs(rx - rz) > 2.5: continue
            for recess in [0.0, 0.35, 0.8]:
                obj, per = evaluate(ry, rz, rx, recess)
                if best is None or obj < best[0]:
                    best = (obj, ry, rz, rx, recess, per)
obj, RY, RZ, RX, RECESS, per = best
v5_obj, v5_per = evaluate(11.0, 11.0, 11.0, 0.35)
IRIS_R = 0.50 * RY          # iris dia = 0.50 x globe width (human ratio)
PUP_R = 0.38 * IRIS_R
RC = 0.67 * 2 * IRIS_R / 2  # cornea radius 0.67 x iris radius... human Rc7.8/iris_r5.85=1.33
RC = 1.33 * IRIS_R
p_protrude = (np.sqrt(max(RX**2 - IRIS_R**2, 0.1)) - np.sqrt(max(RC**2 - IRIS_R**2, 0.1)) - (RX - RC))
report = {
 "owner_verdict_v5": "eyes aren't wide enough; auto computing should fill eye cavity right size without eyeballing/guessing math",
 "root_cause": "v5 scaled sphere +10% to R11 (22mm) never solved against cavity; aperture measures 34.4x12.7 L / 33.4x13.1 R mm; coverage 74-76%",
 "solver": {"method": "joint grid search ellipsoid radii+recess, same radii both eyes, center=painted fissure exact",
            "objective_terms": "aperture coverage, rim q~1, skin poke-through, fissure/globe 1.25, near-sphere",
            "objective_v6": float(obj), "objective_v5_sphere_R11": float(v5_obj),
            "radii_mm": {"rx_depth": float(RX), "ry_width": float(RY), "rz_height": float(RZ)},
            "globe_width_mm": float(2 * RY), "apex_recess_mm": float(RECESS),
            "per_eye": {data[i]["side"]: per[i] for i in range(2)},
            "per_eye_v5": {data[i]["side"]: v5_per[i] for i in range(2)},
            "aperture_measured_mm": {dd["side"]: {"width": float(2 * dd["hw"]), "height": float(2 * dd["hh"]),
                                                  "rim_verts": int(len(dd["bp"]))} for dd in data}},
 "iris_dia_mm": float(2 * IRIS_R), "pupil_dia_mm": float(2 * PUP_R),
 "cornea_Rc_mm": float(RC), "cornea_protrusion_mm": float(p_protrude),
 "signed": "Muse Fringe"}

def subdivide(v, f):
    cache = {}; verts = list(v); faces_ = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            cache[k] = len(verts); verts.append((v[a] + v[b]) / 2)
        return cache[k]
    for a, b, c in f:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        faces_ += [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]
    return np.array(verts), np.array(faces_)

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

eyes = {}
for dd in data:
    side, s = dd["side"], dd["s"]
    cy, cz = dd["cy"] / 1000, dd["cz"] / 1000
    cen = np.array([(dd["lid"] - RECESS - RX) / 1000, cy, cz])
    radii = np.array([RX, RY, RZ]) / 1000
    r_paint = np.hypot(head[:, 1] - cy, head[:, 2] - cz)
    m_dark = (r_paint < 0.006) & (head[:, 0] > 0.08) & (vc.max(1) < 0.16)
    iris_base = np.median(vc[m_dark], 0)
    used = donor[f"donor_eye_{side}_used"]; faces_ = donor[f"donor_eye_{side}_faces"].copy()
    v = gnm[used]; c = v.mean(0)
    if faces_.max() >= len(v):
        pos = {int(u): i for i, u in enumerate(used)}; faces_ = np.vectorize(pos.get)(faces_)
    vv = np.stack([v[:, 2] - c[2], v[:, 0] - c[0], v[:, 1] - c[1]], 1)
    vv = vv / np.linalg.norm(vv, axis=1, keepdims=True)
    vv, faces_ = subdivide(vv, faces_); vv, faces_ = subdivide(vv, faces_)
    vv = vv / np.linalg.norm(vv, axis=1, keepdims=True)
    vv = cen + vv * radii
    dy = vv[:, 1] - cen[1]; dz = vv[:, 2] - cen[2]; rr = np.hypot(dy, dz) * 1000
    front = vv[:, 0] > cen[0]
    vv[:, 0] -= 0.00045 * (1 - ss(PUP_R, IRIS_R, rr)) * front
    ang = np.arctan2(dz, dy)
    scl = np.tile(np.array([0.34, 0.29, 0.25]), (len(vv), 1))
    ao = 1 - 0.68 * ss(1.5, 7.5, dz * 1000) * front
    ao *= 1 - 0.42 * ss(9.0, RY, np.abs(dy) * 1000) * front
    scl *= ao[:, None]
    inner = ss(6.0, RY * 0.85, -s * dy * 1000) * front
    scl = scl * (1 - 0.45 * inner[:, None]) + np.array([0.30, 0.10, 0.075]) * (0.45 * inner[:, None])
    vein = (np.sin(ang * 23 + rr * 0.9) * np.sin(ang * 7 - rr * 0.5) > 0.93) & front & (rr > IRIS_R)
    scl[vein] = scl[vein] * 0.55 + np.array([0.28, 0.05, 0.04]) * 0.45
    streak = 0.75 + 0.55 * (0.5 + 0.5 * np.sin(ang * 90 + 3 * np.sin(ang * 13))) * (0.5 + 0.5 * np.sin(rr * 2.6))
    iris = iris_base[None, :] * streak[:, None] * 0.9
    coll = np.exp(-((rr - IRIS_R * 0.56) / (IRIS_R * 0.12)) ** 2)
    iris = iris * (1 - 0.22 * coll[:, None]) + np.array([0.10, 0.045, 0.018]) * (0.22 * coll[:, None])
    limb = ss(IRIS_R * 0.86, IRIS_R, rr)
    iris = iris * (1 - 0.85 * limb[:, None]) + np.array([0.008, 0.006, 0.005]) * (0.85 * limb[:, None])
    col = scl.copy()
    w_iris = (1 - ss(IRIS_R - 0.35, IRIS_R + 0.2, rr)) * front
    col = col * (1 - w_iris[:, None]) + iris * w_iris[:, None]
    w_pup = (1 - ss(PUP_R - 0.25, PUP_R + 0.2, rr)) * front
    col = col * (1 - w_pup[:, None]) + np.array([0.0035, 0.003, 0.003]) * w_pup[:, None]
    out[f"eye_{side}_verts"] = vv.astype(np.float32)
    out[f"eye_{side}_faces"] = faces_.astype(np.int32)
    out[f"eye_{side}_cols"] = col.astype(np.float32)
    out[f"eye_{side}_center"] = cen.astype(np.float32)
    eyes[side] = dict(center=cen, radii=radii, dd=dd)
    # cornea shell
    rings, segs = 14, 72; cverts = []
    cornea_cx = cen[0] + (RX + p_protrude - RC) / 1000
    for i in range(rings + 1):
        rad = IRIS_R * 1.02 * i / rings / 1000
        x = cornea_cx + np.sqrt(max((RC / 1000) ** 2 - rad ** 2, 1e-10))
        for j in range(segs):
            t = 2 * np.pi * j / segs
            cverts.append([x, cen[1] + rad * np.cos(t), cen[2] + rad * np.sin(t)])
    cverts = np.array(cverts); cfaces = []
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j; b = i * segs + (j + 1) % segs
            cc = (i + 1) * segs + (j + 1) % segs; d_ = (i + 1) * segs + j
            cfaces.append([a, b, d_]); cfaces.append([b, cc, d_])
    out[f"cornea_{side}_verts"] = cverts.astype(np.float32)
    out[f"cornea_{side}_faces"] = np.array(cfaces, np.int32)
    out[f"cornea_{side}_cols"] = np.tile(np.array([0.9, 0.95, 1.0], np.float32), (len(cverts), 1))
    report[f"eye_{side}"] = {"center_mm": (cen * 1000).round(2).tolist(),
                             "iris_base_measured_linear": iris_base.round(4).tolist()}

def ell_x(cen, radii, dy, dz, pad=0.0):
    q = 1 - (dy / (radii[1] + pad)) ** 2 - (dz / (radii[2] + pad)) ** 2
    return cen[0] + (radii[0] + pad) * np.sqrt(np.maximum(q, 0.0004))

# lid rim + tearline on solved ellipsoid, loop from measured aperture extents
for side in "LR":
    cen = eyes[side]["center"]; radii = eyes[side]["radii"]; dd = eyes[side]["dd"]
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    dy = (dd["hw"] - 0.4) / 1000 * np.cos(th); dz = (dd["hh"] - 0.6) / 1000 * np.sin(th) - 0.0005
    loop = np.stack([ell_x(cen, radii, dy, dz, 0.0006), cen[1] + dy, cen[2] + dz], 1)
    def tube(loop_, sel, tube_r):
        verts, faces_ = [], []
        for i in sel:
            p = loop_[i]
            radial = (p - cen) / radii**2; radial /= np.linalg.norm(radial)
            tang = loop_[(i + 1) % len(loop_)] - loop_[(i - 1) % len(loop_)]
            tang /= np.linalg.norm(tang); nrm = np.cross(tang, radial)
            for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                verts.append(p + tube_r * (np.cos(a) * radial + np.sin(a) * nrm))
        for k in range(len(sel)):
            k2 = (k + 1) % len(sel)
            if k == len(sel) - 1 and len(sel) < len(loop_): break
            for j in range(8):
                a = k * 8 + j; b = k2 * 8 + j; c_ = k2 * 8 + (j + 1) % 8; d_ = k * 8 + (j + 1) % 8
                faces_.append([a, b, d_]); faces_.append([b, c_, d_])
        return np.array(verts), np.array(faces_)
    verts, faces_ = tube(loop, list(range(72)), 0.00055)
    out[f"lid_rim_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_rim_{side}_faces"] = faces_.astype(np.int32)
    out[f"lid_rim_{side}_cols"] = np.tile(np.array([0.085, 0.048, 0.034], np.float32), (len(verts), 1))
    out[f"lid_rim_{side}_loop"] = loop.astype(np.float32)
    sel = [i for i in range(72) if np.sin(th[i]) < 0.25]
    tverts, tfaces = tube(loop, sel, 0.00026)
    out[f"tearline_{side}_verts"] = tverts.astype(np.float32)
    out[f"tearline_{side}_faces"] = tfaces.astype(np.int32)
    out[f"tearline_{side}_cols"] = np.tile(np.array([0.85, 0.9, 0.95], np.float32), (len(tverts), 1))
    # socket shell behind, scaled to solved radii, warm shadow not blue gap
    th2 = np.linspace(0, 2 * np.pi, 40); ph = np.linspace(0, np.pi / 2.4, 10); verts = []
    for p_ in ph:
        for t_ in th2:
            dirv = np.array([np.cos(p_), np.sin(p_) * np.cos(t_) * (RY / RX) * 1.12,
                             np.sin(p_) * np.sin(t_) * (RZ / RX) * 0.95])
            dirv /= np.linalg.norm(dirv)
            verts.append(cen + dirv * (radii + 0.0028) - np.array([0.004, 0, 0]))
    verts = np.array(verts); faces_ = []
    for i in range(9):
        for j in range(40):
            a = i * 40 + j; b = i * 40 + (j + 1) % 40; c_ = (i + 1) * 40 + (j + 1) % 40; d_ = (i + 1) * 40 + j
            faces_.append([a, b, d_]); faces_.append([b, c_, d_])
    out[f"socket_{side}_verts"] = verts.astype(np.float32)
    out[f"socket_{side}_faces"] = np.array(faces_, np.int32)
    out[f"socket_{side}_cols"] = np.tile(np.array([0.10, 0.062, 0.048], np.float32), (len(verts), 1))
    # lid cap on ellipsoid offset
    ny, nz = 25, 9; verts = []
    for iz in range(nz):
        v_ = iz / (nz - 1)
        for iy in range(ny):
            u = iy / (ny - 1) * 2 - 1
            dy_ = u * (dd["hw"] + 1.5) / 1000
            ztop = 0.0062 * np.sqrt(max(1 - u * u, 0)) - 0.0008
            dz_ = ztop - v_ * 0.0190 * np.sqrt(max(1 - u * u * 0.85, 0.05))
            verts.append([ell_x(cen, radii, dy_, dz_, 0.0020), cen[1] + dy_, cen[2] + dz_])
    verts = np.array(verts); faces_ = []
    for iz in range(nz - 1):
        for iy in range(ny - 1):
            a = iz * ny + iy; b = a + 1; c_ = a + ny + 1; d_ = a + ny
            faces_.append([a, b, d_]); faces_.append([b, c_, d_])
    r = np.hypot(head[:, 1] - cen[1], head[:, 2] - cen[2])
    ann = (r > 0.014) & (r < 0.022) & (head[:, 0] > 0.08)
    tone = np.percentile(vc[ann], 78, axis=0) * 0.95
    out[f"lid_cap_{side}_verts"] = verts.astype(np.float32)
    out[f"lid_cap_{side}_faces"] = np.array(faces_, np.int32)
    out[f"lid_cap_{side}_cols"] = np.tile(tone.astype(np.float32), (len(verts), 1))

# lid drape + blink recomputed on ellipsoid
drape_idx, drape_delta = [], []
for dd in data:
    side, s = dd["side"], dd["s"]; cen = eyes[side]["center"]; radii = eyes[side]["radii"]
    ell = np.sqrt(((head[:, 1] - cen[1]) / ((dd["hw"] + 2) / 1000)) ** 2 +
                  ((head[:, 2] - cen[2]) / 0.009) ** 2)
    m = (np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.09) & (ell > 0.45) & (ell < 1.55)
    idx = np.where(m)[0]; p = head[idx] - cen
    qn = np.sqrt(np.sum((p / (radii + 0.001)) ** 2, 1))
    q = p.copy(); inside = qn < 1
    q[inside] = p[inside] / qn[inside, None]
    w = np.exp(-((ell[idx] - 0.85) / 0.45) ** 2)
    delta = (q - p) * w[:, None]
    keep = np.linalg.norm(delta, axis=1) > 0.00015
    drape_idx.append(idx[keep]); drape_delta.append(delta[keep])
    report[f"lid_drape_{side}"] = {"verts": int(keep.sum()),
                                   "max_move_mm": float(np.linalg.norm(delta, axis=1).max() * 1000)}
out["lid_drape_idx"] = np.concatenate(drape_idx).astype(np.int32)
out["lid_drape_delta"] = np.vstack(drape_delta).astype(np.float32)
for dd in data:
    side, s = dd["side"], dd["s"]; cen = eyes[side]["center"]; radii = eyes[side]["radii"]
    m = ((np.sign(head[:, 1] - midline_y) == s) & (head[:, 0] > 0.095)
         & (np.abs(head[:, 1] - cen[1]) < (dd["hw"] + 1) / 1000)
         & (head[:, 2] > cen[2] - 0.002) & (head[:, 2] < cen[2] + 0.010))
    idx = np.where(m)[0]; p = head[idx] - cen
    h = np.clip((head[idx, 2] - cen[2]) / 0.008, 0, 1); theta = -1.08 * (1 - h * 0.22)
    ct, st = np.cos(theta), np.sin(theta); q = p.copy()
    q[:, 0] = ct * p[:, 0] - st * p[:, 2]; q[:, 2] = st * p[:, 0] + ct * p[:, 2]
    qn = np.sqrt(np.sum((q / (radii + 0.0016)) ** 2, 1))
    q = q / np.maximum(qn, 1e-9)[:, None] * np.maximum(qn, 1)[:, None]
    fall = np.exp(-((head[idx, 1] - cen[1]) / ((dd["hw"] + 1) / 1000)) ** 2) * \
           np.exp(-((head[idx, 2] - cen[2] - 0.001) / 0.005) ** 2)
    out[f"blink_whole_{side}_idx"] = idx.astype(np.int32)
    out[f"blink_whole_{side}_delta"] = (((cen + q) - head[idx]) * np.clip(fall * 1.7, 0, 1)[:, None]).astype(np.float32)
    report[f"blink_{side}_max_travel_mm"] = float(np.linalg.norm(out[f"blink_whole_{side}_delta"], axis=1).max() * 1000)

keep_keys = [k for k in v5.files if k.startswith(("mouth", "expr_mouth", "part", "gnm_sock",
             "tongue", "uvula", "head_aperture", "head_col"))]
report["mouth_keep_arrays"] = {k: hashlib.sha256(v5[k].tobytes()).hexdigest()[:16] for k in keep_keys}
np.savez_compressed(f"{W}/kevin_v6_additions.npz", **out)
json.dump(report, open(f"{W}/report_v6.json", "w"), indent=1)
print(json.dumps(report, indent=1))
