import bpy, json, math
from mathutils import Vector
for path in ["/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend",
             "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_oral.blend"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=path)
    print("\n=====", path)
    for o in bpy.data.objects:
        print(f"OBJ {o.name} type={o.type} verts={len(o.data.vertices) if o.type=='MESH' else '-'} loc={tuple(round(v,4) for v in o.location)} scale={tuple(round(v,3) for v in o.scale)} parent={o.parent.name if o.parent else None}")
        if o.type=='MESH':
            bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
            mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
            print(f"   world bbox min={[round(v,4) for v in mn]} max={[round(v,4) for v in mx]} size={[round(mx[i]-mn[i],4) for i in range(3)]}")
            print(f"   shapekeys: {[kb.name for kb in o.data.shape_keys.key_blocks] if o.data.shape_keys else None}")
            print(f"   materials: {[m.name if m else None for m in o.data.materials]}")
            print(f"   modifiers: {[m.name+':'+m.type for m in o.modifiers]}")
    for a in bpy.data.armatures:
        print("ARM", a.name, "bones:", [b.name for b in a.bones])
