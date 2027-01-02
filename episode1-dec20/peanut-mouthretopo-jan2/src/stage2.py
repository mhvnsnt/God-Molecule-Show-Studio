import bpy, bmesh, json, hashlib, struct, collections
def gnm_hash():
    h={}
    for o in bpy.data.objects:
        if o.name.startswith("GNM_"):
            data=b"".join(struct.pack("<3f",*v.co) for v in o.data.vertices)
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks: data+=b"".join(struct.pack("<3f",*p.co) for p in k.data)
            h[o.name]=hashlib.sha256(data).hexdigest()
    return h
before=gnm_hash()
skin=bpy.data.objects["Peanut"]
# corner patch region both sides, below mustache line
PATCH=lambda v: 0.085<abs(v.x)<0.16 and -0.32<v.z<-0.235 and v.y<-0.22
idx=[i for i,v in enumerate(skin.data.vertices) if PATCH(v.co)]
print("patch verts",len(idx))
adj=collections.defaultdict(set)
for e in skin.data.edges: adj[e.vertices[0]].add(e.vertices[1]); adj[e.vertices[1]].add(e.vertices[0])
# smooth basis + every key in patch toward neighbor mean, 8 iter factor .35, boundary feather by distance to patch edge approx: only interior verts all neighbors in patch get full, edge half
patch=set(idx)
for kb in skin.data.shape_keys.key_blocks:
    for _ in range(8):
        coords=[p.co.copy() for p in kb.data]
        for i in idx:
            if not adj[i]: continue
            mean=sum((coords[j] for j in adj[i]),coords[i].copy()*0)/len(adj[i])
            f=0.35 if all(j in patch for j in adj[i]) else 0.12
            kb.data[i].co=coords[i].lerp(mean,f)
print("GNM identical",before==gnm_hash())
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/peanut-mouthretopo-jan2/peanut_mouthretopo_final.blend")
