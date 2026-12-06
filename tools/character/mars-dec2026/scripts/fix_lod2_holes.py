"""Hole-repair test on v1 LOD2 (Blender 5.2, standard tools only).
- Open MARS_LOD2_textured.blend (v1, trimesh-decimated, 12,504 boundary edges)
- Merge by Distance 1mm, Fill Holes (bmesh holes_fill on boundary edges),
  Recalc Normals.
- Report boundary counts before/after in JSON, save as MARS_LOD2_v3.blend
  (original untouched), render front/side/3-4 with Cycles for visual check.
Usage: blender -b derived/MARS_LOD2_textured.blend --factory-startup --python fix_lod2_holes.py
"""
import bpy, bmesh, json, math, mathutils
from pathlib import Path

OUT_BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_v3_holefilled.blend"
OUT_JSON = "/home/hatch/workspace/god-molecule/stream2/derived/artifacts/evidence/lod2_v3_topology.json"
OUT_DIR = Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs_v3")
OUT_DIR.mkdir(parents=True, exist_ok=True)

ob = bpy.data.objects.get("MARS_LOD2") or max([o for o in bpy.data.objects if o.type=="MESH"], key=lambda o: len(o.data.vertices))
print(f"HEAD {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)

def counts(bm):
    b = [e for e in bm.edges if e.is_boundary]
    nm = [e for e in bm.edges if not e.is_manifold]
    return len(b), sum(e.calc_length() for e in b), len(nm)

bm = bmesh.new(); bm.from_mesh(ob.data)
bb, bl, nm = counts(bm)
print(f"BEFORE boundary={bb} len_m={bl:.2f} nonmanifold={nm}", flush=True)
# Merge by distance 1mm
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
bb2, bl2, nm2 = counts(bm)
print(f"AFTER MERGE 1mm boundary={bb2} len_m={bl2:.2f} nonmanifold={nm2} verts={len(bm.verts)} faces={len(bm.faces)}", flush=True)
# Fill holes on remaining boundary edges
bedges = [e for e in bm.edges if e.is_boundary]
print(f"FILLING {len(bedges)} boundary edges", flush=True)
res = bmesh.ops.holes_fill(bm, edges=bedges)
print(f"HOLES_FILL new faces={len(res.get('faces', []))}", flush=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bb3, bl3, nm3 = counts(bm)
print(f"AFTER FILL boundary={bb3} len_m={bl3:.2f} nonmanifold={nm3} verts={len(bm.verts)} faces={len(bm.faces)}", flush=True)
bm.to_mesh(ob.data); bm.free()
ob.data.update()
ob.name = "MARS_LOD2_v3"
report = {"before": {"boundary": bb, "len_m": round(bl,2), "nonmanifold": nm},
          "after_merge": {"boundary": bb2, "len_m": round(bl2,2), "nonmanifold": nm2},
          "after_fill": {"boundary": bb3, "len_m": round(bl3,2), "nonmanifold": nm3, "verts": len(ob.data.vertices), "faces": len(ob.data.polygons)}}
Path(OUT_JSON).write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)

# Render front/side/3-4, same framing as lod2 proofs
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i]=min(mn[i], w[i]); mx[i]=max(mx[i], w[i])
size=mx-mn; centre=(mn+mx)/2
scene=bpy.context.scene
if not scene.world:
    scene.world=bpy.data.worlds.new("ProofWorld")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.05,0.06,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=1.0
def light(name, loc, energy, rx, rz):
    ld=bpy.data.lights.new(name,"SUN"); ld.energy=energy
    lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo)
    lo.location=loc; lo.rotation_euler=(math.radians(rx),0,math.radians(rz)); return lo
light("ProofKey",(2.0,-3.0,3.0),3.0,50,35)
light("ProofFill",(-2.5,-1.0,1.0),1.2,60,-50)
cam_data=bpy.data.cameras.new("ProofCam"); cam_data.lens=85
cam=bpy.data.objects.new("ProofCam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def look_at(o,t):
    d=t-o.location; o.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=720; scene.render.resolution_percentage=100
target=mathutils.Vector((centre.x,centre.y,centre.z))
for name,loc in {
 "lod2_v3_front": (centre.x, centre.y-2.2, centre.z+0.03),
 "lod2_v3_side": (centre.x+2.2, centre.y, centre.z+0.03),
 "lod2_v3_threequarter": (centre.x+1.5, centre.y-1.6, centre.z+0.18),
}.items():
    cam.location=loc; look_at(cam,target)
    scene.render.filepath=str(OUT_DIR/f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}.png", flush=True)
print("FIX_LOD2_HOLES: DONE", flush=True)
