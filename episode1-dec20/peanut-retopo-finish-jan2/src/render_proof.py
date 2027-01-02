import bpy, os, sys, math
from mathutils import Vector
path,outdir=sys.argv[sys.argv.index('--')+1],sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.open_mainfile(filepath=path)
os.makedirs(outdir,exist_ok=True)
o=bpy.data.objects['Peanut']
if o.data.shape_keys.animation_data:
    for d in list(o.data.shape_keys.animation_data.drivers):
        o.data.shape_keys.driver_remove(d.data_path)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=8; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
scene.render.resolution_x=512; scene.render.resolution_y=512; scene.render.film_transparent=False
world=bpy.data.worlds['World'] if 'World' in bpy.data.worlds else bpy.data.worlds.new('World')
scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.015,0.04,1)
world.node_tree.nodes['Background'].inputs[1].default_value=1.0
# lights
for name,loc,energy in [('Key',(-1.2,-1.5,0.8),800),('Fill',(1.2,-1.2,0.2),300)]:
    if name not in bpy.data.objects:
        ld=bpy.data.lights.new(name,'POINT'); ld.energy=energy
        lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo); lo.location=loc
cam_data=bpy.data.cameras.new('ProofCam'); cam=bpy.data.objects.new('ProofCam',cam_data)
scene.collection.objects.link(cam); scene.camera=cam
def look(cam,target):
    d=Vector(target)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
poses={
 'rest':{},'talk':{'jaw_open':0.7,'mouth_AA':0.8},'OO':{'jaw_open':0.3,'mouth_OO':1.0},
 'EE':{'mouth_EE':1.0},'blink':{'blink_L':1.0,'blink_R':1.0}}
views={
 'front':((0,-1.55,0.02),(0,0,-0.02),50),
 'cornerR':((0.42,-0.72,-0.18),(0.08,-0.3,-0.26),55),
 'cornerL':((-0.42,-0.72,-0.18),(-0.08,-0.3,-0.26),55),
 'mouth':((0,-0.78,-0.2),(0,-0.31,-0.26),55)}
for pname,vals in poses.items():
    for k in o.data.shape_keys.key_blocks: k.value=vals.get(k.name,0)
    for obname in ['GNM_Teeth','GNM_Gums','GNM_MouthSock','GNM_Tongue']:
        ob=bpy.data.objects.get(obname)
        if ob and ob.data.shape_keys:
            for k in ob.data.shape_keys.key_blocks: k.value=vals.get(k.name,0)
    for vname,(loc,tgt,lens) in views.items():
        if pname not in ('talk','OO') and vname in ('cornerR','cornerL'): continue
        cam.location=loc; cam_data.lens=lens; look(cam,tgt)
        scene.render.filepath=os.path.abspath(f'{outdir}/{pname}_{vname}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER',pname,vname)
