"""STEP 2b — fit GNM oral parts + real GNM eyeballs onto the cut clean head.
Own script for this job. Measurements are computed here from the donor files,
not copied from repo scripts (whose eye script has a diameter bug: it used
the bbox DIAGONAL 0.0515 as the eyeball diameter; the sphere fit below gives
radius 0.0145, diameter 0.0290 — see METHOD).
- Oral: arch-anchored similarity transform through the measured mouth frame
  (scale 2.85, same ballpark as the v2 fit that rendered correctly).
- Eyes: per-eye sphere fit. Eyeball diameter = fissure * 0.80, iris =
  10.5 mm native, pupil 5.2 mm native, both scaled by the same factor.
  Centre depth D = sqrt(r^2 - (opening/2)^2) so the lid rim touches the
  sphere and the cornea sits just at the lid plane — NOT the 0.34*diameter
  guess, which would leave the pole 14 mm proud of the face.
- Sock: fitted, then its FRONT CAP is cut away (verts < 20 mm behind the
  lip plane) so it is an open pocket lining the cavity, not a closed bag
  over the teeth. It is NOT hidden.
"""
import bpy, bmesh, json, math, time
import numpy as np
from mathutils import Vector, Matrix

IN = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_work_cut.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_work_fitted.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
LOGP = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"
t0 = time.time()
LOG = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
head = [o for o in bpy.data.objects if o.name == 'MARS_LOD2_proper'][0]
print("head verts", len(head.data.vertices))

def principled(name, rgb, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    return m

MAT = {
    "teeth": principled("MARS_ORAL_TEETH", (0.82, 0.76, 0.60), 0.35),
    "gums": principled("MARS_ORAL_GUMS", (0.35, 0.06, 0.06), 0.6),
    "tongue": principled("MARS_ORAL_TONGUE", (0.55, 0.16, 0.14), 0.5),
    "sock": principled("MARS_ORAL_SOCK", (0.12, 0.03, 0.03), 0.9),
    "sclera": principled("MARS_EYE_SCLERA", (0.93, 0.91, 0.86), 0.3),
    "iris": principled("MARS_EYE_IRIS", (0.28, 0.13, 0.05), 0.25),
    "pupil": principled("MARS_EYE_PUPIL", (0.02, 0.02, 0.02), 0.2),
    "socket": principled("MARS_EYE_SOCKET", (0.35, 0.15, 0.12), 0.9),  # dark flesh, not black:
    # the socket cup shows at the eye corners where the ball (80 mm) is
    # narrower than the fissure (100 mm); black read as holes into the head,
    # flesh reads as socket tissue.
}

def make_mesh_obj(name, verts, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    return o

# ---------------- ORAL ----------------
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]; origin_m = np.array(fr["origin"], dtype=float)
Mm = np.array([[fr["x"][i], fr["y"][i], fr["z"][i]] for i in range(3)], dtype=float)  # local->world (columns)
o = np.load("/home/hatch/workspace/god-molecule/stream2/derived/gnm_oral_donor/oral_donor.npz", allow_pickle=True)
V = o["vertices"].astype(float); F = o["faces"].astype(int)
# GNM lip centroid = donor mouth origin (upper+lower lip mean, native)
g = np.load("/home/hatch/workspace/god-molecule/stream2/gnm/gnm_head.npz", allow_pickle=True)
Vg = g["template_vertex_positions"].astype(float)
names = [str(x) for x in g["vertex_group_names"]]; vg = g["vertex_groups"]
def ggrp(n): return np.where(vg[names.index(n)] > 0.5)[0]
lip_idx = np.concatenate([ggrp("upper_lip"), ggrp("lower_lip")])
origin_g = Vg[lip_idx].mean(0)
teeth_idx = ggrp("teeth")
arch_g = float(Vg[teeth_idx][:, 0].max() - Vg[teeth_idx][:, 0].min())
arch_center_local_x = float((Vg[teeth_idx].mean(0) - origin_g) @ np.array([1.0, 0, 0]))
S_ORAL = 2.85
print(f"oral: GNM lip origin {origin_g.round(4)} arch width native {arch_g:.4f} "
      f"-> fitted {arch_g*S_ORAL:.4f} m; scale {S_ORAL}; arch centre local x {arch_center_local_x:.4f}")
# local->Mars: local = (P-origin_g) @ Mg ; Mg columns RIGHT(1,0,0), INTO(0,0,-1), UP(0,1,0)
Mg = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], dtype=float).T  # rows? build explicitly:
Mg = np.stack([np.array([1., 0, 0]), np.array([0., 0, -1]), np.array([0., 1, 0])], axis=1)
def to_mars(P):
    local = (P - origin_g) @ Mg
    local[:, 0] -= arch_center_local_x
    return (local * S_ORAL) @ Mm.T + origin_m
