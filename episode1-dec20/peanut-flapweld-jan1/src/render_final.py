import bpy, os, sys
from mathutils import Vector
blend,tag,mode=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('mouth',(0.3,-1.2,-0.1),60)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.device='CPU'; sc.cycles.use_denoising=True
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
    bpy.ops.render.render(write_still=True); print('SHOT',tag,name)
os.makedirs('proof',exist_ok=True)
if mode=='stills':
    poses={'rest':{},'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
           'OO':{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},'EE':{'mouth_EE':0.9,'smile':0.6,'dimpler':0.7,'jaw_open':0.15},
           'blink':{'blink':1}}
    for pn,pose in poses.items():
        setpose(pose)
        shot(pn+'_full',(0.45,-1.85,-0.02),(0,-0.05,-0.14))
        shot(pn+'_mouth',(0.25,-0.95,-0.22),(0,-0.30,-0.26))
        shot(pn+'_cornerR',(0.42,-0.62,-0.20),(0.10,-0.30,-0.26))
        shot(pn+'_cornerL',(-0.42,-0.62,-0.20),(-0.10,-0.30,-0.26))
else:
    def key(prop,frame,val):
        ao[prop]=float(val); ao.keyframe_insert(data_path=f'["{prop}"]',frame=frame)
    for p in props: key(p,1,0.0)
    seq=[(8,'blink',0),(11,'blink',1),(14,'blink',0),
     (20,'jaw_open',0.6),(20,'mouth_AA',0.9),(20,'jawline',0.5),(20,'nostril_flare',0.7),(20,'brow_lower',0.5),
     (34,'jaw_open',0.15),(34,'mouth_AA',0),(34,'mouth_EE',0.9),(34,'jawline',0.1),(34,'nostril_flare',0.2),(34,'brow_lower',0),(34,'dimpler',0.7),(34,'smile',0.6),
     (48,'mouth_EE',0),(48,'dimpler',0),(48,'smile',0),(48,'mouth_OO',1),(48,'cheek_suck',0.6),(48,'jaw_open',0.25),
     (62,'mouth_OO',0),(62,'cheek_suck',0),(62,'mouth_OH',1),(62,'chin_raise',0.5),(62,'lower_lip_depress',0.6),(62,'jaw_open',0.7),
     (76,'mouth_OH',0),(76,'chin_raise',0),(76,'lower_lip_depress',0),(76,'smile',0.8),(76,'blink_L',1),
     (88,'blink_L',0),(96,'smile',0)]
    from collections import defaultdict
    by=defaultdict(list)
    for f,p,v in seq: by[p].append((f,v))
    for p,ks in by.items():
        ks.sort(); prev=0.0; prevf=1
        for f,v in ks:
            if f-prevf>6: key(p,f-4,prev)
            key(p,f,v); prev,prevf=v,f
    sc.frame_start=1; sc.frame_end=96
    for nm,loc,tgt in [('full',(0.45,-1.85,-0.02),(0,-0.05,-0.14)),
                       ('cornerR',(0.42,-0.62,-0.20),(0.10,-0.30,-0.26)),
                       ('cornerL',(-0.42,-0.62,-0.20),(-0.10,-0.30,-0.26))]:
        co.location=loc
        d=Vector(tgt)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        os.makedirs(f'proof/frames_{nm}',exist_ok=True)
        sc.render.filepath=f'proof/frames_{nm}/f_'
        bpy.ops.render.render(animation=True); print('ANIM',nm)
