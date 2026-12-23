import bpy
for o in bpy.data.objects:
    print("OBJ",o.name,o.type,"verts",len(o.data.vertices) if o.type=='MESH' else '-',"mats",[m.name if m else None for m in o.data.materials] if o.type=='MESH' else '',"parent",o.parent.name if o.parent else None,"dim",tuple(round(v,3) for v in o.dimensions),flush=True)
    if o.type=='MESH' and o.data.shape_keys:
        print("  KEYS",[k.name for k in o.data.shape_keys.key_blocks],flush=True)
    if o.type=='ARMATURE':
        for b in o.data.bones: print("   bone",b.name,"head",tuple(round(v,3) for v in b.head_local),"tail",tuple(round(v,3) for v in b.tail_local),"parent",b.parent.name if b.parent else None,flush=True)
    if o.keys(): print("  PROPS",[(k,round(o[k],3) if isinstance(o[k],float) else str(o[k])[:40]) for k in o.keys()],flush=True)