W = to_mars(V)
LOG["oral"] = dict(scale=S_ORAL, fitted_arch_m=round(arch_g * S_ORAL, 4),
                   mouth_centre=[round(float(v), 4) for v in origin_m])
masks = {k: o[k] for k in ["upper_mask", "lower_mask", "teeth_mask", "gums_mask", "tongue_mask", "mouth_sock_mask"]}
def comp_faces(mask):
    sel = F[masks[mask][F].all(axis=1)]
    used = np.unique(sel)
    remap = -np.ones(len(V), dtype=int); remap[used] = np.arange(len(used))
    return W[used], remap[sel], used
def sub_faces(mask_a, mask_b):
    m = masks[mask_a] & masks[mask_b]
    sel = F[m[F].all(axis=1)]
    used = np.unique(sel)
    remap = -np.ones(len(V), dtype=int); remap[used] = np.arange(len(used))
    return W[used], remap[sel]
parts = {}
for name, (verts, faces) in {
    "MARS_TEETH_UPPER": sub_faces("teeth_mask", "upper_mask"),
    "MARS_GUMS_UPPER": sub_faces("gums_mask", "upper_mask"),
    "MARS_TEETH_LOWER": sub_faces("teeth_mask", "lower_mask"),
    "MARS_GUMS_LOWER": sub_faces("gums_mask", "lower_mask"),
    "MARS_TONGUE": comp_faces("tongue_mask")[:2],
}.items():
    mat = MAT["teeth"] if "TEETH" in name else MAT["gums"] if "GUMS" in name else MAT["tongue"]
    ob = make_mesh_obj(name, verts, faces, [mat])
    parts[name] = ob
    bb = verts
    print(f"{name}: {len(verts)} verts {len(faces)} tris bbox x {bb[:,0].min():.3f}..{bb[:,0].max():.3f} "
          f"y {bb[:,1].min():.3f}..{bb[:,1].max():.3f} z {bb[:,2].min():.3f}..{bb[:,2].max():.3f}")
    LOG[name] = dict(verts=int(len(verts)), tris=int(len(faces)))
# sock, opened at the front
sverts, sfaces, sused = comp_faces("mouth_sock_mask")
My = np.array(fr["y"], dtype=float)
depth = (sverts - origin_m) @ My
keep = depth >= 0.020
print(f"sock: {len(sverts)} verts, opening front: deleting {(~keep).sum()} verts with depth < 20mm "
      f"(front cap was at depth {depth.min()*1000:.0f} mm — it poked through the lips)")
keep_idx = np.where(keep)[0]
remap = -np.ones(len(sverts), dtype=int); remap[keep_idx] = np.arange(len(keep_idx))
sf2 = sfaces[keep[sfaces].all(axis=1)]
sf2 = remap[sf2]
sock = make_mesh_obj("MARS_MOUTH_SOCK", sverts[keep_idx], sf2, [MAT["sock"]])
parts["MARS_MOUTH_SOCK"] = sock
LOG["MARS_MOUTH_SOCK"] = dict(verts=int(keep.sum()), tris=int(len(sf2)),
                               front_opening_depth_m=0.020,
                               note="front cap removed; open pocket lining the cavity, NOT hidden")
# tongue shape keys (simple, measured from the tongue's own size)
tongue = parts["MARS_TONGUE"]
tongue.shape_key_add(name="Basis")
tv = np.array([tongue.data.vertices[i].co for i in range(len(tongue.data.vertices))])
tip = tv[:, 1].min()  # most forward = smallest y
front = np.clip((tv[:, 1] - (tip + 0.06)) / 0.06, 0, 1)  # 1 at tip, 0 60mm back
for kname, delta in [("tongue_up", np.array([0, 0, 0.015])), ("tongue_out", np.array([0, -0.025, 0.002]))]:
    kb = tongue.shape_key_add(name=kname)
    d = np.zeros_like(tv); d[:] = delta * front[:, None]
    kb.data.foreach_set("co", (tv + d).reshape(-1))
    print(f"tongue shape key {kname}: max move {np.abs(d).max():.3f} m at tip")

