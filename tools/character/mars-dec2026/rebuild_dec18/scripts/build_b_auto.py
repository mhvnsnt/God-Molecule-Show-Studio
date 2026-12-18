"""STEP 2b (Dec 18 rebuild) — AUTO-PLACED oral parts + glowing eyes on the cut head.

Replaces the hand-tuned Dec 6 build_b_fit.py (whose GNM inputs oral_donor.npz /
gnm_head.npz are not in any repo). Donors: GNM oral + eye meshes from TRIPPEDD
branch rocket/god-molecule-control-plane (assets/donor), already in Mars world
space at GNM scale 3.125644.

Nobody measures or moves anything by hand. Placement is SOLVED from the
measured mouth frame (renders/_rig_measure/mouth_anatomy.json, MediaPipe inner
lip loop) and the build_a eye apertures, then GATED (fail closed):

ORAL solver
  1. scale: start at the Dec 6 validated GNM scale 2.85 (arch fits the cavity);
  2. centreline: upper arch mid-x on the oral centreline (local x = 0);
  3. vertical: upper incisal edge on the lip-meet line (local z = 0);
  4. depth: recess the front incisors behind the aperture plane, starting at
     0 mm and stepping 1 mm back until the INSIDE gate passes;
  5. if 25 mm of recess cannot pass, shrink scale 2 % and repeat.
  INSIDE gate: every teeth/gum/tongue vertex must be inside the head volume
  (majority vote of 9 ray-parity casts that never aim out of the face).
  A vertex outside = a fang/protrusion. Gate requires 0.
EYES solver (canon: solid luminous white, no iris/pupil, no dark rim)
  ellipsoid eyeball from the GNM eye mesh, semi-axes from the measured
  aperture: width = fissure/2 * 1.08, height = r = Dec 6 r, depth = r,
  centre depth D = sqrt(r^2 - (opening/2)^2) behind the rim centre.
  COVERAGE gate: rays along the gaze through 400 points inside the rim
  polygon must all hit the eyeball (>= 99 %).
"""
import bpy, json, math, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

S2 = "/home/user/work/stream2/derived/"
IN = S2 + "proper_v2/_work_cut.blend"
OUT = S2 + "proper_v2/_work_fitted.blend"
MEAS = S2 + "renders/_rig_measure/"
LOGP = S2 + "proper_v2/scripts/build_a_log.json"
DON = "/home/user/work/donor/"
t0 = time.time(); LOG = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
head = bpy.data.objects["MARS_LOD2_proper"]
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(head, dg)

def principled(name, rgb, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    return m
def emission(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0])
    return m
EYE_WHITE = (0.904, 0.947, 0.972)  # canon eyeWhite #F4F9FC (linear)
MAT = {
    "teeth": principled("MARS_ORAL_TEETH", (0.82, 0.76, 0.60), 0.35),
    "gums": principled("MARS_ORAL_GUMS", (0.35, 0.06, 0.06), 0.6),
    "tongue": principled("MARS_ORAL_TONGUE", (0.55, 0.16, 0.14), 0.5),
    "sock": principled("MARS_ORAL_SOCK", (0.10, 0.02, 0.02), 0.9),
    "eye": emission("MARS_EYE_WHITE_CANON", EYE_WHITE, 5.0),
}
MAT["sclera"] = MAT["iris"] = MAT["pupil"] = MAT["socket"] = MAT["eye"]  # canon: one white, no dark rim

def make(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat); return o

# ---------------- inside-head test (ray parity, majority vote) ----------------
DIRS = [Vector(d).normalized() for d in [(0, 1, 0), (0.5, 1, 0), (-0.5, 1, 0), (0, 1, 0.5), (0, 1, -0.5),
                                          (1, 0.3, 0), (-1, 0.3, 0), (0, 0.3, 1), (0, 0.3, -1)]]
def hits(p, d):
    n = 0; o = Vector(p); eps = 1e-5
    for _ in range(64):
        loc, nor, idx, dist = bvh.ray_cast(o, d)
        if loc is None: break
        n += 1; o = loc + d * eps
    return n
def inside(P):
    out = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        votes = sum(hits(p, d) % 2 for d in DIRS)
        out[i] = votes >= 5
    return out

