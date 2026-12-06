"""STEP 3 — full facial rig on the cut, fitted clean head.
Own script for this job.
- Armature MARS_rig_v2 (12 bones): root, neck, head, jaw, eye.L, eye.R,
  6 dread bones. Rigify is NOT used: it is a full-body metarig and there is
  no body here — a floating statue head gets a standard Blender armature +
  shape keys, which is the standard facial-rig approach for a head-only asset.
- Jaw hinge calibrated analytically so chin drop is ~38 mm at 20 degrees
  (v1 rig reference) and ~55 mm at 28 degrees (jaw 100%).
- Weights by measured regions (bmesh deform layer, one pass): jaw = lower
  lip / chin / lower face with a smooth falloff above the lip line; dreads =
  0.4 to the nearest dread bone, 0.6 head; everything else head.
- Shape keys: blink_L/R (lids roll down over the eyeball), AA/OH/EE/MM/smile.
- Bone parenting: upper teeth+gums -> head, lower teeth+gums+tongue -> jaw,
  eyeballs -> eye bones, socket discs -> head. Sock gets the armature
  modifier (head/jaw weights) so its lower half follows the jaw.
"""
import bpy, bmesh, json, math, time
import numpy as np
from mathutils import Vector, Matrix

IN = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_work_fitted.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
LOGP = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json"
BLOG = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_b_log.json"
t0 = time.time()
LOG = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
head = [o for o in bpy.data.objects if o.name == 'MARS_LOD2_proper'][0]
blog = json.load(open(BLOG)); alog = json.load(open(LOGP))
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]; MOUTH_C = Vector(fr["origin"]); My = Vector(fr["y"])

# ---------- jaw hinge calibration (analytic, rotation about world X) ----------
chin = np.array([-0.025, -0.462, 0.032]); incisor = np.array([-0.03, -0.40, 0.21]); lip = np.array([-0.037, -0.431, 0.236])
# Hinge at the condyle (ear level, z 0.35, y -0.13) — the anatomically real
# pivot. A low puppet hinge made the chin swing 101 mm BACKWARD at 20 deg
# (measured); the condyle hinge + a forward slide (real condylar translation)
# gives a real open: chin down ~75 mm. Rotation alone swings the chin
# ~94 mm back; the 45 mm forward slide cancels about half of that —
# measured chin back +48.5 mm at jaw 100% (jaw verify in this script).
# Increasing the slide to 60 mm would cut the back-swing to ~33 mm but push
# the lower teeth ~15 mm forward of the upper teeth; 45 mm is kept.
HINGE = np.array([-0.03, -0.13, 0.35])
JAW_MAX_DEG = 15.0   # jaw 100%
JAW_SLIDE_M = 0.045  # forward slide at jaw 100%
def drop(P, H, deg):
    th = math.radians(deg)
    dy, dz = P[1] - H[1], P[2] - H[2]
    # Rx(+th): z' = dy*sin + dz*cos ; drop = dz - z'
    return float(dz - (dy * math.sin(th) + dz * math.cos(th)))
for _deg in (7.5, 15.0):
    print(f"hinge {HINGE} (rotation only): {_deg}deg chin drop {drop(chin,HINGE,_deg)*1000:.0f}mm, "
          f"incisor {drop(incisor,HINGE,_deg)*1000:.0f}mm, lip {drop(lip,HINGE,_deg)*1000:.0f}mm")
LOG["jaw_hinge"] = [float(v) for v in HINGE]
LOG["jaw_drops_mm_rotation_only"] = dict(chin_7p5=round(drop(chin, HINGE, 7.5) * 1000, 1), chin_15=round(drop(chin, HINGE, 15) * 1000, 1),
                           incisor_7p5=round(drop(incisor, HINGE, 7.5) * 1000, 1), incisor_15=round(drop(incisor, HINGE, 15) * 1000, 1),
                           lip_7p5=round(drop(lip, HINGE, 7.5) * 1000, 1), lip_15=round(drop(lip, HINGE, 15) * 1000, 1))
