import bpy, os, math
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-gnm-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for name,loc,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(name,ld); lo.location=loc; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=4
sc.render.resolution_x=448; sc.render.resolution_y=448; sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k], float)]
def pose(**kw):
    for p in props: ao[p]=0.0
    for k,v in kw.items(): ao[k]=v
    bpy.context.view_layer.update()
def shot(name, loc, target):
    co.location=loc
    d=Vector(target)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{OUT}/proof/{name}.png'
    bpy.ops.render.render(write_still=True)
    print('shot',name)
os.makedirs(f'{OUT}/proof',exist_ok=True)
FRONT=(0.35,-2.3,0.05); TGT=(0,0,-0.05)
pose(); shot('01_rest',FRONT,TGT)
pose(blink=1); shot('02_blink',FRONT,TGT)
pose(blink=1); shot('03_blink_close',(0.0,-1.05,0.10),(0,0,-0.02))
pose(); shot('04_eyes_close',(0.0,-1.05,0.10),(0,0,-0.02))
pose(blink_L=1,smile=0.6); shot('05_wink',FRONT,TGT)
pose(jaw_open=1,mouth_AA=1); shot('06_jaw_AA',FRONT,TGT)
pose(jaw_open=1,mouth_AA=1); shot('07_mouth_close',(0.15,-1.0,-0.18),(0,-0.1,-0.27))
pose(mouth_OO=1,jaw_open=0.3); shot('08_OO',FRONT,TGT)
pose(mouth_EE=1,smile=0.5); shot('09_EE_smile',FRONT,TGT)
pose(brow_raise=1); shot('10_brow',FRONT,TGT)
pose(jaw_open=0.8,mouth_OH=1,tongue_out=0.7); shot('11_side_mouth',(1.9,-1.3,-0.1),(0,0,-0.15))
pose(); shot('12_side_eye',(1.9,-1.3,0.15),(0,0,0))
print('STILLS DONE')