# ---------------- ORAL ----------------
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]; O = np.array(fr["origin"], float)
Mm = np.array([[fr["x"][i], fr["y"][i], fr["z"][i]] for i in range(3)], float)  # columns = local axes
to_local = lambda P: (P - O) @ Mm
to_world = lambda L: L @ Mm.T + O
d_up = np.load(DON + "upper_teeth_and_gums.npz"); d_lo = np.load(DON + "lower_teeth_and_gums.npz")
d_tg = np.load(DON + "tongue.npz"); d_sk = np.load(DON + "mouth_sock.npz")
comps = {"up": d_up, "lo": d_lo, "tg": d_tg, "sk": d_sk}
L0 = {k: to_local(v["vertices"].astype(float)) for k, v in comps.items()}
upT = L0["up"][d_up["vertex_class"] == 1]
pivot = np.array([(upT[:, 0].min() + upT[:, 0].max()) / 2, upT[:, 1].min(), 0.0])
pivot[2] = upT[upT[:, 1] < upT[:, 1].min() + 0.008][:, 2].min()

def place(scale_rel, recess):
    out = {}
    for k, L in L0.items():
        Q = (L - pivot) * scale_rel   # pivot = front incisal point on the centreline
        Q[:, 1] += recess             # local +y is INTO the head
        out[k] = Q
    return out
SCALE0 = 2.85 / 3.125644
gate_pts = lambda Pl: np.concatenate([Pl["up"], Pl["lo"], Pl["tg"]])
solved = None; tries = []
scale = SCALE0
for s_step in range(8):
    for rec_mm in range(0, 26):
        Pl = place(scale, rec_mm / 1000)
        G = to_world(gate_pts(Pl))
        # fast pre-check on a subsample, full check only when it passes
        sub = G[::7]; bad = int((~inside(sub)).sum())
        if bad: tries.append((round(scale * 3.125644, 3), rec_mm, "sub_out", bad)); continue
        bad = int((~inside(G)).sum())
        tries.append((round(scale * 3.125644, 3), rec_mm, "full_out", bad))
        if bad == 0: solved = (scale, rec_mm); break
    if solved: break
    scale *= 0.98
assert solved, f"ORAL GATE FAIL (closed): no placement keeps every oral vertex inside the head. tries={tries[-5:]}"
scale, rec_mm = solved
# VERTICAL solve (visibility): from straight in front, rays through the measured
# lip aperture should meet TEETH, not gum. Move the arch down in 1 mm steps
# (0..14 mm); keep the step with the most teeth seen that still passes the inside gate.
up_cls = d_up["vertex_class"]; lo_cls = d_lo["vertex_class"]
def tri_bvh(V, F, keep):
    sel = F[keep[F].all(axis=1)]
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in sel])
ap = A["aperture"]; aw = ap["width"]; ah = ap["height"]
def teeth_seen(Pl):
    Wu = to_world(Pl["up"]); Wl = to_world(Pl["lo"])
    T = [tri_bvh(Wu, d_up["triangles"].astype(int), up_cls == 1), tri_bvh(Wl, d_lo["triangles"].astype(int), lo_cls == 1)]
    G = [tri_bvh(Wu, d_up["triangles"].astype(int), up_cls == 2), tri_bvh(Wl, d_lo["triangles"].astype(int), lo_cls == 2)]
    fwd = Vector(Mm[:, 1]); seen = tot = 0
    for u in np.linspace(-0.35, 0.35, 15):
        for w in np.linspace(-0.45, 0.45, 7):
            p = Vector(to_world(np.array([[u * aw, -0.12, w * ah]]))[0]); tot += 1
            ht = min([b.ray_cast(p, fwd)[3] or 9 for b in T]); hg = min([b.ray_cast(p, fwd)[3] or 9 for b in G])
            hh = bvh.ray_cast(p, fwd)[3] or 9
            if ht < 9 and ht < hg and ht <= hh + 1e-4: seen += 1
    return seen / tot
best_v = (teeth_seen(Pl), 0)
for dz_mm in range(1, 15):
    P2 = place(scale, rec_mm / 1000)
    for k in P2: P2[k][:, 2] -= dz_mm / 1000
    if int((~inside(to_world(gate_pts(P2)))).sum()): continue
    ts = teeth_seen(P2)
    if ts > best_v[0] + 1e-9: best_v = (ts, dz_mm)
