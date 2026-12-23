import bpy, os, json
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_topology_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('mouth',(0.3,-1.2,-0.1),80)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=2; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=448; sc.render.resolution_y=448; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=1; sc.frame_end=144; sc.frame_step=1
sc.render.use_persistent_data=True
os.makedirs(f'{OUT}/proof/frames2',exist_ok=True)
sc.render.image_settings.file_format='PNG'
sc.render.filepath=f'{OUT}/proof/frames2/f_'
ao=bpy.data.objects['PeanutRig']; props=[k for k in ao.keys() if isinstance(ao[k],float)]
TALK={'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'brow_lower':.5,'nostril_flare':.7}
SEQ=[(1,{}),(10,{}),(22,TALK),(34,{'mouth_OO':1,'cheek_suck':.6,'jaw_open':.25}),
 (46,{'mouth_EE':1,'smile':.7}),(58,{'mouth_AA':1,'jaw_open':.8}),
 (72,TALK),(86,TALK),(100,{'mouth_OO':1,'cheek_suck':.6,'jaw_open':.25}),
 (112,{'mouth_EE':1,'smile':.7}),(122,{'blink_L':1,'blink_R':1}),(132,{}),(144,{})]
for f,pose in SEQ:
    sc.frame_set(f)
    for p in props:
        ao[p]=float(pose.get(p,0.0)); ao.keyframe_insert(data_path=f'["{p}"]',frame=f)
FRONT=((0.3,-2.0,0.0),(0,-0.1,-0.12)); MOUTH=((0.28,-1.05,-0.12),(0,-0.25,-0.26))
CR=((0.55,-0.75,-0.18),(0.10,-0.28,-0.27)); CL=((-0.55,-0.75,-0.18),(-0.10,-0.28,-0.27))
for f,(loc,tgt) in [(1,FRONT),(22,MOUTH),(58,MOUTH),(72,CR),(86,CL),(100,MOUTH),(122,FRONT),(144,FRONT)]:
    sc.frame_set(f); co.location=loc
    d=Vector(tgt)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_euler',frame=f)
bpy.ops.render.render(animation=True)
print('ANIM2 DONE')
