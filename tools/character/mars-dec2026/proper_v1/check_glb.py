import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"GLB_CHECK {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} uv={[l.name for l in ob.data.uv_layers]} mats={[m.name if m else None for m in ob.data.materials]}", flush=True)
for m in ob.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                print(f"GLB_CHECK tex node {n.name} image={n.image.name if n.image else None} size={n.image.size[:] if n.image else None}", flush=True)
print("GLB_CHECK: DONE", flush=True)
