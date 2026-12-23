import bpy, os, math
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for name,loc,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(name,ld); lo.location=loc; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=384; sc.render.resolution_y=384; sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k], float)]
def pose(**kw):
    for p in props: ao[p]=0.0
    for k,v in kw.items(): ao[k]=v
    ao.update_tag(); bpy.context.view_layer.update()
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
pose(jaw_open=0.75,mouth_AA=0.75); shot('06_jaw_AA',FRONT,TGT)
pose(jaw_open=0.75,mouth_AA=0.75); shot('07_mouth_close',(0.15,-1.0,-0.18),(0,-0.1,-0.27))
pose(mouth_OO=1,jaw_open=0.3); shot('08_OO',FRONT,TGT)
pose(mouth_EE=1,smile=0.5); shot('09_EE_smile',FRONT,TGT)
pose(brow_raise=1); shot('10_brow',FRONT,TGT)
pose(jaw_open=0.6,mouth_OH=0.9,tongue_out=0.5); shot('11_side_mouth',(1.9,-1.3,-0.1),(0,0,-0.15))
pose(); shot('12_side_eye',(1.9,-1.3,0.15),(0,0,0))
pose(brow_inner_raise=1,brow_outer_raise=0.7,upper_lid_raise=0.6); shot('13_brows',FRONT,TGT)
pose(nose_wrinkle=1,nostril_flare=1,cheek_raise=0.7); shot('14_nose_cheeks',(0.0,-1.05,0.02),(0,0,-0.08))
pose(cheek_puff=1,lip_tighten=0.5); shot('15_cheek_puff',FRONT,TGT)
pose(jawline=0.8,chin_raise=0.6,lower_lip_depress=0.7,mouth_AA=0.5); shot('16_jawline_talk',FRONT,TGT)
pose(jaw_open=0.55,mouth_EE=0.8,brow_outer_raise=0.6,nostril_flare=0.5,cheek_raise=0.6,dimpler=0.7); shot('17_talk_whole_face',FRONT,TGT)
pose(jaw_side_L=1,cheek_suck=0.7); shot('18_jaw_side',FRONT,TGT)
print('STILLS DONE')
