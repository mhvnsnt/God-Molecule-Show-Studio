"""Analyse MARS LOD2 topology in Blender (bmesh, low memory).
Usage: blender -b <blend> --factory-startup --python analyze_lod2_topology.py -- --json <out.json>
Prints boundary / non-manifold / duplicate-vert counts, and per-region
boundary counts (face / dreads / rest) so we can see where the tears are.
"""
import argparse, json, sys
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--json", default="/tmp/lod2_topology.json")
ap.add_argument("--object", default="MARS_LOD2")
a = ap.parse_args(argv)

ob = bpy.data.objects.get(a.object)
if ob is None:
    # fall back to largest mesh
    ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"OBJECT {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}")

bm = bmesh.new()
bm.from_mesh(ob.data)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

boundary = [e for e in bm.edges if e.is_boundary]
nonman = [e for e in bm.edges if not e.is_manifold]
wire = [e for e in bm.edges if e.is_wire]
# duplicate verts within 0.5mm / 1mm / 2mm - use bmesh weld check via dict on rounded coords
import collections
def dup_count(tol_mm):
    tol = tol_mm / 1000.0
    seen = {}
    dups = 0
    for v in bm.verts:
        k = (round(v.co.x / tol), round(v.co.y / tol), round(v.co.z / tol))
        if k in seen:
            dups += 1
        else:
            seen[k] = v.index
    return dups

# boundary edge length total, and where they are: face front (y < -0.15, z 0.1..0.6, |x|<0.25) vs dreads vs rest
def region(e):
    c = (e.verts[0].co + e.verts[1].co) * 0.5
    # Mars face front: y is depth, outward -Y; face region z 0.15..0.65, |x|<0.3, y<-0.15
    if c.y < -0.15 and -0.3 < c.x < 0.3 and 0.1 < c.z < 0.7:
        return "face_front"
    if c.z > 0.6:
        return "top_dreads"
    return "rest"

regions = collections.Counter(region(e) for e in boundary)
blen = sum(e.calc_length() for e in boundary)
print(f"BOUNDARY edges={len(boundary)} total_len_m={blen:.4f} regions={dict(regions)}")
print(f"NONMANIFOLD edges={len(nonman)} WIRE edges={len(wire)}")
print(f"LOOSE verts={[v.index for v in bm.verts if not v.link_faces][:10]} count={sum(1 for v in bm.verts if not v.link_faces)}")
for tol in (0.5, 1.0, 2.0):
    print(f"DUP verts within {tol}mm (rounded-grid estimate)={dup_count(tol)}")
# longest boundary edges - the visible tears
bl_sorted = sorted(boundary, key=lambda e: e.calc_length(), reverse=True)[:20]
print("LONGEST boundary edges (m, midpoint):")
for e in bl_sorted:
    c = (e.verts[0].co + e.verts[1].co) * 0.5
    print(f"  len={e.calc_length():.5f} mid=({c.x:.3f},{c.y:.3f},{c.z:.3f}) region={region(e)}")
# face count by region for scale
out = {
    "object": ob.name,
    "verts": len(bm.verts),
    "faces": len(bm.faces),
    "edges": len(bm.edges),
    "boundary_edges": len(boundary),
    "boundary_len_m": round(blen, 4),
    "boundary_regions": dict(regions),
    "nonmanifold_edges": len(nonman),
    "wire_edges": len(wire),
    "loose_verts": sum(1 for v in bm.verts if not v.link_faces),
    "dup_0.5mm": dup_count(0.5),
    "dup_1mm": dup_count(1.0),
    "dup_2mm": dup_count(2.0),
    "longest_boundary": [{"len": round(e.calc_length(), 5), "mid": [round(x,3) for x in ((e.verts[0].co+e.verts[1].co)*0.5)], "region": region(e)} for e in bl_sorted],
}
with open(a.json, "w") as f:
    json.dump(out, f, indent=2)
print(f"WROTE {a.json}")
bm.free()
