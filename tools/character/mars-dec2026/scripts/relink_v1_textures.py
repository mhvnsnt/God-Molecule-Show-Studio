"""Re-link the 3 source textures onto the rigged v1 head (own code, Blender 5.2).

The v1 mesh lost its UVs in decimation (has_uv=false, materials=[]), so this
script first restores UVs from the Tripo source with a Data Transfer modifier
(UVs, POLYINTERP_NEAREST), then builds the same Principled PBR material as
the LOD2 pass (basecolor sRGB; normal via Normal Map; rm via Separate RGB,
G->Roughness, B->Metallic), assigns it to MARS_head, and renders proof PNGs:
rest, jaw 10 deg (dialogue range), jaw 20 deg, head turn -12 deg.
Saves a NEW file; the v1 .blend is never overwritten.

Run: blender -b <rigged_v1.blend> --python relink_v1_textures.py -- \
  --source-glb <tripo.glb> --tex-dir <dir> --blend-out <new.blend> \
  --proof-dir <dir>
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
    ap.add_argument("--source-glb", required=True)
    ap.add_argument("--tex-dir", required=True)
    ap.add_argument("--blend-out", required=True)
    ap.add_argument("--proof-dir", required=True)
    return ap.parse_args(argv)


def build_material(tex_dir):
    m = bpy.data.materials.new("MARS_HEAD_TEXTURED")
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

    head = bpy.data.objects.get("MARS_head")
    rig = bpy.data.objects.get("MARS_rig")
    if head is None or rig is None:
        raise RuntimeError("RELINK_V1: FAIL — MARS_head / MARS_rig not found in this .blend")
    print(f"V1 head verts={len(head.data.vertices)} faces={len(head.data.polygons)} "
          f"uv_layers={len(head.data.uv_layers)} materials={len(head.data.materials)}")

    # Import the source as a UV donor (hidden, never rendered).
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=a.source_glb)
    src = max([o for o in bpy.data.objects if o not in before and o.type == "MESH"],
              key=lambda o: len(o.data.vertices))
    src.name = "MARS_SOURCE_DONOR"
    src.hide_render = True
    src.hide_viewport = True
    print(f"DONOR verts={len(src.data.vertices)} uv_layers={len(src.data.uv_layers)}")

    # UV transfer onto the rigged head. Keep vertex groups / armature intact:
    # Data Transfer only writes the UV layer.
    bpy.context.view_layer.objects.active = head
    mod = head.modifiers.new("V1_UV_TRANSFER", "DATA_TRANSFER")
    mod.object = src
    mod.use_loop_data = True
    mod.data_types_loops = {"UV"}
    mod.loop_mapping = "POLYINTERP_NEAREST"
    mod.mix_mode = "REPLACE"
    mod.mix_factor = 1.0
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print(f"V1 uv_layers after transfer={len(head.data.uv_layers)}")
    if len(head.data.uv_layers) == 0:
        raise RuntimeError("RELINK_V1: FAIL — no UV layer after Data Transfer")

    mat = build_material(tex_dir)
    head.data.materials.append(mat)
    print(f"MATERIAL {mat.name} nodes={[n.bl_idname for n in mat.node_tree.nodes]}")

    # --- Proof renders ------------------------------------------------------
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"  # EEVEE needs libEGL, absent on this VM
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if not scene.world:
        scene.world = bpy.data.worlds.new("ProofWorld")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    cam = bpy.data.objects.get("proofcam")
    if cam is None:
        cam_data = bpy.data.cameras.new("proofcam")
        cam_data.lens = 85
        cam = bpy.data.objects.new("proofcam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    target = mathutils.Vector((0.0, 0.0, 0.42))

    def look_at(obj, tgt):
        d = tgt - obj.location
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    jaw = rig.pose.bones.get("jaw")
    head_bone = rig.pose.bones.get("head")

    def set_pose(jaw_deg, head_deg):
        if jaw is not None:
            jaw.rotation_mode = "XYZ"
            jaw.rotation_euler = (math.radians(jaw_deg), 0.0, 0.0)
        if head_bone is not None:
            head_bone.rotation_mode = "XYZ"
            head_bone.rotation_euler = (0.0, 0.0, math.radians(head_deg))
        bpy.context.view_layer.update()

    def render(name, loc):
        cam.location = loc
        look_at(cam, target)
        scene.render.filepath = str(proof_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png")

    front = (0.0, -2.2, 0.45)
    set_pose(0, 0)
    render("v1_textured_rest", front)
    set_pose(10, 0)
    render("v1_textured_jaw10", front)
    set_pose(20, 0)
    render("v1_textured_jaw20", front)
    set_pose(0, -12)
    render("v1_textured_headturn_neg12", front)
    set_pose(0, 0)

    bpy.ops.wm.save_as_mainfile(filepath=a.blend_out)
    report = {"head_verts": len(head.data.vertices),
              "head_faces": len(head.data.polygons),
              "uv_layers": [u.name for u in head.data.uv_layers],
              "material": mat.name,
              "donor_verts": len(src.data.vertices),
              "renders": ["v1_textured_rest", "v1_textured_jaw10",
                         "v1_textured_jaw20", "v1_textured_headturn_neg12"]}
    (proof_dir / "v1_texture_link_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("RELINK_V1: DONE")


if __name__ == "__main__":
    main()
