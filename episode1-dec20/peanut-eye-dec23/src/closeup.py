import bpy, sys
from mathutils import Vector
src=sys.argv[sys.argv.index('--')+1]; tag=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.04,1)
for nm,l,e in [('key',(2,-3,3),800),('fill',(-3,-2,1),300),('rim',(0,3,2.5),500),('eye',(0.3,-1.2,0.3),80)]:
    ld=bpy.data.lights.new(nm,'POINT'); ld.energy=e; ld.use_shadow=False
    lo=bpy.data.objects.new(nm,ld); lo.location=l; sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('cam'); cam.lens=55
co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=2; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_percentage=100
ao=bpy.data.objects['PeanutRig']
props=[k for k in ao.keys() if isinstance(ao[k],float)]
ONLY=sys.argv[sys.argv.index('--')+3] if len(sys.argv)>sys.argv.index('--')+3 else ''
def shot(name,pose,camloc,target,res=448):
    if ONLY and name not in ONLY.split(','): return
    for p in props: ao[p]=float(pose.get(p,0.0))
    ao.update_tag(); bpy.context.view_layer.update()
    co.location=camloc; d=Vector(target)-co.location
    co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=res; sc.render.resolution_y=res
    sc.render.filepath=f'/home/hatch/workspace/god-molecule-peanut-eye-dec23/proof/{tag}_{name}.png'
    bpy.ops.render.render(write_still=True); print('SHOT',name,flush=True)
EL=(0.128,-0.19,0.017); ER=(-0.141,-0.19,0.019)
shot('eyeL_front',{},(0.16,-0.85,0.05),EL)
shot('eyeL_side',{},(0.85,-0.35,0.05),EL)
shot('eyeL_3q',{},(0.62,-0.68,0.22),EL)
shot('eyes_front',{},(0.05,-1.35,0.08),(0,-0.15,0.0))
shot('blink_front',{'blink':1},(0.05,-1.35,0.08),(0,-0.15,0.0))
shot('talk_front',{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},(0.35,-2.3,0.05),(0,0,-0.05))
shot('eyeR_3q',{},(-0.65,-0.68,0.22),ER)
print('DONE')
