import bpy, os, sys, math
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22'
argv=sys.argv[sys.argv.index('--')+1:]
f0,f1=int(argv[0]),int(argv[1])
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for nm,l,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0.35,-2.3,0.05)
d=Vector((0,0,-0.05))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=2; sc.cycles.use_denoising=True
sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=288; sc.render.resolution_y=288; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=f0; sc.frame_end=f1
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
def key(prop,frame,val):
    ao[prop]=float(val); ao.keyframe_insert(data_path=f'["{prop}"]',frame=frame)
for p in props: key(p,1,0.0)
seq=[(8,'blink',0),(11,'blink',1),(14,'blink',0),
 (18,'brow_inner_raise',0.9),(18,'brow_outer_raise',0.8),(18,'smile',0.7),(18,'cheek_raise',0.6),(26,'brow_inner_raise',0),(26,'brow_outer_raise',0),(26,'smile',0.2),(26,'cheek_raise',0),
 (30,'jaw_open',0.6),(30,'mouth_AA',0.9),(30,'jawline',0.5),(30,'nostril_flare',0.7),(30,'brow_lower',0.5),(37,'jaw_open',0.15),(37,'mouth_AA',0),(37,'mouth_EE',0.9),(37,'jawline',0.1),(37,'nostril_flare',0.2),(37,'brow_lower',0),(37,'dimpler',0.7),(37,'cheek_raise',0.6),
 (44,'mouth_EE',0),(44,'dimpler',0),(44,'cheek_raise',0),(44,'mouth_OO',1),(44,'cheek_suck',0.6),(44,'jaw_open',0.25),(51,'mouth_OO',0),(51,'cheek_suck',0),(51,'mouth_OH',1),(51,'chin_raise',0.5),(51,'lower_lip_depress',0.6),(51,'jaw_open',0.7),
 (58,'mouth_OH',0),(58,'chin_raise',0),(58,'lower_lip_depress',0),(58,'cheek_puff',0.7),(58,'mouth_MM',1),(58,'jaw_open',0),(64,'mouth_MM',0),(64,'cheek_puff',0),(64,'smile',0.8),
 (68,'blink_L',1),(72,'blink_L',0),(76,'smile',0.3),(80,'smile',0)]
from collections import defaultdict
by=defaultdict(list)
for f,p,v in seq: by[p].append((f,v))
for p,ks in by.items():
    ks.sort(); prev=0.0; prevf=1
    for f,v in ks:
        if f-prevf>6: key(p,f-4,prev)
        key(p,f,v); prev,prevf=v,f
root=ao.pose.bones['root']; head=ao.pose.bones['head']
for pb in (root,head): pb.rotation_mode='XYZ'
for f in range(1,85,8):
    t=(f-1)/24
    root.location=(0,0,0.03*math.sin(t*2*math.pi/3.2)); root.keyframe_insert('location',frame=f)
    head.rotation_euler=(0.05*math.sin(t*1.7),0.04*math.sin(t*1.3+1),0.18*math.sin(t*2*math.pi/6))
    head.keyframe_insert('rotation_euler',frame=f)
os.makedirs(f'{OUT}/proof/frames',exist_ok=True)
sc.render.filepath=f'{OUT}/proof/frames/f_'
bpy.ops.render.render(animation=True)
print('ANIM BATCH DONE',f0,f1)
