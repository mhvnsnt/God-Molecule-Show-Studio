import bpy, os, math, sys
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_mouth_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('mouth',(0.3,-1.2,-0.1),60)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=5; sc.cycles.use_denoising=True
sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
def setpose(pose):
    for p in props: ao[p]=float(pose.get(p,0.0))
    ao.update_tag(); bpy.context.view_layer.update()
def shot(name,pose,camloc,target,res=576):
    setpose(pose); co.location=camloc
    d=Vector(target)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=res; sc.render.resolution_y=res
    sc.render.filepath=f'{OUT}/proof/{name}.png'
    bpy.ops.render.render(write_still=True); print('SHOT',name,flush=True)
FRONT=(0.35,-2.3,0.05); FT=(0,0,-0.05)
MOUTH=(0.28,-1.05,-0.12); MT=(0,-0.25,-0.26)
MOUTH_F=(0.0,-1.0,-0.20)
SIDE=(2.1,-0.55,-0.15); ST=(0,-0.1,-0.22)
CORNER_R=(0.55,-0.75,-0.18); CRT=(0.10,-0.28,-0.27)
CORNER_L=(-0.55,-0.75,-0.18); CLT=(-0.10,-0.28,-0.27)
TALK={'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5}
shot('01_rest_front',{},FRONT,FT)
shot('02_rest_mouth_close',{},MOUTH,MT)
shot('03_talk_front',TALK,FRONT,FT)
shot('04_talk_mouth_close',TALK,MOUTH,MT)
shot('05_talk_corner_R',TALK,CORNER_R,CRT)
shot('06_talk_corner_L',TALK,CORNER_L,CLT)
shot('07_OO_front',{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},MOUTH_F,MT)
shot('08_OO_close',{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},MOUTH,MT)
shot('09_EE_smile_mouth',{'mouth_EE':0.9,'smile':0.8,'dimpler':0.7,'cheek_raise':0.6},MOUTH,MT)
shot('10_MM_mouth',{'mouth_MM':1,'cheek_puff':0.7},MOUTH,MT)
shot('11_OH_mouth',{'mouth_OH':1,'jaw_open':0.7,'chin_raise':0.5,'lower_lip_depress':0.6},MOUTH,MT)
shot('12_blink_front',{'blink':1,'smile':0.3},FRONT,FT)
shot('13_jawopen_side',{'jaw_open':1},SIDE,ST)
shot('14_rest_side',{},SIDE,ST)
shot('15_upperlip_mouth',{'mouth_AA':0.7,'upper_lip_raise':1,'jaw_open':0.4},MOUTH,MT)
print('STILLS DONE')
