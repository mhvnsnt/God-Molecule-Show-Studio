import bpy, math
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
sc.render.resolution_x=384; sc.render.resolution_y=384; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=1; sc.frame_end=96; sc.frame_step=2
import os; os.makedirs(f'{OUT}/proof/frames',exist_ok=True)
sc.render.image_settings.file_format='PNG'
sc.render.filepath=f'{OUT}/proof/frames/f_'
ao=bpy.data.objects['PeanutRig']; props=[k for k in ao.keys() if isinstance(ao[k],float)]
# talk cycle keyframes on props
SEQ=[(1,{}),(12,{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'brow_lower':.5}),
 (24,{'mouth_OO':1,'cheek_suck':.6,'jaw_open':.25}),(36,{'mouth_EE':1,'smile':.7}),
 (48,{'mouth_MM':1}),(60,{'mouth_OH':1,'jaw_open':.4}),(72,{'mouth_FV':1}),
 (84,{'jaw_open':.8,'mouth_AA':1,'blink_L':1,'blink_R':1}),(96,{})]
for f,pose in SEQ:
    sc.frame_set(f)
    for p in props:
        ao[p]=float(pose.get(p,0.0)); ao.keyframe_insert(data_path=f'["{p}"]',frame=f)
# camera: front -> corner R close -> front
for f,loc,tgt in [(1,(0.3,-2.0,0.0),(0,-0.1,-0.12)),(40,(0.55,-0.85,-0.15),(0.08,-0.28,-0.27)),
                  (70,(-0.5,-0.9,-0.15),(-0.05,-0.28,-0.27)),(96,(0.3,-2.0,0.0),(0,-0.1,-0.12))]:
    sc.frame_set(f); co.location=loc
    d=Vector(tgt)-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_euler',frame=f)
bpy.ops.render.render(animation=True)
print('ANIM DONE')
