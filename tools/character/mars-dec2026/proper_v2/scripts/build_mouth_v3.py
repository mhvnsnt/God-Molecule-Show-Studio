"""STEP v3 — fix the jaw-open deformation + flaky jaw driver on proper_v2.
Own script, Blender 5.2.4 LTS. Loads derived/proper_v2/MARS_proper_v2.blend,
does NOT re-derive the head, does NOT re-cut anything, does NOT re-derive GNM.
Fix 1 — jaw_open drivers REMOVED. In headless Blender the two drivers
(pose.bones["jaw"].rotation_euler / .location, driven by arm["jaw_open"])
did NOT fire reliably on reload: evaluated jaw rotation stayed 0.0 in
three separate diagnostic sessions, and renders with jaw_open=1.0 came out
closed in some runs and open in others. A manual pose was also overwritten
back to 0 by the driver (jaw_open=0 in the file). The property arm["jaw_open"]
is KEPT as a documented animator control (0..1), but the pose script now sets
the jaw bone rotation (15 deg) + slide (-45 mm) DIRECTLY in POSE mode.
Fix 2 — jaw weights made CRISP at the lip line. build_c used
smoothstep(-0.002, 0.020, d) — a 22 mm falloff band below the lower lip in
which verts move part-way with the jaw. Faces spanning that band stretch up
to ~75 mm * weight-difference when the jaw opens: the "weighted shard"
curtain across the mouth. v3 uses smoothstep(-0.001, 0.002, d) — a 3 mm
transition at the lip line. Lips separate cleanly, like a real mouth.
Rim verts keep the crisp split already in build_c (upper rim -> head 0,
lower rim -> jaw 1, no partials: verified 227 w0 / 238 w1 / 0 partial).
All other weight logic (front/side falloff, dread groups, sock head/jaw)
is unchanged from build_c.
Output: derived/MARS_LOD2_mouth_v3.blend + build_mouth_v3_log.json
"""
import bpy, bmesh, json, math, time
import numpy as np
from mathutils import Vector
IN = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
t0 = time.time()
LOG = {"base": IN, "fixes": ["drivers_removed", "jaw_weights_crisp_3mm"]}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
arm = bpy.data.objects["MARS_rig_v2"]
head = [o for o in bpy.data.objects if o.name == 'MARS_LOD2_proper'][0]
sock = [o for o in bpy.data.objects if o.name == "MARS_MOUTH_SOCK"][0]
# --- Fix 1: remove jaw drivers ---
if arm.animation_data:
    n = len(arm.animation_data.drivers)
    for fc in list(arm.animation_data.drivers):
        arm.driver_remove(fc.data_path, fc.array_index)
    LOG["drivers_removed"] = n
    print("drivers removed:", n)
else:
    LOG["drivers_removed"] = 0
arm["jaw_open"] = 0.0
# --- Fix 2: crisp weights (build_c compute_weights, 3 mm falloff) ---
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]
up = np.array(A["contours"]["lip_inner_upper"], dtype=float)
lip_xs = up[:, 0]; lip_zs = up[:, 2]
order = np.argsort(lip_xs); lip_xs, lip_zs = lip_xs[order], lip_zs[order]
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)
DREADS = {"dread_T": ((0, 0.02, 0.60), (0, 0.02, 0.72)), "dread_L": ((-0.34, 0.02, 0.52), (-0.44, 0.02, 0.52)),
          "dread_R": ((0.34, 0.02, 0.52), (0.44, 0.02, 0.52)), "dread_BL": ((-0.22, 0.28, 0.50), (-0.28, 0.38, 0.50)),
          "dread_BR": ((0.22, 0.28, 0.50), (0.28, 0.38, 0.50)), "dread_B": ((0, 0.34, 0.42), (0, 0.44, 0.42))}
