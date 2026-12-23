import bpy, time, sys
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
co.location=(0.28,-1.05,-0.12)
d=Vector((0,-0.25,-0.26))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
ao=bpy.data.objects['PeanutRig']
for p in [k for k in ao.keys() if isinstance(ao[k],float)]: ao[p]=0.0
ao['jaw_open']=.6; ao['mouth_AA']=.9; ao['jawline']=.5; ao['brow_lower']=.5
sc.render.resolution_x=448; sc.render.resolution_y=448; sc.render.resolution_percentage=100
mode=sys.argv[sys.argv.index('--')+1]
if mode=='eevee':
    sc.render.engine='BLENDER_EEVEE'
elif mode=='cycles1':
    sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.device='CPU'
elif mode=='cycles1d':
    sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.filepath=f'{OUT}/proof/engine_{mode}.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('ENGINE',mode,'sec',round(time.time()-t,1))
