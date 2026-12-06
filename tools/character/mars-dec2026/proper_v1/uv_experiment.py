"""Experiment: Smart UV Project variants on the remeshed head, measure UV area.
Usage: blender -b _work_remeshed.blend --factory-startup --python uv_experiment.py -- <scale_to_bounds 0|1>
"""
import bpy, sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STB = bool(int(argv[0])) if argv else True

ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"OBJ {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)} uv_before={[l.name for l in ob.data.uv_layers]}", flush=True)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.152, island_margin=0.02, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=STB)
bpy.ops.object.mode_set(mode="OBJECT")

uv = ob.data.uv_layers.active.data
mn_u = mn_v = 1e9; mx_u = mx_v = -1e9; area = 0.0
for loop in ob.data.loops:
    u, v = uv[loop.index].uv
    mn_u = min(mn_u, u); mx_u = max(mx_u, u); mn_v = min(mn_v, v); mx_v = max(mx_v, v)
for poly in ob.data.polygons:
    idx = poly.loop_indices
    for i in range(1, len(idx)-1):
        a = uv[idx[0]].uv; b = uv[idx[i]].uv; c = uv[idx[i+1]].uv
        area += abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])) / 2
print(f"UV_EXPERIMENT scale_to_bounds={STB} BBOX U[{mn_u:.4f},{mx_u:.4f}] V[{mn_v:.4f},{mx_v:.4f}] total_uv_area={area:.4f}", flush=True)
print("UV_EXPERIMENT: DONE", flush=True)
