import bpy, sys
src,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Peanut']; me=o.data
C=(0.12,-0.325,-0.235); R=(0.022,0.045,0.019)
o.active_shape_key_index=0
bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
n=0
for v in me.vertices:
    q=min(sum(((v.co[i]-C[i])/R[i])**2 for i in range(3)),sum(((v.co[i]-(-C[0],C[1],C[2])[i])/R[i])**2 for i in range(3)))
    v.select=q<1; n+=v.select
print('selected',n)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.vertices_smooth(factor=0.5,repeat=30)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=out); print('SAVED')