LOG["jaw_max_deg"] = JAW_MAX_DEG; LOG["jaw_slide_m"] = JAW_SLIDE_M

# ---------- armature ----------
arm_data = bpy.data.armatures.new("MARS_rig_v2")
arm = bpy.data.objects.new("MARS_rig_v2", arm_data)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones
def bone(name, h, t, parent=None):
    b = eb.new(name); b.head = Vector(h); b.tail = Vector(t)
    if parent: b.parent = eb[parent]
    return b
bone("root", (0, 0, 0.42), (0, 0, 0.52))
bone("neck", (0, 0, 0.05), (0, 0, 0.42), "root")
bone("head", (0, 0, 0.42), (0, 0, 0.62), "neck")
bone("jaw", tuple(HINGE), (HINGE[0], HINGE[1], HINGE[2] - 0.20), "head")  # straight down: local X == world X
ball_L = blog["eye_negX"]["ball_centre"]; ball_R = blog["eye_posX"]["ball_centre"]
fL = -np.array(alog["eye_negX"]["ey_gaze"]); fR = -np.array(alog["eye_posX"]["ey_gaze"])
bone("eye.L", tuple(ball_L), tuple(np.array(ball_L) + fL * 0.03), "head")
bone("eye.R", tuple(ball_R), tuple(np.array(ball_R) + fR * 0.03), "head")
DREADS = {
    "dread_T": ((0, 0.02, 0.60), (0, 0.02, 0.72)),
    "dread_L": ((-0.34, 0.02, 0.52), (-0.44, 0.02, 0.52)),
    "dread_R": ((0.34, 0.02, 0.52), (0.44, 0.02, 0.52)),
    "dread_BL": ((-0.22, 0.28, 0.50), (-0.28, 0.38, 0.50)),
    "dread_BR": ((0.22, 0.28, 0.50), (0.28, 0.38, 0.50)),
    "dread_B": ((0, 0.34, 0.42), (0, 0.44, 0.42)),
}
for nm, (h, tt) in DREADS.items():
    bone(nm, h, tt, "head")
bpy.ops.object.mode_set(mode='OBJECT')
LOG["bones"] = [b.name for b in arm_data.bones]
print("bones:", LOG["bones"])

# ---------- weights (one bmesh pass over the head) ----------
# lip line z(x) from the inner upper contour
up = np.array(A["contours"]["lip_inner_upper"], dtype=float)
lip_xs = up[:, 0]; lip_zs = up[:, 2]
order = np.argsort(lip_xs); lip_xs, lip_zs = lip_xs[order], lip_zs[order]
def lip_z(x):
    return float(np.interp(x, lip_xs, lip_zs))
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)
anchors = {nm: np.array(h, dtype=float) for nm, (h, _) in DREADS.items()}
GROUP_NAMES = ["head", "jaw"] + list(DREADS.keys())
for gname in GROUP_NAMES:
    head.vertex_groups.new(name=gname)
sock = [o for o in bpy.data.objects if o.name == "MARS_MOUTH_SOCK"][0]
for gname in ["head", "jaw"]:
    sock.vertex_groups.new(name=gname)

