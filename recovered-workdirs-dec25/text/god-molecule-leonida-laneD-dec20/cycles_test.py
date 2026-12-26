import bpy
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=False
s.cycles.max_bounces=3; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=2
s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=2
s.render.use_persistent_data=True
bpy.ops.wm.save_as_mainfile(filepath="leonida_textured_laneD_cycles.blend"); print("CYCLES SAVED")
