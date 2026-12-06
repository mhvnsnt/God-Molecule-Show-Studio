"""LOD2 UV restore + texture link + proof renders (own code, Blender 5.2).

1. Import full-res Tripo source GLB (UV donor only; never edited, hidden at render).
2. Import untextured MARS_LOD2.glb.
3. Data Transfer modifier: copy UVs from source -> LOD2 (nearest-face interpolated).
4. Build Principled PBR material from the 3 extracted source textures:
   basecolor (sRGB) -> Base Color; normal (Non-Color) -> Normal Map -> Normal;
   rm (Non-Color, glTF ORM packing R=occlusion/G=roughness/B=metallic)
   -> Separate RGB: G -> Roughness, B -> Metallic.
5. Export textured MARS_LOD2 GLB, save .blend, render front + side proof PNGs (EEVEE).

Run: blender -b --factory-startup --python lod2_texture_link.py -- \
  --source-glb <tripo.glb> --lod2-glb <MARS_LOD2.glb> --tex-dir <dir> \
  --out-glb <out.glb> --blend-out <out.blend> --proof-dir <dir>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-glb", required=True)
    ap.add_argument("--lod2-glb", required=True)
    ap.add_argument("--tex-dir", required=True)
    ap.add_argument("--out-glb", required=True)
    ap.add_argument("--blend-out", required=True)
    ap.add_argument("--proof-dir", required=True)
    return ap.parse_args(argv)


def import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    return meshes


def build_material(tex_dir):
    m = bpy.data.materials.new("MARS_LOD2")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]

    def tex_node(name, path, non_color):
        img = bpy.data.images.load(str(path))
        if non_color:
            img.colorspace_settings.name = "Non-Color"
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        node.label = name
        return node

    base = tex_node("BaseColor", tex_dir / "neon_blue_head_3d_model_basecolor.jpg", False)
    nt.links.new(base.outputs["Color"], bsdf.inputs["Base Color"])

    nrm = tex_node("Normal", tex_dir / "neon_blue_head_3d_model_normal.jpg", True)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    rm = tex_node("RM", tex_dir / "neon_blue_head_3d_model_rm.jpg", True)
    sep = nt.nodes.new("ShaderNodeSeparateRGB")
    nt.links.new(rm.outputs["Color"], sep.inputs["Image"])
    nt.links.new(sep.outputs["G"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["B"], bsdf.inputs["Metallic"])
    # Lay nodes out left-to-right for readability in the file.
    base.location = (-900, 300)
    nrm.location = (-900, -100)
    nmap.location = (-600, -100)
    rm.location = (-900, -500)
    sep.location = (-600, -500)
    bsdf.location = (-200, 0)
    out.location = (100, 0)
    return m


def main():
    a = parse_args()
    tex_dir = Path(a.tex_dir)
    proof_dir = Path(a.proof_dir)
    proof_dir.mkdir(parents=True, exist_ok=True)

    # Clean default scene.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    src_meshes = import_gltf(a.source_glb)
    lod_meshes = import_gltf(a.lod2_glb)
    src = max(src_meshes, key=lambda o: len(o.data.vertices))
    lod = max(lod_meshes, key=lambda o: len(o.data.vertices))
    print(f"SOURCE verts={len(src.data.vertices)} faces={len(src.data.polygons)} "
          f"uv_layers={len(src.data.uv_layers)}")
    print(f"LOD2   verts={len(lod.data.vertices)} faces={len(lod.data.polygons)} "
          f"uv_layers={len(lod.data.uv_layers)}")
    lod.name = "MARS_LOD2"
    src.name = "MARS_SOURCE_DONOR"

    # --- UV transfer -------------------------------------------------------
    bpy.context.view_layer.objects.active = lod
    mod = lod.modifiers.new("LOD2_UV_TRANSFER", "DATA_TRANSFER")
    mod.object = src
    mod.use_loop_data = True
    mod.data_types_loops = {"UV"}
    mod.loop_mapping = "POLYINTERP_NEAREST"  # nearest-face interpolated UVs (5.2 enum)
    mod.mix_mode = "REPLACE"
    mod.mix_factor = 1.0
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print(f"LOD2 uv_layers after transfer={len(lod.data.uv_layers)} "
          f"names={[u.name for u in lod.data.uv_layers]}")
    if len(lod.data.uv_layers) == 0:
        raise RuntimeError("LOD2_UV_TRANSFER: FAIL — no UV layer after Data Transfer")

    # --- Material ----------------------------------------------------------
    mat = build_material(tex_dir)
    lod.data.materials.append(mat)
    print(f"MATERIAL nodes={[n.bl_idname for n in mat.node_tree.nodes]}")

    # Donor hidden from renders; LOD2 is the render subject.
    src.hide_render = True
    src.hide_viewport = True

    # --- Export textured LOD2 ----------------------------------------------
    bpy.ops.object.select_all(action="DESELECT")
    lod.select_set(True)
    bpy.context.view_layer.objects.active = lod
    bpy.ops.export_scene.gltf(filepath=a.out_glb, export_format="GLB",
                              use_selection=True)
    print(f"EXPORTED {a.out_glb}")

    # --- Proof renders (EEVEE) ---------------------------------------------
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("ProofWorld")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    # Key + fill lights.
    def light(name, loc, energy, kind="SUN"):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        return lo

    key = light("ProofKey", (2.0, -3.0, 3.0), 3.0)
    key.rotation_euler = (math.radians(50), 0, math.radians(35))
    fill = light("ProofFill", (-2.5, -1.0, 1.0), 1.2)
    fill.rotation_euler = (math.radians(60), 0, math.radians(-50))

    # Head centre in Blender coords: approx (0, 0, 0.42) after glTF import.
    import mathutils
    target = mathutils.Vector((0.0, 0.0, 0.42))
    cam_data = bpy.data.cameras.new("ProofCam")
    cam_data.lens = 85
    cam = bpy.data.objects.new("ProofCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene.camera = cam

    def look_at(obj, tgt):
        d = tgt - obj.location
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    views = {
        "lod2_front_textured": (0.0, -2.2, 0.45),
        "lod2_side_textured": (2.2, 0.0, 0.45),
        "lod2_threequarter_textured": (1.5, -1.6, 0.6),
    }
    report = {"source_verts": len(src.data.vertices),
              "lod2_verts": len(lod.data.vertices),
              "lod2_faces": len(lod.data.polygons),
              "lod2_uv_layers": [u.name for u in lod.data.uv_layers],
              "material": mat.name,
              "renders": {}}
    for name, loc in views.items():
        cam.location = loc
        look_at(cam, target)
        scene.render.filepath = str(proof_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        report["renders"][name] = scene.render.filepath
        print(f"RENDERED {name}.png")

    bpy.ops.wm.save_as_mainfile(filepath=a.blend_out)
    (proof_dir / "lod2_texture_link_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("LOD2_TEXTURE_LINK: DONE")


if __name__ == "__main__":
    main()
