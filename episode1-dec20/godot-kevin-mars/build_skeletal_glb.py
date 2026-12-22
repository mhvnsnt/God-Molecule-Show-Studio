"""Export REAL skeletal (skinned + morph targets) GLBs for Kevin and Mars
from static_v6_approved ONLY (approved Dec 20, only Kevin rig; Mars rig 0
floating head, no body). Carries approved skin weights (top-4 renormalised
after cluster decimation), bone hierarchy + inverse bind matrices, and
shape keys (Kevin blink/visemes/smile, Mars blink/visemes/smile/tongue)
as glTF morph targets. No procedural substitute: geometry, weights, keys
and rest pose are the approved static's own data, decimated for llvmpipe.

Blender coords (x front, y lateral, z up) -> Godot (Xg=-Yb, Yg=Zb, Zg=-Xb),
proper rotation M. Bone globals/IBM conjugated by M so skinning is exact.
"""
import numpy as np, json, os, struct, math

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(ROOT, "project", "assets")
os.makedirs(PROJ, exist_ok=True)
D = "/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved"
W = "/home/hatch/workspace/god-molecule-promo-redo/work"

data = open(D + "/skin.bin", "rb").read()
NV, NB, nk, nparts, nw, nkidx, nkv = np.frombuffer(data, np.int32, 7)
off = 28
basis = np.frombuffer(data, np.float32, NV*3, off).reshape(NV, 3).astype(np.float64); off += NV*12
vn = np.frombuffer(data, np.float32, NV*3, off).reshape(NV, 3).astype(np.float64); off += NV*12
woff = np.frombuffer(data, np.int32, NV+1, off); off += (NV+1)*4
wbone = np.frombuffer(data, np.uint8, nw, off).astype(np.int64); off += nw + (4-nw % 4) % 4
wval = np.frombuffer(data, np.float32, nw, off).astype(np.float64); off += nw*4
parts = []
for i in range(nparts):
    p = np.frombuffer(data, np.int32, 4, off); off += 80
    parts.append(tuple(int(x) for x in p))  # vstart, vend, parent_bone, rig_id
keyhdr = np.frombuffer(data, np.int32, nk*4, off).reshape(nk, 4); off += nk*16
kidx = np.frombuffer(data, np.int32, nkidx, off); off += nkidx*4
kdelta = np.frombuffer(data, np.float32, nkidx*3, off).reshape(-1, 3).astype(np.float64); off += nkidx*12
rest_inv = np.frombuffer(data, np.float32, NB*16, off).reshape(NB, 4, 4).astype(np.float64)
tri = np.fromfile(D + "/tri.bin", np.int32).reshape(-1, 3)
lv = np.fromfile(D + "/lv.bin", np.int32)
cols = np.fromfile(D + "/cols.bin", np.float32).reshape(-1, 3).astype(np.float64)
vc = np.zeros((NV, 3))
for c in range(3):
    vc[:, c] = np.bincount(lv, weights=cols[:, c], minlength=NV)
vc /= np.maximum(np.bincount(lv, minlength=NV), 1)[:, None]
vc = np.clip(np.sqrt(np.clip(vc, 0, 4)) * 1.45, 0, 1)
keyvals = json.load(open(D + "/skin.json"))["keyvals"]  # [rig_id, name] x25, key order

M = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)  # v_godot = M @ v_blender
assert round(np.linalg.det(M)) == 1
def to_godot(p): return p @ M.T
def conj(mat4):
    R4 = np.eye(4); R4[:3, :3] = M
    return R4 @ mat4 @ R4.T

