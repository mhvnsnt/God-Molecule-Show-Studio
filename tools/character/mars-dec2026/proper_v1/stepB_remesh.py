"""proper_v1 Step B: fresh import of the full clean source, measure it,
Blender voxel remesh (Remesh modifier, VOXEL mode), recalc normals outside,
smooth shading, measure topology. Blender standard tools only.
Usage: blender -b --factory-startup --python stepB_remesh.py -- <voxel> <out_blend> <json_out>
"""
import bpy, bmesh, json, sys, mathutils
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VOXEL = float(argv[0]) if len(argv) > 0 else 0.0055
OUT_BLEND = argv[1] if len(argv) > 1 else "/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/_work_remeshed.blend"
JSON_OUT = argv[2] if len(argv) > 2 else "/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/stepB_remesh.json"

bpy.ops.wm.read_factory_settings(use_empty=True)
print(f"IMPORTING {SRC}", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
ob.name = "MARS_SOURCE"
print(f"SOURCE {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} uv={[l.name for l in ob.data.uv_layers]} mats={[m.name if m else None for m in ob.data.materials]}", flush=True)

def measure(tag):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bnd = [e for e in bm.edges if e.is_boundary]
    nman = [e for e in bm.edges if not e.is_manifold]
    vol = bm.calc_volume(signed=True)
    mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
    for v in ob.data.vertices:
        w = ob.matrix_world @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    size = mx - mn
    print(f"[{tag}] verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} boundary={len(bnd)} boundary_len_m={sum(e.calc_length() for e in bnd):.3f} nonmanifold={len(nman)} signed_volume={vol:.4f} bounds_size={tuple(round(v,4) for v in size)}", flush=True)
    bm.free()
    return {"verts": len(ob.data.vertices), "faces": len(ob.data.polygons),
            "boundary": len(bnd), "nonmanifold": len(nman),
            "signed_volume_m3": round(vol, 4),
            "bounds_size": [round(v, 4) for v in size]}

results = {"source_before_remesh": measure("SOURCE_BEFORE_REMESH")}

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

bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
for p in ob.data.polygons:
    p.use_smooth = True
print("NORMALS RECALC OUTSIDE + SMOOTH SHADING DONE", flush=True)

results["after_voxel_remesh"] = measure("AFTER_VOXEL_REMESH")
results["voxel_size"] = VOXEL
ob.name = "MARS_LOD2_proper"
Path(JSON_OUT).write_text(json.dumps(results, indent=2))
print("STEPB RESULTS " + json.dumps(results, indent=2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)
print("STEP_B: DONE", flush=True)
