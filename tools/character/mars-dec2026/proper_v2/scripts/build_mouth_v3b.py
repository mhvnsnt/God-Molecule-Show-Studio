"""v3b — fix the 62 mis-weighted upper-rim verts + seat the eyeballs deeper.
Base: derived/MARS_LOD2_mouth_v3.blend (NOT proper_v2, NOT cracked LOD2).
Fix A — jaw weights by WORLD Z, not mouth-frame lz. The frame-lz split
misclassified 62 upper-rim verts (world z 0.240-0.247, y -0.42..-0.447, the
forward-bulging upper lip) as LOWER rim, giving them jaw=1. When the jaw
opened they dropped ~80 mm, stretching their faces into the blue vertical
curtain across the mouth. World-Z split: d = z_lower_lip(x) - z_vert, with
z_lower_lip interpolated from the lower-lip contour's WORLD z by world x;
w = smoothstep(-0.001, 0.002, d) (3 mm). Rim verts (within 6 mm of the loop
in the lx/lz plane) get w=1 iff their world z is below the midline
(z_lo+z_up)/2 at their x, else 0. Front/side/dread logic unchanged.
Fix B — eyeballs 5 mm deeper, per the eye-measurement job
(derived/eye_measurement/eye_placement_measurement.json): v2 orbs were
28 mm too far forward; proper_v2 eyeballs are ~2 mm PROUD of the lid plane,
correct seat is front pole 3 mm BEHIND the lid plane. Move eyeball objects
AND their eye bones +0.005 m in Y (deeper into the skull).
Output: derived/MARS_LOD2_mouth_v3b.blend + build_mouth_v3b_log.json
"""
import bpy, bmesh, json, time
import numpy as np
IN = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
t0 = time.time()
LOG = {"base": IN, "fixes": ["jaw_weights_world_z_split", "eyeballs_5mm_deeper"]}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
arm = bpy.data.objects["MARS_rig_v2"]
head = [o for o in bpy.data.objects if o.name == 'MARS_LOD2_proper'][0]
sock = [o for o in bpy.data.objects if o.name == "MARS_MOUTH_SOCK"][0]
# --- Fix B: eyeballs + eye bones 5 mm deeper (+Y) ---
for nm, bone_nm in (("MARS_EYE_L", "eye.L"), ("MARS_EYE_R", "eye.R")):
    o = bpy.data.objects[nm]
    o.location.y += 0.005
    print("moved", nm, "to", tuple(round(v,4) for v in o.location))
LOG["eyeball_shift_m"] = 0.005
# move eye bones in edit mode (head and tail +0.005 Y)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for bn in ("eye.L", "eye.R"):
    b = arm.data.edit_bones[bn]
    b.head.y += 0.005; b.tail.y += 0.005
    print("moved bone", bn, "head", tuple(round(v,4) for v in b.head))
bpy.ops.object.mode_set(mode='OBJECT')
# --- Fix A: world-Z jaw weights ---
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]
up = np.array(A["contours"]["lip_inner_upper"], dtype=float)
lo = np.array(A["contours"]["lip_inner_lower"], dtype=float)
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)
DREADS = {"dread_T": ((0, 0.02, 0.60), (0, 0.02, 0.72)), "dread_L": ((-0.34, 0.02, 0.52), (-0.44, 0.02, 0.52)),
          "dread_R": ((0.34, 0.02, 0.52), (0.44, 0.02, 0.52)), "dread_BL": ((-0.22, 0.28, 0.50), (-0.28, 0.38, 0.50)),
          "dread_BR": ((0.22, 0.28, 0.50), (0.28, 0.38, 0.50)), "dread_B": ((0, 0.34, 0.42), (0, 0.44, 0.42))}
anchors = {nm: np.array(h, dtype=float) for nm, (h, _) in DREADS.items()}
GROUP_NAMES = ["head", "jaw"] + list(DREADS.keys())
# world-z lip lines, sorted by world x
ox = np.argsort(up[:, 0]); upx, upz = up[ox, 0], up[ox, 2]
lx2 = np.argsort(lo[:, 0]); lox, loz = lo[lx2, 0], lo[lx2, 2]
def compute_weights(co):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    z_lo = np.interp(x, lox, loz)
    z_up = np.interp(x, upx, upz)
    d = z_lo - z
    w_vert = smoothstep(-0.001, 0.002, d)  # 3 mm world-Z transition at lower lip
    # rim rule in world Z
    Mx = np.array(fr["x"], dtype=float); Mz = np.array(fr["z"], dtype=float)
    org = np.array(fr["origin"], dtype=float)
    lx = (co - org) @ Mx; lz_loc = (co - org) @ Mz
    loop_pts = np.vstack([up, lo[::-1]])
    loop_lx = (loop_pts - org) @ Mx; loop_lz = (loop_pts - org) @ Mz
    ly = (co - org) @ np.array(fr["y"], dtype=float)
    dmin = np.full(len(co), 1e9)
    for i in range(len(loop_lx)):
        x1, z1 = loop_lx[i], loop_lz[i]; x2, z2 = loop_lx[(i + 1) % len(loop_lx)], loop_lz[(i + 1) % len(loop_lx)]
        dx, dz = x2 - x1, z2 - z1; L2 = dx * dx + dz * dz
        tt = np.clip(((lx - x1) * dx + (lz_loc - z1) * dz) / max(L2, 1e-12), 0, 1)
        px, pz = x1 + tt * dx, z1 + tt * dz
        dmin = np.minimum(dmin, np.hypot(lx - px, lz_loc - pz))
    is_rim = (dmin < 0.006) & (np.abs(ly) < 0.040)
    zmid = (z_lo + z_up) / 2.0
    w_vert = np.where(is_rim, np.where(z < zmid, 1.0, 0.0), w_vert)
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
# verify: upper-lip band verts with jaw_w>0.9 should now be ~0
x, y, z = co[:, 0], co[:, 1], co[:, 2]
band = (z > 0.24) & (z < 0.30) & (y < -0.35) & (np.abs(x) < 0.12)
LOG["upper_lip_band_jaw_gt0.9"] = int(((w["jaw"] > 0.9) & band).sum())
LOG["upper_lip_band_n"] = int(band.sum())
LOG["jaw_partial"] = int(((w["jaw"] > 0.05) & (w["jaw"] < 0.95)).sum())
print("upper-lip band jaw>0.9:", LOG["upper_lip_band_jaw_gt0.9"], "of", LOG["upper_lip_band_n"], "| jaw partial:", LOG["jaw_partial"])
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_mouth_v3b_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, LOG)