# ---------------- EYES ----------------
Alog = json.load(open(LOGP))
# GNM eye geometry, measured here
Veg = Vg; Teg = g["triangles"].astype(int)
eye_groups = {}
for side, gname in [("negX", "left_eye"), ("posX", "right_eye")]:
    idx = ggrp(gname)
    keep = np.zeros(len(Veg), bool); keep[idx] = True
    sel = Teg[keep[Teg].all(axis=1)]
    used = np.unique(sel)
    remap = -np.ones(len(Veg), dtype=int); remap[used] = np.arange(len(used))
    P = Veg[used]
    # sphere fit (algebraic)
    Amat = np.c_[2 * P, np.ones(len(P))]; b = (P ** 2).sum(1)
    sol, *_ = np.linalg.lstsq(Amat, b, rcond=None)
    c = sol[:3]; r = float(np.sqrt(sol[3] + (c ** 2).sum()))
    print(f"GNM {gname}: {len(used)} verts sphere centre {c.round(4)} radius {r*1000:.1f} mm")
    # CORNEA: GNM's eyeball has a clear cornea dome bulging ~1.7 mm in front
    # of the sclera sphere (GNM +Z fwd offset > sphere radius; sclera max
    # fwd is 13.3 mm, cornea 15.9-16.2 mm). It is part of the eye group, so
    # the first pass kept it — classified sclera (opaque white) — where it
    # covered the iris completely (measured: the ray to the iris centre hit
    # eyeball surface 4.8 mm in front of the iris). The cornea is clear in
    # real life; its faces are dropped here — the iris disc sits right
    # behind them and fills the opening, and the sclera's front rim meets
    # the iris edge (both ~13.3 mm fwd).
    fwd_off = (P - c)[:, 2]
    cornea_used = fwd_off > r
    n_cornea = int(cornea_used.sum())
    if n_cornea:
        face_cornea = cornea_used[remap[sel]].any(axis=1)
        print(f"GNM {gname}: dropping cornea dome: {n_cornea} verts, {int(face_cornea.sum())} faces")
        sel = sel[~face_cornea]
        used = np.unique(sel)
        remap = -np.ones(len(Veg), dtype=int); remap[used] = np.arange(len(used))
        P = Veg[used]
    eye_groups[side] = dict(verts=P, faces=remap[sel], centre=c, radius=r, used=used)