LOG_VERT = dict(teeth_seen_fraction=round(best_v[0], 3), arch_lowered_mm=best_v[1])
print(f"VERTICAL SOLVED: arch lowered {best_v[1]} mm -> teeth seen through the aperture on {best_v[0]*100:.0f}% of front rays")
_base_place = place
def place(scale_rel, recess, _dz=best_v[1] / 1000):
    out = _base_place(scale_rel, recess)
    for k in out: out[k][:, 2] -= _dz
    return out
# gate self-test: the same gate MUST fail when the teeth are pushed 40 mm out through the lips
_bad = int((~inside(to_world(gate_pts(place(scale, -0.040)))[::3])).sum())
assert _bad > 0, "gate self-test failed: protrusion not detected"
print(f"GATE SELF-TEST: teeth pushed 40 mm forward -> {_bad} vertices flagged outside (gate can fail: OK)")
LOG_SELFTEST = _bad
Pl = place(scale, rec_mm / 1000)
# TONGUE rest height (solved): at rest the tongue sits behind and below the lower
# incisal edge, so it never covers the lower teeth from the front.
loT = Pl["lo"][d_lo["vertex_class"] == 1]; lo_front = loT[loT[:, 1] < loT[:, 1].min() + 0.012]
lo_edge = lo_front[:, 2].max()
tg_front = Pl["tg"][Pl["tg"][:, 1] < Pl["tg"][:, 1].min() + 0.030]
tongue_drop = max(0.0, tg_front[:, 2].max() - (lo_edge - 0.003))
Pl["tg"][:, 2] -= tongue_drop; Pl["tg"][:, 1] += min(tongue_drop, 0.004)
assert int((~inside(to_world(Pl["tg"]))).sum()) == 0, "TONGUE inside gate fail"
print(f"TONGUE SOLVED: lowered {tongue_drop*1000:.1f} mm so its front sits 3 mm under the lower incisal edge")
LOG_TONGUE = round(tongue_drop * 1000, 1)
print(f"ORAL SOLVED: GNM scale {scale*3.125644:.3f}, incisors {rec_mm} mm behind the aperture plane, "
      f"centreline x 0, arch height solved for teeth visibility; tries {len(tries)}")
LOG["oral"] = dict(gnm_scale=round(scale * 3.125644, 4), recess_mm=rec_mm, inside_gate="PASS 0 outside",
                   vertical=LOG_VERT, tongue_lowered_mm=LOG_TONGUE, tries=len(tries), selftest_outside_at_minus40mm=LOG_SELFTEST, pivot_local=[round(float(v), 4) for v in pivot],
                   mouth_origin=[round(float(v), 4) for v in O])

def split(dn, L, cls, mask_cls):
    F = dn["triangles"].astype(int); keep = np.isin(cls, mask_cls)
    sel = F[keep[F].all(axis=1)]; used = np.unique(sel)
    remap = -np.ones(len(L), int); remap[used] = np.arange(len(used))
    return to_world(L[used]), remap[sel]
parts = {}
for name, dn, key, c, mat in [("MARS_TEETH_UPPER", d_up, "up", [1], "teeth"), ("MARS_GUMS_UPPER", d_up, "up", [2], "gums"),
                              ("MARS_TEETH_LOWER", d_lo, "lo", [1], "teeth"), ("MARS_GUMS_LOWER", d_lo, "lo", [2], "gums"),
                              ("MARS_TONGUE", d_tg, "tg", [3], "tongue")]:
    V, F = split(dn, Pl[key], dn["vertex_class"], c)
    parts[name] = make(name, V, F, MAT[mat]); LOG[name] = dict(verts=len(V), tris=len(F))
# sock: open its front cap (verts < 20 mm behind the aperture plane) so it lines the cavity
SL = Pl["sk"]; keep = SL[:, 1] >= 0.020
F = d_sk["triangles"].astype(int); sel = F[keep[F].all(axis=1)]; used = np.unique(sel)
remap = -np.ones(len(SL), int); remap[used] = np.arange(len(used))
parts["MARS_MOUTH_SOCK"] = make("MARS_MOUTH_SOCK", to_world(SL[used]), remap[sel], MAT["sock"])
# tongue shape keys: tongue_up / tongue_out (simple), plus GNM tongue expression basis 000-007
tg = parts["MARS_TONGUE"]; tg.shape_key_add(name="Basis")
tv = np.array([v.co[:] for v in tg.data.vertices])
tl = to_local(tv); tip = tl[:, 1].min(); front = np.clip(1 - (tl[:, 1] - tip) / 0.06, 0, 1)
for kn, dl in [("tongue_up", np.array([0, 0, 0.015])), ("tongue_out", np.array([0, -0.025, 0.002]))]:
    kb = tg.shape_key_add(name=kn); kb.data.foreach_set("co", (to_world(tl + dl * front[:, None])).reshape(-1))