anchors = {nm: np.array(h, dtype=float) for nm, (h, _) in DREADS.items()}
GROUP_NAMES = ["head", "jaw"] + list(DREADS.keys())
def compute_weights(co):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    Mx = np.array(fr["x"], dtype=float); Mz = np.array(fr["z"], dtype=float)
    lx = (co - np.array(fr["origin"], dtype=float)) @ Mx
    lz_loc = (co - np.array(fr["origin"], dtype=float)) @ Mz
    lo = np.array(A["contours"]["lip_inner_lower"], dtype=float)
    lo_lx = (lo - np.array(fr["origin"], dtype=float)) @ Mx
    lo_lz = (lo - np.array(fr["origin"], dtype=float)) @ Mz
    o2 = np.argsort(lo_lx); lo_lx, lo_lz = lo_lx[o2], lo_lz[o2]
    lz_lo = np.interp(lx, lo_lx, lo_lz)
    lz_up = np.interp(lx, lip_xs, lip_zs)
    d = lz_lo - lz_loc
    w_vert = smoothstep(-0.001, 0.002, d)  # v3: 3 mm transition, was 22 mm
    loop_pts = np.vstack([up, lo[::-1]])
    loop_lx = (loop_pts - np.array(fr["origin"], dtype=float)) @ Mx
    loop_lz = (loop_pts - np.array(fr["origin"], dtype=float)) @ Mz
    ly = (co - np.array(fr["origin"], dtype=float)) @ np.array(fr["y"], dtype=float)
    dmin = np.full(len(co), 1e9)
    for i in range(len(loop_lx)):
        x1, z1 = loop_lx[i], loop_lz[i]; x2, z2 = loop_lx[(i + 1) % len(loop_lx)], loop_lz[(i + 1) % len(loop_lx)]
        dx, dz = x2 - x1, z2 - z1; L2 = dx * dx + dz * dz
        tt = np.clip(((lx - x1) * dx + (lz_loc - z1) * dz) / max(L2, 1e-12), 0, 1)
        px, pz = x1 + tt * dx, z1 + tt * dz
        dmin = np.minimum(dmin, np.hypot(lx - px, lz_loc - pz))
    is_rim = (dmin < 0.006) & (np.abs(ly) < 0.040)
    mid = (lz_lo + lz_up) / 2.0
    w_vert = np.where(is_rim, np.where(lz_loc < mid, 1.0, 0.0), w_vert)
    front = smoothstep(0.10, 0.30, -y)
    side = 1.0 - smoothstep(0.28, 0.34, np.abs(x))
    w_jaw = w_vert * front * side
    dread_region = ((z > 0.55) & (y > -0.10)) | ((y > 0.12) & (z > 0.35)) | ((np.abs(x) > 0.33) & (z > 0.35))
    w_jaw = np.where(dread_region, 0.0, w_jaw)
    w_dread = np.where(dread_region, 0.4, 0.0)
    nearest = np.zeros(len(co), dtype=int)
    if dread_region.any():
        pts = co[dread_region]
        anc = np.stack([anchors[nm] for nm in DREADS])
        dist = ((pts[:, None, :] - anc[None, :, :]) ** 2).sum(-1)
        nearest[dread_region] = dist.argmin(axis=1)
    w_head = np.clip(1.0 - w_jaw - w_dread, 0.0, 1.0)
    out = {"head": w_head, "jaw": w_jaw}
    for i, nm in enumerate(DREADS):
        out[nm] = np.where(dread_region & (nearest == i), w_dread, 0.0)
    return out
def apply_weights(obj, weights, groups):
    # clear all groups first so old partial values do not survive
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    for gname in groups:
        obj.vertex_groups.new(name=gname)
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    deform = bm.verts.layers.deform.verify()
    idx = {g: obj.vertex_groups[g].index for g in groups}
    for v in bm.verts:
        dv = v[deform]
        for g in groups:
            w = float(weights[g][v.index])
            if w > 0.0005:
                dv[idx[g]] = w
    bm.to_mesh(me); bm.free()
n = len(head.data.vertices)
co = np.empty(n * 3, dtype=float); head.data.vertices.foreach_get("co", co); co = co.reshape(n, 3)
w = compute_weights(co)
apply_weights(head, w, GROUP_NAMES)
ns = len(sock.data.vertices)
cos = np.empty(ns * 3, dtype=float); sock.data.vertices.foreach_get("co", cos); cos = cos.reshape(ns, 3)
ws = compute_weights(cos)
apply_weights(sock, {"head": ws["head"], "jaw": ws["jaw"]}, ["head", "jaw"])
for obj in (head, sock):
    obj.parent = arm; obj.parent_type = 'OBJECT'
    obj.matrix_parent_inverse = arm.matrix_world.inverted() @ obj.matrix_world
LOG["weight_stats"] = {
    "jaw_gt0.5": int((w["jaw"] > 0.5).sum()), "jaw_partial_0.05_0.95": int(((w["jaw"] > 0.05) & (w["jaw"] < 0.95)).sum()),
    "jaw_gt0": int((w["jaw"] > 0.01).sum()), "head_w0": int((w["head"] == 0).sum())}
print("weight stats:", LOG["weight_stats"])
# verify drivers gone, jaw bone still exists
print("drivers left:", len(arm.animation_data.drivers) if arm.animation_data else 0)
print("bones:", [b.name for b in arm.data.bones])
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_mouth_v3_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, LOG)
