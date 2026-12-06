"""proper_v1 Step D3: fix the baked material so the texture survives reload.
Root cause: _stepD created the bake targets with bpy.data.images.new()
(source=GENERATED). A generated image is NOT reloaded from its filepath when
the .blend reopens, so Cycles sampled a black buffer. Fix: load the saved
PNGs as real FILE images, re-link them into the Principled material, set the
normal map to Non-Color, and pack both images into the .blend so it is
self-contained. UVs/mesh untouched.
Usage: blender -b MARS_LOD2_proper.blend --factory-startup --python stepD3_fix_material.py --
"""
import bpy, json
from pathlib import Path

OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proper_v1")
BAKE_COLOR = str(OUT / "proper_basecolor_2048.png")
BAKE_NORMAL = str(OUT / "proper_normal_2048.png")
OUT_BLEND = str(OUT / "MARS_LOD2_proper.blend")

ob = max([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))
mat = ob.data.materials[0]
print(f"OBJ {ob.name} material={mat.name}", flush=True)

# Load the baked PNGs as FILE images (these reload correctly).
color_img = bpy.data.images.load(BAKE_COLOR)
color_img.name = "proper_basecolor_2048"
color_img.colorspace_settings.name = "sRGB"
normal_img = bpy.data.images.load(BAKE_NORMAL)
normal_img.name = "proper_normal_2048"
normal_img.colorspace_settings.name = "Non-Color"
print(f"LOADED color {color_img.name} {color_img.size[:]} source={color_img.source} | normal {normal_img.name} {normal_img.size[:]} source={normal_img.source}", flush=True)

# Re-point the two existing TexImage nodes at the FILE images.
tex_nodes = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"]
print(f"TEX NODES: {[(n.name, n.image.name if n.image else None) for n in tex_nodes]}", flush=True)
old_images = []
for n in tex_nodes:
    # Base Color link goes to the node linked to BSDF Base Color; Normal Map input is the other.
    links_out = [l for l in mat.node_tree.links if l.from_node == n]
    targets = [(l.to_node.name, l.to_socket.name) for l in links_out]
    if any(s == "Base Color" for _, s in targets):
        if n.image is not None and n.image not in old_images:
            old_images.append(n.image)
        n.image = color_img
        print(f"  {n.name} -> basecolor FILE image", flush=True)
    else:
        if n.image is not None and n.image not in old_images:
            old_images.append(n.image)
        n.image = normal_img
        print(f"  {n.name} -> normal FILE image", flush=True)

# Pack so the .blend is self-contained.
color_img.pack()
normal_img.pack()
print(f"PACKED color={bool(color_img.packed_file)} normal={bool(normal_img.packed_file)}", flush=True)

# Drop the old generated (black-on-reload) images.
for im in old_images:
    if im.users == 0:
        name = im.name
        bpy.data.images.remove(im)
        print(f"REMOVED old generated image {name}", flush=True)
print(f"IMAGES NOW: {[(im.name, im.source, bool(im.packed_file)) for im in bpy.data.images]}", flush=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"SAVED {OUT_BLEND}", flush=True)
Path(str(OUT / "stepD3_fix_material.json")).write_text(json.dumps({
    "fix": "replaced GENERATED bake images with FILE images loaded from saved PNGs + packed",
    "basecolor_png": BAKE_COLOR,
    "normal_png": BAKE_NORMAL,
}, indent=2))
print("STEP_D3: DONE", flush=True)
