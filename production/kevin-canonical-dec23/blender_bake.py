"""Blender bake KEVIN_CANONICAL.npz -> .blend + .glb. Muse Fringe.
Run: blender -b --python blender_bake.py
Armature 53 bones from bone_rest, vertex groups (top-4 for body/head,
single bone for attachments), shape keys for every morph (blink v7,
talk AA/OH/EE/MM/FV, expressions, tongue, uvula), vertex colors,
interior hidden collection. Kevin frame x fwd y lat z up = Blender."""
import bpy, numpy as np, json, os, sys
from mathutils import Matrix, Vector

W = os.path.expanduser("~/workspace/god-molecule-kevin-canonical-dec23")
d = np.load(f"{W}/KEVIN_CANONICAL.npz")
man = json.loads(str(d["manifest_json"]))
bones = man["bones"]; parents = man["bone_parents"]
rest = d["bone_rest"].astype(float)

bpy.ops.wm.read_factory_settings(use_empty=True)
# armature
arm_data = bpy.data.armatures.new("KEVIN_rig")
arm = bpy.data.objects.new("KEVIN_rig", arm_data)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for i, name in enumerate(bones):
    eb = arm_data.edit_bones.new(name)
    head = Vector(rest[i][:3, 3])
    # tail: toward first child, else +z 5cm
    child = next((j for j, p in enumerate(parents) if p == name), None)
    if child is not None:
        tail = Vector(rest[child][:3, 3])
        if (tail - head).length < 0.01:
            tail = head + Vector((0, 0, 0.05))
    else:
        tail = head + Vector((0, 0, 0.05))
    eb.head = head; eb.tail = tail
    if parents[i]:
        eb.parent = arm_data.edit_bones[parents[i]]
        eb.use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")

interior_coll = bpy.data.collections.new("KEVIN_INTERIOR_HIDDEN")
bpy.context.scene.collection.children.link(interior_coll)
interior_coll.hide_viewport = True
interior_coll.hide_render = True

for p in man["parts"]:
    i = p["index"]
    verts = d[f"part{i}_verts"].astype(float)
    faces = d[f"part{i}_faces"]
    cols = d[f"part{i}_cols"].astype(float)
    mesh = bpy.data.meshes.new(p["name"])
    mesh.from_pydata([tuple(v) for v in verts], [],
                     [tuple(f) for f in faces])
    mesh.update()
    # vertex colors
    ca = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR",
                                   domain="POINT")
    rgba = np.ones((len(verts), 4), np.float32)
    rgba[:, :3] = np.clip(cols, 0, 1)
    ca.data.foreach_set("color", rgba.ravel())
    obj = bpy.data.objects.new(p["name"], mesh)
    coll = interior_coll if p["hidden"] else bpy.context.collection
    coll.objects.link(obj)
    # material vertex color
    mat = bpy.data.materials.new(p["name"] + "_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mat.node_tree.links.new(vc.outputs["Color"],
                            bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    if p.get("alpha"):
        bsdf.inputs["Alpha"].default_value = float(p["alpha"])
        bsdf.inputs["Roughness"].default_value = 0.05
        mat.surface_render_method = "BLENDED"
    mesh.materials.append(mat)
    # vertex groups
    if p["has_weights"]:
        Wm = d[f"part{i}_weights"].astype(float)
        # top-4 influences, bucketed adds (fast, weights to 0.001)
        top = np.argpartition(-Wm, 4, axis=1)[:, :4]
        mask = np.zeros_like(Wm, bool)
        np.put_along_axis(mask, top, True, axis=1)
        Wm = np.where(mask & (Wm > 0.001), Wm, 0)
        Wm = Wm / np.maximum(Wm.sum(1, keepdims=True), 1e-9)
        for bi, bname in enumerate(bones):
            vg = obj.vertex_groups.new(name=bname)
            idx = np.where(Wm[:, bi] > 0.001)[0]
            if len(idx) == 0: continue
            buckets = {}
            for vi in idx:
                buckets.setdefault(round(float(Wm[vi, bi]), 3),
                                   []).append(int(vi))
            for wgt, vis in buckets.items():
                vg.add(vis, wgt, "REPLACE")
    elif p["bone"]:
        vg = obj.vertex_groups.new(name=p["bone"])
        vg.add(list(range(len(verts))), 1.0, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    # shape keys
    if p["morphs"]:
        obj.shape_key_add(name="Basis")
        for mname in p["morphs"]:
            delta = d[f"part{i}_morph_{mname}"].astype(float)
            sk = obj.shape_key_add(name=mname)
            sk.data.foreach_set(
                "co", (verts + delta).astype(np.float32).ravel())
    print(p["name"], len(verts), "morphs", p["morphs"], flush=True)

bpy.ops.wm.save_as_mainfile(filepath=f"{W}/KEVIN_CANONICAL.blend")
print("saved blend", flush=True)
# GLB: visible parts only (interior stays in blend/npz)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.data.objects:
    if not obj.name.startswith("KEVIN_INTERIOR"):
        obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=f"{W}/KEVIN_CANONICAL.glb", export_format="GLB",
    use_selection=True, export_apply=False, export_yup=True,
    export_morph=True, export_skins=True, export_animations=False)
print("saved glb", flush=True)
