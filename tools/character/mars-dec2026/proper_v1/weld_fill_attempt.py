"""Attempt repair of the plain-Decimate head with standard Blender tools only:
merge vertices by distance, then fill holes. Measure topology after each step.
Usage: blender -b decimate_only.blend --factory-startup --python weld_fill_attempt.py -- <out_blend>
"""
import bpy, bmesh, json, sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/weld_fill_attempt.blend"

ob = max([o for o in bpy.data.objects if o.type == "MESH"],
         key=lambda o: len(o.data.vertices))
print(f"WELDFILL OBJECT {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)

def measure(tag):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bnd = [e for e in bm.edges if e.is_boundary]
    nman = [e for e in bm.edges if not e.is_manifold]
    vol = bm.calc_volume(signed=True)
    print(f"WELDFILL [{tag}] verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} boundary={len(bnd)} nonmanifold={len(nman)} signed_volume={vol:.4f}", flush=True)
    bm.free()
    return {"verts": len(ob.data.vertices), "faces": len(ob.data.polygons),
            "boundary": len(bnd), "nonmanifold": len(nman), "signed_volume_m3": round(vol, 4)}

results = {"before": measure("before")}
bpy.context.view_layer.objects.active = ob
ob.select_set(True)

# Step 1: merge by distance (weld), 1 mm threshold
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=0.001)
bpy.ops.object.mode_set(mode="OBJECT")
results["after_merge_1mm"] = measure("after_merge_by_distance_1mm")

# Step 2: fill holes (all boundary loops, any size)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.fill_holes(sides=0)
bpy.ops.object.mode_set(mode="OBJECT")
results["after_fill_holes"] = measure("after_fill_holes")

# Step 3: second merge pass in case fill created coincident verts
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=0.001)
bpy.ops.object.mode_set(mode="OBJECT")
results["after_merge2"] = measure("after_merge2")

print("WELDFILL RESULTS " + json.dumps(results, indent=2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print(f"SAVED {OUT}", flush=True)
print("WELDFILL: DONE", flush=True)
