"""Step B: voxel remesh the full-res source, fix normals, measure topology.
Usage: blender -b derived/v3_clean/_work_source_import.blend --factory-startup --python <this> -- <voxel_size> <out_blend>
"""
import bpy, bmesh, json, sys, math
from pathlib import Path

argv = sys.argv[sys.argv.index("--") + 1:]
VOXEL = float(argv[0]) if len(argv) > 0 else 0.002
OUT_BLEND = argv[1] if len(argv) > 1 else "/home/hatch/workspace/god-molecule/stream2/derived/v3_clean/_work_remeshed.blend"

# drop the factory Cube if present
for o in list(bpy.data.objects):
    if o.name == "Cube":
        bpy.data.objects.remove(o, do_unlink=True)

ob = bpy.data.objects.get("MARS_SOURCE")
assert ob is not None, "MARS_SOURCE missing"
print(f"BEFORE verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
mod = ob.modifiers.new("VOXEL_REMESH", "REMESH")
mod.mode = "VOXEL"
mod.voxel_size = VOXEL
mod.adaptivity = 0.0
mod.use_remove_disconnected = False
print(f"APPLYING VOXEL REMESH voxel_size={VOXEL}", flush=True)
bpy.ops.object.modifier_apply(modifier=mod.name)
print(f"REMESHED verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)

# fix normals: recalculate outside, then smooth shading
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
for p in ob.data.polygons:
    p.use_smooth = True
print("NORMALS RECALC OUTSIDE + SMOOTH SHADING DONE", flush=True)

# topology measurement
bm = bmesh.new(); bm.from_mesh(ob.data)
bnd = [e for e in bm.edges if e.is_boundary]
nman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume(signed=True)
# where are boundary edges? bucket by region
import collections
locs = collections.Counter()
for e in bnd:
    c = (e.verts[0].co + e.verts[1].co) / 2
    w = ob.matrix_world @ c
    if w.z < 0.02:
        locs["neck_cut_z~0"] += 1
    elif w.z < 0.1:
        locs["low_z<0.1"] += 1
    else:
        locs["elsewhere"] += 1
print(f"TOPO verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} boundary={len(bnd)} boundary_len_m={sum(e.calc_length() for e in bnd):.3f} nonmanifold={len(nman)} signed_volume={vol:.4f}", flush=True)
print(f"BOUNDARY LOCATIONS {dict(locs)}", flush=True)
bm.free()

ob.name = "MARS_LOD2_v3clean"
report = {
    "voxel_size": VOXEL,
    "verts": len(ob.data.vertices),
    "faces": len(ob.data.polygons),
    "boundary": len(bnd),
    "boundary_len_m": round(sum(e.calc_length() for e in bnd), 3),
    "nonmanifold": len(nman),
    "signed_volume_m3": round(vol, 4),
    "boundary_locations": dict(locs),
}
Path("/home/hatch/workspace/god-molecule/stream2/derived/v3_clean/_stepB.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)
print("STEP_B: DONE", flush=True)
