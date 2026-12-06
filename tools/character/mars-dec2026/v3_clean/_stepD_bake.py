"""Step D: Smart UV Project the remeshed head, Cycles bake DIFFUSE (color only)
+ NORMAL (tangent) from the full-res source, build Principled material.
Usage: blender -b <remeshed.blend> --factory-startup --python <this> --
"""
import bpy, json
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/v3_clean")
BAKE_COLOR = str(OUT / "v3clean_basecolor_2048.png")
BAKE_NORMAL = str(OUT / "v3clean_normal_2048.png")
OUT_BLEND = str(OUT / "MARS_LOD2_v3clean.blend")

for o in list(bpy.data.objects):
    if o.name == "Cube":
        bpy.data.objects.remove(o, do_unlink=True)

target = bpy.data.objects.get("MARS_LOD2_v3clean") or max(
    [o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"TARGET {target.name} verts={len(target.data.vertices)} faces={len(target.data.polygons)}", flush=True)

print("IMPORTING SOURCE FOR BAKE", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
source = max([o for o in bpy.data.objects if o.type == "MESH" and o is not target],
             key=lambda o: len(o.data.vertices))
source.name = "MARS_SOURCE"
print(f"SOURCE {source.name} verts={len(source.data.vertices)} faces={len(source.data.polygons)} materials={[m.name if m else None for m in source.data.materials]}", flush=True)

# --- Smart UV Project on target ---
bpy.context.view_layer.objects.active = target
target.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.152, island_margin=0.02, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"UV LAYERS { [l.name for l in target.data.uv_layers] }", flush=True)

# --- bake setup ---
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 1
scene.render.bake.use_selected_to_active = True
scene.render.bake.use_cage = False
scene.render.bake.cage_extrusion = 0.0
scene.render.bake.max_ray_distance = 0.005
scene.render.bake.margin = 16
scene.render.bake.use_clear = True

mat = bpy.data.materials.new("MARS_v3clean")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
target.data.materials.clear()
target.data.materials.append(mat)

def bake_into(image_path, bake_type, colorspace, normal_space=None):
    img = bpy.data.images.new(name=f"bake_{bake_type}", width=2048, height=2048, alpha=False)
    img.colorspace_settings.name = colorspace
    img.filepath_raw = image_path
    img.file_format = "PNG"
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.nodes.active = tex
    bpy.context.view_layer.objects.active = target
    for o in bpy.data.objects:
        o.select_set(False)
    source.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    print(f"BAKING {bake_type} ...", flush=True)
    if bake_type == "DIFFUSE":
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"},
                            use_selected_to_active=True, use_cage=False,
                            max_ray_distance=0.005, margin=16, use_clear=True)
    else:  # NORMAL, tangent space
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT",
                            use_selected_to_active=True, use_cage=False,
                            max_ray_distance=0.005, margin=16, use_clear=True)
    img.save_render(image_path)
    print(f"BAKED {bake_type} -> {image_path}", flush=True)
    mat.node_tree.nodes.remove(tex)
    return img

color_img = bake_into(BAKE_COLOR, "DIFFUSE", "sRGB")
normal_img = bake_into(BAKE_NORMAL, "NORMAL", "Non-Color")

# --- build final material ---
tex_c = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex_c.image = color_img
tex_c.location = (-600, 300)
mat.node_tree.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])
nmap = mat.node_tree.nodes.new("ShaderNodeNormalMap")
nmap.location = (-300, -100)
tex_n = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex_n.image = normal_img
tex_n.location = (-600, -100)
mat.node_tree.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
mat.node_tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 0.65
bsdf.inputs["Metallic"].default_value = 0.0
print("FINAL MATERIAL BUILT", flush=True)

# --- remove the bake source to keep the deliverable lean ---
src_mesh = source.data
src_mats = list(source.data.materials)
bpy.data.objects.remove(source, do_unlink=True)
if src_mesh.users == 0:
    bpy.data.meshes.remove(src_mesh)
for m in src_mats:
    if m and m.users == 0:
        bpy.data.materials.remove(m)
print("SOURCE REMOVED FROM FINAL BLEND", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)
Path("/home/hatch/workspace/god-molecule/stream2/derived/v3_clean/_stepD.json").write_text(json.dumps({
    "uv_method": "smart_uv_project + cycles_selected_to_active_bake",
    "bake_type": "DIFFUSE color-only + NORMAL tangent",
    "bake_resolution": 2048,
    "max_ray_distance_m": 0.005,
    "cage": False,
    "margin_px": 16,
    "basecolor_png": BAKE_COLOR,
    "normal_png": BAKE_NORMAL,
}, indent=2))
print("STEP_D: DONE", flush=True)
