"""Re-derive MARS LOD2 properly in Blender 5.2 LTS.
Method: import source Tripo GLB, unload texture images to save RAM,
Decimate COLLAPSE ratio 0.0515 (~100k faces), preserving UVs/materials.
No trimesh / fast-simplification. No UV re-transfer.
Writes MARS_LOD2_v2.blend + .glb, prints verts/faces/UV status.
Usage: blender -b --factory-startup --python rederive_lod2_blender.py -- --source <glb> --out-blend <blend> --out-glb <glb>
"""
import argparse, sys, json
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--source", required=True)
ap.add_argument("--out-blend", required=True)
ap.add_argument("--out-glb", default="")
ap.add_argument("--ratio", type=float, default=0.0515)
a = ap.parse_args(argv)

print(f"REDERIVE source={a.source} ratio={a.ratio}", flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.source)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
print(f"IMPORTED meshes={len(meshes)}", flush=True)
for o in meshes:
    print(f"  {o.name} verts={len(o.data.vertices)} faces={len(o.data.polygons)} uv_layers={[u.name for u in o.data.uv_layers]} mats={[m.name if m else None for m in o.data.materials]}", flush=True)
# Unload images to save RAM - UVs stay on the mesh
for im in list(bpy.data.images):
    if im.users == 0 or im.name.startswith("Image"):
        try:
            bpy.data.images.remove(im)
            print(f"  unloaded image {im.name}", flush=True)
        except Exception as e:
            print(f"  image unload skip {im.name}: {e}", flush=True)
# Decimate the largest mesh (the head)
ob = max(meshes, key=lambda o: len(o.data.vertices))
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
mod = ob.modifiers.new("LOD2_DECIMATE", "DECIMATE")
mod.decimate_type = "COLLAPSE"
mod.ratio = a.ratio
mod.use_collapse_triangulate = False
mod.use_symmetry = False
print(f"DECIMATE applying ratio={a.ratio} on {ob.name} verts={len(ob.data.vertices)}", flush=True)
bpy.ops.object.modifier_apply(modifier=mod.name)
print(f"DECIMATED verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} uv_layers={[u.name for u in ob.data.uv_layers]}", flush=True)
ob.name = "MARS_LOD2_v2"
bpy.ops.wm.save_as_mainfile(filepath=a.out_blend)
print(f"SAVED {a.out_blend}", flush=True)
if a.out_glb:
    bpy.ops.export_scene.gltf(filepath=a.out_glb, export_format="GLB", export_yup=True)
    print(f"EXPORTED {a.out_glb}", flush=True)
print("REDERIVE: DONE", flush=True)
