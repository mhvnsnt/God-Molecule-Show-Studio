"""Wave 4A Mars defect fixes (Dec 19): mouth corners / tongue spike / lid slivers.
Root causes found by inspection of MARS_proper_v2_auto.blend:
 1. Tongue spike: every tongue shape key (tongue_up/out + 8 GNM keys) was saved
    at value 1.0, so the tongue rendered as Basis + sum of all expressions.
    perform_line.py only ever set tongue_up, never zeroed the rest.
 2. Jagged pink mouth corners: all oral parts (sock/gums/teeth/tongue) are
    flat-shaded (0% smooth polygons) and the lower oral parts have NO armature
    weights, so they stay put while the jaw/lips move and their flat pink
    facets show through the mouth corners.
 3. Lid white slivers: blink keys close to the measured line but a thin white
    seam still shows; margin verts get a small extra closure along their own
    blink delta (auto-detected: verts the blink key moves most).
Fixes are measured/auto-detected, no hand placement. Gates fail closed.
Usage: blender -b IN.blend --python fix_mars_wave4a.py -- OUT.blend LOG.json
"""
import bpy, bmesh, sys, json, math
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
OUT, LOGP = a[0], a[1]
log = {}
arm = bpy.data.objects["MARS_rig_v2"]
head = bpy.data.objects["MARS_LOD2_proper"]
KB = head.data.shape_keys.key_blocks

# --- 1. tongue keys zeroed (rest pose gate) ---
tongue = bpy.data.objects["MARS_TONGUE"]
before = {kb.name: round(kb.value, 3) for kb in tongue.data.shape_keys.key_blocks}
for kb in tongue.data.shape_keys.key_blocks:
    if kb.name != "Basis":
        kb.value = 0.0
log["tongue_keys_before"] = before
log["tongue_keys_after"] = {kb.name: round(kb.value, 3) for kb in tongue.data.shape_keys.key_blocks}

# --- 2. oral parts: smooth shading + jaw/head weights + armature ---
oral = {"MARS_TEETH_UPPER": "head", "MARS_GUMS_UPPER": "head",
        "MARS_TEETH_LOWER": "jaw", "MARS_GUMS_LOWER": "jaw", "MARS_TONGUE": "jaw"}
for name, bone in oral.items():
    o = bpy.data.objects[name]
    for p in o.data.polygons:
        p.use_smooth = True
    if bone not in o.vertex_groups:
        o.vertex_groups.new(name=bone)
    o.vertex_groups[bone].add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    if not any(m.type == 'ARMATURE' for m in o.modifiers):
        m = o.modifiers.new("MARS_rig", 'ARMATURE'); m.object = arm
    # gentle subdivision so GNM facet spikes at the corners round off
    if not any(m.type == 'SUBSURF' for m in o.modifiers):
        s = o.modifiers.new("oral_smooth", 'SUBSURF'); s.levels = 1; s.render_levels = 1
sock = bpy.data.objects["MARS_MOUTH_SOCK"]
for p in sock.data.polygons:
    p.use_smooth = True
log["oral_smooth"] = {n: float(np.mean([p.use_smooth for p in bpy.data.objects[n].data.polygons]))
                      for n in list(oral) + ["MARS_MOUTH_SOCK"]}

# --- 3. mouth corner recess: pull oral verts near the lateral extremes back
# (+Y, into the head) with a smooth falloff, auto-detected from each part's
# own width, so flat gum/sock walls stop showing through the lip corners.
# Front teeth (near centreline) are untouched.
recess = {}
for name in ["MARS_GUMS_UPPER", "MARS_GUMS_LOWER", "MARS_MOUTH_SOCK"]:
    o = bpy.data.objects[name]; me = o.data
    V = np.array([v.co[:] for v in me.vertices], float)
    cx = 0.5 * (V[:, 0].min() + V[:, 0].max()); half = 0.5 * (V[:, 0].max() - V[:, 0].min())
    u = np.clip((np.abs(V[:, 0] - cx) / max(half, 1e-9) - 0.55) / 0.45, 0, 1)
    fall = u * u * (3 - 2 * u)
    dy = 0.018 * fall          # up to 18 mm back at the extreme corners
    V2 = V.copy(); V2[:, 1] += dy
    # also tuck corners toward centreline a little
    V2[:, 0] = cx + (V[:, 0] - cx) * (1 - 0.10 * fall)
    me.vertices.foreach_set("co", V2.ravel()); me.update()
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            A = np.array([v.co[:] for v in kb.data], float)
            A[:, 1] += dy; A[:, 0] = cx + (A[:, 0] - cx) * (1 - 0.10 * fall)
            kb.data.foreach_set("co", A.ravel())
    recess[name] = dict(centre_x=round(float(cx), 4), half_width_mm=round(float(half * 1000), 1),
                        max_recess_mm=round(float(dy.max() * 1000), 1), moved=int((fall > 0).sum()))
log["corner_recess"] = recess

# --- 4. rim fairing, stronger at corners: Taubin on cavity loops again,
# cap 3.5 mm (round 3 capped 2.5 mm and zigzag remained at corners) ---
me = head.data
cav = [i for i, m in enumerate(me.materials) if m and "CAVITY" in m.name.upper()]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
wallv = set(v.index for f in bm.faces if f.material_index in cav for v in f.verts)
inner_e = [e for e in bm.edges if e.is_boundary and all(v.index in wallv for v in e.verts)]
rim_e = [e for e in bm.edges if not e.is_boundary
         and any(f.material_index in cav for f in e.link_faces)
         and any(f.material_index not in cav for f in e.link_faces)]