def compute_weights(co):
    """co: (N,3) numpy. Returns dict group->weights array."""
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    # jaw: below the lip line, front of face, inside jaw width.
    # Lip line is measured in the mouth FRAME (local x/z), not world z:
    # the lip line curves, and world-z alone puts the lower rim at w~0
    # (the v2 failure: lower lip barely dropping at the mouth centre).
    Mx = np.array(fr["x"], dtype=float); Mz = np.array(fr["z"], dtype=float)
    lx = (co - np.array(fr["origin"], dtype=float)) @ Mx
    lz_loc = (co - np.array(fr["origin"], dtype=float)) @ Mz
    # Jaw weight across the lip line.
    # The lip margin is ONE thin edge: the upper and lower lip contours are
    # only 1-4 mm apart, so a hard 0/1 split on the rim (the first pass)
    # put neighbouring verts on opposite sides of the jaw and stretched
    # their shared faces into long spikes when the jaw opened — Marquis's
    # "weighted shard". The fix has two parts:
    #  (a) the lip MARGIN itself is split by nearest contour — a rim vert
    #      belongs to the lip it sits on (upper -> 0, lower -> 1), blended
    #      over 1.5 mm so the two corner verts, where the contours meet,
    #      ride at 0.5. Upper and lower rim verts share NO face (they meet
    #      only at the corners), so this split cannot spike.
    #  (b) the skin AROUND the line ramps smoothly: 0 at 8 mm above the
    #      lip midline, 1 at 8 mm below it, so the lip stretches over
    #      16 mm of soft tissue instead of one face.
    # (a) fades into (b) over 2-6 mm from the loop.
    # NOTE: lz_up must be in the mouth FRAME coords (like lz_lo), NOT the
    # world coords of the contour. First fix attempt used lip_xs/lip_zs
    # (world x/z, ~0.235 m) against frame lz_loc (~0.09) — that put the
    # "midline" ~117 mm above the real lip line and weighted the whole
    # lower face (nose bridge, cheeks) to the jaw: measured 8.1x face
    # stretch, 598 faces over 2.5x. Frame coords here.
    upf = (up - np.array(fr["origin"], dtype=float))
    up_lx = upf @ Mx; up_lz = upf @ Mz
    o1 = np.argsort(up_lx); up_lx, up_lz = up_lx[o1], up_lz[o1]
    lo = np.array(A["contours"]["lip_inner_lower"], dtype=float)
    lo_lx = (lo - np.array(fr["origin"], dtype=float)) @ Mx
    lo_lz = (lo - np.array(fr["origin"], dtype=float)) @ Mz
    o2 = np.argsort(lo_lx); lo_lx, lo_lz = lo_lx[o2], lo_lz[o2]
    lz_lo = np.interp(lx, lo_lx, lo_lz)
    lz_up = np.interp(lx, up_lx, up_lz)
    # Near the mouth CORNERS the upper and lower lips meet at a single
    # vertex, so a sharp 0/1 split there stretches the corner faces
    # (measured 13x, 331 faces over 2.5x). Widen BOTH the margin split and
    # the surface ramp near the corners so the transition spreads over
    # ~30 mm of tissue instead of one face; the centre 150 mm of the lip
    # line stays crisp (upper 0, lower 1).
    lx_min = float(min(up_lx.min(), lo_lx.min())); lx_max = float(max(up_lx.max(), lo_lx.max()))
    dc = np.minimum(lx - lx_min, lx_max - lx)  # distance to nearest corner (frame x)
    cnr = np.clip((0.030 - dc) / 0.030, 0, 1)  # 1 at the corners, 0 past 30 mm in
    s = (lz_lo + lz_up) / 2.0 - lz_loc  # >0 below the lip midline
    hw_s = 0.008 + 0.022 * cnr  # surface ramp half-width: 8 mm centre, 30 mm at corners
    t_s = np.clip((s + hw_s) / (2 * hw_s), 0, 1)
    w_surf = t_s * t_s * (3 - 2 * t_s)
    du = np.abs(lz_loc - lz_up); dl = np.abs(lz_loc - lz_lo)
    bw = 0.0015 + 0.012 * cnr  # margin split blend: 1.5 mm centre, 13.5 mm at corners
    t_side = np.clip((du - dl + bw) / (2 * bw), 0, 1)
    w_side = t_side * t_side * (3 - 2 * t_side)
    dmin = np.minimum(du, dl)
    rim_infl = 1.0 - smoothstep(0.002, 0.006, dmin)
    w_vert = w_surf * (1.0 - rim_infl) + w_side * rim_infl
    front = smoothstep(0.10, 0.30, -y)  # 0 at y=-0.10 (side/back), 1 at y=-0.30 (front face)
    side = 1.0 - smoothstep(0.28, 0.34, np.abs(x))
    w_jaw = w_vert * front * side
    # dreads: top / back / sides of the hair mass
    dread_region = ((z > 0.55) & (y > -0.10)) | ((y > 0.12) & (z > 0.35)) | ((np.abs(x) > 0.33) & (z > 0.35))
    w_jaw = np.where(dread_region, 0.0, w_jaw)
    w_dread = np.where(dread_region, 0.4, 0.0)
    # nearest dread anchor per vert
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
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    deform = bm.verts.layers.deform.verify()
    idx = {g: obj.vertex_groups[g].index for g in groups}
    # bmesh deform layer indices map to vertex-group indices
    for v in bm.verts:
        dv = v[deform]
        for g in groups:
            w = float(weights[g][v.index])
            if w > 0.0005:
                dv[idx[g]] = w
    bm.to_mesh(me); bm.free()

