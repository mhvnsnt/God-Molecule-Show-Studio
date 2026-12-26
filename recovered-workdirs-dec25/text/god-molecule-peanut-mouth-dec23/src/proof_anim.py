import bpy, os, math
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
co.location=(0.38,-1.55,-0.04)
d=Vector((0,-0.05,-0.14))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False
sc.render.use_persistent_data=True
sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True
for _o in bpy.context.scene.objects:
    for _m in getattr(_o,'modifiers',[]):
        if _m.type=='WEIGHTED_NORMAL': _m.show_render=False
sc.render.resolution_x=384; sc.render.resolution_y=384; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=1; sc.frame_end=96; sc.frame_step=3
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
def key(prop,frame,val):
    ao[prop]=float(val); ao.keyframe_insert(data_path=f'["{prop}"]',frame=frame)
for p in props: key(p,1,0.0)
seq=[(8,'blink',0),(11,'blink',1),(14,'blink',0),
 (20,'jaw_open',0.6),(20,'mouth_AA',0.9),(20,'jawline',0.5),(20,'nostril_flare',0.7),(20,'brow_lower',0.5),
 (28,'jaw_open',0.15),(28,'mouth_AA',0),(28,'mouth_EE',0.9),(28,'jawline',0.1),(28,'nostril_flare',0.2),(28,'brow_lower',0),(28,'dimpler',0.7),(28,'smile',0.6),
 (36,'mouth_EE',0),(36,'dimpler',0),(36,'smile',0),(36,'mouth_OO',1),(36,'cheek_suck',0.6),(36,'jaw_open',0.25),
 (44,'mouth_OO',0),(44,'cheek_suck',0),(44,'mouth_OH',1),(44,'chin_raise',0.5),(44,'lower_lip_depress',0.6),(44,'jaw_open',0.7),
 (52,'mouth_OH',0),(52,'chin_raise',0),(52,'lower_lip_depress',0),(52,'cheek_puff',0.7),(52,'mouth_MM',1),(52,'jaw_open',0),
 (60,'mouth_MM',0),(60,'cheek_puff',0),(60,'mouth_FV',1),(60,'jaw_open',0.1),
 (68,'mouth_FV',0),(68,'jaw_open',0.85),(68,'mouth_AA',0.7),(68,'upper_lip_raise',0.8),
 (76,'jaw_open',0),(76,'mouth_AA',0),(76,'upper_lip_raise',0),(76,'smile',0.8),(76,'blink_L',1),
 (84,'blink_L',0),(90,'smile',0.2),(96,'smile',0)]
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
for f in range(1,100,8):
    t=(f-1)/24
    root.location=(0,0,0.03*math.sin(t*2*math.pi/3.2)); root.keyframe_insert('location',frame=f)
    head.rotation_euler=(0.05*math.sin(t*1.7),0.04*math.sin(t*1.3+1),0.16*math.sin(t*2*math.pi/6))
    head.keyframe_insert('rotation_euler',frame=f)
os.makedirs(f'{OUT}/proof/frames',exist_ok=True)
sc.render.filepath=f'{OUT}/proof/frames/f_'
bpy.ops.render.render(animation=True)
print('ANIM DONE')
