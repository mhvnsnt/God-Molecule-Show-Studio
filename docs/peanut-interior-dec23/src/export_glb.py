import bpy
OUT='/home/hatch/workspace/god-molecule-interior-dec23'
# ghost is proof-only: exclude from GLB
ghost=bpy.data.objects.get('Peanut_SkinGhost_Xray')
if ghost: bpy.data.objects.remove(ghost,do_unlink=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=f'{OUT}/rig/peanut_interior_rigged.glb',
    export_format='GLB', export_apply=False, export_yup=True)
print('GLB DONE')