n = len(head.data.vertices)
co = np.empty(n * 3, dtype=float)
head.data.vertices.foreach_get("co", co)
co = co.reshape(n, 3)
w = compute_weights(co)
print("weight stats: jaw verts>0.5:", int((w["jaw"] > 0.5).sum()), " jaw>0:", int((w["jaw"] > 0.01).sum()),
      " dread verts:", int((w["dread_T"] + w["dread_L"] + w["dread_R"] + w["dread_BL"] + w["dread_BR"] + w["dread_B"] > 0).sum()))
apply_weights(head, w, GROUP_NAMES)
# sock weights (head/jaw only)
ns = len(sock.data.vertices)
cos = np.empty(ns * 3, dtype=float)
sock.data.vertices.foreach_get("co", cos)
cos = cos.reshape(ns, 3)
ws = compute_weights(cos)
apply_weights(sock, {"head": ws["head"], "jaw": ws["jaw"]}, ["head", "jaw"])
# object-parent the skinned meshes to the armature (standard setup; the
# Armature modifier does the deforming, the parent carries the transform —
# without this the GLB exporter warns "Armature must be the parent").
for obj in (head, sock):
    obj.parent = arm
    obj.parent_type = 'OBJECT'
    obj.matrix_parent_inverse = arm.matrix_world.inverted() @ obj.matrix_world
# armature modifiers
for obj in (head, sock):
    mod = obj.modifiers.new("MARS_rig", "ARMATURE")
    mod.object = arm
    mod.use_vertex_groups = True
print("armature modifiers added; head groups:", [g.name for g in head.vertex_groups])

# ---------- bone parenting for oral parts / eyes ----------
def parent_to_bone(obj, bone_name):
    # operator parenting: active bone must be set in OBJECT mode (setting it
    # in pose mode is what failed before with "No active bone").
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = arm
    arm.data.bones.active = arm.data.bones[bone_name]
    arm.select_set(True)
    obj.select_set(True)
    bpy.ops.object.parent_set(type='BONE', keep_transform=True)
    bpy.ops.object.select_all(action='DESELECT')
    print(f"parented {obj.name} -> bone {bone_name} (parent_bone={obj.parent_bone}) "
          f"world trans {tuple(round(v,4) for v in obj.matrix_world.translation)}")
for name, bname in [("MARS_TEETH_UPPER", "head"), ("MARS_GUMS_UPPER", "head"),
                    ("MARS_TEETH_LOWER", "jaw"), ("MARS_GUMS_LOWER", "jaw"),
                    ("MARS_TONGUE", "jaw"), ("MARS_EYE_L", "eye.L"), ("MARS_EYE_R", "eye.R"),
                    ("MARS_SOCKET_L", "head"), ("MARS_SOCKET_R", "head"),
                    ("MARS_SOCKET_CUP_L", "head"), ("MARS_SOCKET_CUP_R", "head")]:
    ob = bpy.data.objects.get(name)
    if ob: parent_to_bone(ob, bname)
    else: print("MISSING", name)

