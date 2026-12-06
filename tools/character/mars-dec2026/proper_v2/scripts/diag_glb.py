"""DIAG — verify the exported GLB round-trips: import it into an empty
scene and report the objects, armature bones, vertex groups on the head,
shape keys, and that the skinning (Armature modifier) survived.
"""
import bpy

GLB = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
print("objects:", [(o.name, o.type) for o in bpy.data.objects])
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        print("armature:", o.name, "bones:", [b.name for b in o.data.bones])
    if o.type == 'MESH':
        print(f"mesh {o.name}: {len(o.data.vertices)} verts, {len(o.data.polygons)} faces, "
              f"groups {[g.name for g in o.vertex_groups]}, "
              f"shape keys {[kb.name for kb in o.data.shape_keys.key_blocks] if o.data.shape_keys else None}, "
              f"modifiers {[m.type for m in o.modifiers]}, "
              f"materials {[m.name if m else None for m in o.data.materials]}")
