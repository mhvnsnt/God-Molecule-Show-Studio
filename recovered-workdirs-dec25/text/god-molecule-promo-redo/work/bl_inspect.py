import bpy, json
for o in bpy.data.objects:
    info=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,parent_type=o.parent_type,parent_bone=o.parent_bone,
      mods=[(m.type,getattr(m,'object',None).name if getattr(m,'object',None) else None) for m in o.modifiers] if hasattr(o,'modifiers') else [],
      mw=[list(r) for r in o.matrix_world])
    if o.type=='MESH':
        info.update(verts=len(o.data.vertices),polys=len(o.data.polygons),
          keys=[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [],
          vgroups=[g.name for g in o.vertex_groups])
    if o.type=='ARMATURE':
        info['bones']=[(b.name,b.parent.name if b.parent else None) for b in o.data.bones]
        info['props']={k:o[k] for k in o.keys() if isinstance(o[k],(int,float))}
    print("OBJ",json.dumps(info))