def quat_from_mat(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [ (R[2,1]-R[1,2])/s, (R[0,2]-R[2,0])/s, (R[1,0]-R[0,1])/s, 0.25*s ]
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = math.sqrt(1 + R[0,0]-R[1,1]-R[2,2]) * 2
        q = [0.25*s, (R[0,1]+R[1,0])/s, (R[0,2]+R[2,0])/s, (R[2,1]-R[1,2])/s]
    elif R[1,1] > R[2,2]:
        s = math.sqrt(1 + R[1,1]-R[0,0]-R[2,2]) * 2
        q = [(R[0,1]+R[1,0])/s, 0.25*s, (R[1,2]+R[2,1])/s, (R[0,2]-R[2,0])/s]
    else:
        s = math.sqrt(1 + R[2,2]-R[0,0]-R[1,1]) * 2
        q = [(R[0,2]+R[2,0])/s, (R[1,2]+R[2,1])/s, 0.25*s, (R[1,0]-R[0,1])/s]
    q = np.array(q); return (q / np.linalg.norm(q)).tolist()  # x,y,z,w

def cluster(pos, idx, cell):
    key = np.floor(pos / cell).astype(np.int64); key -= key.min(0)
    dims = key.max(0) + 1
    code = (key[:, 0]*dims[1] + key[:, 1])*dims[2] + key[:, 2]
    uniq, inv = np.unique(code, return_inverse=True)
    t = inv[idx]
    keep = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    t = t[keep]
    s = np.sort(t, axis=1); _, ui = np.unique(s, axis=0, return_index=True)
    return inv, len(uniq), t[np.sort(ui)]

def mean_attr(inv, n, arr):
    cnt = np.bincount(inv, minlength=n).astype(np.float64)
    out = np.zeros((n, arr.shape[1]))
    for c in range(arr.shape[1]):
        out[:, c] = np.bincount(inv, weights=arr[:, c], minlength=n)
    return out / np.maximum(cnt, 1)[:, None]

def build(name, rig_id, bone_offset, meta_file, cell, key_range):
    meta = json.loads(str(np.load(f"{W}/{meta_file}", allow_pickle=True)["meta"]))
    bones, parents = meta["bones"], meta["bone_parent"]
    bidx = {b: i for i, b in enumerate(bones)}
    sel = [p for p in parts if p[3] == rig_id]
    vs, ve = min(p[0] for p in sel), max(p[1] for p in sel)
    pos, nor, col = basis[vs:ve], vn[vs:ve], vc[vs:ve]
    tvert = lv[tri]
    keep = (tvert.min(1) >= vs) & (tvert.max(1) < ve)
    t = tvert[keep] - vs
    inv, ncl, dt = cluster(pos, t, cell)
    dpos = mean_attr(inv, ncl, pos); dnor = mean_attr(inv, ncl, nor)
    dnor /= np.maximum(np.linalg.norm(dnor, axis=1, keepdims=True), 1e-9)
    dcol = mean_attr(inv, ncl, col)
    # weights: sum per cluster per bone, top4 renormalise. Rigid parts
    # (Mars eyes, parent_bone>=0, no skin weights) get weight 1 on parent.
    Wd = np.zeros((ncl, len(bones)), np.float64)
    wv = np.repeat(np.arange(vs, ve), np.diff(woff[vs:ve+1])) - vs
    wb = wbone[woff[vs]:woff[ve]] - bone_offset
    ww = wval[woff[vs]:woff[ve]]
    ok = (wb >= 0) & (wb < len(bones))
    np.add.at(Wd, (inv[wv[ok]], wb[ok]), ww[ok])
    for (a, b, parent_bone, rid) in sel:
        if parent_bone >= 0:
            rows = np.unique(inv[a-vs:b-vs])
            Wd[rows] = 0; Wd[rows, parent_bone] = 1.0
    top = np.argsort(-Wd, axis=1)[:, :4]
    tw = np.take_along_axis(Wd, top, 1)
    tw = tw / np.maximum(tw.sum(1, keepdims=True), 1e-9)
    joints = top.astype(np.uint8); weights = tw.astype(np.float32)
    # morph targets: max-norm member delta per cluster (preserves blink peak)
    morphs, morph_names, morph_report = [], [], {}
    for ki in key_range:
        start, count, base, _ = [int(x) for x in keyhdr[ki]]
        delta = np.zeros((ve-vs, 3))
        delta[kidx[start:start+count] + base - vs] = kdelta[start:start+count]
        dm = np.zeros((ncl, 3))
        order = np.argsort(np.linalg.norm(delta, axis=1))  # ascending, max overwrites
        dm[inv[order]] = delta[order]
        morphs.append(to_godot(dm).astype(np.float32))
        morph_names.append(keyvals[ki][1])
        morph_report[keyvals[ki][1]] = {
            "src_max_mm": round(float(np.linalg.norm(delta, axis=1).max()*1000), 2),
            "dec_max_mm": round(float(np.linalg.norm(dm, axis=1).max()*1000), 2),
            "src_verts": int(count)}
    # bone rest locals + IBM, conjugated to Godot coords
    rest = np.array([np.linalg.inv(rest_inv[bone_offset+i]) for i in range(len(bones))])
    ibm = np.array([conj(rest_inv[bone_offset+i]) for i in range(len(bones))])
    nodes, children = [], {i: [] for i in range(len(bones))}
    for i, p in enumerate(parents):
        local = rest[i] if p is None else np.linalg.inv(rest[bidx[p]]) @ rest[i]
        lg = conj(local)
        node = {"name": bones[i], "translation": lg[:3, 3].tolist(),
                "rotation": quat_from_mat(lg[:3, :3])}
        nodes.append(node)
        if p is not None:
            children[bidx[p]].append(i+1)  # node 0 = root, bones at 1..N
    for i in range(len(bones)):
        if children[i]:
            nodes[i]["children"] = children[i]
    # GLB assembly
    bin_parts, views, accessors = [], [], []
    def add_acc(arr, comp, typ, mn=None, mx=None):
        data_b = arr.tobytes()
        offb = sum(len(b) for b in bin_parts)
        pad = (4 - offb % 4) % 4
        if pad: bin_parts.append(b"\0"*pad); offb += pad
        bin_parts.append(data_b)
        views.append({"buffer": 0, "byteOffset": offb, "byteLength": len(data_b)})
        a = {"bufferView": len(views)-1, "componentType": comp, "type": typ,
             "count": int(arr.shape[0])}
        if mn is not None: a["min"], a["max"] = mn, mx
        accessors.append(a); return len(accessors)-1
    gp, gn = to_godot(dpos).astype(np.float32), to_godot(dnor).astype(np.float32)
    col4 = np.concatenate([dcol, np.ones((ncl, 1))], 1).astype(np.float32)
    attrs = {"POSITION": add_acc(gp, 5126, "VEC3", gp.min(0).tolist(), gp.max(0).tolist()),
             "NORMAL": add_acc(gn, 5126, "VEC3"),
             "COLOR_0": add_acc(col4, 5126, "VEC4"),
             "JOINTS_0": add_acc(joints, 5121, "VEC4"),
             "WEIGHTS_0": add_acc(weights, 5126, "VEC4")}
    idx_acc = add_acc(dt.astype(np.uint32).ravel(), 5125, "SCALAR")
    targets = []
    for dm in morphs:
        targets.append({"POSITION": add_acc(dm, 5126, "VEC3",
                                            dm.min(0).tolist(), dm.max(0).tolist())})
    ibm_acc = add_acc(ibm.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), 5126, "MAT4")
    mesh_node = len(nodes) + 1
    gltf = {"asset": {"version": "2.0", "generator": "god-molecule build_skeletal_glb.py static_v6_approved"},
            "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name + "_root", "children": [1, mesh_node]}] + nodes +
                     [{"name": name + "_mesh", "mesh": 0, "skin": 0}],
            "meshes": [{"name": name, "primitives": [{
                "attributes": attrs, "indices": idx_acc, "material": 0,
                "targets": targets}],
                "extras": {"targetNames": morph_names},
                "weights": [0.0]*len(morphs)}],
            "materials": [{"name": name + "_vcol", "doubleSided": True,
                           "pbrMetallicRoughness": {"metallic": 0.0, "roughness": 0.85}}],
            "skins": [{"name": name + "_skin", "inverseBindMatrices": ibm_acc,
                       "skeleton": 1, "joints": list(range(1, len(bones)+1))}],
            "accessors": accessors, "bufferViews": views,
            "buffers": [{"byteLength": sum(len(b) for b in bin_parts)}]}
    js = json.dumps(gltf).encode(); js += b" " * ((4-len(js) % 4) % 4)
    blob = b"".join(bin_parts); blob += b"\0" * ((4-len(blob) % 4) % 4)
    path = os.path.join(PROJ, name + "_skel.glb")
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12+8+len(js)+8+len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
    rep = {"file": os.path.basename(path), "bytes": os.path.getsize(path),
           "src_verts": int(ve-vs), "src_tris": int(len(t)),
           "dec_verts": int(ncl), "dec_tris": int(len(dt)), "cell_m": cell,
           "bones": bones, "morphs": morph_report,
           "weight_sum_min": float(weights.sum(1).min()),
           "height_m": float(gp[:, 1].max()-gp[:, 1].min())}
    print(name, json.dumps({k: rep[k] for k in
          ("bytes", "src_verts", "dec_verts", "dec_tris", "height_m")}))
    print(name, "morphs", morph_report)
    return rep

report = {
  "source": "static_v6_approved only (Kevin rig 1, Mars rig 0 floating head)",
  "kevin": build("kevin", 1, 12, "kevin_rig.npz", 0.011, range(17, 25)),
  "mars": build("mars", 0, 0, "mars_rig.npz", 0.014, range(0, 9)),
}
json.dump(report, open(os.path.join(ROOT, "skeletal_build_report.json"), "w"), indent=1)
print("WROTE skeletal_build_report.json")
