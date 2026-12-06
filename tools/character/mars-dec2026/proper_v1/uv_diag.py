"""Diagnose UV coverage on the proper head: UV bbox + total UV triangle area."""
import bpy

ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"OBJ {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
print(f"UV LAYERS {[l.name for l in ob.data.uv_layers]} active={ob.data.uv_layers.active.name if ob.data.uv_layers.active else None}", flush=True)
uv = ob.data.uv_layers.active.data
mn_u = mn_v = 1e9
mx_u = mx_v = -1e9
area = 0.0
for loop in ob.data.loops:
    u, v = uv[loop.index].uv
    mn_u = min(mn_u, u); mx_u = max(mx_u, u)
    mn_v = min(mn_v, v); mx_v = max(mx_v, v)
for poly in ob.data.polygons:
    idx = poly.loop_indices
    if len(idx) == 3:
        a = uv[idx[0]].uv; b = uv[idx[1]].uv; c = uv[idx[2]].uv
        area += abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])) / 2
    else:
        for i in range(1, len(idx)-1):
            a = uv[idx[0]].uv; b = uv[idx[i]].uv; c = uv[idx[i+1]].uv
            area += abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])) / 2
print(f"UV BBOX U[{mn_u:.4f},{mx_u:.4f}] V[{mn_v:.4f},{mx_v:.4f}] total_uv_area={area:.4f} (1.0 = full 0-1 square)", flush=True)
print("UV_DIAG: DONE", flush=True)
