"""v3c — remove the blue bars.
Base: derived/MARS_LOD2_mouth_v3b.blend.
Root cause (found by looking + measuring, not by guessing): the mouth at
rest is a thin slit — the lip lines are only ~2 mm apart at the centre
(lip_inner_upper z 0.2397, lip_inner_lower z 0.2377). A 4.5 mm voxel quad
can span that slit, so 27 skin faces straddle it: some of their verts sit
above the lip line (jaw=0, stay) and some below it (jaw=1, drop 75 mm).
When the jaw opens those faces stretch into 75 mm vertical blue bars
across the mouth — the "prison bars" in the v3b closeup. No head face
actually bridges the hole (bridging-face check: 0); the bars are these
straddling quads stretching.
Fix 1 — DELETE the 27 mixed-weight skin faces in the mouth box (material 0,
min jaw_w < 0.1 and max jaw_w > 0.9). They sit on the slit; removing them
just opens the slit a few mm where it should be open anyway. The 5 mm
cavity wall behind the rim still lines the opening.
Fix 2 — wall faces (material 2): 55 in the mouth box have knife-edge mixed
weights (verts within ~1 mm of the lip midline). Set every vert of a wall
face to the jaw weight of that face's vert nearest the lip loop, so each
wall quad moves with one lip, not both.
Output: derived/MARS_LOD2_mouth_v3c.blend + build_mouth_v3c_log.json
"""
import bpy, bmesh, json, time
import numpy as np
IN = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3b.blend"
OUT = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3c.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
t0 = time.time()
LOG = {"base": IN, "fixes": ["delete_straddling_skin_faces", "wall_weights_consistent"]}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
head = [o for o in bpy.data.objects if o.name == 'MARS_LOD2_proper'][0]
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]
up = np.array(A["contours"]["lip_inner_upper"], dtype=float)
lo = np.array(A["contours"]["lip_inner_lower"], dtype=float)
org = np.array(fr["origin"], dtype=float)
Mx = np.array(fr["x"], dtype=float); Mz = np.array(fr["z"], dtype=float); My = np.array(fr["y"], dtype=float)
loop_pts = np.vstack([up, lo[::-1]])
loop_lx = (loop_pts - org) @ Mx; loop_lz = (loop_pts - org) @ Mz
n = len(head.data.vertices)
co = np.empty(n*3); head.data.vertices.foreach_get("co", co); co = co.reshape(n,3)
vg = head.vertex_groups["jaw"]
jw = np.zeros(n)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
lx = (co - org) @ Mx; lz_loc = (co - org) @ Mz; ly = (co - org) @ My
dmin = np.full(n, 1e9)
for i in range(len(loop_lx)):
    x1, z1 = loop_lx[i], loop_lz[i]; x2, z2 = loop_lx[(i+1) % len(loop_lx)], loop_lz[(i+1) % len(loop_lx)]
    dx, dz = x2-x1, z2-z1; L2 = dx*dx + dz*dz
    tt = np.clip(((lx-x1)*dx + (lz_loc-z1)*dz) / max(L2, 1e-12), 0, 1)
    px, pz = x1 + tt*dx, z1 + tt*dz
    dmin = np.minimum(dmin, np.hypot(lx-px, lz_loc-pz))
me = head.data
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
deform = bm.verts.layers.deform.verify()
jaw_idx = vg.index
# Fix 1: delete mixed-weight skin faces in mouth box
to_delete = []
for f in bm.faces:
    if f.material_index != 0: continue
    c = np.mean([v.co[:] for v in f.verts], axis=0)
    if not (-0.14 < c[0] < 0.09 and -0.47 < c[1] < -0.37 and 0.18 < c[2] < 0.27): continue
    ws = [jw[v.index] for v in f.verts]
    if min(ws) < 0.1 and max(ws) > 0.9:
        to_delete.append(f)
LOG["skin_faces_deleted"] = len(to_delete)
bmesh.ops.delete(bm, geom=to_delete, context='FACES')
print("deleted skin straddle faces:", len(to_delete))
# Fix 2: wall faces — consistent weight = weight of vert nearest the lip loop
fixed = 0
for f in bm.faces:
    if f.material_index != 2: continue
    c = np.mean([v.co[:] for v in f.verts], axis=0)
    if not (-0.14 < c[0] < 0.09 and -0.47 < c[1] < -0.37 and 0.18 < c[2] < 0.27): continue
    ws = [jw[v.index] for v in f.verts]
    if min(ws) < 0.1 and max(ws) > 0.9:
        anchor = min(f.verts, key=lambda v: dmin[v.index])
        w_anchor = jw[anchor.index]
        for v in f.verts:
            v[deform][jaw_idx] = w_anchor
            # also clear head weight so it sums right: head = 1 - jaw (no dreads here)
            head_idx = head.vertex_groups["head"].index
            v[deform][head_idx] = 1.0 - w_anchor
        fixed += 1
LOG["wall_faces_weight_fixed"] = fixed
print("wall faces weight-fixed:", fixed)
bm.to_mesh(me); bm.free()
# verify: no mixed-weight skin faces left in mouth box
n2 = len(head.data.vertices)
co2 = np.empty(n2*3); head.data.vertices.foreach_get("co", co2); co2 = co2.reshape(n2,3)
jw2 = np.zeros(n2)
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw2[v.index] = g.weight
left = 0
for p in head.data.polygons:
    if p.material_index != 0: continue
    c = p.center
    if -0.14 < c.x < 0.09 and -0.47 < c.y < -0.37 and 0.18 < c.z < 0.27:
        ws = [jw2[i] for i in p.vertices]
        if min(ws) < 0.1 and max(ws) > 0.9: left += 1
LOG["mixed_skin_faces_remaining"] = left
print("mixed skin faces remaining:", left, "| verts:", n, "->", n2, "| faces:", len(head.data.polygons))
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_mouth_v3c_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, LOG)
