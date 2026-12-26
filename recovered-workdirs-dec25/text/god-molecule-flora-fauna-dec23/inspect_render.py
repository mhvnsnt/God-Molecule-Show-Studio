import bpy, os, glob, math, json
from mathutils import Vector
ROOT=os.path.expanduser("~/workspace/god-molecule-flora-fauna-dec23")
OUT=os.path.join(ROOT,"proof/inspect"); os.makedirs(OUT,exist_ok=True)
files=sorted(glob.glob(ROOT+"/pulls/mint_*.glb")+glob.glob(ROOT+"/pulls/three_*.glb")+glob.glob(ROOT+"/pulls/khronos_*.glb"))
for d in sorted(glob.glob(ROOT+"/pulls/ph_*")):
    g=glob.glob(d+"/*.gltf")
    if g and sum(os.path.getsize(x) for x in glob.glob(d+'/*'))<12_000_000: files.append(g[0])
info={}
for f in files:
    name=os.path.basename(f).rsplit('.',1)[0]
    if os.path.getsize(f)==0: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print("FAIL",name,e); continue
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes: continue
    tris=sum(len(o.data.polygons) for o in meshes)
    # world bbox
    pts=[]
    for o in meshes:
        for c in o.bound_box: pts.append(o.matrix_world @ Vector(c))
    mn=Vector((min(p[i] for p in pts) for i in range(3))); mx=Vector((max(p[i] for p in pts) for i in range(3)))
    dims=mx-mn; center=(mn+mx)/2
    anims=[a.name for a in bpy.data.actions]
    info[name]={"tris":tris,"dims":[round(float(x),3) for x in dims],"anims":anims,"meshes":len(meshes),"size":os.path.getsize(f)}
    # frame: move root objects so center origin, ground 0, scale max dim 2
    s=2.0/max(dims) if max(dims)>0 else 1
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location=(o.location-center)*s+Vector((0,0,dims.z*s/2)); o.scale=o.scale*s
    # camera + sun + ground disc via world
    bpy.context.scene.world=bpy.data.worlds.new("W"); bpy.context.scene.world.use_nodes=True
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.55,0.7,0.9,1)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value=1.0
    cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); bpy.context.scene.collection.objects.link(co)
    co.location=(2.6,-3.4,1.7); co.rotation_euler=(math.radians(72),0,math.radians(37))
    bpy.context.scene.camera=co
    sun=bpy.data.lights.new("s",'SUN'); sun.energy=3; so=bpy.data.objects.new("s",sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler=(math.radians(50),0,math.radians(30))
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'
    try: sc.render.engine='BLENDER_EEVEE'
    except: pass
    sc.render.resolution_x=320; sc.render.resolution_y=240; sc.render.filepath=os.path.join(OUT,name+".png")
    bpy.ops.render.render(write_still=True)
    print("OK",name,info[name])
json.dump(info,open(os.path.join(OUT,"info.json"),"w"),indent=1)
