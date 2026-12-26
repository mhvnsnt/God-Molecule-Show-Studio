import bpy, sys
for o in bpy.data.objects:
    info=[o.name,o.type]
    if o.type=='MESH':
        info.append(f"v={len(o.data.vertices)} p={len(o.data.polygons)}")
        if o.data.shape_keys: info.append("keys="+",".join(k.name+":"+str(round(k.value,3)) for k in o.data.shape_keys.key_blocks))
        info.append("vg="+",".join(g.name for g in o.vertex_groups[:20]))
        info.append("mats="+",".join((m.name if m else 'None') for m in o.data.materials))
        info.append("mods="+",".join(m.name+":"+m.type for m in o.modifiers))
    if o.type=='ARMATURE':
        info.append("bones="+",".join(b.name for b in o.data.bones))
        info.append("props="+str({k:o[k] for k in o.keys() if k!='_RNA_UI'}))
    print("OBJ", " | ".join(info), flush=True)
print("scene", bpy.context.scene.render.engine, bpy.context.scene.frame_start, bpy.context.scene.frame_end)