# ---------- shape keys on the head mesh ----------
def add_key(obj, name, new_co):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis")
    kb = obj.shape_key_add(name=name)
    kb.data.foreach_set("co", np.asarray(new_co, dtype=float).reshape(-1))
    return kb
base = co.copy()
# blink keys
for side, ef in [("L", alog["eye_negX"]), ("R", alog["eye_posX"])]:
    centre = np.array(ef["centre"], dtype=float)
    ex = np.array(ef["ex"], dtype=float); ez_up = np.array(ef["ez_up"], dtype=float)
    ey_gaze = np.array(ef["ey_gaze"], dtype=float)
    hw = ef["fissure"] / 2.0
    d = co - centre
    dx = d @ ex; dz = d @ ez_up; dy = d @ ey_gaze
    front = (np.abs(dy) < 0.012) & (np.abs(dx) < hw + 0.012)
    fx = np.clip(1 - (dx / hw) ** 2, 0, 1)
    up_mask = front & (dz > 0.002)
    up_fall = fx * np.clip((0.036 - dz) / 0.023, 0, 1) * (dz > 0.002)
    lo_mask = front & (dz < -0.002)
    lo_fall = fx * np.clip((0.036 + dz) / 0.023, 0, 1) * (dz < -0.002)
    disp = np.zeros_like(co)
    disp += (-ez_up * 0.024)[None, :] * up_fall[:, None]
    disp += (ey_gaze * 0.004)[None, :] * up_fall[:, None]  # roll back over the ball
    disp += (ez_up * 0.008)[None, :] * lo_fall[:, None]
    add_key(head, f"blink_{side}", base + disp)
    print(f"blink_{side}: verts moved {int((np.abs(disp).max(axis=1) > 0.001).sum())}, max {np.abs(disp).max():.4f} m")
# mouth keys
lip_c = np.array(fr["origin"], dtype=float)
# Falloff from the LIP LINE (3D distance to the measured inner-lip loop),
# not from the mouth centre: the centre-based falloff (radius 0.10 m) put
# the mouth corners outside the falloff, so EE/smile barely moved anything
# (measured max 1.9 mm / 1.0 mm). On the line the keys are full strength
# (corners included) and fade over ~50 mm of surrounding lip/cheek.
loop3 = np.vstack([up, np.array(A["contours"]["lip_inner_lower"], dtype=float)[::-1]])
d_line = np.full(len(co), 1e9)
for _i in range(len(loop3)):
    _a = loop3[_i]; _b = loop3[(_i + 1) % len(loop3)]
    _ab = _b - _a; _L2 = float(_ab @ _ab)
    _tt = np.clip(((co - _a) @ _ab) / max(_L2, 1e-12), 0, 1)
    _px = _a + _tt[:, None] * _ab
    d_line = np.minimum(d_line, np.linalg.norm(co - _px, axis=1))
band = (co[:, 1] < -0.36) & (np.abs(co[:, 0] - lip_c[0]) < 0.13)
fall = np.clip(1 - (d_line / 0.05) ** 2, 0, 1) * band
lz = np.interp(co[:, 0], lip_xs, lip_zs)
upper = co[:, 2] > lz
lower = ~upper
corner = np.clip((np.abs(co[:, 0] - lip_c[0]) - 0.07) / 0.04, 0, 1)
outward = np.sign(co[:, 0] - lip_c[0])
keys = {}
keys["AA"] = np.zeros_like(co)
keys["AA"][:, 2] += np.where(upper, 0.006, -0.012) * fall
keys["AA"][:, 0] += outward * corner * 0.003 * fall
keys["OH"] = np.zeros_like(co)
keys["OH"][:, 1] += -0.008 * fall
keys["OH"][:, 0] += -outward * corner * 0.010 * fall
keys["OH"][:, 2] += np.where(upper, -0.003, 0.003) * fall
keys["EE"] = np.zeros_like(co)
keys["EE"][:, 0] += outward * corner * 0.012 * fall
keys["EE"][:, 2] += np.where(upper, 0.002, -0.002) * fall
keys["MM"] = np.zeros_like(co)
keys["MM"][:, 2] += np.where(upper, -0.004, 0.004) * fall
keys["smile"] = np.zeros_like(co)
keys["smile"][:, 2] += corner * 0.010 * fall
keys["smile"][:, 0] += outward * corner * 0.006 * fall
for kname, disp in keys.items():
    add_key(head, kname, base + disp)
    print(f"mouth key {kname}: verts moved {int((np.abs(disp).max(axis=1) > 0.001).sum())}, max {np.abs(disp).max():.4f} m")
