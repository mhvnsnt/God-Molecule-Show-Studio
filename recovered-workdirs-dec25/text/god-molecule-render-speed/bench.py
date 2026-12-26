import bpy, time
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
bpy.ops.object.light_add(type='SUN', location=(2,2,4))
bpy.ops.object.camera_add(location=(4,-4,3), rotation=(1.1,0,0.785))
s=bpy.context.scene; s.camera=bpy.context.object
s.render.resolution_x=320; s.render.resolution_y=180
s.render.filepath='/home/hatch/workspace/god-molecule-render-speed/bench_cycles.png'
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.device='CPU'
t=time.time(); bpy.ops.render.render(write_still=True); print('CYCLES_SEC',round(time.time()-t,2))
