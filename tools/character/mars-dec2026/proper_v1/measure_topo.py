"""Measure topology of the largest mesh in a .blend: verts/faces, UV layers,
materials, boundary edges, non-manifold edges, signed volume, world bounds.
Usage: blender -b <blend> --factory-startup --python measure_topo.py -- [label]
"""
import bpy, bmesh, json, sys, mathutils

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
label = argv[0] if argv else "measure"

ob = max([o for o in bpy.data.objects if o.type == "MESH"],
         key=lambda o: len(o.data.vertices))
print(f"[{label}] OBJECT {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
print(f"[{label}] UV layers={[l.name for l in ob.data.uv_layers]} materials={[m.name if m else None for m in ob.data.materials]}", flush=True)
bm = bmesh.new(); bm.from_mesh(ob.data)
bnd = [e for e in bm.edges if e.is_boundary]
nman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume(signed=True)
print(f"[{label}] boundary={len(bnd)} boundary_len_m={sum(e.calc_length() for e in bnd):.3f} nonmanifold={len(nman)} signed_volume={vol:.4f} m3", flush=True)
bm.free()
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
size = mx - mn
print(f"[{label}] BOUNDS min={tuple(round(v,4) for v in mn)} max={tuple(round(v,4) for v in mx)} size={tuple(round(v,4) for v in size)} centre={tuple(round(v,4) for v in ((mn+mx)/2))}", flush=True)
print(f"[{label}] RESULT {json.dumps({'label': label, 'object': ob.name, 'verts': len(ob.data.vertices), 'faces': len(ob.data.polygons), 'uv_layers': [l.name for l in ob.data.uv_layers], 'materials': [m.name if m else None for m in ob.data.materials], 'boundary': len(bnd), 'boundary_len_m': round(sum(e.calc_length() for e in bnd), 3), 'nonmanifold': len(nman), 'signed_volume_m3': round(vol, 4), 'bounds_size': [round(v, 4) for v in size]})}", flush=True)
print(f"[{label}]: DONE", flush=True)
