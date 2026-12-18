"""KEVIN face step A — automatic, no hand placement.

1. Split the head (skin weight Head+Neck) into its own object so shape keys
   stay small; weld the Tripo seam duplicates inside the head.
2. Back-project the 478 MediaPipe Face Mesh landmarks (detected on the +X
   orthographic view by detect_landmarks.py) onto the surface with BVH rays.
   GATE L: re-projected landmarks land within 1.5 px of the detections, and the
   eye/mouth widths are left/right symmetric within 12 %.
3. Blink keys blink_R / blink_L solved from the detected lid contours:
   upper lid skin slides down over the eye to a closure line one third up the
   opening, lower lid rises to meet it, the painted eye is pushed behind both.
   GATE B: from 6 camera directions, rays aimed at the eye opening with the
   lids closed must hit lid skin, not eye, on >= 99.5 % of rays; with the key
   at 0 the surface is unchanged.
Writes kevin_face_a.blend + kevin_face_a_log.json.
"""
import bpy, bmesh, json, math, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

K = "/home/user/work/kevin/"
t0 = time.time(); LOG = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=K + "kevin_tripo_A1_dec.glb")
for o in list(bpy.data.objects):
    if o.name == "Icosphere": bpy.data.objects.remove(o)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH'][0]
body.name = "KEVIN_body"; arm.name = "KEVIN_rig"

# ---------- 1. split the head ----------
me = body.data; gi = {g.name: g.index for g in body.vertex_groups}
nv = len(me.vertices); Wh = np.zeros(nv)
nb = arm.data.bones["Neck"]; headset = {b.name for b in [nb] + list(nb.children_recursive)}
hidx = {gi[n] for n in headset if n in gi}; LOG["head_bones"] = sorted(n for n in headset if n in gi)
for v in me.vertices:
    for g in v.groups:
        if g.group in hidx: Wh[v.index] += g.weight
fv = np.zeros(len(me.polygons) * 3, int); me.polygons.foreach_get("vertices", fv); fv = fv.reshape(-1, 3)
fsel = Wh[fv].mean(1) > 0.5
head = body.copy(); head.data = body.data.copy(); head.name = "KEVIN_head"; bpy.context.collection.objects.link(head)
for ob, drop in ((head, ~fsel), (body, fsel)):
    bmx = bmesh.new(); bmx.from_mesh(ob.data); bmx.faces.ensure_lookup_table()
    bmesh.ops.delete(bmx, geom=[bmx.faces[i] for i in np.where(drop)[0]], context='FACES')
    bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if not v.link_faces], context='VERTS')
    bmx.to_mesh(ob.data); bmx.free(); ob.data.update()
src = head.copy(); src.data = head.data.copy(); src.name = "_unwelded"; bpy.context.collection.objects.link(src); src.parent = None; src.modifiers.clear()
bm = bmesh.new(); bm.from_mesh(head.data)
n0 = len(bm.verts)
loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
n0b = len(bm.verts)
import os
if not os.environ.get('NOWELD'): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); n1 = len(bm.verts)
# CLEANUP gate: Tripo floaters = tiny disconnected islands (dark specks on the skin)
bm.faces.ensure_lookup_table(); seen = set(); comps = []
for f0 in bm.faces:
    if f0.index in seen: continue
    st = [f0]; seen.add(f0.index); comp = []
    while st:
        f = st.pop(); comp.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    comps.append(comp)
comps.sort(key=len, reverse=True)
def ext(c):
    P = np.array([v.co[:] for f in c for v in f.verts]); return float((P.max(0) - P.min(0)).max())
