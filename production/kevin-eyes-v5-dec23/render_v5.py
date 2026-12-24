"""Kevin eyes v5 renderer: v4 pose/object builders, v5 additions (R11 globe,
cornea, tearline), smooth-normal wet specular + fresnel reflection shading
for eye objects, z-buffer. Mouth objects unchanged from v4."""
import sys, math, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-seated-dec23")
import render_v3 as R3
add = np.load("/home/hatch/workspace/god-molecule-kevin-eyes-v5-dec23/kevin_v5_additions.npz")
R3.add = add
cut = set(add["head_aperture_cut_tris"].tolist())
R3.head_faces = np.array([R3.V[i] for i in range(len(R3.tri)) if i not in cut])
vc = R3.vc.copy()
vc[add["head_col_override_idx"]] = add["head_col_override_cols"].astype(float)
R3.vc = vc
head_pose = R3.head_pose; head = R3.head; V = R3.V
from PIL import Image

LIGHT = R3.LIGHT; LIGHT2 = R3.LIGHT2

def vertex_normals(verts, faces):
    n = np.zeros_like(verts)
    tv = verts[faces]
    fn = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0])
    for k in range(3):
        np.add.at(n, faces[:, k], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(ln, 1e-12)

def face_objects(hp, jaw=0, tongue_key=None, blink=0):
    """Like R3.face_objects but eye/cornea/tearline carry material opts."""
    objs = [(hp, R3.head_faces, R3.vc, {})]
    for s in "LR":
        objs.append((add[f"eye_{s}_verts"].astype(float), add[f"eye_{s}_faces"],
                     add[f"eye_{s}_cols"].astype(float),
                     {"smooth": True, "spec": 0.65, "shin": 90, "fresnel": 0.35}))
        objs.append((add[f"cornea_{s}_verts"].astype(float), add[f"cornea_{s}_faces"],
                     add[f"cornea_{s}_cols"].astype(float),
                     {"smooth": True, "spec": 1.0, "shin": 260, "fresnel": 0.45,
                      "alpha": 0.05, "env": True, "double": True}))
        if blink < 0.6:
            objs.append((add[f"tearline_{s}_verts"].astype(float), add[f"tearline_{s}_faces"],
                         add[f"tearline_{s}_cols"].astype(float),
                         {"smooth": True, "spec": 1.0, "shin": 300, "fresnel": 0.7,
                          "alpha": 0.16, "env": True}))
        if blink > 0.02:
            cen = add[f"eye_{s}_center"].astype(float); cv_ = add[f"lid_cap_{s}_verts"].astype(float)
            q = cv_ - cen; th = 0.58 - 0.78 * blink; ct, st = np.cos(th), np.sin(th); rr = q.copy()
            rr[:, 0] = ct*q[:, 0] - st*q[:, 2]; rr[:, 2] = st*q[:, 0] + ct*q[:, 2]
            objs.append((cen + rr, add[f"lid_cap_{s}_faces"], add[f"lid_cap_{s}_cols"].astype(float),
                         {"double": True}))
        objs.append((add[f"socket_{s}_verts"].astype(float), add[f"socket_{s}_faces"],
                     add[f"socket_{s}_cols"].astype(float), {"double": True}))
        rv = add[f"lid_rim_{s}_verts"].astype(float)
        if blink:
            cen = add[f"eye_{s}_center"].astype(float); q = rv - cen
            th = -1.08 * blink; ct, st = np.cos(th), np.sin(th); r = q.copy()
            upper = rv[:, 2] > cen[2] - 0.0015
            r[upper, 0] = ct * q[upper, 0] - st * q[upper, 2]
            r[upper, 2] = st * q[upper, 0] + ct * q[upper, 2]
            rv = cen + r
        objs.append((rv, add[f"lid_rim_{s}_faces"], add[f"lid_rim_{s}_cols"].astype(float), {}))
    for i in range(2, 7):
        p, f, c = R3.part_data(i, jaw, tongue_key)
        objs.append((p, f, c, {}))
    objs.append((add["gnm_sock_verts"].astype(float), add["gnm_sock_faces"],
                 add["gnm_sock_cols"].astype(float), {}))
    org = R3.org
    for name in ["soft_palate", "uvula", "pharynx"]:
        if f"{name}_verts" in org.files:
            objs.append((org[f"{name}_verts"].astype(float), org[f"{name}_faces"],
                         org[f"{name}_cols"].astype(float), {}))
    return objs

def render_z(objects, cam_pos, center, size=(900, 620), fov_deg=26, bg=(38, 42, 54)):
    Wd, Ht = size; cam = np.array(cam_pos, float); ctr = np.array(center, float)
    fwd = ctr - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    focal = (Ht / 2) / math.tan(math.radians(fov_deg / 2))
    img = np.tile(np.array(bg, float) / 255.0, (Ht, Wd, 1)); zbuf = np.full((Ht, Wd), 1e9)
    # opaque first (z-buffer), then transparent sorted far->near, no z write
    opaque = [o for o in objects if not o[3].get("alpha")]
    transp = [o for o in objects if o[3].get("alpha")]
    for obj in opaque + transp:
        verts, faces, c, opts = obj
        alpha = opts.get("alpha", 0)
        rel = verts - cam; depth = rel @ fwd
        sx = Wd / 2 + focal * (rel @ right) / np.maximum(depth, 1e-6)
        sy = Ht / 2 - focal * (rel @ up) / np.maximum(depth, 1e-6)
        tv = verts[faces]
        fn = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0])
        ln = np.linalg.norm(fn, axis=1, keepdims=True); fn = fn / np.maximum(ln, 1e-12)
        view = cam - tv.mean(1); view /= np.linalg.norm(view, axis=1, keepdims=True)
        facing = np.einsum("ij,ij->i", fn, view)
        dmean = depth[faces].mean(1)
        xs_all, ys_all = sx[faces], sy[faces]
        on = (xs_all.max(1) >= 0) & (xs_all.min(1) < Wd) & (ys_all.max(1) >= 0) & (ys_all.min(1) < Ht)
        order = np.argsort(-dmean[on]); order = np.where(on)[0][order]
        vn = opts.get("_vn")
        if vn is None and opts.get("smooth"):
            vn = vertex_normals(verts, faces); opts["_vn"] = vn
        for i in order:
            if dmean[i] <= 0.02: continue
            if facing[i] < -0.15 and not opts.get("double"): continue
            f = faces[i]; xs = sx[f]; ys = sy[f]; ds = depth[f]
            x0, x1 = int(max(0, math.floor(xs.min()))), int(min(Wd - 1, math.ceil(xs.max())))
            y0, y1 = int(max(0, math.floor(ys.min()))), int(min(Ht - 1, math.ceil(ys.max())))
            if x1 < x0 or y1 < y0: continue
            yy, xx = np.mgrid[y0:y1+1, x0:x1+1]
            den = (ys[1]-ys[2])*(xs[0]-xs[2]) + (xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(den) < 1e-9: continue
            a = ((ys[1]-ys[2])*(xx-xs[2]) + (xs[2]-xs[1])*(yy-ys[2])) / den
            b = ((ys[2]-ys[0])*(xx-xs[2]) + (xs[0]-xs[2])*(yy-ys[2])) / den
            g = 1 - a - b; m = (a >= -0.001) & (b >= -0.001) & (g >= -0.001)
            if not m.any(): continue
            z = a*ds[0] + b*ds[1] + g*ds[2]
            sub = zbuf[y0:y1+1, x0:x1+1]
            hit = m & (z < sub + (0.004 if alpha else 0))
            if not hit.any(): continue
            if vn is not None:
                nrm = a[..., None]*vn[f[0]] + b[..., None]*vn[f[1]] + g[..., None]*vn[f[2]]
                nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-12)
                alb = a[..., None]*c[f[0]] + b[..., None]*c[f[1]] + g[..., None]*c[f[2]]
                # per-pixel view dir approx from camera to tri centroid
                vw = view[i]
                if np.dot(fn[i], vw) < 0: nrm = -nrm
                dif = 0.34 + 0.78*np.clip(nrm @ LIGHT, 0, 1) + 0.22*np.clip(nrm @ LIGHT2, 0, 1)
                col = (np.clip(alb, 0, 1) ** 0.48) * dif[..., None]
                hv = LIGHT + vw; hv /= np.linalg.norm(hv)
                spec = opts.get("spec", 0) * np.clip(nrm @ hv, 0, 1) ** opts.get("shin", 60)
                hv2 = LIGHT2 + vw; hv2 /= np.linalg.norm(hv2)
                spec = spec + 0.35 * opts.get("spec", 0) * np.clip(nrm @ hv2, 0, 1) ** (opts.get("shin", 60) // 2)
                fres = opts.get("fresnel", 0) * (1 - np.clip(nrm @ vw, 0, 1)) ** 3
                addterm = spec[..., None].copy()
                if opts.get("env"):
                    refl = 2 * (nrm @ vw)[..., None] * nrm - vw
                    sky = np.clip(0.55 + 0.75 * refl[..., 2:3], 0.05, 1.0)
                    addterm = addterm + fres[..., None] * sky * np.array([0.55, 0.62, 0.72])
                else:
                    addterm = addterm + fres[..., None] * np.array([0.55, 0.65, 0.8])
                if not alpha:
                    col = col + addterm
            else:
                nrm = fn[i] if facing[i] >= 0 else -fn[i]
                shade = 0.34 + 0.78*np.clip(nrm @ LIGHT, 0, 1) + 0.22*np.clip(nrm @ LIGHT2, 0, 1)
                col = np.tile(np.clip((c[f].mean(0) ** 0.48) * shade, 0, 1), (y1-y0+1, x1-x0+1, 1))
            patch = img[y0:y1+1, x0:x1+1]
            if alpha:
                # fresnel-weighted alpha: grazing = more reflective/opaque
                av = alpha + 0.35 * np.clip(fres, 0, 1) if vn is not None else np.full(hit.shape, alpha)
                patch[hit] = patch[hit] * (1 - av[hit][:, None]) + np.clip(col, 0, 1)[hit] * av[hit][:, None] + np.clip(addterm, 0, 1)[hit]
            else:
                sub[hit] = z[hit]
                patch[hit] = np.clip(col, 0, 1)[hit]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), zbuf
