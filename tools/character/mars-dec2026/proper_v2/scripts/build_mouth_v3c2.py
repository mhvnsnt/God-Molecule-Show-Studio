"""v3c second pass — delete the 3 remaining mixed-weight skin faces the first
pass missed (their mean-of-verts centre fell just outside the box test;
p.center falls inside). Same criteria, p.center box test."""
import bpy, bmesh, json
IN = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v3c.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=IN)
head = bpy.data.objects["MARS_LOD2_proper"]
n = len(head.data.vertices)
vg = head.vertex_groups["jaw"]
jw = [0.0]*n
for v in head.data.vertices:
    for g in v.groups:
        if g.group == vg.index: jw[v.index] = g.weight
me = head.data
bm = bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table()
to_delete = []
for f in bm.faces:
    if f.material_index != 0: continue
    c = f.calc_center_median()
    if not (-0.14 < c[0] < 0.09 and -0.47 < c[1] < -0.37 and 0.18 < c[2] < 0.27): continue
    ws = [jw[v.index] for v in f.verts]
    if min(ws) < 0.1 and max(ws) > 0.9:
        to_delete.append(f)
print("second-pass deletions:", len(to_delete), [f.index for f in to_delete])
bmesh.ops.delete(bm, geom=to_delete, context='FACES')
bm.to_mesh(me); bm.free()
# verify
jw2 = [0.0]*len(head.data.vertices)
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
print("mixed skin faces remaining after pass 2:", left)
log = json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_mouth_v3c_log.json"))
log["skin_faces_deleted_pass2"] = len(to_delete)
log["mixed_skin_faces_remaining"] = left
json.dump(log, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_mouth_v3c_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=IN)
print("SAVED", IN)
