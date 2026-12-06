"""proper_v1 Step D4 (re-bake): the D2 bake missed in places where the voxel
remesh surface sits >5mm from the source (nose tip, dread tips baked BLACK).
Fix with a cage: rays start 10mm outside the target and cast inward, plus
max_ray_distance 20mm and 4 bake samples for less noise. Reuses the existing
good UVs (area 0.0803) — no new Smart UV Project. Then re-links the baked
PNGs as FILE images (see stepD3: GENERATED bake images go black on reload)
and packs them.
Usage: blender -b MARS_LOD2_proper.blend --factory-startup --python stepD4_rebake.py --
"""
import bpy, json
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proper_v1")
BAKE_COLOR = str(OUT / "proper_basecolor_2048.png")
BAKE_NORMAL = str(OUT / "proper_normal_2048.png")
OUT_BLEND = str(OUT / "MARS_LOD2_proper.blend")

for o in list(bpy.data.objects):
    if o.name == "Cube":
        bpy.data.objects.remove(o, do_unlink=True)

target = bpy.data.objects.get("MARS_LOD2_proper") or max(
    [o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
print(f"TARGET {target.name} verts={len(target.data.vertices)} faces={len(target.data.polygons)} uv={[l.name for l in target.data.uv_layers]}", flush=True)

print("IMPORTING SOURCE FOR BAKE", flush=True)
bpy.ops.import_scene.gltf(filepath=SRC)
source = max([o for o in bpy.data.objects if o.type == "MESH" and o is not target],
             key=lambda o: len(o.data.vertices))
source.name = "MARS_SOURCE"
print(f"SOURCE {source.name} verts={len(source.data.vertices)} faces={len(source.data.polygons)}", flush=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 4
scene.render.bake.use_selected_to_active = True
scene.render.bake.use_cage = True
scene.render.bake.cage_extrusion = 0.01
scene.render.bake.max_ray_distance = 0.02
scene.render.bake.margin = 16
scene.render.bake.use_clear = True

mat = target.data.materials[0]
bsdf = mat.node_tree.nodes.get("Principled BSDF")
print(f"MATERIAL {mat.name} roughness={bsdf.inputs['Roughness'].default_value}", flush=True)

def bake_into(image_path, bake_type, colorspace):
    img = bpy.data.images.new(name=f"rebake_{bake_type}", width=2048, height=2048, alpha=False)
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
    print(f"BAKING {bake_type} (cage 0.01, max_ray 0.02, samples 4) ...", flush=True)
    if bake_type == "DIFFUSE":
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"},
                            use_selected_to_active=True, use_cage=True,
                            cage_extrusion=0.01, max_ray_distance=0.02,
                            margin=16, use_clear=True)
    else:
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT",
                            use_selected_to_active=True, use_cage=True,
                            cage_extrusion=0.01, max_ray_distance=0.02,
                            margin=16, use_clear=True)
    img.save_render(image_path)
    print(f"BAKED {bake_type} -> {image_path}", flush=True)
    mat.node_tree.nodes.remove(tex)
    return img

bake_into(BAKE_COLOR, "DIFFUSE", "sRGB")
bake_into(BAKE_NORMAL, "NORMAL", "Non-Color")

# Re-link as FILE images + pack (stepD3 fix), replacing the D2 FILE images.
color_img = bpy.data.images.load(BAKE_COLOR)
color_img.name = "proper_basecolor_2048"
color_img.colorspace_settings.name = "sRGB"
normal_img = bpy.data.images.load(BAKE_NORMAL)
normal_img.name = "proper_normal_2048"
normal_img.colorspace_settings.name = "Non-Color"
tex_nodes = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"]
old_images = []
for n in tex_nodes:
    targets = [(l.to_node.name, l.to_socket.name) for l in mat.node_tree.links if l.from_node == n]
    if n.image is not None and n.image not in old_images:
        old_images.append(n.image)
    if any(s == "Base Color" for _, s in targets):
        n.image = color_img
    else:
        n.image = normal_img
color_img.pack()
normal_img.pack()
print(f"RE-LINKED + PACKED color={bool(color_img.packed_file)} normal={bool(normal_img.packed_file)}", flush=True)
for im in old_images:
    if im.users == 0:
        name = im.name
        bpy.data.images.remove(im)
        print(f"REMOVED old image {name}", flush=True)
print(f"IMAGES NOW: {[(im.name, im.source, bool(im.packed_file)) for im in bpy.data.images]}", flush=True)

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
Path(str(OUT / "stepD4_rebake.json")).write_text(json.dumps({
    "uv_method": "reused D2 smart_uv_project UVs (area 0.0803), no re-unwrap",
    "bake_type": "DIFFUSE color-only + NORMAL tangent",
    "bake_resolution": 2048,
    "max_ray_distance_m": 0.02,
    "cage": True,
    "cage_extrusion_m": 0.01,
    "samples": 4,
    "margin_px": 16,
    "basecolor_png": BAKE_COLOR,
    "normal_png": BAKE_NORMAL,
}, indent=2))
print("STEP_D4: DONE", flush=True)
