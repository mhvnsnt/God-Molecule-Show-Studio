"""STEP 4 (Dec 18) — blink BUILT from the measured eye aperture, then GATED.
Replaces build_c's hand-amounted blink keys (24 mm down / 8 mm up), the hand
eye moves in build_eyes_fixed.py and the hand rolls in fix_blink_roll*.py.

Why: Dec 6 lids were moved by fixed amounts, so the closed lids never sealed
the aperture corners and the glowing eye showed through (Marq: blink wrong).
Here the closed pose is constructed so it CANNOT leave a gap:
  * lid margin = the eye's aperture rim + its 3 mm inner wall (from build_a);
  * closure line = straight line between the measured inner and outer
    corners, dropped toward the lower third (upper lid travels most, the
    lower lid lifts to meet it — Doane 1980 blink anatomy);
  * upper margin verts land ON that line minus an overlap (upper lid laps
    over the lower), lower margin verts land ON the line;
  * every margin vert is kept a clearance IN FRONT of the eyeball surface
    (the ellipsoid from build_b_auto), so the lid rolls over the ball, never
    behind it;
  * surrounding skin follows with a smooth falloff (upper ~opening*1.4,
    lower ~opening*0.7) so the lid folds instead of tearing.
Gate (fail closed), rays from 6 view angles (level, 20 deg below/above,
25 deg either side, 35 deg below) over 1.24x fissure by 2.5x opening:
  blink 1.0: 0 rays reach the eyeball before skin; white falls every frame.
Solver tries overlap / clearance / closure-height settings until it passes.
"""
import bpy, bmesh, json, math, itertools
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S2 = "/home/user/work/stream2/derived/proper_v2/"
IN = S2 + "MARS_proper_v2.blend"; OUT = S2 + "MARS_proper_v2_auto.blend"
alog = json.load(open(S2 + "scripts/build_a_log.json")); blog = json.load(open(S2 + "scripts/build_b_log.json"))
bpy.ops.wm.open_mainfile(filepath=IN)
arm = bpy.data.objects["MARS_rig_v2"]; arm["jaw_open"] = 0.0
head = bpy.data.objects["MARS_LOD2_proper"]; sk = head.data.shape_keys
for kb in sk.key_blocks: kb.value = 0.0
bpy.context.view_layer.update()
n = len(head.data.vertices)
base = np.empty(n * 3); sk.key_blocks["Basis"].data.foreach_get("co", base); base = base.reshape(n, 3)
faces = [tuple(p.vertices) for p in head.data.polygons]
bm = bmesh.new(); bm.from_mesh(head.data); bm.verts.ensure_lookup_table()
bnd = set(v.index for e in bm.edges if e.is_boundary for v in e.verts)
nbr = {v.index: [e.other_vert(v).index for e in v.link_edges] for v in bm.verts if v.index in bnd}
bm.free()
def eye_bvh(name):
    o = bpy.data.objects[name]; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); M = e.matrix_world
    return BVHTree.FromPolygons([tuple(M @ v.co) for v in e.data.vertices], [tuple(p.vertices) for p in e.data.polygons])
VIEWS = [(0, 0), (0, -20), (0, 20), (-25, 0), (25, 0), (0, -35)]
def rays(ef):
    c = np.array(ef["centre"]); ex = np.array(ef["ex"]); ez = np.array(ef["ez_up"]); gy = np.array(ef["ey_gaze"]); R = []
    for yaw, pit in VIEWS:
        ya, pa = math.radians(yaw), math.radians(pit)
        d = gy * math.cos(ya) * math.cos(pa) + ex * math.sin(ya) * math.cos(pa) + ez * math.sin(pa); d /= np.linalg.norm(d)
        for u in np.linspace(-0.62, 0.62, 25):
            for w in np.linspace(-1.25, 1.25, 15):
                p = c + ex * (u * ef["fissure"]) + ez * (w * ef["opening"] / 2); R.append((Vector(p - d * 0.25), Vector(d)))
    return R
def white(P, eb, R):
    hb = BVHTree.FromPolygons([tuple(v) for v in P], faces); k = 0
    for p, d in R:
        e = eb.ray_cast(p, d)
        if e[0] is None: continue
        h = hb.ray_cast(p, d)
        if h[0] is None or e[3] < h[3] - 0.0005: k += 1
    return k / len(R)
