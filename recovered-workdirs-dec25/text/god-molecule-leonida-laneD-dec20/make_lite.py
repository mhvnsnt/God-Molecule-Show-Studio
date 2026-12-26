import bpy
s=bpy.context.scene
s.render.resolution_x=640; s.render.resolution_y=360; s.eevee.taa_render_samples=2
s.eevee.use_shadows=False; s.eevee.use_raytracing=False
# delete hidden originals/backdrops, cap point lights
lights=[o for o in s.objects if o.type=='LIGHT' and o.data.type=='POINT']
for o in lights[4:]: bpy.data.objects.remove(o,do_unlink=True)
for o in list(s.objects):
    if o.hide_render: bpy.data.objects.remove(o,do_unlink=True)
print("objects",len(s.objects),"point lights kept",min(4,len(lights)))
bpy.ops.wm.save_as_mainfile(filepath="leonida_textured_laneD_lite.blend")
print("LITE SAVED")
