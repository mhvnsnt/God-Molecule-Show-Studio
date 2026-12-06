import bpy, json, math
from mathutils import Vector
BLEND="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
out={"objects":{}}
for o in bpy.data.objects:
    info={"type":o.type,"loc":[round(v,4) for v in o.location],"parent":o.parent.name if o.parent else None}
    if o.type=='MESH':
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data)
        info.update({"verts":len(o.data.vertices),"faces":len(o.data.polygons),
          "boundary":sum(1 for e in bm.edges if e.is_boundary),
          "nonmanifold":sum(1 for e in bm.edges if not e.is_manifold),
          "shape_keys":[kb.name for kb in o.data.shape_keys.key_blocks] if o.data.shape_keys else None,
          "materials":[m.name if m else None for m in o.data.materials],
          "modifiers":[m.type+":"+m.name for m in o.modifiers],
          "vgroups":[g.name for g in o.vertex_groups]})
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
        info["bbox_min"]=[round(v,4) for v in mn]; info["bbox_max"]=[round(v,4) for v in mx]
        # mesh centre (mean verts, world)
        vs=[o.matrix_world @ v.co for v in o.data.vertices]
        c=sum(vs, Vector())/len(vs)
        info["mesh_centre_world"]=[round(x,4) for x in c]
        bm.free()
    out["objects"][o.name]=info
    print(o.name, info)
for a in bpy.data.armatures:
    print("ARM", a.name, [b.name for b in a.bones])
    out.setdefault("armatures",{})[a.name]=[b.name for b in a.bones]
json.dump(out, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/inspect_v3.json","w"), indent=2)
print("INSPECT DONE")
