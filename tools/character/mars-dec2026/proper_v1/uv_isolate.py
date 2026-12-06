"""Isolate the UV collapse: import source first (like stepD2), then Smart UV
Project the target, measure area. Variant A: source left selected (stepD2
behaviour). Variant B: deselect all, select target only.
Usage: blender -b _work_remeshed.blend --factory-startup --python uv_isolate.py -- <A|B>
"""
import bpy, sys

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VARIANT = argv[0] if argv else "A"

def uv_area(ob):
    uv = ob.data.uv_layers.active.data
    area = 0.0
    for poly in ob.data.polygons:
        idx = poly.loop_indices
        for i in range(1, len(idx)-1):
            a = uv[idx[0]].uv; b = uv[idx[i]].uv; c = uv[idx[i+1]].uv
            area += abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])) / 2
    return area

target = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"VARIANT {VARIANT}: importing source first", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
source = max([o for o in bpy.data.objects if o.type == "MESH" and o is not target],
             key=lambda o: len(o.data.vertices))
print(f"VARIANT {VARIANT}: active_before={bpy.context.view_layer.objects.active.name} selected={[o.name for o in bpy.context.selected_objects]}", flush=True)

if VARIANT == "B":
    bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = target
target.select_set(True)
print(f"VARIANT {VARIANT}: active={bpy.context.view_layer.objects.active.name} selected={[o.name for o in bpy.context.selected_objects]}", flush=True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.152, island_margin=0.02, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"VARIANT {VARIANT}: UV LAYERS {[l.name for l in target.data.uv_layers]} uv_area={uv_area(target):.4f}", flush=True)
print("UV_ISOLATE: DONE", flush=True)
