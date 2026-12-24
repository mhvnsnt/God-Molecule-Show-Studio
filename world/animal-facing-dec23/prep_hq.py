import bpy, os, json
# Muse Fringe: HQ re-prep of CURRENT animals (kept, upgraded in place:
# ~19k->6k decimation raised to 15k budget, textures 512->1024) +
# additional held species alongside. Same normalization as
# flora-fauna prep_models.py (center XZ, ground, unit max-dim,
# NO rotation) so native facing is unchanged (+Z head, probed).
ROOT = os.path.expanduser("~/workspace/god-molecule-animal-facing-dec23")
PULLS = os.path.expanduser("~/workspace/god-molecule-flora-fauna-dec23/pulls")
OUT = os.path.join(ROOT, "project/assets/creatures_hq")
os.makedirs(OUT, exist_ok=True)
CURRENT = ["cartoon-hippo","low-poly-elephant","tapir","low-poly-deer-doe",
 "low-poly-zebra","argali-sheep","low-poly-giraffe","ostrich","low-poly-bear",
 "golden-jackal","low-poly-gray-wolf","cartoon-crocodile","orchid-mantis",
 "flying-bald-eagle","blue-jay","great-hornbill","dung-beetle","garden-snail",
 "low-poly-frog","low-poly-butterfly","fuzzy-bumblebee"]
NEW = ["cheetah","mountain-lion","wallaroo","low-poly-penguin","low-poly-owl",
 "burmese-python","brown-tarantula","desert-scorpion"]
jobs = [(os.path.join(PULLS, "mint_" + n + ".glb"), n, 15000, "current_hq") for n in CURRENT]
jobs += [(os.path.join(PULLS, "mint_" + n + ".glb"), n, 15000, "added_hq") for n in NEW]
jobs += [(os.path.join(PULLS, "blue-crab-b0bf6d44.glb"), "blue_crab", 20000, "current_hq")]
report = {}
for f, name, target, kind in jobs:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e:
        print("FAIL", name, e); continue
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tris0 = sum(len(o.data.polygons) for o in meshes)
    if target and tris0 > target:
        for o in meshes:
            if o.data.shape_keys: continue
            bpy.context.view_layer.objects.active = o
            mod = o.modifiers.new("dec", "DECIMATE")
            mod.ratio = max(0.02, target / max(tris0, 1))
            try: bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception as e: print("decfail", name, e)
    tex_max = 0
    for im in bpy.data.images:
        tex_max = max(tex_max, im.size[0], im.size[1])
        if im.size[0] > 1024 or im.size[1] > 1024:
            im.scale(min(1024, im.size[0]), min(1024, im.size[1]))
    from mathutils import Vector
    pts = []
    for o in meshes:
        for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
    mn = Vector((min(p[i] for p in pts) for i in range(3)))
    mx = Vector((max(p[i] for p in pts) for i in range(3)))
    dims = mx - mn
    s = 1.0 / max(dims) if max(dims) > 0 else 1
    center = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location = (o.location - center) * s
            o.scale = o.scale * s
    bpy.context.view_layer.update()
    tris = sum(len(o.data.polygons) for o in meshes)
    out = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB',
                              export_apply=True, export_animations=True)
    report[name] = {"kind": kind, "src": os.path.basename(f),
                    "tris_src": tris0, "tris_hq": tris,
                    "tex_src_max": tex_max, "tex_cap": 1024,
                    "bytes": os.path.getsize(out)}
    print("OK", name, report[name], flush=True)
json.dump(report, open(os.path.join(ROOT, "prep_hq_report.json"), "w"), indent=1)
print("PREP HQ DONE", len(report))
