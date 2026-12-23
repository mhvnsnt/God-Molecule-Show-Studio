# Bake-decimate fresh CC0 scanned props (So Real island-tree lesson:
# modifier re-eval per frame OOMs; bake evaluated mesh to GLB).
import bpy, sys, os, json
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"project","assets")
TARGETS={"fern_02":0.25,"grass_medium_01":0.08,"rock_moss_set_01":0.35,"dead_tree_trunk_02":0.10}
report={}
for slug,ratio in TARGETS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,slug,f"{slug}_1k.gltf"))
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    before=sum(len(o.data.polygons) for o in meshes)
    # rock set: keep largest rock only (set of many = scatter one shape)
    if slug=="rock_moss_set_01" and len(meshes)>1:
        meshes.sort(key=lambda o: len(o.data.polygons),reverse=True)
        for o in meshes[1:]: bpy.data.objects.remove(o,do_unlink=True)
        meshes=meshes[:1]
    for o in meshes:
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new("dec","DECIMATE"); mod.ratio=ratio
        bpy.ops.object.modifier_apply(modifier=mod.name)
    after=sum(len(o.data.polygons) for o in meshes)
    dims=[round(v,3) for o in meshes for v in o.dimensions]
    out=os.path.join(BASE,f"{slug}_dec.glb")
    bpy.ops.export_scene.gltf(filepath=out,export_format="GLB")
    report[slug]={"tris_before":before,"tris_after":after,"ratio":ratio,"dims":dims,"bytes":os.path.getsize(out)}
    print(slug,before,"->",after,dims)
json.dump(report,open(os.path.join(os.path.dirname(BASE),"..","decimate_report.json"),"w"),indent=1)
