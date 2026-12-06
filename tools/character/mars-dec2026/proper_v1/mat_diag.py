"""Diagnose the saved proper blend's material: node links, image filepaths,
packed state, pixel presence."""
import bpy

ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"OBJ {ob.name} materials={[m.name if m else None for m in ob.data.materials]}", flush=True)
for m in ob.data.materials:
    if m is None or not m.use_nodes:
        continue
    print(f"MATERIAL {m.name}", flush=True)
    for n in m.node_tree.nodes:
        extra = ""
        if n.type == "TEX_IMAGE":
            im = n.image
            extra = (f" image={im.name if im else None} filepath={im.filepath if im else None!r}"
                     f" size={im.size[:] if im else None} has_data={im.has_data if im else None}"
                     f" packed={bool(im.packed_file) if im else None} source={im.source if im else None}")
        print(f"  NODE {n.type} name={n.name}{extra}", flush=True)
    for l in m.node_tree.links:
        print(f"  LINK {l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}", flush=True)
print(f"ALL IMAGES: {[(im.name, im.filepath, im.size[:], im.has_data, bool(im.packed_file)) for im in bpy.data.images]}", flush=True)
print("MAT_DIAG: DONE", flush=True)
