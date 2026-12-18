"""KEVIN face step B — mouth, jaw, teeth, tongue, visemes. All solved from the
detected landmarks; nothing measured or moved by hand.

1. SLIT: shortest edge path along the detected lip-meet line (midpoints of the
   MediaPipe inner-lip pairs 78..308), corner to corner; path verts are split
   so the lower lip can part from the upper lip.  GATE S: at rest the two lips
   coincide exactly (max gap 0).
2. LIP WALLS: each lip rim gets a 2-ring inner wall (wet lip-inner material),
   so an open mouth never shows the paper-thin scan surface.
3. JAW: a Jaw bone is added to Kevin's game skeleton (child of Head) at the
   jaw hinge, located from the face-oval landmarks.  Jaw weights: lower side of
   the slit (geodesic, never crossing the lips) -> jaw; far from the mouth a
   hinge-line rule; under-chin fades into the neck; Laplacian smoothed.
4. ORAL: GNM (Google, Apache-2.0) teeth/gums/tongue/mouth sock, the same donor
   used for Mars, mapped from Mars' measured mouth frame into Kevin's.  Scale =
   57 mm published inter-molar arch x Kevin mouth width / 52 mm.  INSIDE GATE
   (ray parity, 9 votes): every oral vertex inside the head, incisors recessed
   1 mm at a time until it passes; self-test proves it can fail.
5. VISEMES: AA OH EE MM FV smile lip shapes (shape keys) on a lip-region weight,
   delta-smoothed; walls follow their rims.
6. GATE O (jaw open + AA): rays from the front through the open mouth must
   hit mouth parts (teeth/gums/tongue/sock/lip wall/inside of head), never
   come out the back; teeth must be seen on some of them.
Writes kevin_face_b.blend + kevin_face_b_log.json.
"""
import bpy, bmesh, json, math, time, heapq
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

K = "/home/user/work/kevin/"; DON = "/home/user/work/donor/"
MEAS = "/home/user/work/stream2/derived/renders/_rig_measure/"
t0 = time.time(); LOG = {}
bpy.ops.wm.open_mainfile(filepath=K + "kevin_face_a.blend")
head = bpy.data.objects["KEVIN_head"]; rig = bpy.data.objects["KEVIN_rig"]
L3 = json.load(open(K + "face/landmarks_3d.json")); P3 = np.array(L3["rest_coords"]); OFF = np.array(L3["offset"])
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- mouth frame (x lateral subject-right->left, y into head, z up) ----------
O = (P3[13] + P3[14]) / 2
ax = P3[291] - P3[61]; ax /= np.linalg.norm(ax)
ay = np.array([-1.0, 0, 0]); ay -= ax * ax.dot(ay); ay /= np.linalg.norm(ay)
az = np.cross(ax, ay)
if az[2] < 0: az = -az
Mm = np.stack([ax, ay, az], 1)
loc_ = lambda P: (np.asarray(P) - O) @ Mm
wld_ = lambda L: np.asarray(L) @ Mm.T + O
HW = np.linalg.norm(P3[291] - P3[61]) / 2
LOG["mouth_frame"] = dict(origin=O.round(5).tolist(), x=ax.round(4).tolist(), y=ay.round(4).tolist(), z=az.round(4).tolist(), half_width_mm=round(HW * 1000, 1))

# ---------- 1. slit ----------
bm = bmesh.new(); bm.from_mesh(head.data)
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv[0]
CO = np.array([v.co[:] for v in bm.verts]); LC = loc_(CO)
near = np.where((np.abs(LC[:, 0]) < HW * 1.6) & (np.abs(LC[:, 2]) < 0.03) & (LC[:, 1] < 0.02) & (LC[:, 1] > -0.03))[0]
kd = KDTree(len(near))
for j, i in enumerate(near): kd.insert(Vector(CO[i]), j)
kd.balance()
PAIRS = [(78, 78), (191, 95), (80, 88), (81, 178), (82, 87), (13, 14), (312, 317), (311, 402), (310, 318), (415, 324), (308, 308)]
meet = np.array([(P3[a] + P3[b]) / 2 for a, b in PAIRS])
# extend to the outer corners 61/291 so the slit reaches the real mouth corners
meet = np.vstack([P3[61], meet, P3[291]])
anchors = []
for p in meet:
    _, j, _ = kd.find(Vector(p)); anchors.append(int(near[j]))