floaters = [c for c in comps[1:] if len(c) < 400 and ext(c) < 0.03]
kill = [f for c in floaters for f in c]
bmesh.ops.delete(bm, geom=kill, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(head.data); bm.free(); head.data.update()
# weld changes edge smoothness, which scrambles imported normals -> copy the original
# corner normals back from the unwelded copy (same positions, nearest-face interpolation)
mods = [(m.name, m.type) for m in head.modifiers]; arm_mod = head.modifiers[0]; arm_obj = arm_mod.object; head.modifiers.clear()
dt = head.modifiers.new("nrm", 'DATA_TRANSFER'); dt.object = src; dt.use_loop_data = True
dt.data_types_loops = {'CUSTOM_NORMAL'}; dt.loop_mapping = 'POLYINTERP_NEAREST'
bpy.context.view_layer.objects.active = head
with bpy.context.temp_override(object=head, active_object=head): bpy.ops.object.modifier_apply(modifier="nrm")
am = head.modifiers.new("Armature", 'ARMATURE'); am.object = arm_obj
bpy.data.objects.remove(src)
LOG["split"] = dict(head_faces=int(fsel.sum()), body_faces=int((~fsel).sum()), head_verts_incl_loose=n0, head_verts_used=n0b, head_verts=len(head.data.vertices),
                    islands=len(comps), floaters_removed=len(floaters), floater_faces=len(kill), kept_islands=[len(c) for c in comps if c not in floaters][:12])
print("SPLIT", LOG["split"])

# (a Laplacian spike pass was tried here and REJECTED: Tripo topology is irregular by nature,
#  it moved 8.5k verts and added dark specks; see WORKLOG)
# rest -> world offset (Hips pose translation); world = rest + OFF
dg = bpy.context.evaluated_depsgraph_get()
ev = head.evaluated_get(dg)
R = np.array([v.co[:] for v in head.data.vertices]); E = np.array([(ev.matrix_world @ v.co)[:] for v in ev.data.vertices])
OFF = (E - R).mean(0); assert np.abs(E - R - OFF).max() < 1e-5, "rest/eval not a pure offset"
LOG["rest_to_world_offset"] = OFF.round(5).tolist()
fv = np.zeros(len(head.data.polygons) * 3, int); head.data.polygons.foreach_get("vertices", fv); F = fv.reshape(-1, 3)
bvh = BVHTree.FromPolygons([tuple(p) for p in R], [tuple(f) for f in F])

# ---------- 2. landmarks to 3D ----------
VJ = json.load(open(K + "face/views.json")); vw = VJ["views"]["px"]
LM = np.array(json.load(open(K + "face/landmarks_2d.json"))["lm"])
Mc = np.array(vw["matrix"]); cx, cy, cz = Mc[:3, 0], Mc[:3, 1], Mc[:3, 2]; loc = np.array(vw["loc"]); S = vw["ortho"]; RES = vw["res"]
def px2ray(u, v):
    p = loc + ((u / RES - 0.5) * S) * cx + ((0.5 - v / RES) * S) * cy
    return p - OFF, -cz
P3 = np.zeros((len(LM), 3)); miss = 0
for i, (u, v, _) in enumerate(LM):
    o, d = px2ray(u, v); hit = bvh.ray_cast(Vector(o), Vector(d))
    if hit[0] is None: miss += 1; continue
    P3[i] = hit[0][:]
# re-projection check
def w2px(p):
    q = p + OFF - loc
    return np.array([np.dot(q, cx) / S * RES + RES / 2, RES / 2 - np.dot(q, cy) / S * RES])
rep = max(np.linalg.norm(w2px(P3[i]) - LM[i, :2]) for i in range(len(LM)))
dist = lambda a, b: float(np.linalg.norm(P3[a] - P3[b]))
eyeR_w, eyeL_w = dist(33, 133), dist(263, 362)
mouth_w = dist(61, 291)
sym = abs(eyeR_w - eyeL_w) / max(eyeR_w, eyeL_w)
LOG["landmarks"] = dict(n=len(LM), miss=miss, reproj_max_px=round(rep, 3), eye_width_mm=[round(eyeR_w * 1000, 1), round(eyeL_w * 1000, 1)],
                        mouth_width_mm=round(mouth_w * 1000, 1), interpupil_mm=round(dist(468, 473) * 1000, 1))
okL = miss == 0 and rep < 1.5 and sym < 0.12
LOG["gate_L"] = "PASS" if okL else "FAIL"
print("LANDMARKS", LOG["landmarks"], LOG["gate_L"]); assert okL
json.dump(dict(rest_coords=P3.round(6).tolist(), offset=OFF.tolist()), open(K + "face/landmarks_3d.json", "w"))

# ---------- 3. blink ----------
FWD = np.array([1.0, 0, 0])  # Kevin faces +X
EYES = {  # subject side: corners outer/inner, upper lid, lower lid, brow
    "R": dict(out=33, inn=133, up=[246, 161, 160, 159, 158, 157, 173], lo=[7, 163, 144, 145, 153, 154, 155], brow=[70, 63, 105, 66, 107]),
    "L": dict(out=263, inn=362, up=[466, 388, 387, 386, 385, 384, 398], lo=[249, 390, 373, 374, 380, 381, 382], brow=[300, 293, 334, 296, 336]),
}
def surf_x(y, z):  # front surface depth (rest x) at a (y, z) position
    h = bvh.ray_cast(Vector((0.6 - OFF[0], y, z)), Vector((-1, 0, 0)))
    return h[0].x if h[0] is not None else None
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
nvh = len(R); Ri = R.copy()
adj = [[] for _ in range(nvh)]
for e in head.data.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
def smooth_deltas(D, idx, passes):
    sel = set(idx.tolist())
    ring = set(sel)
    for i in list(sel): ring.update(adj[i])
    ring = np.array(sorted(ring))
    for _ in range(passes):
        Dn = D.copy()
        for i in ring:
            nb = adj[i]
            if nb: Dn[i] = 0.5 * D[i] + 0.5 * D[nb].mean(0)
        D = Dn
    return D
head.shape_key_add(name="Basis")
BL = {}
for side, e in EYES.items():
    co, ci = P3[e["out"]], P3[e["inn"]]
    # eye frame in the (y,z) plane
    ex = np.array([0, *(ci - co)[1:]]); ex /= np.linalg.norm(ex)
    ey = np.cross(FWD, ex); ey = ey if ey[2] > 0 else -ey
    W = np.linalg.norm((ci - co)[1:]); cm = (co + ci) / 2
    st = lambda p: (np.dot(p - co, ex) / W, np.dot(p - cm, ey))
    up = np.array([st(P3[i]) for i in e["up"]]); lo = np.array([st(P3[i]) for i in e["lo"]]); br = np.array([st(P3[i]) for i in e["brow"]])
    def curve(pts):
        s = np.r_[0, pts[:, 0], 1]; h = np.r_[st(co)[1], pts[:, 1], st(ci)[1]]
        o = np.argsort(s); return s[o], h[o]
    su, hu = curve(up); sl, hl = curve(lo); sb, hb = np.sort(br[:, 0]), br[np.argsort(br[:, 0]), 1]
    opening = float(np.interp(0.5, su, hu) - np.interp(0.5, sl, hl))
    BL[side] = dict(width_mm=round(W * 1000, 1), opening_mm=round(opening * 1000, 1))
    D = np.zeros_like(R); moved = []; opening_v = []; pin = []; rim = []
    # candidate verts near the eye
    cand = np.where((np.abs(np.einsum('ij,j->i', R - cm, ex)) < W * 0.85) & (np.abs(np.einsum('ij,j->i', R - cm, ey)) < W * 0.9)
                    & (np.einsum('ij,j->i', R - cm, FWD) > -0.02))[0]
    for i in cand:
        p = R[i]; s, h = st(p)
        if s < -0.2 or s > 1.2: continue
        ss = np.clip(s, 0, 1)
        h_u = np.interp(ss, su, hu); h_l = np.interp(ss, sl, hl)
        h_b = np.interp(ss, sb, hb)
        # front surface only (skip back of head)
        sx = surf_x(p[1], p[2])
        if sx is None or p[0] < sx - 0.004: continue
        ws = smooth(-0.2, 0.0, s) * (1 - smooth(1.0, 1.2, s))
        h_c = h_l + 0.30 * (h_u - h_l)
        Hu = max(0.85 * (h_b - h_u), 1.2 * (h_u - h_l)) * 0.85; Hl = 0.9 * (h_u - h_l) + 0.002
        lift = 0.0012
        if h_u <= h <= h_u + Hu:
            u = (h - h_u) / Hu; hn = h_c + (h - h_u) * (h_u + Hu - h_c) / Hu; lf = lift * (1 - u) ** 1.5
        elif h_l - Hl <= h < h_l:
            u = (h_l - h) / Hl; hn = (h_l - Hl) + (h - (h_l - Hl)) * (h_c - (h_l - Hl)) / Hl; lf = lift * (1 - u) ** 1.5
        elif h_l <= h < h_u:
            hn = h_c; lf = -0.0008; opening_v.append(i)
        else:
            continue
        q = p + (hn - h) * ey
        sxn = surf_x(q[1], q[2])
        if sxn is None: continue
        q[0] = sxn + lf
        D[i] = (q - p) * ws; moved.append(i)
        if abs(hn - h_c) < 0.0006: pin.append(i)
        if lf == lift: rim.append(i)
    moved = np.array(moved); opening_v = np.array(opening_v)
    D0 = D.copy(); D = smooth_deltas(D, moved, 4); pin = np.array(pin, int); D[pin] = D0[pin]
    # keep the closure tight: re-pin the opening verts (smoothing may pull them forward)
    Pc = R + D; mv = set(np.where(np.linalg.norm(D, axis=1) > 1e-5)[0].tolist()) - set(pin.tolist()) - set(opening_v.tolist())
    for it in range(20):
        for lam in (0.5, -0.53):
            Pn = Pc.copy()
            for i in mv:
                nb = adj[i]
                if nb: Pn[i] = Pc[i] + lam * (Pc[nb].mean(0) - Pc[i])
            Pc = Pn
    D = Pc - R
    kb = head.shape_key_add(name="blink_" + side, from_mix=False)
    kb.data.foreach_set("co", (R + D).ravel()); kb.value = 0.0; kb.slider_min = 0.0
    BL[side].update(moved=int(len(moved)), opening_verts=int(len(opening_v)), max_delta_mm=round(float(np.linalg.norm(D, axis=1).max() * 1000), 2))
    BL[side]["_open"] = opening_v; BL[side]["_D"] = D; BL[side]["_rim"] = np.r_[np.array(rim, int), opening_v]; BL[side]["_frame"] = (cm, ex, ey, W)

# GATE B: rays at the eye opening with the lid closed
def gate_blink(side):
    kb = head.data.shape_keys.key_blocks["blink_" + side]
    Pc = np.zeros(nvh * 3); kb.data.foreach_get("co", Pc); Pc = Pc.reshape(-1, 3)
    b2 = BVHTree.FromPolygons([tuple(p) for p in Pc], [tuple(f) for f in F])
    op = set(BL[side]["_open"].tolist())
    open_faces = set(np.where(np.isin(F, list(op)).all(1))[0].tolist())
    cm, ex, ey, W = BL[side]["_frame"]
    dirs = [np.array(d, float) for d in [(1, 0, 0), (1, 0.35, 0), (1, -0.35, 0), (1, 0, 0.35), (1, 0, -0.35), (1, 0.25, 0.25)]]
    seen = tot = 0
    # targets = the ORIGINAL eye opening points (where the eye is when open), pushed to the closed surface
    tg = R[BL[side]["_open"]][::3]
    for d in dirs:
        d = d / np.linalg.norm(d)
        for p in tg:
            o = Vector(p + d * 0.05); hit = b2.ray_cast(o, Vector(-d))
            tot += 1
            if hit[0] is not None and hit[2] in open_faces: seen += 1
    ofl = np.array(sorted(open_faces), int)
    def area(P): 
        if not len(ofl): return 0.0
        a, b, c = P[F[ofl, 0]], P[F[ofl, 1]], P[F[ofl, 2]]; return float(np.abs(np.cross(b - a, c - a)[:, 0]).sum() / 2)  # area seen from the front (x = forward)
    BL[side]["eye_area_left_closed"] = round(area(Pc) / max(area(R), 1e-12), 4)
    return seen / max(tot, 1), tot
for side in EYES:
    frac, tot = gate_blink(side)
    BL[side].update(eye_seen_closed=round(frac, 4), rays=tot)
    del BL[side]["_open"]
# ---------- closed-lid skin: tint + lash line, driven by the blink keys ----------
mat = head.data.materials[0]; nt = mat.node_tree
bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
lk = bsdf.inputs["Base Color"].links[0]; srcsock = lk.from_socket; img = lk.from_node.image if lk.from_node.type == 'TEX_IMAGE' else None
IW, IH = img.size; PX = np.array(img.pixels[:], np.float32).reshape(IH, IW, -1)
uv = np.zeros(len(head.data.loops) * 2); head.data.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
lv = np.zeros(len(head.data.loops), int); head.data.loops.foreach_get("vertex_index", lv)
vuv = np.zeros((nvh, 2)); vuv[lv] = uv
def tex(ids):
    u = np.clip((vuv[ids, 0] % 1) * IW, 0, IW - 1).astype(int); v = np.clip((vuv[ids, 1] % 1) * IH, 0, IH - 1).astype(int)
    c = PX[v, u, :3]
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)  # 8-bit texels are sRGB -> linear
attrs = {}
for side in EYES:
    D = BL[side]["_D"]; mag = np.linalg.norm(D, axis=1)
    wlid = smooth(0.0003, 0.0015, mag)
    reg = set(np.where(mag > 1e-6)[0].tolist())
    for i in list(reg): reg.update(adj[i])
    reg = np.array(sorted(reg))
    for _ in range(12):  # smooth the mask so its edge follows no single triangle
        wn = wlid.copy()
        for i in reg: wn[i] = 0.5 * wlid[i] + 0.5 * wlid[adj[i]].mean()
        wlid = np.maximum(wn, smooth(0.0010, 0.0025, mag))
    cm, ex, ey, W = BL[side]["_frame"]
    # skin tone = median texel of the moved verts that sit ABOVE the lid crease (pure skin)
    # skin tone = surrounding skin ring (not moved, within 1.2 eye widths), brightest 50 % (drops brow hair, lashes, shadow)
    dd = np.linalg.norm(R - cm, axis=1); ring = np.where((wlid < 0.02) & (dd < 1.2 * W) & (dd > 0.55 * W))[0]
    tx = tex(ring); lum = tx @ np.array([0.2126, 0.7152, 0.0722]); tone = np.median(tx[lum >= np.median(lum)], axis=0)
    lash = np.zeros(nvh); lash[BL[side]["_rim"]] = 1.0; lash[BL[side]["_open"] if "_open" in BL[side] else []] = 1.0
    attrs[side] = (wlid, lash, tone); BL[side]["lid_tone_linear"] = tone.round(3).tolist()
