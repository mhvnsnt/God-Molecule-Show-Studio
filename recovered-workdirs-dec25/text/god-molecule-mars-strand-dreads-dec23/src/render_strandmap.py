import bpy, numpy as np, colorsys
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
st=np.load(f"{ROOT}/work/strands.npz",allow_pickle=False)
pos=z["p0_basis"].astype(np.float64); lv=z["p0_lv"]; tri=lv[z["p0_tri"]]
lab=st["lab1"]; hair=np.load(f"{ROOT}/work/sensing.npz")["hair"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
me=bpy.data.meshes.new("m"); me.from_pydata([tuple(p) for p in pos],[],[tuple(t) for t in tri]); me.update()
col=np.tile(np.array([0.25,0.35,0.65]),(len(pos),1))
for i in range(48):
    h=(i*0.61803)%1.0; col[hair&(lab==i)]=colorsys.hsv_to_rgb(h,0.75,0.95)
a=me.color_attributes.new(name="C",type='FLOAT_COLOR',domain='POINT')
a.data.foreach_set("color",np.concatenate([col,np.ones((len(pos),1))],1).astype(np.float32).ravel())
me.color_attributes.active_color=a
obj=bpy.data.objects.new("Mars",me); scene.collection.objects.link(obj)
# guide tubes as curves -> bevel
for i in range(48):
    cu=bpy.data.curves.new(f"g{i}",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.006
    sp=cu.splines.new('POLY'); sp.points.add(4)
    for j,p in enumerate(st["guides"][i]): sp.points[j].co=(*p,1)
    o=bpy.data.objects.new(f"g{i}",cu); scene.collection.objects.link(o)
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
cam_d=bpy.data.cameras.new("Cam"); cam_d.lens=42
cam=bpy.data.objects.new("Cam",cam_d); scene.collection.objects.link(cam); scene.camera=cam
tgt=bpy.data.objects.new("T",None); scene.collection.objects.link(tgt); tgt.location=(0,0.05,0.45)
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
scene.render.engine='BLENDER_WORKBENCH'; sh=scene.display.shading
sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_cavity=False
sh.background_type='VIEWPORT'; sh.background_color=(0.05,0.05,0.08)
scene.view_settings.view_transform='Standard'
scene.render.resolution_x=640; scene.render.resolution_y=640
for name,loc in [("front",(0.3,-1.9,0.6)),("side",(1.9,0.1,0.6)),("back",(0.3,1.9,0.65)),("top",(0.4,-0.7,2.0))]:
    cam.location=loc; scene.render.filepath=f"{ROOT}/proof/strandmap_{name}.png"
    bpy.ops.render.render(write_still=True); print(name)
