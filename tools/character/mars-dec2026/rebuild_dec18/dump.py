import bpy, sys
p=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=p)
print("FILE",p)
for o in bpy.data.objects:
    extra=""
    if o.type=='MESH':
        me=o.data; extra=f"v={len(me.vertices)} keys={[k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None} mods={[m.type for m in o.modifiers]} mats={[m.name for m in me.materials if m]}"
    if o.type=='ARMATURE':
        extra=f"bones={[b.name for b in o.data.bones]} props={list(o.keys())}"
    print(o.type,o.name,"parent=",o.parent.name if o.parent else None, o.parent_bone, "hide_r=",o.hide_render, extra)
print("collections",[c.name for c in bpy.data.collections])
print("actions",[a.name for a in bpy.data.actions])
