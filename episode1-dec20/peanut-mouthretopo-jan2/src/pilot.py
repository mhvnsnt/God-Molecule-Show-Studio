import bpy, bmesh, json, hashlib, math
from mathutils import Vector
# ROI box: mouth region front face
ROI=lambda v: abs(v.x)<0.175 and -0.39<v.z<-0.13 and v.y<-0.15
def gnm_hash():
    h={}
    for o in bpy.data.objects:
        if o.name.startswith("GNM_"):
            data=b"".join(struct.pack("<3f",*v.co) for v in o.data.vertices)
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks:
                    data+=b"".join(struct.pack("<3f",*p.co) for p in k.data)
            h[o.name]=hashlib.sha256(data).hexdigest()
    return h
import struct
before_gnm=gnm_hash()
skin=bpy.data.objects["Peanut"]
basis=[v.co.copy() for v in skin.data.vertices]
roi=[i for i,v in enumerate(basis) if ROI(v)]
print("ROI verts",len(roi),"of",len(basis))
# snapshot outside ROI basis
outside={i:tuple(basis[i]) for i in range(len(basis)) if i not in set(roi)}
# --- edit ops ROI only ---
bpy.context.view_layer.objects.active=skin
bpy.ops.object.mode_set(mode='EDIT')
bm=bmesh.from_edit_mesh(skin.data)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
for v in bm.verts: v.select = ROI(v.co)
for f in bm.faces: f.select = all(ROI(v.co) for v in f.verts)
bmesh.update_edit_mesh(skin.data)
# weld duplicate seam verts in ROI
bpy.ops.mesh.remove_doubles(threshold=0.0004, use_unselected=False)
# dissolve degenerate
bpy.ops.mesh.dissolve_degenerate(threshold=0.0001)
# tris to quads ROI
bm=bmesh.from_edit_mesh(skin.data)
for v in bm.verts: v.select = ROI(v.co)
for f in bm.faces: f.select = all(ROI(v.co) for v in f.verts)
bmesh.update_edit_mesh(skin.data)
bpy.ops.mesh.tris_convert_to_quads(face_threshold=0.698, shape_threshold=0.698, uvs=True, vcols=True, seam=True, sharp=True, materials=True)
bpy.ops.object.mode_set(mode='OBJECT')
print("after verts",len(skin.data.vertices),"polys",len(skin.data.polygons))
# weight smooth ROI only: smooth jaw weight toward neighbor mean, renormalize head=1-jaw
import collections
adj=collections.defaultdict(set)
for e in skin.data.edges:
    adj[e.vertices[0]].add(e.vertices[1]); adj[e.vertices[1]].add(e.vertices[0])
jaw_i=skin.vertex_groups["jaw"].index; head_i=skin.vertex_groups["head"].index
def getw(v,gi):
    for g in v.groups:
        if g.group==gi: return g.weight
    return 0.0
for _ in range(3):
    w={i:getw(skin.data.vertices[i],jaw_i) for i in range(len(skin.data.vertices))}
    for i,v in enumerate(skin.data.vertices):
        if ROI(v.co) and adj[i]:
            nw=0.5*w[i]+0.5*sum(w[j] for j in adj[i])/len(adj[i])
            skin.vertex_groups["jaw"].add([i],nw,'REPLACE')
            skin.vertex_groups["head"].add([i],1-nw,'REPLACE')
# delta discontinuity repair ROI keys: blend key delta toward neighbor mean where jump>2mm on short edge
basis2=[v.co.copy() for v in skin.data.vertices]
for k in skin.data.shape_keys.key_blocks[1:]:
    deltas=[k.data[i].co-basis2[i] for i in range(len(basis2))]
    new=list(deltas)
    for i in range(len(basis2)):
        if not ROI(basis2[i]) or not adj[i]: continue
        jumps=[(deltas[i]-deltas[j]).length for j in adj[i] if (basis2[i]-basis2[j]).length<0.01]
        if jumps and max(jumps)>0.002:
            mean=sum((deltas[j] for j in adj[i]),Vector())/len(adj[i])
            new[i]=deltas[i].lerp(mean,0.5)
    for i in range(len(basis2)):
        if new[i]!=deltas[i]: k.data[i].co=basis2[i]+new[i]
# gates
after_gnm=gnm_hash()
print("GNM identical",before_gnm==after_gnm)
# outside ROI drift: verts count changed by weld; check non-ROI verts still present exact via set
after_set=set(tuple(v.co) for v in skin.data.vertices)
missing=sum(1 for i,c in outside.items() if c not in after_set)
print("outside ROI basis missing",missing,"of",len(outside))
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/peanut-mouthretopo-jan2/peanut_mouthretopo_pilot.blend")
json.dump({"roi_verts_before":len(roi),"verts_after":len(skin.data.vertices),"polys_after":len(skin.data.polygons),"gnm_identical":before_gnm==after_gnm,"outside_missing":missing},open("/home/hatch/workspace/peanut-mouthretopo-jan2/pilot_gates.json","w"),indent=1)
