import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    extra=""
    if o.type=='MESH': extra=f"verts={len(o.data.vertices)} polys={len(o.data.polygons)} mods={[(m.type,getattr(m,'levels','')) for m in o.modifiers]} shapekeys={len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0}"
    print("OBJ",o.name,o.type,extra,flush=True)
print("IMAGES",[(i.name,i.size[:]) for i in bpy.data.images])
