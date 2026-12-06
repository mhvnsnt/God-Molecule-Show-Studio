"""Render LOD2 proof PNGs from the textured GLB (own code, Blender 5.2).

1. Import MARS_LOD2_uv.glb (UVs + 3 embedded textures; importer builds the
   Principled material automatically).
2. EEVEE perspective renders: front, side, three-quarter (960x720).
3. Workbench ORTHO front render 1024x1024, film transparent, for the
   MediaPipe measurement stages (measure_face.py method: ortho, because a
   pixel must map to a world column). Writes ortho_camera.json with the
   exact framing (bounds, centre, orthoScale, camera location, faceDir).
4. Saves the .blend.

Run: blender -b --factory-startup --python render_lod2_proofs.py -- \
  --lod2-glb <MARS_LOD2_uv.glb> --blend-out <out.blend> --proof-dir <dir>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import mathutils


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--lod2-glb", required=True)
    ap.add_argument("--blend-out", required=True)
    ap.add_argument("--proof-dir", required=True)
    return ap.parse_args(argv)


def main():
    a = parse_args()
    proof_dir = Path(a.proof_dir)
    proof_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    bpy.ops.import_scene.gltf(filepath=a.lod2_glb)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    head = max(meshes, key=lambda o: len(o.data.vertices))
    head.name = "MARS_LOD2"
    print(f"LOD2 verts={len(head.data.vertices)} faces={len(head.data.polygons)} "
          f"uv_layers={len(head.data.uv_layers)} materials={[m.name for m in head.data.materials]}")
    for m in head.data.materials:
        if m and m.use_nodes:
            print(f"MATERIAL {m.name}: {[n.bl_idname for n in m.node_tree.nodes]}")

    # Bounds / centre in world space (glTF import: face looks along -Y).
    mn = mathutils.Vector((1e9,) * 3)
    mx = mathutils.Vector((-1e9,) * 3)
    for v in head.data.vertices:
        w = head.matrix_world @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i])
            mx[i] = max(mx[i], w[i])
    size = mx - mn
    centre = (mn + mx) / 2
    print(f"BOUNDS min={tuple(round(x, 4) for x in mn)} max={tuple(round(x, 4) for x in mx)} "
          f"centre={tuple(round(x, 4) for x in centre)}")

    scene = bpy.context.scene
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("ProofWorld")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    def light(name, loc, energy, rx, rz):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (math.radians(rx), 0, math.radians(rz))
        return lo

    light("ProofKey", (2.0, -3.0, 3.0), 3.0, 50, 35)
    light("ProofFill", (-2.5, -1.0, 1.0), 1.2, 60, -50)

    cam_data = bpy.data.cameras.new("ProofCam")
    cam_data.lens = 85
    cam = bpy.data.objects.new("ProofCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = mathutils.Vector((centre.x, centre.y, centre.z))

    def look_at(obj, tgt):
        d = tgt - obj.location
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    # --- CYCLES (CPU) renders: EEVEE/Workbench need libEGL, which this
    # headless VM lacks (apt lock is held by another process; Cycles CPU
    # needs no GL). ---
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    views = {
        "lod2_front_textured": (centre.x, centre.y - 2.2, centre.z + 0.03),
        "lod2_side_textured": (centre.x + 2.2, centre.y, centre.z + 0.03),
        "lod2_threequarter_textured": (centre.x + 1.5, centre.y - 1.6, centre.z + 0.18),
    }
    for name, loc in views.items():
        cam.location = loc
        look_at(cam, target)
        scene.render.filepath = str(proof_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png")

    # --- ORTHO front render for measurement (Cycles CPU; same framing) --------
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    ortho_scale = max(size.x, size.z) * 1.05
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    dist = size.y * 3 + 2
    cam.location = (centre.x, centre.y - dist, centre.z)
    cam.rotation_euler = (math.radians(90), 0, 0)
    scene.render.filepath = str(proof_dir / "lod2_front_ortho.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED lod2_front_ortho.png")
    ortho = {
        "lod": "LOD2",
        "res": 1024,
        "orthoScale": ortho_scale,
        "camera": {"location": [round(float(x), 6) for x in cam.location],
                   "faceDir": [0, -1, 0]},
        "bounds": {"min": [round(float(x), 6) for x in mn],
                   "max": [round(float(x), 6) for x in mx],
                   "size": [round(float(x), 6) for x in size],
                   "centre": [round(float(x), 6) for x in centre]},
    }
    (proof_dir / "ortho_camera.json").write_text(json.dumps(ortho, indent=2) + "\n")
    print(json.dumps(ortho, indent=2))

    bpy.ops.wm.save_as_mainfile(filepath=a.blend_out)
    print("RENDER_LOD2_PROOFS: DONE")


if __name__ == "__main__":
    main()