LOG["shape_keys_head"] = [kb.name for kb in head.data.shape_keys.key_blocks]
LOG["shape_keys_tongue"] = [kb.name for kb in bpy.data.objects["MARS_TONGUE"].data.shape_keys.key_blocks]

# ---------- jaw control: ONE property drives rotation + condyle slide ----------
# Same-bone driver (location driven by the bone's own rotation) never fired
# — Blender drops it as a dependency cycle (measured: location stayed 0 at
# 15 deg). So the animator sets arm["jaw_open"] 0..1 and drivers do both:
# rotation 0..15 deg AND forward slide 0..45 mm (location channel 2 maps to
# world Y for this bone: +0.04 moved the chin +40 mm in +Y, so -slide is
# forward). Pose bones use XYZ euler so the driven rotation applies.
arm["jaw_open"] = 0.0
arm.id_properties_ui("jaw_open").update(min=0.0, max=1.0, description="Jaw open 0=closed 1=wide open (drives jaw bone rotation + condyle slide)")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for _pb in arm.pose.bones:
    _pb.rotation_mode = 'XYZ'
def _prop_driver(data_path, index, expr):
    _fc = arm.driver_add(data_path, index)
    _drv = _fc.driver
    _var = _drv.variables.new(); _var.name = "jaw_open"; _var.type = 'SINGLE_PROP'
    _tgt = _var.targets[0]; _tgt.id = arm; _tgt.data_path = '["jaw_open"]'
    _drv.expression = expr
    return _fc
_prop_driver('pose.bones["jaw"].rotation_euler', 0, f"jaw_open * {math.radians(JAW_MAX_DEG):.6f}")
_prop_driver('pose.bones["jaw"].location', 2, f"-{JAW_SLIDE_M} * jaw_open")
bpy.ops.object.mode_set(mode='OBJECT')
print("jaw_open property + drivers added (rotation 0..15deg, slide 0..45mm)")

# ---------- verify jaw pose in Blender (measured, not assumed) ----------
import mathutils
_rest_kd = mathutils.kdtree.KDTree(len(head.data.vertices))
for _i, _v in enumerate(head.data.vertices): _rest_kd.insert(_v.co, _i)
_rest_kd.balance()
_TRACK = {}
for _label, _p in [("chin", Vector((-0.025, -0.462, 0.032))), ("lip", Vector((-0.037, -0.431, 0.236)))]:
    _c, _idx, _d = _rest_kd.find(_p)
    _TRACK[_label] = _idx
print("tracked verts (rest):", {k: [round(float(v),4) for v in head.data.vertices[i].co] for k,i in _TRACK.items()})
def measure_jaw(frac):
    # frac = jaw_open property 0..1
    arm["jaw_open"] = frac
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones["jaw"]
    pb.rotation_mode = 'XYZ'
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = head.evaluated_get(dg)
    mv = ev.data.vertices
    out = {}
    for label, idx in _TRACK.items():
        out[label] = [round(float(v), 4) for v in mv[idx].co]
    bpy.ops.object.mode_set(mode='OBJECT')
    return out
