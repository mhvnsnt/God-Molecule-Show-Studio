import bpy
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/rig/peanut_gnm_rigged.glb',export_format='GLB',
    export_apply=False,export_yup=True,export_morph=True,export_skins=True,export_animations=False)
print('EXPORTED GLB')