# per-eye class sets (iris/pupil verts, split by side)
iris_L = set(ggrp("irises")[Vg[ggrp("irises")][:, 0] > 0].tolist())
iris_R = set(ggrp("irises")[Vg[ggrp("irises")][:, 0] < 0].tolist())
pup_L = set(ggrp("pupils")[Vg[ggrp("pupils")][:, 0] > 0].tolist())
pup_R = set(ggrp("pupils")[Vg[ggrp("pupils")][:, 0] < 0].tolist())
for side, ef in [("negX", Alog["eye_negX"]), ("posX", Alog["eye_posX"])]:
    centre = np.array(ef["centre"], dtype=float)
    fissure = ef["fissure"]; opening = ef["opening"]
    r_mars = fissure * 0.80 / 2.0
    S_eye = (fissure * 0.80) / (2 * eye_groups[side]["radius"])
    D = math.sqrt(max(r_mars ** 2 - (opening / 2) ** 2, 1e-6))
    ey_gaze = np.array(ef["ey_gaze"], dtype=float)
    ez_up = np.array(ef["ez_up"], dtype=float)
    ex = np.array(ef["ex"], dtype=float)
    fwd = -ey_gaze
    ball_centre = centre + ey_gaze * D
    R = np.stack([ex, ez_up, fwd], axis=1)
    if np.linalg.det(R) < 0:
        R[:, 0] = -R[:, 0]
    P = eye_groups[side]["verts"]; gc = eye_groups[side]["centre"]
    Weye = (P - gc) @ R.T * S_eye + ball_centre if False else ((P - gc) * S_eye) @ R.T + ball_centre
    # NOTE: (P-gc) @ R.T maps GNM axes (x,y,z) through columns of R — R columns
    # are the Mars images of GNM +X/+Y/+Z.
    iris_set = iris_L if side == "negX" else iris_R
    pup_set = pup_L if side == "negX" else pup_R
    used = eye_groups[side]["used"]
    cls = np.zeros(len(used), dtype=int)
    for i, vi in enumerate(used):
        if vi in pup_set: cls[i] = 2
        elif vi in iris_set: cls[i] = 1
    faces = eye_groups[side]["faces"]
    # material per face: pupil > iris > sclera
    mat_idx = np.zeros(len(faces), dtype=int)
    for fi, tri in enumerate(faces):
        cc = cls[list(tri)]
        mat_idx[fi] = 2 if (cc == 2).any() else (1 if (cc == 1).any() else 0)
    ob = make_mesh_obj(f"MARS_EYE_{'L' if side=='negX' else 'R'}", Weye, faces,
                       [MAT["sclera"], MAT["iris"], MAT["pupil"]])
    for fi, mi in enumerate(mat_idx):
        ob.data.polygons[fi].material_index = int(mi)
    # verify iris sits at the front pole
    iris_c = Weye[cls == 1].mean(0)
    print(f"eye {side}: fissure {fissure:.4f} opening {opening:.4f} -> eyeball dia {2*r_mars*1000:.1f} mm "
          f"(scale {S_eye:.3f}) iris dia {0.0105*S_eye*1000:.1f} mm pupil {0.0052*S_eye*1000:.1f} mm "
          f"centre depth {D*1000:.1f} mm ball centre {ball_centre.round(4)} "
          f"iris offset along fwd {(float((iris_c-ball_centre) @ fwd))*1000:.1f} mm (expect ~{r_mars*1000:.0f})")
    assert float((iris_c - ball_centre) @ fwd) > 0.8 * r_mars, "iris is not at the front of the eyeball!"
    LOG[f"eye_{side}"] = dict(eyeball_dia_m=round(2 * r_mars, 4), iris_dia_m=round(0.0105 * S_eye, 4),
                              pupil_dia_m=round(0.0052 * S_eye, 4), scale=round(float(S_eye), 3),
                              centre_depth_m=round(float(D), 4),
                              ball_centre=[round(float(v), 4) for v in ball_centre])
    # socket backing disc (blocks see-through past the eyeball)
    import bmesh as _bm
    disc = bpy.data.meshes.new(f"MARS_SOCKET_{'L' if side=='negX' else 'R'}")
    n = 24; c0 = ball_centre + ey_gaze * 0.085
    # disc plane: axes ex, ez_up
    verts = [tuple(c0 + ex * (0.080 * math.cos(2 * math.pi * k / n)) + ez_up * (0.080 * math.sin(2 * math.pi * k / n))) for k in range(n)]
    disc.from_pydata(verts, [], [tuple(range(n))]); disc.update()
    so = bpy.data.objects.new(f"MARS_SOCKET_{'L' if side=='negX' else 'R'}", disc)
    bpy.context.collection.objects.link(so)
    disc.materials.append(MAT["socket"])
    parts[f"MARS_SOCKET_{'L' if side=='negX' else 'R'}"] = so
    # socket CUP: dark tissue shell wrapping the back half of the eyeball.
    # The eyeball (80 mm) is narrower than the fissure (100 mm), so the
    # corners of the aperture showed black void past the ball. The cup
    # (r 52 mm, centred on the ball centre, front cap removed) fills those
    # sightlines with dark socket tissue instead of a hole into the head.
    fwd = -ey_gaze
    cup_me = bpy.data.meshes.new(f"MARS_SOCKET_CUP_{'L' if side=='negX' else 'R'}")
    bm_c = _bm.new()
    _bm.ops.create_uvsphere(bm_c, u_segments=32, v_segments=16, radius=0.052)
    _bm.ops.delete(bm_c, geom=[v for v in bm_c.verts if v.co.z > 0.002], context='VERTS')
    bm_c.to_mesh(cup_me); bm_c.free()
    cu = bpy.data.objects.new(f"MARS_SOCKET_CUP_{'L' if side=='negX' else 'R'}", cup_me)
    bpy.context.collection.objects.link(cu)
    # local +Z -> fwd (out of the head), local X -> ex, local Y -> ez_up
    Rcup = Matrix((Vector(ex), Vector(ez_up), Vector(fwd))).transposed()
    cu.matrix_world = Matrix.Translation(Vector(ball_centre)) @ Rcup.to_4x4()
    cup_me.materials.append(MAT["socket"])
    parts[f"MARS_SOCKET_CUP_{'L' if side=='negX' else 'R'}"] = cu
    print(f"socket cup {side}: r 52 mm, centre {ball_centre.round(4)}, faces {len(cup_me.polygons)}")

LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_b_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, json.dumps(LOG, indent=1))
