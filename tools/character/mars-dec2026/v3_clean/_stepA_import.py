"""Step A: import full-res Mars source GLB, print stats, check winding, save blend."""
import bpy, bmesh, json, math
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/v3_clean")
OUT.mkdir(parents=True, exist_ok=True)

print("IMPORTING", SRC, flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print(f"MESH OBJECTS: {[(o.name, len(o.data.vertices), len(o.data.polygons)) for o in meshes]}", flush=True)
for o in meshes:
    print(f"OBJ {o.name} scale={tuple(round(s,4) for s in o.scale)} loc={tuple(round(v,4) for v in o.location)}", flush=True)
ob = max(meshes, key=lambda o: len(o.data.vertices))
ob.name = "MARS_SOURCE"
print(f"MAIN {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
# world bounds
import mathutils
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
print(f"BOUNDS min={tuple(round(v,4) for v in mn)} max={tuple(round(v,4) for v in mx)} size={tuple(round(v,4) for v in (mx-mn))} centre={tuple(round(v,4) for v in ((mn+mx)/2))}", flush=True)
# winding check: signed volume (positive = outward for closed mesh)
bm = bmesh.new(); bm.from_mesh(ob.data)
vol = bm.calc_volume(signed=True)
bnd = [e for e in bm.edges if e.is_boundary]
nman = [e for e in bm.edges if not e.is_manifold]
print(f"SOURCE signed_volume={vol:.4f} m^3 boundary_edges={len(bnd)} nonmanifold={len(nman)}", flush=True)
print(f"SOURCE has_uv={bool(ob.data.uv_layers)} uv_layers={[l.name for l in ob.data.uv_layers]} materials={[m.name if m else None for m in ob.data.materials]}", flush=True)
bm.free()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "_work_source_import.blend"))
print("SAVED _work_source_import.blend", flush=True)
print("STEP_A: DONE", flush=True)
