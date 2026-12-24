"""Kevin blink v7 renderer. Muse Fringe. Smooth-shaded head, parametric
lid sheets always present, smooth rim, continuous tearline fade."""
import sys, numpy as np
sys.path.insert(0, "/home/hatch/workspace/god-molecule-kevin-eyes-v6-dec23")
import render_v6 as R6
add = np.load("/home/hatch/workspace/god-molecule-kevin-blink-v7-dec23/kevin_v7_additions.npz")
R6.add = add; R6.R3.add = add
RADII = np.array([0.014, 0.01525, 0.01275])
head_pose = R6.head_pose; render_z = R6.render_z

def smootherstep(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)

def sheet(side, kind, t):
    a = add[f"lid_sheet_{kind}_{side}_rest"].astype(float)
    b = add[f"lid_sheet_{kind}_{side}_closed"].astype(float)
    e = smootherstep(t)
    v = a * (1 - e) + b * e
    cen = add[f"eye_{side}_center"].astype(float)
    rel = v - cen
    qn = np.sqrt(np.sum((rel / (RADII + 0.0011)) ** 2, 1))
    inside = qn < 1
    rel[inside] /= qn[inside, None]  # chord -> back onto offset ellipsoid, no globe clip
    return cen + rel

_hf = R6.R3.head_faces
_hc = R6.R3.head[_hf].mean(1)
HEAD_CROP = _hf[(_hc[:, 0] > 0.0) & (_hc[:, 2] > 0.63)]  # proof crop only, rig untouched
def face_objects(hp, jaw=0, tongue_key=None, blink=0):
    objs = [(hp, HEAD_CROP, R6.R3.vc, {"smooth": True})]
    for s in "LR":
        objs.append((add[f"eye_{s}_verts"].astype(float), add[f"eye_{s}_faces"],
                     add[f"eye_{s}_cols"].astype(float),
                     {"smooth": True, "spec": 0.65, "shin": 90, "fresnel": 0.18}))
        objs.append((add[f"cornea_{s}_verts"].astype(float), add[f"cornea_{s}_faces"],
                     add[f"cornea_{s}_cols"].astype(float),
                     {"smooth": True, "spec": 1.0, "shin": 260, "fresnel": 0.45,
                      "alpha": 0.05, "env": True, "double": True}))
        for kind in ["upper", "lower"]:
            objs.append((sheet(s, kind, blink), add["lid_sheet_faces"],
                         add[f"lid_sheet_{kind}_{s}_cols"].astype(float),
                         {"smooth": True, "double": True, "spec": 0.12, "shin": 40}))
        # tearline continuous fade, never pops out
        objs.append((add[f"tearline_{s}_verts"].astype(float), add[f"tearline_{s}_faces"],
                     add[f"tearline_{s}_cols"].astype(float),
                     {"smooth": True, "spec": 1.0, "shin": 300, "fresnel": 0.7,
                      "alpha": 0.16 * (1 - smootherstep(blink)), "env": True}))
        objs.append((add[f"socket_{s}_verts"].astype(float), add[f"socket_{s}_faces"],
                     add[f"socket_{s}_cols"].astype(float), {"double": True}))
        # rim: smooth angle-weighted rotation, no hard threshold kink
        rv = add[f"lid_rim_{s}_verts"].astype(float)
        if blink:
            cen = add[f"eye_{s}_center"].astype(float); q = rv - cen
            wgt = smootherstep((q[:, 2] + 0.004) / 0.010)  # upper rim follows, lower stays
            ang = -0.85 * smootherstep(blink) * wgt
            ct, st = np.cos(ang), np.sin(ang); r = q.copy()
            r[:, 0] = ct * q[:, 0] - st * q[:, 2]
            r[:, 2] = st * q[:, 0] + ct * q[:, 2]
            rv = cen + r
        objs.append((rv, add[f"lid_rim_{s}_faces"], add[f"lid_rim_{s}_cols"].astype(float),
                     {"smooth": True}))
    for i in range(2, 7):
        p, f, c = R6.R3.part_data(i, jaw, tongue_key)
        objs.append((p, f, c, {}))
    objs.append((add["gnm_sock_verts"].astype(float), add["gnm_sock_faces"],
                 add["gnm_sock_cols"].astype(float), {}))
    org = R6.R3.org
    for name in ["soft_palate", "uvula", "pharynx"]:
        if f"{name}_verts" in org.files:
            objs.append((org[f"{name}_verts"].astype(float), org[f"{name}_faces"],
                         org[f"{name}_cols"].astype(float), {}))
    return objs
