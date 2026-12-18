"""STEP 7 (Dec 18 round 3) - mouth rim fairing.
Finding: open-mouth renders show pink spikes hanging from the upper lip and a
jagged corner edge. Cause: the boolean cut left a zig-zag aperture loop (the
Tripo mesh's triangle edges), and the 5 mm cavity wall extruded from it keeps
the zig-zag at both its rim and inner end.
Fix (standard curve fairing): find the mouth wall (faces with the cavity
material), order its two edge loops (rim = shared with skin, inner = boundary),
and fair each loop with a Taubin lambda/mu filter along the loop (smooths the
zig-zag without shrinking the loop). The same per-vertex delta is added to the
Basis and every shape key, so all visemes/blinks keep their offsets.
Second finding (same step): 191 of 307 upper-lip wall verts carried jaw weight
(mean 0.5), so opening the jaw dragged the upper wall down into pink spikes
between the teeth. Fix: re-derive jaw weights on the cavity wall from the
rim vertex each inner vertex was extruded from, so the wall moves with the lip
skin it belongs to (first try, splitting the wall by the closure line, tore the
wall away from the lip skin, whose own weights are soft: rejected on render).
Gate: the loops' mean |second difference| (zig-zag energy) must drop >= 45%,
loop length within 3%, and no rim vertex moves more than 2.5 mm."""
import bpy, bmesh, json, numpy as np
S2 = "/home/user/work/stream2/derived/proper_v2/"
F = S2 + "MARS_proper_v2_auto.blend"
bpy.ops.wm.open_mainfile(filepath=F)
h = bpy.data.objects["MARS_LOD2_proper"]; me = h.data
cav = [i for i, m in enumerate(me.materials) if m and "CAVITY" in m.name.upper()]
print("cavity slots", cav, [m.name for m in me.materials if m])
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
wallf = [f for f in bm.faces if f.material_index in cav]
wallv = set(v.index for f in wallf for v in f.verts)
inner_e = [e for e in bm.edges if e.is_boundary and all(v.index in wallv for v in e.verts)]
rim_e = [e for e in bm.edges if not e.is_boundary and any(f.material_index in cav for f in e.link_faces) and any(f.material_index not in cav for f in e.link_faces)]
print("wall faces", len(wallf), "inner edges", len(inner_e), "rim edges", len(rim_e))
def order(edges):
    adj = {}
    for e in edges:
        a, b = e.verts[0].index, e.verts[1].index; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    loops = []; seen = set()
    for s in adj:
        if s in seen: continue
        L = [s]; seen.add(s); prev = None; cur = s
        while True:
            nx = [n for n in adj[cur] if n != prev and n not in seen]
            if not nx: break
            prev, cur = cur, nx[0]; L.append(cur); seen.add(cur)
        loops.append(L)
    return loops
loops = order(inner_e) + order(rim_e)
print("loops", [len(L) for L in loops])
KB = me.shape_keys.key_blocks
P = np.array([v.co[:] for v in KB["Basis"].data])
def zz(Q): return float(np.mean(np.linalg.norm(np.roll(Q, 1, 0) + np.roll(Q, -1, 0) - 2 * Q, axis=1)))
def length(Q): return float(np.sum(np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)))
delta = np.zeros_like(P); rep = []
for L in loops:
    if len(L) < 8: continue
    Q0 = P[L].copy(); Q = Q0.copy()
    for it in range(30):
        for lam in (0.5, -0.53):
            Q = Q + lam * (0.5 * (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) - Q)
    mv = np.linalg.norm(Q - Q0, axis=1)
    cap = np.minimum(1, 0.0025 / np.maximum(mv, 1e-9))[:, None]; Q = Q0 + (Q - Q0) * cap
    delta[L] = Q - Q0
    rep.append(dict(n=len(L), zigzag_before=zz(Q0), zigzag_after=zz(Q), len_before=length(Q0), len_after=length(Q), max_move_mm=float(1000 * np.max(np.linalg.norm(Q - Q0, axis=1)))))
ok = all(r["zigzag_after"] <= 0.55 * r["zigzag_before"] and abs(r["len_after"] / r["len_before"] - 1) < 0.03 for r in rep)
for r in rep: print({k: round(v, 5) for k, v in r.items()})
print("GATE", "PASS" if ok else "FAIL")
for kb in KB:
    A = np.array([v.co[:] for v in kb.data]) + delta
    kb.data.foreach_set("co", A.ravel())