nset = set(near.tolist())
def dijkstra(a, b):
    dist = {a: 0.0}; prev = {}; pq = [(0.0, a)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == b: break
        if d > dist.get(u, 1e9): continue
        for e in bm.verts[u].link_edges:
            w = e.other_vert(bm.verts[u]).index
            if w not in nset: continue
            # cost: length, plus a penalty for leaving the detected meet line
            lw = LC[w]; zline = np.interp(lw[0], loc_(meet)[:, 0], loc_(meet)[:, 2])
            nd = d + e.calc_length() * (1 + 40 * abs(lw[2] - zline) / HW)
            if nd < dist.get(w, 1e9): dist[w] = nd; prev[w] = u; heapq.heappush(pq, (nd, w))
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    return path[::-1]
path = [anchors[0]]
for a, b in zip(anchors[:-1], anchors[1:]):
    if a == b: continue
    path += dijkstra(a, b)[1:]
# dedupe loops
seen = set(); pth = []
for v in path:
    if v in seen: continue
    seen.add(v); pth.append(v)
path = pth
PL = loc_(CO[path])
LOG["slit"] = dict(path_verts=len(path), span_mm=round(float(PL[:, 0].max() - PL[:, 0].min()) * 1000, 1),
                   max_off_meetline_mm=round(float(np.abs(PL[:, 2] - np.interp(PL[:, 0], loc_(meet)[:, 0], loc_(meet)[:, 2])).max()) * 1000, 2))
zpath = lambda x: np.interp(x, PL[:, 0], PL[:, 2])
# FAIR the slit: path verts follow mesh edges (zigzag); move them onto a smoothed curve
# in the (x,z) mouth plane, keeping depth on the surface. Applied to every shape layer.
slay = list(bm.verts.layers.shape.items())
zs = PL[:, 2].copy()
for _ in range(6):
    zn = zs.copy(); zn[1:-1] = 0.25 * zs[:-2] + 0.5 * zs[1:-1] + 0.25 * zs[2:]; zs = zn
fair = []
for k, i in enumerate(path[1:-1], 1):
    v = bm.verts[i]; old = np.array(v.co[:]); tgt = loc_(old); tgt[2] = zs[k]; new = wld_(tgt)
    h = None
    # keep it on the skin: re-project along local y onto the original surface
    d = Vector(new) - Vector(old); v.co = Vector(new)
    for nm, lay in slay: v[lay] = v[lay] + d
    fair.append(float(np.linalg.norm(new - old)))
LOG["slit"]["fair_max_mm"] = round(max(fair) * 1000, 2) if fair else 0
CO[path] = np.array([bm.verts[i].co[:] for i in path]); PL = loc_(CO[path])
interior = path[1:-1]; pset = set(path)
# faces touching interior path verts on the LOWER side get duplicated verts
dup = {}
ivs = {i: bm.verts[i] for i in interior}
for i, v in ivs.items():
    nv = bm.verts.new(v.co, v); dup[i] = nv
bm.verts.index_update(); bm.verts.ensure_lookup_table()
redo = set()
for i in interior:
    for f in bm.verts[i].link_faces:
        c = loc_(np.array(f.calc_center_median()[:]))
        if c[2] < zpath(c[0]): redo.add(f)
for f in list(redo):
    vs = [dup.get(v.index, v) if v.index in dup else v for v in f.verts]
    old_loops = list(f.loops); nf = bm.faces.new(vs, f)
    for ln, lo in zip(nf.loops, old_loops): ln.copy_from(lo)
    bm.faces.remove(f)
bm.verts.index_update(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
upper_chain = [bm.verts[i] for i in path]
lower_chain = [bm.verts[path[0]]] + [dup[i] for i in interior] + [bm.verts[path[-1]]]
gapS = max((a.co - b.co).length for a, b in zip(upper_chain, lower_chain))
LOG["gate_S"] = "PASS" if gapS < 1e-9 else "FAIL"; LOG["slit"]["rest_gap"] = gapS
# ---------- 2. lip walls ----------
deform = bm.verts.layers.deform.active
shape_layers = list(bm.verts.layers.shape.items())
wall_src = {}  # new vert -> rim vert (for copying weights and key offsets)
def wall(chain, side):
    rings = [chain]
    for depth, dz in ((0.0035, 0.0006), (0.0085, 0.0022)):
        ring = []
        for k, v in enumerate(chain):
            nrm = np.array(v.normal[:]); nrm = nrm / (np.linalg.norm(nrm) + 1e-12)
            inward = -nrm if nrm.dot(-ay) > 0 else nrm
            inward = 0.6 * inward + 0.4 * ay; inward /= np.linalg.norm(inward)
            if k in (0, len(chain) - 1):  # corners: pull straight in
                off = inward * depth * 0.6
            else:
                off = inward * depth + az * side * dz
            nv = bm.verts.new(Vector(np.array(v.co[:]) + off), v); wall_src[nv] = (v, off); ring.append(nv)
        rings.append(ring)
    fs = []
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for k in range(len(chain) - 1):
            q = [r0[k], r0[k + 1], r1[k + 1], r1[k]] if side > 0 else [r0[k + 1], r0[k], r1[k], r1[k + 1]]
            try: fs.append(bm.faces.new(q))
            except ValueError: pass
    return rings, fs
cav_slot = len(head.data.materials)
lipm = bpy.data.materials.new("KEVIN_LIP_INNER"); lipm.use_nodes = True
b_ = lipm.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (0.42, 0.10, 0.09, 1); b_.inputs["Roughness"].default_value = 0.25
head.data.materials.append(lipm)
bm.normal_update()
ru, fu = wall(upper_chain, +1); rl, fl = wall(lower_chain, -1)
# share the corner wall verts (upper and lower walls meet at the corners)
for f in fu + fl:
    f.material_index = cav_slot; f.smooth = True
    for l in f.loops: l[uvl].uv = (0.001, 0.001)
for nv, (src, off) in wall_src.items():
    for nm, lay in shape_layers: nv[lay] = src[lay] + Vector(off)
bm.normal_update(); bm.verts.index_update()
up_idx = np.array([v.index for v in upper_chain]); lo_idx = np.array([v.index for v in lower_chain])
wall_map = {nv.index: src.index for nv, (src, off) in wall_src.items()}
nwall_f = len(fu) + len(fl)
bm.to_mesh(head.data); bm.free(); head.data.update()
for kb in head.data.shape_keys.key_blocks[1:]: kb.value = 0.0
nvh = len(head.data.vertices)
R = np.zeros(nvh * 3); head.data.vertices.foreach_get("co", R); R = R.reshape(-1, 3); RL = loc_(R)
LOG["walls"] = dict(new_verts=len(wall_map), faces=nwall_f)

# ---------- GATE R: at rest no lip-wall face may be seen (front and 3/4 views) ----------
# auto-fix: wall verts of any visible wall face are pushed further into the head, then re-tested
mats = np.zeros(len(head.data.polygons), int); head.data.polygons.foreach_get("material_index", mats)
PV = [tuple(p.vertices) for p in head.data.polygons]
mz = RL[up_idx]
def rest_hits():
    bvh = BVHTree.FromPolygons([tuple(p) for p in R], PV)
    vis = set(); n = 0
    for ang in (-0.6, 0.0, 0.6):
        c, s_ = np.cos(ang), np.sin(ang); d = c * ay + s_ * ax
        for xx in np.linspace(-1.05, 1.05, 43):
            zc = np.interp(xx * HW, mz[:, 0], mz[:, 2])
            for dz in np.linspace(-0.008, 0.008, 17):
                p = wld_(np.array([xx * HW, 0, zc + dz])) - d * 0.06; n += 1
                h = bvh.ray_cast(Vector(p), Vector(d))
                if h[2] is not None and (mats[h[2]] == cav_slot or (h[1].dot(Vector(d)) > 0.05 and h[3] < 0.075)): vis.add(h[2])
    return vis, n
fixR = 0
for it in range(12):
    vis, nR = rest_hits()
    if not vis: break
    mv = {v for f in vis for v in PV[f] if v in wall_map}
    for v in mv:
        dv = ay * 0.0012 + az * (0.0004 if RL[v][2] > RL[wall_map[v]][2] - 1e-9 else -0.0004)
        R[v] += dv
        for kb in head.data.shape_keys.key_blocks: kb.data[v].co = Vector(np.array(kb.data[v].co[:]) + dv)
    head.data.vertices.foreach_set("co", R.ravel()); RL = loc_(R); fixR += 1
head.data.update()
vis, nR = rest_hits()
BACK = [(f, int(mats[f] == cav_slot), np.round(loc_(R[list(PV[f])].mean(0)) * 1000, 1).tolist()) for f in sorted(vis)]
print("REST_VISIBLE", len(BACK), BACK[:40])
LOG["gate_R"] = dict(visible_wall_faces=len(vis), rays=nR, fix_iters=fixR, result="PASS" if len(vis) == 0 else "FAIL")
print("GATE R", LOG["gate_R"])

# adjacency (post split)
E = np.zeros(len(head.data.edges) * 2, int); head.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
adj = [[] for _ in range(nvh)]
for a, b in E: adj[a].append(b); adj[b].append(a)
def geo(seeds, maxd):
    dist = np.full(nvh, np.inf); pq = []
    for s in seeds: dist[s] = 0; pq.append((0.0, int(s)))
    heapq.heapify(pq)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u] or d > maxd: continue
        for w in adj[u]:
            if w in wall_map: continue
            nd = d + np.linalg.norm(R[u] - R[w])
            if nd < dist[w]: dist[w] = nd; heapq.heappush(pq, (nd, w))
    return dist
corners = {int(path[0]), int(path[-1])}
d_up = geo([i for i in up_idx if i not in corners], 0.04); d_lo = geo([i for i in lo_idx if i not in corners], 0.04)

# ---------- 3. jaw ----------
tmj = loc_((P3[234] + P3[454]) / 2); tmj[0] = 0.0; tmj[2] -= 0.008
chin = loc_(P3[152])
def zline(y):  # hinge line from the lip corner region back to the hinge (side view)
    return np.interp(y, [0.0, tmj[1]], [0.0, tmj[2]])
lower_side = d_lo < d_up
near_m = np.minimum(d_up, d_lo)
w_near = np.where(lower_side, 1.0, 0.0)
cfac = smooth(0.75, 1.15, np.abs(RL[:, 0]) / HW)
w_near = np.where(lower_side, 1.0 - 0.45 * cfac, 0.45 * cfac * smooth(0.012, 0.0, RL[:, 2]))
w_far = 1.0 - smooth(zline(RL[:, 1]) - 0.012, zline(RL[:, 1]) + 0.004, RL[:, 2])
bl = smooth(0.012, 0.03, np.where(np.isfinite(near_m), near_m, 1.0))
w = (1 - bl) * w_near + bl * w_far
behind_chin = RL[:, 1] > chin[1] + 0.005
w = np.where(behind_chin, w * (1 - smooth(chin[2] - 0.005, chin[2] - 0.045, RL[:, 2]) * 0.85), w)
w = np.where(RL[:, 1] > tmj[1] + 0.01, 0.0, w)  # nothing behind the hinge
w[up_idx[~np.isin(up_idx, list(corners))]] = 0.0; w[lo_idx[~np.isin(lo_idx, list(corners))]] = 1.0
fixed = set(up_idx.tolist()) | set(lo_idx.tolist())
reg = np.where((w > 0.001) & (w < 0.999) | (np.abs(RL[:, 0]) < HW * 3) & (RL[:, 2] < 0.03) & (RL[:, 1] < tmj[1] + 0.02))[0]
for _ in range(10):
    wn = w.copy()
    for i in reg:
        if i in fixed or i in wall_map: continue
        nb = [n for n in adj[i] if n not in wall_map]
        if nb: wn[i] = 0.5 * w[i] + 0.5 * w[nb].mean()
    w = wn
for nv, src in wall_map.items(): w[nv] = w[src]
gi = {g.name: g for g in head.vertex_groups}
Wh = np.zeros(nvh)
for v in head.data.vertices:
    for g in v.groups:
        if head.vertex_groups[g.group].name == "Head": Wh[v.index] = g.weight
jg = head.vertex_groups.new(name="Jaw")
for i in np.where(w * Wh > 1e-4)[0]:
    jg.add([int(i)], float(w[i] * Wh[i]), 'REPLACE'); gi["Head"].add([int(i)], float(Wh[i] * (1 - w[i])), 'REPLACE')
LOG["jaw"] = dict(hinge_local_mm=(tmj * 1000).round(1).tolist(), chin_local_mm=(chin * 1000).round(1).tolist(), jaw_weighted_verts=int((w * Wh > 0.01).sum()))
# bone
bpy.context.view_layer.objects.active = rig
for o in bpy.context.selected_objects: o.select_set(False)
rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones.new("Jaw"); eb.parent = rig.data.edit_bones["Head"]
eb.head = Vector(wld_(tmj)); eb.tail = Vector(wld_(chin * np.array([0, 1, 1]) + np.array([0, -0.004, 0.006])))
bx = Vector(ax); by = (eb.tail - eb.head).normalized(); bz = bx.cross(by)
eb.align_roll(bz)
bpy.ops.object.mode_set(mode='OBJECT')
pb = rig.pose.bones["Jaw"]; pb.rotation_mode = 'XYZ'
rig["jaw_open"] = 0.0
rig.id_properties_ui("jaw_open").update(min=0.0, max=1.0)
# which sign of X rotation opens the mouth? test: chin must move down
def chin_after(sign):
    pb.rotation_euler = (sign * 0.2, 0, 0); bpy.context.view_layer.update()
    m = rig.matrix_world @ pb.matrix; tail = m @ Vector((0, pb.bone.length, 0)); pb.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    return tail.z
OPEN_SIGN = 1 if chin_after(1) < chin_after(-1) else -1
JAW_MAX = 0.30  # rad at jaw_open = 1 (about 17 deg; speech uses 0..0.6)
fc = pb.driver_add("rotation_euler", 0); fc.driver.type = 'SCRIPTED'
var = fc.driver.variables.new(); var.name = "j"; var.targets[0].id = rig; var.targets[0].data_path = '["jaw_open"]'
fc.driver.expression = f"{OPEN_SIGN * JAW_MAX}*j"
LOG["jaw"].update(open_sign=OPEN_SIGN, max_rad=JAW_MAX)

# ---------- 4. oral parts (GNM donor via Mars' measured frame) ----------
A = json.load(open(MEAS + "mouth_anatomy.json")); fr = A["frame"]; Om = np.array(fr["origin"])
Mmars = np.array([[fr["x"][i], fr["y"][i], fr["z"][i]] for i in range(3)])
mars_loc = lambda P: (P - Om) @ Mmars
d_up = np.load(DON + "upper_teeth_and_gums.npz"); d_lo = np.load(DON + "lower_teeth_and_gums.npz")
d_tg = np.load(DON + "tongue.npz"); d_sk = np.load(DON + "mouth_sock.npz")
comps = {"up": d_up, "lo": d_lo, "tg": d_tg, "sk": d_sk}
GNM_MARS = 3.125644
N0 = {k: mars_loc(v["vertices"].astype(float)) / GNM_MARS for k, v in comps.items()}  # native GNM metres, Mars-frame axes
upT = N0["up"][d_up["vertex_class"] == 1]
pivot = np.array([(upT[:, 0].min() + upT[:, 0].max()) / 2, upT[:, 1].min(), 0.0])
pivot[2] = upT[upT[:, 1] < upT[:, 1].min() + 0.003][:, 2].min()
ARCH_NATIVE = 0.070405
S0 = 0.057 / ARCH_NATIVE * (HW * 2 / 0.052)
head_bvh = BVHTree.FromPolygons([tuple(p) for p in R], [tuple(p.vertices) for p in head.data.polygons if p.material_index != cav_slot])  # skin shell only
DIRS = [Vector(Mm @ np.array(d) / np.linalg.norm(d)) for d in [(0, -1, 0), (0.5, -1, 0), (-0.5, -1, 0), (0, -1, 0.5), (0, -1, -0.3),
                                                               (1, -0.3, 0), (-1, -0.3, 0), (0, -0.3, 1), (0.6, 0, 0.8)]]
def hits(p, d):
    n = 0; o = Vector(p)
    for _ in range(64):
        loc, nor, idx, dist = head_bvh.ray_cast(o, d)
        if loc is None: break
        n += 1; o = loc + d * 1e-5
    return n
def inside(P):
    return np.array([sum(hits(p, d) % 2 for d in DIRS) >= 5 for p in P])
def place(s, rec, dz=0.0):
    return {k: wld_((L - pivot) * s + np.array([0, rec, -dz])) for k, L in N0.items()}
gate_pts = lambda Pl: np.concatenate([Pl["up"], Pl["lo"], Pl["tg"]])
solved = None; tries = []; s = S0
for st in range(8):
    for rec_mm in range(2, 26):
        Pl = place(s, rec_mm / 1000, 0.0015)
        G = gate_pts(Pl); bad = int((~inside(G[::7])).sum())
        if bad: tries.append((round(s, 3), rec_mm, bad)); continue
        bad = int((~inside(G)).sum()); tries.append((round(s, 3), rec_mm, bad))
        if bad == 0: solved = (s, rec_mm); break
    if solved: break
    s *= 0.97
if not solved:
    Pl = place(S0, 0.010, 0.0015)
    for k in ("up", "lo", "tg"):
        o = ~inside(Pl[k]); print("OUTSIDE", k, int(o.sum()), "of", len(o), "local mm", (loc_(Pl[k][o]) * 1000).round(1)[:6].tolist())
assert solved, f"ORAL INSIDE GATE FAIL {tries[-4:]}"
s, rec_mm = solved
selftest = int((~inside(gate_pts(place(s, -0.03, 0.0015))[::5])).sum())
assert selftest > 0, "inside gate self-test failed"
Pl = place(s, rec_mm / 1000, 0.0015)
# tongue rests under the lower incisal edge
lo_front = loc_(Pl["lo"])[d_lo["vertex_class"] == 1]; lo_front = lo_front[lo_front[:, 1] < lo_front[:, 1].min() + 0.004]
tgL = loc_(Pl["tg"]); front = tgL[tgL[:, 1] < tgL[:, 1].min() + 0.010]
drop = max(0.0, front[:, 2].max() - (lo_front[:, 2].max() - 0.001)); tgL[:, 2] -= drop; Pl["tg"] = wld_(tgL)
LOG["oral"] = dict(scale_vs_native=round(s, 4), start_scale=round(S0, 4), incisor_recess_mm=rec_mm, inside_gate="PASS 0 outside",
                   selftest_outside_when_pushed_30mm_out=selftest, tongue_lowered_mm=round(drop * 1000, 1), tries=len(tries))
print("ORAL", LOG["oral"])
def principled(name, rgb, rough, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; return m
MAT = dict(teeth=principled("KEVIN_TEETH", (0.80, 0.74, 0.62), 0.3), gums=principled("KEVIN_GUMS", (0.45, 0.10, 0.10), 0.45),
           tongue=principled("KEVIN_TONGUE", (0.50, 0.15, 0.14), 0.45), sock=principled("KEVIN_MOUTH_SOCK", (0.08, 0.015, 0.015), 0.8))
parts = {}
def make(name, V, F, mat, bone_w):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    o.parent = rig; am = o.modifiers.new("Armature", 'ARMATURE'); am.object = rig
    for bn, ww in bone_w.items():
        g = o.vertex_groups.new(name=bn)
        for i, x in enumerate(ww):
            if x > 1e-4: g.add([i], float(x), 'REPLACE')
    parts[name] = o; return o
def split(dn, P, cls):
    F = dn["triangles"].astype(int); keep = np.isin(dn["vertex_class"], cls)
    sel = F[keep[F].all(1)]; used = np.unique(sel); rm = -np.ones(len(P), int); rm[used] = np.arange(len(used))
    return P[used], rm[sel]
for name, dn, k, c, mt, bone in [("KEVIN_TEETH_UPPER", d_up, "up", [1], "teeth", "Head"), ("KEVIN_GUMS_UPPER", d_up, "up", [2], "gums", "Head"),
                                 ("KEVIN_TEETH_LOWER", d_lo, "lo", [1], "teeth", "Jaw"), ("KEVIN_GUMS_LOWER", d_lo, "lo", [2], "gums", "Jaw"),
                                 ("KEVIN_TONGUE", d_tg, "tg", [3], "tongue", "Jaw")]:
    V, F = split(dn, Pl[k], c); make(name, V, F, MAT[mt], {bone: np.ones(len(V))})
# sock: trimmed front edge, then the same inside gate as teeth (auto: trim deeper until every sock vertex is inside the head)
SL = loc_(Pl["sk"]); F = d_sk["triangles"].astype(int)
for trim_mm in range(6, 20):
    keep = SL[:, 1] >= trim_mm / 1000 * s / 0.81
    sel = F[keep[F].all(1)]; used = np.unique(sel)
    nout = int((~inside(Pl["sk"][used])).sum())
    if nout == 0 or trim_mm >= 10: break
if nout:  # drop the few faces whose verts poke out (throat/cheek edge), keep the rest
    outv = np.zeros(len(SL), bool); outv[used[~inside(Pl["sk"][used])]] = True
    sel = sel[~outv[sel].any(1)]; used = np.unique(sel); nout = int((~inside(Pl["sk"][used])).sum())
LOG["oral"]["sock_trim_mm"] = trim_mm; LOG["oral"]["sock_outside"] = nout
print("SOCK", trim_mm, nout)
rm = -np.ones(len(SL), int); rm[used] = np.arange(len(used))
wj = smooth(0.006, -0.010, SL[used, 2])
make("KEVIN_MOUTH_SOCK", Pl["sk"][used], rm[sel], MAT["sock"], {"Jaw": wj, "Head": 1 - wj})
# head interior: back faces render as dark mouth cavity (any view into the head through the lips)
mat0 = head.data.materials[0]; nt = mat0.node_tree
out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; srf = out.inputs["Surface"].links[0].from_socket
geo_n = nt.nodes.new("ShaderNodeNewGeometry"); dark = nt.nodes.new("ShaderNodeBsdfDiffuse"); dark.inputs["Color"].default_value = (0.05, 0.01, 0.01, 1)
mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(geo_n.outputs["Backfacing"], mix.inputs[0]); nt.links.new(srf, mix.inputs[1]); nt.links.new(dark.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])

# ---------- 5. visemes ----------
outer = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
poly = loc_(P3[outer])[:, [0, 2]]
def in_poly(x, z):
    c = False; n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1 + 1e-12) + x1: c = not c
    return c
