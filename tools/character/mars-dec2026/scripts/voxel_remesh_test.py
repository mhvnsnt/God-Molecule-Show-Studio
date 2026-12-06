"""Voxel remesh test on v1 LOD2 (Blender 5.2, standard scan-cleanup tool).
Voxel remesh makes a watertight manifold mesh — the standard fix for a torn
scan. UVs/texture are lost by remesh (re-bake / re-project is a later step);
this test is geometry-only: does the black-crack render go away?
- Open MARS_LOD2_textured.blend, Remesh VOXEL voxel_size 0.003, apply,
  report boundary counts, save MARS_LOD2_v4_voxel.blend, render solid-blue front.
"""
import bpy, bmesh, json, math, mathutils
from pathlib import Path
OUT_BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_v4_voxel.blend"
OUT_JSON = "/home/hatch/workspace/god-molecule/stream2/derived/artifacts/evidence/lod2_v4_topology.json"
OUT_DIR = Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs_v4")
OUT_DIR.mkdir(parents=True, exist_ok=True)
ob = bpy.data.objects.get("MARS_LOD2") or max([o for o in bpy.data.objects if o.type=="MESH"], key=lambda o: len(o.data.vertices))
print(f"HEAD {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
mod = ob.modifiers.new("VOXEL_REMESH", "REMESH")
mod.mode = "VOXEL"
mod.voxel_size = 0.003
mod.adaptivity = 0.0
mod.use_remove_disconnected = False
print("VOXEL REMESH applying voxel_size=0.003", flush=True)
bpy.ops.object.modifier_apply(modifier=mod.name)
print(f"REMESHED verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
bm = bmesh.new(); bm.from_mesh(ob.data)
b = [e for e in bm.edges if e.is_boundary]
nm = [e for e in bm.edges if not e.is_manifold]
print(f"AFTER REMESH boundary={len(b)} len_m={sum(e.calc_length() for e in b):.2f} nonmanifold={len(nm)}", flush=True)
bm.free()
ob.name = "MARS_LOD2_v4"
report = {"verts": len(ob.data.vertices), "faces": len(ob.data.polygons), "boundary": len(b), "boundary_len_m": round(sum(e.calc_length() for e in b),2), "nonmanifold": len(nm)}
Path(OUT_JSON).write_text(json.dumps(report, indent=2))
print(json.dumps(report), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)
# solid-blue front render (geometry check, no texture)
for p in ob.data.polygons:
    p.use_smooth = True
mat = bpy.data.materials.new("DIAG_SOLID_BLUE")
mat.use_nodes=True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value=(0.08,0.25,0.85,1.0)
bsdf.inputs["Roughness"].default_value=0.6
ob.data.materials.clear(); ob.data.materials.append(mat)
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i]=min(mn[i], w[i]); mx[i]=max(mx[i], w[i])
size=mx-mn; centre=(mn+mx)/2
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("ProofWorld"); scene.world.use_nodes=True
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
cam.location=(centre.x, centre.y-2.2, centre.z+0.03); look_at(cam,target)
scene.render.filepath=str(OUT_DIR/"lod2_v4_solidblue_front.png")
bpy.ops.render.render(write_still=True)
print("RENDERED lod2_v4_solidblue_front.png", flush=True)
print("VOXEL_REMESH_TEST: DONE", flush=True)
