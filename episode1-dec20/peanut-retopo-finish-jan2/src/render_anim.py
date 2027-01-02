import bpy, os, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_finish.blend')
o=bpy.data.objects['Peanut']
if o.data.shape_keys.animation_data:
    for d in list(o.data.shape_keys.animation_data.drivers):
        o.data.shape_keys.driver_remove(d.data_path)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=384; scene.render.resolution_y=384
world=bpy.data.worlds['World'] if 'World' in bpy.data.worlds else bpy.data.worlds.new('World')
scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.015,0.04,1)
for name,loc,energy in [('Key',(-1.2,-1.5,0.8),300),('Fill',(1.2,-1.2,0.2),120)]:
    ld=bpy.data.lights.new(name,'POINT'); ld.energy=energy
    lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo); lo.location=loc
cam_data=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cam_data)
scene.collection.objects.link(cam); scene.camera=cam
cam.location=(0,-1.55,0.02); cam_data.lens=50
d=Vector((0,0,-0.02))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
os.makedirs('anim',exist_ok=True)
for f in range(96):
    t=f/24.0
    talk=max(0,math.sin(t*2*math.pi*1.2))
    vals={'jaw_open':0.65*talk,'mouth_AA':0.8*talk,
          'mouth_OO':max(0,math.sin(t*2*math.pi*0.5-1.5))*0.9,
          'blink_L':1.0 if 70<=f<=76 else 0,'blink_R':1.0 if 70<=f<=76 else 0,
          'brow_raise':0.4*talk}
    for k in o.data.shape_keys.key_blocks: k.value=vals.get(k.name,0)
    for obname in ['GNM_Teeth','GNM_Gums','GNM_MouthSock','GNM_Tongue']:
        ob=bpy.data.objects.get(obname)
        if ob and ob.data.shape_keys:
            for k in ob.data.shape_keys.key_blocks: k.value=vals.get(k.name,0)
    scene.render.filepath=os.path.abspath(f'anim/f{f:03d}.png')
    bpy.ops.render.render(write_still=True)
print('ANIM DONE')