def order(edges):
    adj = {}
    for e in edges:
        x, y = e.verts[0].index, e.verts[1].index
        adj.setdefault(x, []).append(y); adj.setdefault(y, []).append(x)
    loops, seen = [], set()
    for s in adj:
        if s in seen: continue
        L = [s]; seen.add(s); prev, cur = None, s
        while True:
            nx = [n for n in adj[cur] if n != prev and n not in seen]
            if not nx: break
            prev, cur = cur, nx[0]; L.append(cur); seen.add(cur)
        loops.append(L)
    return loops
P = np.array([v.co[:] for v in KB["Basis"].data], float)
def zz(Q): return float(np.mean(np.linalg.norm(np.roll(Q, 1, 0) + np.roll(Q, -1, 0) - 2 * Q, axis=1)))
delta = np.zeros_like(P); rep = []
for L in order(inner_e) + order(rim_e):
    if len(L) < 8: continue
    Q0 = P[L].copy(); Q = Q0.copy()
    for _ in range(60):
        for lam in (0.5, -0.53):
            Q = Q + lam * (0.5 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) - Q)
    mv = np.linalg.norm(Q - Q0, axis=1)
    cap = np.minimum(1, 0.0035 / np.maximum(mv, 1e-9))[:, None]
    Q = Q0 + (Q - Q0) * cap
    delta[L] = Q - Q0
    rep.append(dict(n=len(L), zigzag_before_mm=round(zz(Q0) * 1000, 3),
                    zigzag_after_mm=round(zz(Q) * 1000, 3),
                    max_move_mm=round(float(np.linalg.norm(Q - Q0, axis=1).max() * 1000), 2)))
for kb in KB:
    A = np.array([v.co[:] for v in kb.data], float) + delta
    kb.data.foreach_set("co", A.ravel())
me.vertices.foreach_set("co", (P + delta).ravel()); me.update(); bm.free()
log["rim_fairing"] = rep

# --- 5. lid sliver: extrapolate blink margin closure ---
# verts the blink key moves >6 mm are the margin; extend their delta 18%
# (upper lid laps further over the lower), falloff by move distance.
base = np.array([v.co[:] for v in KB["Basis"].data], float)
lid = {}
for kn in ("blink_L", "blink_R"):
    A = np.array([v.co[:] for v in KB[kn].data], float); D = A - base
    d = np.linalg.norm(D, axis=1)
    t = np.clip((d - 0.004) / 0.008, 0, 1); w = t * t * (3 - 2 * t)
    A2 = base + D * (1 + 0.18 * w)[:, None]
    KB[kn].data.foreach_set("co", A2.ravel())
    lid[kn] = dict(margin_verts=int((w > 0.5).sum()),
                   max_extra_mm=round(float((np.linalg.norm(A2 - A, axis=1).max()) * 1000), 2))
log["lid_closure_extend"] = lid

# rest pose
arm["jaw_open"] = 0.0
for kb in KB: kb.value = 0.0
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
bpy.context.view_layer.update()

# --- gates ---
gates = {}
gates["tongue_rest_zero"] = all(kb.value == 0 for kb in tongue.data.shape_keys.key_blocks if kb.name != "Basis")
gates["oral_smooth_all"] = all(v == 1.0 for v in log["oral_smooth"].values())
gates["rim_zigzag_down"] = all(r["zigzag_after_mm"] <= r["zigzag_before_mm"] for r in rep)
# blink ray gate: front rays at each eye, blink=1, count reaching eye object
from mathutils.bvhtree import BVHTree
def posed(jaw=0.0, **keys):
    arm["jaw_open"] = jaw
    for kb in KB: kb.value = 0.0
    for k, v in keys.items(): KB[k].value = v
    arm.update_tag(); bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def bvh_of(obj, dg):
    ev = obj.evaluated_get(dg); m = ev.to_mesh()
    V = [ev.matrix_world @ v.co for v in m.vertices]
    F = [tuple(p.vertices) for p in m.polygons]
    tree = BVHTree.FromPolygons(V, F); ev.to_mesh_clear(); return tree
for side, eye_name, kn in (("L", "MARS_EYE_L", "blink_L"), ("R", "MARS_EYE_R", "blink_R")):
    eye = bpy.data.objects[eye_name]
    V = np.array([eye.matrix_world @ v.co for v in eye.data.vertices])
    c = V.mean(0); ext = V.max(0) - V.min(0)
    for label, val in (("open", 0.0), ("closed", 1.0)):
        dg = posed(**{kn: val})
        th, te = bvh_of(head, dg), bvh_of(eye, dg)
        hit_eye_first = total = 0
        for ix in np.linspace(-0.4, 0.4, 17):
            for iz in np.linspace(-0.4, 0.4, 13):
                o = (c[0] + ix * ext[0], c[1] - 1.0, c[2] + iz * ext[2])
                d = (0, 1, 0)
                lh = th.ray_cast(o, d); le = te.ray_cast(o, d)
                if le[0] is None: continue
                total += 1
                if lh[0] is None or le[3] < lh[3]: hit_eye_first += 1
        gates[f"blink_{side}_{label}_eye_first_frac"] = round(hit_eye_first / max(total, 1), 4)
posed()
gates["blink_closed_no_white"] = (gates["blink_L_closed_eye_first_frac"] <= 0.02
                                  and gates["blink_R_closed_eye_first_frac"] <= 0.02)
log["gates"] = gates
log["gate_result"] = "PASS" if all(v is True or isinstance(v, float) for v in gates.values()) and gates["blink_closed_no_white"] else "FAIL"
json.dump(log, open(LOGP, "w"), indent=1)
print("WAVE4A_MARS", json.dumps(log))
if log["gate_result"] == "PASS":
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("SAVED", OUT)