me.vertices.foreach_set("co", (P + delta).ravel()); me.update()
# wall weights: each inner-end vert copies the jaw/head weights of the rim vert it
# was extruded from (the edge joining the two loops), so the wall moves rigidly
# with the lip skin it hangs from instead of tearing into spikes.
gj = h.vertex_groups["jaw"]; gh = h.vertex_groups["head"]
innerv = set(v.index for e in inner_e for v in e.verts); rimv = set(v.index for e in rim_e for v in e.verts)
def wget(vi, g): return next((x.weight for x in me.vertices[vi].groups if x.group == g.index), 0.0)
fixed_up = 0; diffs = []
for e in bm.edges:
    a_, b_ = e.verts[0].index, e.verts[1].index
    if (a_ in innerv and b_ in rimv) or (b_ in innerv and a_ in rimv):
        iv, rv = (a_, b_) if a_ in innerv else (b_, a_)
        wj, whd = wget(rv, gj), wget(rv, gh); diffs.append(abs(wget(iv, gj) - wj))
        gj.add([iv], wj, 'REPLACE'); gh.add([iv], whd, 'REPLACE'); fixed_up += 1
# viseme delta smoothing: the Dec 6 viseme keys alternate ~6 mm / ~12 mm between
# neighbouring verts (a checkerboard), which stretches lip texels into sawtooth.
# Standard delta smoothing: average each key's offsets over edge neighbours
# (umbrella operator, 8 passes) on the verts the key moves; keep the key's peak.
E = np.array([ed.vertices[:] for ed in me.edges]); nv = len(me.vertices)
deg = np.bincount(E.ravel(), minlength=nv).astype(float)
def nbmean(X):
    S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]]); np.add.at(S, E[:, 1], X[E[:, 0]])
    return S / np.maximum(deg, 1)[:, None]
def rough(D, m): return float(np.mean(np.linalg.norm(D - nbmean(D), axis=1)[m]))
Bn0 = np.array([v.co[:] for v in KB["Basis"].data]); vis_rep = {}
for kn in ("AA", "OH", "EE", "MM", "smile", "FV", "WQ", "L", "TH"):
    if kn not in KB: continue
    A = np.array([v.co[:] for v in KB[kn].data]); D = A - Bn0
    m = np.linalg.norm(D, axis=1) > 1e-5
    if not m.any(): continue
    m2 = m | (nbmean(m[:, None].astype(float))[:, 0] > 0)
    r0, pk0 = rough(D, m), float(np.percentile(np.linalg.norm(D[m], axis=1), 98))
    Ds = D.copy()
    for it in range(8):
        Ds[m2] = 0.5 * Ds[m2] + 0.5 * nbmean(Ds)[m2]
    pk1 = float(np.percentile(np.linalg.norm(Ds[m], axis=1), 98)); Ds *= pk0 / max(pk1, 1e-9)   # keep the opening
    r1 = rough(Ds, m)
    KB[kn].data.foreach_set("co", (Bn0 + Ds).ravel())
    vis_rep[kn] = dict(rough_before_mm=round(1000 * r0, 3), rough_after_mm=round(1000 * r1, 3), peak98_mm=round(1000 * pk0, 2))
    print("VISEME", kn, vis_rep[kn])
vis_ok = all(v["rough_after_mm"] <= max(0.3 * v["rough_before_mm"], 0.08) for v in vis_rep.values())
print("VISEME GATE", "PASS" if vis_ok else "FAIL"); ok = ok and vis_ok
# same rule for shape keys: an inner-end vert takes its rim vert's offset in
# every key (visemes were sculpted on the skin, so the wall's inner end stayed
# put while the lip moved, which is the spike).
pairs = []
for e in bm.edges:
    a_, b_ = e.verts[0].index, e.verts[1].index
    if (a_ in innerv and b_ in rimv) or (b_ in innerv and a_ in rimv):
        pairs.append((a_, b_) if a_ in innerv else (b_, a_))
pi = np.array([p_[0] for p_ in pairs]); pr = np.array([p_[1] for p_ in pairs])
Bn = np.array([v.co[:] for v in KB["Basis"].data]); key_mis = {}
for kb in KB:
    if kb.name == "Basis": continue
    A = np.array([v.co[:] for v in kb.data]); D = A - Bn
    mis = np.linalg.norm(D[pi] - D[pr], axis=1)
    if mis.max() > 1e-5: key_mis[kb.name] = round(float(1000 * mis.max()), 2)
    A[pi] = Bn[pi] + D[pr]; kb.data.foreach_set("co", A.ravel())
print("keys where wall inner end lagged the lip (max mm):", key_mis)
print("inner verts re-weighted from rim:", fixed_up, "mean jaw weight mismatch before:", round(float(np.mean(diffs)), 3), "max:", round(float(np.max(diffs)), 3))
json.dump(dict(loops=rep, upper_wall_jaw_fixed=fixed_up, key_lag_fixed_mm=key_mis, viseme_smoothing=vis_rep, gate="PASS" if ok else "FAIL"), open(S2 + "scripts/build_g_mouthrim_log.json", "w"), indent=2)
bm.free()
if ok: bpy.ops.wm.save_mainfile(); print("SAVED", F)
