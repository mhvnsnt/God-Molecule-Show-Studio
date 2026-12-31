import bpy, os, math, sys
from mathutils import Vector
blend,tag,frames=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('mouth',(0.3,-1.2,-0.1),60)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=384; sc.render.resolution_y=384; sc.render.resolution_percentage=100
sc.render.fps=24
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
def setpose(pose):
    for p in props: ao[p]=float(pose.get(p,0.0))
    bpy.context.view_layer.update()
def shot(name,loc,target):
    co.location=loc
    d=Vector(target)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'proof/{tag}_{name}.png'
    bpy.ops.render.render(write_still=True)
    print('SHOT',tag,name)
os.makedirs('proof',exist_ok=True)
if frames=='stills':
    poses={'rest':{},'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
           'OO':{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},'blink':{'blink':1}}
    for pn,pose in poses.items():
        setpose(pose)
        shot(pn+'_full',(0.45,-1.85,-0.02),(0,-0.05,-0.14))
        shot(pn+'_mouth',(0.25,-0.95,-0.22),(0,-0.30,-0.26))
        shot(pn+'_cornerR',(0.55,-0.75,-0.20),(0.10,-0.30,-0.26))
else:
    # animation 96f talk cycle, full then mouth closeup via camera keys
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
    sc.frame_start=1; sc.frame_end=96
    co.location=(0.45,-1.85,-0.02)
    d=Vector((0,-0.05,-0.14))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    os.makedirs('proof/frames_full',exist_ok=True)
    sc.render.filepath='proof/frames_full/f_'
    bpy.ops.render.render(animation=True)
    print('ANIM full done')
    co.location=(0.25,-0.95,-0.22)
    d=Vector((0,-0.30,-0.26))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    os.makedirs('proof/frames_mouth',exist_ok=True)
    sc.render.filepath='proof/frames_mouth/f_'
    bpy.ops.render.render(animation=True)
    print('ANIM mouth done')
