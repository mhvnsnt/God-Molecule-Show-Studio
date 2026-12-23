import bpy
BASE='/home/hatch/workspace/god-molecule-peanut-dec22'
bpy.ops.wm.open_mainfile(filepath=f'{BASE}/rig/peanut_rig.blend')
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{BASE}/rig/peanut_rigged.glb',export_format='GLB',
    export_apply=False,export_yup=True,export_morph=True,export_skins=True,export_animations=False)
print('EXPORTED')
