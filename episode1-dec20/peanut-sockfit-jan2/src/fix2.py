import bpy, numpy as np
sock=bpy.data.objects['GNM_MouthSock']
for k in sock.data.shape_keys.key_blocks:
    for v in k.data: v.co.y+=0.035
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/peanut-sockfit-jan2/peanut_sockfit_candidate2.blend')
print('sock back 35mm')
