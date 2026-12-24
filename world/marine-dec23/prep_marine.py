import bpy, os, json, hashlib
# Muse Fringe Dec23: HQ prep marine real models. Unit max-dim, bbox-centred
# origin (swim), NO rotation so native facing probed honestly after.
ROOT=os.path.expanduser("~/workspace/god-molecule-marine-dec23")
PULLS=os.path.join(ROOT,"pulls")
HELD=os.path.expanduser("~/workspace/god-molecule-flora-fauna-dec23/pulls")
OUT=os.path.join(ROOT,"project/assets/marine")
os.makedirs(OUT,exist_ok=True)
# name, source path, tri budget, tex cap, class
J=[]
def add(name,src,budget,tex,cls): J.append((name,src,budget,tex,cls))
school=["koi-fish","pufferfish","betta-fish","lionfish","yellow-tang","parrotfish","discus-fish"]
for n in school: add(n,f"{PULLS}/mint_{n}.glb",6000,512,"school")
for n in ["clownfish","goldfish"]: add(n,f"{HELD}/mint_{n}.glb",6000,512,"school")
for n in ["swordfish","sailfish","halibut","hammerhead-shark","tiger-shark","spotted-eagle-ray","green-sea-turtle","bottlenose-dolphin","spinner-dolphin","narwhal","manatee","cuttlefish","giant-squid"]:
    add(n,f"{PULLS}/mint_{n}.glb",12000,1024,"swim")
for n in ["great-white-shark","whale-shark","giant-manta-ray","humpback-whale","sperm-whale","beluga-whale","orca","common-octopus"]:
    add(n,f"{PULLS}/mint_{n}.glb",16000,1024,"hero")
for n in ["moon-jellyfish","box-jellyfish"]:
    add(n,f"{PULLS}/mint_{n}.glb",10000,1024,"jelly")
for n in ["hermit-crab","shrimp","red-crab","fiddler-crab","horseshoe-crab","sand-dollar"]:
    add(n,f"{PULLS}/mint_{n}.glb",9000,1024,"benthic")
for n in ["brain-coral","staghorn-coral","sea-anemone"]:
    add(n,f"{PULLS}/mint_{n}.glb",12000,1024,"reef")
add("dunkleosteus-armored-fish",f"{HELD}/mint_dunkleosteus-armored-fish.glb",14000,1024,"hero")
add("cartoon-mosasaurus",f"{HELD}/mint_cartoon-mosasaurus.glb",14000,1024,"hero")
add("cartoon-plesiosaur",f"{HELD}/mint_cartoon-plesiosaur.glb",14000,1024,"hero")
add("mantis_shrimp",f"{HELD}/mantis-shrimp-62040f38_lod1.glb",16000,1024,"benthic")
add("blue_crab",f"{HELD}/blue-crab-b0bf6d44_lod1.glb",16000,1024,"benthic")
add("cartoon-crocodile",f"{HELD}/mint_cartoon-crocodile.glb",12000,1024,"shore")
add("cartoon-hippo",f"{HELD}/mint_cartoon-hippo.glb",12000,1024,"shore")
add("low-poly-penguin",f"{HELD}/mint_low-poly-penguin.glb",12000,1024,"shore")
add("low-poly-frog",f"{HELD}/mint_low-poly-frog.glb",9000,1024,"shore")
report={}
for name,src,target,texcap,cls in J:
    out=os.path.join(OUT,name+".glb")
    if os.path.exists(out) and os.path.getsize(out)>5000:
        print("have",name); continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=src)
    except Exception as e: print("FAIL",name,e); continue
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    tris0=sum(len(o.data.polygons) for o in meshes)
    if tris0>target:
        for o in meshes:
            if o.data.shape_keys: continue
            bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new("dec","DECIMATE"); mod.ratio=max(0.02,target/max(tris0,1))
            try: bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception as e: print("decfail",name,e)
    texmax=0
    for im in bpy.data.images:
        texmax=max(texmax,im.size[0],im.size[1])
        if im.size[0]>texcap or im.size[1]>texcap:
            im.scale(min(texcap,im.size[0]),min(texcap,im.size[1]))
    from mathutils import Vector
    bpy.context.view_layer.update()
    pts=[]
    for o in meshes:
        for c in o.bound_box: pts.append(o.matrix_world@Vector(c))
    mn=Vector((min(p[i] for p in pts) for i in range(3)))
    mx=Vector((max(p[i] for p in pts) for i in range(3)))
    dims=mx-mn; s=1.0/max(dims) if max(dims)>0 else 1
    center=(mn+mx)/2
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location=(o.location-center)*s; o.scale=o.scale*s
    bpy.context.view_layer.update()
    tris=sum(len(o.data.polygons) for o in meshes)
    bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_apply=True,export_animations=True)
    h=hashlib.sha256(open(out,'rb').read()).hexdigest()
    report[name]={"class":cls,"src":os.path.basename(src),"tris_src":tris0,"tris_hq":tris,
      "tex_src_max":texmax,"tex_cap":texcap,"bytes":os.path.getsize(out),"sha256":h,
      "dims_unit":[round(float(d*s),3) for d in dims]}
    print("OK",name,report[name],flush=True)
# merge with prior
prev={}
p=os.path.join(ROOT,"prep_marine_report.json")
if os.path.exists(p): prev=json.load(open(p))
prev.update(report); json.dump(prev,open(p,"w"),indent=1)
print("PREP DONE",len(prev))
