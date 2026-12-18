"""Kevin body clean-up for posing (Dec 18 round 3).

The Tripo statue is a T-pose with auto skin weights on an unwelded triangle soup.
Dropping the arms tore the shirt at the armpits. Industry fix, all automatic:
 1. weld the body (1e-6), restore the imported shading normals by Data Transfer
    from an unwelded copy (same fix as the head).
 2. smooth the skin weights in a falloff around each shoulder joint (graph
    Laplacian on the welded mesh, 30 passes, weights renormalized).
 3. armature deform with preserve volume (dual quaternion) + a Corrective Smooth
    modifier limited to the shoulder/armpit region.
GATE A (armpit): with arms posed down 1.0 rad, max edge stretch in the shoulder
region <= 3.0x rest and no face normal flipped > 120 deg vs rest in that region
(excluding < 1% outliers).
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects["KEVIN_rig"]; body = bpy.data.objects["KEVIN_body"]; LOG = {}
# 1. weld + normals
ref = body.copy(); ref.data = body.data.copy(); bpy.context.collection.objects.link(ref); ref.hide_render = True
for m in list(ref.modifiers): ref.modifiers.remove(m)
bm = bmesh.new(); bm.from_mesh(body.data); n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(body.data); bm.free(); body.data.update()
LOG["weld"] = dict(before=n0, after=len(body.data.vertices))
arm_mod = [m for m in body.modifiers if m.type == 'ARMATURE'][0]
dt = body.modifiers.new("NRM", 'DATA_TRANSFER'); dt.object = ref; dt.use_loop_data = True
dt.data_types_loops = {'CUSTOM_NORMAL'}; dt.loop_mapping = 'POLYINTERP_NEAREST'
while body.modifiers[0].name != "NRM": bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_move_up(modifier="NRM")
bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="NRM")
bpy.data.objects.remove(ref)
me = body.data; nv = len(me.vertices)
V = np.zeros(nv * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
E = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
# rest-space joint positions (mesh rest = armature rest + hips offset; measure in mesh space via evaluated rest)
RW = rig.matrix_world
def joint(bn):
    pb = rig.pose.bones[bn]; return np.array((RW @ pb.head)[:])
Mw = body.matrix_world.inverted()
J = {s: np.array((Mw @ RW @ rig.data.bones[s + "Arm"].head_local)[:]) for s in ("Left", "Right")}  # rest space (mesh basis = armature rest)
# 2. weight smoothing around shoulders
G = {g.name: g.index for g in body.vertex_groups}
names = [n for n in ("Spine1", "Spine2", "Neck", "LeftShoulder", "LeftArm", "LeftForeArm", "RightShoulder", "RightArm", "RightForeArm") if n in G]
W = np.zeros((nv, len(names)))
gi = {G[n]: k for k, n in enumerate(names)}
for v in me.vertices:
    for g in v.groups:
        k = gi.get(g.group)
        if k is not None: W[v.index, k] = g.weight
other = np.zeros(nv)  # weight belonging to groups we don't touch
tot = np.zeros(nv)
for v in me.vertices:
    tot[v.index] = sum(g.weight for g in v.groups)
other = tot - W.sum(1)
d = np.minimum(np.linalg.norm(V - J["Left"], axis=1), np.linalg.norm(V - J["Right"], axis=1))
fall = np.clip(1 - (d - 0.06) / 0.12, 0, 1); fall = fall * fall * (3 - 2 * fall)
region = fall > 0
print("DIAG J", J, "Vrange", V.min(0), V.max(0), "region", int(region.sum()), "bodymat", list(body.matrix_world))
deg = np.bincount(E.ravel(), minlength=nv).astype(float); deg[deg == 0] = 1
Ws = W.copy()
for _ in range(30):
    acc = np.zeros_like(Ws); np.add.at(acc, E[:, 0], Ws[E[:, 1]]); np.add.at(acc, E[:, 1], Ws[E[:, 0]])
    Ws = np.where(region[:, None], (1 - 0.5 * fall[:, None]) * Ws + 0.5 * fall[:, None] * acc / deg[:, None], Ws)
s_old = W.sum(1); s_new = Ws.sum(1); Ws *= (s_old / np.maximum(s_new, 1e-9))[:, None]
idx = np.where(region)[0]
for k, n in enumerate(names):
    g = body.vertex_groups[n]
    for i in idx:
        if Ws[i, k] > 1e-4: g.add([int(i)], float(Ws[i, k]), 'REPLACE')
        elif W[i, k] > 0: g.remove([int(i)])
cs_g = body.vertex_groups.new(name="SHOULDER_CS")
for i in idx: cs_g.add([int(i)], float(fall[i]), 'REPLACE')
LOG["weights"] = dict(region_verts=int(region.sum()), groups=names)
# 3. preserve volume + corrective smooth
arm_mod.use_deform_preserve_volume = True
cs = body.modifiers.new("CS", 'CORRECTIVE_SMOOTH'); cs.vertex_group = "SHOULDER_CS"; cs.factor = 0.6; cs.iterations = 12
cs.rest_source = 'ORCO'; cs.smooth_type = 'LENGTH_WEIGHTED'
# GATE A
PB = rig.pose.bones
AWi = rig.matrix_world.to_3x3().inverted()
def rot(bn, axis, ang):
    pb = PB[bn]; M = pb.matrix.copy(); p = M.translation.copy(); ax = (AWi @ Vector(axis)).normalized()
    pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-p) @ M; bpy.context.view_layer.update()
for b in PB: b.rotation_mode = 'QUATERNION' if b.name != "Jaw" else b.rotation_mode
rot("LeftArm", (1, 0, 0), 1.0); rot("RightArm", (1, 0, 0), -1.0)
dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg)
P = np.zeros(nv * 3); ev.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
er = region[E[:, 0]] & region[E[:, 1]]
L0 = np.linalg.norm(V[E[er, 0]] - V[E[er, 1]], axis=1); L1 = np.linalg.norm(P[E[er, 0]] - P[E[er, 1]], axis=1)
st = L1 / np.maximum(L0, 1e-7)
F = [tuple(p.vertices) for p in me.polygons]
fr = np.array([region[list(f)].all() for f in F])
def fn(X):
    out = []
    for f, r in zip(F, fr):
        if not r: continue
        a_, b_, c_ = X[f[0]], X[f[1]], X[f[2]]; n = np.cross(b_ - a_, c_ - a_); out.append(n / (np.linalg.norm(n) + 1e-12))
    return np.array(out)
flip = (fn(V) * fn(P)).sum(1) < -0.5
p99 = float(np.percentile(st, 99)); fl = float(flip.mean())
LOG["gate_A"] = dict(stretch_p99=round(p99, 2), stretch_max=round(float(st.max()), 2), flipped_frac=round(fl, 4),
                     result="PASS" if p99 <= 3.0 and fl <= 0.01 else "FAIL")
print("GATE A", LOG["gate_A"])
for b in PB:
    if b.name != "Jaw": b.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
json.dump(LOG, open(OUT.replace(".blend", "_log.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", json.dumps(LOG))
