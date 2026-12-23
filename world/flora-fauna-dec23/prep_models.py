import bpy, os, glob, json, math
from mathutils import Vector
ROOT=os.path.expanduser("~/workspace/god-molecule-flora-fauna-dec23")
OUT=os.path.join(ROOT,"project/assets/creatures"); os.makedirs(OUT,exist_ok=True)
jobs=[]
for f in sorted(glob.glob(ROOT+"/pulls/mint_*.glb")): jobs.append((f,os.path.basename(f)[5:-4],6000))
jobs+= [(ROOT+"/pulls/khronos_Fox.glb","fox",0),(ROOT+"/pulls/three_Horse.glb","horse",0),
(ROOT+"/pulls/three_Flamingo.glb","flamingo",0),(ROOT+"/pulls/three_Stork.glb","stork",0),(ROOT+"/pulls/three_Parrot.glb","parrot",0),
(ROOT+"/pulls/blue-crab-b0bf6d44.glb","blue_crab",8000),(ROOT+"/pulls/mantis-shrimp-62040f38.glb","mantis_shrimp",8000)]
for d in sorted(glob.glob(ROOT+"/pulls/ph_*")):
    g=glob.glob(d+"/*.gltf")
    if g: jobs.append((g[0],os.path.basename(d)[3:],9000))
report={}
for f,name,target in jobs:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print("FAIL",name,e); continue
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    tris0=sum(len(o.data.polygons) for o in meshes)
    if target and tris0>target:
        for o in meshes:
            if o.data.shape_keys: continue
            bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new("dec","DECIMATE"); mod.ratio=max(0.02,target/max(tris0,1))
            try: bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception as e: print("decfail",name,e)
    # resize textures
    for im in bpy.data.images:
        if im.size[0]>512 or im.size[1]>512:
            im.scale(min(512,im.size[0]),min(512,im.size[1]))
    pts=[]
    for o in meshes:
        for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
    mn=Vector((min(p[i] for p in pts) for i in range(3))); mx=Vector((max(p[i] for p in pts) for i in range(3)))
    dims=mx-mn; s=1.0/max(dims) if max(dims)>0 else 1
    # normalize root objects: center XZ, ground Y? Blender Z up: ground z=0, center xy; gltf export converts
    center=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location=(o.location-center)*s; o.scale=o.scale*s
    bpy.context.view_layer.update()
    tris=sum(len(o.data.polygons) for o in meshes)
    out=os.path.join(OUT,name+".glb")
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_apply=True,export_animations=True)
    report[name]={"src":os.path.relpath(f,ROOT),"tris_src":tris0,"tris":tris,"dims_src":[round(float(x),3) for x in dims],"bytes":os.path.getsize(out),"anims":[a.name for a in bpy.data.actions]}
    print("OK",name,report[name],flush=True)
json.dump(report,open(os.path.join(ROOT,"proof/prep_report.json"),"w"),indent=1)