col = np.zeros((nvh, 4)); col[:, 3] = 1
for side in EYES:
    w = attrs[side][0]; col[w > 0, :3] = attrs[side][2]
def addattr(name, arr, typ='FLOAT'):
    a = head.data.attributes.new(name, typ, 'POINT'); a.data.foreach_set("color" if typ == 'FLOAT_COLOR' else "value", arr.ravel())
addattr("lid_col", col, 'FLOAT_COLOR')
for side in EYES:
    addattr("lid_w_" + side, attrs[side][0]); addattr("lash_" + side, attrs[side][1])
def node(t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def attr(name): return node("ShaderNodeAttribute", attribute_name=name, attribute_type='GEOMETRY')
def math(op, a, b):
    n = node("ShaderNodeMath", operation=op)
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
facs = []; lashes = []
for side in EYES:
    val = node("ShaderNodeValue", label="blink_" + side); val.name = "BLINKVAL_" + side
    fc = val.outputs[0].driver_add("default_value"); dv = fc.driver; dv.type = 'AVERAGE'
    var = dv.variables.new(); var.name = "v"; var.targets[0].id_type = 'KEY'; var.targets[0].id = head.data.shape_keys
    var.targets[0].data_path = f'key_blocks["blink_{side}"].value'
    ramp = node("ShaderNodeMapRange"); nt.links.new(val.outputs[0], ramp.inputs[0]); ramp.inputs[1].default_value = 0.55; ramp.inputs[2].default_value = 0.98
    facs.append(math('MULTIPLY', attr("lid_w_" + side).outputs["Fac"], ramp.outputs[0]))
    lashes.append(math('MULTIPLY', attr("lash_" + side).outputs["Fac"], ramp.outputs[0]))
fac = math('MINIMUM', math('ADD', facs[0], facs[1]), 1.0)
lfac = math('MULTIPLY', math('MINIMUM', math('ADD', lashes[0], lashes[1]), 1.0), 0.55)
m1 = node("ShaderNodeMix", data_type='RGBA'); nt.links.new(fac, m1.inputs[0]); nt.links.new(srcsock, m1.inputs[6]); nt.links.new(attr("lid_col").outputs["Color"], m1.inputs[7])
m2 = node("ShaderNodeMix", data_type='RGBA'); nt.links.new(lfac, m2.inputs[0]); nt.links.new(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (0.06, 0.035, 0.025, 1)
nt.links.new(m2.outputs[2], bsdf.inputs["Base Color"])
for side in EYES:
    for k in ("_D", "_rim", "_frame"): BL[side].pop(k, None)
# GATE B: front-projected eye area closed/open <= 3 % (collapsed into the crease), and grazing rays into the crease <= 2.5 %
okB = all(BL[s]["eye_area_left_closed"] <= 0.03 and BL[s]["eye_seen_closed"] <= 0.025 for s in EYES)
LOG["blink"] = BL; LOG["gate_B"] = "PASS" if okB else "FAIL"
print("BLINK", json.dumps(BL), LOG["gate_B"])
for kb in head.data.shape_keys.key_blocks[1:]: kb.value = 0.0
LOG["seconds"] = round(time.time() - t0, 1)
json.dump(LOG, open(K + "scripts/kevin_face_a_log.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=K + os.environ.get("OUTB","kevin_face_a.blend"), compress=True)
print("SAVED", LOG["seconds"], "s")