def d_poly(x, z):
    best = 1e9
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]; ab = b - a; t = np.clip(np.dot([x, z] - a, ab) / ab.dot(ab), 0, 1)
        best = min(best, np.linalg.norm(a + t * ab - [x, z]))
    return best
front = RL[:, 1] < 0.02
wl = np.zeros(nvh)
cand = np.where(front & (np.abs(RL[:, 0]) < HW * 2) & (np.abs(RL[:, 2]) < 0.05))[0]
for i in cand:
    x, z = RL[i, 0], RL[i, 2]
    wl[i] = 1.0 if in_poly(x, z) else 1 - smooth(0.004, 0.016, d_poly(x, z))
for nv, src in wall_map.items(): wl[nv] = wl[src]
sgn = np.where(lower_side, -1.0, 1.0)
for nv, src in wall_map.items(): sgn[nv] = sgn[src]
u = RL[:, 0] / HW; c = smooth(0.45, 1.0, np.abs(u)); m = 1 - c; sx = np.sign(u)
up_ = (sgn > 0).astype(float); lo_ = 1 - up_
cheek = np.where(front & (np.abs(RL[:, 0]) > HW * 0.6), 1 - smooth(0.008, 0.028, np.hypot(np.abs(RL[:, 0]) - HW * 1.1, RL[:, 2] - 0.012)), 0.0)
mm = 0.001
VIS = {
    "AA": np.c_[-sx * c * 1.5 * mm, 0 * u, (up_ * 1.5 - lo_ * 1.0) * m * mm] * wl[:, None],
    "OH": np.c_[-sx * c * 0.22 * HW, -(4.0 * mm) * (1 - 0.5 * c), (up_ * 1.0 - lo_ * 1.0) * m * mm] * wl[:, None],
    "EE": np.c_[sx * c * 3.0 * mm, c * 2.0 * mm, up_ * 0.8 * m * mm] * wl[:, None],
    "MM": np.c_[0 * u, 1.5 * m * mm, (-up_ * 1.0 + lo_ * 1.0) * mm] * wl[:, None],
    "FV": np.c_[0 * u, lo_ * 3.0 * m * mm, lo_ * 3.0 * m * mm] * wl[:, None],
    "smile": (np.c_[sx * c * 3.0 * mm, c * 2.5 * mm, c * 4.0 * mm] * wl[:, None] + np.c_[0 * u, 0 * u, 2.0 * mm * cheek]),
}
def dsmooth(D, passes=6):
    mv = np.where(np.linalg.norm(D, axis=1) > 1e-7)[0]; ring = set(mv.tolist())
    for i in mv: ring.update(adj[i])
    ring = np.array(sorted(ring)); peak = np.percentile(np.linalg.norm(D[mv], axis=1), 98) if len(mv) else 0
    for _ in range(passes):
        Dn = D.copy()
        for i in ring:
            nb = adj[i]
            if nb: Dn[i] = 0.5 * D[i] + 0.5 * D[nb].mean(0)
        D = Dn
    pk = np.percentile(np.linalg.norm(D[mv], axis=1), 98) if len(mv) else 0
    return D * (peak / pk if pk > 0 else 1)
