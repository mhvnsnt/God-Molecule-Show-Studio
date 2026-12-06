"""DIAG — rest vs jaw-open deformation per vertex/face ("weighted shard" check).
Loads the finished rigged blend, evaluates the head mesh at jaw_open 0 and 1
(armature + shape keys applied via the depsgraph), and reports:
  - per-vertex displacement (max / mean, and the worst verts)
  - per-face edge-length stretch ratio open/rest (worst 20 faces + stats)
  - per-edge displacement jump |disp(a)-disp(b)| (the shard signature: one
    vert of an edge moving far while its neighbour stays)
A face is a "shard" if its longest edge stretches > 2.5x or an edge's
displacement jump is > 25 mm. Own script for this job.
"""
import bpy, json, time
import numpy as np

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/diag_deform_log.json"
t0 = time.time()

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects["MARS_rig_v2"]
head = [o for o in bpy.data.objects if o.name.startswith("MARS_LOD2_proper")][0]
print("head", head.name, len(head.data.vertices), "faces", len(head.data.polygons))

def eval_co(jaw):
    arm["jaw_open"] = jaw
    # mirror build_c's measure_jaw: entering POSE mode is what forces the
    # jaw drivers to re-evaluate (a bare view_layer.update() leaves the
    # depsgraph stale and returns the rest mesh for both poses).
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    arm.pose.bones["jaw"].rotation_mode = 'XYZ'
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = head.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=float)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ev.to_mesh_clear()
    bpy.ops.object.mode_set(mode='OBJECT')
    return co

rest = eval_co(0.0)
opn = eval_co(1.0)
disp = np.linalg.norm(opn - rest, axis=1)
print(f"displacement: max {disp.max()*1000:.1f} mm  mean {disp.mean()*1000:.1f} mm  "
      f"verts >40mm: {(disp > 0.04).sum()}  verts 20-40mm: {((disp > 0.02) & (disp <= 0.04)).sum()}")

# edges + faces from the base mesh (topology identical in both evaluations)
edges = np.empty(len(head.data.edges) * 2, dtype=int)
head.data.edges.foreach_get("vertices", edges)
edges = edges.reshape(-1, 2)
polys = [tuple(p.vertices) for p in head.data.polygons]

# per-edge displacement jump (shard signature)
ejump = np.linalg.norm((opn - rest)[edges[:, 0]] - (opn - rest)[edges[:, 1]], axis=1)
worst_e = np.argsort(ejump)[::-1][:20]
print("worst edge displacement jumps (mm):")
for ei in worst_e:
    a, b = edges[ei]
    print(f"  edge {ei}: jump {ejump[ei]*1000:.1f} mm  disp a {disp[a]*1000:.1f} b {disp[b]*1000:.1f}  rest pos {rest[a].round(3)}")

# per-face edge stretch
def edge_len(co, e):
    return np.linalg.norm(co[e[:, 0]] - co[e[:, 1]], axis=1)
lr, lo = edge_len(rest, edges), edge_len(opn, edges)
# map edges to faces: build face->edge index via polygon edge keys
face_edges = []
for p in head.data.polygons:
    vs = list(p.vertices)
    fe = []
    for i in range(len(vs)):
        a, b = vs[i], vs[(i + 1) % len(vs)]
        fe.append((min(a, b), max(a, b)))
    face_edges.append(fe)
ekey = {(min(a, b), max(a, b)): i for i, (a, b) in enumerate(edges)}
stretch = np.zeros(len(polys))
for fi, fe in enumerate(face_edges):
    rs = [lr[ekey[k]] for k in fe]
    os_ = [lo[ekey[k]] for k in fe]
    stretch[fi] = max(o / r if r > 1e-9 else 1.0 for r, o in zip(rs, os_))
print(f"face edge stretch: max {stretch.max():.2f}x  mean {stretch.mean():.3f}x  "
      f"median {np.median(stretch):.3f}x  faces >2.5x: {(stretch > 2.5).sum()}  faces >1.5x: {(stretch > 1.5).sum()}")
worst_f = np.argsort(stretch)[::-1][:20]
print("worst faces (stretch, rest centre):")
for fi in worst_f:
    c = rest[list(polys[fi])].mean(0)
    print(f"  face {fi}: {stretch[fi]:.2f}x  centre {c.round(3)}")

# lip-zone summary: verts within 30 mm of the mouth centre
mc = np.array([-0.036, -0.432, 0.237])
d = np.linalg.norm(rest - mc, axis=1)
sel = d < 0.05
print(f"mouth zone (<50mm): {sel.sum()} verts, max disp {disp[sel].max()*1000:.1f} mm, "
      f"max edge jump {(ejump[np.isin(edges[:,0], np.where(sel)[0])]).max()*1000:.1f} mm (approx)")

LOG = dict(max_disp_mm=round(float(disp.max() * 1000), 1),
           mean_disp_mm=round(float(disp.mean() * 1000), 2),
           max_edge_jump_mm=round(float(ejump.max() * 1000), 1),
           worst_edges=[dict(edge=int(e), jump_mm=round(float(ejump[e] * 1000), 1),
                             rest_pos=[round(float(v), 3) for v in rest[edges[e][0]]]) for e in worst_e[:10]],
           max_face_stretch=round(float(stretch.max()), 2),
           mean_face_stretch=round(float(stretch.mean()), 3),
           faces_over_2_5x=int((stretch > 2.5).sum()),
           faces_over_1_5x=int((stretch > 1.5).sum()),
           worst_faces=[dict(face=int(f), stretch=round(float(stretch[f]), 2),
                             centre=[round(float(v), 3) for v in rest[list(polys[f])].mean(0)]) for f in worst_f[:10]],
           shard_pass=bool(stretch.max() < 2.5 and ejump.max() < 0.025),
           time_s=round(time.time() - t0, 1))
json.dump(LOG, open(OUT, "w"), indent=2)
print("SHARD PASS" if LOG["shard_pass"] else "SHARD FAIL", json.dumps(LOG, indent=1))
