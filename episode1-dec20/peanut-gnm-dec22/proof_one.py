import bpy, os, sys, json
from mathutils import Vector
OUT='/home/hatch/workspace/god-molecule-peanut-gnm-dec22'
argv=sys.argv[sys.argv.index('--')+1:]
name=argv[0]; pose_kw=json.loads(argv[1]); loc=json.loads(argv[2]); tgt=json.loads(argv[3])
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.008,0.035,1)
for nm,l,e in [('key',(2,-3,3),700),('fill',(-3,-2,1),260),('rim',(0,3,2.5),450)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
co.location=loc
d=Vector(tgt)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False
sc.cycles.device='CPU'; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=448; sc.render.resolution_y=448; sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
for k in ao.keys():
    if isinstance(ao[k],float): ao[k]=0.0
for k,v in pose_kw.items(): ao[k]=float(v)
bpy.context.view_layer.update()
os.makedirs(f'{OUT}/proof',exist_ok=True)
sc.render.filepath=f'{OUT}/proof/{name}.png'
bpy.ops.render.render(write_still=True)
print('SHOT DONE',name)