teeth_lo = bpy.data.objects["MARS_TEETH_LOWER"]
def teeth_z():
    import mathutils as _mu
    bb = [teeth_lo.matrix_world @ _mu.Vector(c) for c in teeth_lo.bound_box]
    return round(min(v.z for v in bb), 4), round(max(v.z for v in bb), 4)
rest = measure_jaw(0.0); tz0 = teeth_z()
for _frac, _deg in ((0.5, 7.5), (1.0, 15.0)):
    _o = measure_jaw(_frac); _tz = teeth_z()
    print(f"jaw verify open={_frac} ({_deg}deg, drivers on): chin drop {(rest['chin'][2]-_o['chin'][2])*1000:.1f}mm "
          f"chin dy {( _o['chin'][1]-rest['chin'][1])*1000:+.1f}mm lip drop {(rest['lip'][2]-_o['lip'][2])*1000:.1f}mm "
          f"lower teeth z {[round(v,4) for v in _tz]} (rest {[round(v,4) for v in tz0]})")
    LOG[f"jaw_verify_open{_frac}"] = dict(chin_drop_mm=round((rest["chin"][2]-_o["chin"][2])*1000,1),
                                           chin_dy_mm=round((_o["chin"][1]-rest["chin"][1])*1000,1),
                                           lip_drop_mm=round((rest["lip"][2]-_o["lip"][2])*1000,1),
                                           teeth_z=[round(float(v),4) for v in _tz])
open20 = measure_jaw(1.0); tz20 = teeth_z()
print("jaw verify open=1.0: chin drop mm:", round((rest["chin"][2] - open20["chin"][2]) * 1000, 1),
      " lip drop mm:", round((rest["lip"][2] - open20["lip"][2]) * 1000, 1))
LOG["jaw_verify_open1"] = dict(chin_drop=round((rest["chin"][2] - open20["chin"][2]) * 1000, 1),
                                  lip_drop=round((rest["lip"][2] - open20["lip"][2]) * 1000, 1))
measure_jaw(0.0)  # back to rest
arm["jaw_open"] = 0.0
# eye look verify (iris world position via matrix_world)
_eye = bpy.data.objects["MARS_EYE_L"]
def _iris_world():
    _dg = bpy.context.evaluated_depsgraph_get()
    _ev = _eye.evaluated_get(_dg); _mw = _ev.matrix_world
    _pts = [_mw @ _ev.data.vertices[_vi].co for _p in _eye.data.polygons if _p.material_index == 1 for _vi in _p.vertices]
    return sum(_pts, Vector()) / len(_pts)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
_iris0 = _iris_world()
for _ax, _ang in [('Z', 15), ('Z', -15), ('X', 10)]:
    _pb = arm.pose.bones["eye.L"]; _pb.rotation_mode = 'XYZ'; _pb.rotation_euler = (0, 0, 0)
    _e = [0, 0, 0]; _e['XYZ'.index(_ax)] = math.radians(_ang); _pb.rotation_euler = tuple(_e)
    bpy.context.view_layer.update()
    _iw = _iris_world()
    print(f"eye.L rot {_ax} {_ang}: iris world {tuple(round(v,4) for v in _iw)} delta mm {[round((_iw[i]-_iris0[i])*1000,1) for i in range(3)]}")
    _pb.rotation_euler = (0, 0, 0)
bpy.ops.object.mode_set(mode='OBJECT')
LOG["eye_look_iris_rest"] = [round(float(v), 4) for v in _iris0]
# reset all pose bones
for pb in arm.pose.bones:
    pb.rotation_euler = (0, 0, 0)
    pb.location = (0, 0, 0)
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_c_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
print(json.dumps(LOG, indent=1))
# GLB export
try:
    bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.glb",
                              export_format='GLB', export_apply=True)
    print("GLB exported")
except Exception as e:
    print("GLB export FAILED:", e)
    LOG["glb_export"] = f"FAILED: {e}"
    json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_c_log.json", "w"), indent=2)
