import bpy, os, math, sys
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-interior-dec23'
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),
               ('mouth',(0.3,-1.2,-0.1),80),('throat',(0,-0.55,-0.22),6),('brain',(1.5,-2,1.5),500)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55; cam.clip_start=0.01
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=3; sc.cycles.use_denoising=True
sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
ghost=bpy.data.objects['Peanut_SkinGhost_Xray']; skin=bpy.data.objects['Peanut']
def setpose(pose):
    for p in props: ao[p]=float(pose.get(p,0.0))
    ao.update_tag(); bpy.context.view_layer.update()
ONLY=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def shot(name,pose,camloc,target,res=448,xray=False,hide_skin=False):
    if ONLY and name not in ONLY: return
    setpose(pose); co.location=camloc
    d=Vector(target)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    ghost.hide_render=not xray; skin.hide_render=hide_skin or xray
    for bn in ('Peanut_Brain','Peanut_Skull'): bpy.data.objects[bn].hide_render=not (xray or hide_skin)
    sc.render.resolution_x=res; sc.render.resolution_y=res
    sc.render.filepath=f'{OUT}/proof/{name}.png'
    bpy.ops.render.render(write_still=True); print('SHOT',name,flush=True)
    ghost.hide_render=True; skin.hide_render=False
FRONT=(0.35,-2.3,0.05); FT=(0,0,-0.05)
MOUTH=(0.30,-1.05,-0.14); MT=(0,-0.22,-0.26)
SIDE=(2.2,-0.4,0.05); ST=(0,0,-0.02)
TALK={'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5}
shot('01_talk_front',TALK,FRONT,FT)
shot('02_talk_mouth_interior',TALK,MOUTH,MT)
shot('03_throat_uvula_view',{'jaw_open':0.85,'mouth_AA':1.0},(0.02,-0.78,-0.24),(0,-0.02,-0.27))
shot('04_tongue_raise',{'jaw_open':0.55,'mouth_AA':0.7,'tongue_raise':1},MOUTH,MT)
shot('05_tongue_curl_extend',{'jaw_open':0.5,'tongue_curl':0.6,'tongue_extend':1},MOUTH,MT)
shot('06_uvula_sway',{'jaw_open':0.85,'mouth_AA':1.0,'uvula_sway':1},(0.10,-0.85,-0.22),(0,-0.04,-0.27))
shot('07_blink_front',{'blink':1,'smile':0.3},FRONT,FT)
shot('08_brain_skull_xray_front',{'brain_pulse':0.6},FRONT,FT,xray=True)
shot('09_brain_skull_cutaway_side',{'brain_pulse':0.6},SIDE,ST,xray=True)
shot('10_brain_skull_only_side',{},SIDE,ST,hide_skin=True)
shot('11_rest_front',{},FRONT,FT)
print('STILLS DONE')
