import bpy, os, sys, json
BASE = os.path.expanduser("~/workspace/god-molecule-soreal-quality-dec23/project/assets")
# slug, target ratio, keep only largest mesh?
JOBS = [("fern_02", 0.25, False), ("grass_medium_01", 0.08, False),
        ("rock_moss_set_01", 0.35, True), ("dead_tree_trunk_02", 0.10, False)]
report = {}
for slug, ratio, largest_only in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, slug, f"{slug}_1k.gltf"))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if largest_only and len(meshes) > 1:
        meshes.sort(key=lambda o: len(o.data.polygons), reverse=True)
        for o in meshes[1:]:
            bpy.data.objects.remove(o, do_unlink=True)
        meshes = meshes[:1]
    before = sum(len(o.data.polygons) for o in meshes)
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        mod = o.modifiers.new("dec", 'DECIMATE')
        mod.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=mod.name)
    after = sum(len(o.data.polygons) for o in meshes)
    out = os.path.join(BASE, f"{slug}_dec.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB')
    report[slug] = {"tris_before": before, "tris_after": after, "ratio": ratio,
                    "glb_bytes": os.path.getsize(out)}
    print("DECIMATE", slug, before, "->", after, out)
json.dump(report, open(os.path.expanduser("~/workspace/god-molecule-soreal-quality-dec23/decimate_report.json"), "w"), indent=1)
