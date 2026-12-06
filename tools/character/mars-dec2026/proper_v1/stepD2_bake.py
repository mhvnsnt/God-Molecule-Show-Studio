"""proper_v1 Step D2 (redo): Smart UV Project (scale_to_bounds=True), Cycles bake
DIFFUSE + NORMAL from the full-res source, build Principled material.
Measures total UV area after EACH stage to catch any UV collapse.
Usage: blender -b _work_remeshed.blend --factory-startup --python stepD2_bake.py --
"""
import bpy, json
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proper_v1")
BAKE_COLOR = str(OUT / "proper_basecolor_2048.png")
BAKE_NORMAL = str(OUT / "proper_normal_2048.png")
OUT_BLEND = str(OUT / "MARS_LOD2_proper.blend")

def uv_area(ob):
    uv = ob.data.uv_layers.active.data
    area = 0.0
    for poly in ob.data.polygons:
        idx = poly.loop_indices
        for i in range(1, len(idx)-1):
            a = uv[idx[0]].uv; b = uv[idx[i]].uv; c = uv[idx[i+1]].uv
            area += abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])) / 2
    return area

for o in list(bpy.data.objects):
    if o.name == "Cube":
        bpy.data.objects.remove(o, do_unlink=True)

target = bpy.data.objects.get("MARS_LOD2_proper") or max(
    [o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"TARGET {target.name} verts={len(target.data.vertices)} faces={len(target.data.polygons)} uv_before={[l.name for l in ob.data.uv_layers] if False else [l.name for l in target.data.uv_layers]}", flush=True)

print("IMPORTING SOURCE FOR BAKE", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
source = max([o for o in bpy.data.objects if o.type == "MESH" and o is not target],
             key=lambda o: len(o.data.vertices))
source.name = "MARS_SOURCE"
print(f"SOURCE {source.name} verts={len(source.data.vertices)} faces={len(source.data.polygons)}", flush=True)

bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = target
target.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.152, island_margin=0.02, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"UV LAYERS {[l.name for l in target.data.uv_layers]} area_after_smart_project={uv_area(target):.4f}", flush=True)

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

mat = bpy.data.materials.new("MARS_proper")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
target.data.materials.clear()
target.data.materials.append(mat)

def bake_into(image_path, bake_type, colorspace):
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
    else:
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT",
                            use_selected_to_active=True, use_cage=False,
                            max_ray_distance=0.005, margin=16, use_clear=True)
    img.save_render(image_path)
    print(f"BAKED {bake_type} -> {image_path} uv_area_after_bake={uv_area(target):.4f}", flush=True)
    mat.node_tree.nodes.remove(tex)
    return img

color_img = bake_into(BAKE_COLOR, "DIFFUSE", "sRGB")
normal_img = bake_into(BAKE_NORMAL, "NORMAL", "Non-Color")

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
print(f"FINAL MATERIAL BUILT uv_area={uv_area(target):.4f}", flush=True)

src_mesh = source.data
src_mats = list(source.data.materials)
bpy.data.objects.remove(source, do_unlink=True)
if src_mesh.users == 0:
    bpy.data.meshes.remove(src_mesh)
for m in src_mats:
    if m and m.users == 0:
        bpy.data.materials.remove(m)
print(f"SOURCE REMOVED uv_area={uv_area(target):.4f}", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND} uv_area={uv_area(target):.4f}", flush=True)
Path(str(OUT / "stepD2_bake.json")).write_text(json.dumps({
    "uv_method": "smart_uv_project scale_to_bounds=True + cycles_selected_to_active_bake",
    "bake_type": "DIFFUSE color-only + NORMAL tangent",
    "bake_resolution": 2048,
    "max_ray_distance_m": 0.005,
    "cage": False,
    "margin_px": 16,
    "basecolor_png": BAKE_COLOR,
    "normal_png": BAKE_NORMAL,
}, indent=2))
print("STEP_D2: DONE", flush=True)