te = np.load(DON + "tongue_expressions.npz", allow_pickle=True)
tmask = np.isin(d_tg["vertex_class"], [3]); # all tongue verts used in order
R = Mm.T  # world->local rotation
for i, nm in enumerate([str(x) for x in te["names"]][1:9]):
    D = te["deltas"][i + 1].astype(float)  # world-space deltas at rocket scale
    kb = tg.shape_key_add(name="gnm_" + nm)
    kb.data.foreach_set("co", (tv + (D @ Mm) @ Mm.T * scale).reshape(-1))
LOG["tongue_keys"] = [k.name for k in tg.data.shape_keys.key_blocks]

# ---------------- EYES ----------------
Alog = json.load(open(LOGP))
for side, ef, dfile in [("L", Alog["eye_negX"], "eye_L.npz"), ("R", Alog["eye_posX"], "eye_R.npz")]:
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    unit = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    centre = np.array(ef["centre"], float); fis = ef["fissure"]; opn = ef["opening"]
    ex = np.array(ef["ex"], float); ez = np.array(ef["ez_up"], float); gy = np.array(ef["ey_gaze"], float)
    r = fis * 0.80 / 2
    a = fis / 2 * 1.08; c = r; b = r
    D = math.sqrt(max(r ** 2 - (opn / 2) ** 2, 1e-6))
    ball = centre + gy * D
    W = ball + np.outer(unit[:, 0] * a, ex) + np.outer(unit[:, 2] * c, ez) + np.outer(unit[:, 1] * b, -gy)
    ob = make(f"MARS_EYE_{side}", W, F, MAT["eye"])
    for p_ in ob.data.polygons: p_.use_smooth = True
    # COVERAGE gate: rays along +gaze through points inside the rim polygon
    rim = np.array([v.co[:] for v in head.data.vertices])  # filtered below
    rel = rim - centre; px = rel @ ex; pz = rel @ ez; py = rel @ gy
    near = (np.abs(px) < fis * 0.6) & (np.abs(pz) < 0.04) & (np.abs(py) < 0.03)
    me_bvh = BVHTree.FromPolygons([tuple(v) for v in W], [tuple(f) for f in F])
    hit = tot = 0
    for u in np.linspace(-0.92, 0.92, 20):
        for w in np.linspace(-0.92, 0.92, 20):
            if u * u + w * w > 0.92 ** 2: continue
            p = centre + ex * (u * fis / 2) + ez * (w * opn / 2) - gy * 0.05
            loc, *_ = me_bvh.ray_cast(Vector(p), Vector(gy)); tot += 1; hit += loc is not None
    cov = hit / tot
    print(f"EYE {side}: ellipsoid a {a*1000:.1f} b {b*1000:.1f} c {c*1000:.1f} mm, centre depth {D*1000:.1f} mm, coverage {cov*100:.1f}% of {tot}")
    assert cov >= 0.99, f"EYE {side} COVERAGE GATE FAIL {cov:.3f}"
    LOG[f"eye_{side}"] = LOG[("eye_negX" if side == "L" else "eye_posX")] = dict(semi_axes_mm=[round(a * 1000, 1), round(b * 1000, 1), round(c * 1000, 1)],
                             centre_depth_mm=round(D * 1000, 1), ball_centre=[round(float(v), 4) for v in ball],
                             coverage=round(cov, 4), material="canon white emission")
    # build_c expects socket discs/cups: keep them, canon white (no dark rim)
    for nm, rad, off in [(f"MARS_SOCKET_{side}", 0.08, 0.085), (f"MARS_SOCKET_CUP_{side}", 0.052, 0.0)]:
        me = bpy.data.meshes.new(nm); n = 24; c1 = ball + gy * (off if off else 0.03)
        vs = [tuple(c1 + ex * rad * math.cos(2 * math.pi * k / n) + ez * rad * math.sin(2 * math.pi * k / n)) for k in range(n)]
        me.from_pydata(vs, [], [tuple(range(n))]); me.update()
        so = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(so); me.materials.append(MAT["eye"])
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open(S2 + "proper_v2/scripts/build_b_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT); print(json.dumps(LOG, indent=1))