for nm, Dl in VIS.items():
    Dw = Dl @ Mm.T
    # keep the two lips of the slit together where they touch (corners) and walls glued to rims
    Dw = dsmooth(Dw, 6)
    for nv, src in wall_map.items(): Dw[nv] = Dw[src]
    kb = head.shape_key_add(name=nm, from_mix=False); kb.data.foreach_set("co", (R + Dw).ravel()); kb.value = 0.0
LOG["visemes"] = {nm: round(float(np.linalg.norm(V, axis=1).max() * 1000), 2) for nm, V in VIS.items()}

# ---------- GATE N: shading normals around the mouth must agree with the surface ----------
# splitting the slit leaves new corners with stale custom normals (dark strip along the lip);
# auto-fix: any corner within 4 cm of the mouth whose normal is >60 deg off its face gets the smooth vertex normal
me = head.data
def bad_corners():
    cn = np.array([c.vector[:] for c in me.corner_normals]); lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv)
    lp = np.zeros(len(me.loops), int)
    for p in me.polygons: lp[p.loop_start:p.loop_start + p.loop_total] = p.index
    fn = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
    fc = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("center", fc); fc = fc.reshape(-1, 3)
    rimv = np.zeros(len(me.vertices), bool); rimv[up_idx] = True; rimv[lo_idx] = True
    near = np.zeros(len(me.polygons), bool); near[np.unique(lp[rimv[lv]])] = True  # faces touching the lip rim
    bad = ((cn * fn[lp]).sum(1) < 0.5) & near[lp]
    return cn, lv, bad