LOG = {}
for side, key in (("L", "eye_negX"), ("R", "eye_posX")):
    ef = alog[key]; eb_log = blog["eye_" + side]
    c = np.array(ef["centre"]); ex = np.array(ef["ex"]); ez = np.array(ef["ez_up"]); gy = np.array(ef["ey_gaze"])
    fis, opn = ef["fissure"], ef["opening"]
    a, b, cc = [v / 1000 for v in eb_log["semi_axes_mm"]]; D = eb_log["centre_depth_mm"] / 1000
    rel = base - c; px, pz, py = rel @ ex, rel @ ez, rel @ gy
    # margin = this eye's boundary loop (inner wall end) + its wall-top ring
    B = [i for i in bnd if abs(px[i]) < fis * 0.7 and abs(pz[i]) < 0.05 and abs(py[i]) < 0.04]
    M = set(B) | set(j for i in B for j in nbr[i])
    M = np.array(sorted(M))
    corner_in = M[np.argmax(px[M])]; corner_out = M[np.argmin(px[M])]
    u0, u1 = px[corner_out], px[corner_in]; z0, z1 = pz[corner_out], pz[corner_in]
    def line_z(x): return z0 + (z1 - z0) * np.clip((x - u0) / (u1 - u0), 0, 1)
    def ball_front(x, z):  # py of the eyeball's front surface (in eye frame; +py into head)
        q = 1 - (x / a) ** 2 - (z / cc) ** 2
        return np.where(q > 0, D - b * np.sqrt(np.clip(q, 0, 1)), D)
    R = rays(ef); eb = bpy.data.objects["MARS_EYE_" + side]; ebv = eye_bvh(eb.name)
    open_w = white(base, ebv, R)
    region = np.where((np.abs(px) < fis * 0.75) & (pz > -opn * 2.2) & (pz < opn * 3.2) & (np.abs(py) < 0.06))[0]
    def make_d(drop, lap_mm, clr_mm, fu, fl):
        x = px[M]; u = np.clip((x - u0) / (u1 - u0) * 2 - 1, -1, 1)
        zc = line_z(x) - drop * opn * (1 - u ** 2)
        up = pz[M] > line_z(x) - 1e-4
        tz = np.where(up, zc - lap_mm / 1000 * (1 - u ** 2), zc)
        tpy = np.minimum(py[M], ball_front(x, tz) - clr_mm / 1000 - np.where(up, 0.0015, 0.0))
        dM = np.outer(tz - pz[M], ez) + np.outer(tpy - py[M], gy)
        d = np.zeros_like(base); d[M] = dM
        # skin falloff from nearest margin vert on the same lid
        rest = np.setdiff1d(region, M)
        for lid, mask, rad in (("up", up, fu * opn), ("lo", ~up, fl * opn)):
            Ms = M[mask];
            if len(Ms) == 0: continue
            dm = dM[mask]
            sel = rest[(pz[rest] > line_z(px[rest])) == (lid == "up")]
            P2 = np.c_[px[sel], pz[sel]]; Q2 = np.c_[px[Ms], pz[Ms]]
            dist = np.sqrt(((P2[:, None, :] - Q2[None, :, :]) ** 2).sum(-1)); j = dist.argmin(1); dd = dist[np.arange(len(sel)), j]
            wgt = np.clip(1 - dd / rad, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)
            d[sel] = dm[j] * wgt[:, None]
        # every moved skin vert stays in front of the eyeball (lid rolls OVER the ball)
        mv = region[np.abs(d[region]).max(1) > 1e-6]
        nz = pz[mv] + d[mv] @ ez; npy = py[mv] + d[mv] @ gy
        lim = ball_front(px[mv], nz) - clr_mm / 1000
        push = np.minimum(npy, lim) - npy
        d[mv] += np.outer(push, gy)
        return d
    best = None; trials = []
    for drop, lap_mm, clr_mm, fu, fl in itertools.product([0.10, 0.20, 0.30], [2, 4, 6, 9], [3, 5, 8, 12], [1.4, 2.0], [0.7, 1.0, 1.4]):
        d = make_d(drop, lap_mm, clr_mm, fu, fl)
        w1 = white(base + d, ebv, R); trials.append((drop, lap_mm, clr_mm, fu, fl, round(w1, 4)))
        if w1 == 0:
            curve = [round(white(base + d * t, ebv, R), 4) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            if all(curve[i + 1] <= curve[i] + 1e-9 for i in range(4)):
                best = (drop, lap_mm, clr_mm, fu, fl, d, curve); break
    if not best:
        tb = min(trials, key=lambda t: t[-1]); print("BEST", tb)
        # diagnose: which rays see white at the best setting / at open
        dbest = make_d(*tb[:5]); hb = BVHTree.FromPolygons([tuple(v) for v in base + dbest], faces); cnt = {}
        for k, (p, dd) in enumerate(R):
            e = ebv.ray_cast(p, dd)
            if e[0] is None: continue
            h = hb.ray_cast(p, dd)
            if h[0] is None or e[3] < h[3] - 0.0005:
                vi, rem = divmod(k, 375); ui, wi = divmod(rem, 15)
                cnt.setdefault(VIEWS[vi], []).append((ui, wi))
        print("CLOSED white rays (u idx of 25, w idx of 15):", {k: v[:6] for k, v in cnt.items()})
        print("TRIALS", sorted(trials, key=lambda t: t[-1])[:6]); raise SystemExit(f"BLINK GATE FAIL eye {side}")
    drop, lap_mm, clr_mm, fu, fl, d, curve = best
    sk.key_blocks["blink_" + side].data.foreach_set("co", (base + d).reshape(-1))
    upper_travel = float(-(d[M] @ ez).min() * 1000); lower_travel = float((d[M] @ ez).max() * 1000)
    print(f"BLINK {side} BUILT+GATED: margin {len(M)} verts, closure drop {drop}, upper lap {lap_mm} mm, "
          f"clearance {clr_mm} mm in front of the ball; upper lid travels {upper_travel:.1f} mm, lower {lower_travel:.1f} mm; "
          f"white rays by frame {curve} over {len(R)} rays x 6 angles; trials {len(trials)}")
    LOG["blink_" + side] = dict(margin_verts=len(M), closure_drop=drop, upper_lap_mm=lap_mm, ball_clearance_mm=clr_mm,
                                falloff_upper=fu, falloff_lower=fl, upper_travel_mm=round(upper_travel, 1),
                                lower_travel_mm=round(lower_travel, 1), white_by_frame=curve, open_white=round(open_w, 4),
                                rays=len(R), view_angles=VIEWS, gate="PASS", trials=len(trials))
for kb in sk.key_blocks: kb.value = 0.0
arm["eyes_look"] = "CANON_WHITE_GLOW"
json.dump(LOG, open(S2 + "scripts/build_d_blink_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)