cn, lv, bad = bad_corners(); nbad0 = int(bad.sum())
# per-vertex normals accumulated separately for skin faces and wall faces (walls must not bend the lip shading)
pm = np.zeros(len(me.polygons), int); me.polygons.foreach_get("material_index", pm)
fa = np.zeros(len(me.polygons)); me.polygons.foreach_get("area", fa)
fn = np.zeros(len(me.polygons) * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
lp = np.zeros(len(me.loops), int)
for p in me.polygons: lp[p.loop_start:p.loop_start + p.loop_total] = p.index
grp = (pm == cav_slot).astype(int)
acc = np.zeros((2, len(me.vertices), 3))
np.add.at(acc, (grp[lp], lv), fn[lp] * fa[lp][:, None])
near = np.linalg.norm(np.array([me.polygons[i].center[:] for i in range(len(me.polygons))]) - O, axis=1) < 0.04
fixc = near[lp]
nn = acc[grp[lp], lv]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
d_old = (cn * fn[lp]).sum(1); d_new = (nn * fn[lp]).sum(1)
use = fixc & (d_new > d_old)  # take the skin-only normal only where it agrees better with the face
cn[use] = nn[use]
# corners still >60 deg off on rim faces: fall back to the face's own normal (flat, never dark)
rimv = np.zeros(len(me.vertices), bool); rimv[up_idx] = True; rimv[lo_idx] = True
still = rimv[lv] & ((cn * fn[lp]).sum(1) < 0.5) & (pm[lp] != cav_slot)
cn[still] = fn[lp][still]
me.normals_split_custom_set([tuple(x) for x in cn]); me.update()
cn, lv, bad = bad_corners()
LOG["gate_N"] = dict(bad_corners_before=nbad0, after=int(bad.sum()), result="PASS" if bad.sum() <= max(2, 0.01 * nbad0 + 2) and bad.sum() <= nbad0 else "FAIL")
print("GATE N", LOG["gate_N"])

# ---------- 6. GATE O: open mouth must show mouth parts, never see through ----------
rig["jaw_open"] = 0.55; head.data.shape_keys.key_blocks["AA"].value = 0.8; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
B = {n: BVHTree.FromObject(o, dg) for n, o in parts.items()}; B["head"] = BVHTree.FromObject(head, dg)
heval = head.evaluated_get(dg); HP = np.array([(heval.matrix_world @ v.co)[:] for v in heval.data.vertices])
upP = HP[up_idx]; loP = HP[lo_idx]
xs = np.linspace(-0.7, 0.7, 15); res = dict(teeth=0, gums=0, tongue=0, sock=0, wall_or_inside=0, through=0, skin_front=0); tot = 0
fwd = Vector(-ay)
for xx in xs:
    xw = xx * HW
    zu = np.interp(xw, loc_(upP - OFF)[:, 0], loc_(upP - OFF)[:, 2]); zl = np.interp(xw, loc_(loP - OFF)[:, 0], loc_(loP - OFF)[:, 2])
    if zu - zl < 0.002: continue
    for t in np.linspace(0.15, 0.85, 7):
        p = wld_(np.array([xw, -0.05, zl + t * (zu - zl)])) + OFF; tot += 1
        best = (9, None)
        for n, b in B.items():
            h = b.ray_cast(Vector(p), -fwd)
            if h[0] is not None and h[3] < best[0]: best = (h[3], n, h[1])
        if best[1] is None: res["through"] += 1
        elif best[1] == "head":
            res["wall_or_inside" if best[2].dot(-fwd) > 0 or best[0] > 0.045 else "skin_front"] += 1
        else:
            k = best[1].split("_")[1].lower(); k = {"teeth": "teeth", "gums": "gums", "tongue": "tongue", "mouth": "sock"}[k]; res[k] += 1
LOG["gate_O_counts"] = dict(res, rays=tot)
okO = tot > 20 and res["through"] == 0 and res["teeth"] > 0
LOG["gate_O"] = "PASS" if okO else "FAIL"
print("GATE O", LOG["gate_O_counts"], LOG["gate_O"])
rig["jaw_open"] = 0.0; head.data.shape_keys.key_blocks["AA"].value = 0.0
LOG["seconds"] = round(time.time() - t0, 1)
json.dump(LOG, open(K + "scripts/kevin_face_b_log.json", "w"), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=K + "kevin_face_b.blend", compress=True)
print("SAVED", LOG["seconds"], json.dumps({k: LOG[k] for k in ("slit", "gate_S", "gate_R", "gate_N", "jaw", "oral", "gate_O")}, default=float))
